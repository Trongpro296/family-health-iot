"""DATA-04 order/replay/identity tests; no network or real device."""
import copy,json,sys
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock,patch
from pymongo.errors import OperationFailure
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import test_measurement_service as helpers
from measurement_status import MeasurementStatus
from measurement_contract import status_digest,samples_digest
from health_records import RecordConflict
from model import validate
from storage import MongoStore
from test_firmware_contract import packet
from health_records_demo import ASSESSMENT_B
from collector import configure_callbacks

class MeasurementStatusTests(unittest.TestCase):
    def setUp(self):
        self.b=helpers.MeasurementServiceTests(methodName='runTest');self.b.setUp()
        self.db=self.b.db;self.service=self.b.service
        self.processor=MeasurementStatus(self.service);self.processor.setup()
        self.request=self.b.request();self.session='TEST-HOME-03-sessionA'
        self.store=MongoStore.__new__(MongoStore);self.store.db=self.db

    def status(self,**patch):
        r=self.request
        s={'schema_version':1,'type':'measurement_status','device_id':r['device_id'],'request_id':r['_id'],
            'lease_token':r['lease_token'],'fence':r['fence'],'boot_id':helpers.BOOT,'revision':1,
            'session_id':self.session,'state':'accepted','reason':'none','sample_count':0,'samples_sha256':None,
            'clock_synced':True,'reported_at_s':int(self.b.time.timestamp()),'uptime_ms':1000,**patch}
        s['digest']=status_digest(s);return s

    def ingest(self,s):return self.processor.ingest_status(f"iot/{s['device_id']}/measurement_status",s)

    def adc(self):return [70000+i%17 for i in range(1500)],[80000+i%23 for i in range(1500)]

    def complete(self,**patch):
        red,ir=self.adc()
        values=dict(state='complete',revision=5,sample_count=1500,samples_sha256=samples_digest(red,ir))
        return self.status(**(values|patch))

    def raw(self,notify=True,count=30):
        red,ir=self.adc()
        for batch in range(1,count+1):
            p=packet(batch);start=(batch-1)*50
            p.update(device_id=self.request['device_id'],session_id=self.session,
                     red=red[start:start+50],ir=ir[start:start+50])
            r=validate(json.dumps(p),f"iot/{p['device_id']}/raw",self.b.time)
            self.store.save_raw(r)
            if notify:self.processor.note_raw(p['device_id'],p['session_id'])

    def test_setup_twice_and_accepted_identity_assignment_before_raw(self):
        self.processor.setup();ack=self.ingest(self.status())
        self.assertTrue(ack['saved']);self.assertFalse(ack['finalized'])
        assignment=self.db.session_assignments.find_one({'request_id':self.request['_id']})
        self.assertEqual(assignment['patient_id'],self.request['patient_id'])
        self.assertEqual(assignment['raw_state'],'waiting_manifest')

    def test_raw_before_status_is_unassigned_then_verified_without_raw_edits(self):
        self.raw();before=copy.deepcopy(list(self.db.raw_inbox.find()))
        marker=self.db.unassigned_sessions.find_one();self.assertEqual(marker['state'],'unassigned')
        ack=self.ingest(self.complete())
        self.assertFalse(ack['finalized'])
        a=self.db.session_assignments.find_one();self.assertEqual(a['raw_state'],'verified')
        self.assertEqual(self.db.unassigned_sessions.find_one()['state'],'bound')
        self.assertEqual(list(self.db.raw_inbox.find()),before)
        self.assertEqual(self.db.measurement_requests.find_one({'_id':self.request['_id']})['state'],'analyzing')

    def test_status_before_raw_complete_waits_then_worker_verifies(self):
        ack=self.ingest(self.complete())
        self.assertFalse(ack['finalized']);self.assertEqual(self.db.session_assignments.find_one()['raw_state'],'waiting_raw')
        self.raw(notify=False);self.processor.reconcile_pending()
        self.assertEqual(self.db.session_assignments.find_one()['raw_state'],'verified')
        r=self.db.measurement_requests.find_one({'_id':self.request['_id']})
        self.assertTrue(r['raw_verified']);self.assertFalse(r['metadata_finalized'])

    def test_missing_batch_stays_pending_without_early_finalization(self):
        self.ingest(self.complete());self.raw(count=29)
        self.assertEqual(self.db.session_assignments.find_one()['raw_state'],'waiting_raw')
        self.assertFalse(self.db.measurement_requests.find_one({'_id':self.request['_id']})['finalized'])

    def test_missed_accepted_and_old_revision_cannot_roll_back(self):
        self.raw();self.ingest(self.complete())
        old=self.ingest(self.status())
        self.assertFalse(old['finalized'])
        r=self.db.measurement_requests.find_one({'_id':self.request['_id']})
        self.assertEqual(r['device_state'],'complete');self.assertEqual(r['last_revision'],5)
        self.assertEqual(self.db.session_assignments.count_documents({}),1)

    def test_same_revision_different_digest_persists_conflict_no_ack(self):
        self.ingest(self.status())
        with self.assertRaises(RecordConflict):self.ingest(self.status(uptime_ms=2000))
        self.assertEqual(self.db.measurement_status_inbox.find_one()['processing_state'],'conflict')
        self.assertEqual(self.processor.flush_acks(helpers.Publisher()),0)
        self.assertTrue(self.db.measurement_requests.find_one({'_id':self.request['_id']})['binding_conflict'])

    def test_duplicate_status_and_ack_retry_after_transport_loss(self):
        s=self.status();first=self.ingest(s)
        self.processor.flush_acks(helpers.Publisher())
        self.assertEqual(self.ingest(s),first)
        publisher=helpers.Publisher();self.processor.flush_acks(publisher)
        self.assertEqual(len(publisher.calls),1)
        self.assertEqual(self.db.measurement_status_inbox.count_documents({}),1)
        self.assertEqual(self.db.session_assignments.count_documents({}),1)

    def test_unknown_request_is_durable_pending_and_recovers_after_restore(self):
        saved=self.db.measurement_requests.find_one({'_id':self.request['_id']})
        self.db.measurement_requests.delete_one({'_id':self.request['_id']})
        ack=self.ingest(self.status());self.assertFalse(ack['finalized'])
        self.assertEqual(self.db.session_assignments.count_documents({}),0)
        self.db.measurement_requests.insert_one(saved)
        self.processor.reconcile_pending()
        self.assertEqual(self.db.session_assignments.count_documents({}),1)

    def test_wrong_identity_and_topic_rejected(self):
        with self.assertRaises(RecordConflict):self.ingest(self.status(lease_token='0'*32))
        self.assertEqual(self.db.session_assignments.count_documents({}),0)
        with self.assertRaises(ValueError):self.processor.ingest_status('iot/OTHER/measurement_status',self.status())
        with self.assertRaises(ValueError):self.processor.ingest_status(f"iot/{helpers.DEVICE}/measurement_status",self.status(),True)

    def test_raw_sha_mismatch_blocks_ack_and_assignment_not_given_to_other_person(self):
        self.raw();before=copy.deepcopy(list(self.db.raw_inbox.find()))
        with self.assertRaises(RecordConflict):self.ingest(self.complete(samples_sha256='0'*64))
        self.assertEqual(self.db.session_assignments.find_one()['raw_state'],'conflict')
        self.assertEqual(self.processor.flush_acks(helpers.Publisher()),0)
        self.assertEqual(list(self.db.raw_inbox.find()),before)

    def test_raw_batch_manifest_inconsistency_is_not_complete(self):
        self.raw(notify=False)
        self.db.raw_inbox.update_one({'data.batch_index':2},{'$set':{'data.batch_total':29}})
        with self.assertRaises(RecordConflict):self.ingest(self.complete())

    def test_failed_zero_raw_finalizes_only_after_status_persisted(self):
        s=self.status(state='failed',reason='interrupted',revision=3)
        ack=self.ingest(s);self.assertTrue(ack['finalized'])
        publisher=helpers.Publisher(callback=lambda message:self.assertTrue(self.db.measurement_status_inbox.find_one()))
        self.processor.flush_acks(publisher)
        self.assertTrue(publisher.calls[0][1]['finalized'])
        job=self.b.service.probe_device(self.b.operator,helpers.DEVICE);self.b.service.tick(helpers.Publisher())
        self.assertEqual(self.b.observe(job,last_fence=self.request['fence']),'released_finalized')

    def test_same_session_cannot_be_assigned_to_second_request(self):
        self.ingest(self.status(state='failed',reason='interrupted',revision=3))
        job=self.b.service.probe_device(self.b.operator,helpers.DEVICE);self.b.service.tick(helpers.Publisher())
        self.b.observe(job,last_fence=self.request['fence'])
        self.request=self.b.request(ASSESSMENT_B)
        with self.assertRaises(RecordConflict):self.ingest(self.status())
        self.assertEqual(self.db.session_assignments.count_documents({}),1)

    def test_request_session_cannot_change_even_in_stale_message(self):
        self.ingest(self.status(revision=3))
        with self.assertRaises(RecordConflict):self.ingest(self.status(session_id='different-session',revision=1))

    def test_legacy_raw_is_never_assigned_by_latest_person(self):
        self.raw();self.assertEqual(self.db.session_assignments.count_documents({}),0)
        self.assertEqual(self.db.unassigned_sessions.find_one()['state'],'unassigned')

    def test_publish_failure_keeps_metadata_ack_retryable(self):
        self.ingest(self.status());self.processor.flush_acks(helpers.Publisher(fail=True))
        self.assertEqual(self.db.measurement_metadata_acks.find_one()['state'],'retry')
        self.b.time+=helpers.timedelta(seconds=2)
        publisher=helpers.Publisher();self.processor.flush_acks(publisher)
        self.assertEqual(len(publisher.calls),1)

    def test_collector_routes_status_after_commit_and_keeps_old_routes(self):
        client,monitor=Mock(),Mock()
        client.publish.return_value=SimpleNamespace(rc=0)
        configure_callbacks(client,self.store,monitor,measurement=self.service,statuses=self.processor)
        s=self.status();msg=SimpleNamespace(topic=f"iot/{helpers.DEVICE}/measurement_status",payload=json.dumps(s).encode(),retain=False,qos=1,mid=1)
        client.publish.side_effect=lambda *a,**k:(self.assertEqual(self.db.session_assignments.count_documents({}),1) or SimpleNamespace(rc=0))
        client.on_message(client,None,msg)
        self.assertTrue(client.publish.call_args.args[0].endswith('/measurement_status_ack'))
        self.assertEqual(self.db.measurement_status_inbox.count_documents({}),1)

    def test_database_failure_never_publishes_application_ack(self):
        client,monitor=Mock(),Mock()
        configure_callbacks(client,self.store,monitor,measurement=self.service,statuses=self.processor)
        msg=SimpleNamespace(topic=f"iot/{helpers.DEVICE}/measurement_status",payload=json.dumps(self.status()).encode(),retain=False,qos=1,mid=1)
        with patch.object(self.b.records,'_write',side_effect=OperationFailure('injected')):
            client.on_message(client,None,msg)
        client.publish.assert_not_called()
        client.disconnect.assert_called_once()
        self.assertEqual(self.db.measurement_status_inbox.count_documents({}),0)

    def test_rejected_no_session_requires_expiry_and_fresh_negative_proof(self):
        s=self.status(state='rejected',reason='busy',session_id=None)
        self.assertTrue(self.ingest(s)['finalized'])
        self.assertEqual(self.db.session_assignments.count_documents({}),0)
        job=self.service.probe_device(self.b.operator,helpers.DEVICE);self.service.tick(helpers.Publisher())
        self.b.observe(job)
        self.assertEqual(self.db.device_leases.find_one()['owner_request'],self.request['_id'])
        self.b.time+=helpers.timedelta(seconds=31)
        job=self.b.reconcile_query()
        self.assertEqual(self.b.observe(job),'released_not_started')
        self.assertEqual(self.db.measurement_requests.find_one()['state'],'rejected')

    def test_terminal_replay_after_lease_release_still_acknowledged(self):
        s=self.status(state='failed',reason='interrupted',revision=3)
        self.ingest(s)
        job=self.service.probe_device(self.b.operator,helpers.DEVICE);self.service.tick(helpers.Publisher())
        self.b.observe(job,last_fence=self.request['fence'])
        self.assertTrue(self.ingest(s)['finalized'])

    def test_raw_replay_preserves_later_result_finalization(self):
        self.raw();self.ingest(self.complete())
        # Simulate the trusted DATA-05 transaction boundary, not an analysis result.
        self.db.measurement_requests.update_one({'_id':self.request['_id']},{'$set':{
            'state':'completed','finalized':True,'metadata_finalized':True}})
        self.processor.note_raw(self.request['device_id'],self.session)
        self.assertEqual(self.db.measurement_requests.find_one()['state'],'completed')
        self.assertTrue(self.processor.queue_current_ack(self.request['_id'])['finalized'])

    def test_unexpected_raw_after_zero_sample_terminal_marks_conflict(self):
        self.ingest(self.status(state='failed',reason='interrupted'))
        self.raw(count=1)
        self.assertTrue(self.db.measurement_requests.find_one()['binding_conflict'])
        self.assertEqual(self.processor.flush_acks(helpers.Publisher()),0)

if __name__=='__main__':unittest.main()
