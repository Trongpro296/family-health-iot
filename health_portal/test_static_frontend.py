"""R17 real HTTP/static boundaries on loopback; all data mutations use RAM."""
import http.client
import json
import tempfile
import threading
import unittest
from unittest.mock import Mock
from datetime import datetime,timedelta,timezone
from pathlib import Path

import mongomock
from server import Portal,create_server,Handler
from static_frontend import StaticFrontend,BuildError,freeze_release
from frontend_switch import inspect_site_idle


def build_fixture(root):
    files = {
        'index.html': b'<!doctype html><html><head><link rel="icon" href="/mark.svg"><link rel="stylesheet" href="/assets/index-12345678.css"></head><body><div id="root"></div><script type="module" src="/assets/index-12345678.js"></script></body></html>',
        'mark.svg': b'<svg xmlns="http://www.w3.org/2000/svg"/>',
        'assets/index-12345678.js': b'import("./History-abcdefgh.js");',
        'assets/History-abcdefgh.js': b'export const page="history";',
        'assets/index-12345678.css': b'@font-face{font-family:Test;src:url("./font-abcdefgh.ttf")}',
        'assets/font-abcdefgh.ttf': b'\x00\x01font\xff',
    }
    manifest = {'index.html': {'isEntry': True,'file':'assets/index-12345678.js','css':['assets/index-12345678.css']},
                'history': {'file':'assets/History-abcdefgh.js'},'font': {'file':'assets/font-abcdefgh.ttf'}}
    files['.vite/manifest.json'] = json.dumps(manifest).encode()
    for name,body in files.items():
        path=root/name;path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(body)
    return files


