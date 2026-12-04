"""Private-chat pairing for the local An Tam installation. No measurement or scheduling.

Bindings are scoped by bot, site and patient, in a local ignored SQLite database.
Only a fresh single-use deep link followed by the same user's button confirms a binding.
"""
import argparse
import hashlib
import json
import re
import secrets
import sqlite3
import sys
import time
import unicodedata
import urllib.error
import urllib.request
from pathlib import Path

from dotenv import dotenv_values
from setup_telegram import ENV_PATH, EXPECTED_USERNAME, NoRedirect, TelegramSetupError, verify_bot

STORE_PATH = Path(__file__).resolve().parent / '.telegram-links.sqlite3'


class BotClient:
    def __init__(self, token):
        self.token = token
        self.opener = urllib.request.build_opener(NoRedirect())

    def call(self, method, **data):
        if method not in {'getMe', 'getWebhookInfo', 'getUpdates', 'sendMessage', 'answerCallbackQuery'}:
            raise ValueError('Unsupported method')
        request = urllib.request.Request(
            f'https://api.telegram.org/bot{self.token}/{method}',
            data=json.dumps(data).encode(), headers={'Content-Type': 'application/json'}, method='POST',
        )
        try:
            with self.opener.open(request, timeout=35) as response:
                result = json.loads(response.read(1024 * 1024))
            if not isinstance(result, dict) or result.get('ok') is not True:
                raise ValueError('Invalid response')
            return result['result']
        except Exception:
            raise TelegramSetupError('Telegram chưa phản hồi hợp lệ. Không có token nào được hiển thị.') from None


