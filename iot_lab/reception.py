"""UI-01: authenticated reception/profiles, separate from the local raw viewer."""
from datetime import date,datetime,timezone,timedelta
from html import escape
from pathlib import Path
from uuid import uuid4
import re
import streamlit as st
from pymongo.errors import PyMongoError
from health_records import AccessDenied,InvalidRecord,RecordConflict,RecordNotFound,InvalidState
from dashboard_ui import icon
import reception_runtime as runtime

LOCAL=timezone(timedelta(hours=7))
st.set_page_config(page_title='Sức khỏe · Hồ sơ',page_icon='✚',layout='wide',initial_sidebar_state='collapsed')
st.markdown('<style>'+Path(__file__).with_name('reception.css').read_text(encoding='utf-8')+
    Path(__file__).with_name('health_theme.css').read_text(encoding='utf-8')+'</style>',unsafe_allow_html=True)

def topbar():
    st.markdown('<div class="health-appbar"><div class="health-wordmark">'+icon('heart',25)+
        '<span>Sức khỏe<small>Signal Lab · Hồ sơ người đến</small></span></div>'
        '<a class="health-profile-link" href="http://127.0.0.1:8501/" target="_blank" rel="noopener">Tóm tắt chỉ số ↗</a></div>',unsafe_allow_html=True)

def api_instance():return st.session_state.get('ui01_demo_api') or runtime.configured_api()

def fail_closed(message):
    runtime.clear_private_state(st.session_state,message)
    st.rerun()

def report_error(exc):
    if isinstance(exc,AccessDenied):fail_closed('Phiên đăng nhập đã hết hạn hoặc quyền truy cập đã thay đổi. Vui lòng đăng nhập lại.')
    messages={'consent_required':'Cần có sự đồng ý trước khi lưu hồ sơ.',
        'invalid_birth_year':'Năm sinh chưa hợp lệ. Vui lòng kiểm tra lại.',
        'invalid_birth_date':'Ngày sinh chưa hợp lệ. Vui lòng kiểm tra lại.',
        'version_conflict':'Hồ sơ vừa được cập nhật ở nơi khác. Tải lại thông tin trước khi lưu.',
        'patient_version_conflict':'Thông tin hồ sơ đã thay đổi. Vui lòng đối chiếu và xác nhận lại.',
        'operation_intent_conflict':'Lần gửi trước có thể đã được lưu. Kiểm tra danh sách trước khi tạo lại.',
        'invalid_display_name':'Vui lòng nhập tên hiển thị hợp lệ.'}
    if isinstance(exc,PyMongoError):st.error('Chưa thể xác nhận lưu dữ liệu. Kiểm tra kết nối và thử lại cùng thao tác.')
    else:st.error(messages.get(str(exc),'Không thể thực hiện thao tác. Vui lòng kiểm tra thông tin và thử lại.'))

