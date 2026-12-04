"""Run shared provisioning/readiness tools using health_portal/.env only."""
import argparse,runpy,sys
from pathlib import Path
from bootstrap import select_config
select_config()
import config

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('command',choices=('readiness','mqtt','provision','config'))
    args,remaining=parser.parse_known_args()
    if args.command=='config':
        import json
        print(json.dumps({'profile':config.CONFIG_PROFILE,'config_file':str(config.CONFIG_FILE),
            'database':config.MONGO_DB,'control_enabled':config.MEASUREMENT_CONTROL_ENABLED,
            'lifecycle_enabled':config.HEALTH_LIFECYCLE_ENABLED,
            'app_credential_set':bool(config.MONGO_APP_URI),'service_credential_set':bool(config.MONGO_SERVICE_URI),
            'schema_credential_set':bool(config.MONGO_SCHEMA_URI),'site_set':bool(config.HEALTH_SITE_ID)},indent=2))
    else:
        scripts={'readiness':'check_fw05_readiness.py','mqtt':'check_mqtt.py','provision':'provision_health.py'}
        script=Path(__file__).resolve().parents[1]/'iot_lab'/scripts[args.command]
        if args.command=='mqtt' and not all((config.MQTT_HOST,config.MQTT_USER,config.MQTT_PASSWORD)):
            raise SystemExit('Configure the An Tâm service MQTT credential in health_portal/.env first.')
        sys.argv=[str(script),*remaining]
        runpy.run_path(str(script),run_name='__main__')
