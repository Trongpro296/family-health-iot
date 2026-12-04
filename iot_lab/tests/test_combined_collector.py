"""Both MQTT contracts must remain reachable after the dashboard merge."""
import json
import sys
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock,patch
from pymongo.errors import PyMongoError
import mongomock

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from collector import configure_callbacks,maintain_raw


class CombinedCollectorTests(unittest.TestCase):
    def test_deferred_raw_acks_only_after_save_without_blocking_on_projection(self):
        client,store,statuses=Mock(),Mock(),Mock()
        store.save_raw.return_value=True
        data={'device_id':'esp32-01','session_id':'session-1','batch_index':1,'batch_total':30,'sample_count':50}
        message=SimpleNamespace(topic='iot/esp32-01/raw',payload=b'{}',qos=1,mid=9)
        order=[]
        store.save_raw.side_effect=lambda r:order.append('saved') or True
        client.publish.side_effect=lambda *a,**kw:order.append('ack')
        configure_callbacks(client,store,Mock(),statuses=statuses,defer_raw=True)
        with patch('collector.validate',return_value={'data':data,'e2e_ms':None}):
            client.on_message(client,None,message)
            self.assertEqual(order,['saved','ack'])
            store.project_pending.assert_not_called();statuses.note_raw.assert_not_called()
            store.save_raw.side_effect=PyMongoError('unavailable')
            client.on_message(client,None,message)
            self.assertEqual(order,['saved','ack']);client.disconnect.assert_called_once()

    def test_pending_raw_metadata_precedes_projection_and_survives_failure(self):
        store,statuses=Mock(),Mock();store.db=mongomock.MongoClient().raw_worker
        for i in (1,2):store.db.raw_inbox.insert_one({'projected':False,'meta':{'device_id':'esp32-01'},'session_id':'session-1','ts':i})
        statuses.note_raw.side_effect=PyMongoError('unavailable')
        with self.assertRaises(PyMongoError):maintain_raw(store,statuses)
        store.project_pending.assert_not_called()
        self.assertEqual(store.db.raw_inbox.count_documents({'projected':False}),2)
        statuses.note_raw.reset_mock();statuses.note_raw.side_effect=None
        maintain_raw(store,statuses)
        statuses.note_raw.assert_called_once_with('esp32-01','session-1')
        store.project_pending.assert_called_once_with(30,sessions=[('esp32-01','session-1')])

    def test_alarm_and_reminder_routes_are_both_kept(self):
        client, monitor, store = Mock(), Mock(), Mock()
        store.db = mongomock.MongoClient(tz_aware=True).integration
        configure_callbacks(client, store, monitor, "iot/+/raw")
        client.on_connect(client, None, None, SimpleNamespace(is_failure=False), None)
        self.assertEqual({call.args[0] for call in client.subscribe.call_args_list},
                         {"iot/+/raw", "iot/+/event", "iot/+/control_ack"})
        event = {"schema_version": 1, "device_id": "esp32-01", "event_id": "sos-123",
                 "revision": 1, "kind": "sos", "state": "active", "uptime_ms": 100,
                 "occurred_at": 0, "command_id": "", "detector": "pendant_sequence_trial_v1"}
        message = SimpleNamespace(topic="iot/esp32-01/event", payload=json.dumps(event).encode(), qos=1, mid=1)
        client.on_message(client, None, message)
        self.assertEqual(store.db.alert_states.find_one()["kind"], "sos")
        self.assertEqual(client.publish.call_args.args[0], "iot/esp32-01/event_ack")
        store.save_raw.assert_not_called()
        ack = SimpleNamespace(topic="iot/esp32-01/control_ack", payload=b"{}", qos=1, mid=2)
        client.on_message(client, None, ack)
        monitor.confirm.assert_called_once_with(ack.topic, ack.payload)


if __name__ == "__main__":
    unittest.main()
