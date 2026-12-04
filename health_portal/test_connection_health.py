import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import test_server as portal_tests  # Select An Tâm modules before import.
from connection_health import read_connection_health, write_heartbeat, single_worker


class HeartbeatTests(unittest.TestCase):
    def test_second_worker_is_blocked_and_lock_is_released(self):
        with tempfile.TemporaryDirectory() as folder:
            path=Path(folder)/'worker.lock'
            with single_worker(path=path):
                with self.assertRaisesRegex(RuntimeError,'collector_already_running'):
                    with single_worker(path=path):pass
            with single_worker(path=path):pass

    def test_fresh_disconnected_stale_future_wrong_site_and_corrupt(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / 'health.json'
            self.assertEqual(read_connection_health('site_a', path=path, now=100)['collector'], 'unknown')
            write_heartbeat('site_a', True, path=path, now=100)
            self.assertEqual(read_connection_health('site_a', path=path, now=110),
                             {'website':'online','collector':'online','mqtt':'online'})
            self.assertEqual(read_connection_health('site_a', path=path, now=116)['collector'], 'stale')
            self.assertEqual(read_connection_health('site_b', path=path, now=110)['collector'], 'unknown')
            self.assertEqual(read_connection_health('site_a', path=path, now=90)['collector'], 'unknown')
            write_heartbeat('site_a', False, path=path, now=100)
            self.assertEqual(read_connection_health('site_a', path=path, now=103)['mqtt'], 'disconnected')
            for contents in ('bad json', json.dumps({'version':1,'site_id':'site_a','observed_at':True,'mqtt_connected':True}), 'x'*3000):
                path.write_text(contents, encoding='utf-8')
                self.assertEqual(read_connection_health('site_a', path=path, now=110)['collector'], 'unknown')


class ConnectionEndpointTests(unittest.TestCase):
    # Reuse HTTP setup/helpers, not inherited tests (avoids repeating the suite).
    setUp = portal_tests.PortalTests.setUp
    tearDown = portal_tests.PortalTests.tearDown
    request = portal_tests.PortalTests.request
    demo = portal_tests.PortalTests.demo

    @classmethod
    def setUpClass(cls):
        portal_tests.PortalTests.setUpClass.__func__(cls)

    @classmethod
    def tearDownClass(cls):
        portal_tests.PortalTests.tearDownClass.__func__(cls)

    def test_auth_scoping_demo_isolation_and_sanitized_status(self):
        self.assertEqual(self.request('/api/connection')[0], 401)
        with patch('connection_health.read_connection_health') as reader:
            row = self.demo()
            status, body, _ = self.request('/api/connection')
            self.assertEqual(status, 200)
            self.assertTrue(body['connection']['demo'])
            reader.assert_not_called()
            row['demo'] = False
            reader.return_value = {'website':'online','collector':'stale','mqtt':'unknown'}
            status, body, headers = self.request('/api/connection')
            self.assertEqual(status, 200)
            self.assertEqual(body['connection']['collector'], 'stale')
            self.assertEqual(headers['Cache-Control'], 'no-store')
            self.assertEqual(set(body['connection']), {'website','collector','mqtt','demo'})
            self.assertTrue(reader.call_args.args[0].startswith('site_'))
            row['api'].logout(row['token'])
            self.assertEqual(self.request('/api/connection')[0], 401)
