"""One-time trusted site/account bootstrap. Passwords are entered locally.

Schema credential cannot insert site/users; use a trusted administrative URI
only for this explicit command. Never save it to runtime configuration.
"""
import argparse,getpass,json,sys
from pathlib import Path
from urllib.parse import urlsplit
from uuid import uuid4
from bootstrap import select_config
select_config()
import config
from dotenv import dotenv_values,set_key
from health_records import HealthRecords,Actor,InvalidState,AccessDenied,identifier,text
from health_auth import HealthAuth,login_key,password_hash,verify_password
from measurement_service import MeasurementService
from storage import MongoStore

ROOT=Path(__file__).resolve().parent
STATE=ROOT.parent/'iot_lab/data/antam-initialization.json'

def initialize(db,site_id,admin_login,admin_password,operator_login,operator_password,*,
               site_name='Điểm tiếp nhận An Tâm',device_id='esp32-01',transaction_runner=None):
    if db.name!='antam_home':raise InvalidState('unexpected_database')
    identifier(site_id,'site');site_name=text(site_name,'site_name',120)
    admin_login=login_key(admin_login);operator_login=login_key(operator_login)
    if admin_login==operator_login:raise InvalidState('distinct_logins_required')
    password_hash(admin_password);password_hash(operator_password) # Validate before writes.
    if not {'sites','users','devices','device_leases','assessment_audit','auth_sessions','auth_attempts'}<=set(db.list_collection_names()):
        raise InvalidState('schema_required')
    records=HealthRecords(db,transaction_runner=transaction_runner)
    def operation(session):
        # Reuse public auth/service methods inside the same outer transaction.
        inner=HealthRecords(db,transaction_runner=lambda f:f(session))
        site=db.sites.find_one({'_id':site_id},session=session)
        if not site:
            db.sites.insert_one({'_id':site_id,'schema_version':1,'code':'ANTAM-MAIN',
                'display_name':site_name,'enabled':True,'auth_initialized':False,
                'created_at':inner.now(),'updated_at':inner.now()},session=session)
        elif site.get('schema_version')!=1 or not site.get('enabled'):
            raise InvalidState('site_not_available')
        auth=HealthAuth(inner,site_id)
        if not (site or {}).get('auth_initialized'):
            admin_id=auth.bootstrap_admin(admin_login,admin_password)
        else:
            admin=db.users.find_one({'login':admin_login},session=session)
            if not (admin and admin.get('enabled') and admin.get('login_enabled') and
                    {'site_id':site_id,'role':'admin'} in admin.get('memberships',[]) and
                    verify_password(admin_password,admin.get('password_hash',''))):
                raise AccessDenied('existing_admin_does_not_match')
            admin_id=admin['_id']
        # This trusted provisioning process already has administrative DB access.
        # Read and validate the new admin within this transaction. Normal login
        # reads outside it, so it cannot see an account that is not committed yet.
        actor=Actor(admin_id,site_id)
        inner._role(actor,session,admin=True)
        operator=db.users.find_one({'login':operator_login},session=session)
        if operator:
            if not (operator.get('enabled') and operator.get('login_enabled') and
                    {'site_id':site_id,'role':'operator'} in operator.get('memberships',[]) and
                    verify_password(operator_password,operator.get('password_hash',''))):
                raise AccessDenied('existing_operator_does_not_match')
        else:auth.create_user(actor,operator_login,operator_password,'operator')
        MeasurementService(inner).register_device(actor,device_id)
        return {'database':db.name,'site_id':site_id,'admin_login':admin_login,
                'operator_login':operator_login,'device_id':device_id,'initialized':True}
    return records._write(operation)

def ask_password(label):
    value=getpass.getpass(label+' (tự chọn, không để trống): ')
    confirm=getpass.getpass('Nhập lại: ')
    if value!=confirm:raise InvalidState('password_confirmation_mismatch')
    password_hash(value)
    return value

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--apply',action='store_true')
    parser.add_argument('--use-legacy-admin',action='store_true',help='Use legacy MONGO_URI once, in memory only, for trusted initialization.')
    parser.add_argument('--admin-login',default='antam_admin');parser.add_argument('--operator-login',default='antam_operator')
    args=parser.parse_args()
    if not args.apply:raise SystemExit('Explicit --apply required. No changes made.')
    if config.MONGO_DB!='antam_home' or config.MEASUREMENT_CONTROL_ENABLED or config.HEALTH_LIFECYCLE_ENABLED:
        raise InvalidState('expected_database_and_disabled_control_required')
    state=json.loads(STATE.read_text(encoding='utf-8')) if STATE.exists() else {'database':'antam_home','site_id':'site_'+uuid4().hex}
    if state.get('database')!='antam_home':raise InvalidState('unexpected_saved_database')
    site_id=config.HEALTH_SITE_ID or state['site_id']
    uri=(dotenv_values(ROOT.parent/'iot_lab/.env',interpolate=False).get('MONGO_URI','') if args.use_legacy_admin
         else getpass.getpass('URI tài khoản quản trị khởi tạo (không lưu lại): '))
    expected=urlsplit(config.MONGO_SCHEMA_URI).hostname
    if not uri or not expected or urlsplit(uri).hostname!=expected:raise InvalidState('admin_cluster_mismatch')
    print('Khởi tạo riêng database antam_home. Không sửa dữ liệu công cụ cũ hoặc bật điều khiển đo.')
    print('Mật khẩu sau đây dùng đăng nhập website, KHÁC mật khẩu Atlas/database user.')
    admin_password=ask_password('Mật khẩu '+args.admin_login)
    operator_password=ask_password('Mật khẩu '+args.operator_login)
    store=MongoStore(uri=uri,database='antam_home')
    try:
        store.ping()
        report=initialize(store.db,site_id,args.admin_login,admin_password,args.operator_login,operator_password)
        set_key(str(config.CONFIG_FILE),'HEALTH_SITE_ID',site_id,quote_mode='always')
        state.update(report);state['accounts_created']=True
        STATE.write_text(json.dumps(state,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
        print(json.dumps(report,ensure_ascii=False))
        print('Đã lưu HEALTH_SITE_ID. Khởi động lại website và đăng nhập bằng tài khoản vừa tạo.')
    finally:store.client.close()

if __name__=='__main__':
    try:main()
    except (KeyboardInterrupt,EOFError):print('Đã hủy; không lưu mật khẩu.');raise SystemExit(1)
    except Exception as exc:
        print(json.dumps({'initialization_failed':type(exc).__name__,'code':getattr(exc,'code',None)}))
        print('Kiểm tra URI quản trị, schema và tài khoản đã tồn tại. Không có mật khẩu nào được in hoặc lưu vào file.')
        raise SystemExit(1)
