"""R16 acceptance controls, RAM-only and never imported by production server."""
import hmac
import json
import os
import secrets
import sys
from http.server import ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[4]
# Must happen before importing dev_fixture: that module itself imports server.
for key in list(os.environ):
    if key.startswith('ANTAM_'):
        del os.environ[key]
os.environ['IOT_CONFIG_PROFILE'] = 'antam'
os.environ['ANTAM_ENV_FILE'] = str(ROOT / 'health_portal' / '.dev-fixture-isolated-no-env')
sys.path.insert(0, str(ROOT / 'health_portal'))
from dev_fixture import _isolate_environment
_isolate_environment()
import server
from dev_fixture import assert_isolated_config


class R16Handler(server.Handler):
    def r16_context(self):
        sid, row = self.context()
        db = row['api'].records.db
        if not (self.server.portal.demo_only and self.server.portal.cookie_name == 'antam_r16_sid'
                and row['demo'] and type(db).__module__.startswith('mongomock')):
            raise server.AccessDenied('r16_ram_only')
        return sid, row

    def route(self, method):
        path = urlsplit(self.path).path
        if path == '/api/r16/control':
            _, row = self.r16_context()
            if method != 'POST':
                return self.respond(405, {'error': 'POST only'})
            if not hmac.compare_digest(self.headers.get('X-CSRF-Token', ''), row['csrf']):
                return self.respond(403, {'error': 'CSRF required'})
            length = int(self.headers.get('Content-Length', '0'))
            if not 0 < length <= 2048 or self.headers.get_content_type() != 'application/json':
                raise ValueError('invalid_control_body')
            data = json.loads(self.rfile.read(length))
            action = data.get('action')
            api, token = row['api'], row['token']
            actor = api.auth.peek(token)
            if action in ('forbid_next', 'conflict_next'):
                row['r16_fault'] = 403 if action == 'forbid_next' else 409
            elif action in ('admin', 'operator'):
                api.records.db.users.update_one({'_id': actor.user_id}, {'$set': {
                    'memberships': [{'site_id': actor.site_id, 'role': action}]}})
            elif action == 'revoke':
                api.logout(token)
            elif action == 'hold_uploading':
                patient = api.call(token, 'patients.get', patient_id=data.get('patient_id'))
                request = api.records.db.measurement_requests.find_one({'patient_id': patient['_id'], 'state': 'acquiring'})
                if not request:
                    raise ValueError('acquiring_request_required')
                sim = row['sim']
                original = sim._ingest_status
                class UploadPaused(Exception):
                    pass
                def ingest_before_complete(req, state, **args):
                    if state == 'complete':
                        raise UploadPaused()
                    return original(req, state, **args)
                sim._ingest_status = ingest_before_complete
                try:
                    sim._write_raw_and_complete(request, 'good')
                except UploadPaused:
                    pass
                finally:
                    sim._ingest_status = original
            elif action == 'seed_history':
                patient = api.call(token, 'patients.get', patient_id=data.get('patient_id'))
                for _ in range(6):
                    visit = api.call(token, 'assessments.create', patient_id=patient['_id'],
                        expected_patient_version=patient['version'], reason='Đo định kỳ R16',
                        questionnaire_version='family-routine-v1',
                        operation_id='op_' + secrets.token_hex(16))
                    visit = api.call(token, 'assessments.submit', assessment_id=visit['_id'],
                        expected_version=visit['version'], strict_questionnaire=True,
                        operation_id='op_' + secrets.token_hex(16))
                    row['sim'].run('probe_ready')
                    request = api.call(token, 'measurements.create', assessment_id=visit['_id'],
                        device='TEST-HOME-DEMO', operation_id='op_' + secrets.token_hex(16))
                    row['sim'].run('complete_good', request_id=request['_id'])
            else:
                raise ValueError('unknown_r16_action')
            return self.respond(200, {'ok': True, 'action': action, 'ram_only': True})
        if method == 'PATCH' and path.startswith(('/api/visits/', '/api/patients/')):
            _, row = self.r16_context()
            if self.headers.get('X-CSRF-Token') == row['csrf'] and row.get('r16_fault'):
                status = row.pop('r16_fault')
                # Consume request bytes, but never commit a mutation on an injected error.
                self.rfile.read(int(self.headers.get('Content-Length', '0')))
                return self.respond(status, {'error': f'R16 RAM: lỗi kiểm thử {status}',
                    'code': 'version_conflict' if status == 409 else 'csrf_test_forbidden'})
        return super().route(method)


def create_fixture(port=8602):
    assert_isolated_config()
    httpd = ThreadingHTTPServer(('127.0.0.1', port), R16Handler)
    httpd.portal = server.Portal(cookie_name='antam_r16_sid', demo_only=True)
    httpd.frontend = server.StaticFrontend('legacy')
    return httpd


if __name__ == '__main__':
    httpd = create_fixture()
    print('R16 RAM-only fixture: 127.0.0.1:8602, cookie antam_r16_sid, no Atlas/MQTT', flush=True)
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        httpd.server_close()
