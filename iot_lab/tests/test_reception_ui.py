"""UI-01 uses the actual API with isolated synthetic MongoDB, never production."""
import sys,unittest
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from streamlit.testing.v1 import AppTest
import reception_runtime as runtime
from health_auth import password_hash
from health_records import AccessDenied
from pymongo.errors import AutoReconnect
from datetime import datetime,timedelta,timezone

PASSWORD='UI01-synthetic-password-only-2026'

class ProfileUITests(unittest.TestCase):
    def setUp(self):
        self.api,_=runtime.demo_session();self.now=datetime.now(timezone.utc)
        self.api.records.clock=lambda:self.now
        self.api.records.db.users.update_one({'login':'preview_operator'},{'$set':{'password_hash':password_hash(PASSWORD)}})
        self.ready=patch.object(runtime,'configuration_ready',return_value=True);self.ready.start();self.addCleanup(self.ready.stop)
        self.factory=patch.object(runtime,'configured_api',return_value=self.api);self.factory.start();self.addCleanup(self.factory.stop)
        self.app=AppTest.from_file(str(Path(__file__).resolve().parents[1]/'reception.py'),default_timeout=30).run()

    def button(self,label):return next(b for b in self.app.button if b.label==label)
    def widget(self,kind,key):return next(w for w in getattr(self.app,kind) if w.key==key)
    def check(self):self.assertFalse(self.app.exception,[e.message for e in self.app.exception])
    def login(self):
        self.widget('text_input','ui01_login_name').set_value('preview_operator')
        self.widget('text_input','ui01_login_password').set_value(PASSWORD)
        self.button('Đăng nhập').click().run();self.check()
        return self.app.session_state['ui01_token']
    def patients(self):return list(self.api.records.db.patients.find())
    def choose(self,pid):
        self.widget('button','ui01_choose_'+pid).click().run();self.check()

    def test_login_hides_profiles_until_authenticated_and_duplicate_names_separate(self):
        self.assertFalse(any('Nguyễn Minh An' in m.value for m in self.app.markdown))
        self.login()
        duplicates=[p for p in self.patients() if p['display_name']=='Nguyễn Minh An']
        self.assertEqual(len(duplicates),2);self.assertNotEqual(duplicates[0]['_id'],duplicates[1]['_id'])
        self.assertTrue(any('1985' in m.value for m in self.app.markdown))
        self.assertTrue(any('1998' in m.value for m in self.app.markdown))
        self.choose(duplicates[0]['_id']);self.assertEqual(self.app.session_state['ui01_selected'],duplicates[0]['_id'])

    def test_create_unknown_birth_requires_consent_and_saves_once(self):
        self.login();self.button('Tạo hồ sơ mới').click().run()
        self.widget('text_input','ui01_create_name').set_value('Hồ sơ giả UI01')
        self.button('Lưu hồ sơ').click().run();self.check()
        self.assertEqual(len(self.patients()),3);self.assertTrue(self.app.error)
        self.widget('checkbox','ui01_create_consent').check()
        self.button('Lưu hồ sơ').click().run();self.check()
        self.assertEqual(len(self.patients()),4)
        row=self.api.records.db.patients.find_one({'display_name':'Hồ sơ giả UI01'})
        self.assertIsNone(row['birth']);self.assertEqual(self.app.session_state['ui01_selected'],row['_id'])
        self.app.run();self.assertEqual(len(self.patients()),4)

    def test_create_year_and_edit_with_version(self):
        self.login();self.button('Tạo hồ sơ mới').click().run()
        self.widget('radio','ui01_create_birth_mode').set_value('Chỉ biết năm').run()
        self.widget('text_input','ui01_create_name').set_value('Người giả có năm sinh')
        self.widget('number_input','ui01_create_birth_year').set_value(1990)
        self.widget('checkbox','ui01_create_consent').check();self.button('Lưu hồ sơ').click().run();self.check()
        p=self.api.records.db.patients.find_one({'display_name':'Người giả có năm sinh'});self.assertEqual(p['birth']['value'],1990)
        self.widget('text_input','ui01_edit_'+p['_id']+'_name').set_value('Tên giả đã sửa')
        self.button('Lưu thay đổi').click().run();self.check()
        saved=self.api.records.db.patients.find_one({'_id':p['_id']})
        self.assertEqual(saved['version'],2);self.assertEqual(saved['display_name'],'Tên giả đã sửa')

    def test_confirmation_before_visit_and_switch_does_not_reassign_existing_visit(self):
        self.login();a,b=self.patients()[:2];self.choose(a['_id'])
        self.assertTrue(self.button('Tạo lượt tiếp nhận').disabled)
        self.widget('checkbox','ui01_confirm_'+a['_id']+'_1').check().run()
        self.widget('text_input','ui01_visit_reason_'+a['_id']).set_value('DEMO visit A')
        self.button('Tạo lượt tiếp nhận').click().run();self.check()
        visit_id=self.app.session_state['ui01_assessment_id']
        self.assertTrue(self.button('Tạo lượt tiếp nhận').disabled)
        self.choose(b['_id']);self.assertNotIn('ui01_assessment_id',self.app.session_state)
        self.assertEqual(self.api.records.db.assessments.find_one({'_id':visit_id})['patient_id'],a['_id'])
        self.assertTrue(self.button('Tạo lượt tiếp nhận').disabled)

    def test_stale_edit_does_not_overwrite_external_change(self):
        token=self.login();p=self.patients()[0];self.choose(p['_id'])
        self.api.call(token,'patients.update',patient_id=p['_id'],expected_version=1,display_name='Thay đổi từ nơi khác')
        self.widget('text_input','ui01_edit_'+p['_id']+'_name').set_value('Bản sửa đã cũ')
        self.button('Lưu thay đổi').click().run();self.check()
        self.assertEqual(self.api.records.db.patients.find_one({'_id':p['_id']})['display_name'],'Thay đổi từ nơi khác')
        self.assertTrue(self.button('Lưu thay đổi').disabled)
        self.button('Tải lại thông tin').click().run();self.check()
        self.assertFalse(self.button('Lưu thay đổi').disabled)

    def test_logout_clears_private_widgets_and_revokes_bearer(self):
        token=self.login();p=self.patients()[0];self.choose(p['_id'])
        self.widget('text_input','ui01_edit_'+p['_id']+'_name').set_value('Private draft')
        self.button('Đăng xuất').click().run();self.check()
        self.assertNotIn('ui01_token',self.app.session_state);self.assertNotIn('ui01_selected',self.app.session_state)
        self.assertNotIn('ui01_edit_'+p['_id']+'_name',self.app.session_state)
        self.assertFalse(any('Private draft' in w.value for w in self.app.text_input))
        with self.assertRaises(AccessDenied):self.api.call(token,'patients.list')

    def test_idle_expiry_clears_selected_profile_before_render(self):
        self.login();p=self.patients()[0];self.choose(p['_id'])
        self.now+=timedelta(minutes=16);self.app.run();self.check()
        self.assertNotIn('ui01_token',self.app.session_state);self.assertNotIn('ui01_selected',self.app.session_state)
        self.assertTrue(any(b.label=='Đăng nhập' for b in self.app.button))

    def test_injected_profile_id_cannot_expose_other_site(self):
        self.login();foreign='pat_'+'f'*32
        self.api.records.db.patients.insert_one({'_id':foreign,'site_id':'site_'+'b'*32,'display_name':'FOREIGN SECRET','status':'active','schema_version':1})
        self.app.session_state['ui01_selected']=foreign;self.app.run();self.check()
        self.assertNotIn('ui01_selected',self.app.session_state)
        self.assertFalse(any('FOREIGN SECRET' in m.value for m in self.app.markdown))

    def test_search_by_exact_name_and_id(self):
        self.login();p=self.patients()[0]
        self.widget('text_input','ui01_search_input').set_value('Nguyễn Minh An');self.button('Tìm kiếm').click().run();self.check()
        self.assertEqual(sum(b.label=='Chọn' for b in self.app.button),2)
        self.widget('text_input','ui01_search_input').set_value(p['_id']);self.button('Tìm kiếm').click().run();self.check()
        self.assertEqual(sum(b.label=='Chọn' for b in self.app.button),1)

    def test_failed_save_keeps_intent_and_does_not_report_success(self):
        self.login();self.button('Tạo hồ sơ mới').click().run()
        self.widget('text_input','ui01_create_name').set_value('DEMO interrupted save')
        self.widget('checkbox','ui01_create_consent').check()
        operation=self.app.session_state['ui01_create_operation']
        with patch.object(self.api.records,'create_patient',side_effect=AutoReconnect('synthetic')):
            # Allowlist holds the bound method; patch that route for this simulated outage.
            with patch.dict(self.api._routes,{'patients.create':lambda *a,**k:(_ for _ in ()).throw(AutoReconnect('synthetic'))}):
                self.button('Lưu hồ sơ').click().run();self.check()
        self.assertEqual(len(self.patients()),3);self.assertFalse(self.app.success)
        self.assertTrue(self.app.error)
        self.assertEqual(self.app.session_state['ui01_create_operation'],operation)
        self.button('Lưu hồ sơ').click().run();self.check()
        self.assertEqual(len(self.patients()),4)

class ReceptionTests(unittest.TestCase):
    def test_demo_preview_opens_without_configured_database(self):
        with patch.object(runtime,'configuration_ready',return_value=False):
            app=AppTest.from_file(str(Path(__file__).resolve().parents[1]/'reception.py'),default_timeout=30).run()
            self.assertFalse(app.exception,[e.message for e in app.exception])
            self.assertTrue(next(b for b in app.button if b.label=='Đăng nhập').disabled)
            next(b for b in app.button if b.label=='Xem bản minh họa').click().run()
            self.assertFalse(app.exception,[e.message for e in app.exception])
            self.assertTrue(any('MINH HỌA' in w.value for w in app.warning))
            self.assertEqual(sum(b.label=='Chọn' for b in app.button),3)

if __name__=='__main__':unittest.main()