class LinkStore:
    def __init__(self, path=STORE_PATH, now=time.time):
        self.now = now
        self.db = sqlite3.connect(path, timeout=10)
        self.db.row_factory = sqlite3.Row
        self.db.executescript('''
            CREATE TABLE IF NOT EXISTS links (
                code_hash TEXT PRIMARY KEY, bot_id INTEGER NOT NULL, site_id TEXT NOT NULL,
                patient_id TEXT NOT NULL, created REAL NOT NULL, expires REAL NOT NULL,
                state TEXT NOT NULL, chat_id INTEGER, user_id INTEGER, message_id INTEGER,
                confirmed REAL, username TEXT);
            CREATE UNIQUE INDEX IF NOT EXISTS one_active_recipient
                ON links(bot_id,site_id,patient_id) WHERE state='linked';
            CREATE TABLE IF NOT EXISTS cursors (bot_id INTEGER PRIMARY KEY, next_update INTEGER NOT NULL);
            CREATE TABLE IF NOT EXISTS worker_health (bot_id INTEGER PRIMARY KEY, observed REAL NOT NULL, receiving INTEGER NOT NULL);
            CREATE TABLE IF NOT EXISTS test_deliveries (bot_id INTEGER NOT NULL,site_id TEXT NOT NULL,patient_id TEXT NOT NULL,attempted REAL NOT NULL,
                PRIMARY KEY(bot_id,site_id,patient_id));
        ''')

    @staticmethod
    def digest(code):
        return hashlib.sha256(code.encode()).hexdigest()

    def create(self, bot_id, site_id, patient_id):
        code = secrets.token_urlsafe(24)
        now = self.now()
        with self.db:
            if self.db.execute("SELECT 1 FROM links WHERE bot_id=? AND site_id=? AND patient_id=? AND state='linked'",
                               (bot_id, site_id, patient_id)).fetchone():
                raise TelegramSetupError('Hồ sơ đã liên kết. Không tự thay người nhận hiện hành.')
            self.db.execute("UPDATE links SET state='revoked' WHERE bot_id=? AND site_id=? AND patient_id=? AND state IN ('pending','confirming')",
                            (bot_id, site_id, patient_id))
            self.db.execute('INSERT INTO links(code_hash,bot_id,site_id,patient_id,created,expires,state) VALUES(?,?,?,?,?,?,?)',
                            (self.digest(code), bot_id, site_id, patient_id, now, now + 900, 'pending'))
        return code

    def row(self, code, bot_id):
        if not re.fullmatch(r'[A-Za-z0-9_-]{32}', code):
            return None
        return self.db.execute('SELECT * FROM links WHERE code_hash=? AND bot_id=?', (self.digest(code), bot_id)).fetchone()

    def handle(self, update, client, bot_id, patient_available):
        message = update.get('message', {})
        text = message.get('text', '')
        if isinstance(text, str) and text.startswith('/start '):
            code = text[7:].strip()
            row = self.row(code, bot_id)
            user, chat = message.get('from', {}), message.get('chat', {})
            if not row or row['state'] != 'pending' or row['expires'] <= self.now():
                return False
            if (chat.get('type') != 'private' or type(chat.get('id')) is not int
                    or user.get('id') != chat['id'] or user.get('is_bot') is not False
                    or message.get('date', 0) < int(row['created'])
                    or not patient_available(row['site_id'], row['patient_id'])):
                return False
            with self.db:
                changed = self.db.execute("UPDATE links SET state='confirming',chat_id=?,user_id=?,username=? WHERE code_hash=? AND state='pending'",
                                          (chat['id'], user['id'], str(user.get('username', ''))[:64], row['code_hash'])).rowcount
            if not changed:
                return False
            # Generic text only: no patient name, symptoms, results or record IDs are transmitted.
            sent = client.call('sendMessage', chat_id=chat['id'],
                               text='An Tâm: Đây là tin kiểm tra liên kết. Bấm nút dưới để xác nhận tài khoản này nhận lời nhắc đã chọn trên máy tính.',
                               reply_markup={'inline_keyboard': [[{'text': 'Xác nhận nhận thông báo', 'callback_data': 'link:' + code}]]})
            with self.db:
                self.db.execute('UPDATE links SET message_id=? WHERE code_hash=?', (sent['message_id'], row['code_hash']))
            return False
        callback = update.get('callback_query', {})
        data = callback.get('data', '')
        if not isinstance(data, str) or not data.startswith('link:'):
            return False
        row = self.row(data[5:], bot_id)
        message, user = callback.get('message', {}), callback.get('from', {})
        chat = message.get('chat', {})
        if (not row or row['state'] != 'confirming' or row['expires'] <= self.now()
                or chat.get('type') != 'private' or row['chat_id'] != chat.get('id')
                or row['user_id'] != user.get('id') or user.get('is_bot') is not False
                or row['message_id'] is None or row['message_id'] != message.get('message_id')
                or not patient_available(row['site_id'], row['patient_id'])):
            return False
        with self.db:
            changed=self.db.execute("UPDATE links SET state='linked',confirmed=? WHERE code_hash=? AND state='confirming'", (self.now(), row['code_hash'])).rowcount
        if not changed:return False
        try:
            client.call('answerCallbackQuery', callback_query_id=callback['id'], text='Đã liên kết nhận thông báo An Tâm.')
        except TelegramSetupError:
            pass  # Binding was already committed; a missing toast does not undo it.
        return True


