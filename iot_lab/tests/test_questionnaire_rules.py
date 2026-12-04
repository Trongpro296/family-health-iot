"""RULE-01 & UI-02/03 backend tests: questionnaire schema, branch pruning, scope, and device views."""
import copy
import sys
import unittest
from unittest.mock import patch
from datetime import datetime, timedelta, timezone
from pathlib import Path

import mongomock

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from health_records import Actor, HealthRecords, InvalidRecord, InvalidState, RecordConflict
from health_records_demo import SITE, ADMIN, OPERATOR, PATIENT_A, PATIENT_B, ASSESSMENT_A, seed_demo
from health_questionnaire import (
    DEFAULT_QUESTIONNAIRE_VERSION,
    evaluate_intake,
    get_questionnaire,
    list_questionnaires,
    sanitize_answers,
)
from measurement_contract import samples_digest, status_digest
from measurement_results import MeasurementResults
from measurement_service import DeviceBusy, MeasurementService
from measurement_status import MeasurementStatus
from model import validate
from storage import MongoStore

NOW = datetime(2026, 12, 1, 10, 0, tzinfo=timezone.utc)
DEVICE = 'TEST-HOME-UI03'
BOOT = 'boot_' + 'b' * 32


def full_respiratory_answers(**overrides):
    base = {
        'symptom_course': {'type': 'choice', 'value': 'stable'},
        'activity_impact': {'type': 'choice', 'value': 'mild'},
        'has_cough': {'type': 'boolean', 'value': False},
        'shortness_of_breath': {'type': 'boolean', 'value': False},
        'chest_pain_or_pressure': {'type': 'boolean', 'value': False},
        'confusion_or_drowsiness': {'type': 'boolean', 'value': False},
        'fever_chills_reported': {'type': 'unknown', 'value': None},
    }
    base.update(overrides)
    return base


