"""R16 HTTP E2E against an ephemeral loopback portal and per-session mongomock.

This is the API layer, not browser automation. Browser acceptance is recorded
separately in docs/evidence/R16/browser-review.md. No target URL is accepted.
"""
import json
import os
import sys
import time
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
for key in list(os.environ):
    if key.startswith('ANTAM_'):
        del os.environ[key]
os.environ['IOT_CONFIG_PROFILE'] = 'antam'
os.environ['ANTAM_ENV_FILE'] = str(ROOT / 'health_portal' / '.dev-fixture-isolated-no-env')
sys.path.insert(0, str(ROOT / 'health_portal'))
from dev_fixture import _isolate_environment
_isolate_environment()
from test_server import PortalTests
from server import Portal
from fixture_r16 import R16Handler
from dev_fixture import assert_isolated_config
assert_isolated_config()


class FamilyE2E(PortalTests):
    def setUp(self):
        self.server.portal = Portal(cookie_name='antam_r16_sid', demo_only=True)
        self.cookie = ''
        self.csrf = ''
        self.host = f'127.0.0.1:{self.server.server_port}'

    def test_routine_complete_journal_export_scope_and_pending_deletion(self):
        row = self.demo()
        people = self.patients()
        a, b = people[0], people[1]
        visit = self.routine(a)
        self.assertEqual(row['api'].records.db.measurement_requests.count_documents({}), 0)
        self.assertEqual(visit['questionnaire_version'], 'family-routine-v1')
        self.assertEqual(visit['answers'], {})
        self.assertEqual(self.routine(a)['_id'], visit['_id'])
        for action in ['probe_ready']:
            self.assertEqual(self.request('/api/demo/device/simulate', 'POST', {'action': action})[0], 200)
        args = {'assessment_id': visit['_id'], 'device_id': 'TEST-HOME-DEMO', 'operation_id': 'op_' + 'b' * 32}
        status, started, _ = self.request('/api/measurements', 'POST', args)
        self.assertEqual(status, 200, started)
        request_id = started['request']['_id']
        self.assertEqual(self.request('/api/measurements', 'POST', args)[1]['request']['_id'], request_id)
        self.assertEqual(self.request('/api/visits/' + visit['_id'] + '/journal', 'POST', {
            'expected_version': visit['version'], 'entry': {'time_of_day': '', 'activity': '', 'note': ''}
        })[0], 409)
        self.assertEqual(self.request('/api/demo/device/simulate', 'POST', {'action': 'step_next', 'request_id': request_id})[0], 200)
        # GETs represent refresh: no implicit START and the same identity survives.
        self.assertEqual(self.request('/api/measurements/' + request_id)[1]['request']['_id'], request_id)
        self.assertEqual(row['api'].records.db.measurement_requests.count_documents({}), 1)
        self.assertEqual(self.request('/api/demo/device/simulate', 'POST', {'action': 'complete_good', 'request_id': request_id})[0], 200)
        results = self.request('/api/results?assessment_id=' + visit['_id'])[1]['results']
        saved = next(result for result in results if result['is_current'])
        metrics = saved['metrics']
        fresh = self.request('/api/visits/' + visit['_id'])[1]['visit']
        entry = {'time_of_day': 'morning', 'activity': 'resting', 'note': 'Nhật ký tổng hợp R16'}
        path = '/api/visits/' + visit['_id'] + '/journal'
        status, updated, _ = self.request(path, 'POST', {'expected_version': fresh['version'], 'entry': entry})
        self.assertEqual(status, 200, updated)
        self.assertEqual(self.request(path, 'POST', {'expected_version': fresh['version'], 'entry': entry})[0], 409)
        self.assertEqual(self.request('/api/results?assessment_id=' + visit['_id'])[1]['results'][0]['metrics'], metrics)
        self.assertEqual(self.request('/api/family/' + b['_id'] + '/history')[1]['results'], [])
        export_path = '/api/family/' + a['_id'] + '/export'
        self.assertEqual(self.request(export_path, 'POST', {'confirmed_patient_id': b['_id']})[0], 400)
        self.assertEqual(self.request(export_path, 'POST', {'confirmed_patient_id': a['_id']}, extra={'X-CSRF-Token': ''})[0], 403)
        status, exported, _ = self.request(export_path, 'POST', {'confirmed_patient_id': a['_id']})
        self.assertEqual(status, 200)
        self.assertEqual(exported['export']['patient_id'], a['_id'])
        self.assertTrue(all(result['patient_id'] == a['_id'] for result in exported['export']['results']))
        db = row['api'].records.db
        foreign = 'pat_' + 'f' * 32
        db.patients.insert_one({**a, '_id': foreign, 'site_id': 'site_' + 'f' * 32})
        self.assertEqual(self.request('/api/family/' + foreign + '/export', 'POST', {'confirmed_patient_id': foreign})[0], 404)
        current = self.request('/api/patients/' + a['_id'])[1]['patient']
        status, requested, _ = self.request('/api/family/' + a['_id'] + '/privacy-request', 'POST', {'expected_version': current['version']})
        self.assertEqual(status, 200)
        self.assertEqual(db.data_deletion_jobs.count_documents({}), 0)
        # Only the synthetic RAM membership is elevated to exercise the admin HTTP boundary.
        actor = row['api'].auth.peek(row['token'])
        db.users.update_one({'_id': actor.user_id}, {'$set': {'memberships': [{'site_id': actor.site_id, 'role': 'admin'}]}})
        status, approved, _ = self.request('/api/family/' + a['_id'] + '/approve-deletion', 'POST', {
            'confirmed_patient_id': a['_id'], 'expected_version': requested['patient']['version']
        })
        self.assertEqual(status, 200, approved)
        self.assertEqual(approved['state'], 'pending')
        self.assertFalse(approved['lifecycle_enabled'])
        self.assertEqual(self.request('/api/deletions/' + approved['job_id'])[1]['job']['state'], 'pending')
        self.assertIsNotNone(db.patients.find_one({'_id': a['_id']}))