class StaticHTTPTests(unittest.TestCase):
    def test_cancelled_response_closes_connection_without_second_response(self):
        for error in (BrokenPipeError,ConnectionResetError,ConnectionAbortedError):
            for stage in ('headers','body'):
                with self.subTest(error=error.__name__,stage=stage):
                    handler=Handler.__new__(Handler)
                    handler.send_response=Mock();handler.send_header=Mock()
                    handler.end_headers=Mock(side_effect=error() if stage=='headers' else None)
                    handler.wfile=Mock()
                    handler.wfile.write.side_effect=error() if stage=='body' else None
                    handler.respond(200,{'ok':True})
                    self.assertTrue(handler.close_connection)
                    handler.send_response.assert_called_once_with(200)

    def test_port_cannot_have_two_portal_listeners(self):
        with self.assertRaises(OSError):
            duplicate = create_server(self.server.server_port, Portal(demo_only=True))
            duplicate.server_close()

    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.root=Path(self.temp.name)
        self.files=build_fixture(self.root)
        self.server=create_server(0,Portal(cookie_name='antam_r17_sid',demo_only=True),frontend='react',dist_dir=self.root)
        self.thread=threading.Thread(target=self.server.serve_forever,daemon=True);self.thread.start()
        self.cookie='';self.csrf=''

    def tearDown(self):
        self.server.shutdown();self.server.server_close();self.thread.join();self.temp.cleanup()

    def request(self,path,method='GET',body=None,headers=None):
        host=f'127.0.0.1:{self.server.server_port}'
        h={'Host':host}
        if self.cookie:h['Cookie']=self.cookie
        if body is not None:h.update({'Origin':'http://'+host,'Content-Type':'application/json','X-CSRF-Token':self.csrf})
        h.update(headers or {})
        conn=http.client.HTTPConnection('127.0.0.1',self.server.server_port,timeout=15)
        conn.request(method,path,json.dumps(body) if body is not None else None,h)
        response=conn.getresponse();data=response.read();out=dict(response.getheaders());status=response.status;conn.close()
        return status,json.loads(data) if 'application/json' in out.get('Content-Type','') else data,out

    def demo(self):
        status,data,headers=self.request('/api/demo','POST',{})
        self.assertEqual(status,200,data);self.cookie=headers['Set-Cookie'].split(';')[0];self.csrf=data['csrf']
        return next(iter(self.server.portal.sessions.values()))

    def test_spa_allowlist_deep_routes_and_refresh_queries(self):
        pat='pat_'+'a'*32;asm='asm_'+'b'*32;res='res_'+'c'*64
        paths=['/','/index.html','/login','/overview','/members','/tracking','/history','/devices','/reminders','/help','/privacy?job=del_test','/components',
               f'/members/{pat}/tracking',f'/members/{pat}/tracking/{asm}',f'/members/{pat}/history?from=2026-12-01&page=2',f'/members/{pat}/history/{res}?page=2',f'/members/{pat}/reminders']
        for path in paths:
            with self.subTest(path=path):
                status,body,headers=self.request(path)
                self.assertEqual(status,200);self.assertEqual(body,self.files['index.html'])
                self.assertEqual(headers['Content-Type'],'text/html; charset=utf-8')
                self.assertEqual(headers['Cache-Control'],'no-store')
        self.assertEqual(self.request('/overview','POST',{})[0],405)
        for path in ['/does-not-exist','/members/not-an-id/tracking','/assets/missing.js','/src/main.jsx','/tests/e2e/controls.html']:
            self.assertEqual(self.request(path)[0],404,path)

    def test_mime_hash_etag_fonts_and_immutable_only_for_hashed_assets(self):
        for path,mime in [('/assets/index-12345678.js','text/javascript; charset=utf-8'),('/assets/index-12345678.css','text/css; charset=utf-8'),('/assets/font-abcdefgh.ttf','font/ttf')]:
            with self.subTest(path=path):
                status,body,headers=self.request(path)
                self.assertEqual(status,200);self.assertEqual(body,self.files[path[1:]])
                self.assertEqual(headers['Content-Type'],mime)
                self.assertIn('immutable',headers['Cache-Control'])
                self.assertTrue(headers['ETag'].startswith('"'))
                status,body,_=self.request(path,headers={'If-None-Match':headers['ETag']})
                self.assertEqual((status,body),(304,b''))
        self.assertEqual(self.request('/mark.svg')[2]['Cache-Control'],'no-store')

    def test_no_traversal_env_manifest_or_unlisted_files(self):
        (self.root/'.env').write_text('do-not-serve',encoding='utf-8')
        (self.root/'assets/secret-12345678.js').write_text('do-not-serve',encoding='utf-8')
        for path in ['/../.env','/%2e%2e/.env','/%252e%252e/.env','/assets/../../.env','/assets\\..\\.env','/C:/Windows/win.ini','/assets/index-12345678.js%00','.env','/.env','/.vite/manifest.json','/assets/secret-12345678.js']:
            with self.subTest(path=path):
                status,data,_=self.request(path)
                self.assertEqual(status,404)
                self.assertNotIn('do-not-serve',str(data))

    def test_missing_or_changed_assets_never_fall_back_to_html(self):
        (self.root/'assets/index-12345678.js').write_bytes(b'replaced')
        status,body,headers=self.request('/assets/index-12345678.js')
        self.assertEqual(status,404);self.assertIn('application/json',headers['Content-Type'])
        (self.root/'assets/History-abcdefgh.js').unlink()
        self.assertEqual(self.request('/assets/History-abcdefgh.js')[0],404)

    def test_api_status_json_csrf_and_cookie_are_independent_of_static(self):
        self.assertEqual(self.request('/api/session')[0],401)
        self.demo()
        status,data,headers=self.request('/api/not-a-route')
        self.assertEqual(status,404);self.assertIn('application/json',headers['Content-Type'])
        self.assertEqual(headers['Cache-Control'],'no-store')
        self.assertEqual(self.request('/api/logout','POST',{},headers={'X-CSRF-Token':''})[0],403)
        self.assertEqual(self.request('/api/logout','POST',{},headers={'Origin':'https://foreign.example'})[0],403)
        self.assertEqual(self.request('/api/session')[0],200)
        self.assertEqual(self.request('/api/session',headers={'Cookie':self.cookie.replace('antam_r17_sid','antam_dev_sid')})[0],401)
        csp=self.request('/overview')[2]['Content-Security-Policy']
        self.assertIn("script-src 'self'",csp);self.assertNotIn('unsafe-inline',csp)
        self.assertNotIn('Access-Control-Allow-Origin',headers)

    def test_default_production_cookie_and_rollback_keep_family_data(self):
        self.server.portal=Portal()
        row=self.demo();self.assertTrue(self.cookie.startswith('antam_sid='))
        patient=self.request('/api/patients')[1]['patients'][0]
        _,visit,_=self.request('/api/visits/routine','POST',{'patient_id':patient['_id'],'confirmed':True,'expected_patient_version':patient['version'],'operation_id':'op_'+'a'*32})
        _,prefs,_=self.request('/api/family/'+patient['_id']+'/preferences','POST',{'expected_version':patient['version'],'reminder':{'enabled':True,'time':'08:30','weekdays':[0]}})
        before=row['api'].records.db.patients.find_one({'_id':patient['_id']})
        self.server.frontend=StaticFrontend('legacy')
        status,body,_=self.request('/')
        self.assertEqual(status,200);self.assertIn(b'/app.js',body)
        self.assertEqual(self.request('/api/bootstrap')[1]['frontend'],'legacy')
        self.assertEqual(self.request('/api/visits/'+visit['visit']['_id'])[1]['visit']['questionnaire_version'],'family-routine-v1')
        self.assertEqual(row['api'].records.db.patients.find_one({'_id':patient['_id']}),before)
        self.assertTrue(prefs['patient']['family_reminder']['enabled'])
        self.server.frontend=StaticFrontend('react',self.root)
        self.assertEqual(self.request('/overview')[0],200)
        self.assertEqual(self.request('/api/session')[0],200)

    def test_symlink_asset_escape_is_not_served(self):
        external=self.root.parent/(self.root.name+'-outside.js')
        external.write_bytes(b'outside-file')
        asset=self.root/'assets/index-12345678.js';asset.unlink()
        try:
            try:asset.symlink_to(external)
            except OSError:self.skipTest('OS does not allow creating test symlinks')
            self.assertEqual(self.request('/assets/index-12345678.js')[0],404)
        finally:
            external.unlink(missing_ok=True)


