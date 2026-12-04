"""An Tâm HOME collector launcher; no legacy configuration fallback."""
from bootstrap import select_config
select_config()
import config

def main():
    required=('MONGO_SERVICE_URI','MQTT_HOST','MQTT_USER','MQTT_PASSWORD','MQTT_CLIENT_ID')
    missing=[name for name in required if not getattr(config,name,'').strip()]
    if missing:raise SystemExit('Configure health_portal/.env first: '+', '.join(missing))
    from collector import main as collect
    from connection_health import single_worker
    try:
        with single_worker():
            collect()
    except RuntimeError as exc:
        if str(exc)!='collector_already_running':raise
        raise SystemExit('Collector An Tam dang chay. Khong mo them phien thu hai.')

if __name__=='__main__':main()
