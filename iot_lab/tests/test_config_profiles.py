"""Configuration isolation in fresh processes; no DB/broker/credential access."""
import json,os,subprocess,sys,tempfile,unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
FIELDS=['CONFIG_PROFILE','MONGO_DB','MONGO_URI','MONGO_APP_URI','MONGO_SERVICE_URI',
    'MONGO_SCHEMA_URI','MQTT_USER','MQTT_PASSWORD','MQTT_CA_FILE','MQTT_CLIENT_ID',
    'MEASUREMENT_CONTROL_ENABLED','HEALTH_LIFECYCLE_ENABLED']

class ConfigProfileTests(unittest.TestCase):
    def run_config(self,content,*,profile='antam',extra=None,entry='config'):
        with tempfile.TemporaryDirectory() as directory:
            path=Path(directory)/'.env';path.write_text(content,encoding='utf-8')
            env={k:v for k,v in os.environ.items() if not k.startswith('ANTAM_')}
            env.update({'IOT_CONFIG_PROFILE':profile,'ANTAM_ENV_FILE':str(path),
                'MONGO_DB':'synthetic_legacy_db','MONGO_URI':'mongodb://legacy.invalid',
                'MONGO_APP_URI':'mongodb://legacy-app.invalid','MONGO_SERVICE_URI':'mongodb://legacy-service.invalid',
                'MONGO_SCHEMA_URI':'mongodb://legacy-schema.invalid','MQTT_USER':'legacy-user',
                'MQTT_PASSWORD':'synthetic-legacy-password','MEASUREMENT_CONTROL_ENABLED':'true',
                'HEALTH_LIFECYCLE_ENABLED':'true'})
            env.update(extra or {})
            script="import sys,json;sys.path.insert(0,'iot_lab');sys.path.insert(0,'health_portal');"
            if entry!='config':script+='import '+entry+';'
            script+='import config;print(json.dumps({k:getattr(config,k) for k in '+repr(FIELDS)+'}))'
            result=subprocess.run([sys.executable,'-B','-c',script],cwd=ROOT,env=env,capture_output=True,text=True,timeout=25)
            self.assertEqual(result.returncode,0,result.stderr)
            return json.loads(result.stdout),path

    def test_antam_does_not_inherit_legacy_credentials_or_flags(self):
        cfg,_=self.run_config('')
        self.assertEqual(cfg['CONFIG_PROFILE'],'antam');self.assertEqual(cfg['MONGO_DB'],'antam_home')
        for key in ('MONGO_URI','MONGO_APP_URI','MONGO_SERVICE_URI','MONGO_SCHEMA_URI','MQTT_USER','MQTT_PASSWORD'):
            self.assertEqual(cfg[key],'',key)
        self.assertFalse(cfg['MEASUREMENT_CONTROL_ENABLED']);self.assertFalse(cfg['HEALTH_LIFECYCLE_ENABLED'])
        self.assertEqual(cfg['MQTT_CLIENT_ID'],'antam-collector-01')

    def test_antam_uses_own_file_literal_password_and_relative_ca(self):
        cfg,path=self.run_config('MONGO_DB=isolated_test\nMQTT_USER=own-user\nMQTT_PASSWORD=literal-${NOT_EXPANDED}\nMQTT_CA_FILE=certs/ca.pem\n')
        self.assertEqual(cfg['MONGO_DB'],'isolated_test');self.assertEqual(cfg['MQTT_USER'],'own-user')
        self.assertEqual(cfg['MQTT_PASSWORD'],'literal-${NOT_EXPANDED}')
        self.assertEqual(Path(cfg['MQTT_CA_FILE']),path.parent/'certs'/'ca.pem')

    def test_only_explicit_antam_environment_prefix_can_override_file(self):
        cfg,_=self.run_config('MONGO_DB=file_db\n',extra={'ANTAM_MONGO_DB':'prefix_db'})
        self.assertEqual(cfg['MONGO_DB'],'prefix_db')

    def test_legacy_profile_keeps_existing_environment_precedence(self):
        cfg,_=self.run_config('MONGO_DB=antam_ignored\n',profile='legacy')
        self.assertEqual(cfg['CONFIG_PROFILE'],'legacy');self.assertEqual(cfg['MONGO_DB'],'synthetic_legacy_db')
        self.assertEqual(cfg['MQTT_USER'],'legacy-user')

    def test_portal_and_worker_select_antam_before_importing_backend(self):
        for entry in ('server','worker'):
            with self.subTest(entry=entry):
                cfg,_=self.run_config('',profile='legacy',entry=entry)
                self.assertEqual(cfg['CONFIG_PROFILE'],'antam');self.assertEqual(cfg['MONGO_SERVICE_URI'],'')

    def test_importing_portal_into_legacy_process_is_rejected(self):
        env={**os.environ,'IOT_CONFIG_PROFILE':'legacy'}
        script="import sys;sys.path.insert(0,'iot_lab');sys.path.insert(0,'health_portal');import config;import server"
        result=subprocess.run([sys.executable,'-B','-c',script],cwd=ROOT,env=env,capture_output=True,text=True,timeout=20)
        self.assertNotEqual(result.returncode,0);self.assertIn('separate process',result.stderr)

if __name__=='__main__':unittest.main()
