"""DATA-06 corrections, export and lifecycle on isolated synthetic records."""
import copy,sys,unittest
from pathlib import Path
from datetime import timedelta
from unittest.mock import patch
from uuid import uuid4
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import test_measurement_results as helpers
import test_measurement_service as service_helpers
from health_records import AccessDenied,InvalidRecord,InvalidState,RecordConflict,RecordNotFound
from health_records_demo import ASSESSMENT_B,PATIENT_A,PATIENT_B
from health_governance import HealthGovernance
from health_lifecycle import HealthLifecycle
from measurement_results import MeasurementResults
from data_tombstones import DeletedData

class GovernanceTests(unittest.TestCase):
    def setUp(self):
        self.b=helpers.ResultsTests(methodName='runTest');self.b.setUp();self.b.ready();self.b.worker.tick()
        self.db=self.b.db;self.records=self.b.records;self.worker=self.b.worker
        self.gov=HealthGovernance(self.worker);self.life=HealthLifecycle(self.gov);self.life.setup()
        self.admin=self.b.admin;self.operator=self.b.operator;self.device=self.b.b.request['device_id']
        self.session=self.b.b.session;self.request_id=self.b.request_id;self.assessment=self.b.b.request['assessment_id']
        self.release()

    def release(self):
        job=self.b.service.probe_device(self.b.operator,self.device);self.b.service.tick(service_helpers.Publisher())
        self.b.b.b.observe(job,last_fence=self.b.b.request['fence'])

    def correct(self,actor=None,version=1,target=ASSESSMENT_B):
        return self.gov.correct_assignment(actor or self.admin,self.device,self.session,target,version,
            reason='operator_identification_error',evidence_ref='evd_'+uuid4().hex)

    def delete(self):return self.gov.request_delete_patient(self.admin,PATIENT_A,
        self.db.patients.find_one({'_id':PATIENT_A})['version'],reason='privacy_request')

    def test_correction_invalidates_old_results_then_recomputes_for_correct_person(self):
        old=self.b.result();raw=copy.deepcopy(list(self.db.raw_inbox.find()))
        event=self.correct();self.assertEqual(event['recompute_state'],'queued')
        self.assertEqual(list(self.db.raw_inbox.find()),raw)
        self.assertTrue(self.db.assessment_results.find_one({'_id':old['_id']})['superseded_by_assignment'])
        self.assertEqual(self.db.assessment_results.find_one({'_id':old['_id']})['metrics'],old['metrics'])
        with self.assertRaises(AccessDenied):self.worker.get_result(self.operator,old['_id'])
        self.assertEqual(self.worker.list_results(self.operator,self.assessment),[])
        self.assertFalse(self.worker.get_result(self.admin,old['_id'])['is_current'])
        self.assertEqual(self.worker.tick(request_id=self.request_id),1)
        new=self.db.assessment_results.find_one({'request_id':self.request_id,'revision':2})
        self.assertEqual(new['patient_id'],PATIENT_B);self.assertEqual(new['assignment_version'],2)
        self.assertEqual(new['assessment_id'],ASSESSMENT_B)
        self.assertTrue(self.worker.get_result(self.operator,new['_id'])['selected_for_assessment'])

    def test_correction_requires_admin_reason_evidence_and_exact_version(self):
        with self.assertRaises(AccessDenied):self.correct(self.operator)
        with self.assertRaises(RecordConflict):self.correct(version=2)
        with self.assertRaises(InvalidRecord):self.gov.correct_assignment(self.admin,self.device,self.session,ASSESSMENT_B,1,
            reason='free health text',evidence_ref='unverified')
        self.correct()
        with self.assertRaises(RecordConflict):self.correct(version=1)

    def test_correction_denies_other_site_busy_device_and_injected_identifiers(self):
        with self.assertRaises(RecordNotFound):self.correct(target='asm_'+'9'*32)
        self.db.device_leases.update_one({'_id':self.device},{'$set':{'owner_request':'req_'+'9'*32}})
        with self.assertRaises(InvalidState):self.correct()
        with self.assertRaises(InvalidRecord):self.gov.correct_assignment(self.admin,{'$ne':None},self.session,ASSESSMENT_B,1,
            reason='operator_identification_error',evidence_ref='evd_'+uuid4().hex)

    def test_correction_when_raw_expired_requires_remeasure_not_fabricated_result(self):
        self.db.raw_inbox.delete_many({});event=self.correct()
        self.assertNotEqual(event['recompute_state'],'queued')
        self.assertEqual(self.db.assessments.find_one({'_id':ASSESSMENT_B})['status'],'needs_remeasure')
        self.assertEqual(self.worker.tick(),0)

    def test_export_escapes_free_text_and_requires_confirmed_current_patient(self):
        self.db.patients.update_one({'_id':PATIENT_A},{'$set':{'display_name':'<script>alert(1)</script>'}})
        self.db.assessments.update_one({'_id':self.assessment},{'$set':{'notes':'<img src=x onerror=alert(1)>'}})
        html=self.gov.export_assessment(self.operator,self.assessment,confirmed_patient_id=PATIENT_A)
        self.assertIn('&lt;script&gt;',html);self.assertNotIn('<script>',html);self.assertNotIn('<img ',html)
        with self.assertRaises(InvalidRecord):self.gov.export_assessment(self.operator,self.assessment,confirmed_patient_id=PATIENT_B)
        self.assertEqual(self.db.assessment_audit.count_documents({'action':'assessment_exported'}),1)

    def test_archive_does_not_purge_raw(self):
        count=self.db.raw_inbox.count_documents({});self.records.archive_patient(self.admin,PATIENT_A,1)
        self.assertEqual(self.db.raw_inbox.count_documents({}),count)
        self.assertEqual(self.records.get_patient(self.operator,PATIENT_A)['status'],'archived')

    def test_purge_hides_then_removes_linked_graph_and_blocks_replay(self):
        site=self.records.get_patient(self.operator,PATIENT_A)['site_id']
        for key,target in [('patient',PATIENT_A),('visit',self.assessment),('other',PATIENT_B)]:
            self.db.app_operations.insert_one({'_id':'receipt-'+key,'site_id':site,'target_id':target})
        raw=copy.deepcopy(self.db.raw_inbox.find_one());other=copy.deepcopy(raw)
        other['_id']='unassigned-other-session';other['session_id']='unassigned-other-session'
        other['data']['session_id']='unassigned-other-session';self.db.raw_inbox.insert_one(other)
        job=self.delete()
        with self.assertRaises(RecordNotFound):self.records.get_patient(self.operator,PATIENT_A)
        with self.assertRaises(RecordNotFound):self.worker.get_result(self.operator,self.db.assessment_results.find_one()['_id'])
        self.assertEqual(self.life.run_one(job),'done')
        self.assertIsNone(self.db.patients.find_one({'_id':PATIENT_A}))
        self.assertTrue(self.db.patients.find_one({'_id':PATIENT_B}))
        self.assertEqual([r['_id'] for r in self.db.app_operations.find()],['receipt-other'])
        self.assertEqual(self.db.raw_inbox.count_documents({}),1)
        self.assertEqual(self.db.assessment_results.count_documents({}),0)
        with self.assertRaises(DeletedData):self.b.b.store.save_raw(raw)
        with self.assertRaises(DeletedData):self.b.b.ingest(self.b.b.complete())
        self.assertEqual(self.life.run_one(job),'idle')
        self.assertEqual(self.db.assessment_audit.count_documents({'action':'data_purged'}),1)

    def test_failed_timeseries_purge_is_retryable_and_hidden(self):
        job=self.delete()
        with patch.object(self.db.raw_timeseries,'delete_many',side_effect=RuntimeError('injected')):
            self.assertEqual(self.life.run_one(job),'retry')
        self.assertEqual(self.gov.get_deletion(self.admin,job)['state'],'retry')
        self.assertEqual(self.b.b.store.packets(self.device,self.session),[])
        self.b.b.b.time+=timedelta(seconds=30)
        self.assertEqual(self.life.run_one(job),'done')

    def test_pending_request_waits_for_reconciliation_before_purge(self):
        a=self.records.create_assessment(self.operator,PATIENT_A,reason='DEMO another visit')
        self.records.submit_assessment(self.operator,a['_id'],1)
        r=self.b.service.create_request(self.operator,a['_id'],self.device,'op_'+uuid4().hex)
        job=self.delete();self.assertEqual(self.life.run_one(job),'waiting_reconciliation')
        self.assertTrue(self.db.measurement_requests.find_one({'_id':r['_id']})['cancel_requested'])
        self.assertTrue(self.db.raw_inbox.find_one())
        self.b.b.b.time+=timedelta(seconds=31);query=self.b.b.b.reconcile_query()
        self.assertEqual(self.b.b.b.observe(query,last_fence=r['fence']-1),'released_not_started')
        self.assertEqual(self.life.run_one(job),'done')

    def test_deleted_original_patient_does_not_delete_corrected_person_raw(self):
        self.correct();self.worker.tick(request_id=self.request_id)
        count=self.db.raw_inbox.count_documents({});job=self.delete()
        self.assertEqual(self.life.run_one(job),'done')
        self.assertEqual(self.db.raw_inbox.count_documents({}),count)
        self.assertTrue(self.db.assessment_results.find_one({'patient_id':PATIENT_B}))

    def test_terminal_30_day_cleanup_keeps_result_and_assignment_snapshot(self):
        self.b.statuses.flush_acks(service_helpers.Publisher())
        saved=self.db.assessment_results.find_one();self.b.b.b.time+=timedelta(days=31)
        self.assertEqual(self.life.cleanup_terminal_requests(request_id=self.request_id),1)
        self.assertIsNone(self.db.measurement_requests.find_one({'_id':self.request_id}))
        result=self.worker.get_result(self.operator,saved['_id'])
        self.assertTrue(result['is_current']);self.assertTrue(result['selected_for_assessment'])
        self.assertFalse(result['raw_available'])

    def test_90_day_assessment_cleanup_keeps_profile_and_audit(self):
        self.b.b.b.time+=timedelta(days=91)
        self.assertEqual(self.life.enqueue_expired_assessments(assessment_id=self.assessment),1)
        job=self.db.data_deletion_jobs.find_one({'target_id':self.assessment})
        self.assertEqual(self.life.run_one(job['_id']),'done')
        self.assertTrue(self.db.patients.find_one({'_id':PATIENT_A}))
        self.assertIsNone(self.db.assessments.find_one({'_id':self.assessment}))
        self.assertEqual(self.db.assessment_results.count_documents({}),0)
        self.assertTrue(self.db.assessment_audit.find_one({'action':'data_purged'}))

    def test_retention_does_not_drop_assignment_while_live_raw_is_kept(self):
        self.db.raw_inbox.update_many({}, {'$set':{'expires_at':self.b.b.b.time+timedelta(days=365)}})
        self.b.b.b.time+=timedelta(days=91)
        self.assertEqual(self.life.enqueue_expired_assessments(assessment_id=self.assessment),0)
        self.assertEqual(self.life.cleanup_terminal_requests(request_id=self.request_id),0)
        self.assertTrue(self.db.session_assignments.find_one())

    def test_expired_deletion_claim_is_reclaimed_not_marked_done_or_blocked(self):
        job=self.delete();original=self.life._purge_session
        def expire(key):
            original(key);self.b.b.b.time+=timedelta(minutes=6)
        with patch.object(self.life,'_purge_session',side_effect=expire):
            self.assertEqual(self.life.run_one(job),'claim_lost')
        self.assertEqual(self.gov.get_deletion(self.admin,job)['state'],'running')
        self.assertEqual(self.life.run_one(job),'done')

    def test_only_admin_can_retry_failed_purge(self):
        job=self.delete()
        with patch.object(self.db.raw_timeseries,'delete_many',side_effect=RuntimeError('injected')):
            self.life.run_one(job)
        with self.assertRaises(AccessDenied):self.gov.retry_deletion(self.operator,job)
        self.gov.retry_deletion(self.admin,job)
        self.assertEqual(self.life.run_one(job),'done')

if __name__=='__main__':unittest.main()