def login_page():
    topbar()
    notice=st.session_state.pop('ui01_notice',None)
    if notice:st.info(notice)
    left,right=st.columns([1.1,1],gap='large')
    with left:
        st.markdown('<div class="rx-hero"><div class="rx-eyebrow">KHÔNG GIAN TIẾP NHẬN</div>'
            '<h1>Mỗi người.<br>Một hồ sơ sức khỏe.</h1>'
            '<p>Tiếp nhận người đến, đối chiếu thông tin và chuẩn bị lượt ghi nhận sức khỏe.</p>'
            '<div class="rx-step"><b>01</b>Đăng nhập điểm tiếp nhận</div>'
            '<div class="rx-step"><b>02</b>Chọn hoặc tạo đúng hồ sơ</div>'
            '<div class="rx-step"><b>03</b>Xác nhận trước khi tiếp nhận</div>'
            '<p class="rx-login-note">Dành cho người vận hành. Người đến nhận thông tin qua người vận hành tại điểm đo.</p></div>',unsafe_allow_html=True)
    with right:
        st.markdown('<div class="rx-section">Đăng nhập</div>',unsafe_allow_html=True)
        st.caption('Sử dụng tài khoản được cấp cho điểm tiếp nhận.')
        ready=runtime.configuration_ready()
        with st.form('ui01_login_form',clear_on_submit=True):
            login=st.text_input('Tên đăng nhập',key='ui01_login_name',disabled=not ready,autocomplete='username')
            password=st.text_input('Mật khẩu',type='password',key='ui01_login_password',disabled=not ready,autocomplete='current-password')
            submit=st.form_submit_button('Đăng nhập',type='primary',width='stretch',disabled=not ready)
        if submit:
            try:
                api=runtime.configured_api();token=api.login(login,password)
                runtime.clear_private_state(st.session_state)
                st.session_state['ui01_token']=token;st.rerun()
            except AccessDenied:st.error('Không thể đăng nhập. Kiểm tra tài khoản, mật khẩu hoặc thử lại sau.')
            except (PyMongoError,ValueError):st.error('Điểm tiếp nhận chưa sẵn sàng. Vui lòng liên hệ người quản trị.')
        if not ready:st.info('Điểm tiếp nhận chưa được thiết lập. Bạn có thể xem bản minh họa bên dưới.')
        if st.button('Xem bản minh họa',key='ui01_demo_enter',width='stretch'):
            try:
                runtime.clear_private_state(st.session_state)
                api,token=runtime.demo_session()
                st.session_state.update(ui01_demo_api=api,ui01_token=token,ui01_demo=True)
                st.rerun()
            except ImportError:st.error('Bản minh họa chưa sẵn sàng trên máy này. Liên hệ người quản trị.')
        st.caption('Bản minh họa dùng hồ sơ giả riêng cho phiên trình duyệt, không kết nối Atlas.')

def birth_label(patient):
    birth=patient.get('birth')
    if not birth:return 'Chưa có thông tin sinh'
    if birth['precision']=='year':return 'Sinh năm '+str(birth['value'])
    return 'Ngày sinh '+date.fromisoformat(birth['value']).strftime('%d/%m/%Y')

def birth_mode(key,birth):
    options=['Chưa rõ','Chỉ biết năm','Biết ngày sinh']
    default=0 if not birth else 1 if birth['precision']=='year' else 2
    return st.radio('Thông tin sinh',options,index=default,horizontal=True,key=key)

def birth_widgets(mode,key,birth):
    if mode=='Chưa rõ':return None
    today=datetime.now(LOCAL).date()
    if mode=='Chỉ biết năm':
        value=st.number_input('Năm sinh',min_value=today.year-130,max_value=today.year,
            value=birth['value'] if birth and birth['precision']=='year' else None,step=1,key=key+'_year')
        return {'precision':'year','value':value}
    value=st.date_input('Ngày sinh',value=date.fromisoformat(birth['value']) if birth and birth['precision']=='date' else None,
        min_value=date(today.year-130,1,1),max_value=today,key=key+'_date',format='DD/MM/YYYY')
    return {'precision':'date','value':value.isoformat() if value else None}

def select_patient(pid):
    runtime.clear_patient_state(st.session_state)
    st.session_state['ui01_selected']=pid
    st.rerun()

