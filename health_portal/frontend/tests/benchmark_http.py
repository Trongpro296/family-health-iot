"""R15 loopback-only HTTP benchmark. No credentials, production or device access.

Start Vite preview snapshots on 5176 (before) / 5177 (after), fixture on 8601.
This measures sequential HTTP payload/latency, not JS execution, FCP/LCP or MongoDB.
"""
import argparse
import gzip
import http.client
import json
import re
import statistics
import time
from pathlib import Path


def get(port, path, method='GET', body=None, headers=None):
    conn = http.client.HTTPConnection('127.0.0.1', port, timeout=20)
    started = time.perf_counter()
    conn.request(method, path, body=body, headers=headers or {})
    res = conn.getresponse()
    payload = res.read()
    result = {'path': path, 'status': res.status, 'bytes': len(payload), 'ms': round((time.perf_counter()-started)*1000, 2)}
    conn.close()
    return result, payload, dict(res.getheaders())


def startup(port):
    first, html, _ = get(port, '/')
    assert first['status'] == 200
    paths = re.findall(r'(?:src|href)="(/[^"?#]+)"', html.decode())
    paths = list(dict.fromkeys(paths))
    records = [first]
    for path in paths:
        record, raw, _ = get(port, path)
        assert record['status'] == 200, (port, path, record['status'])
        records.append(record)
        if path.endswith('.css'):
            fonts = re.findall(r'url\([\"\']?(/assets/[^)\"\']+)', raw.decode())
            for font in dict.fromkeys(fonts):
                record, _, _ = get(port, font)
                records.append(record)
    # Both UIs use the same RAM fixture and have no session for this probe.
    for path in ['/api/bootstrap', '/api/session']:
        record, _, _ = get(8601, path)
        records.append(record)
    return {'requests': len(records), 'bytes': sum(r['bytes'] for r in records), 'ms': round(sum(r['ms'] for r in records), 2), 'records': records}


def demo(legacy=False):
    record, data, headers = get(8601, '/api/demo', 'POST', '{}', {'Content-Type': 'application/json', 'Origin': 'http://127.0.0.1:8601'})
    assert record['status'] == 200
    cookie = headers['Set-Cookie'].split(';')[0]
    payload = json.loads(data)
    auth = {'Cookie': cookie}
    records = [record]
    paths = ['/api/patients?query=', '/api/questionnaire?version=respiratory-intake-draft-v1', '/api/devices', '/api/family'] if legacy else ['/api/family', '/api/devices']
    for path in paths:
        record, data, _ = get(8601, path, headers=auth)
        assert record['status'] == 200
        records.append(record)
        if path == '/api/family':
            member = json.loads(data)['members'][0]['_id']
    if not legacy:
        record, _, _ = get(8601, f'/api/family/{member}/history', headers=auth)
        assert record['status'] == 200
        records.append(record)
    record, _, _ = get(8601, '/api/logout', 'POST', '{}', {**auth, 'Content-Type': 'application/json', 'Origin': 'http://127.0.0.1:8601', 'X-CSRF-Token': payload['csrf']})
    assert record['status'] == 200
    return {'requests': len(records), 'ms': round(sum(r['ms'] for r in records), 2), 'records': records}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    result = {'kind': 'sequential_http_loopback_not_render', 'runs': {}}
    for name, port in [('legacy_same_fixture', 8601), ('react_before', 5176), ('react_after', 5177)]:
        runs = [startup(port) for _ in range(3)]
        result['runs'][name] = {'samples': runs, 'median_ms': statistics.median(r['ms'] for r in runs)}
    result['runs']['demo_legacy_overview'] = {'samples': [demo(legacy=True) for _ in range(3)]}
    result['runs']['demo_react_overview'] = {'samples': [demo() for _ in range(3)]}
    result['bundles'] = {}
    root = Path(__file__).resolve().parents[3]
    for name, directory in [('before', root / '.build/r15-before'), ('after', root / 'health_portal/frontend/dist')]:
        result['bundles'][name] = [{'name': p.name, 'bytes': len(p.read_bytes()), 'gzip_bytes': len(gzip.compress(p.read_bytes()))} for p in sorted((directory/'assets').glob('*.js'))]
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')
    print(json.dumps({name: {'samples_ms': [r['ms'] for r in group['samples']], 'requests': group['samples'][0]['requests'], 'bytes': group['samples'][0].get('bytes')} for name, group in result['runs'].items()}, ensure_ascii=False))
