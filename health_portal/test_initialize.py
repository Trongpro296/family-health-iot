"""Trusted account bootstrap on isolated RAM data; no real account provisioning."""
import sys,unittest
from unittest.mock import patch
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import mongomock
from initialize import initialize
from health_records import HealthRecords,InvalidState,AccessDenied
from health_auth import HealthAuth
from health_api import HealthAPI
from measurement_service import MeasurementService

SITE='site_'+'4'*32
ADMIN='Synthetic-admin-test-password-2026'
OPERATOR='Synthetic-operator-test-password-2026'

class InitializationTests(unittest.TestCase):
    def setUp(self):
        self.db=mongomock.MongoClient(tz_aware=True).antam_home
        r=HealthRecords(self.db,transaction_runner=lambda f:f(None));r.setup()
        HealthAuth(r,SITE).setup();MeasurementService(r).setup()
    def initialize(self,**kwargs):
        return initialize(self.db,SITE,'antam_admin',ADMIN,'antam_operator',OPERATOR,
                          transaction_runner=lambda f:f(None),**kwargs)
    def test_creates_scoped_accounts_device_and_hashed_passwords(self):
        result=self.initialize();self.assertTrue(result['initialized'])
        self.assertEqual(self.db.users.count_documents({}),2)
        stored=str(list(self.db.users.find()));self.assertNotIn(ADMIN,stored);self.assertNotIn(OPERATOR,stored)
        api=HealthAPI(self.db,SITE,transaction_runner=lambda f:f(None))
        for login,password,role in [('antam_admin',ADMIN,'admin'),('antam_operator',OPERATOR,'operator')]:
            token=api.login(login,password);self.assertEqual(api.call(token,'session.get')['role'],role);api.logout(token)
        self.assertEqual(self.db.devices.find_one({'_id':'esp32-01'})['site_id'],SITE)
        self.assertEqual(self.db.measurement_outbox.count_documents({}),0)
    def test_retry_does_not_create_duplicates_or_reset_passwords(self):
        self.initialize();before=[u['password_hash'] for u in self.db.users.find()]
        self.initialize();self.assertEqual(self.db.users.count_documents({}),2)
        self.assertEqual([u['password_hash'] for u in self.db.users.find()],before)
        self.assertEqual(self.db.devices.count_documents({}),1)
    def test_refuses_other_database_before_writes(self):
        other=self.db.client.other_database
        with self.assertRaises(InvalidState):
            initialize(other,SITE,'antam_admin',ADMIN,'antam_operator',OPERATOR,transaction_runner=lambda f:f(None))
        self.assertEqual(other.users.count_documents({}),0)
    def test_missing_schema_and_invalid_password_do_not_create_site(self):
        with self.assertRaises(InvalidState):
            initialize(mongomock.MongoClient().antam_home,SITE,'admin',ADMIN,'operator',OPERATOR,transaction_runner=lambda f:f(None))
        with self.assertRaises(ValueError):
            initialize(self.db,SITE,'admin','','operator',OPERATOR,transaction_runner=lambda f:f(None))
        self.assertEqual(self.db.sites.count_documents({}),0)

    def test_short_passwords_work_for_bootstrap_and_website_auth(self):
        initialize(self.db,SITE,'antam_admin','1','antam_operator','1234',transaction_runner=lambda f:f(None))
        api=HealthAPI(self.db,SITE,transaction_runner=lambda f:f(None))
        for login,password in [('antam_admin','1'),('antam_operator','1234')]:
            token=api.login(login,password)
            self.assertEqual(api.call(token,'session.get')['login'],login)
            api.logout(token)

    def test_bootstrap_does_not_login_before_transaction_commit(self):
        with (patch.object(HealthAuth,'login',side_effect=AssertionError('uncommitted_login')),
              patch.object(HealthAuth,'resolve',side_effect=AssertionError('uncommitted_session'))):
            self.assertTrue(self.initialize()['initialized'])
        self.assertEqual(self.db.auth_sessions.count_documents({}),0)

    def test_retry_with_wrong_admin_password_does_not_reset_accounts(self):
        self.initialize();before=list(self.db.users.find())
        with self.assertRaises(AccessDenied):
            initialize(self.db,SITE,'antam_admin','different','antam_operator',OPERATOR,transaction_runner=lambda f:f(None))
        self.assertEqual(list(self.db.users.find()),before)

if __name__=='__main__':unittest.main()