def new_patient(api,token):
    main,aside=st.columns([1.5,1],gap='large')
    with main:
        st.subheader('Tạo hồ sơ mới')
        st.caption('Tên có thể trùng. Mỗi hồ sơ luôn có mã riêng để đối chiếu.')
        mode=birth_mode('ui01_create_birth_mode',None)
        operation=st.session_state.setdefault('ui01_create_operation','op_'+uuid4().hex)
        with st.form('ui01_create_form'):
            name=st.text_input('Tên hiển thị',key='ui01_create_name',max_chars=120)
            birth=birth_widgets(mode,'ui01_create_birth',None)
            consent=st.checkbox('Đã được đồng ý lưu hồ sơ',key='ui01_create_consent')
            submit=st.form_submit_button('Lưu hồ sơ',type='primary',width='stretch')
        if submit:
            try:
                row=api.call(token,'patients.create',display_name=name,birth=birth,consent_granted=consent,
                    is_demo=bool(st.session_state.get('ui01_demo')),operation_id=operation)
                st.session_state.update(ui01_pending_selected=row['_id'],ui01_pending_view='Tiếp nhận',ui01_flash='Hồ sơ đã được lưu.')
                for key in list(st.session_state):
                    if key.startswith('ui01_create_'):st.session_state.pop(key,None)
                st.rerun()
            except (ValueError,PyMongoError) as exc:report_error(exc)
    with aside:
        st.markdown('<div class="rx-note"><strong>Một người, một mã hồ sơ</strong>'
            '<p>Đối chiếu thông tin trước khi tạo để hạn chế hồ sơ trùng cho cùng một người. Hai người trùng tên vẫn được lưu riêng.</p></div>'
            '<div class="rx-note"><strong>Chưa rõ ngày sinh?</strong>'
            '<p>Chọn “Chưa rõ” hoặc ghi đúng năm đã biết. Hồ sơ sẽ thể hiện phần thông tin còn thiếu.</p></div>',unsafe_allow_html=True)

def edit_patient(api,token,patient):
    pid=patient['_id'];prefix='ui01_edit_'+pid
    version=st.session_state.setdefault(prefix+'_version',patient['version'])
    with st.expander('Chỉnh sửa hồ sơ'):
        stale=version!=patient['version']
        if stale:
            st.warning('Hồ sơ đã thay đổi từ khi mở form. Tải lại thông tin trước khi chỉnh sửa.')
            if st.button('Tải lại thông tin',key=prefix+'_reload'):
                st.session_state['ui01_reset_forms']=True;st.rerun()
        mode=birth_mode(prefix+'_mode',patient['birth'])
        with st.form(prefix+'_form'):
            name=st.text_input('Tên hiển thị',value=patient['display_name'],key=prefix+'_name',max_chars=120)
            birth=birth_widgets(mode,prefix+'_birth',patient['birth'])
            consent=st.checkbox('Đồng ý lưu hồ sơ',value=patient['consent']['granted'],key=prefix+'_consent')
            submit=st.form_submit_button('Lưu thay đổi',type='primary',disabled=stale or patient['status']!='active')
        if submit:
            try:
                api.call(token,'patients.update',patient_id=pid,expected_version=version,
                    display_name=name,birth=birth,consent_granted=consent)
                st.session_state.update(ui01_reset_forms=True,ui01_flash='Thông tin hồ sơ đã được cập nhật. Vui lòng đối chiếu lại.')
                st.rerun()
            except (ValueError,PyMongoError) as exc:report_error(exc)

def patient_detail(api,token,patient):
    pid=patient['_id']
    st.markdown('<div class="rx-profile"><div class="rx-label">HỒ SƠ ĐANG CHỌN</div><h2>'+escape(patient['display_name'])+
        '</h2><p>'+escape(birth_label(patient))+'</p><div class="rx-id">'+escape(pid)+'</div></div>',unsafe_allow_html=True)
    if not patient['birth']:st.warning('Chưa có năm hoặc ngày sinh. Vui lòng xác minh nếu cần dùng thông tin tuổi.')
    if patient['status']!='active':st.info('Hồ sơ đã ngừng sử dụng; có thể xem thông tin nhưng chưa tạo lượt mới.')
    elif not patient['consent']['granted']:st.warning('Chưa có sự đồng ý lưu hiện hành. Chưa thể tạo lượt tiếp nhận.')
    edit_patient(api,token,patient)
    st.divider();st.markdown('<div class="rx-section">Xác nhận trước khi tiếp nhận</div>',unsafe_allow_html=True)
    confirmed=st.checkbox('Đã đối chiếu đúng mã hồ sơ và thông tin người đến',key='ui01_confirm_'+pid+'_'+str(patient['version']))
    operation=st.session_state.setdefault('ui01_visit_operation','op_'+uuid4().hex)
    existing=st.session_state.get('ui01_assessment_id') if st.session_state.get('ui01_assessment_patient')==pid else None
    with st.form('ui01_visit_form_'+pid):
        reason=st.text_input('Lý do đến ghi nhận',placeholder='Ví dụ: kiểm tra chỉ số theo lịch hẹn',key='ui01_visit_reason_'+pid,max_chars=500)
        submit=st.form_submit_button('Tạo lượt tiếp nhận',type='primary',width='stretch',
            disabled=not confirmed or not patient['consent']['granted'] or patient['status']!='active' or bool(existing))
    if submit:
        try:
            row=api.call(token,'assessments.create',patient_id=pid,reason=reason,operation_id=operation,
                expected_patient_version=patient['version'])
            st.session_state.update(ui01_assessment_id=row['_id'],ui01_assessment_patient=pid)
            st.rerun()
        except (ValueError,PyMongoError) as exc:report_error(exc)
    if existing:
        # Re-read through the scoped API; never show another person's selected draft.
        try:
            visit=api.call(token,'assessments.get',assessment_id=existing)
            if visit['patient_id']!=pid:raise AccessDenied('patient_mismatch')
            st.success('Lượt tiếp nhận đã được lưu ở trạng thái nháp.')
            st.code(visit['_id'],language=None)
        except (ValueError,PyMongoError) as exc:report_error(exc)

