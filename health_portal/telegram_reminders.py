"""Local Telegram reminder scheduler. Reads schedules; never starts measurements.

One durable delivery slot per linked patient, VN day, configured time and snooze.
Ambiguous sends are NOT retried automatically (Telegram has no idempotency key).
"""
import argparse
import json
import re
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

from dotenv import dotenv_values
from setup_telegram import ENV_PATH, TelegramSetupError
from telegram_link import LinkStore, configured

VN = timezone(timedelta(hours=7))


def parse_instant(value):
    if isinstance(value, datetime):
        return value.replace(tzinfo=timezone.utc) if value.tzinfo is None else value
    if isinstance(value, str):
        try:
            parsed = datetime.fromisoformat(value.replace('Z', '+00:00'))
            return parsed if parsed.tzinfo else None
        except ValueError:
            pass
    return None


def due_slot(patient, now):
    """No suppression based on measurements, login, browser or ESP32 readiness."""
    if patient.get('status') != 'active' or patient.get('consent', {}).get('granted') is not True:
        return None
    if patient.get('family_privacy_request', {}).get('state') == 'requested':
        return None
    reminder = patient.get('family_reminder') or {}
    if reminder.get('enabled') is not True:
        return None
    hhmm = reminder.get('time')
    days = reminder.get('weekdays')
    if (not isinstance(hhmm, str) or not re.fullmatch(r'(?:[01]\d|2[0-3]):[0-5]\d', hhmm)
            or not isinstance(days, list) or any(type(d) is not int or d not in range(7) for d in days)):
        return None
    local = now.astimezone(VN)
    date = local.date().isoformat()
    if local.weekday() not in days or local.strftime('%H:%M') < hhmm or reminder.get('acknowledged_date') == date:
        return None
    snooze = parse_instant(reminder.get('snoozed_until'))
    if snooze and snooze > now:
        return None
    # Only same-day snooze creates a second slot; yesterday's stale value doesn't.
    snooze_key = snooze.isoformat() if snooze and snooze.astimezone(VN).date() == local.date() else ''
    return date + '/' + hhmm + '/' + snooze_key


