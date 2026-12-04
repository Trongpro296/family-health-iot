"""Scoped web adapter for local Telegram links. No secrets or chat IDs in responses."""
import threading
import time
from contextlib import closing

from health_records import InvalidState, RecordConflict, InvalidRecord
from setup_telegram import TelegramSetupError, EXPECTED_USERNAME
from telegram_link import BotClient, LinkStore, STORE_PATH


def qr_payload(value):
    import qrcode
    qr = qrcode.QRCode(border=4, error_correction=qrcode.constants.ERROR_CORRECT_M)
    qr.add_data(value)
    qr.make(fit=True)
    matrix = qr.get_matrix()
    path = ' '.join(f'M{x},{y}h1v1h-1z' for y, row in enumerate(matrix) for x, bit in enumerate(row) if bit)
    return {'size': len(matrix), 'path': path}


def guard_patient(patient):
    if (patient.get('status') != 'active' or patient.get('consent', {}).get('granted') is not True
            or patient.get('family_privacy_request', {}).get('state') == 'requested'):
        raise InvalidState('patient_not_available')


class TelegramWeb:
    demo = False

    def __init__(self, *, token, bot_id, username, path=STORE_PATH, client=None, now=time.time):
        self.token, self.username = token, username
        try:self.bot_id=int(bot_id or 0)
        except (TypeError,ValueError):self.bot_id=0
        self.path, self.now = path, now
        self.client = client or BotClient(token)

    @property
    def configured(self):
        return bool(self.token and self.bot_id > 0 and self.username == EXPECTED_USERNAME)

    def _latest(self, store, patient):
        return store.db.execute('SELECT * FROM links WHERE bot_id=? AND site_id=? AND patient_id=? ORDER BY created DESC,rowid DESC LIMIT 1',
                                (self.bot_id, patient['site_id'], patient['_id'])).fetchone()

    def status(self, patient):
        guard_patient(patient)
        if not self.configured:
            return {'configured': False, 'state': 'not_configured', 'demo': False}
        with closing(LinkStore(self.path, self.now).db) as db:
            row = db.execute('SELECT * FROM links WHERE bot_id=? AND site_id=? AND patient_id=? ORDER BY created DESC,rowid DESC LIMIT 1',
                             (self.bot_id, patient['site_id'], patient['_id'])).fetchone()
            worker = db.execute('SELECT * FROM worker_health WHERE bot_id=?', (self.bot_id,)).fetchone()
        state = row['state'] if row else 'unlinked'
        if row and state in ('pending', 'confirming') and row['expires'] <= self.now():
            state = 'expired'
        if state == 'revoked':
            state = 'unlinked'
        result = {'configured': True, 'state': state, 'demo': False,
                  'connection_version': row['code_hash'] if row else '',
                  'listener_online': bool(worker and worker['receiving'] and 0 <= self.now() - worker['observed'] < 45)}
        if row and state == 'linked':
            result['recipient_label'] = '@' + row['username'] if row['username'] else 'Tài khoản Telegram đã xác nhận'
        if row and state in ('pending', 'confirming'):
            result['expires_at'] = row['expires']
        return result

    def create(self, patient):
        guard_patient(patient)
        if not self.configured:
            raise TelegramSetupError('Chưa cấu hình bot Telegram trên máy này.')
        store = LinkStore(self.path, self.now)
        try:
            code = store.create(self.bot_id, patient['site_id'], patient['_id'])
        finally:
            store.db.close()
        url = f'https://t.me/{self.username}?start={code}'
        return {**self.status(patient), 'url': url, 'qr': qr_payload(url)}

    def unlink(self, patient, version):
        guard_patient(patient)
        if not self.configured:raise TelegramSetupError('Chưa cấu hình bot Telegram trên máy này.')
        store = LinkStore(self.path, self.now)
        try:
            with store.db:
                row = self._latest(store, patient)
                if row and version != row['code_hash']:
                    raise RecordConflict('telegram_connection_changed')
                store.db.execute("UPDATE links SET state='revoked' WHERE bot_id=? AND site_id=? AND patient_id=? AND state IN ('linked','pending','confirming')",
                                 (self.bot_id, patient['site_id'], patient['_id']))
        finally:
            store.db.close()
        return self.status(patient)

    def test(self, patient, version):
        guard_patient(patient)
        if not self.configured:
            raise TelegramSetupError('Chưa cấu hình bot Telegram trên máy này.')
        store = LinkStore(self.path, self.now)
        try:
            with store.db:
                row = self._latest(store, patient)
                if not row or row['state'] != 'linked':
                    raise InvalidState('telegram_not_linked')
                if version != row['code_hash']:
                    raise RecordConflict('telegram_connection_changed')
                key = (self.bot_id, patient['site_id'], patient['_id'])
                previous = store.db.execute('SELECT attempted FROM test_deliveries WHERE bot_id=? AND site_id=? AND patient_id=?', key).fetchone()
                if previous and self.now() - previous[0] < 60:
                    raise TelegramSetupError('Vui lòng chờ một phút trước khi gửi thử lại.')
                store.db.execute('INSERT OR REPLACE INTO test_deliveries(bot_id,site_id,patient_id,attempted) VALUES(?,?,?,?)', (*key, self.now()))
            self.client.call('sendMessage', chat_id=row['chat_id'], text='An Tâm — Tin thử\nTài khoản này đã sẵn sàng nhận lịch nhắc đo bạn chọn trên website.')
        finally:
            store.db.close()
        return self.status(patient)


class DemoTelegramWeb:
    """Per-session RAM only. Never loads real config, local bindings or Telegram."""
    demo = True

    def __init__(self):
        self.rows = {}
        self.lock = threading.RLock()

    def status(self, patient):
        guard_patient(patient)
        with self.lock:
            row = self.rows.get((patient['site_id'], patient['_id']), {})
            return {'configured': True, 'state': row.get('state', 'unlinked'), 'demo': True,
                    'listener_online': True, 'connection_version': row.get('version', ''),
                    **({'recipient_label': 'Người nhận minh họa'} if row.get('state') == 'linked' else {})}

    def create(self, patient):
        guard_patient(patient)
        with self.lock:
            current = self.status(patient)
            if current['state'] == 'linked':
                raise RecordConflict('telegram_connection_changed')
            import secrets
            self.rows[(patient['site_id'], patient['_id'])] = {'state': 'pending', 'version': secrets.token_hex(16)}
            return {**self.status(patient), 'url': '', 'qr': qr_payload('ANTAM-DEMO-ONLY'), 'expires_at': time.time() + 900}

    def unlink(self, patient, version):
        with self.lock:
            if self.status(patient)['connection_version'] != version:
                raise RecordConflict('telegram_connection_changed')
            self.rows.pop((patient['site_id'], patient['_id']), None)
            return self.status(patient)

    def confirm(self, patient):
        with self.lock:
            if self.status(patient)['state'] != 'pending':
                raise InvalidState('telegram_not_linked')
            self.rows[(patient['site_id'], patient['_id'])]['state'] = 'linked'
            return self.status(patient)

    def test(self, patient, version):
        with self.lock:
            status = self.status(patient)
            if status['state'] != 'linked' or version != status['connection_version']:
                raise RecordConflict('telegram_connection_changed')
            return status
