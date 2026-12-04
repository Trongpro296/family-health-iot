"""UI-01 real transaction proof, fixed test DB and synthetic records only."""
import json,sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import urlsplit
from uuid import uuid4
from datetime import datetime,timezone
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import config
from storage import MongoStore
from health_records import HealthRecords,RecordConflict,AccessDenied
from health_auth import HealthAuth
from health_api import HealthAPI

TARGET='signal_lab_home_test'
def main():
    if '--run' not in sys.argv:raise ValueError('explicit_run_required')
    if urlsplit(config.MONGO_URI).hostname!='iot-home.rng9s6g.mongodb.net':raise ValueError('unexpected_cluster')
    store=MongoStore(database=TARGET);db=store.db;site='site_'+uuid4().hex;passed=[]
    try:
        assert db.name==TARGET
        records=HealthRecords(db);records.setup()
        db.sites.insert_one({'_id':site,'schema_version':1,'code':'TEST-UI01-'+uuid4().hex[:8],
            'display_name':'DEMO UI01 transaction test','enabled':True})
        auth=HealthAuth(records,site);auth.setup()
        login='ui01_'+uuid4().hex[:12];password='Synthetic-UI01-test-only-'+uuid4().hex
        auth.bootstrap_admin(login,password)
        api=HealthAPI(db,site);token=api.login(login,password)
        assert api.call(token,'session.get')['site_id']==site
        passed.append('authenticated_server_bound_site')
        args=dict(display_name='DEMO UI01 same name',birth={'precision':'year','value':1990},
            consent_granted=True,is_demo=True,operation_id='op_'+uuid4().hex)
        def create(_):return api.call(token,'patients.create',**args)
        with ThreadPoolExecutor(max_workers=2) as pool:a,b=list(pool.map(create,range(2)))
        assert a['_id']==b['_id']
        assert db.patients.count_documents({'site_id':site})==1
        assert db.assessment_audit.count_documents({'action':'patient_created','target_id':a['_id']})==1
        passed.append('concurrent_create_retry_one_patient_one_audit')
        b=api.call(token,'patients.create',**{**args,'operation_id':'op_'+uuid4().hex,'birth':None})
        assert b['_id']!=a['_id'] and b['birth'] is None
        passed.append('same_name_distinct_id_unknown_birth_preserved')
        visit_args=dict(patient_id=a['_id'],reason='DEMO UI01',expected_patient_version=1,operation_id='op_'+uuid4().hex)
        visit=api.call(token,'assessments.create',**visit_args)
        assert api.call(token,'assessments.create',**visit_args)['_id']==visit['_id']
        try:api.call(token,'assessments.create',**{**visit_args,'patient_id':b['_id']});raise AssertionError('reassigned')
        except RecordConflict:pass
        assert db.assessments.count_documents({'site_id':site})==1
        passed.append('visit_retry_once_and_cannot_reassign')
        api.call(token,'patients.update',patient_id=a['_id'],expected_version=1,display_name='DEMO UI01 updated')
        try:api.call(token,'patients.update',patient_id=a['_id'],expected_version=1,display_name='stale');raise AssertionError('stale_update')
        except RecordConflict:pass
        try:api.call(token,'assessments.create',**{**visit_args,'operation_id':'op_'+uuid4().hex});raise AssertionError('stale_confirmation')
        except RecordConflict:pass
        passed.append('stale_edit_and_confirmation_rejected')
        api.logout(token)
        try:api.peek(token);raise AssertionError('revoked_token')
        except AccessDenied:pass
        passed.append('logout_revokes_timer_and_api_access')
        report={'at':datetime.now(timezone.utc).isoformat(),'database':TARGET,'synthetic_only':True,
            'passed':passed,'production_data_changed':False,'atlas_accounts_or_roles_created':False,
            'mqtt_or_device_commands':False}
        (Path(__file__).resolve().parents[1]/'data/ui01-atlas-check.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
        print(json.dumps(report))
    finally:
        db.users.update_many({'memberships.site_id':site},{'$set':{'enabled':False,'login_enabled':False,'password_hash':'!disabled'}})
        db.auth_sessions.update_many({'site_id':site},{'$set':{'revoked':True}})
        store.client.close()

if __name__=='__main__':
    try:main()
    except Exception as exc:
        print(json.dumps({'ui01_test_failed':type(exc).__name__,'code':getattr(exc,'code',None),'database':TARGET}))
        raise SystemExit(1)
