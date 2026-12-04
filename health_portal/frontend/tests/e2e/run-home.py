"""Manual HOME acceptance only: real An Tam DB, separate loopback/cookie.

Never used by test:e2e. No START, account creation or credential printing.
"""
import argparse
import os
import sys
from pathlib import Path

parser = argparse.ArgumentParser()
parser.add_argument('--manual-home', action='store_true', required=True)
parser.parse_args()
root = Path(__file__).resolve().parents[4]
os.environ['IOT_CONFIG_PROFILE'] = 'antam'
os.environ['ANTAM_ENV_FILE'] = str(root / 'health_portal' / '.env')
sys.path.insert(0, str(root / 'health_portal'))
from server import Portal, create_server

portal = Portal(cookie_name='antam_r16_home_sid')
if not portal.ready:
    raise SystemExit('An Tam is not configured; HOME acceptance refused')
server = create_server(8603, portal=portal)
print('MANUAL HOME: real An Tam DB; 127.0.0.1:8603; separate cookie; login required.', flush=True)
try:
    server.serve_forever()
except KeyboardInterrupt:
    pass
finally:
    server.server_close()
