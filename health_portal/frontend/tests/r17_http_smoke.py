"""GET-only verification of our loopback portal mode. Never logs in or STARTs."""
import argparse
import hashlib
import http.client
import json
from datetime import datetime,timezone
from pathlib import Path

parser=argparse.ArgumentParser()
parser.add_argument('--port',type=int,choices=(8600,8604),required=True)
parser.add_argument('--expect',choices=('legacy','react'),required=True)
parser.add_argument('--stage',required=True)
args=parser.parse_args()

def get(path):
    connection=http.client.HTTPConnection('127.0.0.1',args.port,timeout=15)
    connection.request('GET',path)
    response=connection.getresponse();data=response.read();headers=dict(response.getheaders());status=response.status
    connection.close()
    return status,data,headers

status,body,headers=get('/api/bootstrap')
bootstrap=json.loads(body)
assert status==200 and bootstrap['frontend']==args.expect
assert headers['Cache-Control']=='no-store' and 'Access-Control-Allow-Origin' not in headers
status,body,headers=get('/')
assert status==200 and headers['Content-Type']=='text/html; charset=utf-8'
assert "script-src 'self'" in headers['Content-Security-Policy'] and 'unsafe-inline' not in headers['Content-Security-Policy']
if args.expect=='legacy':assert b'/app.js' in body
else:assert b'/assets/index-' in body and b'/src/main.jsx' not in body
row={'stage':args.stage,'port':args.port,'frontend':args.expect,'build_id':bootstrap['build_id'],
     'checked_at':datetime.now(timezone.utc).isoformat(),'get_only':True,'root_sha256':hashlib.sha256(body).hexdigest(),
     'same_origin':True,'csp_strict':True,'login_ready':bootstrap['login_ready']}
target=Path(__file__).resolve().parents[1]/'docs/evidence/R17/switch-smoke.json'
rows=json.loads(target.read_text(encoding='utf-8')) if target.exists() else []
rows.append(row);target.write_text(json.dumps(rows,indent=2),encoding='utf-8')
print(json.dumps(row))
