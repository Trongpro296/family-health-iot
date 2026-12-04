"""Explicit schema-only provisioning with a separately configured DB credential.

Never called on collector startup. Bootstrap is a separate, trusted operation;
this command does not create passwords, enable control, or purge data.
"""
import argparse,json
import config
from security_roles import role_store
from health_records import HealthRecords,identifier
from health_auth import HealthAuth
from measurement_service import MeasurementService
from measurement_status import MeasurementStatus
from measurement_results import MeasurementResults
from health_governance import HealthGovernance
from health_lifecycle import HealthLifecycle
from monitoring import Monitor

def provision(store,site_id):
    identifier(site_id,'site')
    store.setup();Monitor(store).setup()
    records=HealthRecords(store.db);records.setup()
    HealthAuth(records,site_id).setup()
    service=MeasurementService(records);service.setup()
    statuses=MeasurementStatus(service);statuses.setup()
    results=MeasurementResults(statuses);results.setup()
    governance=HealthGovernance(results);HealthLifecycle(governance).setup()

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--site-id',required=True)
    parser.add_argument('--database',default=config.MONGO_DB);parser.add_argument('--apply',action='store_true')
    args=parser.parse_args()
    if not args.apply:raise SystemExit('Explicit --apply and MONGO_SCHEMA_URI required; no changes made.')
    store=None
    try:
        store=role_store('schema',args.database);provision(store,args.site_id)
        print(json.dumps({'schema_provisioned':True,'database':args.database,'accounts_created':False,'control_enabled':False}))
    except Exception as exc:
        print(json.dumps({'schema_failed':type(exc).__name__,'code':getattr(exc,'code',None)}));raise SystemExit(1)
    finally:
        if store:store.client.close()
