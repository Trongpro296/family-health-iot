"""An Tâm local website. Same-origin HTTP boundary over the existing HealthAPI.

Bind loopback only. No raw/collector credential fallback, public hosting or
direct browser MQTT publishing. Synthetic preview databases and simulated demo
devices are isolated per browser session and never touch production data.
"""
import argparse,json,secrets,sys,threading,time,socket
from datetime import datetime,timedelta,timezone
from http.cookies import SimpleCookie
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit,parse_qs,unquote

ROOT=Path(__file__).resolve().parent
from bootstrap import select_config
select_config()
import config
from health_api import HealthAPI
from health_records import HealthRecords,AccessDenied,RecordNotFound,RecordConflict,InvalidState,InvalidRecord,age_group
from health_auth import HealthAuth
from health_questionnaire import evaluate_intake
from measurement_service import DeviceBusy,DeviceNotReady
from security_roles import role_store
from demo_device import DemoDeviceSimulator,DEMO_DEVICE_ID
from pymongo.errors import PyMongoError
from static_frontend import StaticFrontend,BuildError,freeze_release
from setup_telegram import TelegramSetupError
from telegram_web import TelegramWeb,DemoTelegramWeb

LOCAL=timezone(timedelta(hours=7))


def preview_api():
    import mongomock
    db=mongomock.MongoClient(tz_aware=True).antam_preview
    site='site_'+'a'*32
    records=HealthRecords(db,transaction_runner=lambda f:f(None));records.setup()
    db.sites.insert_one({'_id':site,'schema_version':1,'enabled':True,'code':'PREVIEW',
        'display_name':'Điểm tiếp nhận minh họa'})
    auth=HealthAuth(records,site);auth.setup();password=secrets.token_urlsafe(32)
    auth.bootstrap_admin('preview_admin',password)
    admin_tok=auth.login('preview_admin',password);admin=auth.resolve(admin_tok)
    auth.create_user(admin,'nguoi_van_hanh',password,'operator')
    api=HealthAPI(db,site,transaction_runner=lambda f:f(None))
    api.measurements.setup();api.results.statuses.setup();api.results.setup();api.governance.setup()
    api.measurements.register_device(admin,DEMO_DEVICE_ID)
    token=api.login('nguoi_van_hanh',password)
    operator=api.auth.resolve(token)
    created=[]
    for name,birth in [('Nguyễn Minh An',{'precision':'year','value':1985}),
                       ('Nguyễn Minh An',{'precision':'year','value':1998}),('Trần Ngọc Mai',None)]:
        created.append(api.call(token,'patients.create',display_name=name,birth=birth,consent_granted=True,is_demo=True))
    sim=DemoDeviceSimulator(api,operator,admin,created[2]['_id'])
    return api,token,sim


def assessment_evaluation(api,token,visit):
    patient=api.call(token,'patients.get',patient_id=visit['patient_id'])
    today=api.records.now().astimezone(LOCAL).date()
    age=age_group(patient.get('birth'),today)
    return evaluate_intake(visit['questionnaire_version'],visit.get('answers',{}),
        age_group_value=age,onset=visit.get('onset'),review_mode=visit.get('review_mode','record_only'))


class Portal:
    def __init__(self,*,cookie_name='antam_sid',demo_only=False):
        if not isinstance(cookie_name,str) or not cookie_name or not all(c.isalnum() or c=='_' for c in cookie_name):
            raise ValueError('invalid_cookie_name')
        self.cookie_name=cookie_name;self.demo_only=bool(demo_only)
        self.sessions={};self.lock=threading.Lock();self.attempts=[];self._api=None;self._telegram=None

    def telegram(self,row):
        with self.lock:
            if row['demo']:
                if 'telegram' not in row:row['telegram']=DemoTelegramWeb()
                return row['telegram']
            if self._telegram is None:
                self._telegram=TelegramWeb(token=config.TELEGRAM_BOT_TOKEN,bot_id=config.TELEGRAM_BOT_ID,
                    username=config.TELEGRAM_BOT_USERNAME)
            return self._telegram

    @property
    def ready(self):return False if self.demo_only else bool(config.MONGO_APP_URI and config.HEALTH_SITE_ID)

    def production_api(self):
        if self.demo_only or not self.ready:raise InvalidState('not_configured')
        with self.lock:
            if self._api is None:
                store=role_store('app')
                self._api=HealthAPI(store.db,config.HEALTH_SITE_ID)
            return self._api

    def open(self,api,token,demo,sim=None):
        now=time.monotonic()
        with self.lock:
            for key,row in list(self.sessions.items()):
                if now-row['created']>8*3600:self.sessions.pop(key,None)
            if len(self.sessions)>=128:raise InvalidState('capacity')
            sid=secrets.token_urlsafe(32)
            self.sessions[sid]={'api':api,'token':token,'demo':demo,'sim':sim,
                                'csrf':secrets.token_urlsafe(32),'created':now}
        return sid,self.sessions[sid]

    def throttle(self):
        now=time.monotonic()
        with self.lock:
            self.attempts=[t for t in self.attempts if now-t<60]
            if len(self.attempts)>=12:raise InvalidState('try_later')
            self.attempts.append(now)