def reception(api,token):
    with st.form('ui01_search_form'):
        query=st.text_input('Tìm hồ sơ',value=st.session_state.get('ui01_search_value',''),
            placeholder='Tên đầy đủ hoặc mã hồ sơ',key='ui01_search_input',max_chars=120)
        search=st.form_submit_button('Tìm kiếm')
    if search:st.session_state['ui01_search_value']=query.strip()
    if st.session_state.get('ui01_search_value') and st.button('Xóa bộ lọc',key='ui01_search_clear'):
        st.session_state.pop('ui01_search_value',None);st.session_state.pop('ui01_search_input',None);st.rerun()
    include=st.checkbox('Bao gồm hồ sơ ngừng dùng',key='ui01_include_archived')
    query=st.session_state.get('ui01_search_value','')
    try:
        if re.fullmatch(r'pat_[0-9a-f]{32}',query):
            try:rows=[api.call(token,'patients.get',patient_id=query)]
            except RecordNotFound:rows=[]
        else:rows=api.call(token,'patients.list',name=query or None,include_archived=include,limit=50)
    except (ValueError,PyMongoError) as exc:report_error(exc);return
    left,right=st.columns([1.1,1],gap='large')
    with left:
        st.markdown('<div class="rx-section">Danh sách hồ sơ</div>',unsafe_allow_html=True)
        st.caption(f'{len(rows)} hồ sơ trong kết quả · Tối đa 50 hồ sơ mỗi lần tìm.')
        if not rows:
            st.markdown('<div class="rx-empty"><strong>Chưa tìm thấy hồ sơ</strong><p>Kiểm tra tên đầy đủ hoặc mã hồ sơ. Bạn có thể tạo hồ sơ mới cho người đến lần đầu.</p></div>',unsafe_allow_html=True)
        for row in rows:
            selected=st.session_state.get('ui01_selected')==row['_id']
            with st.container(border=True,key='ui01_row_'+row['_id']):
                info,action=st.columns([3,1.4])
                with info:
                    st.markdown('<div class="rx-row"><span class="rx-avatar">'+escape(row['display_name'][:1].upper())+
                        '</span><div><strong>'+escape(row['display_name'])+'</strong><small>'+escape(birth_label(row))+
                        ' · …'+escape(row['_id'][-8:])+'</small></div></div>',unsafe_allow_html=True)
                with action:
                    if st.button('Đã chọn' if selected else 'Chọn',key='ui01_choose_'+row['_id'],
                        type='primary' if selected else 'secondary',width='stretch'):select_patient(row['_id'])
    with right:
        pid=st.session_state.get('ui01_selected')
        if not pid:
            st.markdown('<div class="rx-empty"><strong>Chọn người đến tiếp nhận</strong><p>Thông tin đối chiếu và thao tác tiếp nhận sẽ xuất hiện tại đây.</p></div>',unsafe_allow_html=True)
        else:
            try:
                patient=api.call(token,'patients.get',patient_id=pid)
                with st.container(border=True):patient_detail(api,token,patient)
            except RecordNotFound:
                runtime.clear_patient_state(st.session_state);st.info('Hồ sơ không còn khả dụng. Vui lòng chọn lại.')
            except (ValueError,PyMongoError) as exc:report_error(exc)

