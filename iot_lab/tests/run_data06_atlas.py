"""DATA-06 Atlas proof. Fixed test DB; synthetic accounts, profiles and raw only."""
import copy,json,sys
from datetime import datetime,timedelta,timezone
from pathlib import Path
from unittest.mock import patch
from urllib.parse import urlsplit
from uuid import uuid4
from pymongo.errors import CollectionInvalid
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import config
from storage import MongoStore
from health_records import HealthRecords,AccessDenied,RecordNotFound
from health_auth import HealthAuth
from health_api import HealthAPI
from health_governance import HealthGovernance
from health_lifecycle import HealthLifecycle
from measurement_service import MeasurementService
from measurement_status import MeasurementStatus
from measurement_results import MeasurementResults
from measurement_contract import samples_digest,status_digest
from data_tombstones import DeletedData
from model import validate
from test_ppg_reference import pulses
from test_firmware_contract import packet
from run_data03_atlas import FakePublisher

TARGET='signal_lab_home_test'
PASSWORD='DATA06-synthetic-test-only-password-2026'

def main():
    if '--run' not in sys.argv:raise ValueError('explicit_run_flag_required')
    if urlsplit(config.MONGO_URI).hostname!='iot-home.rng9s6g.mongodb.net':raise ValueError('unexpected_cluster')
    store=MongoStore(database=TARGET);db=store.db;passed=[];sites=[]
    now=[datetime.now(timezone.utc).replace(microsecond=0)]
    records=HealthRecords(db,clock=lambda:now[0]);site='site_'+uuid4().hex;sites.append(site)
    device='TEST-D06-'+uuid4().hex[:8];boot='boot_'+uuid4().hex;publisher=FakePublisher()
    try:
        assert db.name==TARGET
        records.setup()
        for name in ('raw_timeseries','processed_timeseries'):
            try:db.create_collection(name,timeseries={'timeField':'ts','metaField':'meta','granularity':'seconds'},expireAfterSeconds=7*86400)
            except CollectionInvalid:pass
            assert list(db.list_collections(filter={'name':name}))[0]['options'].get('timeseries')
        db.sites.insert_one({'_id':site,'schema_version':1,'code':device,'display_name':'DEMO DATA06','enabled':True})
        auth=HealthAuth(records,site);auth.setup();admin_login='admin_'+uuid4().hex[:12];op_login='operator_'+uuid4().hex[:12]
        auth.bootstrap_admin(admin_login,PASSWORD)
        admin=auth.resolve(auth.login(admin_login,PASSWORD));auth.create_user(admin,op_login,PASSWORD)
        op_token=auth.login(op_login,PASSWORD);operator=auth.resolve(op_token)
        api=HealthAPI(db,site,clock=lambda:now[0])
        auth.logout(op_token)
        try:api.call(op_token,'patients.list');raise AssertionError('logged_out_token_accepted')
        except AccessDenied:pass
        op_token=auth.login(op_login,PASSWORD);operator=auth.resolve(op_token)
        passed.append('real_login_logout_hashed_tokens_and_server_site_scope')
        other_site='site_'+uuid4().hex;sites.append(other_site)
        db.sites.insert_one({'_id':other_site,'schema_version':1,'code':device+'-OTHER','enabled':True})
        other=HealthAuth(records,other_site);other.setup();other_login='other_'+uuid4().hex[:12]
        other.bootstrap_admin(other_login,PASSWORD);other_token=other.login(other_login,PASSWORD)
        other_api=HealthAPI(db,other_site,clock=lambda:now[0])
        a=records.create_patient(operator,display_name='DEMO A <script>test</script>',consent_granted=True,is_demo=True)
        b=records.create_patient(operator,display_name='DEMO B <img src=x>',consent_granted=True,is_demo=True)
        visits=[]
        for patient in (a,b):
            visit=records.create_assessment(operator,patient['_id'],reason='DEMO DATA06',notes='<script>synthetic</script>')
            visits.append(records.submit_assessment(operator,visit['_id'],1))
        try:other_api.call(other_token,'patients.get',patient_id=a['_id']);raise AssertionError('cross_site_read')
        except RecordNotFound:pass
        try:api.call(other_token,'patients.list');raise AssertionError('cross_site_token')
        except AccessDenied:pass
        passed.append('authorized_other_site_cannot_read_patient_or_reuse_token')
        service=MeasurementService(records);service.setup();service.register_device(admin,device)
        statuses=MeasurementStatus(service);statuses.setup();results=MeasurementResults(statuses);results.setup()
        gov=HealthGovernance(results);life=HealthLifecycle(gov);life.setup()
        def idle(fence):
            job=service.probe_device(operator,device);service.tick(publisher)
            return service.record_device_observation(f'iot/{device}/measurement_status',{
                'schema_version':1,'type':'device_status','device_id':device,'command_id':job['_id'],'boot_id':boot,
                'active_request_id':None,'active_fence':None,'last_fence':fence,'phase':'idle','raw_pending':0,
                'metadata_pending':0,'clock_synced':True,'uptime_ms':1000})
        raw,_=pulses();red=raw['red'].astype(int).tolist();ir=raw['ir'].astype(int).tolist()
        idle(0)
        def measure(assessment,fence):
            request=service.create_request(operator,assessment,device,'op_'+uuid4().hex)
            sid=device+'-'+uuid4().hex[:8];saved=[]
            for batch in range(1,31):
                p=packet(batch);start=(batch-1)*50
                p.update(device_id=device,session_id=sid,red=red[start:start+50],ir=ir[start:start+50])
                row=validate(json.dumps(p),f'iot/{device}/raw',now[0]);store.save_raw(row);saved.append(row)
                db.raw_timeseries.insert_one({**row,'batch_id':row['_id']})
            pkey='processed-'+uuid4().hex
            db.processed_timeseries.insert_one({'ts':now[0],'meta':{'device_id':device},'session_id':sid,
                'batch_id':pkey,'frame':[{'t':0,'ir':0.1}],'data':{'sample_start_index':0}})
            db.processed_registry.insert_one({'_id':pkey,'input_hash':'synthetic','expires_at':now[0]+timedelta(days=7)})
            status={'schema_version':1,'type':'measurement_status','device_id':device,'request_id':request['_id'],
                'lease_token':request['lease_token'],'fence':request['fence'],'boot_id':boot,'revision':5,
                'session_id':sid,'state':'complete','reason':'none','sample_count':1500,'samples_sha256':samples_digest(red,ir),
                'clock_synced':True,'reported_at_s':int(now[0].timestamp()),'uptime_ms':15000}
            status['digest']=status_digest(status);statuses.ingest_status(f'iot/{device}/measurement_status',status)
            assert results.tick(request_id=request['_id'])==1
            statuses.flush_acks(publisher,status=status);assert idle(fence)=='released_finalized'
            return request,sid,saved,status
        request,sid,saved,status=measure(visits[0]['_id'],1);rid=request['_id']
        old_result=db.assessment_results.find_one({'request_id':rid});binding=db.session_assignments.find_one({'request_id':rid})
        raw_before=list(db.raw_inbox.find({'meta.device_id':device,'session_id':sid}).sort('_id'))
        def correct():return gov.correct_assignment(admin,device,sid,visits[1]['_id'],1,
            reason='operator_identification_error',evidence_ref='evd_'+uuid4().hex)
        with patch.object(gov,'_audit',side_effect=RuntimeError('injected_abort')):
            try:correct();raise AssertionError('expected_abort')
            except RuntimeError:pass
        assert db.session_assignments.find_one({'request_id':rid})==binding
        assert db.assessment_results.find_one({'_id':old_result['_id']})==old_result
        assert db.assignment_corrections.count_documents({'request_id':rid})==0
        passed.append('correction_audit_abort_rolls_back_binding_request_result_metadata_and_job')
        assert correct()['recompute_state']=='queued'
        assert list(db.raw_inbox.find({'meta.device_id':device,'session_id':sid}).sort('_id'))==raw_before
        assert results.tick(request_id=rid)==1
        new=db.assessment_results.find_one({'request_id':rid,'revision':2})
        assert new['patient_id']==b['_id'] and new['assignment_version']==2
        try:results.get_result(operator,old_result['_id']);raise AssertionError('operator_read_wrong_patient_result')
        except AccessDenied:pass
        html=api.call(op_token,'assessments.export',assessment_id=visits[1]['_id'],confirmed_patient_id=b['_id'])
        assert '<script>' not in html and '<img ' not in html and '&lt;script&gt;' in html
        passed.append('corrected_result_recomputed_for_B_raw_unchanged_escaped_confirmed_export')
        job_a=gov.request_delete_patient(admin,a['_id'],db.patients.find_one({'_id':a['_id']})['version'],reason='privacy_request')
        assert life.run_one(job_a)=='done'
        assert db.raw_inbox.count_documents({'meta.device_id':device,'session_id':sid})==30
        assert db.assessment_results.find_one({'_id':new['_id']})
        passed.append('deleting_original_A_preserves_raw_now_authoritatively_assigned_to_B')
        job_b=gov.request_delete_patient(admin,b['_id'],db.patients.find_one({'_id':b['_id']})['version'],reason='privacy_request')
        collection_type=type(db.processed_timeseries);original_delete=collection_type.delete_many
        def fail_processed(collection,*args,**kwargs):
            if collection.database.name==TARGET and collection.name=='processed_timeseries':
                raise RuntimeError('injected_ts_abort')
            return original_delete(collection,*args,**kwargs)
        with patch.object(collection_type,'delete_many',new=fail_processed):
            assert life.run_one(job_b)=='retry'
        assert db.raw_timeseries.count_documents({'meta.device_id':device,'session_id':sid})==0
        assert db.raw_inbox.count_documents({'meta.device_id':device,'session_id':sid})==30
        try:store.save_raw(saved[0]);raise AssertionError('purged_replay_accepted')
        except DeletedData:pass
        try:api.call(op_token,'results.get',result_id=new['_id']);raise AssertionError('pending_delete_visible')
        except RecordNotFound:pass
        now[0]+=timedelta(seconds=30)
        with patch.object(life,'_audit',side_effect=RuntimeError('injected_metadata_abort')):
            assert life.run_one(job_b)=='retry'
        assert db.patients.find_one({'_id':b['_id'],'status':'deletion_pending'})
        now[0]+=timedelta(seconds=30);assert life.run_one(job_b)=='done'
        assert not db.patients.find_one({'_id':b['_id']})
        assert db.processed_timeseries.count_documents({'meta.device_id':device,'session_id':sid})==0
        assert db.raw_inbox.count_documents({'meta.device_id':device,'session_id':sid})==0
        try:statuses.ingest_status(f'iot/{device}/measurement_status',status);raise AssertionError('deleted_status_resurrected')
        except DeletedData:pass
        passed.append('real_timeseries_delete_then_transaction_abort_resume_no_false_done_and_replay_blocked')
        c=records.create_patient(operator,display_name='DEMO retention C',consent_granted=True,is_demo=True)
        visit=records.create_assessment(operator,c['_id'],reason='DEMO retention');records.submit_assessment(operator,visit['_id'],1)
        idle(1);request_c,sid_c,_,status_c=measure(visit['_id'],2)
        result_c=db.assessment_results.find_one({'request_id':request_c['_id']})
        now[0]+=timedelta(days=31)
        assert life.cleanup_terminal_requests(request_id=request_c['_id'])==1
        operator=auth.resolve(auth.login(op_login,PASSWORD))
        snapshot=results.get_result(operator,result_c['_id'])
        assert snapshot['is_current'] and not snapshot['can_recompute']
        now[0]+=timedelta(days=61)
        assert life.enqueue_expired_assessments(assessment_id=visit['_id'])==1
        retention=db.data_deletion_jobs.find_one({'target_id':visit['_id']})
        assert life.run_one(retention['_id'])=='done'
        assert db.patients.find_one({'_id':c['_id']}) and not db.assessment_results.find_one({'_id':result_c['_id']})
        token=auth.login(op_login,PASSWORD);now[0]+=timedelta(minutes=16)
        try:api.call(token,'patients.list');raise AssertionError('idle_session_accepted')
        except AccessDenied:pass
        passed.append('30_day_metadata_90_day_graph_retention_and_idle_timeout_without_ttl_daemon')
        report={'at':datetime.now(timezone.utc).isoformat(),'database':TARGET,'synthetic_only':True,
            'device_id':device,'passed':passed,'mqtt':'fake_publisher_no_network','live_device_controlled':False,
            'real_time_series':True,'simulated_clock_for_retention':True,'atlas_accounts_or_custom_roles_provisioned':False}
        (Path(__file__).resolve().parents[1]/'data/data06-atlas-check.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
        print(json.dumps(report))
    except Exception:
        import traceback
        lines=[frame.lineno for frame in traceback.extract_tb(sys.exc_info()[2]) if Path(frame.filename).name==Path(__file__).name]
        print(json.dumps({'failed_after_groups':passed,'script_line':lines[-1] if lines else None}))
        raise
    finally:
        # Trusted test provisioner removes usable credentials from these exact synthetic sites.
        if sites:
            db.users.update_many({'memberships.site_id':{'$in':sites}}, {'$set':{
                'enabled':False,'login_enabled':False,'password_hash':'!disabled'}})
            db.auth_sessions.update_many({'site_id':{'$in':sites}},{'$set':{'revoked':True}})
        store.client.close()

if __name__=='__main__':
    try:main()
    except Exception as exc:
        print(json.dumps({'data06_test_failed':type(exc).__name__,'code':getattr(exc,'code',None),'database':TARGET}))
        raise SystemExit(1)