def json_default(value):
    if isinstance(value,datetime):return value.isoformat()
    raise TypeError(type(value).__name__)


class Handler(BaseHTTPRequestHandler):
    server_version='AnTam/1'
    def log_message(self,*args):pass # No identifiers, health content or credentials in access logs.

    def respond(self,status,body,*,cookie=None,content_type='application/json; charset=utf-8',cache_control='no-store',etag=None):
        data=body if isinstance(body,bytes) else json.dumps(body,ensure_ascii=False,default=json_default).encode()
        self.send_response(status)
        self.send_header('Server-Timing','app;dur=%.1f'%((time.perf_counter()-getattr(self,'request_started',time.perf_counter()))*1000))
        self.send_header('Content-Type',content_type);self.send_header('Content-Length',str(len(data)))
        self.send_header('Cache-Control',cache_control);self.send_header('X-Content-Type-Options','nosniff')
        if etag:self.send_header('ETag',etag)
        self.send_header('Referrer-Policy','no-referrer')
        self.send_header('Content-Security-Policy',"default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self' data:; connect-src 'self'; frame-ancestors 'none'; base-uri 'none'; form-action 'self'")
        if cookie:self.send_header('Set-Cookie',cookie)
        try:
            self.end_headers();self.wfile.write(data)
        except (BrokenPipeError,ConnectionResetError,ConnectionAbortedError):
            # Navigation/logout can cancel an in-flight response. Do not try
            # writing a second 500 response to a socket that is already gone.
            self.close_connection=True

    def cookie(self,sid):
        name=getattr(self.server.portal,'cookie_name','antam_sid')
        return name+'='+sid+'; HttpOnly; SameSite=Strict; Path=/api; Max-Age='+('28800' if sid else '0')

    def context(self,*,validate=True):
        name=getattr(self.server.portal,'cookie_name','antam_sid')
        cookies=SimpleCookie();cookies.load(self.headers.get('Cookie',''))
        sid=cookies[name].value if name in cookies else ''
        with self.server.portal.lock:row=self.server.portal.sessions.get(sid)
        if not row:raise AccessDenied('no_session')
        try:
            if validate:row['api'].peek(row['token'])
        except AccessDenied:
            with self.server.portal.lock:self.server.portal.sessions.pop(sid,None)
            raise
        return sid,row

    def handle_request(self,method):
        self.request_started=time.perf_counter()
        port=self.server.server_address[1]
        allowed={f'127.0.0.1:{port}',f'localhost:{port}'}
        host=self.headers.get('Host','')
        if host not in allowed:return self.respond(403,{'error':'Địa chỉ truy cập chưa hợp lệ.'})
        origin=self.headers.get('Origin')
        if origin and origin!='http://'+host:return self.respond(403,{'error':'Yêu cầu khác nguồn bị từ chối.'})
        if method!='GET' and origin!='http://'+host:
            return self.respond(403,{'error':'Cần gửi yêu cầu từ website này.'})
        try:self.route(method)
        except AccessDenied:self.respond(401,{'error':'Phiên hết hạn hoặc tài khoản chưa hợp lệ.'},cookie=self.cookie(''))
        except RecordNotFound:self.respond(404,{'error':'Không tìm thấy dữ liệu trong phạm vi được phép.'})
        except DeviceBusy as exc:
            message={'assessment_busy':'Lượt đánh giá này đang có yêu cầu đo chờ xử lý. Hãy hoàn tất hoặc hủy yêu cầu cũ trước.',
                'device_busy':'Thiết bị đang bận phục vụ một lượt đo khác. Chờ lượt hiện tại hoàn tất rồi thử lại.'}.get(
                str(exc),'Thiết bị đang bận phục vụ lượt khác.')
            self.respond(409,{'error':message,'code':str(exc)})
        except DeviceNotReady as exc:
            message={'fresh_home_device_required':'Thiết bị chưa có tín hiệu kiểm tra mới trong 15 giây hoặc chưa đồng bộ giờ HOME. Bấm Kiểm tra thiết bị trước khi đo.',
                'device_not_provisioned':'Thiết bị chưa được khởi tạo khóa vận hành.',
                'fence_exhausted':'Bộ đếm phiên thiết bị cần được đặt lại bởi quản trị viên.'}.get(
                str(exc),'Thiết bị chưa sẵn sàng để bắt đầu đo.')
            self.respond(409,{'error':message,'code':str(exc)})
        except RecordConflict as exc:
            message={'patient_version_conflict':'Thông tin hồ sơ đã thay đổi. Vui lòng đối chiếu lại trước khi tạo lượt.',
                'operation_intent_conflict':'Thao tác đã gửi trước đó với nội dung khác. Tải lại để kiểm tra.',
                'operation_conflict':'Yêu cầu đo này đã được gửi với lựa chọn khác. Tải lại để kiểm tra.'}.get(
                str(exc),'Dữ liệu đã thay đổi hoặc thao tác đã được gửi. Tải lại để đối chiếu.')
            self.respond(409,{'error':message,'code':str(exc)})
        except InvalidState as exc:
            message={'not_configured':'Chưa cấu hình tài khoản vận hành thật. Có thể mở bản minh họa.',
                'try_later':'Có nhiều lần thử. Vui lòng chờ một phút rồi thử lại.',
                'assessment_not_draft':'Lượt đánh giá đã xác nhận hoặc đã đóng, không thể chỉnh sửa nháp.',
                'assessment_not_available':'Lượt đánh giá này chưa sẵn sàng hoặc đã hoàn tất; tạo lượt mới nếu cần đo lại.',
                'assessment_not_cancellable':'Không thể hủy lượt đánh giá ở trạng thái hiện tại.',
                'active_request_must_cancel_first':'Đang có yêu cầu đo hoạt động. Hãy hủy yêu cầu đo trước khi hủy lượt đánh giá.',
                'patient_not_available':'Hồ sơ chưa đồng ý lưu hoặc đã ngừng sử dụng.'}.get(
                str(exc),'Chưa thể thực hiện ở trạng thái hiện tại.')
            self.respond(409,{'error':message,'code':str(exc)})
        except InvalidRecord as exc:
            message={'questionnaire_incomplete':'Vui lòng hoàn thành các câu hỏi bắt buộc (có thể chọn Chưa rõ) trước khi xác nhận.',
                'invalid_onset':'Thời điểm bắt đầu triệu chứng chưa hợp lệ.',
                'consent_required':'Cần có sự đồng ý lưu hồ sơ trước khi tiếp tục.'}.get(
                str(exc),'Thông tin chưa hợp lệ. Kiểm tra lại dữ liệu đã nhập.')
            self.respond(400,{'error':message,'code':str(exc)})
        except (ValueError,TypeError,KeyError):self.respond(400,{'error':'Thông tin chưa hợp lệ. Kiểm tra tên, ngày sinh, triệu chứng và sự đồng ý.'})
        except TelegramSetupError as exc:self.respond(409,{'error':str(exc),'code':'telegram_unavailable'})
        except PyMongoError:self.respond(503,{'error':'Chưa thể xác nhận dữ liệu. Kiểm tra kết nối rồi thử lại cùng thao tác.'})
        except Exception:self.respond(500,{'error':'Dịch vụ chưa sẵn sàng. Vui lòng thử lại.'})

    def route(self,method):
        url=urlsplit(self.path);path=unquote(url.path);query=parse_qs(url.query)
        portal=self.server.portal
        if not path.startswith('/api/'):
            if method!='GET':return self.respond(405,{'error':'Phương thức chưa được hỗ trợ.'})
            static=self.server.frontend.get(url.path)
            if static is None:return self.respond(404,{'error':'Trang không tồn tại.'})
            if self.headers.get('If-None-Match')==static.etag:
                return self.respond(304,b'',content_type=static.content_type,cache_control=static.cache_control,etag=static.etag)
            return self.respond(200,static.body,content_type=static.content_type,cache_control=static.cache_control,etag=static.etag)
        data={}
        if method!='GET':
            length=int(self.headers.get('Content-Length','0'))
            if not 0<length<=32768:raise ValueError('body_size')
            if self.headers.get_content_type()!='application/json':raise ValueError('json_required')
            data=json.loads(self.rfile.read(length))
            if not isinstance(data,dict):raise ValueError('object_required')
        if method=='GET' and path=='/api/bootstrap':
            control=False if portal.demo_only else config.MEASUREMENT_CONTROL_ENABLED
            return self.respond(200,{'login_ready':portal.ready,'name':'An Tâm','control_enabled':control,
                'frontend':self.server.frontend.mode,'build_id':self.server.frontend.build_id})
        if method=='POST' and path in ('/api/login','/api/demo'):
            portal.throttle()
            sim=None
            if path=='/api/demo':api,token,sim=preview_api()
            else:
                api=portal.production_api();token=api.login(data.get('login'),data.get('password'))
            try:
                old,context=self.context();context['api'].logout(context['token'])
                with portal.lock:portal.sessions.pop(old,None)
            except AccessDenied:pass
            sid,row=portal.open(api,token,path=='/api/demo',sim=sim)
            return self.respond(200,{'context':api.call(token,'session.get'),'demo':row['demo'],
                'control_enabled':True if row['demo'] else config.MEASUREMENT_CONTROL_ENABLED,'csrf':row['csrf']},cookie=self.cookie(sid))
        # HealthAPI.call validates these requests; session.get uses auth.peek.
        # Keep validation here for logout/demo routes that do not use that API.
        delegated=path.startswith(('/api/patients','/api/visits','/api/devices','/api/measurements','/api/results','/api/family')) or path in ('/api/session','/api/questionnaire','/api/connection')
        sid,row=self.context(validate=not delegated);api=row['api'];token=row['token']
        if method!='GET' and not secrets.compare_digest(self.headers.get('X-CSRF-Token',''),row['csrf']):
            return self.respond(403,{'error':'Phiên thao tác chưa hợp lệ. Tải lại trang.'})
        if path=='/api/session' and method=='GET':
            actor=api.auth.peek(token)
            return self.respond(200,{'context':api._session_info(actor),'demo':row['demo'],
                'control_enabled':True if row['demo'] else config.MEASUREMENT_CONTROL_ENABLED,'csrf':row['csrf']})
        if path=='/api/connection' and method=='GET':
            actor=api.auth.peek(token)
            if row['demo']:
                status={'website':'online','collector':'online','mqtt':'online','demo':True}
            else:
                from connection_health import read_connection_health
                status={**read_connection_health(actor.site_id),'demo':False}
            return self.respond(200,{'connection':status})
        if path=='/api/logout' and method=='POST':
            api.logout(token)
            with portal.lock:portal.sessions.pop(sid,None)
            return self.respond(200,{'ok':True},cookie=self.cookie(''))
        if path=='/api/questionnaire' and method=='GET':
            version=query.get('version',['respiratory-intake-draft-v1'])[0]
            return self.respond(200,{'questionnaire':api.call(token,'questionnaire.get',version=version)})
        if path=='/api/family' and method=='GET':
            return self.respond(200,api.call(token,'family.overview'))
        if path.startswith('/api/family/'):
            parts=path.strip('/').split('/')
            if len(parts)==4:
                pid,action=parts[2:]
                if action in ('telegram','telegram-link','telegram-unlink','telegram-test','telegram-demo-confirm'):
                    if (action=='telegram' and method!='GET') or (action!='telegram' and method!='POST'):
                        return self.respond(405,{'error':'Phương thức chưa hợp lệ.'})
                    actor=api.auth.peek(token) if method=='GET' else api.auth.resolve(token)
                    patient=api.records.get_patient(actor,pid)
                    # Validate scope and consent before loading any local Telegram state.
                    from telegram_web import guard_patient
                    guard_patient(patient)
                    service=portal.telegram(row)
                    if action=='telegram':result=service.status(patient)
                    elif action=='telegram-link':result=service.create(patient)
                    elif action=='telegram-demo-confirm':
                        if not row['demo']:return self.respond(403,{'error':'Chỉ có trong minh họa.'})
                        result=service.confirm(patient)
                    else:
                        if data.get('confirmed_patient_id')!=pid:raise InvalidRecord('patient_confirmation_mismatch')
                        if action=='telegram-unlink':result=service.unlink(patient,data.get('connection_version'))
                        else:result=service.test(patient,data.get('connection_version'))
                    return self.respond(200,{'telegram':result})
                if action=='history' and method=='GET':return self.respond(200,api.call(token,'family.history',patient_id=pid))
                if action=='preferences' and method=='POST':return self.respond(200,{'patient':api.call(token,'family.preferences',patient_id=pid,expected_version=data.get('expected_version'),reminder=data.get('reminder'))})
                if action=='reminder-action' and method=='POST':return self.respond(200,{'patient':api.call(token,'family.reminder_action',patient_id=pid,action=data.get('action'))})
                if action=='export' and method=='POST':return self.respond(200,{'export':api.call(token,'family.export',patient_id=pid,confirmed_patient_id=data.get('confirmed_patient_id'))})
                if action=='privacy-request' and method=='POST':return self.respond(200,{'patient':api.call(token,'family.privacy_request',patient_id=pid,expected_version=data.get('expected_version'))})
                if action=='approve-deletion' and method=='POST':
                    if data.get('confirmed_patient_id')!=pid:raise InvalidRecord('patient_confirmation_mismatch')
                    p=api.call(token,'patients.get',patient_id=pid)
                    if p.get('family_privacy_request',{}).get('state')!='requested':raise InvalidState('privacy_request_required')
                    active=api.records.db.measurement_requests.find_one({'site_id':p['site_id'],'patient_id':pid,'finalized':{'$ne':True}})
                    if active:raise InvalidState('active_request_must_finish_first')
                    job=api.call(token,'patients.delete',patient_id=pid,expected_version=data.get('expected_version'),reason='privacy_request')
                    return self.respond(200,{'job_id':job,'state':'pending','lifecycle_enabled':bool(config.HEALTH_LIFECYCLE_ENABLED)})
        if path.startswith('/api/deletions/') and method=='GET':
            return self.respond(200,{'job':api.call(token,'deletions.get',job_id=path.rsplit('/',1)[-1]),'lifecycle_enabled':bool(config.HEALTH_LIFECYCLE_ENABLED)})
        if path.startswith('/api/visits/') and path.endswith('/journal') and method=='POST':
            vid=path.strip('/').split('/')[2]
            return self.respond(200,{'visit':api.call(token,'family.journal',assessment_id=vid,expected_version=data.get('expected_version'),entry=data.get('entry'))})
        if path=='/api/patients' and method=='GET':
            name=query.get('query',[''])[0].strip()
            if name.startswith('pat_'):
                try:patients=[api.call(token,'patients.get',patient_id=name)]
                except RecordNotFound:patients=[]
            else:patients=api.call(token,'patients.list',name=name or None,include_archived=False,limit=50)
            return self.respond(200,{'patients':patients})
        if path=='/api/patients' and method=='POST':
            from health_records import identifier
            identifier(data.get('operation_id'),'op')
            patient=api.call(token,'patients.create',display_name=data.get('display_name'),birth=data.get('birth'),
                consent_granted=data.get('consent_granted'),is_demo=row['demo'],operation_id=data.get('operation_id'))
            return self.respond(200,{'patient':patient})
        if path.startswith('/api/patients/'):
            pid=path.rsplit('/',1)[-1]
            if method=='GET':return self.respond(200,{'patient':api.call(token,'patients.get',patient_id=pid)})
            if method=='PATCH':
                patient=api.call(token,'patients.update',patient_id=pid,expected_version=data.get('expected_version'),
                    display_name=data.get('display_name'),birth=data.get('birth'),consent_granted=data.get('consent_granted'))
                return self.respond(200,{'patient':patient})
        if path=='/api/visits' and method=='GET':
            return self.respond(200,{'visits':api.call(token,'assessments.list',patient_id=query.get('patient_id',[''])[0])})
        if path=='/api/visits/routine' and method=='POST':
            from health_records import identifier
            import hashlib
            operation=identifier(data.get('operation_id'),'op')
            if data.get('confirmed') is not True or type(data.get('expected_patient_version')) is not int:raise InvalidRecord('confirmation_required')
            visit=api.call(token,'assessments.create',patient_id=data.get('patient_id'),expected_patient_version=data['expected_patient_version'],
                reason=data.get('reason','Đo định kỳ'),questionnaire_version='family-routine-v1',answers=data.get('answers',{}),
                notes=data.get('notes',''),strict_questionnaire=True,operation_id=operation)
            if visit['status']=='draft':
                submit_op='op_'+hashlib.sha256((operation+'|routine-submit').encode()).hexdigest()[:32]
                try:visit=api.call(token,'assessments.submit',assessment_id=visit['_id'],expected_version=1,strict_questionnaire=True,operation_id=submit_op)
                except (RecordConflict,InvalidState):
                    visit=api.call(token,'assessments.get',assessment_id=visit['_id'])
                    if visit['status']=='draft':raise
            return self.respond(200,{'visit':visit,'evaluation':assessment_evaluation(api,token,visit)})
        if path=='/api/visits' and method=='POST':
            if data.get('confirmed') is not True:raise ValueError('confirmation_required')
            from health_records import identifier
            identifier(data.get('operation_id'),'op')
            if type(data.get('expected_patient_version')) is not int:raise ValueError('version_required')
            kwargs={'patient_id':data.get('patient_id'),'reason':data.get('reason'),
                'operation_id':data.get('operation_id'),'expected_patient_version':data.get('expected_patient_version'),
                'strict_questionnaire':True}
            if 'onset' in data:kwargs['onset']=data['onset']
            if 'notes' in data:kwargs['notes']=data['notes']
            if 'answers' in data:kwargs['answers']=data['answers']
            if 'questionnaire_version' in data:kwargs['questionnaire_version']=data['questionnaire_version']
            visit=api.call(token,'assessments.create',**kwargs)
            return self.respond(200,{'visit':visit,'evaluation':assessment_evaluation(api,token,visit)})
        if path.startswith('/api/visits/'):
            parts=path.strip('/').split('/')
            if len(parts)==3 and parts[0]=='api' and parts[1]=='visits':
                vid=parts[2]
                if method=='GET':
                    visit=api.call(token,'assessments.get',assessment_id=vid)
                    return self.respond(200,{'visit':visit,'evaluation':assessment_evaluation(api,token,visit)})
                if method=='PATCH':
                    kwargs={'assessment_id':vid,'expected_version':data.get('expected_version'),'strict_questionnaire':True}
                    if data.get('operation_id') is not None:
                        from health_records import identifier
                        identifier(data.get('operation_id'),'op')
                        kwargs['operation_id']=data['operation_id']
                    for field in ('reason','onset','notes','answers'):
                        if field in data:kwargs[field]=data[field]
                    visit=api.call(token,'assessments.update',**kwargs)
                    return self.respond(200,{'visit':visit,'evaluation':assessment_evaluation(api,token,visit)})
            if len(parts)==4 and parts[0]=='api' and parts[1]=='visits' and parts[3] in ('submit','cancel') and method=='POST':
                vid=parts[2]
                if parts[3]=='submit':
                    kwargs={'assessment_id':vid,'expected_version':data.get('expected_version'),'strict_questionnaire':True}
                    if data.get('operation_id') is not None:
                        from health_records import identifier
                        identifier(data.get('operation_id'),'op')
                        kwargs['operation_id']=data['operation_id']
                    visit=api.call(token,'assessments.submit',**kwargs)
                else:
                    visit=api.call(token,'assessments.cancel',assessment_id=vid,expected_version=data.get('expected_version'))
                return self.respond(200,{'visit':visit,'evaluation':assessment_evaluation(api,token,visit)})
        if path=='/api/devices' and method=='GET':
            aid=query.get('assessment_id',[None])[0]
            devices=api.call(token,'devices.list',assessment_id=aid or None)
            return self.respond(200,{'devices':devices,'control_enabled':True if row['demo'] else config.MEASUREMENT_CONTROL_ENABLED})
        if path.startswith('/api/devices/'):
            parts=path.strip('/').split('/')
            if len(parts)==4 and parts[0]=='api' and parts[1]=='devices' and parts[3]=='probe' and method=='POST':
                job=api.call(token,'devices.probe',device=parts[2])
                return self.respond(200,{'query':{'command_id':job['_id'],'state':job['state'],'not_after':job['not_after']}})
        if path=='/api/measurements' and method=='GET':
            aid=query.get('assessment_id',[''])[0]
            return self.respond(200,{'requests':api.call(token,'measurements.list',assessment_id=aid)})
        if path=='/api/measurements' and method=='POST':
            from health_records import identifier
            identifier(data.get('operation_id'),'op')
            req=api.call(token,'measurements.create',assessment_id=data.get('assessment_id'),
                device=data.get('device_id'),operation_id=data.get('operation_id'))
            safe={k:v for k,v in req.items() if k not in ('lease_token','cancel_outbox')}
            return self.respond(200,{'request':safe})
        if path.startswith('/api/measurements/'):
            parts=path.strip('/').split('/')
            if len(parts)==3 and parts[0]=='api' and parts[1]=='measurements' and method=='GET':
                req=api.call(token,'measurements.get',request_id=parts[2])
                return self.respond(200,{'request':{k:v for k,v in req.items() if k not in ('lease_token','cancel_outbox')}})
            if len(parts)==4 and parts[0]=='api' and parts[1]=='measurements' and parts[3]=='cancel' and method=='POST':
                req=api.call(token,'measurements.cancel',request_id=parts[2])
                return self.respond(200,{'request':{k:v for k,v in req.items() if k not in ('lease_token','cancel_outbox')}})
        if path=='/api/results' and method=='GET':
            return self.respond(200,{'results':api.call(token,'results.list',assessment_id=query.get('assessment_id',[''])[0])})
        if path.startswith('/api/results/') and method=='GET':
            parts=path.strip('/').split('/')
            if len(parts)==4 and parts[3]=='waveform':
                return self.respond(200,{'waveform':api.call(token,'results.waveform',result_id=parts[2])})
        if path=='/api/demo/device/simulate' and method=='POST':
            if not row['demo'] or row['sim'] is None:
                return self.respond(403,{'error':'Chỉ hỗ trợ mô phỏng thiết bị trong phiên minh họa.'})
            out=row['sim'].run(data.get('action'),request_id=data.get('request_id'),mode=data.get('mode','good'))
            return self.respond(200,out)
        return self.respond(404,{'error':'Chức năng chưa được hỗ trợ.'})

    def do_GET(self):self.handle_request('GET')
    def do_POST(self):self.handle_request('POST')
    def do_PATCH(self):self.handle_request('PATCH')


