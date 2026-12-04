import os
from pathlib import Path
from dotenv import load_dotenv,dotenv_values

ROOT = Path(__file__).resolve().parent
CONFIG_PROFILE=os.getenv('IOT_CONFIG_PROFILE','legacy').strip().lower()
if CONFIG_PROFILE not in ('legacy','antam'):raise ValueError('unknown_config_profile')
if CONFIG_PROFILE=='antam':
    CONFIG_FILE=Path(os.getenv('ANTAM_ENV_FILE',str(ROOT.parent/'health_portal'/'.env'))).resolve()
    # Do not load legacy .env or inherit its generic MONGO_*/MQTT_* variables.
    # Explicit ANTAM_* process overrides are supported for this profile only.
    _values=dotenv_values(CONFIG_FILE,interpolate=False)
    def _get(name,default=''):
        value=os.environ.get('ANTAM_'+name,_values.get(name,default))
        return default if value is None else value
else:
    CONFIG_FILE=ROOT/'.env'
    load_dotenv(CONFIG_FILE,interpolate=False)
    _get=os.getenv
MONGO_URI = _get("MONGO_URI", "" if CONFIG_PROFILE=='antam' else "mongodb://127.0.0.1:27017").strip()
MONGO_DB = _get("MONGO_DB", "antam_home" if CONFIG_PROFILE=='antam' else "signal_lab")
RETENTION_DAYS = int(_get("RETENTION_DAYS", "7"))
if not 1 <= RETENTION_DAYS <= 3650:
    raise ValueError("RETENTION_DAYS must be 1..3650")
MQTT_HOST = _get("MQTT_HOST", "" if CONFIG_PROFILE=='antam' else "127.0.0.1")
MQTT_PORT = int(_get("MQTT_PORT", "8883" if CONFIG_PROFILE=='antam' else "1883"))
MQTT_TOPIC = _get("MQTT_TOPIC", "iot/+/raw")
MQTT_USER = _get("MQTT_USER", "")
MQTT_PASSWORD = _get("MQTT_PASSWORD", "")
MQTT_TLS = _get("MQTT_TLS", "true" if CONFIG_PROFILE=='antam' else "false").lower() == "true"
MQTT_CA_FILE = _get("MQTT_CA_FILE", "").strip()
if MQTT_CA_FILE and not Path(MQTT_CA_FILE).is_absolute():
    MQTT_CA_FILE = str((CONFIG_FILE.parent if CONFIG_PROFILE=='antam' else ROOT) / MQTT_CA_FILE)
MQTT_CLIENT_ID = _get("MQTT_CLIENT_ID", "antam-collector-01" if CONFIG_PROFILE=='antam' else "signal-lab-collector")
# Display-only experiment. Background monitoring continues to use strict analysis.
PPG_VIEW_PROFILE = _get("PPG_VIEW_PROFILE", "strict").strip().lower()
if PPG_VIEW_PROFILE not in ("strict", "experimental"):
    raise ValueError("PPG_VIEW_PROFILE must be strict or experimental")
# Opt in only after DATA-04, HOME firmware and broker ACL are integrated.
MEASUREMENT_CONTROL_ENABLED = _get("MEASUREMENT_CONTROL_ENABLED", "false").strip().lower() == "true"
# DATA-06 purge is separately opt-in after provisioning and policy review.
HEALTH_LIFECYCLE_ENABLED = _get("HEALTH_LIFECYCLE_ENABLED", "false").strip().lower() == "true"
MONGO_APP_URI = _get('MONGO_APP_URI','').strip()
MONGO_SERVICE_URI = _get('MONGO_SERVICE_URI','').strip()
MONGO_SCHEMA_URI = _get('MONGO_SCHEMA_URI','').strip()
HEALTH_SITE_ID = _get('HEALTH_SITE_ID','').strip()
TELEGRAM_BOT_TOKEN = _get('TELEGRAM_BOT_TOKEN','').strip() if CONFIG_PROFILE=='antam' else ''
TELEGRAM_BOT_USERNAME = _get('TELEGRAM_BOT_USERNAME','').strip() if CONFIG_PROFILE=='antam' else ''
TELEGRAM_BOT_ID = _get('TELEGRAM_BOT_ID','').strip() if CONFIG_PROFILE=='antam' else ''
