"""DATA-02 unit tests. mongomock does NOT prove transaction isolation."""
import copy
from datetime import datetime,timezone
from pathlib import Path
import sys
import unittest
import mongomock

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from health_records import (Actor,HealthRecords,InvalidRecord,AccessDenied,RecordNotFound,
                            RecordConflict,InvalidState,age_group)
from health_records_demo import seed_demo,SITE,ADMIN,OPERATOR,PATIENT_A,PATIENT_B,ASSESSMENT_A

NOW=datetime(2026,11,30,4,0,tzinfo=timezone.utc)
OTHER_SITE='site_88888888888848888888888888888888'
OTHER_USER='usr_99999999999949998999999999999999'

class HealthRecordTests(unittest.TestCase):
    def setUp(self):
        self.client=mongomock.MongoClient(tz_aware=True)
        self.db=self.client.data02_unit_test
        self.repo=HealthRecords(self.db,clock=lambda:NOW,transaction_runner=lambda fn:fn(None))
        self.repo.setup();seed_demo(self.repo)
        self.admin=Actor(ADMIN,SITE);self.operator=Actor(OPERATOR,SITE)
        self.db.sites.insert_one({'_id':OTHER_SITE,'code':'OTHER','enabled':True})
        self.db.users.insert_one({'_id':OTHER_USER,'login':'outside','enabled':True,
                                 'memberships':[{'site_id':OTHER_SITE,'role':'operator'}]})
        self.other=Actor(OTHER_USER,OTHER_SITE)

    def patient(self,**patch):
        return self.repo.create_patient(self.operator,**{'display_name':'Demo Person','consent_granted':True,**patch})

    def test_setup_and_seed_twice_preserve_edits_and_raw(self):
        self.db.raw_inbox.insert_one({'_id':'legacy','data':{'ir':[70000],'red':[80000]}})
        self.repo.update_patient(self.operator,PATIENT_A,1,display_name='Edited demo')
        before=copy.deepcopy(list(self.db.raw_inbox.find()))
        self.repo.setup();seed_demo(self.repo)
        self.assertEqual(self.db.patients.count_documents({}),2)
        self.assertEqual(self.db.assessments.count_documents({}),2)
        self.assertEqual(self.repo.get_patient(self.operator,PATIENT_A)['display_name'],'Edited demo')
        self.assertEqual(list(self.db.raw_inbox.find()),before)
        self.assertFalse(any(i.get('unique') for name,i in self.db.patients.index_information().items() if name!='_id_'))

    def test_seed_refuses_normal_database_and_conflicting_fixture_id(self):
        production=HealthRecords(self.client.signal_lab_home,transaction_runner=lambda fn:fn(None))
        with self.assertRaises(InvalidRecord):seed_demo(production)
        self.db.patients.update_one({'_id':PATIENT_A},{'$unset':{'fixture':''}})
        with self.assertRaises(InvalidRecord):seed_demo(self.repo)

    def test_same_name_has_distinct_patients_and_histories(self):
        a=self.repo.get_patient(self.operator,PATIENT_A);b=self.repo.get_patient(self.operator,PATIENT_B)
        self.assertEqual(a['display_name'],b['display_name']);self.assertNotEqual(a['_id'],b['_id'])
        found=self.repo.list_patients(self.operator,name=a['display_name'].upper())
        self.assertEqual({p['_id'] for p in found},{PATIENT_A,PATIENT_B})
        self.assertTrue(all(r['patient_id']==PATIENT_A for r in self.repo.list_assessments(self.operator,PATIENT_A)))
        self.assertTrue(all(r['patient_id']==PATIENT_B for r in self.repo.list_assessments(self.operator,PATIENT_B)))

    def test_cross_site_read_write_and_history_rejected(self):
        calls=[lambda:self.repo.get_patient(self.other,PATIENT_A),
               lambda:self.repo.update_patient(self.other,PATIENT_A,1,display_name='Intrusion'),
               lambda:self.repo.get_assessment(self.other,ASSESSMENT_A),
               lambda:self.repo.list_assessments(self.other,PATIENT_A),
               lambda:self.repo.create_assessment(self.other,PATIENT_A,reason='intrusion'),
               lambda:self.repo.update_assessment(self.other,ASSESSMENT_A,1,notes='intrusion'),
               lambda:self.repo.submit_assessment(self.other,ASSESSMENT_A,1)]
        for call in calls:
            with self.subTest(call=call):
                with self.assertRaises(RecordNotFound):call()
        self.assertEqual(self.repo.list_patients(self.other),[])

    def test_disabled_user_site_and_membership_revocation(self):
        self.db.users.update_one({'_id':OPERATOR},{'$set':{'enabled':False}})
        with self.assertRaises(AccessDenied):self.repo.get_patient(self.operator,PATIENT_A)
        self.db.users.update_one({'_id':OPERATOR},{'$set':{'enabled':True,'memberships':[]}})
        with self.assertRaises(AccessDenied):self.repo.list_patients(self.operator)
        self.db.sites.update_one({'_id':SITE},{'$set':{'enabled':False}})
        with self.assertRaises(AccessDenied):self.repo.get_patient(self.admin,PATIENT_A)
        with self.assertRaises(AccessDenied):self.repo.get_patient({'role':'admin'},PATIENT_A)

    def test_consent_name_birth_and_identifier_validation(self):
        for patch in ({'consent_granted':False},{'consent_granted':1},{'display_name':''},
                      {'display_name':'x\x00y'},{'display_name':'x'*121},
                      {'birth':{'precision':'year','value':True}},
                      {'birth':{'precision':'year','value':2027}},
                      {'birth':{'precision':'date','value':'2026-12-01'}},
                      {'birth':{'precision':'date','value':'2001-02-29'}}):
            with self.subTest(patch=patch):
                with self.assertRaises(InvalidRecord):self.patient(**patch)
        for invalid in ('pat_missing',{'$ne':None},None):
            with self.assertRaises(InvalidRecord):self.repo.get_patient(self.operator,invalid)
        with self.assertRaises(RecordNotFound):self.repo.get_patient(self.operator,'pat_'+'a'*32)

    def test_profile_cas_rejects_lost_update_and_no_spurious_audit(self):
        old=self.repo.get_patient(self.operator,PATIENT_A)
        changed=self.repo.update_patient(self.operator,PATIENT_A,old['version'],display_name='First edit')
        self.assertEqual(changed['version'],2)
        audit_count=self.db.assessment_audit.count_documents({})
        with self.assertRaises(RecordConflict):self.repo.update_patient(self.admin,PATIENT_A,1,display_name='Stale edit')
        self.assertEqual(self.repo.get_patient(self.operator,PATIENT_A)['display_name'],'First edit')
        self.assertEqual(self.db.assessment_audit.count_documents({}),audit_count)
        with self.assertRaises(InvalidRecord):self.repo.update_patient(self.operator,PATIENT_A,True,display_name='x')
        with self.assertRaises(InvalidRecord):self.repo.update_patient(self.operator,PATIENT_A,10**100,display_name='x')

    def test_unsupported_document_versions_fail_without_migration(self):
        self.db.patients.update_one({'_id':PATIENT_A},{'$set':{'schema_version':2}})
        with self.assertRaises(InvalidState):self.repo.get_patient(self.operator,PATIENT_A)
        with self.assertRaises(InvalidState):self.repo.list_patients(self.operator)
        self.db.assessments.update_one({'_id':ASSESSMENT_A},{'$set':{'schema_version':2}})
        with self.assertRaises(InvalidState):self.repo.get_assessment(self.operator,ASSESSMENT_A)
        self.assertEqual(self.db.patients.find_one({'_id':PATIENT_A})['schema_version'],2)
        self.db.patients.update_one({'_id':PATIENT_A},{'$set':{'schema_version':1}})
        with self.assertRaises(InvalidState):self.repo.list_assessments(self.operator,PATIENT_A)

    def test_store_factory_does_not_provision_or_touch_raw(self):
        from storage import MongoStore
        store=MongoStore.__new__(MongoStore)
        store.db=self.client.factory_only_test
        repository=store.health_records()
        self.assertIsInstance(repository,HealthRecords)
        self.assertEqual(store.db.list_collection_names(),[])

    def test_archive_admin_only_keeps_history_and_blocks_new_work(self):
        with self.assertRaises(AccessDenied):self.repo.archive_patient(self.operator,PATIENT_A,1)
        self.repo.archive_patient(self.admin,PATIENT_A,1)
        self.assertNotIn(PATIENT_A,{p['_id'] for p in self.repo.list_patients(self.operator)})
        self.assertIn(PATIENT_A,{p['_id'] for p in self.repo.list_patients(self.operator,include_archived=True)})
        self.assertEqual(len(self.repo.list_assessments(self.operator,PATIENT_A)),1)
        with self.assertRaises(InvalidState):self.repo.create_assessment(self.operator,PATIENT_A,reason='new')
        with self.assertRaises(InvalidState):self.repo.submit_assessment(self.operator,ASSESSMENT_A,1)

    def test_withdrawn_consent_blocks_new_assessment_and_submit(self):
        p=self.repo.update_patient(self.operator,PATIENT_A,1,consent_granted=False)
        self.assertEqual(p['consent']['version'],2)
        with self.assertRaises(InvalidState):self.repo.create_assessment(self.operator,PATIENT_A,reason='new')
        with self.assertRaises(InvalidState):self.repo.submit_assessment(self.operator,ASSESSMENT_A,1)

    def test_false_null_unknown_missing_stay_distinct_and_inputs_unchanged(self):
        answers={'a':{'type':'boolean','value':False},'b':{'type':'null','value':None},
                 'c':{'type':'unknown','value':None},'d':{'type':'number','value':0}}
        before=copy.deepcopy(answers)
        a=self.repo.create_assessment(self.operator,PATIENT_A,reason='demo',answers=answers)
        self.assertEqual(a['answers'],before);self.assertNotIn('e',a['answers'])
        self.assertNotEqual(a['answers']['b'],a['answers']['c']);self.assertEqual(answers,before)
        a['answers']['a']['value']=True
        self.assertFalse(self.repo.get_assessment(self.operator,a['_id'])['answers']['a']['value'])

    def test_answers_reject_ambiguous_or_injected_values(self):
        bad=[{'a':False},{'a':{'type':'boolean','value':0}},
             {'a':{'type':'number','value':True}},{'a':{'type':'number','value':float('nan')}},
             {'a':{'type':'number','value':10**400}}, {'$where':{'type':'text','value':'bad'}},
             {'a.b':{'type':'text','value':'bad'}},{'a':{'type':'unknown','value':False}},
             {'a':{'type':'datetime','value':'2026-11-30T10:00:00'}}]
        for answers in bad:
            with self.subTest(answers=str(answers)[:60]):
                with self.assertRaises(InvalidRecord):self.repo.create_assessment(self.operator,PATIENT_A,reason='demo',answers=answers)

    def test_timezone_onset_and_unknown_measurement_time(self):
        a=self.repo.create_assessment(self.operator,PATIENT_A,reason='demo',
            onset={'value':'2026-11-30T10:00:00+07:00','precision':'instant','source':'reported'},
            answers={'started':{'type':'datetime','value':'2026-11-30T10:00:00+07:00'}})
        self.assertEqual(a['onset']['value'].hour,3);self.assertEqual(a['created_at'].utcoffset().total_seconds(),0)
        self.assertIsNone(a['measured_at']);self.assertIsNone(a['received_at']);self.assertEqual(a['time_confidence'],'unknown')
        self.assertIsNone(a['expires_at'])
        with self.assertRaises(InvalidRecord):self.repo.create_assessment(self.operator,PATIENT_A,reason='x',
            onset={'value':'2026-11-30T10:00:00','precision':'instant','source':'reported'})

    def test_unknown_year_age_and_minor_do_not_become_adults(self):
        self.assertEqual(age_group(None,NOW.date()),'unknown')
        self.assertEqual(age_group({'precision':'year','value':2008},NOW.date()),'unknown')
        self.assertEqual(age_group({'precision':'date','value':'2008-11-30'},NOW.date()),'adult')
        p=self.patient(birth={'precision':'year','value':2020})
        a=self.repo.create_assessment(self.operator,p['_id'],reason='record only')
        self.assertEqual(a['scope']['age_group'],'minor');self.assertEqual(a['review_mode'],'record_only')
        self.assertEqual(a['scope']['rules'],'unreviewed')

    def test_draft_update_submit_freezes_answers_and_refreshes_patient_context(self):
        a=self.repo.get_assessment(self.operator,ASSESSMENT_A)
        a=self.repo.update_assessment(self.operator,a['_id'],1,answers={})
        self.assertEqual(a['answers'],{})
        with self.assertRaises(RecordConflict):self.repo.update_assessment(self.operator,a['_id'],1,notes='stale')
        self.repo.update_patient(self.operator,PATIENT_A,1,birth={'precision':'year','value':2020})
        a=self.repo.submit_assessment(self.operator,a['_id'],2)
        self.assertEqual(a['status'],'submitted');self.assertEqual(a['patient_version'],2)
        self.assertEqual(a['patient_context']['birth']['value'],2020)
        for action in (lambda:self.repo.update_assessment(self.operator,a['_id'],3,notes='after submit'),
                       lambda:self.repo.submit_assessment(self.operator,a['_id'],3)):
            with self.assertRaises(InvalidState):action()

    def test_audit_only_contains_actor_action_and_versions(self):
        p=self.patient(display_name='Unique private text')
        self.repo.update_patient(self.operator,p['_id'],1,display_name='Another private text')
        rows=list(self.db.assessment_audit.find({'target_id':p['_id']}))
        self.assertEqual(len(rows),2)
        self.assertTrue(all(r['actor']==OPERATOR and r['site_id']==SITE for r in rows))
        self.assertNotIn('private text',str(rows))
        self.assertEqual(rows[-1]['before_version'],1);self.assertEqual(rows[-1]['after_version'],2)

if __name__=='__main__':unittest.main()