class RecordingResult(unittest.TextTestResult):
    def startTest(self, test):
        self.case_start = time.perf_counter()
        super().startTest(test)

    def stopTest(self, test):
        rows.append({'case': test._testMethodName, 'seconds': round(time.perf_counter() - self.case_start, 3)})
        super().stopTest(test)


class FixtureControlE2E(FamilyE2E):
    def setUp(self):
        super().setUp()
        self.server.RequestHandlerClass = R16Handler

    def test_r16_controls_require_ram_cookie_origin_and_csrf(self):
        row = self.demo()
        patient = self.patients()[0]
        control = '/api/r16/control'
        self.assertEqual(self.request(control, 'POST', {'action': 'admin'}, extra={'X-CSRF-Token': ''})[0], 403)
        self.assertEqual(self.request(control, 'POST', {'action': 'admin'}, extra={'Origin': 'https://foreign.example'})[0], 403)
        self.assertEqual(self.request('/api/session')[1]['context']['role'], 'operator')
        self.assertEqual(self.request(control, 'POST', {'action': 'forbid_next'})[0], 200)
        path = '/api/patients/' + patient['_id']
        body = {'expected_version': patient['version'], 'display_name': 'R16 kept', 'birth': patient['birth'], 'consent_granted': True}
        self.assertEqual(self.request(path, 'PATCH', body)[0], 403)
        self.assertEqual(row['api'].records.db.patients.find_one({'_id': patient['_id']})['version'], patient['version'])
        self.assertEqual(self.request(path, 'PATCH', body)[0], 200)
        self.assertEqual(self.request(control, 'POST', {'action': 'admin'})[0], 200)
        self.assertEqual(self.request('/api/session')[1]['context']['role'], 'admin')
        self.server.portal.demo_only = False
        self.assertEqual(self.request(control, 'POST', {'action': 'operator'})[0], 401)

    def test_r16_seed_history_uses_measurement_pipeline_and_revoke(self):
        row = self.demo()
        patient = self.patients()[0]
        self.assertEqual(self.request('/api/r16/control', 'POST', {'action': 'seed_history', 'patient_id': patient['_id']})[0], 200)
        history = self.request('/api/family/' + patient['_id'] + '/history')[1]
        self.assertEqual(len(history['results']), 6)
        self.assertEqual(row['api'].records.db.measurement_requests.count_documents({'state': 'completed'}), 6)
        self.assertEqual(self.request('/api/r16/control', 'POST', {'action': 'revoke'})[0], 200)
        self.assertEqual(self.request('/api/session')[0], 401)

    def test_r16_upload_pause_keeps_request_and_can_complete(self):
        row = self.demo()
        patient = self.patients()[0]
        visit = self.routine(patient)
        self.request('/api/demo/device/simulate', 'POST', {'action': 'probe_ready'})
        status, response, _ = self.request('/api/measurements', 'POST', {
            'assessment_id': visit['_id'], 'device_id': 'TEST-HOME-DEMO', 'operation_id': 'op_' + 'e' * 32})
        self.assertEqual(status, 200)
        rid = response['request']['_id']
        for _ in range(4):
            self.request('/api/demo/device/simulate', 'POST', {'action': 'step_next', 'request_id': rid})
        status, _, _ = self.request('/api/r16/control', 'POST', {'action': 'hold_uploading', 'patient_id': patient['_id']})
        self.assertEqual(status, 200)
        self.assertEqual(self.request('/api/measurements/' + rid)[1]['request']['state'], 'uploading')
        self.assertEqual(row['api'].records.db.measurement_requests.count_documents({'patient_id': patient['_id']}), 1)
        self.request('/api/demo/device/simulate', 'POST', {'action': 'complete_good', 'request_id': rid})
        self.assertEqual(self.request('/api/measurements/' + rid)[1]['request']['state'], 'completed')

    def test_r16_cancel_after_raw_commit_preserves_manifest(self):
        self.demo()
        patient = self.patients()[0]
        visit = self.routine(patient)
        self.request('/api/demo/device/simulate', 'POST', {'action': 'probe_ready'})
        status, response, _ = self.request('/api/measurements', 'POST', {
            'assessment_id': visit['_id'], 'device_id': 'TEST-HOME-DEMO', 'operation_id': 'op_' + 'd' * 32})
        self.assertEqual(status, 200)
        rid = response['request']['_id']
        for _ in range(4):
            self.request('/api/demo/device/simulate', 'POST', {'action': 'step_next', 'request_id': rid})
        self.assertEqual(self.request('/api/r16/control', 'POST', {'action': 'hold_uploading', 'patient_id': patient['_id']})[0], 200)
        before = self.request('/api/measurements/' + rid)[1]['request']
        self.assertEqual(before['sample_count'], 1500)
        self.assertEqual(self.request('/api/measurements/' + rid + '/cancel', 'POST', {})[0], 200)
        self.assertEqual(self.request('/api/demo/device/simulate', 'POST', {'action': 'cancel_on_device', 'request_id': rid})[0], 200)
        after = self.request('/api/measurements/' + rid)[1]['request']
        self.assertEqual(after['state'], 'cancelled')
        self.assertEqual(after['sample_count'], 1500)
        self.assertEqual(after['expected_samples_sha256'], before['expected_samples_sha256'])


