import unittest
from datetime import datetime, timezone
from unittest.mock import Mock

import mongomock

from telegram_link import LinkStore, TelegramSetupError
from telegram_reminders import Scheduler, due_slot


class TelegramReminderTests(unittest.TestCase):
    def setUp(self):
        self.now = datetime(2026, 12, 4, 13, 0, tzinfo=timezone.utc)  # Friday 20:00 VN
        self.patient = {'_id': 'pat_a', 'site_id': 'site_a', 'schema_version': 1, 'status': 'active',
                        'consent': {'granted': True}, 'last_measurement_at': self.now,
                        'family_reminder': {'enabled': True, 'time': '20:00', 'weekdays': [4]}}
        self.store = LinkStore(':memory:')
        code = self.store.create(1, 'site_a', 'pat_a')
        with self.store.db:
            self.store.db.execute("UPDATE links SET state='linked',chat_id=123,user_id=123,confirmed=1 WHERE code_hash=?", (self.store.digest(code),))
        self.db = mongomock.MongoClient(tz_aware=True).db
        self.db.sites.insert_one({'_id': 'site_a', 'enabled': True})
        self.db.patients.insert_one(self.patient)
        self.client = Mock()
        self.client.call.return_value = {'message_id': 77}
        self.scheduler = Scheduler(self.store, self.db, self.client, 1, 'site_a', now=lambda: self.now)

    def tearDown(self):
        self.store.db.close()

    def test_sends_after_measurement_and_does_not_repeat_after_restart(self):
        self.assertIsNotNone(due_slot(self.patient, self.now))
        self.assertEqual(self.scheduler.tick()['sent'], 1)
        restarted = Scheduler(self.store, self.db, self.client, 1, 'site_a', now=lambda: self.now)
        self.assertEqual(restarted.tick()['sent'], 0)
        self.assertEqual(self.client.call.call_count, 1)
        args = self.client.call.call_args
        self.assertEqual(args.kwargs['chat_id'], 123)
        self.assertNotIn('pat_a', args.kwargs['text'])

    def test_due_rules_weekday_midnight_snooze_done_and_disabled(self):
        self.assertIsNone(due_slot(self.patient, datetime(2026, 12, 4, 12, 59, tzinfo=timezone.utc)))
        self.assertIsNone(due_slot(self.patient, datetime(2026, 12, 4, 17, 0, tzinfo=timezone.utc)))
        for patch in [{'enabled': False}, {'acknowledged_date': '2026-12-04'}, {'snoozed_until': '2026-12-04T13:15:00Z'}]:
            patient = {**self.patient, 'family_reminder': {**self.patient['family_reminder'], **patch}}
            self.assertIsNone(due_slot(patient, self.now))

    def test_dry_run_and_unlinked_or_wrong_scope_never_send(self):
        self.assertEqual(self.scheduler.tick(dry_run=True)['due'], 1)
        self.client.call.assert_not_called()
        wrong = Scheduler(self.store, self.db, self.client, 1, 'site_b', now=lambda: self.now)
        self.assertEqual(wrong.tick()['sent'], 0)
        self.db.patients.update_one({'_id': 'pat_a'}, {'$set': {'consent.granted': False}})
        self.assertEqual(self.scheduler.tick()['sent'], 0)
        self.client.call.assert_not_called()

    def test_ambiguous_send_not_retried_and_privacy_request_suppresses(self):
        self.client.call.side_effect = TelegramSetupError('unavailable')
        self.assertEqual(self.scheduler.tick()['uncertain'], 1)
        self.scheduler.tick()
        self.assertEqual(self.client.call.call_count, 1)
        patient = {**self.patient, 'family_privacy_request': {'state': 'requested'}}
        self.assertIsNone(due_slot(patient, self.now))


if __name__ == '__main__':
    unittest.main()