@st.fragment(run_every='30s')
def session_guard():
    token=st.session_state.get('ui01_token')
    if not token:return
    try:api_instance().peek(token)
    except (AccessDenied,PyMongoError,ValueError):
        runtime.clear_private_state(st.session_state,'Phiên không còn hợp lệ hoặc chưa thể xác minh. Vui lòng đăng nhập lại.')
        st.rerun(scope='app')

def main():
    if st.session_state.pop('ui01_reset_forms',False):
        pid=st.session_state.get('ui01_selected');runtime.clear_patient_state(st.session_state)
        if pid:st.session_state['ui01_selected']=pid
    pending=st.session_state.pop('ui01_pending_view',None)
    if pending:st.session_state['ui01_view']=pending
    pid=st.session_state.pop('ui01_pending_selected',None)
    if pid:runtime.clear_patient_state(st.session_state);st.session_state['ui01_selected']=pid
    token=st.session_state.get('ui01_token')
    if not token:login_page();return
    try:api=api_instance();context=api.call(token,'session.get')
    except (AccessDenied,ValueError,PyMongoError):fail_closed('Không thể xác minh phiên. Vui lòng đăng nhập lại.')
    session_guard()
    topbar()
    with st.expander('Tài khoản & điểm tiếp nhận'):
        st.caption(context['site_name'])
        st.write(context['login']);st.caption('Quản trị viên' if context['role']=='admin' else 'Người vận hành')
        if st.button('Thoát minh họa' if st.session_state.get('ui01_demo') else 'Đăng xuất',key='ui01_logout',width='stretch'):
            try:api.logout(token)
            except (ValueError,PyMongoError):pass
            fail_closed('Đã kết thúc phiên làm việc. Thông tin tiếp nhận trên màn hình đã được dọn.')
    if st.session_state.get('ui01_demo'):st.warning('MINH HỌA · Hồ sơ giả, thao tác chỉ trong phiên trình duyệt này. Không kết nối Atlas.')
    st.markdown('<div class="rx-intro"><div><div class="rx-eyebrow">TIẾP NHẬN NGƯỜI ĐẾN</div><h1>Hồ sơ người đến</h1>'
        '<p>Đối chiếu đúng thông tin trước khi bắt đầu một lượt ghi nhận.</p></div><span class="rx-tag"><i class="rx-dot"></i>'+
        escape(context['site_name'])+'</span></div>',unsafe_allow_html=True)
    flash=st.session_state.pop('ui01_flash',None)
    if flash:st.success(flash)
    new,end=st.columns(2)
    with new:
        if st.button('Tạo hồ sơ mới',key='ui01_new_sidebar',width='stretch',type='primary'):
            runtime.clear_patient_state(st.session_state);st.session_state['ui01_pending_view']='Tạo hồ sơ';st.rerun()
    with end:
        if st.button('Kết thúc tiếp nhận hiện tại',key='ui01_end',width='stretch'):
            runtime.clear_patient_state(st.session_state);st.session_state['ui01_pending_view']='Tiếp nhận';st.rerun()
    view=st.radio('Không gian',['Tiếp nhận','Tạo hồ sơ'],horizontal=True,key='ui01_view',label_visibility='collapsed')
    if view=='Tạo hồ sơ':new_patient(api,token)
    else:reception(api,token)
    st.markdown('<div class="rx-footer">Signal Lab · Điểm tiếp nhận dùng chung · Mã hồ sơ giúp phân biệt người trùng tên.</div>',unsafe_allow_html=True)

main()