class ReleaseAndIdleTests(unittest.TestCase):
    def test_missing_unsafe_or_inline_build_refused_before_startup(self):
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder)
            with self.assertRaises(BuildError):StaticFrontend('react',root)
            build_fixture(root)
            manifest=root/'.vite/manifest.json';data=json.loads(manifest.read_text())
            data['index.html']['file']='../.env';manifest.write_text(json.dumps(data))
            with self.assertRaises(BuildError):StaticFrontend('react',root)
            build_fixture(root);(root/'index.html').write_text('<script>alert(1)</script>')
            with self.assertRaises(BuildError):StaticFrontend('react',root)

    def test_release_copy_is_complete_stable_and_not_source_or_env(self):
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder);dist=root/'dist';dist.mkdir();build_fixture(dist)
            (dist/'.env').write_text('not-an-asset')
            release=freeze_release(dist,root/'releases')
            self.assertFalse((release/'.env').exists())
            self.assertEqual(freeze_release(dist,root/'releases'),release)
            (dist/'assets/index-12345678.js').write_text('next build')
            self.assertIsNotNone(StaticFrontend('react',release).get('/assets/index-12345678.js'))

    def test_interrupted_release_cannot_be_served_and_resume_does_not_overwrite(self):
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder);dist=root/'dist';dist.mkdir();files=build_fixture(dist)
            build_id=StaticFrontend('react',dist).build_id
            partial=root/'releases'/build_id;asset=partial/'assets/index-12345678.js'
            asset.parent.mkdir(parents=True);asset.write_bytes(files['assets/index-12345678.js'])
            with self.assertRaises(BuildError):StaticFrontend('react',partial)
            self.assertEqual(freeze_release(dist,root/'releases'),partial)
            self.assertIsNotNone(StaticFrontend('react',partial).get('/overview'))
            bad=root/'bad-releases'/build_id/'assets/index-12345678.js'
            bad.parent.mkdir(parents=True);bad.write_bytes(b'never overwrite an unexpected partial file')
            with self.assertRaises(BuildError):freeze_release(dist,root/'bad-releases')
            self.assertEqual(bad.read_bytes(),b'never overwrite an unexpected partial file')

    def test_preflight_is_read_only_and_blocks_active_owned_unreconciled_or_live_command(self):
        db=mongomock.MongoClient(tz_aware=True).r17;site='site_test';now=datetime.now(timezone.utc)
        self.assertTrue(inspect_site_idle(db,site,now)['idle'])
        cases=[('measurement_requests',{'state':'acquiring'}),('device_leases',{'state':'idle','owner_request':'req_x'}),
               ('device_leases',{'state':'reconciling','owner_request':None}),('measurement_outbox',{'state':'pending','not_after':now+timedelta(seconds=30)})]
        for collection,body in cases:
            with self.subTest(collection=collection,body=body):
                inserted=db[collection].insert_one({'site_id':site,**body}).inserted_id
                before=list(db[collection].find())
                self.assertFalse(inspect_site_idle(db,site,now)['idle'])
                self.assertEqual(list(db[collection].find()),before)
                self.assertTrue(inspect_site_idle(db,'other_site',now)['idle'])
                db[collection].delete_one({'_id':inserted})

    def test_actual_compiled_build_validates_when_available(self):
        manifest=Path(__file__).parent/'frontend/dist/.vite/manifest.json'
        if not manifest.exists():self.skipTest('Run npm ci and npm run build for compiled artifact check')
        build=StaticFrontend('react')
        self.assertGreater(len(build.hashes),5)
        self.assertIsNotNone(build.get('/login'))
