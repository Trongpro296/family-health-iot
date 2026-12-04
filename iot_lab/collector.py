"""MQTT -> validate -> MongoDB durable inbox -> time-series projection -> ACK."""
import logging
import signal
import threading
import time
import json
import paho.mqtt.client as mqtt
from pymongo.errors import PyMongoError
import config
from alerts import validate_event, save_event, dispatch_commands
from model import validate
from storage import MongoStore, ConflictError
from monitoring import Monitor

log=logging.getLogger("collector")


def acknowledgement(record):
    """Called only after save_raw succeeds (including an identical durable retry)."""
    data=record["data"]
    return {"device_id":data["device_id"],"session_id":data["session_id"],
            "batch_index":data["batch_index"],"sample_count":data["sample_count"],"saved":True}


def maintain_raw(store,statuses=None,limit=30):
    """Note metadata BEFORE projecting: projected=False is a durable retry queue."""
    rows=store.db.raw_inbox.find({'projected':False},{'meta.device_id':1,'session_id':1}).sort('ts',1).limit(limit)
    sessions=sorted({(r['meta']['device_id'],r['session_id']) for r in rows})
    if not sessions:return 0
    if statuses is not None:
        for device,sid in sessions:
            statuses.note_raw(device,sid)
    return store.project_pending(limit,sessions=sessions)


def configure_callbacks(client, store, monitor, raw_topic=None, measurement=None, statuses=None,defer_raw=False):
    """Shared by the running collector and isolated real-broker integration tests."""
    topic = raw_topic or config.MQTT_TOPIC
    def connected(c,u,flags,reason,props):
        if reason.is_failure: log.warning("MQTT connection refused: %s",reason);return
        c.subscribe(topic,qos=1)
        c.subscribe("iot/+/control_ack",qos=1)
        c.subscribe("iot/+/event",qos=1)
        if measurement is not None:c.subscribe("iot/+/measurement_status",qos=1)
        log.info("MQTT subscriptions requested for %s and control_ack",topic)

    def received(c,u,msg):
        start=time.perf_counter()
        if measurement is not None and msg.topic.endswith("/measurement_status"):
            try:
                if json.loads(msg.payload).get("type")=="device_status":
                    measurement.record_device_observation(msg.topic,msg.payload,getattr(msg,"retain",False))
                elif statuses is not None:
                    ack=statuses.ingest_status(msg.topic,msg.payload,getattr(msg,"retain",False))
                    statuses.flush_acks(c,limit=1,status=ack)
                else:log.info("Measurement request status handler is not enabled")
                if msg.qos:c.ack(msg.mid,msg.qos)
            except (ValueError,TypeError,AttributeError,UnicodeDecodeError):
                log.warning("Rejected measurement status or query response")
                if msg.qos:c.ack(msg.mid,msg.qos)
            except PyMongoError:
                log.warning("Measurement status could not be persisted; no application ACK")
                c.disconnect()
            return
        if msg.topic.endswith("/control_ack"):
            try:
                monitor.confirm(msg.topic,msg.payload)
                if msg.qos:c.ack(msg.mid,msg.qos)
            except (ValueError,TypeError,UnicodeDecodeError):
                log.warning("Rejected control ACK")
                if msg.qos:c.ack(msg.mid,msg.qos)
            except PyMongoError:
                log.warning("Control ACK could not be saved; retry on next command")
            return
        try:
            if msg.topic.endswith("/event"):
                data=validate_event(msg.payload,msg.topic)
                ack=save_event(store.db,data)
                c.publish(f'iot/{data["device_id"]}/event_ack',json.dumps(ack),qos=1,retain=False)
                if msg.qos:c.ack(msg.mid,msg.qos)
                log.info("ALERT device=%s kind=%s state=%s event=%s revision=%s",data["device_id"],data["kind"],data["state"],data["event_id"],data["revision"])
                return
            record=validate(msg.payload,msg.topic)
            db_start=time.perf_counter()
            fresh=store.save_raw(record)
            raw_write_ms=(time.perf_counter()-db_start)*1000
        except (ValueError,TypeError,KeyError,ZeroDivisionError,UnicodeDecodeError) as exc:
            try: store.quarantine(msg.topic,exc,msg.payload)
            except PyMongoError: log.warning("Could not store rejected-message report")
            log.warning("Rejected packet: %s",exc)
            if msg.qos:c.ack(msg.mid,msg.qos)
            return
        except PyMongoError:
            log.error("Mongo write failed: no application ACK; publisher must retry")
            # Reconnect a persistent MQTT session for QoS1 redelivery.
            c.disconnect()
            return
        # Only ACK after the raw packet is durable, never on mere receipt.
        data=record["data"]
        ack=acknowledgement(record)
        c.publish(f'iot/{data["device_id"]}/ack',json.dumps(ack),qos=1,retain=False)
        if msg.qos:c.ack(msg.mid,msg.qos)
        ack_queued_ms=(time.perf_counter()-start)*1000
        if not defer_raw:
            try: store.project_pending(20)
            except PyMongoError: log.warning("Time-series projection pending; raw packet is durable")
            if statuses is not None:
                try:statuses.note_raw(data['device_id'],data['session_id'])
                except (PyMongoError,ValueError):log.warning("Raw metadata reconciliation pending; raw ACK remains durable")
        log.info("%s batch=%d/%d new=%s db_ms=%.1f ack_queued_ms=%.1f collector_ms=%.1f publish_to_python_ms=%s",
                 data["device_id"],data["batch_index"],data["batch_total"],fresh,
                 raw_write_ms,ack_queued_ms,(time.perf_counter()-start)*1000,record["e2e_ms"])

    client.on_connect=connected;client.on_message=received


