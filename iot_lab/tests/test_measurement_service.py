"""DATA-03 unit tests. No real broker/Atlas/sensor. Transactions tested separately."""
import copy,json,sys
from datetime import datetime,timedelta,timezone
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock,patch
import unittest
import mongomock
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from health_records import Actor,HealthRecords,AccessDenied,InvalidState,RecordNotFound,RecordConflict
from health_records_demo import seed_demo,SITE,ADMIN,OPERATOR,PATIENT_A,PATIENT_B,ASSESSMENT_A,ASSESSMENT_B
from measurement_service import MeasurementService,DeviceBusy,DeviceNotReady
from collector import configure_callbacks

DEVICE='TEST-HOME-03'
BOOT='boot_'+'a'*32

class Publisher:
    def __init__(self,callback=None,fail=False):self.calls=[];self.callback=callback;self.fail=fail
    def publish(self,topic,payload,**kwargs):
        message=json.loads(payload);self.calls.append((topic,message,kwargs))
        if self.fail:raise OSError('offline')
        if self.callback:self.callback(message)
        return SimpleNamespace(rc=0)

class MeasurementServiceTests(unittest.TestCase):
    def setUp(self):
        self.time=datetime(2026,11,30,6,tzinfo=timezone.utc)
        self.db=mongomock.MongoClient(tz_aware=True).data03_unit_test
        self.records=HealthRecords(self.db,clock=lambda:self.time,transaction_runner=lambda fn:fn(None))
        self.records.setup();seed_demo(self.records)
        self.operator=Actor(OPERATOR,SITE);self.admin=Actor(ADMIN,SITE)
        self.service=MeasurementService(self.records);self.service.setup()
        self.service.register_device(self.admin,DEVICE)
        self.records.submit_assessment(self.operator,ASSESSMENT_A,1)
        self.records.submit_assessment(self.operator,ASSESSMENT_B,1)
        self.sequence=0
        self.ready()

    def op(self):
        self.sequence+=1;return 'op_'+f'{self.sequence:032x}'

    def snapshot(self,job,**patch):
        return {'schema_version':1,'type':'device_status','device_id':DEVICE,'command_id':job['_id'],
                'boot_id':BOOT,'active_request_id':None,'active_fence':None,'last_fence':0,
                'phase':'idle','raw_pending':0,'metadata_pending':0,'clock_synced':True,'uptime_ms':1000,**patch}

    def observe(self,job,**patch):
        return self.service.record_device_observation(f'iot/{DEVICE}/measurement_status',self.snapshot(job,**patch))

    def ready(self,**patch):
        job=self.service.probe_device(self.operator,DEVICE)
        self.service.tick(Publisher())
        self.observe(job,**patch)
        return job

    def request(self,assessment=ASSESSMENT_A,operation=None):
        return self.service.create_request(self.operator,assessment,DEVICE,operation or self.op())

    def reconcile_query(self):
        self.service.tick(Publisher())
        lease=self.db.device_leases.find_one({'_id':DEVICE})
        return self.db.measurement_outbox.find_one({'_id':lease['query_id']})

    def test_setup_register_and_operation_retry_are_idempotent(self):
        self.service.setup();self.service.register_device(self.admin,DEVICE)
        operation=self.op();first=self.request(operation=operation)
        again=self.request(operation=operation)
        self.assertEqual(first['_id'],again['_id'])
        self.assertEqual(self.db.measurement_requests.count_documents({}),1)
        self.assertEqual(self.db.device_leases.find_one({'_id':DEVICE})['fence'],1)
        with self.assertRaises(RecordConflict):self.request(ASSESSMENT_B,operation)

    def test_two_assessments_one_device_and_same_assessment_only_one_owner(self):
        first=self.request()
        with self.assertRaises(DeviceBusy):self.request(ASSESSMENT_B)
        with self.assertRaises(DeviceBusy):self.request()
        self.assertEqual(self.db.device_leases.find_one({'_id':DEVICE})['owner_request'],first['_id'])

    def test_requires_fresh_supported_home_and_trusted_clock(self):
        for patch in ({'mode':'WEARABLE_EMERGENCY'},{'protocol_version':0},{'clock_synced':False},{'enabled':False}):
            old=self.db.devices.find_one({'_id':DEVICE})
            self.db.devices.update_one({'_id':DEVICE},{'$set':patch})
            with self.assertRaises(DeviceNotReady):self.request()
            self.db.devices.replace_one({'_id':DEVICE},old)
        self.time+=timedelta(seconds=15)
        with self.assertRaises(DeviceNotReady):self.request()

    def test_permissions_consent_and_draft(self):
        self.db.users.update_one({'_id':OPERATOR},{'$set':{'enabled':False}})
        with self.assertRaises(AccessDenied):self.request()
        self.db.users.update_one({'_id':OPERATOR},{'$set':{'enabled':True}})
        self.records.update_patient(self.operator,PATIENT_A,1,consent_granted=False)
        with self.assertRaises(InvalidState):self.request()
        with self.assertRaises(AccessDenied):self.service.create_request({'role':'admin'},ASSESSMENT_A,DEVICE,self.op())

    def test_worker_retry_same_payload_backoff_and_no_personal_data(self):
        request=self.request();publisher=Publisher(fail=True)
        self.service.tick(publisher)
        self.time+=timedelta(seconds=1);self.service.tick(publisher)
        self.assertEqual(len([c for c in publisher.calls if c[1]['type']=='start']),1)
        self.time+=timedelta(seconds=1);self.service.tick(publisher)
        starts=[c for c in publisher.calls if c[1]['type']=='start']
        self.assertEqual(starts[0],starts[1])
        self.assertEqual(starts[0][2],{'qos':1,'retain':False})
        for private in ('site_id','patient_id','assessment_id','actor_id','answers','display_name'):
            self.assertNotIn(private,starts[0][1])
        self.assertEqual(self.service.get_request(self.operator,request['_id'])['state'],'dispatched')

    def test_projection_loss_repaired_without_new_identity(self):
        request=self.request();original=self.db.measurement_outbox.find_one({'_id':request['start_command_id']})
        self.db.measurement_outbox.delete_one({'_id':original['_id']})
        service=MeasurementService(self.records);publisher=Publisher();service.tick(publisher)
        start=next(c[1] for c in publisher.calls if c[1]['type']=='start')
        self.assertEqual(start,original['payload'])
        self.assertEqual(self.db.measurement_requests.count_documents({}),1)

    def test_worker_crash_after_claim_reclaims_after_five_seconds(self):
        request=self.request()
        self.db.measurement_outbox.update_one({'_id':request['start_command_id']},{'$set':{
            'state':'inflight','claim_token':'dead-worker','claim_until':self.time+timedelta(seconds=5)}})
        publisher=Publisher();self.service.tick(publisher);self.assertFalse(publisher.calls)
        self.time+=timedelta(seconds=5);self.service.tick(publisher)
        self.assertEqual(len(publisher.calls),1)

    def test_missing_request_restores_only_as_reconciling(self):
        request=self.request();self.db.measurement_requests.delete_one({'_id':request['_id']})
        publisher=Publisher();self.service.tick(publisher)
        restored=self.service.get_request(self.operator,request['_id'])
        self.assertEqual(restored['state'],'reconciling')
        self.assertFalse(any(c[1]['type']=='start' for c in publisher.calls))

    def test_expired_start_does_not_unlock_without_new_proof(self):
        request=self.request();self.time+=timedelta(seconds=31)
        publisher=Publisher();self.service.tick(publisher)
        self.assertFalse(any(c[1]['type']=='start' for c in publisher.calls))
        self.assertEqual(self.db.device_leases.find_one({'_id':DEVICE})['owner_request'],request['_id'])
        self.assertEqual(self.service.get_request(self.operator,request['_id'])['state'],'reconciling')

    def test_offline_maintenance_does_not_claim_or_fake_publish(self):
        request=self.request();self.time+=timedelta(seconds=31)
        self.assertEqual(self.service.tick(None),0)
        self.assertEqual(self.service.get_request(self.operator,request['_id'])['state'],'reconciling')
        job=self.db.measurement_outbox.find_one({'type':'query','state':'pending'})
        self.assertIsNone(job['first_attempt_at']);self.assertEqual(job['attempts'],0)
        with self.assertRaises(InvalidState):self.observe(job)

    def test_idle_before_start_deadline_does_not_release(self):
        request=self.request();job=self.service.probe_device(self.operator,DEVICE)
        self.service.tick(Publisher())
        self.assertEqual(self.observe(job),'reconciling')
        self.assertEqual(self.db.device_leases.find_one({'_id':DEVICE})['owner_request'],request['_id'])

    def test_lease_deadline_with_accepted_request_stays_locked(self):
        request=self.request()
        self.db.measurement_requests.update_one({'_id':request['_id']},{'$set':{'start_acknowledged':True,'device_state':'acquiring'}})
        self.time+=timedelta(seconds=601);job=self.reconcile_query()
        self.assertEqual(self.observe(job,last_fence=request['fence']),'reconciling')
        self.assertEqual(self.db.device_leases.find_one({'_id':DEVICE})['owner_request'],request['_id'])

    def test_peer_operator_cannot_cancel_or_revoked_actor_replay(self):
        operation=self.op();request=self.request(operation=operation)
        peer='usr_'+'b'*32
        self.db.users.insert_one({'_id':peer,'login':'peer','enabled':True,'memberships':[{'site_id':SITE,'role':'operator'}]})
        with self.assertRaises(AccessDenied):self.service.cancel_request(Actor(peer,SITE),request['_id'])
        self.db.users.update_one({'_id':OPERATOR},{'$set':{'enabled':False}})
        with self.assertRaises(AccessDenied):self.request(operation=operation)

    def test_never_accepted_expired_query_can_safely_release_and_fence_increases(self):
        first=self.request();self.time+=timedelta(seconds=31);job=self.reconcile_query()
        self.assertEqual(self.observe(job),'released_not_started')
        self.assertEqual(self.service.get_request(self.operator,first['_id'])['state'],'expired')
        second=self.request(ASSESSMENT_B)
        self.assertGreater(second['fence'],first['fence']);self.assertNotEqual(second['lease_token'],first['lease_token'])

    def test_untrusted_clock_or_device_advanced_fence_cannot_prove_never_started(self):
        request=self.request();self.time+=timedelta(seconds=31);job=self.reconcile_query()
        self.assertEqual(self.observe(job,clock_synced=False),'reconciling')
        self.assertEqual(self.db.device_leases.find_one({'_id':DEVICE})['owner_request'],request['_id'])
        job=self.service.probe_device(self.operator,DEVICE);self.service.tick(Publisher())
        self.assertEqual(self.observe(job,last_fence=request['fence']),'reconciling')

    def test_active_snapshot_stops_start_retry_but_does_not_assign_session(self):
        request=self.request();job=self.service.probe_device(self.operator,DEVICE)
        self.service.tick(Publisher())
        self.observe(job,phase='busy',active_request_id=request['_id'],active_fence=request['fence'],last_fence=request['fence'])
        updated=self.service.get_request(self.operator,request['_id'])
        self.assertTrue(updated['start_acknowledged']);self.assertIsNone(updated['session_id'])
        self.assertEqual(self.db.device_leases.find_one({'_id':DEVICE})['owner_request'],request['_id'])

    def test_terminal_alone_is_not_finalized_but_trusted_data04_finalization_can_release(self):
        request=self.request();self.time+=timedelta(seconds=31)
        self.db.measurement_requests.update_one({'_id':request['_id']},{'$set':{
            'state':'failed','device_state':'failed','start_acknowledged':True}})
        job=self.reconcile_query()
        self.assertEqual(self.observe(job,last_fence=request['fence']),'reconciling')
        self.db.measurement_requests.update_one({'_id':request['_id']},{'$set':{'finalized':True,'metadata_finalized':True}})
        job=self.service.probe_device(self.operator,DEVICE);self.service.tick(Publisher())
        self.assertEqual(self.observe(job,last_fence=request['fence']),'released_finalized')

    def test_cancel_is_idempotent_and_does_not_falsely_complete(self):
        request=self.request()
        self.service.cancel_request(self.operator,request['_id']);self.service.cancel_request(self.operator,request['_id'])
        publisher=Publisher();self.service.tick(publisher)
        self.assertEqual(len([c for c in publisher.calls if c[1]['type']=='cancel']),1)
        self.assertFalse(any(c[1]['type']=='start' for c in publisher.calls))
        self.assertEqual(self.service.get_request(self.operator,request['_id'])['state'],'reconciling')
        self.time+=timedelta(seconds=31);job=self.reconcile_query()
        self.assertEqual(self.observe(job),'released_not_started')
        self.assertEqual(self.service.get_request(self.operator,request['_id'])['state'],'cancelled')

    def test_stale_duplicate_conflicting_and_regressed_observations(self):
        job=self.service.probe_device(self.operator,DEVICE);self.service.tick(Publisher())
        self.observe(job,last_fence=5)
        self.assertEqual(self.observe(job,last_fence=5),'duplicate')
        with self.assertRaises(RecordConflict):self.observe(job,last_fence=6)
        self.time+=timedelta(seconds=15)
        with self.assertRaises(InvalidState):self.observe(job,last_fence=5)
        newer=self.service.probe_device(self.operator,DEVICE);self.service.tick(Publisher())
        with self.assertRaises(RecordConflict):self.observe(newer,last_fence=0)

    def test_fast_reply_during_publish_not_overwritten(self):
        job=self.service.probe_device(self.operator,DEVICE)
        publisher=Publisher(callback=lambda message:self.observe(job) if message['type']=='query' else None)
        self.service.tick(publisher)
        self.assertEqual(self.db.measurement_outbox.find_one({'_id':job['_id']})['state'],'responded')

    def test_tampered_outbox_is_never_published(self):
        request=self.request()
        self.db.measurement_outbox.update_one({'_id':request['start_command_id']},{'$set':{'payload.fence':99}})
        publisher=Publisher();self.service.tick(publisher)
        self.assertFalse(publisher.calls)
        self.assertEqual(self.db.measurement_outbox.find_one({'_id':request['start_command_id']})['state'],'conflict')

    def test_authorization_withdrawal_suppresses_start_and_raw_is_untouched(self):
        self.db.raw_inbox.insert_one({'_id':'late-raw','session_id':'legacy-session','data':{'ir':[80000]}})
        before=copy.deepcopy(list(self.db.raw_inbox.find()))
        request=self.request()
        self.records.update_patient(self.operator,PATIENT_A,1,consent_granted=False)
        publisher=Publisher();self.service.tick(publisher)
        self.assertFalse(any(c[1]['type']=='start' for c in publisher.calls))
        self.assertTrue(self.service.get_request(self.operator,request['_id'])['cancel_requested'])
        self.assertEqual(list(self.db.raw_inbox.find()),before)

    def test_collector_opt_in_query_route_no_metadata_ack(self):
        client,store,monitor=Mock(),Mock(),Mock();measurement=Mock()
        configure_callbacks(client,store,monitor,measurement=measurement)
        client.on_connect(client,None,None,SimpleNamespace(is_failure=False),None)
        self.assertIn('iot/+/measurement_status',[c.args[0] for c in client.subscribe.call_args_list])
        message=SimpleNamespace(topic=f'iot/{DEVICE}/measurement_status',payload=b'{"type":"device_status"}',retain=False,qos=1,mid=1)
        client.on_message(client,None,message);measurement.record_device_observation.assert_called_once()
        message.payload=b'{"type":"measurement_status"}'
        client.on_message(client,None,message)
        self.assertEqual(measurement.record_device_observation.call_count,1)
        client.publish.assert_not_called();store.save_raw.assert_not_called()

if __name__=='__main__':unittest.main()
