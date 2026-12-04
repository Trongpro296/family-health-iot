"""Read-only configuration inventory and readiness check for FW-05 device integration.

Inspects firmware headers (DEVICE_ID, MqttCloud.h, WiFiConfig.h), prebuilt ELF/BIN
images, selected config profile flags and separate DB/MQTT roles, and optionally queries MongoDB
read-only to verify site, operator/admin users, and device registration.
Never prints passwords, URIs, Wi-Fi SSIDs, or tokens.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re
import sys
from urllib.parse import urlsplit

IOT_LAB_DIR = Path(__file__).resolve().parent
REPO_ROOT = IOT_LAB_DIR.parent
if str(IOT_LAB_DIR) not in sys.path:
    sys.path.insert(0, str(IOT_LAB_DIR))

import config


def _hash_tag(value: str) -> str:
    if not value:
        return ''
    return hashlib.sha256(value.encode('utf-8')).hexdigest()[:8]


def _extract_cstr(text: str, name: str) -> str:
    match = re.search(rf'{re.escape(name)}\s*(?:\[\s*\])?\s*=\s*"([^"]*)"', text)
    return match.group(1) if match else ''


def _norm_pem(pem_text: str) -> str:
    return '\n'.join(line.strip() for line in pem_text.strip().splitlines() if line.strip())


def _uri_meta(uri: str) -> dict:
    if not uri:
        return {'set': False}
    parsed = urlsplit(uri)
    user = parsed.username or ''
    return {
        'set': True,
        'scheme': parsed.scheme,
        'host': parsed.hostname or '',
        'user_tag': _hash_tag(user),
        'has_password': bool(parsed.password),
    }


def inspect_firmware_tree(repo_root: Path = REPO_ROOT) -> dict:
    fw_dir = repo_root / 'firmware' / 'HealthRawDirect'
    ino_path = fw_dir / 'HealthRawDirect.ino'
    mqtt_path = fw_dir / 'MqttCloud.h'
    wifi_path = fw_dir / 'WiFiConfig.h'
    build_mode_path = fw_dir / 'BuildMode.h'

    ino = ino_path.read_text(encoding='utf-8', errors='replace') if ino_path.exists() else ''
    mqtt_hdr = mqtt_path.read_text(encoding='utf-8', errors='replace') if mqtt_path.exists() else ''
    wifi_hdr = wifi_path.read_text(encoding='utf-8', errors='replace') if wifi_path.exists() else ''
    build_mode = build_mode_path.read_text(encoding='utf-8', errors='replace') if build_mode_path.exists() else ''

    device_id = _extract_cstr(ino, 'DEVICE_ID')
    device_id_valid = bool(re.fullmatch(r'[A-Za-z0-9_-]{1,31}', device_id))
    cloud_host = _extract_cstr(mqtt_hdr, 'CLOUD_HOST')
    cloud_user = _extract_cstr(mqtt_hdr, 'CLOUD_USER')
    cloud_pass = _extract_cstr(mqtt_hdr, 'CLOUD_PASSWORD')
    port_m = re.search(r'CLOUD_PORT\s*=\s*(\d+)', mqtt_hdr)
    cloud_port = int(port_m.group(1)) if port_m else None
    ca_m = re.search(r'-----BEGIN CERTIFICATE-----.*?-----END CERTIFICATE-----', mqtt_hdr, re.S)

    src_files = [
        p for p in fw_dir.glob('*')
        if p.suffix in ('.ino', '.h', '.cpp') and not p.name.endswith('.example.h')
    ]
    latest_src_mtime = max((p.stat().st_mtime for p in src_files), default=0.0)
    home_bin = repo_root / '.build' / 'fw01-home' / 'HealthRawDirect.ino.bin'
    wear_bin = repo_root / '.build' / 'fw01-wearable' / 'HealthRawDirect.ino.bin'

    return {
        'device_id': device_id,
        'device_id_valid': device_id_valid,
        'default_mode_is_wearable': '#define FIRMWARE_MODE FIRMWARE_MODE_WEARABLE_EMERGENCY' in build_mode,
        'wifi_configured': bool(wifi_hdr and 'YOUR_' not in wifi_hdr and _extract_cstr(wifi_hdr, 'WIFI_SSID')),
        'cloud_host': cloud_host,
        'cloud_port': cloud_port,
        'cloud_user_tag': _hash_tag(cloud_user),
        'cloud_user': cloud_user,
        'cloud_pass': cloud_pass,
        'cloud_credentials_set': bool(cloud_host and cloud_host != 'YOUR_MQTT_HOST' and cloud_user and 'YOUR_' not in cloud_user and cloud_pass and 'YOUR_' not in cloud_pass),
        'ca_pem': ca_m.group(0) if ca_m else '',
        'ca_present': bool(ca_m),
        'wearable_bin_exists': wear_bin.exists(),
        'wearable_bin_fresh': wear_bin.exists() and wear_bin.stat().st_mtime >= latest_src_mtime,
        'home_bin_exists': home_bin.exists(),
        'home_bin_fresh': home_bin.exists() and home_bin.stat().st_mtime >= latest_src_mtime,
    }


def _check_mongo_read_only(env_cfg, target_db: str, site_id: str, device_id: str) -> dict:
    from storage import MongoStore

    uri = getattr(env_cfg, 'MONGO_SERVICE_URI', '') or getattr(env_cfg, 'MONGO_URI', '')
    if not uri:
        return {'checked': False, 'reason': 'no_mongo_uri'}
    store = None
    try:
        store = MongoStore(uri=uri, database=target_db)
        store.client.admin.command('ping')
        # Runtime service has collection-level permissions, not unrestricted
        # listCollections. Ask only for names it is authorized to access.
        collections = set(store.db.list_collection_names(authorizedCollections=True))
        required_colls = {
            'sites', 'users', 'devices', 'patients', 'assessments',
            'measurement_requests', 'device_leases', 'measurement_outbox',
            'measurement_status_inbox', 'assessment_results', 'unassigned_sessions',
        }
        missing_colls = sorted(required_colls - collections)
        site_doc = store.db.sites.find_one({'_id': site_id}, {'_id': 1, 'enabled': 1, 'auth_initialized': 1, 'code': 1}) if (site_id and 'sites' in collections) else None
        device_doc = store.db.devices.find_one({'_id': device_id}, {'_id': 1, 'site_id': 1, 'enabled': 1, 'mode': 1}) if 'devices' in collections else None
        admin_count = store.db.users.count_documents({'enabled': True, 'login_enabled': True, 'memberships': {'$elemMatch': {'site_id': site_id, 'role': 'admin'}}}) if (site_id and 'users' in collections) else 0
        op_count = store.db.users.count_documents({'enabled': True, 'login_enabled': True, 'memberships': {'$elemMatch': {'site_id': site_id, 'role': 'operator'}}}) if (site_id and 'users' in collections) else 0
        raw_count = store.db.raw_inbox.count_documents({}) if 'raw_inbox' in collections else 0
        return {
            'checked': True,
            'ping': True,
            'database': target_db,
            'schema_ready': len(missing_colls) == 0,
            'missing_collections': missing_colls,
            'site_found_enabled': bool(site_doc and site_doc.get('enabled')),
            'site_auth_initialized': bool(site_doc and site_doc.get('auth_initialized')),
            'device_registered_at_site': bool(device_doc and device_doc.get('enabled') and device_doc.get('site_id') == site_id),
            'device_doc_site_id': device_doc.get('site_id', '') if device_doc else '',
            'active_admins': admin_count,
            'active_operators': op_count,
            'existing_raw_inbox_count': raw_count,
        }
    except Exception as exc:
        return {'checked': True, 'ping': False, 'error': type(exc).__name__}
    finally:
        if store is not None:
            store.client.close()


def evaluate_readiness(repo_root: Path = REPO_ROOT, env_cfg=config, *, check_mongo: bool = False,
                       target_db: str = '', expected_device_id: str = '') -> dict:
    fw = inspect_firmware_tree(repo_root)
    db_name = target_db or getattr(env_cfg, 'MONGO_DB', 'signal_lab_home')
    ca_file_val = getattr(env_cfg, 'MQTT_CA_FILE', '')
    ca_file_path = Path(ca_file_val) if ca_file_val else None
    if ca_file_path and not ca_file_path.is_absolute():
        ca_file_path = repo_root / 'iot_lab' / ca_file_val
    env_ca_pem = ca_file_path.read_text(encoding='utf-8', errors='replace') if (ca_file_path and ca_file_path.exists()) else ''

    mqtt_host = getattr(env_cfg, 'MQTT_HOST', '')
    mqtt_port = getattr(env_cfg, 'MQTT_PORT', 0)
    mqtt_user = getattr(env_cfg, 'MQTT_USER', '')
    mqtt_pass = getattr(env_cfg, 'MQTT_PASSWORD', '')
    mqtt_tls = bool(getattr(env_cfg, 'MQTT_TLS', False))

    app_uri = _uri_meta(getattr(env_cfg, 'MONGO_APP_URI', ''))
    svc_uri = _uri_meta(getattr(env_cfg, 'MONGO_SERVICE_URI', ''))
    sch_uri = _uri_meta(getattr(env_cfg, 'MONGO_SCHEMA_URI', ''))
    site_id = getattr(env_cfg, 'HEALTH_SITE_ID', '')
    site_id_valid = bool(re.fullmatch(r'site_[a-f0-9]{32}', site_id))
    control_enabled = bool(getattr(env_cfg, 'MEASUREMENT_CONTROL_ENABLED', False))

    same_mqtt_account = bool(mqtt_user and fw['cloud_user'] and mqtt_user == fw['cloud_user'] and mqtt_pass == fw['cloud_pass'])
    distinct_db_roles = (
        app_uri['set'] and svc_uri['set']
        and app_uri['user_tag'] != svc_uri['user_tag']
        and (not sch_uri['set'] or (sch_uri['user_tag'] != app_uri['user_tag'] and sch_uri['user_tag'] != svc_uri['user_tag']))
    )

    device_id = fw['device_id']
    device_matches = (not expected_device_id) or (device_id == expected_device_id)

    checks = {
        'firmware_device_id_valid': fw['device_id_valid'] and device_matches,
        'firmware_wearable_default_preserved': fw['default_mode_is_wearable'],
        'firmware_wifi_configured': fw['wifi_configured'],
        'firmware_builds_fresh': fw['wearable_bin_fresh'] and fw['home_bin_fresh'],
        'mqtt_tls_and_ca_match': bool(mqtt_tls and env_ca_pem and fw['ca_present'] and _norm_pem(env_ca_pem) == _norm_pem(fw['ca_pem'])),
        'mqtt_broker_match': bool(mqtt_host and mqtt_host == fw['cloud_host'] and int(mqtt_port) == int(fw['cloud_port'] or -1)),
        'mqtt_separate_device_and_service_accounts': bool(mqtt_user and fw['cloud_credentials_set'] and fw['cloud_user'] != mqtt_user and not same_mqtt_account),
        'mongo_app_uri_set': app_uri['set'],
        'mongo_service_uri_set': svc_uri['set'],
        'mongo_distinct_role_credentials': distinct_db_roles,
        'health_site_id_valid': site_id_valid,
        'measurement_control_flag_enabled': control_enabled,
    }

    mongo_info = _check_mongo_read_only(env_cfg, db_name, site_id, device_id) if check_mongo else {'checked': False}
    if check_mongo and mongo_info.get('checked'):
        checks['mongo_ping'] = bool(mongo_info.get('ping'))
        checks['mongo_schema_ready'] = bool(mongo_info.get('schema_ready'))
        checks['mongo_site_enabled'] = bool(mongo_info.get('site_found_enabled'))
        checks['mongo_device_registered'] = bool(mongo_info.get('device_registered_at_site'))
        checks['mongo_site_users_ready'] = (mongo_info.get('active_admins', 0) >= 1 and mongo_info.get('active_operators', 0) >= 1)

    blockers = [k for k, v in checks.items() if not v]
    return {
        'ready': len(blockers) == 0,
        'blockers': blockers,
        'checks': checks,
        'details': {
            'config_profile':getattr(env_cfg,'CONFIG_PROFILE','legacy'),
            'config_file':str(getattr(env_cfg,'CONFIG_FILE',IOT_LAB_DIR/'.env')),
            'device_id': device_id,
            'target_database': db_name,
            'health_site_id': site_id,
            'mqtt_host': mqtt_host,
            'mqtt_port': mqtt_port,
            'mqtt_service_user_tag': _hash_tag(mqtt_user),
            'mqtt_device_user_tag': fw['cloud_user_tag'],
            'mqtt_same_account': same_mqtt_account,
            'mongo_app_role': app_uri,
            'mongo_service_role': svc_uri,
            'mongo_schema_role': sch_uri,
            'mongodb': mongo_info,
        },
    }


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--mongo', action='store_true', help='Ping MongoDB and check collections/site/device read-only')
    parser.add_argument('--database', default='', help='Override target database name for read-only inspection')
    parser.add_argument('--device-id', default='', help='Require firmware DEVICE_ID to match this ID')
    args = parser.parse_args(argv)
    report = evaluate_readiness(check_mongo=args.mongo, target_db=args.database, expected_device_id=args.device_id)
    print(json.dumps(report, indent=2, ensure_ascii=True))
    return 0 if report['ready'] else 1


if __name__ == '__main__':
    raise SystemExit(main())
