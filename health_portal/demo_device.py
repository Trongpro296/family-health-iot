"""Isolated Demo-mode ESP32 device simulator for An Tâm preview sessions.

Never loaded or exposed in production mode. Exercises the real MeasurementService,
MeasurementStatus, MeasurementResults, and MongoStore pipelines inside the isolated
per-session mongomock database.
"""
import json
import math
from datetime import timedelta
from types import SimpleNamespace
from uuid import uuid4

import numpy as np

from health_records import HealthRecords
from measurement_contract import samples_digest, status_digest
from measurement_results import MeasurementResults
from measurement_service import MeasurementService
from measurement_status import MeasurementStatus
from model import validate
from storage import MongoStore

DEMO_DEVICE_ID = 'TEST-HOME-DEMO'


class NoopPublisher:
    def __init__(self):
        self.calls = []

    def publish(self, topic, payload, **kwargs):
        self.calls.append((topic, payload, kwargs))
        return SimpleNamespace(rc=0)


def _synthetic_adc(mode):
    if mode == 'poor':
        return [70000] * 1500, [80000] * 1500, None, None
    t = np.arange(1500) / 100.0
    phase = (t * 80.0 / 60.0) % 1.0
    wave = np.exp(-((phase - 0.23) / 0.09) ** 2) + 0.2 * np.exp(-((phase - 0.53) / 0.12) ** 2)
    ir = [int(round(80000 + 1200 * v)) for v in wave]
    if mode == 'partial':
        red = [70000] * 1500
    else:
        red = [int(round(70000 + 800 * v)) for v in wave]
    return red, ir, 34.82, 26.4


