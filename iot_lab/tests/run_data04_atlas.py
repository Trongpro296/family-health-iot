"""Explicit DATA-04 test: real Atlas transactions, synthetic data, no MQTT I/O."""
import copy,json,sys
from datetime import datetime,timedelta,timezone
from pathlib import Path
from unittest.mock import patch
from urllib.parse import urlsplit
from uuid import uuid4
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import config
from health_records import Actor,HealthRecords
from health_records_demo import seed_demo,SITE,ADMIN,OPERATOR
from measurement_service import MeasurementService
from measurement_status import MeasurementStatus
from measurement_contract import status_digest,samples_digest
from model import validate
from storage import MongoStore
from test_firmware_contract import packet
from run_data03_atlas import FakePublisher

TARGET='signal_lab_home_test'

def main():
    if '--run' not in sys.argv:raise ValueError('explicit_run_flag_required')
    if urlsplit(config.MONGO_URI).hostname!='iot-home.rng9s6g.mongodb.net':raise ValueError('unexpected_cluster')
    store=MongoStore(database=TARGET);passed=[]
    now=[datetime.now(timezone.utc).replace(microsecond=0)]
    records=HealthRecords(store.db,clock=lambda:now[0]);service=MeasurementService(records)
    statuses=MeasurementStatus(service);publisher=FakePublisher()
    device='TEST-D04-'+uuid4().hex[:8];boot='boot_'+uuid4().hex
    session_id=device+'-sessionA';operator=Actor(OPERATOR,SITE);admin=Actor(ADMIN,SITE)
    try:
        assert store.db.name==TARGET
        records.setup();seed_demo(records);service.setup();statuses.setup();statuses.setup()
        service.register_device(admin,device)
        def query_idle(fence):
            job=service.probe_device(operator,device);service.tick(publisher)
            snapshot={'schema_version':1,'type':'device_status','device_id':device,'command_id':job['_id'],
                'boot_id':boot,'active_request_id':None,'active_fence':None,'last_fence':fence,
                'phase':'idle','raw_pending':0,'metadata_pending':0,'clock_synced':True,'uptime_ms':1000}
            return service.record_device_observation(f'iot/{device}/measurement_status',snapshot)
        query_idle(0)
        assessments=[]
        for label in ('A','B'):
            person=records.create_patient(operator,display_name='DEMO DATA04 '+label,consent_granted=True,is_demo=True)
            a=records.create_assessment(operator,person['_id'],reason='DEMO DATA04 status identity')
            assessments.append(records.submit_assessment(operator,a['_id'],1))
        request=service.create_request(operator,assessments[0]['_id'],device,'op_'+uuid4().hex)
        def status(r,sid,**changes):
            s={'schema_version':1,'type':'measurement_status','device_id':device,'request_id':r['_id'],
                'lease_token':r['lease_token'],'fence':r['fence'],'boot_id':boot,'revision':1,'session_id':sid,
                'state':'accepted','reason':'none','sample_count':0,'samples_sha256':None,
                'clock_synced':True,'reported_at_s':int(now[0].timestamp()),'uptime_ms':1000,**changes}
            s['digest']=status_digest(s);return s
        def ingest(s):return statuses.ingest_status(f'iot/{device}/measurement_status',s)
        # Abort after assignment insert. Inbox/request/assignment must all roll back.
        before=service.get_request(operator,request['_id'])
        with patch.object(service,'_system_audit',side_effect=RuntimeError('injected_abort')):
            try:ingest(status(request,session_id))
            except RuntimeError:pass
            else:raise AssertionError('expected_transaction_abort')
        assert service.get_request(operator,request['_id'])==before
        assert store.db.measurement_status_inbox.count_documents({'device_id':device})==0
        assert store.db.session_assignments.count_documents({'device_id':device})==0
        assert store.db.measurement_metadata_acks.count_documents({'payload.device_id':device})==0
        passed.append('real_transaction_abort_rolls_back_inbox_assignment_request_ack')
        red=[70000+i%17 for i in range(1500)];ir=[80000+i%23 for i in range(1500)]
        terminal=status(request,session_id,state='complete',revision=5,sample_count=1500,
                        samples_sha256=samples_digest(red,ir))
        assert not ingest(terminal)['finalized']
        key=statuses.session_key(device,session_id)
        assert store.db.session_assignments.find_one({'_id':key})['raw_state']=='waiting_raw'
        for batch in range(1,31):
            p=packet(batch);start=(batch-1)*50
            p.update(device_id=device,session_id=session_id,red=red[start:start+50],ir=ir[start:start+50])
            store.save_raw(validate(json.dumps(p),f'iot/{device}/raw',now[0]))
            if batch==29:
                statuses.note_raw(device,session_id)
                assert store.db.session_assignments.find_one({'_id':key})['raw_state']=='waiting_raw'
        raw_query={'meta.device_id':device,'session_id':session_id}
        raw_before=copy.deepcopy(list(store.db.raw_inbox.find(raw_query).sort('_id')))
        statuses.reconcile_pending()
        assignment=store.db.session_assignments.find_one({'_id':key})
        assert assignment['raw_state']=='verified' and assignment['patient_id']==assessments[0]['patient_id']
        assert service.get_request(operator,request['_id'])['state']=='analyzing'
        assert not service.get_request(operator,request['_id'])['metadata_finalized']
        passed.append('complete_before_raw_waits_for_all_30_batches_and_sha256')
        assert not ingest(terminal)['finalized']
        ingest(status(request,session_id))
        assert service.get_request(operator,request['_id'])['last_revision']==5
        assert store.db.session_assignments.count_documents({'request_id':request['_id']})==1
        statuses.flush_acks(publisher,limit=100)
        own_acks=[m for m in publisher.messages if m[0]==f'iot/{device}/measurement_status_ack']
        assert own_acks and all(not m[1]['finalized'] for m in own_acks)
        assert all(m[2]=={'qos':1,'retain':False} for m in own_acks)
        passed.append('duplicate_and_stale_status_ack_without_rollback_or_early_finalization')
        # DATA-05 is not implemented: cancel this synthetic acquisition to close it.
        service.cancel_request(operator,request['_id']);statuses.note_raw(device,session_id)
        assert statuses.queue_current_ack(request['_id'])['finalized']
        statuses.flush_acks(publisher,limit=100)
        assert query_idle(request['fence'])=='released_finalized'
        assert ingest(terminal)['finalized']
        passed.append('durable_cancel_final_ack_then_fresh_query_releases_lease')
        second=service.create_request(operator,assessments[1]['_id'],device,'op_'+uuid4().hex)
        failed=status(second,device+'-sessionB',state='failed',reason='interrupted',revision=3)
        assert ingest(failed)['finalized']
        statuses.note_raw(device,session_id)
        assert store.db.session_assignments.find_one({'_id':key})['patient_id']==assessments[0]['patient_id']
        assert store.db.session_assignments.find_one({'request_id':second['_id']})['patient_id']==assessments[1]['patient_id']
        statuses.flush_acks(publisher,limit=100)
        assert query_idle(second['fence'])=='released_finalized'
        assert list(store.db.raw_inbox.find(raw_query).sort('_id'))==raw_before
        assert store.db.device_leases.find_one({'_id':device})['owner_request'] is None
        passed.append('second_person_identity_isolation_raw_unchanged_test_device_closed')
        report={'at':datetime.now(timezone.utc).isoformat(),'database':TARGET,'synthetic_only':True,
            'mqtt':'fake_publisher_no_network','device_id':device,'passed':passed,
            'simulated_clock_for_deadlines':True,'live_device_controlled':False,
            'successful_result_finalization':'deferred_to_DATA05'}
        path=Path(__file__).resolve().parents[1]/'data/data04-atlas-check.json'
        path.write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
        print(json.dumps(report))
    finally:store.client.close()

if __name__=='__main__':
    try:main()
    except Exception as exc:
        print(json.dumps({'data04_test_failed':type(exc).__name__,'code':getattr(exc,'code',None),'database':TARGET}))
        raise SystemExit(1)
