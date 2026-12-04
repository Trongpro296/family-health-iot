"""Seed synthetic DATA-02 records. Never targets the measurement database."""
import argparse
import json
from urllib.parse import urlsplit

TARGET='signal_lab_home_test'

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    group=parser.add_mutually_exclusive_group(required=True)
    group.add_argument('--mock',action='store_true',help='Preview with mongomock, no network')
    group.add_argument('--atlas-test',action='store_true',help='Write synthetic fixtures to the fixed test DB')
    args=parser.parse_args()
    from health_records import HealthRecords
    from health_records_demo import seed_demo
    if args.mock:
        import mongomock
        client=mongomock.MongoClient(tz_aware=True)
        repo=HealthRecords(client[TARGET],transaction_runner=lambda fn:fn(None))
    else:
        import config
        from storage import MongoStore
        if urlsplit(config.MONGO_URI).hostname!='iot-home.rng9s6g.mongodb.net':
            raise ValueError('configured_cluster_not_expected')
        store=MongoStore(database=TARGET);client=store.client
        repo=store.health_records()
    try:
        repo.setup();seed=seed_demo(repo)
        print(json.dumps({'database':TARGET,'mock':args.mock,'synthetic_only':True,
                          'demo_login_enabled':False,**seed},ensure_ascii=True))
    finally:client.close()

if __name__=='__main__':
    try:main()
    except Exception as exc:
        print(json.dumps({'seed_failed':type(exc).__name__,'code':getattr(exc,'code',None)}))
        raise SystemExit(1)