class QuestionnaireRuleTests(unittest.TestCase):
    def setUp(self):
        self.now = NOW
        # TTL must follow the same injected clock as repository operations.
        # Otherwise the fixed-date idempotency record expires with wall time.
        ttl_clock = patch('mongomock.utcnow', side_effect=lambda: self.now.replace(tzinfo=None))
        ttl_clock.start()
        self.addCleanup(ttl_clock.stop)
        self.db = mongomock.MongoClient(tz_aware=True).rule01_unit_test
        self.repo = HealthRecords(self.db, clock=lambda: self.now, transaction_runner=lambda f: f(None))
        self.repo.setup()
        seed_demo(self.repo)
        self.operator = Actor(OPERATOR, SITE)
        self.admin = Actor(ADMIN, SITE)

    def test_schema_catalog_and_unsupported_version_rejected(self):
        items = list_questionnaires()
        self.assertTrue(any(i['questionnaire_version'] == DEFAULT_QUESTIONNAIRE_VERSION for i in items))
        schema = get_questionnaire(DEFAULT_QUESTIONNAIRE_VERSION)
        self.assertEqual(schema['review_status'], 'demo_only')
        self.assertEqual(schema['rules_status'], 'unreviewed')
        with self.assertRaises(InvalidRecord):
            get_questionnaire('../bad')
        with self.assertRaises(InvalidRecord):
            get_questionnaire('unknown-v99')

    def test_branch_pruning_removes_hidden_answers_and_preserves_unknown(self):
        answers = full_respiratory_answers(
            has_cough={'type': 'boolean', 'value': True},
            cough_duration={'type': 'choice', 'value': '3_to_7d'},
            cough_productive={'type': 'boolean', 'value': True},
        )
        kept = sanitize_answers(DEFAULT_QUESTIONNAIRE_VERSION, answers)
        self.assertIn('cough_duration', kept)
        self.assertIn('cough_productive', kept)

        # Switching has_cough to False or Unknown must prune hidden branch keys.
        for new_val in ({'type': 'boolean', 'value': False}, {'type': 'unknown', 'value': None}):
            changed = sanitize_answers(DEFAULT_QUESTIONNAIRE_VERSION, {**answers, 'has_cough': new_val})
            self.assertNotIn('cough_duration', changed)
            self.assertNotIn('cough_productive', changed)

        # Choice 'unknown' normalizes to typed unknown, distinct from False and absent.
        normalized = sanitize_answers(
            DEFAULT_QUESTIONNAIRE_VERSION,
            full_respiratory_answers(symptom_course={'type': 'choice', 'value': 'unknown'}),
        )
        self.assertEqual(normalized['symptom_course'], {'type': 'unknown', 'value': None})
        self.assertNotIn('sore_throat_or_nasal', normalized)

    def test_scope_evaluation_isolates_demo_attention_and_out_of_scope(self):
        answers = full_respiratory_answers(
            chest_pain_or_pressure={'type': 'boolean', 'value': True},
            pregnancy_or_postpartum={'type': 'boolean', 'value': True},
        )
        real_eval = evaluate_intake(
            DEFAULT_QUESTIONNAIRE_VERSION,
            answers,
            age_group_value='adult',
            onset={'precision': 'unknown', 'value': None, 'source': 'reported'},
            review_mode='record_only',
        )
        self.assertFalse(real_eval['in_scope'])
        self.assertIn('pregnancy_or_postpartum', real_eval['out_of_scope_reasons'])
        self.assertEqual(real_eval['demo_attention_flags'], [])
        self.assertIsNone(real_eval['clinical_conclusion'])
        self.assertIn('onset', real_eval['unknown_fields'])

        demo_eval = evaluate_intake(
            DEFAULT_QUESTIONNAIRE_VERSION,
            answers,
            age_group_value='minor',
            review_mode='demo_only',
        )
        self.assertIn('minor_under_18', demo_eval['out_of_scope_reasons'])
        self.assertTrue(demo_eval['demo_attention_flags'])
        self.assertIsNone(demo_eval['clinical_conclusion'])

    def test_strict_submit_requires_visible_required_answers_and_cancel_guards_active(self):
        draft = self.repo.create_assessment(self.operator, PATIENT_A, reason='Ho kham')
        with self.assertRaises(InvalidRecord):
            self.repo.submit_assessment(self.operator, draft['_id'], draft['version'], strict_questionnaire=True)

        # Answering with 'unknown' satisfies required question without defaulting to False.
        updated = self.repo.update_assessment(
            self.operator,
            draft['_id'],
            draft['version'],
            answers=full_respiratory_answers(
                has_cough={'type': 'boolean', 'value': True},
                cough_duration={'type': 'choice', 'value': 'under_3d'},
            ),
            onset={'precision': 'date', 'value': '2026-11-30', 'source': 'reported'},
            notes='Ghi chu ban nhap',
            strict_questionnaire=True,
            operation_id='op_' + '1' * 32,
        )
        # Idempotent retry of update_assessment returns the exact updated draft.
        retried = self.repo.update_assessment(
            self.operator,
            draft['_id'],
            draft['version'],
            answers=full_respiratory_answers(
                has_cough={'type': 'boolean', 'value': True},
                cough_duration={'type': 'choice', 'value': 'under_3d'},
            ),
            onset={'precision': 'date', 'value': '2026-11-30', 'source': 'reported'},
            notes='Ghi chu ban nhap',
            strict_questionnaire=True,
            operation_id='op_' + '1' * 32,
        )
        self.assertEqual(updated['version'], retried['version'])

        submitted = self.repo.submit_assessment(
            self.operator,
            draft['_id'],
            updated['version'],
            strict_questionnaire=True,
            operation_id='op_' + '2' * 32,
        )
        self.assertEqual(submitted['status'], 'submitted')
        self.assertTrue(submitted['scope']['in_scope'])
        # Idempotent submit retry succeeds without raising assessment_not_draft.
        again = self.repo.submit_assessment(
            self.operator,
            draft['_id'],
            updated['version'],
            strict_questionnaire=True,
            operation_id='op_' + '2' * 32,
        )
        self.assertEqual(again['_id'], submitted['_id'])

        # Cancel works when no active measurement request exists.
        cancelled = self.repo.cancel_assessment(self.operator, submitted['_id'], submitted['version'])
        self.assertEqual(cancelled['status'], 'cancelled')

    def test_device_list_hides_other_patient_when_busy_and_allows_partial_remeasure(self):
        service = MeasurementService(self.repo)
        service.setup()
        statuses = MeasurementStatus(service)
        statuses.setup()
        results = MeasurementResults(statuses)
        results.setup()
        service.register_device(self.admin, DEVICE)

        # Before observation, device is not ready.
        initial = service.list_devices(self.operator)[0]
        self.assertFalse(initial['ready_for_request'])
        self.assertIn('never_observed', initial['readiness_reasons'])

        job = service.probe_device(self.operator, DEVICE)
        self.db.measurement_outbox.update_one({'_id': job['_id']}, {'$set': {'first_attempt_at': self.now}})
        snap = {
            'schema_version': 1, 'type': 'device_status', 'device_id': DEVICE, 'command_id': job['_id'],
            'boot_id': BOOT, 'active_request_id': None, 'active_fence': None, 'last_fence': 0,
            'phase': 'idle', 'raw_pending': 0, 'metadata_pending': 0, 'clock_synced': True, 'uptime_ms': 1000,
        }
        service.record_device_observation(f'iot/{DEVICE}/measurement_status', snap)
        ready = service.list_devices(self.operator)[0]
        self.assertTrue(ready['ready_for_request'])

        # Patient A holds device; viewing devices for Patient B must NOT leak A's request/patient ID.
        self.repo.submit_assessment(self.operator, ASSESSMENT_A, 1)
        asm_b = self.repo.create_assessment(self.operator, PATIENT_B, reason='Lượt B')
        asm_b = self.repo.submit_assessment(self.operator, asm_b['_id'], asm_b['version'])
        req_a = service.create_request(self.operator, ASSESSMENT_A, DEVICE, 'op_' + '3' * 32)
        view_for_b = service.list_devices(self.operator, assessment_id=asm_b['_id'])[0]
        self.assertTrue(view_for_b['busy'])
        self.assertFalse(view_for_b['owned_by_assessment'])
        self.assertNotIn(req_a['_id'], str(view_for_b))
        self.assertNotIn(PATIENT_A, str(view_for_b))

        # Active request blocks assessment cancellation.
        with self.assertRaises(InvalidState):
            self.repo.cancel_assessment(self.operator, ASSESSMENT_A, 2)

        # Complete with partial outcome (good IR, flat RED, good temp) and verify remeasure is allowed.
        from test_ppg_reference import pulses
        raw, _ = pulses()
        ir = raw['ir'].astype(int).tolist()
        red = [70000] * 1500
        session_id = 'sess-partial-1'
        s1 = {
            'schema_version': 1, 'type': 'measurement_status', 'device_id': DEVICE, 'request_id': req_a['_id'],
            'lease_token': req_a['lease_token'], 'fence': req_a['fence'], 'boot_id': BOOT, 'revision': 1,
            'session_id': session_id, 'state': 'accepted', 'reason': 'none', 'sample_count': 0,
            'samples_sha256': None, 'clock_synced': True, 'reported_at_s': int(self.now.timestamp()), 'uptime_ms': 2000,
        }
        s1['digest'] = status_digest(s1)
        statuses.ingest_status(f'iot/{DEVICE}/measurement_status', s1)

        store = MongoStore.__new__(MongoStore)
        store.db = self.db
        for batch in range(1, 31):
            start = (batch - 1) * 50
            p = {
                'schema_version': 2, 'device_id': DEVICE, 'session_id': session_id,
                'batch_index': batch, 'batch_total': 30, 'sample_start_index': start, 'sample_count': 50,
                'sample_rate_hz': 100, 'ir': ir[start:start + 50], 'red': red[start:start + 50],
                'object_temp': 34.8 if batch <= 10 else None, 'ambient_temp': 26.5 if batch <= 10 else None,
                'temperature_at_ms': batch * 1000 if batch <= 10 else None,
                'start_read_us': start * 10000, 'end_read_us': (start + 49) * 10000,
                'clock': 'device_uptime', 'clock_synced': True, 'gap_detected': False,
            }
            store.save_raw(validate(p, f'iot/{DEVICE}/raw', self.now))
            statuses.note_raw(DEVICE, session_id)

        s2 = {
            'schema_version': 1, 'type': 'measurement_status', 'device_id': DEVICE, 'request_id': req_a['_id'],
            'lease_token': req_a['lease_token'], 'fence': req_a['fence'], 'boot_id': BOOT, 'revision': 2,
            'session_id': session_id, 'state': 'complete', 'reason': 'none', 'sample_count': 1500,
            'samples_sha256': samples_digest(red, ir), 'clock_synced': True,
            'reported_at_s': int(self.now.timestamp()), 'uptime_ms': 4000,
        }
        s2['digest'] = status_digest(s2)
        statuses.ingest_status(f'iot/{DEVICE}/measurement_status', s2)
        self.assertEqual(results.tick(), 1)
        res = results.list_results(self.operator, ASSESSMENT_A)[0]
        self.assertEqual(res['outcome'], 'partial')

        q2 = service.probe_device(self.operator, DEVICE)
        self.db.measurement_outbox.update_one({'_id': q2['_id']}, {'$set': {'first_attempt_at': self.now}})
        service.record_device_observation(f'iot/{DEVICE}/measurement_status', {
            **snap, 'command_id': q2['_id'], 'last_fence': req_a['fence'],
        })
        req_remeasure = service.create_request(self.operator, ASSESSMENT_A, DEVICE, 'op_' + '4' * 32)
        self.assertNotEqual(req_remeasure['_id'], req_a['_id'])
        reqs = service.list_requests(self.operator, ASSESSMENT_A)
        self.assertEqual(len(reqs), 2)


if __name__ == '__main__':
    unittest.main()
