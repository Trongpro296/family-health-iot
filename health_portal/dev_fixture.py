"""Isolated RAM-only dev fixture server for React development (default 127.0.0.1:8601).

Never reads health_portal/.env, connects to MongoDB Atlas/MQTT, or starts a collector.
Uses a separate cookie name (antam_dev_sid) so dev sessions never overwrite antam_sid at 8600.
"""
import argparse
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def _isolate_environment():
    for key in list(os.environ):
        if key.startswith('ANTAM_'):
            del os.environ[key]
    # Point ANTAM_ENV_FILE to a non-existent sentinel so config loads blank defaults only.
    os.environ['ANTAM_ENV_FILE'] = str(ROOT / '.dev-fixture-isolated-no-env')


if __name__ == '__main__':
    _isolate_environment()

if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import server  # noqa: E402


def assert_isolated_config():
    forbidden = (
        server.config.MONGO_APP_URI,
        server.config.MONGO_SERVICE_URI,
        server.config.MONGO_SCHEMA_URI,
        server.config.MONGO_URI,
        server.config.HEALTH_SITE_ID,
        server.config.MQTT_HOST,
        server.config.TELEGRAM_BOT_TOKEN,
    )
    if any(forbidden) or server.config.MEASUREMENT_CONTROL_ENABLED or server.config.HEALTH_LIFECYCLE_ENABLED:
        raise RuntimeError('Dev fixture refuses to run with real Atlas/MQTT credentials or production flags.')


def create_dev_fixture_server(port=8601, cookie_name='antam_dev_sid', frontend='legacy', dist_dir=None):
    portal = server.Portal(cookie_name=cookie_name, demo_only=True)
    return server.create_server(port=port, portal=portal, frontend=frontend, dist_dir=dist_dir)


if __name__ == '__main__':
    assert_isolated_config()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--port', type=int, default=8601)
    parser.add_argument('--cookie-name', default='antam_dev_sid')
    parser.add_argument('--frontend', choices=('legacy','react'), default='legacy')
    parser.add_argument('--dist-dir', type=Path)
    parser.add_argument('--check', action='store_true', help='Verify isolated config without binding a port')
    args = parser.parse_args()
    if args.check:
        probe_portal = server.Portal(cookie_name=args.cookie_name, demo_only=True)
        assert not probe_portal.ready
        print(f'ISOLATED_OK cookie={probe_portal.cookie_name} demo_only={probe_portal.demo_only}', flush=True)
        raise SystemExit(0)
    httpd = create_dev_fixture_server(port=args.port, cookie_name=args.cookie_name, frontend=args.frontend, dist_dir=args.dist_dir)
    print(
        f'An Tâm RAM Fixture: http://127.0.0.1:{httpd.server_port} (cookie={httpd.portal.cookie_name}, demo_only=True)',
        flush=True,
    )
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        httpd.server_close()