class PortalHTTPServer(ThreadingHTTPServer):
    # Windows SO_REUSEADDR permits a second listener and ambiguous routing.
    allow_reuse_address = False

    def server_bind(self):
        if hasattr(socket, 'SO_EXCLUSIVEADDRUSE'):
            self.socket.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
        super().server_bind()


def create_server(port=8600,portal=None,*,frontend='legacy',dist_dir=None):
    assets=StaticFrontend(frontend,dist_dir)
    server=PortalHTTPServer(('127.0.0.1',port),Handler);server.portal=portal or Portal();server.frontend=assets
    return server


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--port',type=int,default=8600)
    parser.add_argument('--frontend',choices=('legacy','react'),default='legacy')
    parser.add_argument('--dist-dir',type=Path)
    parser.add_argument('--snapshot',action='store_true',help='Use a validated immutable React release copy')
    parser.add_argument('--require-idle',action='store_true',help='Refuse startup unless the configured site is idle')
    args=parser.parse_args()
    try:
        portal=Portal()
        dist=freeze_release(args.dist_dir) if args.frontend=='react' and args.snapshot else args.dist_dir
        StaticFrontend(args.frontend,dist)  # Validate before any real-site preflight.
        if args.require_idle or portal.ready:
            from frontend_switch import assert_site_idle
            assert_site_idle()
        server=create_server(args.port,portal,frontend=args.frontend,dist_dir=dist)
    except (BuildError,ValueError,PyMongoError,OSError):
        print('An Tâm: startup refused. Check build, idle-site preflight and port ownership; no collector or firmware changed.',flush=True)
        raise SystemExit(1)
    def warm_connection():
        if server.portal.ready:
            try:server.portal.production_api().records.db.command('ping')
            except (PyMongoError,ValueError):pass
    threading.Thread(target=warm_connection,name='app-db-warmup',daemon=True).start()
    print(f'An Tâm: http://127.0.0.1:{server.server_port} frontend={server.frontend.mode} build={server.frontend.build_id}',flush=True)
    try:server.serve_forever()
    except KeyboardInterrupt:pass
    finally:server.server_close()
