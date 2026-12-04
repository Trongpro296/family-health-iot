"""DATA-06 authentication and application boundary; synthetic users only."""
import sys,unittest
from pathlib import Path
from datetime import datetime,timedelta,timezone
from unittest.mock import patch
import mongomock
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from health_records import HealthRecords,Actor,AccessDenied,InvalidRecord
from health_records_demo import seed_demo,SITE,PATIENT_A
from health_auth import HealthAuth,password_hash,verify_password,token_id
from health_api import HealthAPI
from security_roles import role_matrix,role_store

PASSWORD='Synthetic-password-for-tests-only-2026'

class AuthTests(unittest.TestCase):
    def setUp(self):
        self.now=datetime(2026,12,1,7,tzinfo=timezone.utc)
        # Keep Mongo's TTL clock independent of the execution host's wall clock.
        # Freeze it for these auth tests: advancing the application clock must
        # still exercise expiry checks even before a TTL daemon removes rows.
        ttl_clock=patch('mongomock.utcnow',return_value=self.now.replace(tzinfo=None))
        ttl_clock.start();self.addCleanup(ttl_clock.stop)
        self.db=mongomock.MongoClient(tz_aware=True).data06_auth_test
        self.records=HealthRecords(self.db,clock=lambda:self.now,transaction_runner=lambda f:f(None))
        self.records.setup();seed_demo(self.records)
        self.auth=HealthAuth(self.records,SITE);self.auth.setup()
        self.admin_id=self.auth.bootstrap_admin('security_admin',PASSWORD)
        self.admin_token=self.auth.login('security_admin',PASSWORD);self.admin=self.auth.resolve(self.admin_token)
        self.operator_id=self.auth.create_user(self.admin,'security_operator',PASSWORD)
        self.operator_token=self.auth.login('security_operator',PASSWORD)
        self.api=HealthAPI(self.db,SITE,clock=lambda:self.now,transaction_runner=lambda f:f(None))

    def test_login_only_stores_hashes_not_password_or_bearer(self):
        self.assertNotIn(PASSWORD,str(list(self.db.users.find())))
        self.assertNotIn(self.operator_token,str(list(self.db.auth_sessions.find())))
        self.assertNotIn(self.admin_token,str(list(self.db.assessment_audit.find())))
        self.assertEqual(self.api.call(self.operator_token,'patients.get',patient_id=PATIENT_A)['_id'],PATIENT_A)

    def test_password_salt_and_validation(self):
        a=password_hash(PASSWORD);b=password_hash(PASSWORD)
        self.assertNotEqual(a,b);self.assertTrue(verify_password(PASSWORD,a));self.assertFalse(verify_password('wrong',a))
        for value in ('1','1234','mật khẩu','x'*128):
            encoded=password_hash(value)
            self.assertTrue(verify_password(value,encoded))
            self.assertFalse(verify_password(value+'!',encoded))
        for value in ('','x'*129,'null\x00char',None):
            with self.assertRaises(InvalidRecord):password_hash(value)

    def test_no_bootstrap_or_service_methods_in_client_allowlist(self):
        for operation in ('bootstrap_admin','run_one','setup','__class__'):
            with self.assertRaises(AccessDenied):self.api.call(self.admin_token,operation)
        with self.assertRaises(AccessDenied):self.auth.bootstrap_admin('another_admin',PASSWORD)

    def test_forged_actor_or_client_site_is_rejected(self):
        with self.assertRaises(AccessDenied):self.api.records.get_patient(Actor(self.operator_id,SITE),PATIENT_A)
        with self.assertRaises(AccessDenied):self.api.call(self.operator_token,'patients.get',patient_id=PATIENT_A,site_id=SITE)
        with self.assertRaises(AccessDenied):self.api.call('invalid','patients.list')

    def test_logout_invalidates_token_and_already_resolved_actor(self):
        actor=self.api.auth.resolve(self.operator_token)
        self.api.logout(self.operator_token)
        with self.assertRaises(AccessDenied):self.api.call(self.operator_token,'patients.list')
        with self.assertRaises(AccessDenied):self.api.records.get_patient(actor,PATIENT_A)
        self.api.logout(self.operator_token)

    def test_idle_and_absolute_expiry_enforced_without_ttl_daemon(self):
        self.now+=timedelta(minutes=16)
        with self.assertRaises(AccessDenied):self.api.call(self.operator_token,'patients.list')
        token=self.auth.login('security_operator',PASSWORD)
        self.now+=timedelta(hours=8,seconds=1)
        self.db.auth_sessions.update_one({'_id':token_id(token)},{'$set':{'last_seen':self.now}})
        self.assertIsNotNone(self.db.auth_sessions.find_one({'_id':token_id(token)}))
        with self.assertRaises(AccessDenied):self.api.call(token,'patients.list')

    def test_mock_ttl_still_removes_sessions_when_its_clock_advances(self):
        sid=token_id(self.operator_token)
        self.assertIsNotNone(self.db.auth_sessions.find_one({'_id':sid}))
        after_expiry=(self.now+timedelta(hours=8,seconds=1)).replace(tzinfo=None)
        with patch('mongomock.utcnow',return_value=after_expiry):
            self.assertIsNone(self.db.auth_sessions.find_one({'_id':sid}))

    def test_password_change_revokes_all_old_sessions(self):
        self.auth.change_user(self.admin,self.operator_id,password=PASSWORD+'-changed')
        with self.assertRaises(AccessDenied):self.api.call(self.operator_token,'patients.list')
        with self.assertRaises(AccessDenied):self.auth.login('security_operator',PASSWORD)
        token=self.auth.login('security_operator',PASSWORD+'-changed')
        self.assertTrue(self.api.call(token,'patients.list'))

    def test_repeated_failures_lock_temporarily(self):
        for _ in range(5):
            with self.assertRaises(AccessDenied):self.auth.login('security_operator','wrong-password')
        with self.assertRaises(AccessDenied):self.auth.login('security_operator',PASSWORD)
        self.now+=timedelta(minutes=16)
        self.assertTrue(self.auth.login('security_operator',PASSWORD))

    def test_last_admin_protected_and_account_redaction_revokes_access(self):
        with self.assertRaises(InvalidRecord):self.auth.change_user(self.admin,self.admin_id,enabled=False)
        self.auth.change_user(self.admin,self.operator_id,redact=True)
        row=self.db.users.find_one({'_id':self.operator_id})
        self.assertTrue(row['redacted']);self.assertEqual(row['memberships'],[])
        self.assertFalse(row['login_enabled']);self.assertEqual(row['password_hash'],'!disabled')
        with self.assertRaises(AccessDenied):self.api.call(self.operator_token,'patients.list')

    def test_operator_cannot_manage_accounts_or_delete_patients(self):
        with self.assertRaises(AccessDenied):self.api.call(self.operator_token,'users.create',login='bad_admin',password=PASSWORD,role='admin')
        with self.assertRaises(AccessDenied):self.api.call(self.operator_token,'patients.delete',patient_id=PATIENT_A,expected_version=1,reason='privacy_request')

    def test_token_is_bound_to_server_site(self):
        site='site_'+'9'*32;self.db.sites.insert_one({'_id':site,'enabled':True,'code':'OTHER-SECURITY-SITE'})
        other=HealthAPI(self.db,site,clock=lambda:self.now,transaction_runner=lambda f:f(None))
        with self.assertRaises(AccessDenied):other.call(self.operator_token,'patients.list')

    def test_site_admin_cannot_change_shared_cross_site_account(self):
        self.db.users.update_one({'_id':self.operator_id},{'$push':{'memberships':{'site_id':'site_'+'9'*32,'role':'operator'}}})
        with self.assertRaises(AccessDenied):self.auth.change_user(self.admin,self.operator_id,enabled=False)
        self.assertTrue(self.db.users.find_one({'_id':self.operator_id})['enabled'])

    def test_database_role_matrix_keeps_app_from_raw_writes_and_requires_explicit_uri(self):
        matrix=role_matrix();self.assertEqual(matrix['app']['raw_inbox'],['find'])
        self.assertNotIn('raw_timeseries',matrix['app'])
        self.assertEqual(matrix['service']['devices'],['find','update'])
        with patch('config.MONGO_APP_URI',''):
            with self.assertRaises(ValueError):role_store('app')

if __name__=='__main__':unittest.main()
