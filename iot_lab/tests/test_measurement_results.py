"""DATA-05 worker tests: no production DB, broker or device."""
import copy,sys,unittest
from pathlib import Path
from datetime import timedelta
from unittest.mock import patch
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import test_measurement_status as helpers
from test_ppg_reference import pulses
from measurement_results import MeasurementResults
from health_records import Actor,AccessDenied,RecordNotFound,InvalidState
from health_records_demo import SITE,ADMIN,OPERATOR

class ResultsTests(unittest.TestCase):
    def setUp(self):
        self.b=helpers.MeasurementStatusTests(methodName='runTest');self.b.setUp()
        self.db=self.b.db;self.statuses=self.b.processor;self.service=self.b.service
        self.records=self.b.b.records;self.operator=self.b.b.operator;self.admin=self.b.b.admin
        self.worker=MeasurementResults(self.statuses);self.worker.setup()
        raw,_=pulses();self.red=raw['red'].astype(int).tolist();self.ir=raw['ir'].astype(int).tolist()
        self.b.adc=lambda:(self.red,self.ir)

    @property
    def request_id(self):return self.b.request['_id']

    def ready(self):
        self.b.raw();self.b.ingest(self.b.complete())

    def result(self):return self.worker.get_result(self.operator,self.db.assessment_results.find_one()['_id'])

    def test_complete_atomic_result_metrics_ack_and_idempotent_worker(self):
        self.ready();before=copy.deepcopy(list(self.db.raw_inbox.find()))
        self.worker.setup();self.assertEqual(self.worker.tick(),1)
        r=self.result();self.assertEqual(r['outcome'],'usable')
        self.assertAlmostEqual(r['metrics']['bpm']['value'],80,delta=2)
        self.assertTrue(all(m['technical_valid'] for m in r['metrics'].values()))
        self.assertIsNone(r['clinical_level']);self.assertIsNone(r['reference_level'])
        self.assertEqual(r['mode'],'record_only');self.assertEqual(r['rule_status'],'not_applied')
        self.assertIsNone(r['measured_at']);self.assertEqual(r['time_confidence'],'unknown')
        self.assertEqual(r['questionnaire_version'],r['input_manifest']['questionnaire_version'])
        self.assertTrue(r['raw_available']);self.assertTrue(r['is_current'])
        self.assertTrue(self.db.measurement_metadata_acks.find_one({'payload.revision':5})['payload']['finalized'])
        self.assertEqual(self.worker.tick(),0);self.assertEqual(self.db.assessment_results.count_documents({}),1)
        self.assertEqual(before,list(self.db.raw_inbox.find()))

    def test_red_bad_allows_pulse_and_null_oxygen(self):
        self.red=[70000]*1500;self.ready();self.worker.tick();r=self.result()
        self.assertTrue(r['metrics']['bpm']['technical_valid'])
        self.assertIsNone(r['metrics']['spo2']['value']);self.assertEqual(r['outcome'],'partial')
        self.assertIn('spo2',r['missing'])

    def test_all_metrics_failed_is_durable_quality_failure_not_exception(self):
        self.red=[70000]*1500;self.ir=[80000]*1500;self.ready()
        # Remove temperature consistently before committing status/raw manifest.
        from measurement_contract import digest
        for row in self.db.raw_inbox.find():
            data=row['data'];data.update(object_temp=None,ambient_temp=None)
            self.db.raw_inbox.update_one({'_id':row['_id']},{'$set':{'data':data,'digest':digest(data)}})
        self.worker.tick();r=self.result()
        self.assertEqual(r['outcome'],'quality_failed');self.assertEqual(len(r['missing']),3)
        self.assertEqual(self.db.assessments.find_one({'_id':r['assessment_id']})['status'],'needs_remeasure')
        self.assertTrue(self.db.measurement_requests.find_one()['metadata_finalized'])

    def test_incomplete_or_unassigned_raw_not_analyzed(self):
        self.b.raw(count=29);self.assertEqual(self.worker.tick(),0)
        self.assertEqual(self.db.assessment_results.count_documents({}),0)
        self.b.ingest(self.b.complete());self.assertEqual(self.worker.tick(),0)

    def test_raw_digest_tamper_blocks_results_and_final_ack(self):
        self.ready();self.db.raw_inbox.update_one({}, {'$set':{'data.object_temp':37.0}})
        self.assertEqual(self.worker.tick(),0);self.assertEqual(self.db.assessment_results.count_documents({}),0)
        self.assertFalse(self.db.measurement_requests.find_one()['finalized'])

    def test_analysis_exception_retries_without_fake_result(self):
        self.ready()
        with patch.object(self.worker,'_compute',side_effect=RuntimeError('injected')):self.worker.tick()
        self.assertEqual(self.db.analysis_jobs.find_one()['state'],'retry')
        self.assertEqual(self.db.assessment_results.count_documents({}),0)
        self.assertFalse(self.db.measurement_requests.find_one()['finalized'])
        self.b.b.time+=timedelta(seconds=2)
        self.assertEqual(self.worker.tick(),1)

    def test_claim_crash_recovers_after_expiry_and_old_worker_cannot_commit(self):
        self.ready();self.worker.enqueue_pending();captured={}
        original=self.worker._commit
        def lose_claim(job,snapshot,payload):
            captured.update(job=job,snapshot=snapshot,payload=payload)
            self.b.b.time+=timedelta(seconds=61)
            return original(job,snapshot,payload)
        with patch.object(self.worker,'_commit',side_effect=lose_claim):self.worker.run_one()
        self.assertEqual(self.db.assessment_results.count_documents({}),0)
        self.assertEqual(self.worker.tick(),1)

    def test_cancel_between_computation_and_commit_does_not_finalize(self):
        self.ready();original=self.worker._compute
        def compute(snapshot):
            r=original(snapshot);self.service.cancel_request(self.operator,self.request_id);return r
        with patch.object(self.worker,'_compute',side_effect=compute):self.worker.tick()
        self.assertEqual(self.db.assessment_results.count_documents({}),0)
        self.assertFalse(self.db.measurement_requests.find_one()['metadata_finalized'])

    def test_assignment_change_during_compute_discards_stale_output(self):
        self.ready();original=self.worker._compute
        def compute(snapshot):
            r=original(snapshot);self.db.session_assignments.update_one({}, {'$inc':{'assignment_version':1}});return r
        with patch.object(self.worker,'_compute',side_effect=compute):self.worker.tick()
        self.assertEqual(self.db.assessment_results.count_documents({}),0)
        self.assertEqual(self.worker.tick(),1)
        self.assertEqual(self.result()['assignment_version'],2)

    def test_consent_revocation_during_compute_blocks_commit(self):
        self.ready();original=self.worker._compute
        def compute(snapshot):
            r=original(snapshot);self.db.patients.update_one({'_id':snapshot['request']['patient_id']},
                {'$set':{'consent.granted':False},'$inc':{'version':1}});return r
        with patch.object(self.worker,'_compute',side_effect=compute):self.worker.tick()
        self.assertEqual(self.db.assessment_results.count_documents({}),0)

    def test_raw_ttl_keeps_snapshot_but_prevents_recompute(self):
        self.ready();self.worker.tick();saved=copy.deepcopy(self.db.assessment_results.find_one())
        self.db.raw_inbox.delete_many({});r=self.result()
        self.assertFalse(r['raw_available']);self.assertFalse(r['can_recompute'])
        self.assertTrue(r['is_current']);self.assertEqual(saved,self.db.assessment_results.find_one())
        with self.assertRaises(InvalidState):self.worker.request_reanalysis(self.admin,self.request_id)

    def test_new_algorithm_profile_creates_revision_without_overwrite(self):
        self.ready();self.worker.tick();first=self.result();saved=copy.deepcopy(self.db.assessment_results.find_one())
        other=MeasurementResults(self.statuses,quality_profile='experimental')
        other.request_reanalysis(self.admin,self.request_id);self.assertEqual(other.tick(),1)
        self.assertEqual(self.db.assessment_results.count_documents({}),2)
        self.assertEqual(saved,self.db.assessment_results.find_one({'_id':first['_id']}))
        old=other.get_result(self.operator,first['_id']);self.assertFalse(old['is_current'])
        latest=other.list_results(self.operator,first['assessment_id'])[0]
        self.assertEqual(latest['revision'],2);self.assertTrue(latest['is_current'])
        self.assertEqual(latest['previous_result_id'],first['_id'])

    def test_answers_change_creates_new_input_and_preserves_old_typed_answers(self):
        self.ready();self.worker.tick();first=self.result()
        self.db.assessments.update_one({'_id':first['assessment_id']},{'$set':{
            'answers':{'cough':{'type':'boolean','value':False}}},'$inc':{'version':1}})
        self.worker.request_reanalysis(self.admin,self.request_id,reason='input_correction');self.worker.tick()
        second=self.db.assessment_results.find_one({'revision':2})
        self.assertNotEqual(first['input_digest'],second['input_digest'])
        self.assertEqual(second['input_manifest']['answers']['cough']['value'],False)
        self.assertEqual(self.db.assessment_results.find_one({'_id':first['_id']})['input_manifest'],first['input_manifest'])

    def test_read_permissions_and_reanalysis_require_real_server_admin(self):
        self.ready();self.worker.tick();r=self.result()
        with self.assertRaises(AccessDenied):self.worker.get_result({'role':'admin'},r['_id'])
        with self.assertRaises(AccessDenied):self.worker.request_reanalysis(self.operator,self.request_id)
        with self.assertRaises(AccessDenied):self.worker.get_result(Actor(OPERATOR,'site_'+'f'*32),r['_id'])
        self.db.users.update_one({'_id':OPERATOR},{'$set':{'enabled':False}})
        with self.assertRaises(AccessDenied):self.worker.list_results(self.operator,r['assessment_id'])

    def test_finalize_then_fresh_query_releases_lease(self):
        self.ready();self.worker.tick();job=self.service.probe_device(self.operator,self.b.request['device_id'])
        self.service.tick(helpers.helpers.Publisher())
        self.assertEqual(self.b.b.observe(job,last_fence=self.b.request['fence']),'released_finalized')

    def test_recovery_after_lease_deadline_does_not_need_open_web(self):
        self.ready();self.b.b.time+=timedelta(seconds=601);self.service.tick(None)
        self.assertEqual(self.db.measurement_requests.find_one()['state'],'reconciling')
        self.assertEqual(self.worker.tick(),1);self.assertEqual(self.result()['outcome'],'usable')

    def test_new_attempt_selected_but_reanalysis_old_attempt_does_not_replace_it(self):
        self.red=[70000]*1500;self.ir=[80000]*1500;self.ready()
        from measurement_contract import digest
        for row in self.db.raw_inbox.find():
            data=row['data'];data.update(object_temp=None,ambient_temp=None)
            self.db.raw_inbox.update_one({'_id':row['_id']},{'$set':{'data':data,'digest':digest(data)}})
        self.worker.tick();first=self.result();old_request=self.request_id
        job=self.service.probe_device(self.operator,self.b.request['device_id']);self.service.tick(helpers.helpers.Publisher())
        self.b.b.observe(job,last_fence=self.b.request['fence'])
        self.b.request=self.b.b.request(assessment=first['assessment_id']);self.b.session='TEST-HOME-03-second'
        raw,_=pulses();self.red=raw['red'].astype(int).tolist();self.ir=raw['ir'].astype(int).tolist()
        self.ready();self.worker.tick();a=self.db.assessments.find_one({'_id':first['assessment_id']})
        self.assertEqual(a['result_request_id'],self.request_id)
        selected=a['current_result_id']
        other=MeasurementResults(self.statuses,quality_profile='experimental')
        other.request_reanalysis(self.admin,old_request);other.tick(request_id=old_request)
        self.assertEqual(self.db.assessments.find_one({'_id':a['_id']})['current_result_id'],selected)
        self.assertTrue(other.get_result(self.operator,selected)['selected_for_assessment'])

    def test_worker_crash_after_claim_can_be_reclaimed(self):
        self.ready();self.worker.enqueue_pending()
        self.db.analysis_jobs.update_one({}, {'$set':{'state':'running','claim_token':'dead',
            'claim_until':self.b.b.time+timedelta(seconds=60)}})
        self.assertIsNone(self.worker.run_one())
        self.b.b.time+=timedelta(seconds=61)
        self.assertIsNotNone(self.worker.run_one())

    def test_typed_false_unknown_and_absent_answers_have_distinct_input(self):
        self.ready();digests=[]
        for answers in ({},{'cough':{'type':'boolean','value':False}}, {'cough':{'type':'unknown','value':None}}):
            self.db.assessments.update_one({'_id':self.b.request['assessment_id']},{'$set':{'answers':answers}})
            digests.append(self.worker._snapshot(self.request_id)['input_digest'])
        self.assertEqual(len(set(digests)),3)

    def test_expired_raw_before_compute_keeps_final_ack_false(self):
        self.ready();self.db.raw_inbox.update_many({}, {'$set':{'expires_at':self.b.b.time}})
        self.assertEqual(self.worker.tick(),0)
        self.assertFalse(self.db.measurement_requests.find_one()['metadata_finalized'])

    def test_authorized_other_site_cannot_read_or_reanalyze_this_result(self):
        self.ready();self.worker.tick();result=self.result()
        site='site_'+'9'*32;user='usr_'+'8'*32
        self.db.sites.insert_one({'_id':site,'enabled':True,'code':'TEST-DATA05-OTHER'})
        self.db.users.insert_one({'_id':user,'enabled':True,'login':'TEST-DATA05-OTHER',
            'memberships':[{'site_id':site,'role':'admin'}]})
        actor=Actor(user,site)
        with self.assertRaises(RecordNotFound):self.worker.get_result(actor,result['_id'])
        with self.assertRaises(RecordNotFound):self.worker.list_results(actor,result['assessment_id'])
        with self.assertRaises(RecordNotFound):self.worker.request_reanalysis(actor,self.request_id)

    def test_transport_receive_timestamp_does_not_change_input_identity(self):
        self.ready();before=self.worker._snapshot(self.request_id)['input_digest']
        self.db.raw_inbox.update_many({}, {'$set':{'ts':self.b.b.time+timedelta(seconds=10)}})
        self.assertEqual(before,self.worker._snapshot(self.request_id)['input_digest'])

if __name__=='__main__':unittest.main()
