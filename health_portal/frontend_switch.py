"""Read-only site-idle check before a real portal start/restart. No MQTT/jobs."""
import json
from datetime import datetime,timezone

TERMINAL = ('completed', 'failed', 'cancelled', 'rejected', 'expired')


def inspect_site_idle(db, site_id, now=None):
    if not site_id:
        raise ValueError('site_required')
    now = now or datetime.now(timezone.utc)
    base = {'site_id': site_id}
    counts = {
        'active_requests': db.measurement_requests.count_documents({**base, 'state': {'$nin': TERMINAL}}),
        'owned_leases': db.device_leases.count_documents({**base, 'owner_request': {'$ne': None}}),
        'non_idle_leases': db.device_leases.count_documents({**base, 'state': {'$ne': 'idle'}}),
        'live_outbox': db.measurement_outbox.count_documents({**base, 'state': {'$in': ['pending', 'retry', 'inflight']}, 'not_after': {'$gt': now}}),
    }
    return {'idle': not any(counts.values()), 'read_only': True, 'checked_at': now.isoformat(), **counts}


def assert_site_idle():
    from bootstrap import select_config
    select_config()
    import config
    from pymongo import MongoClient
    if not config.MONGO_APP_URI or not config.HEALTH_SITE_ID:
        raise ValueError('explicit_app_site_required')
    with MongoClient(config.MONGO_APP_URI,serverSelectionTimeoutMS=5000,socketTimeoutMS=5000) as client:
        db = client[config.MONGO_DB]
        db.command('ping')
        if not db.sites.find_one({'_id':config.HEALTH_SITE_ID,'enabled':True},{'_id':1}):
            raise ValueError('enabled_site_required')
        report = inspect_site_idle(db, config.HEALTH_SITE_ID)
    print(json.dumps(report), flush=True)
    if not report['idle']:
        raise ValueError('site_not_idle')
    return report


if __name__ == '__main__':
    try:
        assert_site_idle()
    except Exception:
        print('Preflight refused: idle state could not be verified. No changes made.', flush=True)
        raise SystemExit(1)
