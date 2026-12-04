import tempfile
import time
import unittest
from pathlib import Path
from unittest.mock import Mock

from bootstrap import select_config
select_config()
from health_records import InvalidState, RecordConflict
from setup_telegram import TelegramSetupError
from telegram_link import LinkStore
from telegram_web import TelegramWeb, DemoTelegramWeb


class TelegramWebTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.path = Path(self.temp.name) / 'links.sqlite3'
        self.client = Mock()
        self.client.call.return_value = {'message_id': 5}
        self.now = time.time()
        self.service = TelegramWeb(token='not-displayed', bot_id=7, username='antam_family_bot', path=self.path, client=self.client, now=lambda:self.now)
        self.patient = {'_id':'pat_a','site_id':'site_a','status':'active','consent':{'granted':True}}

    def tearDown(self):
        self.temp.cleanup()

    def linked(self):
        created = self.service.create(self.patient)
        store = LinkStore(self.path)
        with store.db:
            store.db.execute("UPDATE links SET state='linked',chat_id=123,user_id=123,username='receiver',confirmed=1 WHERE code_hash=?", (created['connection_version'],))
        store.db.close()
        return self.service.status(self.patient)

    def test_link_qr_status_expiry_and_no_secrets_in_status(self):
        status = self.service.status(self.patient)
        self.assertEqual(status['state'],'unlinked')
        created = self.service.create(self.patient)
        self.assertTrue(created['url'].startswith('https://t.me/antam_family_bot?start='))
        self.assertGreater(created['qr']['size'],20)
        self.assertIn('M',created['qr']['path'])
        status = self.service.status(self.patient)
        self.assertEqual(status['state'],'pending')
        self.assertNotIn('url',status)
        self.assertNotIn('token',status)
        self.assertNotIn('chat_id',status)
        self.now += 901
        self.assertEqual(self.service.status(self.patient)['state'],'expired')
        self.client.call.assert_not_called()

    def test_test_send_uses_only_linked_recipient_and_rate_limits(self):
        status=self.linked()
        self.assertEqual(status['recipient_label'],'@receiver')
        self.service.test(self.patient,status['connection_version'])
        self.assertEqual(self.client.call.call_args.kwargs['chat_id'],123)
        self.assertNotIn('pat_a',self.client.call.call_args.kwargs['text'])
        with self.assertRaises(TelegramSetupError):self.service.test(self.patient,status['connection_version'])
        self.assertEqual(self.client.call.call_count,1)

    def test_scope_and_stale_version_never_unlink_or_send_to_other_patient(self):
        status=self.linked()
        other={**self.patient,'_id':'pat_b'}
        self.assertEqual(self.service.status(other)['state'],'unlinked')
        with self.assertRaises(InvalidState):self.service.test(other,status['connection_version'])
        with self.assertRaises(RecordConflict):self.service.unlink(self.patient,'old-version')
        self.assertEqual(self.service.status(self.patient)['state'],'linked')
        self.service.unlink(self.patient,status['connection_version'])
        self.assertEqual(self.service.status(self.patient)['state'],'unlinked')
        self.client.call.assert_not_called()

    def test_consent_archive_and_privacy_guard_before_access(self):
        for changed in [{'status':'archived'},{'consent':{'granted':False}},{'family_privacy_request':{'state':'requested'}}]:
            patient={**self.patient,**changed}
            for method in [self.service.status,self.service.create]:
                with self.assertRaises(InvalidState):method(patient)
        self.assertFalse(self.path.exists())

    def test_demo_isolated_instances_and_no_real_telegram(self):
        first,second=DemoTelegramWeb(),DemoTelegramWeb()
        created=first.create(self.patient)
        self.assertEqual(created['url'],'')
        self.assertEqual(second.status(self.patient)['state'],'unlinked')
        status=first.confirm(self.patient)
        self.assertTrue(status['demo'])
        self.assertEqual(status['state'],'linked')
        first.test(self.patient,status['connection_version'])
        first.unlink(self.patient,status['connection_version'])
        self.assertEqual(first.status(self.patient)['state'],'unlinked')
        self.assertFalse(self.path.exists())


if __name__ == '__main__':unittest.main()