def configured():
    values = dotenv_values(ENV_PATH, interpolate=False)
    token = (values.get('TELEGRAM_BOT_TOKEN') or '').strip()
    verify_bot(token)
    client = BotClient(token)
    bot = client.call('getMe')
    if bot.get('username', '').lower() != EXPECTED_USERNAME:
        raise TelegramSetupError('Không đúng bot An Tâm.')
    return values, client, bot['id']


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=['create', 'listen', 'status'])
    parser.add_argument('--name')
    parser.add_argument('--seconds', type=int, default=900)
    args = parser.parse_args()
    from pymongo import MongoClient
    values, client, bot_id = configured()
    site = (values.get('HEALTH_SITE_ID') or '').strip()
    uri = (values.get('MONGO_APP_URI') or '').strip()
    if not site or not uri:
        raise TelegramSetupError('Chưa cấu hình site hoặc kết nối dữ liệu An Tâm.')
    with MongoClient(uri, serverSelectionTimeoutMS=5000, socketTimeoutMS=5000) as mongo:
        db = mongo[values.get('MONGO_DB', 'antam_home')]

        def available(site_id, patient_id):
            return site_id == site and bool(db.sites.find_one({'_id': site, 'enabled': True}, {'_id': 1})) and bool(db.patients.find_one(
                {'_id': patient_id, 'site_id': site, 'status': 'active', 'schema_version': 1,
                 'consent.granted': True, 'family_privacy_request.state': {'$ne': 'requested'}}, {'_id': 1}))

        store = LinkStore()
        if args.action == 'create':
            if not args.name:
                raise TelegramSetupError('Cần chọn tên hồ sơ.')
            name_key = unicodedata.normalize('NFKC', args.name.strip()).casefold()
            patients = list(db.patients.find({'site_id': site, 'name_key': name_key, 'status': 'active'}, {'_id': 1}).limit(2))
            if len(patients) != 1 or not available(site, patients[0]['_id']):
                raise TelegramSetupError('Không tìm thấy đúng một hồ sơ có đồng ý nhận lưu hiện hành. Chưa tạo liên kết.')
            code = store.create(bot_id, site, patients[0]['_id'])
            print('Liên kết một lần, có hiệu lực 15 phút:', flush=True)
            print(f'https://t.me/{EXPECTED_USERNAME}?start={code}', flush=True)
            return
        if args.action == 'status':
            counts = dict(store.db.execute('SELECT state,COUNT(*) FROM links WHERE bot_id=? AND site_id=? GROUP BY state', (bot_id, site)).fetchall())
            print(json.dumps(counts), flush=True)
            return
        from bootstrap import select_config
        select_config()
        from connection_health import single_worker
        lock_path = Path(__file__).resolve().parent / '.telegram-link-worker.lock'
        with single_worker(path=lock_path):
            if client.call('getWebhookInfo').get('url'):
                raise TelegramSetupError('Bot đang có webhook. Chưa thay đổi cấu hình webhook.')
            print('Đang chờ mở liên kết và xác nhận trên Telegram. Không bật lịch tự động.', flush=True)
            until = time.monotonic() + max(1, min(args.seconds, 1800))
            while time.monotonic() < until:
                cursor = store.db.execute('SELECT next_update FROM cursors WHERE bot_id=?', (bot_id,)).fetchone()
                updates = client.call('getUpdates', offset=cursor[0] if cursor else 0, timeout=20,
                                      allowed_updates=['message', 'callback_query'])
                for update in updates:
                    linked = store.handle(update, client, bot_id, available)
                    with store.db:
                        store.db.execute('INSERT OR REPLACE INTO cursors(bot_id,next_update) VALUES(?,?)', (bot_id, update['update_id'] + 1))
                    if linked:
                        print('Đã liên kết và xác nhận đúng người nhận cho hồ sơ đã chọn. Chưa bật lịch gửi.', flush=True)
                        return
            print('Đã hết thời gian chờ; chưa xác nhận liên kết mới.', flush=True)


if __name__ == '__main__':
    try:
        main()
    except (TelegramSetupError, RuntimeError) as error:
        # Only known safe messages, never raw HTTP or database exception strings.
        print(str(error) if isinstance(error, TelegramSetupError) else 'Bộ liên kết đang chạy ở cửa sổ khác.', flush=True)
        raise SystemExit(1)
    except KeyboardInterrupt:
        print('Đã dừng chờ liên kết.', flush=True)
    except Exception:
        print('Chưa hoàn tất liên kết. Kiểm tra kết nối và cấu hình; không có token được hiển thị.', flush=True)
        raise SystemExit(1)