class DemoDeviceSimulator:
    def __init__(self, api, operator_actor, admin_actor, background_patient_id):
        self.api = api
        self.db = api.records.db
        self.operator = operator_actor
        self.admin = admin_actor
        self.background_patient_id = background_patient_id
        self.boot_id = 'boot_' + uuid4().hex
        self.last_fence = 0
        self.session_seq = 0
        self.busy_request_id = None
        self.store = MongoStore.__new__(MongoStore)
        self.store.db = self.db
        self.worker_records = HealthRecords(
            self.db,
            clock=api.records.clock,
            transaction_runner=api.records.transaction_runner,
            require_sessions=False,
        )
        self.worker_service = MeasurementService(self.worker_records)
        self.worker_statuses = MeasurementStatus(self.worker_service)
        self.worker_results = MeasurementResults(self.worker_statuses)

    def _now(self):
        return self.api.records.now()

    def _next_session_id(self):
        self.session_seq += 1
        return f'demo-esp32-{self.session_seq:03d}-{uuid4().hex[:6]}'

    def _deliver_query_snapshot(self):
        pub = NoopPublisher()
        self.worker_service.tick(pub)
        lease = self.db.device_leases.find_one({'_id': DEMO_DEVICE_ID})
        if not lease or not lease.get('query_id'):
            return 'no_query'
        qid = lease['query_id']
        job = self.db.measurement_outbox.find_one({'_id': qid})
        if not job or job.get('first_attempt_at') is None:
            return 'query_not_sent'
        owner = lease.get('owner_request')
        req = self.db.measurement_requests.find_one({'_id': owner}) if owner else None
        is_active = bool(req and req.get('start_acknowledged') and req.get('state') not in ('completed', 'failed', 'cancelled', 'rejected', 'expired'))
        snapshot = {
            'schema_version': 1,
            'type': 'device_status',
            'device_id': DEMO_DEVICE_ID,
            'command_id': qid,
            'boot_id': self.boot_id,
            'active_request_id': owner if is_active else None,
            'active_fence': lease['fence'] if is_active else None,
            'last_fence': self.last_fence,
            'phase': 'busy' if is_active else 'idle',
            'raw_pending': 0,
            'metadata_pending': 0,
            'clock_synced': True,
            'uptime_ms': int(self._now().timestamp() % 1000000) + 1000,
        }
        return self.worker_service.record_device_observation(
            f'iot/{DEMO_DEVICE_ID}/measurement_status', snapshot
        )

    def _ingest_status(self, req, state, *, session_id=None, reason='none', sample_count=None, samples_sha=None):
        rev = req.get('last_revision', 0) + 1
        status = {
            'schema_version': 1,
            'type': 'measurement_status',
            'device_id': req['device_id'],
            'request_id': req['_id'],
            'lease_token': req['lease_token'],
            'fence': req['fence'],
            'boot_id': self.boot_id,
            'revision': rev,
            'session_id': session_id if session_id is not None else req.get('session_id'),
            'state': state,
            'reason': reason,
            'sample_count': req.get('sample_count', 0) if sample_count is None else sample_count,
            'samples_sha256': req.get('expected_samples_sha256') if samples_sha is None else samples_sha,
            'clock_synced': True,
            'reported_at_s': int(self._now().timestamp()),
            'uptime_ms': 5000 + rev * 1000,
        }
        status['digest'] = status_digest(status)
        self.last_fence = max(self.last_fence, req['fence'])
        ack = self.worker_statuses.ingest_status(
            f"iot/{req['device_id']}/measurement_status", status
        )
        self.worker_statuses.flush_acks(NoopPublisher(), limit=5)
        return ack

    def _release_via_query(self):
        lease = self.db.device_leases.find_one({'_id': DEMO_DEVICE_ID})
        if lease and (lease.get('owner_request') or lease.get('state') != 'idle'):
            if not lease.get('query_id'):
                self.worker_service.probe_device(self.operator, DEMO_DEVICE_ID)
            return self._deliver_query_snapshot()
        return 'idle'

    def _write_raw_and_complete(self, req, mode):
        red, ir, obj_t, amb_t = _synthetic_adc(mode)
        sid = req['session_id']
        now = self._now()
        for batch in range(1, 31):
            start = (batch - 1) * 50
            has_temp = (obj_t is not None) and (batch % 2 == 1 or batch <= 10)
            payload = {
                'schema_version': 2,
                'device_id': req['device_id'],
                'session_id': sid,
                'batch_index': batch,
                'batch_total': 30,
                'sample_start_index': start,
                'sample_count': 50,
                'sample_rate_hz': 100,
                'ir': ir[start:start + 50],
                'red': red[start:start + 50],
                'object_temp': obj_t if has_temp else None,
                'ambient_temp': amb_t if has_temp else None,
                'temperature_at_ms': batch * 1000 if has_temp else None,
                'start_read_us': start * 10000,
                'end_read_us': (start + 49) * 10000,
                'clock': 'device_uptime',
                'clock_synced': True,
                'sent_at_ms': int(now.timestamp() * 1000),
                'gap_detected': False,
            }
            record = validate(json.dumps(payload), f"iot/{req['device_id']}/raw", now)
            self.store.save_raw(record)
            self.worker_statuses.note_raw(req['device_id'], sid)
        sha = samples_digest(red, ir)
        fresh_req = self.db.measurement_requests.find_one({'_id': req['_id']})
        self._ingest_status(fresh_req, 'uploading', sample_count=1500, samples_sha=sha)
        fresh_req = self.db.measurement_requests.find_one({'_id': req['_id']})
        self._ingest_status(fresh_req, 'complete', sample_count=1500, samples_sha=sha)
        self.worker_results.tick()
        self.worker_statuses.flush_acks(NoopPublisher(), limit=5)
        self.worker_service.probe_device(self.operator, DEMO_DEVICE_ID)
        self._deliver_query_snapshot()

    def _advance_once(self, req, mode='good'):
        state = req['state']
        if req.get('cancel_requested'):
            if not req.get('start_acknowledged'):
                # Simulate start expiry + fresh negative proof query so request closes as cancelled not_started.
                self.db.measurement_requests.update_one(
                    {'_id': req['_id']},
                    {'$set': {'start_expires_at': req['created_at'] - timedelta(seconds=1)}}
                )
                self.worker_service.probe_device(self.operator, DEMO_DEVICE_ID)
                self.db.measurement_outbox.update_one(
                    {'_id': self.db.device_leases.find_one({'_id': DEMO_DEVICE_ID})['query_id']},
                    {'$set': {'created_at': req['created_at']}}
                )
                self._deliver_query_snapshot()
                return 'cancelled_not_started'
            self._ingest_status(req, 'cancelled', reason='cancelled_by_operator')
            self._release_via_query()
            return 'cancelled'

        if state in ('created', 'dispatched'):
            self.worker_service.tick(NoopPublisher())
            fresh = self.db.measurement_requests.find_one({'_id': req['_id']})
            sid = fresh.get('session_id') or self._next_session_id()
            self._ingest_status(fresh, 'accepted', session_id=sid)
            return 'accepted'
        if state == 'accepted':
            self._ingest_status(req, 'waiting_confirmation')
            return 'waiting_confirmation'
        if state == 'waiting_confirmation':
            self._ingest_status(req, 'waiting_contact')
            return 'waiting_contact'
        if state == 'waiting_contact':
            self._ingest_status(req, 'acquiring')
            return 'acquiring'
        if state == 'acquiring':
            self._write_raw_and_complete(req, mode)
            return 'completed'
        if state in ('uploading', 'analyzing'):
            if state == 'uploading':
                self._ingest_status(req, 'complete')
            self.worker_results.tick()
            self.worker_statuses.flush_acks(NoopPublisher(), limit=5)
            self._release_via_query()
            return 'completed'
        if state == 'reconciling':
            self._release_via_query()
            return 'reconciled'
        return state

    def run(self, action, request_id=None, mode='good'):
        if action == 'probe_ready':
            self.worker_service.probe_device(self.operator, DEMO_DEVICE_ID)
            return {'status': self._deliver_query_snapshot()}

        if action == 'hold_busy':
            self.worker_service.probe_device(self.operator, DEMO_DEVICE_ID)
            self._deliver_query_snapshot()
            lease = self.db.device_leases.find_one({'_id': DEMO_DEVICE_ID})
            if lease and lease.get('owner_request'):
                return {'status': 'already_busy'}
            asm = self.worker_records.create_assessment(
                self.operator, self.background_patient_id,
                reason='DEMO phiên nền giữ thiết bị bận'
            )
            asm = self.worker_records.submit_assessment(self.operator, asm['_id'], asm['version'])
            req = self.worker_service.create_request(
                self.operator, asm['_id'], DEMO_DEVICE_ID, 'op_' + uuid4().hex
            )
            self.worker_service.tick(NoopPublisher())
            sid = self._next_session_id()
            self._ingest_status(req, 'accepted', session_id=sid)
            fresh = self.db.measurement_requests.find_one({'_id': req['_id']})
            self._ingest_status(fresh, 'acquiring')
            self.busy_request_id = req['_id']
            return {'status': 'busy_held'}

        if action == 'release_busy':
            target_id = self.busy_request_id
            if not target_id:
                lease = self.db.device_leases.find_one({'_id': DEMO_DEVICE_ID})
                target_id = lease.get('owner_request') if lease else None
            if not target_id:
                return {'status': 'already_idle'}
            req = self.db.measurement_requests.find_one({'_id': target_id})
            if req and req['state'] not in ('completed', 'failed', 'cancelled', 'rejected', 'expired'):
                self._ingest_status(req, 'cancelled', reason='cancelled_on_device')
            self._release_via_query()
            self.busy_request_id = None
            return {'status': 'released'}

        if not request_id:
            raise ValueError('request_id_required')
        req = self.db.measurement_requests.find_one({'_id': request_id})
        if not req:
            raise ValueError('request_not_found')

        if action == 'cancel_on_device':
            if not req.get('cancel_requested'):
                self.worker_service.cancel_request(self.operator, request_id)
                req = self.db.measurement_requests.find_one({'_id': request_id})
            return {'status': self._advance_once(req, mode='cancel')}

        if action == 'step_next':
            return {'status': self._advance_once(req, mode=mode)}

        if action in ('complete_good', 'complete_poor', 'complete_partial'):
            sim_mode = action.split('_', 1)[1]
            for _ in range(8):
                req = self.db.measurement_requests.find_one({'_id': request_id})
                lease = self.db.device_leases.find_one({'_id': DEMO_DEVICE_ID})
                if req['state'] in ('completed', 'failed', 'cancelled', 'rejected', 'expired') and (
                    not lease or lease.get('owner_request') is None
                ):
                    break
                self._advance_once(req, mode=sim_mode)
            req = self.db.measurement_requests.find_one({'_id': request_id})
            return {'status': req['state']}

        raise ValueError('unknown_simulation_action')
