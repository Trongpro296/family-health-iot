"""UI-01 receipts, identity confirmation and non-touch idle guard."""
import sys,unittest
from pathlib import Path
from datetime import datetime,timedelta,timezone
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from reception_runtime import demo_session
from health_records import RecordConflict,AccessDenied
from health_auth import token_id

class ReceptionBackendTests(unittest.TestCase):
    def setUp(self):
        self.api,self.token=demo_session();self.db=self.api.records.db
        self.now=datetime.now(timezone.utc);self.api.records.clock=lambda:self.now

    def test_patient_receipt_retries_same_intent_without_duplicate_or_audit(self):
        args=dict(display_name='DEMO receipt',consent_granted=True,is_demo=True,operation_id='op_'+'1'*32)
        a=self.api.call(self.token,'patients.create',**args)
        b=self.api.call(self.token,'patients.create',**args)
        self.assertEqual(a['_id'],b['_id'])
        self.assertEqual(self.db.patients.count_documents({'display_name':'DEMO receipt'}),1)
        self.assertEqual(self.db.assessment_audit.count_documents({'action':'patient_created','target_id':a['_id']}),1)
        with self.assertRaises(RecordConflict):
            self.api.call(self.token,'patients.create',**{**args,'display_name':'Changed intent'})

    def test_visit_receipt_cannot_reassign_or_duplicate(self):
        a,b=list(self.db.patients.find())[:2]
        args=dict(patient_id=a['_id'],reason='DEMO',operation_id='op_'+'2'*32,expected_patient_version=1)
        first=self.api.call(self.token,'assessments.create',**args)
        again=self.api.call(self.token,'assessments.create',**args)
        self.assertEqual(first['_id'],again['_id'])
        with self.assertRaises(RecordConflict):
            self.api.call(self.token,'assessments.create',**{**args,'patient_id':b['_id']})
        self.assertEqual(self.db.assessments.count_documents({}),1)
        self.assertEqual(self.db.assessments.find_one() ['patient_id'],a['_id'])

    def test_confirmation_version_must_match_current_profile(self):
        p=self.db.patients.find_one()
        self.api.call(self.token,'patients.update',patient_id=p['_id'],expected_version=1,display_name='DEMO changed')
        with self.assertRaises(RecordConflict):
            self.api.call(self.token,'assessments.create',patient_id=p['_id'],reason='DEMO',expected_patient_version=1)
        self.assertEqual(self.db.assessments.count_documents({}),0)

    def test_timer_peek_does_not_extend_idle_session(self):
        before=self.db.auth_sessions.find_one({'_id':token_id(self.token)})['last_seen']
        for minutes in (4,8,12):
            self.now=before+timedelta(minutes=minutes);self.api.peek(self.token)
        self.assertEqual(self.db.auth_sessions.find_one({'_id':token_id(self.token)})['last_seen'],before)
        self.now=before+timedelta(minutes=16)
        with self.assertRaises(AccessDenied):self.api.peek(self.token)

    def test_demo_sessions_have_separate_databases_and_tokens(self):
        other,token=demo_session()
        self.api.call(self.token,'patients.create',display_name='Only first preview',consent_granted=True,is_demo=True)
        self.assertEqual(other.records.db.patients.count_documents({}),3)
        with self.assertRaises(AccessDenied):other.call(self.token,'patients.list')
        with self.assertRaises(AccessDenied):self.api.call(token,'patients.list')

if __name__=='__main__':unittest.main()
