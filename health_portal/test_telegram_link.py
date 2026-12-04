import unittest
from unittest.mock import Mock

from telegram_link import LinkStore, TelegramSetupError


class TelegramLinkTests(unittest.TestCase):
    def setUp(self):
        self.clock = 1000
        self.store = LinkStore(':memory:', now=lambda: self.clock)
        self.client = Mock()
        self.client.call.return_value = {'message_id': 55}
        self.available = lambda site, patient: site == 'site_a' and patient == 'pat_a'
        self.code = self.store.create(42, 'site_a', 'pat_a')

    def tearDown(self):
        self.store.db.close()

    def start(self, *, chat=123, kind='private', text=None, date=1000):
        return {'message': {'text': text or '/start ' + self.code, 'date': date,
                            'chat': {'id': chat, 'type': kind},
                            'from': {'id': chat, 'is_bot': False}}}

    def callback(self, *, user=123, message=55):
        return {'callback_query': {'id': 'callback', 'data': 'link:' + self.code,
                                  'from': {'id': user, 'is_bot': False},
                                  'message': {'message_id': message, 'chat': {'type': 'private', 'id': 123}}}}

    def handle(self, update, **kwargs):
        return self.store.handle(update, self.client, kwargs.get('bot', 42), kwargs.get('available', self.available))

    def test_requires_matching_fresh_start_then_same_user_confirmation(self):
        self.assertFalse(self.handle(self.start(text='/start')))
        self.assertFalse(self.handle(self.callback()))
        self.assertEqual(self.store.row(self.code, 42)['state'], 'pending')
        self.assertFalse(self.handle(self.start()))
        self.assertEqual(self.store.row(self.code, 42)['state'], 'confirming')
        self.assertFalse(self.handle(self.callback(user=999)))
        self.assertFalse(self.handle(self.callback(message=99)))
        self.assertTrue(self.handle(self.callback()))
        row = self.store.row(self.code, 42)
        self.assertEqual((row['state'], row['site_id'], row['patient_id'], row['chat_id']), ('linked', 'site_a', 'pat_a', 123))
        self.assertFalse(self.handle(self.callback()))
        with self.assertRaises(TelegramSetupError):
            self.store.create(42, 'site_a', 'pat_a')

    def test_rejects_groups_old_messages_wrong_bot_and_expired_links(self):
        self.assertFalse(self.handle(self.start(kind='group')))
        self.assertFalse(self.handle(self.start(date=999)))
        self.assertFalse(self.handle(self.start(), bot=43))
        self.clock = 1901
        self.assertFalse(self.handle(self.start()))
        self.client.call.assert_not_called()

    def test_rechecks_patient_scope_consent_before_both_steps(self):
        self.assertFalse(self.handle(self.start(), available=lambda *_: False))
        self.handle(self.start())
        self.assertFalse(self.handle(self.callback(), available=lambda *_: False))
        self.assertEqual(self.store.row(self.code, 42)['state'], 'confirming')

    def test_new_link_revokes_old_and_never_sends_patient_data(self):
        old = self.code
        self.code = self.store.create(42, 'site_a', 'pat_a')
        self.assertFalse(self.handle(self.start(text='/start ' + old)))
        self.handle(self.start())
        self.handle(self.start())
        self.assertEqual(self.client.call.call_count, 1)
        message = self.client.call.call_args.kwargs['text']
        self.assertNotIn('pat_a', message)
        self.assertNotIn('site_a', message)
        self.assertNotEqual(old, self.code)
        self.assertNotIn(self.code, str(dict(self.store.row(self.code, 42))))


if __name__ == '__main__':
    unittest.main()