if __name__ == '__main__':
    names = [
        'test_routine_complete_journal_export_scope_and_pending_deletion',
        'test_ui02_intake_draft_branch_pruning_idempotence_and_submit',
        'test_ui03_probe_busy_cancel_remeasure_and_result_flow',
        'test_family_preferences_journal_conflicts_and_reminder_snooze',
        'test_family_history_export_and_privacy_request_do_not_purge',
        'test_session_poll_does_not_extend_idle',
        'test_origin_host_csrf_and_logout',
        'test_uncertain_commit_retry_does_not_duplicate',
        'test_dev_fixture_cookie_isolation_and_login_blocked',
    ]
    rows = []
    # The cookie-isolation case intentionally creates two local mock portals and
    # asserts the default antam_sid alongside antam_dev_sid. Neither is production.
    suite = unittest.TestSuite((PortalTests if name == 'test_dev_fixture_cookie_isolation_and_login_blocked' else FamilyE2E)(name) for name in names)
    suite.addTests(FixtureControlE2E(name) for name in (
        'test_r16_controls_require_ram_cookie_origin_and_csrf',
        'test_r16_seed_history_uses_measurement_pipeline_and_revoke',
        'test_r16_upload_pause_keeps_request_and_can_complete',
        'test_r16_cancel_after_raw_commit_preserves_manifest',
    ))
    result = unittest.TextTestRunner(verbosity=2, resultclass=RecordingResult).run(suite)
    target = ROOT / 'health_portal/frontend/docs/evidence/R16/api-e2e.json'
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps({'layer': 'HTTP API E2E, not browser', 'isolated': True, 'tests': result.testsRun, 'failures': len(result.failures), 'errors': len(result.errors), 'cases': rows}, ensure_ascii=False, indent=2), encoding='utf-8')
    raise SystemExit(not result.wasSuccessful())