def main():
    logging.basicConfig(level=logging.INFO,format="%(asctime)s %(levelname)s %(message)s")
    home_profile=getattr(config,'CONFIG_PROFILE','legacy')=='antam'
    try:
        if home_profile or config.MEASUREMENT_CONTROL_ENABLED:
            from security_roles import role_store
            store=role_store('service')
        else:store=MongoStore()
    except (ValueError,PyMongoError):
        log.error("Database credential missing or invalid; check the selected configuration profile.")
        return
    while True:
        try:
            if home_profile or config.MEASUREMENT_CONTROL_ENABLED:store.ping()
            else:store.setup()
            break
        except PyMongoError:
            log.warning("MongoDB unavailable; retry in 5s");time.sleep(5)
    if not home_profile:store.project_pending()
    monitor=Monitor(store)
    if not home_profile and not config.MEASUREMENT_CONTROL_ENABLED:monitor.setup()
    client=mqtt.Client(mqtt.CallbackAPIVersion.VERSION2,client_id=config.MQTT_CLIENT_ID,clean_session=False,manual_ack=True)
    if config.MQTT_USER: client.username_pw_set(config.MQTT_USER,config.MQTT_PASSWORD)
    if config.MQTT_TLS: client.tls_set(ca_certs=config.MQTT_CA_FILE or None)
    client.reconnect_delay_set(1,30)
    stop=threading.Event()

    if home_profile:
        from connection_health import write_heartbeat
        def health_worker():
            while not stop.is_set():
                try:write_heartbeat(config.HEALTH_SITE_ID, client.is_connected())
                except (OSError,ValueError):log.warning('Local connection status could not be updated')
                stop.wait(3)
        threading.Thread(target=health_worker,name='connection-health',daemon=True).start()

    measurement=None;statuses=None;results=None;lifecycle=None
    if config.MEASUREMENT_CONTROL_ENABLED:
        from measurement_service import MeasurementService
        from measurement_status import MeasurementStatus
        from measurement_results import MeasurementResults
        measurement=MeasurementService(store.health_records())
        statuses=MeasurementStatus(measurement)
        results=MeasurementResults(statuses)
        if config.HEALTH_LIFECYCLE_ENABLED:
            from health_governance import HealthGovernance
            from health_lifecycle import HealthLifecycle
            lifecycle=HealthLifecycle(HealthGovernance(results))
    configure_callbacks(client,store,monitor,measurement=measurement,statuses=statuses,defer_raw=home_profile)
    if home_profile:
        def raw_worker():
            while not stop.is_set():
                try:maintain_raw(store,statuses)
                except (PyMongoError,ValueError):log.warning("Raw maintenance pending; durable inbox will retry")
                stop.wait(2)
        threading.Thread(target=raw_worker,name='raw-maintenance',daemon=True).start()
    def command_worker():
        while not stop.wait(2):
            if not home_profile and client.is_connected():
                try: dispatch_commands(store.db,client)
                except (PyMongoError, OSError): log.warning("Command delivery unavailable; waiting for retry")
            if measurement is not None:
                try:
                    statuses.reconcile_pending()
                    results.tick()
                    statuses.flush_acks(client if client.is_connected() else None)
                    measurement.tick(client if client.is_connected() else None)
                    if lifecycle is not None:
                        lifecycle.run_one()
                        lifecycle.cleanup_terminal_requests(limit=5)
                        lifecycle.enqueue_expired_assessments(limit=5)
                except (PyMongoError,ValueError,OSError):
                    log.warning("Measurement delivery/reconciliation pending")
    threading.Thread(target=command_worker,name="alarm-commands",daemon=True).start()
    def finish(*_):stop.set();client.disconnect()
    signal.signal(signal.SIGINT,finish);signal.signal(signal.SIGTERM,finish)
    # An Tâm uses explicit assessment requests. Do not start the legacy
    # wearable scheduler (or require its monitor_state database privileges).
    if not home_profile:
        worker=threading.Thread(target=monitor.run,args=(client,stop),daemon=True,name="schedule-worker")
        worker.start()
    # Explicit outer reconnect also handles deliberate disconnect on failed DB writes.
    while not stop.is_set():
        try:
            client.connect(config.MQTT_HOST,config.MQTT_PORT,keepalive=30)
            client.loop_forever(retry_first_connection=True)
        except OSError as exc:
            log.warning("MQTT unavailable at %s:%s (%s, code=%s). Check MQTT_HOST, MQTT_PORT and broker service; retry in 3s.",
                        config.MQTT_HOST,config.MQTT_PORT,type(exc).__name__,
                        getattr(exc,"winerror",None) or getattr(exc,"errno",None))
        except PyMongoError as exc:
            log.warning("MongoDB unavailable (%s); retry in 3s.",type(exc).__name__)
        if not stop.is_set():stop.wait(3)


if __name__=="__main__": main()
