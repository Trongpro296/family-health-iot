"""Explicit DATA-03 Atlas integration. Real DB, fake MQTT publisher only."""
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime,timedelta,timezone
import json,sys
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
from urllib.parse import urlsplit
from uuid import uuid4
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import config
from storage import MongoStore
from health_records import Actor,HealthRecords
from health_records_demo import seed_demo,SITE,ADMIN,OPERATOR
from measurement_service import MeasurementService,DeviceBusy

TARGET='signal_lab_home_test'

class FakePublisher:
    def __init__(self):self.messages=[]
    def publish(self,topic,payload,**kwargs):
        self.messages.append((topic,json.loads(payload),kwargs))
        return SimpleNamespace(rc=0)

def main():
    if '--run' not in sys.argv:raise ValueError('explicit_run_flag_required')
    if urlsplit(config.MONGO_URI).hostname!='iot-home.rng9s6g.mongodb.net':raise ValueError('unexpected_cluster')
    store=MongoStore(database=TARGET);passed=[]
    now=[datetime.now(timezone.utc).replace(microsecond=0)]
    records=HealthRecords(store.db,clock=lambda:now[0])
    service=MeasurementService(records);publisher=FakePublisher()
    device='TEST-D03-'+uuid4().hex[:8];boot='boot_'+uuid4().hex
    admin=Actor(ADMIN,SITE);operator=Actor(OPERATOR,SITE)
    try:
        records.setup();seed_demo(records);service.setup();service.setup()
        service.register_device(admin,device)
        def snapshot(job):
            return {'schema_version':1,'type':'device_status','device_id':device,'command_id':job['_id'],
                'boot_id':boot,'active_request_id':None,'active_fence':None,'last_fence':0,
                'phase':'idle','raw_pending':0,'metadata_pending':0,'clock_synced':True,'uptime_ms':1000}
        job=service.probe_device(operator,device);service.tick(publisher)
        service.record_device_observation(f'iot/{device}/measurement_status',snapshot(job))
        assessments=[]
        for label in ('A','B'):
            patient=records.create_patient(operator,display_name='DEMO DATA03 '+label,consent_granted=True,is_demo=True)
            a=records.create_assessment(operator,patient['_id'],reason='DEMO DATA03 lease check')
            assessments.append(records.submit_assessment(operator,a['_id'],1))
        passed.append('provision_probe_and_independent_assessments')
        operations=['op_'+uuid4().hex,'op_'+uuid4().hex]
        def create(i):
            try:return service.create_request(operator,assessments[i]['_id'],device,operations[i])
            except DeviceBusy:return None
        with ThreadPoolExecutor(max_workers=2) as pool:outcomes=list(pool.map(create,(0,1)))
        winners=[r for r in outcomes if r]
        assert len(winners)==1
        winner=winners[0];win_index=outcomes.index(winner);loser=1-win_index
        assert store.db.measurement_requests.count_documents({'device_id':device})==1
        again=service.create_request(operator,assessments[win_index]['_id'],device,operations[win_index])
        assert again['_id']==winner['_id']
        passed.append('real_concurrent_lease_cas_and_operation_idempotency')
        service.tick(publisher)
        starts=[m for m in publisher.messages if m[1]['type']=='start' and m[1]['device_id']==device]
        assert len(starts)==1 and starts[0][2]=={'qos':1,'retain':False}
        assert not {'patient_id','answers','site_id','display_name'}.intersection(starts[0][1])
        passed.append('fake_mqtt_publish_no_personal_data')
        service.cancel_request(operator,winner['_id']);service.cancel_request(operator,winner['_id'])
        service.tick(publisher)
        assert service.get_request(operator,winner['_id'])['state']=='reconciling'
        now[0]+=timedelta(seconds=31);service.tick(publisher)
        lease=store.db.device_leases.find_one({'_id':device})
        query=store.db.measurement_outbox.find_one({'_id':lease['query_id']})
        result=service.record_device_observation(f'iot/{device}/measurement_status',snapshot(query))
        assert result=='released_not_started'
        assert service.get_request(operator,winner['_id'])['state']=='cancelled'
        passed.append('cancel_expiry_fresh_negative_proof_release')
        before=store.db.device_leases.find_one({'_id':device})
        with patch.object(records,'_audit',side_effect=RuntimeError('injected_abort')):
            try:
                service.create_request(operator,assessments[loser]['_id'],device,'op_'+uuid4().hex)
                raise AssertionError('expected_rollback')
            except RuntimeError:pass
        after=store.db.device_leases.find_one({'_id':device})
        assert before==after
        assert store.db.measurement_requests.count_documents({'device_id':device})==1
        assert records.get_assessment(operator,assessments[loser]['_id'])['status']=='submitted'
        passed.append('request_lease_assessment_audit_atomic_rollback')
        second=service.create_request(operator,assessments[loser]['_id'],device,'op_'+uuid4().hex)
        assert second['fence']>winner['fence'] and second['lease_token']!=winner['lease_token']
        # Close this synthetic request too; leave no owned test device behind.
        service.cancel_request(operator,second['_id'])
        now[0]+=timedelta(seconds=31);service.tick(publisher)
        lease=store.db.device_leases.find_one({'_id':device})
        query=store.db.measurement_outbox.find_one({'_id':lease['query_id']})
        assert service.record_device_observation(f'iot/{device}/measurement_status',snapshot(query))=='released_not_started'
        passed.append('fence_increases_and_test_device_closed')
        report={'at':datetime.now(timezone.utc).isoformat(),'database':TARGET,'synthetic_only':True,
            'mqtt':'fake_publisher_no_network','device_id':device,'passed':passed,
            'simulated_clock_for_deadlines':True,'live_device_controlled':False}
        path=Path(__file__).resolve().parents[1]/'data/data03-atlas-check.json'
        path.write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
        print(json.dumps(report))
    finally:store.client.close()

if __name__=='__main__':
    try:main()
    except Exception as exc:
        print(json.dumps({'data03_test_failed':type(exc).__name__,'code':getattr(exc,'code',None),'database':TARGET}))
        raise SystemExit(1)
