"""DATA-05 real Atlas transactions. Synthetic records; fake MQTT only."""
import copy,json,sys
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime,timedelta,timezone
from pathlib import Path
from unittest.mock import patch
from urllib.parse import urlsplit
from uuid import uuid4
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import config
from storage import MongoStore
from health_records import Actor,HealthRecords
from health_records_demo import seed_demo,SITE,ADMIN,OPERATOR
from measurement_service import MeasurementService
from measurement_status import MeasurementStatus
from measurement_results import MeasurementResults
from measurement_contract import status_digest,samples_digest
from model import validate
from test_ppg_reference import pulses
from test_firmware_contract import packet
from run_data03_atlas import FakePublisher

TARGET='signal_lab_home_test'

def main():
    if '--run' not in sys.argv:raise ValueError('explicit_run_flag_required')
    if urlsplit(config.MONGO_URI).hostname!='iot-home.rng9s6g.mongodb.net':raise ValueError('unexpected_cluster')
    store=MongoStore(database=TARGET);passed=[];now=[datetime.now(timezone.utc).replace(microsecond=0)]
    device='TEST-D05-'+uuid4().hex[:8];boot='boot_'+uuid4().hex;session_id=device+'-sessionA'
    records=HealthRecords(store.db,clock=lambda:now[0]);service=MeasurementService(records)
    statuses=MeasurementStatus(service);worker=MeasurementResults(statuses);publisher=FakePublisher()
    admin=Actor(ADMIN,SITE);operator=Actor(OPERATOR,SITE)
    try:
        assert store.db.name==TARGET
        records.setup();seed_demo(records);service.setup();statuses.setup();worker.setup();worker.setup()
        service.register_device(admin,device)
        def idle(fence):
            job=service.probe_device(operator,device);service.tick(publisher)
            message={'schema_version':1,'type':'device_status','device_id':device,'command_id':job['_id'],
                'boot_id':boot,'active_request_id':None,'active_fence':None,'last_fence':fence,
                'phase':'idle','raw_pending':0,'metadata_pending':0,'clock_synced':True,'uptime_ms':1000}
            return service.record_device_observation(f'iot/{device}/measurement_status',message)
        idle(0)
        person=records.create_patient(operator,display_name='DEMO DATA05',consent_granted=True,is_demo=True)
        a=records.create_assessment(operator,person['_id'],reason='DEMO DATA05 atomic results')
        records.submit_assessment(operator,a['_id'],1)
        request=service.create_request(operator,a['_id'],device,'op_'+uuid4().hex);rid=request['_id']
        raw,_=pulses();red=raw['red'].astype(int).tolist();ir=raw['ir'].astype(int).tolist()
        terminal={'schema_version':1,'type':'measurement_status','device_id':device,'request_id':rid,
            'lease_token':request['lease_token'],'fence':request['fence'],'boot_id':boot,'revision':5,
            'session_id':session_id,'state':'complete','reason':'none','sample_count':1500,
            'samples_sha256':samples_digest(red,ir),'clock_synced':True,'reported_at_s':int(now[0].timestamp()),'uptime_ms':15000}
        terminal['digest']=status_digest(terminal)
        statuses.ingest_status(f'iot/{device}/measurement_status',terminal)
        for batch in range(1,31):
            p=packet(batch);start=(batch-1)*50
            p.update(device_id=device,session_id=session_id,red=red[start:start+50],ir=ir[start:start+50])
            store.save_raw(validate(json.dumps(p),f'iot/{device}/raw',now[0]))
            if batch==29:
                statuses.note_raw(device,session_id)
                assert worker.tick(request_id=rid)==0
                assert store.db.assessment_results.count_documents({'request_id':rid})==0
        statuses.note_raw(device,session_id)
        raw_query={'meta.device_id':device,'session_id':session_id}
        raw_before=copy.deepcopy(list(store.db.raw_inbox.find(raw_query).sort('_id')))
        passed.append('incomplete_29_batches_never_finalized')
        worker.enqueue_pending(request_id=rid)
        with patch.object(service,'_system_audit',side_effect=RuntimeError('injected_abort')):
            assert worker.run_one(request_id=rid) is None
        assert store.db.assessment_results.count_documents({'request_id':rid})==0
        assert not service.get_request(operator,rid)['metadata_finalized']
        assert not store.db.measurement_metadata_acks.find_one({'payload.request_id':rid})['payload']['finalized']
        assert not store.db.session_assignments.find_one({'request_id':rid}).get('analysis_activity_version')
        passed.append('audit_abort_rolls_back_result_pointers_assignment_and_final_ack')
        now[0]+=timedelta(seconds=2)
        with ThreadPoolExecutor(max_workers=2) as pool:
            outcomes=list(pool.map(lambda _:worker.run_one(request_id=rid),range(2)))
        assert sum(r is not None for r in outcomes)==1
        first=store.db.assessment_results.find_one({'request_id':rid})
        assert first['outcome']=='usable' and first['revision']==1
        assert abs(first['metrics']['bpm']['value']-80)<2 and first['clinical_level'] is None
        assert first['measured_at'] is None and first['time_confidence']=='unknown'
        assert worker.tick(request_id=rid)==0
        assert store.db.assessment_results.count_documents({'request_id':rid})==1
        assert store.db.analysis_jobs.find_one({'request_id':rid})['state']=='done'
        assert store.db.assessments.find_one({'_id':a['_id']})['current_result_id']==first['_id']
        statuses.flush_acks(publisher,status=terminal)
        ack=[m for m in publisher.messages if m[0]==f'iot/{device}/measurement_status_ack'][-1]
        assert ack[1]['finalized'] and ack[2]=={'qos':1,'retain':False}
        assert idle(request['fence'])=='released_finalized'
        passed.append('two_workers_single_result_then_durable_final_ack_and_query_release')
        second_worker=MeasurementResults(statuses,quality_profile='experimental')
        second_worker.request_reanalysis(admin,rid)
        assert second_worker.tick(request_id=rid)==1
        second=store.db.assessment_results.find_one({'request_id':rid,'revision':2})
        assert second['previous_result_id']==first['_id'] and second['algorithm_version']!=first['algorithm_version']
        assert store.db.assessment_results.find_one({'_id':first['_id']})==first
        assert not second_worker.get_result(operator,first['_id'])['is_current']
        assert second_worker.get_result(operator,second['_id'])['selected_for_assessment']
        assert store.db.assessment_results.count_documents({'request_id':rid})==2
        passed.append('explicit_new_algorithm_revision_preserves_immutable_old_snapshot')
        assert list(store.db.raw_inbox.find(raw_query).sort('_id'))==raw_before
        # Simulate TTL removal of these exact synthetic batches, never real raw.
        removed=store.db.raw_inbox.delete_many(raw_query)
        assert removed.deleted_count==30
        archived=second_worker.get_result(operator,second['_id'])
        assert not archived['raw_available'] and not archived['can_recompute']
        assert archived['metrics']==second['metrics'] and archived['is_current']
        assert store.db.device_leases.find_one({'_id':device})['owner_request'] is None
        passed.append('raw_unchanged_until_explicit_synthetic_ttl_simulation_snapshot_survives')
        report={'at':datetime.now(timezone.utc).isoformat(),'database':TARGET,'synthetic_only':True,
            'mqtt':'fake_publisher_no_network','device_id':device,'passed':passed,'live_device_controlled':False,
            'simulated_clock_for_deadlines':True,'raw_ttl_simulated':'deleted_only_this_device_session_test_raw',
            'result_revisions':2,'profiles':['strict','experimental']}
        (Path(__file__).resolve().parents[1]/'data/data05-atlas-check.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
        print(json.dumps(report))
    finally:store.client.close()

if __name__=='__main__':
    try:main()
    except Exception as exc:
        print(json.dumps({'data05_test_failed':type(exc).__name__,'code':getattr(exc,'code',None),'database':TARGET}))
        raise SystemExit(1)