class Scheduler:
    def __init__(self, store, db, client, bot_id, site_id, now=lambda: datetime.now(timezone.utc)):
        self.store, self.db, self.client = store, db, client
        self.bot_id, self.site_id, self.now = bot_id, site_id, now
        store.db.execute('''CREATE TABLE IF NOT EXISTS deliveries (
            bot_id INTEGER NOT NULL,site_id TEXT NOT NULL,patient_id TEXT NOT NULL,
            slot TEXT NOT NULL,link_hash TEXT NOT NULL,state TEXT NOT NULL,
            attempted REAL NOT NULL,telegram_message_id INTEGER,
            PRIMARY KEY(bot_id,site_id,patient_id,slot))''')
        store.db.commit()

    def tick(self, *, dry_run=False):
        report = {'linked': 0, 'due': 0, 'sent': 0, 'uncertain': 0}
        if not self.db.sites.find_one({'_id': self.site_id, 'enabled': True}, {'_id': 1}):
            return report
        links = list(self.store.db.execute("SELECT * FROM links WHERE bot_id=? AND site_id=? AND state='linked'", (self.bot_id, self.site_id)))
        report['linked'] = len(links)
        for link in links:
            patient = self.db.patients.find_one({'_id': link['patient_id'], 'site_id': self.site_id, 'schema_version': 1},
                                              {'status': 1, 'consent': 1, 'family_reminder': 1, 'family_privacy_request': 1})
            slot = due_slot(patient or {}, self.now())
            if not slot:
                continue
            args = (self.bot_id, self.site_id, link['patient_id'], slot)
            if self.store.db.execute('SELECT 1 FROM deliveries WHERE bot_id=? AND site_id=? AND patient_id=? AND slot=?', args).fetchone():
                continue
            report['due'] += 1
            if dry_run:
                continue
            with self.store.db:
                claimed = self.store.db.execute('INSERT OR IGNORE INTO deliveries(bot_id,site_id,patient_id,slot,link_hash,state,attempted) VALUES(?,?,?,?,?,?,?)',
                                                (*args, link['code_hash'], 'sending', self.now().timestamp())).rowcount
            if not claimed:
                continue
            # Re-read local binding and remote consent/schedule immediately before send.
            current = self.store.db.execute("SELECT 1 FROM links WHERE code_hash=? AND state='linked'", (link['code_hash'],)).fetchone()
            patient = self.db.patients.find_one({'_id': link['patient_id'], 'site_id': self.site_id, 'schema_version': 1},
                                              {'status': 1, 'consent': 1, 'family_reminder': 1, 'family_privacy_request': 1})
            if not current or due_slot(patient or {}, self.now()) != slot:
                with self.store.db:
                    self.store.db.execute('UPDATE deliveries SET state=? WHERE bot_id=? AND site_id=? AND patient_id=? AND slot=?', ('skipped', *args))
                continue
            try:
                result = self.client.call('sendMessage', chat_id=link['chat_id'],
                                          text='An Tâm — Nhắc đo\nĐã đến giờ đo theo lịch bạn đã đặt. Hãy chuẩn bị thiết bị và mở An Tâm để bắt đầu.')
                with self.store.db:
                    self.store.db.execute('UPDATE deliveries SET state=?,telegram_message_id=? WHERE bot_id=? AND site_id=? AND patient_id=? AND slot=?',
                                          ('sent', result['message_id'], *args))
                report['sent'] += 1
            except TelegramSetupError:
                with self.store.db:
                    self.store.db.execute('UPDATE deliveries SET state=? WHERE bot_id=? AND site_id=? AND patient_id=? AND slot=?', ('uncertain', *args))
                report['uncertain'] += 1
        return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true', help='Read schedules and report counts without sending')
    args = parser.parse_args()
    values, client, bot_id = configured()
    from pymongo import MongoClient
    from bootstrap import select_config
    select_config()
    from connection_health import single_worker
    site = (values.get('HEALTH_SITE_ID') or '').strip()
    uri = (values.get('MONGO_APP_URI') or '').strip()
    if not site or not uri:
        raise TelegramSetupError('Thiếu cấu hình dữ liệu An Tâm.')
    with MongoClient(uri, serverSelectionTimeoutMS=5000, socketTimeoutMS=5000) as mongo:
        store = LinkStore()
        scheduler = Scheduler(store, mongo[values.get('MONGO_DB', 'antam_home')], client, bot_id, site)
        if args.check:
            print(json.dumps(scheduler.tick(dry_run=True)), flush=True)
            return
        lock_root=Path(__file__).resolve().parent
        with single_worker(path=lock_root / '.telegram-reminders.lock'), single_worker(path=lock_root / '.telegram-link-worker.lock'):
            if client.call('getWebhookInfo').get('url'):
                raise TelegramSetupError('Bot đang có webhook. Chưa thay đổi webhook hiện hành.')
            print('Bộ nhắc Telegram đang chạy. Không cần mở website. Ctrl+C để dừng.', flush=True)
            next_schedule=0

            def available(site_id, patient_id):
                if site_id != site:return False
                if not scheduler.db.sites.find_one({'_id':site,'enabled':True},{'_id':1}):return False
                return bool(scheduler.db.patients.find_one({'_id':patient_id,'site_id':site,'schema_version':1,
                    'status':'active','consent.granted':True,'family_privacy_request.state':{'$ne':'requested'}},{'_id':1}))

            while True:
                try:
                    live = dotenv_values(ENV_PATH, interpolate=False)
                    enabled = (live.get('TELEGRAM_REMINDERS_ENABLED') or '').lower() == 'true'
                    # Stop rather than delivering with stale credentials or site configuration.
                    changed = any(live.get(k) != values.get(k) for k in ('TELEGRAM_BOT_TOKEN', 'HEALTH_SITE_ID', 'MONGO_APP_URI', 'MONGO_DB'))
                    if changed:
                        print('Cấu hình đã đổi. Hãy khởi động lại bộ nhắc.', flush=True)
                        return
                    cursor=store.db.execute('SELECT next_update FROM cursors WHERE bot_id=?',(bot_id,)).fetchone()
                    updates=client.call('getUpdates',offset=cursor[0] if cursor else 0,timeout=0,
                                        allowed_updates=['message','callback_query'])
                    for update in updates:
                        if store.handle(update,client,bot_id,available):
                            print('Đã xác nhận một liên kết Telegram mới.',flush=True)
                        with store.db:
                            store.db.execute('INSERT OR REPLACE INTO cursors(bot_id,next_update) VALUES(?,?)',(bot_id,update['update_id']+1))
                    with store.db:
                        store.db.execute('INSERT OR REPLACE INTO worker_health(bot_id,observed,receiving) VALUES(?,?,1)',(bot_id,time.time()))
                    if enabled and time.monotonic()>=next_schedule:
                        report = scheduler.tick()
                        next_schedule=time.monotonic()+20
                        if report['sent'] or report['uncertain']:
                            print(json.dumps(report), flush=True)
                except Exception:
                    print('Chưa kiểm tra được lịch nhắc. Sẽ kiểm tra lại, không in thông tin riêng.', flush=True)
                time.sleep(3)


if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print('Đã dừng bộ nhắc Telegram.', flush=True)
    except Exception:
        print('Chưa khởi động được bộ nhắc. Kiểm tra cấu hình hoặc cửa sổ đang chạy.', flush=True)
        raise SystemExit(1)
