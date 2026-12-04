"""Isolated R01 visual review fixture. Never loads the production profile."""
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[5]
EMPTY = ROOT / '.build' / 'r01-visual-empty.env'
EMPTY.parent.mkdir(exist_ok=True)
EMPTY.write_text('', encoding='utf-8')
for key in list(os.environ):
    if key.startswith('ANTAM_'):
        del os.environ[key]
os.environ['ANTAM_ENV_FILE'] = str(EMPTY)
sys.path.insert(0, str(ROOT / 'health_portal'))
import server

assert not any((server.config.MONGO_APP_URI, server.config.MONGO_SERVICE_URI,
                server.config.MONGO_SCHEMA_URI, server.config.MQTT_HOST))
COOKIE = 'antam_r01_demo_sid'

class VisualPortal(server.Portal):
    @property
    def ready(self):
        return False

    def production_api(self):
        raise server.InvalidState('not_configured')

class VisualHandler(server.Handler):
    def cookie(self, sid):
        return super().cookie(sid).replace('antam_sid=', COOKIE + '=', 1)

    def context(self, *, validate=True):
        cookies = server.SimpleCookie()
        cookies.load(self.headers.get('Cookie', ''))
        sid = cookies[COOKIE].value if COOKIE in cookies else ''
        with self.server.portal.lock:
            row = self.server.portal.sessions.get(sid)
        if not row:
            raise server.AccessDenied('no_session')
        try:
            if validate:
                row['api'].peek(row['token'])
        except server.AccessDenied:
            with self.server.portal.lock:
                self.server.portal.sessions.pop(sid, None)
            raise
        return sid, row

if __name__ == '__main__':
    http = server.ThreadingHTTPServer(('127.0.0.1', 8609), VisualHandler)
    http.portal = VisualPortal()
    print('R01 RAM-only fixture: 127.0.0.1:8609; isolated cookie', flush=True)
    try:
        http.serve_forever()
    finally:
        http.server_close()
