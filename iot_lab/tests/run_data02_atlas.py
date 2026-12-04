"""Explicit integration test on the fixed isolated Atlas DB. Synthetic data only.

Creates/keeps demo fixtures and a few test records. Does not drop/clean collections,
alter users/ACL, run the raw store setup, or access live patients/raw.
"""
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime,timezone
import json
from pathlib import Path
import sys
from unittest.mock import patch
from urllib.parse import urlsplit
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import config
from storage import MongoStore
from health_records import Actor,RecordConflict,AccessDenied
from health_records_demo import seed_demo,SITE,ADMIN,OPERATOR,PATIENT_A,PATIENT_B

TARGET='signal_lab_home_test'

def main():
    if '--run' not in sys.argv:raise ValueError('explicit_run_flag_required')
    if urlsplit(config.MONGO_URI).hostname!='iot-home.rng9s6g.mongodb.net':
        raise ValueError('configured_cluster_not_expected')
    store=MongoStore(database=TARGET)
    assert store.db.name==TARGET
    passed=[]
    try:
        repo=store.health_records();repo.setup();repo.setup()
        seed_demo(repo);seed_demo(repo)
        operator=Actor(OPERATOR,SITE)
        a=repo.get_patient(operator,PATIENT_A);b=repo.get_patient(operator,PATIENT_B)
        assert a['_id']!=b['_id']
        assert repo.list_assessments(operator,PATIENT_A)[0]['patient_id']==PATIENT_A
        assert repo.list_assessments(operator,PATIENT_B)[0]['patient_id']==PATIENT_B
        passed.append('setup_seed_idempotent_distinct_histories')
        p=repo.create_patient(operator,display_name='DEMO — DATA02 transaction verification',
                              consent_granted=True,is_demo=True)
        def edit(label):
            try:
                repo.update_patient(operator,p['_id'],1,display_name='DEMO — DATA02 '+label)
                return 'updated'
            except RecordConflict:return 'conflict'
        with ThreadPoolExecutor(max_workers=2) as pool:
            outcomes=list(pool.map(edit,('A','B')))
        assert sorted(outcomes)==['conflict','updated']
        assert repo.get_patient(operator,p['_id'])['version']==2
        assert store.db.assessment_audit.count_documents({'target_id':p['_id'],'action':'patient_updated'})==1
        passed.append('concurrent_cas_one_winner')
        patient_count=store.db.patients.count_documents({'site_id':SITE})
        with patch.object(repo,'_audit',side_effect=RuntimeError('injected_abort')):
            try:
                repo.create_patient(operator,display_name='DEMO — must rollback',consent_granted=True,is_demo=True)
                raise AssertionError('rollback_not_triggered')
            except RuntimeError:pass
        assert store.db.patients.count_documents({'site_id':SITE})==patient_count
        passed.append('patient_and_audit_transaction_rollback')
        before=repo.get_patient(operator,p['_id'])['activity_version']
        count=store.db.assessments.count_documents({'patient_id':p['_id']})
        with patch.object(repo,'_audit',side_effect=RuntimeError('injected_abort')):
            try:
                repo.create_assessment(operator,p['_id'],reason='DEMO — must rollback')
                raise AssertionError('rollback_not_triggered')
            except RuntimeError:pass
        assert repo.get_patient(operator,p['_id'])['activity_version']==before
        assert store.db.assessments.count_documents({'patient_id':p['_id']})==count
        passed.append('parent_guard_and_assessment_rollback')
        assessment=repo.create_assessment(operator,p['_id'],reason='DEMO — typed values',
            answers={'a':{'type':'boolean','value':False},'b':{'type':'null','value':None},
                     'c':{'type':'unknown','value':None}})
        loaded=repo.get_assessment(operator,assessment['_id'])
        assert loaded['answers']==assessment['answers'] and loaded['measured_at'] is None
        assert loaded['created_at'].utcoffset().total_seconds()==0
        submitted=repo.submit_assessment(operator,assessment['_id'],1)
        assert submitted['status']=='submitted'
        passed.append('bson_typed_values_utc_submit')
        try:
            repo.archive_patient(operator,p['_id'],2)
            raise AssertionError('role_not_enforced')
        except AccessDenied:pass
        repo.archive_patient(Actor(ADMIN,SITE),p['_id'],2)
        assert repo.get_assessment(operator,assessment['_id'])['patient_id']==p['_id']
        passed.append('admin_archive_keeps_history')
        report={'at':datetime.now(timezone.utc).isoformat(),'database':TARGET,'synthetic_only':True,
                'passed':passed,'live_measurement_database_modified':False}
        path=Path(__file__).resolve().parents[1]/'data/data02-atlas-check.json'
        path.write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
        print(json.dumps(report))
    finally:store.client.close()

if __name__=='__main__':
    try:main()
    except Exception as exc:
        print(json.dumps({'atlas_test_failed':type(exc).__name__,'code':getattr(exc,'code',None),'database':TARGET}))
        raise SystemExit(1)
