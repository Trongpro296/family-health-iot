'use strict';
const $=(q,root=document)=>root.querySelector(q);
const esc=v=>String(v??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const paths={home:'M3 10 12 3l9 7v10H3ZM9 20v-7h6v7',people:'M16 21v-3a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v3M9 10a4 4 0 1 0 0-8 4 4 0 0 0 0 8M20 21v-3a4 4 0 0 0-3-3.9M16 2a4 4 0 0 1 0 8',visit:'M9 3h6v4H9ZM8 5H5v16h14V5h-3M8 12h8m-8 5h5',chart:'M3 3v18h18M6 15l4-5 4 3 6-8',device:'M8 2h8v4H8Zm0 16h8v4H8ZM5 6h14v12H5Zm4 6 2 2 4-5',pulse:'M2 12h5l3-8 4 16 3-8h5',oxygen:'M12 3C9 7 5 11 5 15a7 7 0 0 0 14 0c0-4-4-8-7-12Z',temp:'M9 14V5a3 3 0 0 1 6 0v9a5 5 0 1 1-6 0ZM12 8v9',search:'M20 20l-5-5M17 10a7 7 0 1 1-14 0 7 7 0 0 1 14 0',plus:'M12 5v14M5 12h14',logout:'M9 4H4v16h5m5-12 4 4-4 4m-5-4h13',shield:'M12 2 3 6v6c0 5 9 10 9 10s9-5 9-10V6ZM8 12l3 3 5-6',menu:'M4 6h16M4 12h16M4 18h16'};
const icon=(name,cls='')=>`<svg class="icon ${cls}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="${paths[name]||paths.pulse}"/></svg>`;
const brand=()=>'<div class="brand"><img src="/mark.svg" alt="" width="42" height="42"><div>An Tâm<small>THEO DÕI SỨC KHỎE GIA ĐÌNH</small></div></div>';
const nav=[['home','Tổng quan','home'],['people','Thành viên gia đình','people'],['visits','Lần theo dõi','visit'],['results','Kết quả & lịch sử','chart'],['devices','Thiết bị','device']];

const S={
  ctx:null,csrf:'',demo:false,ready:false,controlEnabled:false,view:'home',
  people:[],patient:null,visits:[],visit:null,evaluation:null,questionnaire:null,
  visitStep:'edit',intakeOpen:false,draft:null,devices:[],selectedDevice:'',requests:[],results:[],
  query:'',seq:0,epoch:0,busy:false,dialog:null,dialogOp:null,
  visitOp:null,saveOp:null,submitOp:null,measureOp:null,confirmAction:null,renderedView:null
};
Object.assign(S,{resultId:null,waveform:null,waveformLoading:null,checkingDevice:false,plotMode:'filtered',plotFull:false,loadingData:false,resultPage:0,resultPageScope:null});
const op=()=> 'op_'+crypto.randomUUID().replaceAll('-','');

const VISIT_STATUS={draft:'Bản nháp',submitted:'Đã ghi nhận · Chờ đo',waiting_measurement:'Đang chờ thiết bị / đo',evaluating:'Đang phân tích kết quả',needs_remeasure:'Cần đo lại',completed:'Đã có kết quả',cancelled:'Đã hủy',out_of_scope:'Ngoài phạm vi quy tắc'};
const OUTCOME_LABEL={usable:'Đủ 3 chỉ số',partial:'Đủ một phần chỉ số',quality_failed:'Tín hiệu chưa đạt · Cần đo lại',cancelled:'Đã hủy',out_of_scope:'Ngoài phạm vi'};
const SCOPE_REASON={minor_under_18:'Hồ sơ dưới 18 tuổi',age_unknown_or_boundary:'Chưa đủ thông tin ngày sinh để xác nhận từ 18 tuổi',pregnancy_or_postpartum:'Đang mang thai hoặc hậu sản',home_oxygen_therapy:'Đang thở oxy hỗ trợ tại nhà'};
const DEVICE_REASON={device_disabled:'Thiết bị đang tắt',wrong_mode:'Chưa ở chế độ HOME_ASSESSMENT',unsupported_protocol:'Sai phiên bản giao thức',clock_untrusted:'Thiết bị chưa đồng bộ giờ chuẩn',never_observed:'Chưa có phản hồi kiểm tra từ thiết bị',observation_stale:'Trạng thái thiết bị đã quá 15 giây (stale)',device_busy:'Thiết bị đang phục vụ một lượt đo khác',device_reconciling:'Thiết bị đang đối soát trạng thái cũ',fence_exhausted:'Cần đặt lại bộ đếm phiên thiết bị'};
const REQUEST_STATE_LABEL={created:'Đang tạo yêu cầu',dispatched:'Đang gửi lệnh tới thiết bị (chưa có xác nhận)',accepted:'Thiết bị đã nhận lệnh',waiting_confirmation:'Cố định tay, rồi bấm nút GPIO33',waiting_contact:'Đang kiểm tra tiếp xúc; tiếp tục giữ yên tay',acquiring:'Đang thu tín hiệu (~15 giây)',uploading:'Thiết bị đang gửi dữ liệu thô (chưa phải kết quả)',analyzing:'Đang đối soát SHA & phân tích chỉ số',completed:'Đã hoàn tất xử lý',reconciling:'Đang đối soát trạng thái thiết bị',cancelled:'Đã xác nhận hủy',expired:'Hết hạn chờ phản hồi',failed:'Đo thất bại',rejected:'Thiết bị từ chối lệnh'};
const ERROR_REASON={none:'',busy:'Thiết bị đang bận lượt khác',boot_mismatch:'Thiết bị vừa khởi động lại, cần kiểm tra lại kết nối',clock_untrusted:'Đồng hồ thiết bị chưa đồng bộ',expired:'Lệnh đã quá hạn 30 giây',stale_fence:'Mã phiên lệnh đã cũ, cần kiểm tra lại thiết bị',identity_conflict:'Không khớp định danh thiết bị/phiên đo',confirmation_timeout:'Quá thời gian chờ bấm nút xác nhận trên thiết bị',contact_timeout:'Chưa nhận đủ tiếp xúc ngón tay trong 60 giây',cancelled_by_operator:'Đã hủy theo yêu cầu từ gia đình',cancelled_on_device:'Đã hủy trực tiếp trên thiết bị',storage_error:'Lỗi bộ nhớ tạm trên thiết bị',sensor_error:'Lỗi cảm biến trên thiết bị',interrupted:'Lượt đo bị gián đoạn trước khi hoàn tất',unknown_request:'Thiết bị không tìm thấy yêu cầu tương ứng',not_ready:'Thiết bị chưa ở trạng thái sẵn sàng',bad_payload:'Gói điều khiển không hợp lệ',raw_mismatch:'Dữ liệu thô không khớp chữ ký kiểm tra',not_started:'Thiết bị chưa bắt đầu lượt đo này',authorization_or_device_changed:'Quyền hồ sơ hoặc trạng thái thiết bị đã thay đổi'};

const TERMINAL_REQ=new Set(['completed','failed','cancelled','rejected','expired']);

function notify(message,error=false){const n=$('#notice');n.textContent=message;n.className=error?'show error':'show';clearTimeout(notify.timer);notify.timer=setTimeout(()=>n.className='',6500);}

async function api(path,method='GET',data){
  const epoch=S.epoch;let response;
  try{response=await fetch('/api/'+path,{method,credentials:'same-origin',headers:method==='GET'?{}:{'Content-Type':'application/json','X-CSRF-Token':S.csrf},body:data===undefined?undefined:JSON.stringify(data)});}
  catch{throw new Error('Chưa kết nối được dịch vụ. Giữ nguyên thao tác và thử lại.');}
  if(epoch!==S.epoch)throw new Error('Thao tác đã được hủy do đổi phiên.');
  const body=await response.json();
  if(!response.ok){if(response.status===401&&S.ctx)clearSession();const e=new Error(body.error||'Chưa thể hoàn thành thao tác.');e.status=response.status;throw e;}
  return body;
}

function clearSession(){
  Object.assign(S,{resultId:null,waveform:null,waveformLoading:null,checkingDevice:false});
  S.epoch++;S.seq++;clearTimeout(notify.timer);$('#notice').textContent='';$('#notice').className='';
  Object.assign(S,{ctx:null,csrf:'',people:[],patient:null,visits:[],visit:null,evaluation:null,
    draft:null,visitStep:'edit',devices:[],selectedDevice:'',requests:[],results:[],query:'',view:'home',
    demo:false,controlEnabled:false,visitOp:null,saveOp:null,submitOp:null,measureOp:null,dialog:null,dialogOp:null,confirmAction:null});
  $('#patient-form').reset();$('#patient-dialog').close();$('#confirm-dialog').close();render();
}

function birth(p){if(!p?.birth)return 'Chưa rõ năm sinh';return p.birth.precision==='year'?'Sinh năm '+p.birth.value:'Sinh ngày '+p.birth.value.split('-').reverse().join('/');}
function date(v){return v?new Date(v).toLocaleString('vi-VN',{timeZone:'Asia/Ho_Chi_Minh',dateStyle:'short',timeStyle:'short'}):'Chưa có thời gian';}
function empty(title,text,action=''){return `<div class="empty">${icon('visit')}<h3>${esc(title)}</h3><p>${esc(text)}</p>${action}</div>`;}
function primary(label,action,extra=''){return `<button class="primary" data-action="${action}" ${extra}>${esc(label)}</button>`;}

function toLocalInput(iso){
  if(!iso)return '';
  const d=new Date(iso);if(Number.isNaN(d.getTime()))return '';
  const vn=new Date(d.getTime()+7*3600000);
  return vn.toISOString().slice(0,16);
}
function todayVnDate(){return new Date(Date.now()+7*3600000).toISOString().slice(0,10);}

function questionVisible(q,answers){
  const c=q.show_if;if(!c)return true;
  const target=answers?.[c.question];if(!target)return false;
  if(typeof c.equals==='boolean')return target.type==='boolean'&&target.value===c.equals;
  return (target.type==='choice'||target.type==='text')&&target.value===c.equals;
}

function pruneDraftAnswers(){
  if(!S.questionnaire||!S.draft)return;
  const kept={};
  for(const q of S.questionnaire.questions){
    if(!questionVisible(q,kept))continue;
    if(S.draft.answers[q.id]!==undefined)kept[q.id]=S.draft.answers[q.id];
  }
  S.draft.answers=kept;
}

function initDraft(visit){
  const onset=visit?.onset||{precision:'unknown',value:null,source:'reported'};
  S.draft={
    reason:visit?.reason||'',
    onsetMode:onset.precision||'unknown',
    onsetDate:onset.precision==='date'?(onset.value||''):'',
    onsetInstant:onset.precision==='instant'?toLocalInput(onset.value):'',
    notes:visit?.notes||'',
    answers:JSON.parse(JSON.stringify(visit?.answers||{})),
    dirty:false
  };
  S.saveOp=op();S.submitOp=op();S.measureOp=op();
}

function draftOnsetPayload(){
  const d=S.draft;
  if(!d||d.onsetMode==='unknown')return {precision:'unknown',value:null,source:'reported'};
  if(d.onsetMode==='date'){
    if(!d.onsetDate)throw new Error('Vui lòng chọn ngày bắt đầu triệu chứng hoặc chuyển sang Chưa rõ.');
    return {precision:'date',value:d.onsetDate,source:'reported'};
  }
  if(!d.onsetInstant)throw new Error('Vui lòng chọn ngày giờ bắt đầu hoặc chuyển sang Chưa rõ.');
  return {precision:'instant',value:d.onsetInstant+':00+07:00',source:'reported'};
}

function onsetText(onset){
  if(!onset||onset.precision==='unknown')return 'Chưa rõ / không nhớ';
  if(onset.precision==='date')return 'Ngày '+onset.value.split('-').reverse().join('/');
  return date(onset.value)+' (UTC+7)';
}

function answerText(q,ans){
  if(!ans)return {label:'Chưa trả lời',cls:'missing'};
  if(ans.type==='unknown')return {label:'Chưa rõ',cls:'unknown'};
  if(ans.type==='boolean')return ans.value?{label:'Có',cls:'yes'}:{label:'Không',cls:'no'};
  if(ans.type==='choice'){
    const opt=q.options?.find(o=>o.value===ans.value);
    return {label:opt?opt.label:ans.value,cls:'choice'};
  }
  if(ans.type==='text')return {label:ans.value,cls:'text'};
  return {label:String(ans.value),cls:'choice'};
}

function login(){return `<div class="landing"><header class="landing-header">${brand()}<span class="local-label">Sức khỏe bắt đầu từ sự quan tâm</span></header><main id="main" class="login-grid" tabindex="-1"><section class="intro"><span class="eyebrow">CÙNG GIA ĐÌNH THEO DÕI MỖI NGÀY</span><h1>Quan tâm người thân.<br><span>Lưu lại từng lần đo.</span></h1><p>Ghi nhận nhịp mạch, SpO₂ ước tính và nhiệt độ bề mặt. Mỗi thành viên có hồ sơ và lịch sử riêng để cả nhà dễ xem lại.</p><div class="intro-tags"><span>${icon('people')}Từng thành viên</span><span>${icon('pulse')}Từng lần đo</span><span>${icon('chart')}Cùng xem lại</span></div><div class="journey-card"><span class="mini-icon rose">${icon('home')}</span><div><strong>Một nhật ký cho gia đình</strong><p>Chọn thành viên → Ghi nhận tình trạng → Đo chỉ số → Xem lịch sử</p></div></div><p class="fine">Hỗ trợ ghi nhận và theo dõi tại nhà. Không chẩn đoán, kê thuốc hoặc thay thế nhân viên y tế.</p></section><section class="login-panel"><div class="login-heading"><span class="mini-icon blue">${icon('shield')}</span><h2>Chào mừng trở lại</h2><p>Đăng nhập để mở không gian theo dõi gia đình.</p></div><form id="login-form"><label>Tên đăng nhập<input name="login" autocomplete="username" required ${S.ready?'':'disabled'}></label><label>Mật khẩu<input name="password" type="password" autocomplete="current-password" required ${S.ready?'':'disabled'}></label><p id="login-error" class="form-error" role="alert"></p><button class="primary wide" ${S.ready?'':'disabled'}>Đăng nhập</button></form>${!S.ready?'<p class="setup-note">Chưa cấu hình đăng nhập thật. Bạn có thể xem thử bằng hồ sơ và thiết bị minh họa.</p>':''}<div class="divider"><span>Xem thử trước khi sử dụng</span></div><button class="secondary wide" data-action="demo">Mở bản minh họa gia đình</button><p class="fine center">Dữ liệu giả riêng cho trình duyệt này.<br>Không kết nối MongoDB Atlas hay thiết bị thật.</p></section></main><footer class="landing-footer">An Tâm · Theo dõi sức khỏe gia đình<span>Mỗi thành viên, một lịch sử riêng</span></footer></div>`;}

function shell(){
  const item=nav.find(n=>n[0]===S.view);
  return `<div class="app-shell"><aside class="sidebar" id="navigation">${brand()}<div class="nav-caption">GIA ĐÌNH CỦA BẠN</div><nav aria-label="Điều hướng chính">${nav.map(([id,label,i])=>`<button data-action="navigate" data-view="${id}" class="nav-item ${S.view===id?'active':''}" ${S.view===id?'aria-current="page"':''}>${icon(i)}${label}</button>`).join('')}</nav><div class="sidebar-bottom"><div class="site-label">${icon('shield')}<div><strong>Gia đình của bạn</strong><small>${S.demo?'Minh họa · dữ liệu giả':'Nhật ký từng thành viên'}</small></div></div><button class="nav-item" data-action="logout">${icon('logout')}Đăng xuất</button></div></aside><div class="workspace"><header class="topbar"><button class="icon-button mobile-menu" data-action="menu" aria-label="Mở điều hướng" aria-expanded="false">${icon('menu')}</button><span class="breadcrumb">Gia đình <span>/</span> <strong>${esc(item[1])}</strong></span><div class="operator"><span class="operator-avatar">${esc(S.ctx.login.slice(0,1).toUpperCase())}</span><div><strong>${esc(S.ctx.login)}</strong><small>${S.ctx.role==='admin'?'Quản trị viên':'Người hỗ trợ đo'}</small></div></div></header><main id="main" class="main-content" tabindex="-1">${S.demo?'<div class="demo-banner">BẢN MINH HỌA <span>Hồ sơ và thiết bị mô phỏng cô lập theo phiên trình duyệt này. Quy tắc bảng hỏi ở chế độ chưa rà soát.</span></div>':''}${S.view==='home'?home():S.view==='people'?people():S.view==='visits'?visits():S.view==='results'?results():devices()}</main><footer class="app-footer">An Tâm · Theo dõi sức khỏe gia đình<span>Thông tin hỗ trợ theo dõi, không phải chẩn đoán y khoa.</span></footer></div></div>`;
}

function heading(kicker,title,description,action=''){return `<div class="page-heading"><div><span class="eyebrow">${esc(kicker)}</span><h1>${esc(title)}</h1><p>${esc(description)}</p></div>${action}</div>`;}

function home(){
  const dev=S.devices[0];
  const devLabel=dev?(dev.ready_for_request?'Sẵn sàng đo':!dev.observed_at?'Cần kiểm tra trước khi đo':dev.busy?'Đang xử lý lần đo':dev.fresh?'Đã kết nối · Cần kiểm tra':dev.observed_at?'Cần kiểm tra lại':'Chưa kiểm tra'):'Chưa có thiết bị';
  return `${heading('GIA ĐÌNH · '+new Date().toLocaleDateString('vi-VN',{timeZone:'Asia/Ho_Chi_Minh'}),'Cùng quan tâm, mỗi ngày.','Một nơi lưu chỉ số và tình trạng tự ghi nhận của từng thành viên trong gia đình.')}<section class="welcome-card family-hero"><div><span class="pill">THEO DÕI SỨC KHỎE TẠI NHÀ</span><h2>Mỗi thành viên.<br>Một hành trình riêng.</h2><p>Chọn người thân cần theo dõi, ghi lại tình trạng khi đo và xem lại các chỉ số qua từng lần. Bắt đầu từ một lần đo, giữ lại để tiện đối chiếu sau này.</p><div class="actions">${primary(S.patient?'Theo dõi cùng '+S.patient.display_name:'Chọn thành viên để đo',S.patient?'go-visits':'go-people')}<button class="text-button" data-action="new-patient">Thêm thành viên</button></div></div><div class="welcome-art" aria-hidden="true"><div class="art-ring"></div><div class="art-heart">${icon('home')}</div><div class="art-tag top">${icon('people')}Gia đình cùng theo dõi</div><div class="art-tag bottom">${icon('chart')}Lưu lại từng lần đo</div></div></section>
  <div class="family-purpose">${icon('shield')}<div><strong>Theo dõi để hiểu hơn, không tự kết luận bệnh</strong><p>An Tâm ghi nhận chỉ số và lịch sử. Nhịp mạch, SpO₂ là giá trị ước tính; nhiệt độ là nhiệt độ bề mặt. Kết quả chưa ổn định luôn được ghi chú rõ.</p></div></div>
  <div class="summary-grid"><article class="summary-card"><span class="mini-icon blue">${icon('people')}</span><div><p>Thành viên trong danh sách</p><strong>${S.people.length}<small> hồ sơ</small></strong><span>${S.query?'Theo bộ lọc tìm kiếm hiện tại':'Danh sách hiện tại · tối đa 50 hồ sơ mỗi lần tìm'}</span></div></article><article class="summary-card"><span class="mini-icon violet">${icon('visit')}</span><div><p>Lần theo dõi của thành viên</p><strong>${S.patient?S.visits.length:'—'}<small>${S.patient?' lần':''}</small></strong><span>${S.patient?esc(S.patient.display_name):'Chọn một thành viên để xem'}</span></div></article><article class="summary-card"><span class="mini-icon peach">${icon('device')}</span><div><p>Thiết bị gia đình</p><strong class="text-value">${esc(devLabel)}</strong><span>${dev?esc(dev._id)+' · '+(dev.observed_at?date(dev.observed_at):'Chưa có phản hồi kiểm tra'):'Kiểm tra kết nối trước khi đo'}</span></div></article></div>
  <div class="section-heading"><h2>Bắt đầu theo dõi</h2><span>Ba việc quen thuộc</span></div><div class="feature-grid">${[['people','people','01','Thành viên gia đình','Thêm hồ sơ, chọn đúng người và lưu thông tin với sự đồng ý của thành viên.'],['visits','pulse','02','Ghi nhận & đo','Ghi lại tình trạng, cố định tay rồi bấm nút đo trên thiết bị.'],['results','chart','03','Xem lại lịch sử','Mở từng phiên để xem chỉ số, chất lượng tín hiệu và biểu đồ đã lưu.']].map(([view,i,num,title,text])=>`<button class="feature-card family-feature" data-action="navigate" data-view="${view}"><span class="family-step-number">${num}</span><span class="feature-icon">${icon(i)}</span><h3>${title}</h3><p>${text}</p><span class="feature-link">${view==='people'?'Chọn thành viên':view==='visits'?'Mở lần theo dõi':'Xem kết quả'} →</span></button>`).join('')}</div>`;
}

function people(){return `${heading('GIA ĐÌNH CỦA BẠN','Thành viên gia đình','Mỗi thành viên có hồ sơ và lịch sử riêng. Chọn đúng người trước khi đo.',primary('Thêm thành viên','new-patient'))}<div class="patient-layout"><section class="panel patient-list"><form id="search-form" class="search-form"><label class="sr-only" for="search-input">Tìm hồ sơ</label>${icon('search')}<input id="search-input" name="query" placeholder="Tên đầy đủ hoặc mã hồ sơ" value="${esc(S.query)}"><button class="text-button">Tìm</button></form><div class="list-meta">${S.people.length} hồ sơ ${S.query?'<button class="text-button" data-action="clear-search">Xóa bộ lọc</button>':'<span>Danh sách hiện tại</span>'}</div><div class="patient-rows">${S.people.length?S.people.map(p=>`<button class="patient-row ${S.patient?._id===p._id?'selected':''}" data-action="select-patient" data-id="${p._id}" aria-label="Chọn ${esc(p.display_name)}, ${esc(birth(p))}"><span class="person-avatar">${esc(p.display_name[0])}</span><span><strong>${esc(p.display_name)}</strong><small>${esc(birth(p))}</small><code>…${p._id.slice(-10)}</code></span><span class="row-indicator">${S.patient?._id===p._id?'Đang chọn':'Chọn'}</span></button>`).join(''):empty('Chưa tìm thấy hồ sơ','Thử tên đầy đủ hoặc mã hồ sơ. Có thể tạo mới cho thành viên chưa có hồ sơ.')}</div></section><section class="panel patient-detail">${S.patient?patientDetail():empty('Chọn thành viên gia đình','Thông tin hồ sơ và thao tác đối chiếu sẽ xuất hiện tại đây.')}</section></div>`;}

function patientDetail(){const p=S.patient;return `<div class="detail-head"><span class="person-avatar large">${esc(p.display_name[0])}</span><div><span class="eyebrow">HỒ SƠ ĐANG CHỌN</span><h2>${esc(p.display_name)}</h2><p>${esc(birth(p))}</p></div></div><div class="identity-box"><span>Mã hồ sơ</span><code>${esc(p._id)}</code></div>${!p.birth?'<p class="inline-note">Chưa có năm/ngày sinh. Bạn có thể bổ sung trong hồ sơ; hệ thống chỉ ghi nhận thông tin, không đánh giá sức khỏe theo độ tuổi.</p>':''}<div class="detail-meta"><span>${p.consent.granted?'Đã đồng ý lưu hồ sơ':'Chưa có sự đồng ý hiện hành'}</span><span>Phiên bản ${p.version}</span></div><div class="actions"><button class="secondary" data-action="edit-patient">Chỉnh sửa</button>${primary('Mở lần theo dõi','go-visits')}<button class="text-button" data-action="clear-patient">Bỏ chọn</button></div><div class="detail-tip">${icon('shield')}<p>Đối chiếu tên, thông tin sinh và mã hồ sơ với thành viên trước khi tạo lần theo dõi mới.</p></div>`;}

function selectedStrip(){return S.patient?`<div class="selected-strip"><span class="person-avatar">${esc(S.patient.display_name[0])}</span><div><span class="tracking-label">Đang theo dõi</span><strong>${esc(S.patient.display_name)}</strong><span>${esc(birth(S.patient))} · …${S.patient._id.slice(-10)}</span></div><button class="text-button" data-action="go-people">Đổi hồ sơ</button></div>`:'';}

function renderQuestionInput(q){
  const ans=S.draft?.answers?.[q.id];
  const reqTag=q.required?'<span class="req-tag">Bắt buộc</span>':'<span class="opt-tag">Tùy chọn</span>';
  const help=q.help?`<small class="q-help">${esc(q.help)}</small>`:'';
  if(q.kind==='tri_state'){
    const cur=ans?.type==='boolean'?(ans.value?'yes':'no'):ans?.type==='unknown'?'unknown':'';
    return `<fieldset class="q-card"><legend>${esc(q.label)} ${reqTag}</legend>${help}<div class="tri-group" role="group" aria-label="${esc(q.label)}">${[['yes','Có'],['no','Không'],['unknown','Chưa rõ']].map(([code,label])=>`<button type="button" class="tri-btn ${cur===code?'active '+code:''}" data-action="set-tristate" data-qid="${esc(q.id)}" data-val="${code}" aria-pressed="${cur===code}">${label}</button>`).join('')}${cur?`<button type="button" class="text-button small-clear" data-action="clear-answer" data-qid="${esc(q.id)}">Bỏ chọn</button>`:''}</div></fieldset>`;
  }
  if(q.kind==='choice'){
    const val=ans?.type==='unknown'?'unknown':(ans?.type==='choice'?ans.value:'');
    return `<div class="q-card"><label for="q_${esc(q.id)}">${esc(q.label)} ${reqTag}</label>${help}<select id="q_${esc(q.id)}" data-qid="${esc(q.id)}" class="q-choice"><option value="">-- Chọn hoặc chọn Chưa rõ --</option>${(q.options||[]).map(o=>`<option value="${esc(o.value)}" ${val===o.value?'selected':''}>${esc(o.label)}</option>`).join('')}</select></div>`;
  }
  const txt=ans?.type==='text'?ans.value:'';
  return `<div class="q-card"><label for="q_${esc(q.id)}">${esc(q.label)} ${reqTag}</label>${help}<input id="q_${esc(q.id)}" data-qid="${esc(q.id)}" class="q-text" maxlength="${q.max_length||300}" value="${esc(txt)}" placeholder="Nhập thông tin ghi nhận (nếu có)"></div>`;
}

function draftEditor(){
  const v=S.visit,qSchema=S.questionnaire,d=S.draft;
  if(!d)return '';
  const visibleQuestions=qSchema?qSchema.questions.filter(q=>questionVisible(q,d.answers)):[];
  const sections=qSchema?qSchema.sections:[];
  const scopeNote=!S.patient.birth?'Chưa rõ thông tin sinh — lần theo dõi vẫn được lưu, không áp dụng quy tắc tự động cho người trưởng thành.':S.evaluation&&!S.evaluation.in_scope?'Phạm vi ghi nhận: '+S.evaluation.out_of_scope_reasons.map(r=>SCOPE_REASON[r]||r).join(', ')+'.':'';
  return `<div class="visit-workspace"><div class="step-bar"><span class="step-pill active">1. Ghi nhận tình trạng trước đo</span><span class="step-arrow">→</span><span class="step-pill">2. Kiểm tra lại trước xác nhận</span><span class="step-arrow">→</span><span class="step-pill">3. Đo chỉ số ESP32</span></div>
  <div class="disclaimer-box">${icon('shield')}<div><strong>${esc(v.review_mode==='demo_only'?'Minh họa · Tình trạng tự ghi nhận':'Tình trạng tự ghi nhận · Không đánh giá bệnh')}</strong><p>${esc(qSchema?.disclaimer||'Bảng hỏi chỉ dùng ghi nhận thông tin và chạy minh họa; không tự đưa ra chẩn đoán sức khỏe.')} Phiên bản: <code>${esc(v.questionnaire_version)}</code> · Bản nháp v${v.version} <span id="draft-dirty-badge" class="dirty-badge ${d.dirty?'show':''}">Chưa lưu thay đổi</span></p></div></div>
  ${scopeNote?`<p class="inline-note">${esc(scopeNote)}</p>`:''}
  <form id="draft-form">
    <section class="sub-panel"><h3>Tình trạng khi đo</h3>
      <label>Mục đích theo dõi<textarea name="reason" rows="2" maxlength="500" required>${esc(d.reason)}</textarea></label>
      <div class="onset-grid">
        <label>Thời điểm bắt đầu triệu chứng<select name="onset_mode"><option value="unknown" ${d.onsetMode==='unknown'?'selected':''}>Chưa rõ / không nhớ</option><option value="date" ${d.onsetMode==='date'?'selected':''}>Biết ngày bắt đầu</option><option value="instant" ${d.onsetMode==='instant'?'selected':''}>Biết ngày & giờ (UTC+7)</option></select></label>
        <label id="onset-date-wrap" ${d.onsetMode==='date'?'':'hidden'}>Ngày bắt đầu<input type="date" name="onset_date" max="${todayVnDate()}" value="${esc(d.onsetDate)}"></label>
        <label id="onset-instant-wrap" ${d.onsetMode==='instant'?'':'hidden'}>Ngày & giờ bắt đầu (UTC+7)<input type="datetime-local" name="onset_instant" value="${esc(d.onsetInstant)}"></label>
      </div>
      <label>Ghi chú thêm (hoàn cảnh đo, thông tin tự theo dõi)<textarea name="notes" rows="2" maxlength="2000" placeholder="Không ghi mật khẩu hoặc thông tin không liên quan">${esc(d.notes)}</textarea></label>
    </section>
    ${sections.map(sec=>{
      const qs=visibleQuestions.filter(q=>q.section===sec.id);if(!qs.length)return '';
      return `<section class="sub-panel"><h3>${esc(sec.title)}</h3><p class="muted small-p">${esc(sec.description)}</p><div class="q-list">${qs.map(renderQuestionInput).join('')}</div></section>`;
    }).join('')}
    <p class="form-error" id="draft-error" role="alert"></p>
    <div class="actions wrap-between">
      <div class="actions"><button type="button" class="secondary" data-action="save-draft">Lưu nháp</button>${primary('Kiểm tra lại thông tin →','review-draft')}</div>
      <button type="button" class="text-button danger-text" data-action="confirm-cancel-visit">Hủy lần theo dõi nháp</button>
    </div>
  </form></div>`;
}

function draftReview(){
  const v=S.visit,ev=S.evaluation,qSchema=S.questionnaire;
  const visibleQuestions=qSchema?qSchema.questions.filter(q=>questionVisible(q,v.answers)):[];
  const missing=ev?.missing_required||[];
  const ready=Boolean(ev?.ready_to_submit);
  return `<div class="visit-workspace"><div class="step-bar"><span class="step-pill done">1. Ghi nhận tình trạng</span><span class="step-arrow">→</span><span class="step-pill active">2. Kiểm tra lại trước xác nhận</span><span class="step-arrow">→</span><span class="step-pill">3. Đo chỉ số ESP32</span></div>
  <div class="review-box">
    <div class="review-head"><div><span class="eyebrow">RÀ SOÁT TRƯỚC KHI XÁC NHẬN</span><h2>Kiểm tra thông tin trước khi đo</h2></div><span class="pill neutral">${esc(v.questionnaire_version)}</span></div>
    <dl class="info-list review-meta">
      <dt>Thành viên</dt><dd><strong>${esc(S.patient.display_name)}</strong> (${esc(birth(S.patient))}) · <code>${esc(S.patient._id)}</code></dd>
      <dt>Mã lượt</dt><dd><code>${esc(v._id)}</code> · Phiên bản nháp v${v.version}</dd>
      <dt>Chế độ</dt><dd>${v.review_mode==='demo_only'?'Minh họa trên dữ liệu giả (quy tắc chưa rà soát)':'Ghi nhận thông tin thực tế (quy tắc chưa rà soát — không xuất kết luận bệnh)'}</dd>
      <dt>Mục đích theo dõi</dt><dd>${esc(v.reason)}</dd>
      <dt>Khởi phát</dt><dd>${esc(onsetText(v.onset))}</dd>
      <dt>Ghi chú</dt><dd>${v.notes?esc(v.notes):'<span class="muted">Không có ghi chú</span>'}</dd>
    </dl>
    ${ev&&!ev.in_scope?`<div class="inline-note"><strong>Lưu ý phạm vi ghi nhận:</strong> ${esc(ev.out_of_scope_reasons.map(r=>SCOPE_REASON[r]||r).join(' · '))}. Vẫn lưu thông tin và đo được ở chế độ ghi nhận; không áp quy tắc tự động.</div>`:''}
    ${!ready?`<div class="form-error-box" role="alert"><strong>Chưa thể xác nhận: còn ${missing.length} câu bắt buộc chưa trả lời</strong><ul>${missing.map(m=>`<li>${esc(m.label)}</li>`).join('')}</ul><p>Nếu thành viên không biết, hãy quay lại và chọn <b>Chưa rõ</b>.</p></div>`:''}
    <h3>Tóm tắt câu trả lời hiện hành</h3>
    <div class="answer-summary">${visibleQuestions.map(q=>{const item=answerText(q,v.answers?.[q.id]);return `<div class="answer-row"><span>${esc(q.label)}</span><span class="ans-badge ${item.cls}">${esc(item.label)}</span></div>`;}).join('')}</div>
    <p class="form-error" id="submit-error" role="alert"></p>
    <div class="actions wrap-between">
      <div class="actions"><button type="button" class="secondary" data-action="back-to-edit">← Quay lại chỉnh sửa</button>${primary('Xác nhận thông tin & tiếp tục đo','submit-visit',ready?'':'disabled')}</div>
      <button type="button" class="text-button danger-text" data-action="confirm-cancel-visit">Hủy lần theo dõi nháp</button>
    </div>
  </div></div>`;
}

function progressSteps(req){
  const steps=[
    ['dispatched','Gửi lệnh'],
    ['accepted','ESP32 nhận lệnh'],
    ['waiting_confirmation','Cố định tay & bấm nút'],
    ['waiting_contact','Kiểm tra tiếp xúc'],
    ['acquiring','Đang thu 15s'],
    ['uploading','Gửi 30 gói'],
    ['analyzing','Phân tích'],
    ['completed','Hoàn tất']
  ];
  const order=steps.map(s=>s[0]);
  const mapState=req.state==='created'?'dispatched':req.state;
  const idx=order.indexOf(mapState);
  return `<div class="progress-steps">${steps.map(([key,label],i)=>{
    let cls='todo';
    if(req.state==='completed')cls='done';
    else if(TERMINAL_REQ.has(req.state))cls=i<Math.max(idx,0)?'done':'stopped';
    else if(req.state==='reconciling')cls=req.device_state&&order.indexOf(req.device_state)>=i?'done':'pending';
    else if(i<idx)cls='done';
    else if(i===idx)cls='active';
    return `<div class="p-step ${cls}"><b>${i+1}</b><span>${label}</span></div>`;
  }).join('')}</div>`;
}

function measurementPanel(){
  const v=S.visit,qSchema=S.questionnaire;
  const activeReq=S.requests.find(r=>!TERMINAL_REQ.has(r.state));
  const latestReq=S.requests[0]||null;
  const curDev=S.devices.find(d=>d._id===S.selectedDevice)||S.devices[0]||null;
  const latestRes=S.results.find(r=>r.is_current&&r.assignment_current&&r.selected_for_assessment)||S.results[0]||null;
  const canCreate=!activeReq&&(v.status==='submitted'||v.status==='needs_remeasure'||(v.status==='completed'&&latestRes&&['partial','quality_failed'].includes(latestRes.outcome)));
  const isRemeasure=S.requests.length>0&&canCreate;
  const visibleQuestions=qSchema?qSchema.questions.filter(q=>questionVisible(q,v.answers)):[];

  return `<div class="visit-workspace">
  <div class="step-bar"><span class="step-pill done">1. Ghi nhận tình trạng</span><span class="step-arrow">→</span><span class="step-pill done">2. Đã xác nhận thông tin</span><span class="step-arrow">→</span><span class="step-pill active">3. Yêu cầu đo & tiến trình ESP32</span></div>
  <details class="intake-collapse" ${S.intakeOpen?'open':''}><summary>Thông tin trước đo đã lưu · <span>${esc(VISIT_STATUS[v.status]||v.status)}</span> · Phiên bản ${esc(v.questionnaire_version)}</summary>
    <dl class="info-list"><dt>Lý do</dt><dd>${esc(v.reason)}</dd><dt>Khởi phát</dt><dd>${esc(onsetText(v.onset))}</dd><dt>Ghi chú</dt><dd>${v.notes?esc(v.notes):'Không có'}</dd></dl>
    <div class="answer-summary compact">${visibleQuestions.map(q=>{const item=answerText(q,v.answers?.[q.id]);return `<div class="answer-row"><span>${esc(q.label)}</span><span class="ans-badge ${item.cls}">${esc(item.label)}</span></div>`;}).join('')}</div>
  </details>
  ${!S.controlEnabled?'<div class="inline-note"><strong>Điều khiển đo từ xa đang tắt:</strong> Hệ thống backend hiện để <code>MEASUREMENT_CONTROL_ENABLED=false</code> hoặc chưa cấu hình firmware <code>HOME_ASSESSMENT</code>/tài khoản gia đình thật. Giao diện vẫn đọc trạng thái từ DB nhưng lệnh mới chưa phát xuống ESP32 thật.</div>':''}

  <section class="sub-panel">
    <div class="section-heading"><h3>1. Trạng thái thiết bị gia đình</h3><button type="button" class="text-button" data-action="refresh-visit">Làm mới</button></div>
    ${S.devices.length?`<div class="device-select-row">
      <label>Thiết bị đo<select id="measure-device">${S.devices.map(d=>`<option value="${esc(d._id)}" ${(curDev?._id===d._id)?'selected':''}>${esc(d._id)} (${esc(d.mode||'—')})</option>`).join('')}</select></label>
      <button type="button" class="secondary" data-action="probe-device" ${curDev?'':'disabled'}>Kiểm tra thiết bị (Query)</button>
    </div>
    ${curDev?`<div class="device-status-grid">
      <div><span>Trạng thái sẵn sàng</span><strong class="${curDev.ready_for_request?'ok-text':'warn-text'}">${curDev.ready_for_request?'Sẵn sàng nhận lệnh':curDev.busy?'Đang bận / đang đối soát':'Chưa sẵn sàng'}</strong></div>
      <div><span>Lần quan sát gần nhất</span><strong>${curDev.observed_at?date(curDev.observed_at)+' ('+curDev.age_seconds+'s trước)':'Chưa quan sát'}</strong></div>
      <div><span>Chế độ & đồng hồ</span><strong>${esc(curDev.mode||'—')} · ${curDev.clock_synced?'Đã đồng bộ giờ':'Chưa đồng bộ giờ'}</strong></div>
    </div>
    ${curDev.readiness_reasons.length?`<p class="muted small-p">Chi tiết: ${curDev.readiness_reasons.map(r=>esc(DEVICE_REASON[r]||r)).join(' · ')}</p>`:''}
    ${curDev.pending_query&&['pending','retry','inflight'].includes(curDev.pending_query.state)?`<p class="muted small-p">Đang chờ phản hồi kiểm tra thiết bị (lệnh <code>…${esc(curDev.pending_query.command_id.slice(-8))}</code>)...</p>`:''}`:''}`
    :empty('Chưa đăng ký thiết bị cho gia đình','Quản trị viên cần đăng ký thiết bị HOME_ASSESSMENT trước khi gửi yêu cầu đo.')}
    <div class="inline-note"><strong>Cố định tay trước, rồi mới bấm nút đo</strong><p>Gửi yêu cầu trên web → đặt ngón tay lên MAX30102, hướng cảm biến nhiệt vào vùng da cần đo và giữ cố định → dùng tay còn lại bấm ngắn nút rời GPIO33 khi đèn xanh dương nháy kép. Thiết bị kiểm tra tiếp xúc khoảng 1 giây rồi thu 15 giây. Giữ nguyên vị trí đến khi có tiếng báo thu xong.</p></div>
    <p class="form-error" id="measure-error" role="alert"></p>
    <div class="actions wrap-between">
      <div class="actions">
        ${canCreate?primary(S.checkingDevice?'Đang kiểm tra thiết bị…':isRemeasure?'Đo lại (phiên đo mới)':'Bắt đầu yêu cầu đo trên ESP32','start-measurement',S.controlEnabled&&curDev&&!S.checkingDevice?'':'disabled'):''}
        ${activeReq&&!activeReq.cancel_requested&&!TERMINAL_REQ.has(activeReq.state)?`<button type="button" class="secondary danger-btn" data-action="cancel-measurement" data-id="${esc(activeReq._id)}">Hủy yêu cầu đo</button>`:''}
        ${S.results.length?`<button type="button" class="secondary" data-action="open-results">Xem kết quả (${S.results.length})</button>`:''}
      </div>
      ${!activeReq&&['submitted','needs_remeasure'].includes(v.status)?`<button type="button" class="text-button danger-text" data-action="confirm-cancel-visit">Hủy lần theo dõi</button>`:''}
    </div>
  </section>

  ${latestReq?`<section class="sub-panel">
    <div class="section-heading"><h3>2. Tiến trình lượt đo ${activeReq?'đang chạy':'gần nhất'}</h3><span class="pill ${latestReq.state==='completed'?'ok':TERMINAL_REQ.has(latestReq.state)?'warn':'blue-pill'}">${esc(REQUEST_STATE_LABEL[latestReq.state]||latestReq.state)}</span></div>
    ${progressSteps(latestReq)}
    <dl class="info-list">
      <dt>Mã yêu cầu</dt><dd><code>${esc(latestReq._id)}</code> · Thiết bị <code>${esc(latestReq.device_id)}</code></dd>
      <dt>Trạng thái ESP32</dt><dd>${latestReq.device_state?esc(REQUEST_STATE_LABEL[latestReq.device_state]||latestReq.device_state):'Chưa nhận phản hồi từ thiết bị'}</dd>
      <dt>Phiên thu raw</dt><dd>${latestReq.session_id?`<code>${esc(latestReq.session_id)}</code> (${esc(latestReq.assignment?.raw_state||'đã gắn')})`:'Chưa cấp session_id'}</dd>
      ${latestReq.cancel_requested?`<dt>Yêu cầu hủy</dt><dd>${latestReq.state==='cancelled'?'Đã xác nhận hủy':'<strong>Đã gửi lệnh hủy — chưa xác minh thiết bị đã dừng</strong>'}</dd>`:''}
      ${latestReq.device_reason&&latestReq.device_reason!=='none'?`<dt>Lý do thiết bị</dt><dd>${esc(ERROR_REASON[latestReq.device_reason]||latestReq.device_reason)}</dd>`:''}
      ${latestReq.outcome?`<dt>Đối soát</dt><dd>${esc(ERROR_REASON[latestReq.outcome]||latestReq.outcome)}</dd>`:''}
    </dl>
    ${latestRes&&latestRes.request_id===latestReq._id?`<div class="inline-result">${resultCards(latestRes)}<p class="fine">Kết quả được tính từ dữ liệu đã xác minh SHA và lưu cố định theo phiên bản <code>${esc(latestRes.algorithm_version.slice(0,28))}…</code></p>${chartDetails(latestRes)}</div>`:''}
  </section>`:''}

  ${S.requests.length?`<section class="sub-panel"><h3>3. Các lần yêu cầu đo của lượt này (${S.requests.length})</h3>
    <div class="attempt-list">${S.requests.map((r,idx)=>`<div class="attempt-row"><div><strong>Lần #${S.requests.length-idx} · ${esc(REQUEST_STATE_LABEL[r.state]||r.state)}</strong><small>${date(r.created_at)} · <code>…${esc(r._id.slice(-10))}</code>${r.session_id?` · Phiên <code>${esc(r.session_id)}</code>`:''}</small></div><span class="pill neutral">${r.outcome?esc(ERROR_REASON[r.outcome]||r.outcome):r.device_reason&&r.device_reason!=='none'?esc(ERROR_REASON[r.device_reason]||r.device_reason):esc(r.state)}</span></div>`).join('')}</div>
  </section>`:''}

  ${S.demo?`<section class="sub-panel demo-sim-box"><div class="section-heading"><h3>Mô phỏng ESP32 · Chỉ trong bản minh họa</h3><span class="pill neutral">TEST-HOME-DEMO</span></div>
    <p class="muted small-p">Chạy qua đúng pipeline MeasurementService → MeasurementStatus → MeasurementResults trong bộ nhớ tạm của phiên trình duyệt này.</p>
    <div class="actions wrap">
      <button type="button" class="secondary" data-action="sim-device" data-sim="probe_ready">1. Phản hồi thiết bị sẵn sàng</button>
      <button type="button" class="secondary" data-action="sim-device" data-sim="hold_busy">Giả lập người khác đang đo (Bận)</button>
      <button type="button" class="secondary" data-action="sim-device" data-sim="release_busy">Giải phóng thiết bị bận</button>
      ${activeReq?`<button type="button" class="secondary" data-action="sim-device" data-sim="step_next">Tiến 1 bước trạng thái</button>
      <button type="button" class="primary" data-action="sim-device" data-sim="complete_good">Hoàn tất đo tín hiệu tốt</button>
      <button type="button" class="secondary" data-action="sim-device" data-sim="complete_partial">Giả lập chỉ đạt BPM (thiếu SpO₂)</button>
      <button type="button" class="secondary" data-action="sim-device" data-sim="complete_poor">Giả lập tín hiệu kém (cần đo lại)</button>
      <button type="button" class="secondary" data-action="sim-device" data-sim="cancel_on_device">Xác nhận hủy từ ESP32</button>`:''}
    </div></section>`:''}
  </div>`;
}

function visits(){
  const header=heading('NHẬT KÝ SỨC KHỎE GIA ĐÌNH','Lần theo dõi','Chọn đúng thành viên, ghi lại tình trạng khi đo và theo dõi kết quả qua từng lần.');
  if(!S.patient)return `${header}${empty('Cần chọn hồ sơ trước','Chọn thành viên hoặc tạo hồ sơ mới để tiếp tục.',primary('Chọn hồ sơ','go-people'))}`;
  const detailPanel=!S.visit
    ? `<section class="panel"><h2>Tạo lần theo dõi mới</h2><p class="muted">Tạo một lần theo dõi riêng cho <strong>${esc(S.patient.display_name)}</strong>. Ghi lại mục đích, tình trạng trước đo và kiểm tra thông tin trước khi bắt đầu.</p><form id="visit-form"><label>Mục đích theo dõi<textarea name="reason" rows="3" maxlength="500" required placeholder="Ví dụ: theo dõi định kỳ buổi sáng, ghi lại tình trạng hiện tại"></textarea></label><label class="check-label"><input name="confirmed" type="checkbox" required>Đã đối chiếu đúng mã hồ sơ (<code>…${esc(S.patient._id.slice(-10))}</code>) và thông tin thành viên</label><p class="form-error" id="visit-error" role="alert"></p><button class="primary" ${!S.patient.consent.granted||S.patient.status!=='active'?'disabled':''}>Tạo lần theo dõi & ghi nhận tình trạng</button></form></section>`
    : `<section class="panel visit-detail-panel"><div class="section-heading"><div><span class="eyebrow">LẦN THEO DÕI ĐANG MỞ</span><h2>${esc(S.visit.reason)}</h2></div><button type="button" class="text-button" data-action="new-visit-panel">+ Tạo lần theo dõi mới</button></div>${S.visit.status==='draft'?(S.visitStep==='review'?draftReview():draftEditor()):measurementPanel()}</section>`;

  return `${header}${selectedStrip()}<div class="visit-layout-wide"><section class="panel visit-sidebar-panel"><div class="section-heading"><h2>Các lần theo dõi</h2><button type="button" class="text-button" data-action="refresh-patient">Tải lại</button></div>${S.visits.length?`<div class="visit-rows">${S.visits.map(v=>`<button class="visit-row ${S.visit?._id===v._id?'selected':''}" data-action="open-visit" data-id="${v._id}"><span class="mini-icon violet">${icon('visit')}</span><span><strong>${esc(v.reason)}</strong><small>${date(v.created_at)}</small><code>…${v._id.slice(-10)}</code></span><span class="pill neutral">${esc(VISIT_STATUS[v.status]||v.status)}</span></button>`).join('')}</div>`:empty('Chưa có lần theo dõi','Tạo lần theo dõi nháp mới để bắt đầu ghi nhận.')}</section>${detailPanel}</div>`;
}

function readingDisplay(r,key){
  const m=r?.metrics?.[key];
  if(m?.technical_valid&&Number.isFinite(m.value))return {value:m.value,observed:false};
  const t=r?.quality?.temperature?.object;
  if(key==='surface_temperature'&&t?.count>0&&Number.isFinite(t.value))return {value:t.value,observed:true,count:t.count};
  return {value:null,observed:false};
}

function resultCards(r){return `<div class="reading-grid">${[['bpm','Nhịp mạch ước tính','bpm','pulse','rose'],['spo2','SpO₂ ước tính','%','oxygen','violet'],['surface_temperature','Nhiệt độ bề mặt','°C','temp','peach']].map(([key,title,unit,i,color])=>{const d=readingDisplay(r,key),has=d.value!==null;return `<article class="reading-card"><div class="reading-title ${color}">${icon(i)}${title}</div><strong>${has?d.value.toFixed(key==='surface_temperature'?2:1):'—'}<small>${has?unit:''}</small></strong><p class="${d.observed?'warn-text':''}">${d.observed?`Trung vị ${d.count} lần đọc · Chưa đạt kiểm tra ổn định`:has?'Kết quả từ lượt đã lưu':r?'Chưa đủ chất lượng hoặc thiếu dữ liệu':'Chưa có kết quả gắn với lượt này'}</p></article>`;}).join('')}</div>`;}

function selectedResult(){
  return S.results.find(r=>r._id===S.resultId)||S.results.find(r=>r.is_current&&r.assignment_current&&r.selected_for_assessment)||S.results[0]||null;
}

function visibleWaveformResult(){
  if(S.view==='results')return selectedResult();
  if(S.view==='visits'&&S.visit&&S.visit.status!=='draft'){
    const latest=S.results.find(r=>r.is_current&&r.assignment_current&&r.selected_for_assessment)||S.results[0];
    return latest?.request_id===S.requests[0]?._id?latest:null;
  }
  return null;
}

function signalChart(title,series,color,unit){
  const valid=series.filter(p=>Number.isFinite(p[0])&&Number.isFinite(p[1]));
  if(!valid.length)return `<article class="signal-chart"><h3>${esc(title)}</h3><p>Chưa có dữ liệu.</p></article>`;
  let lo=Math.min(...valid.map(p=>p[1])),hi=Math.max(...valid.map(p=>p[1]));
  const pad=(hi-lo)*.08||.5;lo-=pad;hi+=pad;
  const start=Math.min(...valid.map(p=>p[0])),end=Math.max(...valid.map(p=>p[0]),start+.01),x=t=>55+(t-start)/(end-start)*600,y=v=>170-(v-lo)/(hi-lo)*145;
  let path='',segment=false;
  for(const [t,v] of series){if(!Number.isFinite(t)||!Number.isFinite(v)){segment=false;continue;}path+=(segment?'L':'M')+x(t).toFixed(2)+','+y(v).toFixed(2);segment=true;}
  const ticks=[0,1,2,3,4].map(i=>{const yy=25+i*145/4,v=hi-i*(hi-lo)/4;return `<line x1="55" x2="655" y1="${yy}" y2="${yy}" class="chart-grid"/><text x="49" y="${yy+4}" text-anchor="end">${v.toFixed(unit==='°C'?2:0)}</text>`;}).join('');
  const xticks=[0,1,2,3,4,5].map(i=>`<text x="${55+i*120}" y="190" text-anchor="middle">${(start+(end-start)*i/5).toFixed(1)}</text>`).join('');
  return `<article class="signal-chart"><div class="section-heading"><h3>${esc(title)}</h3><span class="muted">${esc(unit)}</span></div><svg viewBox="0 0 680 215" role="img" aria-label="${esc(title)} theo thời gian"><title>${esc(title)} · dữ liệu gốc đã lưu</title>${ticks}${xticks}<path d="${path}" fill="none" stroke="${color}" stroke-width="1.6"/><text x="355" y="211" text-anchor="middle">Thời gian (giây)</text></svg></article>`;
}

function waveformPanel(r){
  if(!r.raw_available)return `<section class="panel"><h2>Biểu đồ phiên đo</h2><p>Raw gốc đã hết hạn hoặc không còn đủ. Kết quả đã lưu vẫn được giữ.</p></section>`;
  const state=S.waveform?.result_id===r._id?S.waveform:null;
  if(!state)return `<section class="panel"><h2>Biểu đồ phiên đo</h2><p role="status">Đang tải dữ liệu đúng phiên…</p></section>`;
  if(state.error)return `<section class="panel"><h2>Biểu đồ phiên đo</h2><p role="alert">${esc(state.error)}</p><button class="secondary" data-action="retry-waveform">Tải lại biểu đồ</button></section>`;
  const w=state.data,filtered=S.plotMode!=='raw'&&w.filtered?.length;
  const selected=r.quality?.selected_window;
  const from=filtered&&!S.plotFull?(selected?.start_seconds??.75):0;
  const until=filtered&&!S.plotFull?(selected?.end_seconds??(w.count/w.sample_rate_hz-.75)):w.count/w.sample_rate_hz;
  const ir=filtered?w.filtered.map(p=>[p.t,p.ir_ac]):w.ir.map((v,i)=>[i/w.sample_rate_hz,v]);
  const red=filtered?w.filtered.map(p=>[p.t,p.red_ac]):w.red.map((v,i)=>[i/w.sample_rate_hz,v]);
  const visible=points=>points.filter(p=>p[0]>=from&&p[0]<=until);
  return `<section class="panel waveform-panel"><h2>Biểu đồ và chi tiết phiên đo</h2><p class="muted"><code>${esc(w.session_id)}</code> · ${w.count} cặp · ${w.sample_rate_hz} Hz</p><div class="plot-toolbar"><div class="segmented-control"><button data-action="plot-mode" data-mode="filtered" aria-pressed="${Boolean(filtered)}">Đã lọc · xem nhịp</button><button data-action="plot-mode" data-mode="raw" aria-pressed="${!filtered}">ADC gốc</button></div>${filtered?`<button class="text-button" data-action="plot-range">${S.plotFull?'Xem đoạn đánh giá':'Xem toàn phiên'}</button>`:''}</div><p class="fine">${filtered?esc(w.filter_label)+' · '+from.toFixed(2)+'–'+until.toFixed(2)+' giây. Chỉ lọc để hiển thị, giữ nguyên raw và kết quả đã lưu.':'ADC gốc có mức nền lớn; dao động nhịp nhỏ có thể bị nén trên thang toàn phiên.'}</p>
  <div class="signal-grid">${signalChart('Tín hiệu IR',visible(ir),'#3979d9',filtered?'AC (ADC)':'ADC')}${signalChart('Tín hiệu RED',visible(red),'#d95475',filtered?'AC (ADC)':'ADC')}${signalChart('Nhiệt độ bề mặt',w.temperatures.map(t=>[t.t,t.object_temp]),'#d88b25','°C')}${signalChart('Nhiệt độ cảm biến / môi trường',w.temperatures.map(t=>[t.t,t.ambient_temp]),'#6d63c9','°C')}</div>
  <label class="sample-inspector">Xem giá trị theo mẫu<input id="waveform-cursor" type="range" min="0" max="${w.count-1}" value="0" step="1"><output id="waveform-readout">0.00 s · IR ${w.ir[0]} · RED ${w.red[0]}</output></label>
  <p class="fine">Nhiệt độ hiển thị trung vị từ các lần đọc đã lưu, kèm cảnh báo khi chưa đạt kiểm tra ổn định. Đây là nhiệt độ bề mặt, không thay thế thân nhiệt; trạng thái đánh giá kỹ thuật đã lưu được giữ nguyên.</p></section>`;
}

async function ensureWaveform(){
  const r=visibleWaveformResult();
  if(!S.showCharts||!r||!r.raw_available||S.waveform?.result_id===r._id||S.waveformLoading===r._id)return;
  const epoch=S.epoch,patient=S.patient?._id,visit=S.visit?._id,id=r._id;
  S.waveformLoading=id;
  let value;
  try{const res=await api('results/'+encodeURIComponent(id)+'/waveform');value={result_id:id,data:res.waveform};}
  catch(e){value={result_id:id,error:e.message};}
  if(epoch!==S.epoch||patient!==S.patient?._id||visit!==S.visit?._id||visibleWaveformResult()?._id!==id){if(S.waveformLoading===id)S.waveformLoading=null;return;}
  S.waveform=value;S.waveformLoading=null;render();
}

function historyRow(row){
  const metric=(key,digits=1)=>{const d=readingDisplay(row,key);return d.value!==null?d.value.toFixed(digits):'—';};
  const missing=[['bpm','nhịp mạch'],['spo2','SpO₂'],['surface_temperature','nhiệt độ']].filter(([key])=>!row.metrics?.[key]?.technical_valid).map(([,name])=>name);
  const observedTemp=readingDisplay(row,'surface_temperature').observed;
  const missingNames=observedTemp?missing.filter(name=>name!=='nhiệt độ'):missing;
  const label=observedTemp?[missingNames.length?'Thiếu '+missingNames.join(', '):'', 'Nhiệt độ chưa ổn định'].filter(Boolean).join(' · '):!missing.length?'Đủ ba chỉ số':missing.length===3?'Tín hiệu chưa đạt':'Thiếu '+missing.join(', ');
  const chosen=selectedResult()?._id===row._id;
  return `<button class="session-row ${chosen?'selected':''}" data-action="select-result" data-id="${esc(row._id)}" aria-pressed="${chosen}"><span class="session-identity"><span class="session-marker">${icon(chosen?'chart':'visit')}</span><span><strong>${date(row.computed_at)}</strong><small><code>${esc(row.session_id)}</code> · r${row.revision}</small><span class="session-quality">${esc(label)}${chosen?' · Đang xem':''}</span></span></span><span class="session-value rose"><small>Nhịp mạch</small><strong>${metric('bpm')}<em>bpm</em></strong></span><span class="session-value violet"><small>SpO₂</small><strong>${metric('spo2')}<em>%</em></strong></span><span class="session-value peach"><small>Bề mặt</small><strong>${metric('surface_temperature',2)}<em>°C</em></strong></span><span class="session-arrow" aria-hidden="true">›</span></button>`;
}

function results(){
  const r=selectedResult();
  const scope=JSON.stringify([S.patient?._id,S.visit?._id]);
  if(S.resultPageScope!==scope){S.resultPageScope=scope;S.resultPage=0;}
  const pages=Math.max(1,Math.ceil(S.results.length/5));
  S.resultPage=Math.max(0,Math.min(pages-1,S.resultPage));
  const start=S.resultPage*5,rows=S.results.slice(start,start+5);
  return `${heading('NHẬT KÝ QUA TỪNG LẦN ĐO','Kết quả & lịch sử','Chọn từng phiên đo để xem kết quả và biểu đồ đã lưu.')}${!S.patient?empty('Chưa chọn thành viên','Mở hồ sơ rồi chọn một lần theo dõi.',primary('Mở hồ sơ','go-people')):`${selectedStrip()}
    <section class="panel result-selector"><label>Lần theo dõi<select id="result-visit"><option value="">Chọn lần theo dõi đã lưu</option>${S.visits.map(v=>`<option value="${v._id}" ${S.visit?._id===v._id?'selected':''}>${esc(v.reason)} · ${date(v.created_at)}</option>`).join('')}</select></label>${S.visit?`<button class="secondary" data-action="go-visit-detail">Mở lượt & đo lại</button>`:''}</section>
    ${S.results.length?`<section class="panel" id="result-history-panel" tabindex="-1"><h2>Các kết quả đã lưu (${S.results.length})</h2><p class="muted">5 kết quả mỗi trang. Bấm một phiên để tới ngay thông số và đồ thị.</p><div class="result-history">${rows.map(historyRow).join('')}</div><nav class="result-pagination" aria-label="Phân trang kết quả"><span class="muted">${start+1}–${start+rows.length} / ${S.results.length} kết quả · Trang ${S.resultPage+1}/${pages}</span><div class="actions"><button class="secondary" data-action="result-page" data-page="${S.resultPage-1}" ${S.resultPage===0?'disabled':''}>← Trước</button><button class="secondary" data-action="result-page" data-page="${S.resultPage+1}" ${S.resultPage===pages-1?'disabled':''}>Sau →</button></div></nav></section>`:''}
    ${r?`<section id="result-detail" class="result-detail" tabindex="-1" aria-label="Chi tiết phiên đo đã chọn">${resultCards(r)}<section class="panel"><h2>Thông tin phiên đang xem</h2><dl class="info-list"><dt>Đánh giá kỹ thuật</dt><dd>${esc(OUTCOME_LABEL[r.outcome]||r.outcome)}</dd><dt>Tính lúc</dt><dd>${date(r.computed_at)}</dd><dt>Phiên raw</dt><dd><code>${esc(r.session_id)}</code></dd><dt>Thuật toán</dt><dd><code>${esc(r.algorithm_version)}</code></dd></dl>${r.rejection_reasons?.length?`<p class="muted">Ghi chú kỹ thuật: ${r.rejection_reasons.map(esc).join(' · ')}</p>`:''}</section>${waveformPanel(r)}<p class="fine">SpO₂ chưa hiệu chuẩn. Nhiệt độ bề mặt không thay thế thân nhiệt.</p></section>`:empty('Chưa có kết quả cho lượt này','Chọn lần theo dõi đã lưu hoặc mở lần theo dõi để đo.',primary('Mở lần theo dõi','go-visits'))}`}`;
}

function devices(){
  const devList=S.devices;
  return `${heading('PHẦN CỨNG & TRẠNG THÁI THỰC TẾ','Thiết bị','Kiểm tra trạng thái đã được thiết bị xác nhận; không suy từ broker MQTT rằng ESP32 sẵn sàng.')}
  ${!S.controlEnabled?'<div class="device-banner">'+icon('device')+'<div><h2>Điều khiển đo trên collector đang tắt</h2><p>Chế độ vận hành hiện đặt <code>MEASUREMENT_CONTROL_ENABLED=false</code>. Cần bật cờ và hoàn tất firmware HOME_ASSESSMENT / tài khoản thật trước khi đo qua web.</p></div></div>':''}
  <div class="panel">
    <div class="section-heading"><h2>Danh sách thiết bị trong không gian gia đình</h2><button type="button" class="text-button" data-action="refresh-devices">Làm mới</button></div>
    ${devList.length?`<div class="device-list-cards">${devList.map(d=>`<article class="device-status-card"><div class="section-heading"><strong>${esc(d._id)}</strong><span class="pill ${d.ready_for_request?'ok':'neutral'}">${d.ready_for_request?'Sẵn sàng':d.busy?'Đang bận':'Chưa sẵn sàng'}</span></div><dl class="info-list"><dt>Chế độ</dt><dd>${esc(d.mode||'—')} (v${esc(d.protocol_version)})</dd><dt>Quan sát cuối</dt><dd>${d.observed_at?date(d.observed_at)+' ('+d.age_seconds+'s)': 'Chưa có quan sát'}</dd><dt>Đồng hồ</dt><dd>${d.clock_synced?'Đã đồng bộ':'Chưa xác nhận'}</dd><dt>Khóa hiện tại</dt><dd>${esc(d.lease_state)}</dd></dl>${d.readiness_reasons.length?`<p class="muted small-p">${d.readiness_reasons.map(r=>esc(DEVICE_REASON[r]||r)).join(' · ')}</p>`:''}<div class="actions"><button type="button" class="secondary" data-action="probe-device" data-id="${esc(d._id)}">Kiểm tra thiết bị (Query)</button>${S.demo?`<button type="button" class="text-button" data-action="sim-device" data-sim="probe_ready">Mô phỏng thiết bị phản hồi sẵn sàng</button>`:''}</div></article>`).join('')}</div>`
    :empty('Chưa có thiết bị nào được đăng ký','Quản trị viên đăng ký thiết bị HOME_ASSESSMENT qua công cụ quản trị gia đình.')}
  </div>
  <div class="feature-grid top-gap">${[['ESP32','Bộ điều khiển','Kết nối Wi-Fi/TLS, lưu manifest bền vững và truyền dữ liệu MQTT.'],['MAX30102','Tín hiệu quang học','Thu RED/IR 100 Hz trong ~15 giây để ước tính nhịp mạch và SpO₂.'],['MLX90614','Nhiệt độ bề mặt','Ghi nhận nhiệt độ vật thể, tách khỏi thân nhiệt tham chiếu.']].map(([title,tag,text])=>`<article class="panel device-card"><span class="mini-icon blue">${icon('device')}</span><span class="eyebrow">${tag}</span><h2>${title}</h2><p>${text}</p></article>`).join('')}</div>`;
}

function render(){
  const view=S.ctx?S.view:'login',changed=S.renderedView!==view;S.renderedView=view;
  $('#app').innerHTML=S.ctx?shell():login();
  document.title=`An Tâm · ${S.ctx?nav.find(n=>n[0]===S.view)[1]:'Theo dõi sức khỏe gia đình'}`;
  if(changed)window.scrollTo(0,0);
  if(S.ctx&&S.showCharts&&visibleWaveformResult())queueMicrotask(ensureWaveform);
  if(S.ctx&&!S.familyLoaded&&!S.familyLoading)queueMicrotask(()=>loadFamily().then(()=>{if(S.ctx)render();}).catch(e=>notify(e.message,true)));
  if(S.ctx&&S.view==='results'&&S.patient&&S.familyHistory?.patient_id!==S.patient._id&&!S.historyLoading)queueMicrotask(()=>loadFamilyHistory().then(()=>{if(S.view==='results')render();}).catch(e=>notify(e.message,true)));
}

async function ensureQuestionnaire(version='respiratory-intake-draft-v1'){
  if(S.questionnaire?.questionnaire_version===version)return S.questionnaire;
  const seq=S.seq,epoch=S.epoch,data=await api('questionnaire?version='+encodeURIComponent(version));
  if(seq===S.seq&&epoch===S.epoch)S.questionnaire=data.questionnaire;return data.questionnaire;
}

async function loadDevices(assessmentId=S.visit?._id){
  const epoch=S.epoch;
  const q=assessmentId?('?assessment_id='+encodeURIComponent(assessmentId)):'';
  const data=await api('devices'+q);
  if(epoch!==S.epoch)return;
  S.devices=data.devices||[];S.controlEnabled=Boolean(data.control_enabled);
  if(!S.selectedDevice&&S.devices.length)S.selectedDevice=S.devices[0]._id;
}

async function ensureDeviceReady(id){
  const epoch=S.epoch,patient=S.patient?._id,visit=S.visit?._id;
  const same=()=>epoch===S.epoch&&patient===S.patient?._id&&visit===S.visit?._id&&id===(S.selectedDevice||S.devices[0]?._id);
  S.checkingDevice=true;render();
  try{
    if(S.demo){
      await loadDevices(visit);
      if(!S.devices.find(d=>d._id===id)?.ready_for_request)throw new Error('Trong phiên minh họa, chọn mô phỏng thiết bị phản hồi sẵn sàng trước.');
      return;
    }
    notify('Đang tự kiểm tra ESP32 trước khi tạo yêu cầu đo…');
    const sent=await api('devices/'+encodeURIComponent(id)+'/probe','POST',{});
    const end=Date.now()+22000;
    while(Date.now()<end){
      if(!same())throw new Error('Hồ sơ, lượt hoặc thiết bị đã đổi. Chưa tạo yêu cầu đo.');
      await loadDevices(visit);
      if(!same())throw new Error('Thông tin đã đổi trong lúc kiểm tra thiết bị.');
      const device=S.devices.find(d=>d._id===id);
      if(device?.pending_query?.command_id===sent.query.command_id&&device.pending_query.state==='responded'){
        if(device.ready_for_request)return;
        throw new Error(device.readiness_reasons.map(r=>DEVICE_REASON[r]||r).join(' · ')||'Thiết bị chưa sẵn sàng.');
      }
      render();await new Promise(resolve=>setTimeout(resolve,600));
    }
    throw new Error('ESP32 chưa phản hồi kiểm tra. Kiểm tra nguồn/mạng rồi bấm Đo lại; chưa tạo yêu cầu đo.');
  }finally{S.checkingDevice=false;if(same())render();}
}

async function loadPeople(){const epoch=S.epoch;const data=await api('patients?query='+encodeURIComponent(S.query));if(epoch===S.epoch)S.people=data.patients;}

async function loadPatient(id){
  Object.assign(S,{resultId:null,waveform:null,waveformLoading:null});
  const seq=++S.seq;
  const [p,v]=await Promise.all([api('patients/'+id),api('visits?patient_id='+id)]);
  if(seq!==S.seq||!S.ctx)return;
  Object.assign(S,{patient:p.patient,visits:v.visits,visit:null,evaluation:null,draft:null,visitStep:'edit',requests:[],results:[],visitOp:op(),saveOp:null,submitOp:null,measureOp:null});
  render();
}

async function loadVisit(id,targetView=null,{keepDraft=false}={}){
  if(S.visit?._id!==id)Object.assign(S,{resultId:null,waveform:null,waveformLoading:null});
  const seq=++S.seq,patient=S.patient?._id;
  const [vd,md,rd]=await Promise.all([api('visits/'+id),api('measurements?assessment_id='+id),api('results?assessment_id='+id)]);
  if(seq!==S.seq||patient!==S.patient?._id||!S.ctx)return;
  await ensureQuestionnaire(vd.visit.questionnaire_version);
  await loadDevices(id);
  if(seq!==S.seq||patient!==S.patient?._id||!S.ctx)return;
  S.visit=vd.visit;S.evaluation=vd.evaluation;S.requests=md.requests||[];S.results=rd.results||[];
  S.visits=S.visits.map(x=>x._id===vd.visit._id?vd.visit:x);
  if(!keepDraft||vd.visit.status!=='draft'){initDraft(vd.visit);if(vd.visit.status==='draft'&&!keepDraft)S.visitStep='edit';}
  if(targetView)S.view=targetView;
  render();
}

function openPatient(edit=false){
  S.dialog=edit?{...S.patient}:null;S.dialogOp=op();const form=$('#patient-form');form.reset();$('#patient-error').textContent='';
  $('#dialog-title').textContent=edit?'Chỉnh sửa hồ sơ':'Thêm thành viên gia đình';
  if(edit){form.elements.name.value=S.patient.display_name;form.elements.birth_mode.value=S.patient.birth?.precision||'unknown';if(S.patient.birth)form.elements[S.patient.birth.precision].value=S.patient.birth.value;form.elements.consent.checked=S.patient.consent.granted;}
  birthVisibility();$('#patient-dialog').showModal();form.elements.name.focus();
}

function birthVisibility(){
  const f=$('#patient-form'),mode=f.elements.birth_mode.value;
  $('#birth-year-label').hidden=mode!=='year';$('#birth-date-label').hidden=mode!=='date';
  f.elements.year.required=mode==='year';f.elements.date.required=mode==='date';
  const year=new Date().getFullYear();f.elements.year.min=year-130;f.elements.year.max=year;f.elements.date.max=todayVnDate();
}

function openConfirm(title,message,onConfirm){
  $('#confirm-title').textContent=title;$('#confirm-message').textContent=message;
  S.confirmAction=onConfirm;$('#confirm-dialog').showModal();
}

async function saveDraft(){
  const v=S.visit;if(!v||v.status!=='draft'||!S.draft)return;
  const onset=draftOnsetPayload();
  pruneDraftAnswers();
  const body={expected_version:v.version,operation_id:S.saveOp||(S.saveOp=op()),reason:S.draft.reason,onset,notes:S.draft.notes,answers:S.draft.answers};
  const res=await api('visits/'+v._id,'PATCH',body);
  S.visit=res.visit;S.evaluation=res.evaluation;S.visits=S.visits.map(x=>x._id===res.visit._id?res.visit:x);
  initDraft(res.visit);
  notify('Đã lưu nháp đánh giá (v'+res.visit.version+').');
  render();
}

async function guarded(button,action){
  if(S.busy)return;S.busy=true;if(button)button.disabled=true;
  try{await action();}
  catch(e){notify(e.message,true);}
  finally{S.busy=false;if(button?.isConnected)button.disabled=false;}
}

document.addEventListener('click',event=>{
  const b=event.target.closest('[data-action]');if(!b)return;const action=b.dataset.action;
  if(FAMILY_ACTIONS.has(action))return;
  if(S.busy&&!['menu','close-dialog','close-confirm'].includes(action))return;
  if(action==='close-dialog'){$('#patient-dialog').close();return;}
  if(action==='close-confirm'){S.confirmAction=null;$('#confirm-dialog').close();return;}
  if(action==='accept-confirm'){const fn=S.confirmAction;S.confirmAction=null;$('#confirm-dialog').close();if(fn)guarded(b,fn);return;}
  if(action==='menu'){const opened=$('#navigation').classList.toggle('open');b.setAttribute('aria-expanded',String(opened));return;}
  if(action==='new-patient'){openPatient();return;}if(action==='edit-patient'){openPatient(true);return;}
  if(action==='new-visit-panel'){S.intakeMode=false;S.showCharts=false;S.seq++;Object.assign(S,{resultId:null,waveform:null,waveformLoading:null,visit:null,evaluation:null,draft:null,requests:[],results:[],visitStep:'edit',visitOp:op()});render();return;}
  if(action==='back-to-edit'){S.visitStep='edit';render();return;}
  if(action==='open-results'){S.view='results';render();return;}
  if(action==='select-result'){const target=filteredFamilyRows().find(r=>r._id===b.dataset.id);if(!target)return;if(target.assessment_id&&target.assessment_id!==S.visit?._id){guarded(b,async()=>{await loadVisit(target.assessment_id,'results');S.resultId=target._id;S.showCharts=false;S.waveform=null;S.waveformLoading=null;render();$('#result-detail')?.scrollIntoView({block:'start',behavior:'auto'});$('#result-detail')?.focus({preventScroll:true});});return;}S.resultId=b.dataset.id;S.showCharts=false;S.waveform=null;S.waveformLoading=null;render();const detail=$('#result-detail');detail?.scrollIntoView({block:'start',behavior:'auto'});detail?.focus({preventScroll:true});return;}
  if(action==='result-page'){const page=Number(b.dataset.page),pages=Math.ceil(filteredFamilyRows().length/5);if(!Number.isInteger(page)||page<0||page>=pages)return;S.resultPage=page;render();const history=$('#result-history-panel');history?.scrollIntoView({block:'start',behavior:'auto'});history?.focus({preventScroll:true});return;}
  if(action==='retry-waveform'){S.waveform=null;S.waveformLoading=null;render();return;}
  if(action==='plot-mode'){S.plotMode=b.dataset.mode;render();return;}
  if(action==='plot-range'){S.plotFull=!S.plotFull;render();return;}
  if(action==='go-visit-detail'){S.view='visits';render();return;}
  if(action==='set-tristate'){
    if(!S.draft)return;const qid=b.dataset.qid,val=b.dataset.val;
    S.draft.answers[qid]=val==='unknown'?{type:'unknown',value:null}:{type:'boolean',value:val==='yes'};
    pruneDraftAnswers();S.draft.dirty=true;S.saveOp=op();S.submitOp=op();render();return;
  }
  if(action==='clear-answer'){
    if(!S.draft)return;delete S.draft.answers[b.dataset.qid];
    pruneDraftAnswers();S.draft.dirty=true;S.saveOp=op();S.submitOp=op();render();return;
  }
  if(action==='confirm-cancel-visit'){
    openConfirm('Hủy lần theo dõi','Lượt này sẽ chuyển sang trạng thái đã hủy và giữ nguyên dữ liệu đã lưu để đối chiếu. Bạn chắc chắn muốn hủy?',async()=>{
      const res=await api('visits/'+S.visit._id+'/cancel','POST',{expected_version:S.visit.version});
      S.visit=res.visit;S.evaluation=res.evaluation;S.visits=S.visits.map(x=>x._id===res.visit._id?res.visit:x);
      initDraft(res.visit);notify('Đã hủy lần theo dõi.');render();
    });return;
  }
  if(action==='navigate'||['go-people','go-visits'].includes(action)){
    S.view=action==='navigate'?b.dataset.view:action.slice(3)==='people'?'people':'visits';
    render();$('#main').focus();
    if(S.view==='devices'||S.view==='home')guarded(null,async()=>{await loadDevices();render();});
    return;
  }
  guarded(b,async()=>{
    if(action==='demo'){const data=await api('demo','POST',{});Object.assign(S,{ctx:data.context,csrf:data.csrf,demo:data.demo,controlEnabled:data.control_enabled});await Promise.all([loadPeople(),ensureQuestionnaire(),loadDevices()]);render();}
    if(action==='logout'){await api('logout','POST',{});clearSession();notify('Đã đăng xuất và dọn thông tin trên màn hình.');}
    if(action==='select-patient'){await loadPatient(b.dataset.id);}
    if(action==='clear-patient'){S.familyHistory=null;S.dateFrom='';S.dateTo='';S.seq++;Object.assign(S,{resultId:null,waveform:null,waveformLoading:null,patient:null,visits:[],visit:null,evaluation:null,draft:null,requests:[],results:[],visitOp:null});render();}
    if(action==='clear-search'){S.query='';await loadPeople();render();}
    if(action==='refresh-patient'){await loadPatient(S.patient._id);}
    if(action==='refresh-devices'){await loadDevices();render();}
    if(action==='open-visit'){await loadVisit(b.dataset.id,'visits');}
    if(action==='refresh-visit'&&S.visit){await loadVisit(S.visit._id,null,{keepDraft:S.visit.status==='draft'&&S.draft?.dirty});}
    if(action==='save-draft'){try{await saveDraft();}catch(e){if($('#draft-error'))$('#draft-error').textContent=e.message;else throw e;}}
    if(action==='review-draft'){
      try{
        if(!S.draft.reason.trim())throw new Error('Vui lòng nhập lý do đến trước khi kiểm tra lại.');
        await saveDraft();S.visitStep='review';render();
      }catch(e){if($('#draft-error'))$('#draft-error').textContent=e.message;else throw e;}
    }
    if(action==='submit-visit'){
      try{
        const res=await api('visits/'+S.visit._id+'/submit','POST',{expected_version:S.visit.version,operation_id:S.submitOp||(S.submitOp=op())});
        S.visit=res.visit;S.evaluation=res.evaluation;S.visits=S.visits.map(x=>x._id===res.visit._id?res.visit:x);
        await loadVisit(res.visit._id,'visits');notify('Đã xác nhận hoàn tất khai báo. Có thể kiểm tra thiết bị và bắt đầu đo.');
      }catch(e){if($('#submit-error'))$('#submit-error').textContent=e.message;else throw e;}
    }
    if(action==='probe-device'){
      const id=b.dataset.id||S.selectedDevice||S.devices[0]?._id;if(!id)return;
      await api('devices/'+encodeURIComponent(id)+'/probe','POST',{});
      await loadDevices();render();notify('Đã gửi yêu cầu kiểm tra thiết bị. Chờ thiết bị phản hồi...');
    }
    if(action==='start-measurement'){
      const id=S.selectedDevice||S.devices[0]?._id;if(!id)throw new Error('Chưa chọn thiết bị đo.');
      try{
        await ensureDeviceReady(id);
        const res=await api('measurements','POST',{assessment_id:S.visit._id,device_id:id,operation_id:S.measureOp||(S.measureOp=op())});
        S.measureOp=op();await loadVisit(S.visit._id,'visits');notify('Đã tạo yêu cầu đo cho '+S.patient.display_name+'.');
      }catch(e){if($('#measure-error'))$('#measure-error').textContent=e.message;throw e;}
      finally{S.checkingDevice=false;}
    }
    if(action==='cancel-measurement'){
      await api('measurements/'+encodeURIComponent(b.dataset.id)+'/cancel','POST',{});
      await loadVisit(S.visit._id,'visits');notify('Đã gửi yêu cầu hủy. Đang chờ xác nhận từ thiết bị.');
    }
    if(action==='sim-device'){
      const simAction=b.dataset.sim;
      const active=S.requests.find(r=>!TERMINAL_REQ.has(r.state))||S.requests[0];
      await api('demo/device/simulate','POST',{action:simAction,request_id:active?active._id:null});
      if(S.visit)await loadVisit(S.visit._id,'visits');else{await loadDevices();render();}
    }
  });
});

document.addEventListener('input',event=>{
  const t=event.target;
  if(t.id==='waveform-cursor'){
    const w=S.waveform?.data,i=Number(t.value);
    if(w&&$('#waveform-readout'))$('#waveform-readout').textContent=`${(i/w.sample_rate_hz).toFixed(2)} s · IR ${w.ir[i]} · RED ${w.red[i]}`;
    return;
  }
  if(!S.draft)return;
  if(t.closest('#draft-form')){
    if(t.name==='reason')S.draft.reason=t.value;
    else if(t.name==='notes')S.draft.notes=t.value;
    else if(t.name==='onset_date')S.draft.onsetDate=t.value;
    else if(t.name==='onset_instant')S.draft.onsetInstant=t.value;
    else if(t.classList.contains('q-text')){
      const qid=t.dataset.qid;
      if(t.value.trim())S.draft.answers[qid]={type:'text',value:t.value};
      else delete S.draft.answers[qid];
    }
    S.draft.dirty=true;S.saveOp=op();S.submitOp=op();
    const badge=$('#draft-dirty-badge');if(badge)badge.classList.add('show');
  }
});

document.addEventListener('change',event=>{
  const t=event.target;
  if(t.name==='birth_mode')birthVisibility();
  if(t.id==='result-visit'){
    if(t.value)guarded(null,()=>loadVisit(t.value,'results'));
    else{S.visit=null;S.results=[];S.requests=[];S.resultId=null;S.waveform=null;S.waveformLoading=null;render();}
  }
  if(t.id==='measure-device'){S.selectedDevice=t.value;S.measureOp=op();render();}
  if(S.draft&&t.closest('#draft-form')){
    if(t.name==='onset_mode'){S.draft.onsetMode=t.value;S.draft.dirty=true;S.saveOp=op();S.submitOp=op();render();}
    if(t.classList.contains('q-choice')){
      const qid=t.dataset.qid;
      if(!t.value)delete S.draft.answers[qid];
      else if(t.value==='unknown')S.draft.answers[qid]={type:'unknown',value:null};
      else S.draft.answers[qid]={type:'choice',value:t.value};
      pruneDraftAnswers();S.draft.dirty=true;S.saveOp=op();S.submitOp=op();render();
    }
  }
});

document.addEventListener('submit',event=>{
  const form=event.target;if(['routine-form','reminder-form','journal-form'].includes(form.id))return;event.preventDefault();if(!form.reportValidity())return;
  const button=$('button[type="submit"],button:not([type])',form);
  guarded(button,async()=>{
    if(form.id==='login-form'){
      try{
        if(button)button.textContent='Đang đăng nhập…';
        const data=await api('login','POST',{login:form.elements.login.value,password:form.elements.password.value});
        form.reset();Object.assign(S,{ctx:data.context,csrf:data.csrf,demo:false,controlEnabled:data.control_enabled,loadingData:true});render();
        notify('Đã đăng nhập. Đang tải hồ sơ và thiết bị…');
        try{await Promise.all([loadPeople(),ensureQuestionnaire(),loadDevices()]);}
        finally{S.loadingData=false;render();}
      }catch(e){if(!S.ctx){form.elements.password.value='';if(button)button.textContent='Đăng nhập';$('#login-error').textContent=e.message;}else throw e;}
    }
    if(form.id==='search-form'){S.query=form.elements.query.value.trim();await loadPeople();render();}
    if(form.id==='patient-form'){
      const mode=form.elements.birth_mode.value,birth=mode==='unknown'?null:{precision:mode,value:mode==='year'?Number(form.elements.year.value):form.elements.date.value};
      const data={display_name:form.elements.name.value,birth,consent_granted:form.elements.consent.checked};
      try{
        if(S.dialog){data.expected_version=S.dialog.version;await api('patients/'+S.dialog._id,'PATCH',data);await loadPeople();await loadPatient(S.dialog._id);}
        else{data.operation_id=S.dialogOp;const row=await api('patients','POST',data);S.query='';await loadPeople();await loadPatient(row.patient._id);}
        $('#patient-dialog').close();form.reset();notify('Hồ sơ đã được lưu.');
      }catch(e){if($('#patient-dialog').open)$('#patient-error').textContent=e.message;}
    }
    if(form.id==='visit-form'){
      const p=S.patient;
      try{
        const row=await api('visits','POST',{patient_id:p._id,expected_patient_version:p.version,confirmed:form.elements.confirmed.checked,reason:form.elements.reason.value,operation_id:S.visitOp||(S.visitOp=op())});
        await loadPatient(p._id);await loadVisit(row.visit._id,'visits');notify('Đã tạo lượt nháp. Mời tiếp tục khai triệu chứng và bảng hỏi.');
      }catch(e){if($('#visit-error'))$('#visit-error').textContent=e.message;}
    }
  });
});

document.addEventListener('toggle',event=>{if(event.target.classList?.contains('intake-collapse'))S.intakeOpen=event.target.open;},true);
document.addEventListener('keydown',event=>{if(event.key==='Escape'&&$('#navigation')?.classList.contains('open')){$('#navigation').classList.remove('open');const menu=$('[data-action="menu"]');menu.setAttribute('aria-expanded','false');menu.focus();}});

// Family workflow: preferences are server-side; no health data is stored locally.
const FAMILY_ACTIONS=new Set(['family-mode','toggle-focus','trend-key','clear-dates','family-member','refresh-family-history','reminder-snooze','reminder-done','export-history','privacy-request','approve-deletion','deletion-status','jump-journal']);
Object.assign(S,{familyMembers:[],familyLoaded:false,familyLoading:false,familyOffset:0,familyHistory:null,
  historyLoading:null,dateFrom:'',dateTo:'',trendKey:'bpm',showCharts:false,focusMode:true,intakeMode:false,
  familyPage:0,deletionJob:null});
nav.push(['reminders','Lịch nhắc đo','visit'],['help','Hiểu kết quả','shield'],['privacy','Dữ liệu & quyền','shield']);

function familyNow(){return new Date(Date.now()+S.familyOffset);}
function localDay(value){return new Date(new Date(value).getTime()+7*3600000).toISOString().slice(0,10);}
function dueReminders(){
  const now=familyNow(),shifted=new Date(now.getTime()+7*3600000),day=shifted.toISOString().slice(0,10);
  const weekday=(shifted.getUTCDay()+6)%7,hm=shifted.toISOString().slice(11,16);
  return S.familyMembers.filter(p=>{const r=p.family_reminder;return r?.enabled&&r.weekdays.includes(weekday)&&hm>=r.time&&
    r.acknowledged_date!==day&&(!r.snoozed_until||new Date(r.snoozed_until)<=now)&&
    (!p.last_measurement_at||localDay(p.last_measurement_at)!==day);});
}

async function loadFamily(force=false){
  if(!S.ctx||S.familyLoading||S.familyLoaded&&!force)return;
  const epoch=S.epoch;S.familyLoading=true;
  try{const d=await api('family');if(epoch!==S.epoch)return;
    S.familyMembers=d.members||[];S.familyLoaded=true;S.familyOffset=new Date(d.server_time).getTime()-Date.now();
  }finally{S.familyLoading=false;}
}
async function loadFamilyHistory(force=false){
  const pid=S.patient?._id;if(!pid||S.historyLoading===pid||S.familyHistory?.patient_id===pid&&!force)return;
  const epoch=S.epoch;S.historyLoading=pid;
  try{const data=await api('family/'+pid+'/history');if(epoch===S.epoch&&pid===S.patient?._id)S.familyHistory=data;}
  finally{if(S.historyLoading===pid)S.historyLoading=null;}
}
function memberCards(){
  return `<section class="panel family-members"><div class="section-heading"><h2>Hôm nay, ai cần theo dõi?</h2><button class="text-button" data-action="new-patient">+ Thêm thành viên</button></div>
  ${!S.familyLoaded?'<p role="status">Đang tải thành viên…</p>':S.familyMembers.length?`<div class="member-card-grid">${S.familyMembers.map(p=>`<button class="member-card ${S.patient?._id===p._id?'selected':''}" data-action="family-member" data-id="${esc(p._id)}"><span class="person-avatar">${esc(p.display_name[0])}</span><strong>${esc(p.display_name)}</strong><span>${esc(birth(p))}</span><small>Lần đo gần nhất: ${p.last_measurement_at?date(p.last_measurement_at):'Chưa có lần đo hoàn tất'}</small><b>Chọn để theo dõi →</b></button>`).join('')}</div><p class="fine">Các hồ sơ hiện có trong phạm vi tài khoản · tối đa 100 thành viên.</p>`:empty('Chưa có thành viên','Thêm hồ sơ để bắt đầu nhật ký gia đình.')}</section>`;
}
function reminderBanner(){
  const due=dueReminders();if(!due.length)return '';
  return `<aside class="reminder-banner" aria-label="Lịch nhắc đo đến giờ">${icon('visit')}<div><strong>Đến giờ theo dõi: ${due.map(p=>esc(p.display_name)).join(', ')}</strong><p>Lời nhắc theo thói quen bạn đặt, không phải cảnh báo sức khỏe.</p>${due.map(p=>`<div class="actions"><span>${esc(p.display_name)}</span><button class="text-button" data-action="family-member" data-id="${esc(p._id)}">Mở đo</button><button class="text-button" data-action="reminder-snooze" data-id="${esc(p._id)}">Để sau 15 phút</button><button class="text-button" data-action="reminder-done" data-id="${esc(p._id)}">Bỏ nhắc hôm nay</button></div>`).join('')}</div></aside>`;
}

const familyBaseHome=home;
home=()=>familyBaseHome().replace('<section class="welcome-card family-hero">',memberCards()+'<section class="welcome-card family-hero">');

function recentFamilyVisits(){return S.visits.length?`<section class="panel top-gap"><h2>Tiếp tục hoặc xem lần theo dõi đã có</h2><div class="visit-rows">${S.visits.slice(0,5).map(v=>`<button class="visit-row" data-action="open-visit" data-id="${esc(v._id)}"><span><strong>${esc(v.reason)}</strong><small>${date(v.created_at)}</small></span><span class="pill neutral">${esc(VISIT_STATUS[v.status]||v.status)}</span></button>`).join('')}</div><p class="fine">5 lần theo dõi gần nhất. Các phiên đã có kết quả cũng xem được trong Kết quả & lịch sử.</p></section>`:'';}
function routineForm(){return `<section class="panel"><div class="mode-picker"><button class="${!S.intakeMode?'primary':'secondary'}" data-action="family-mode" data-mode="routine">Đo định kỳ</button><button class="${S.intakeMode?'primary':'secondary'}" data-action="family-mode" data-mode="intake">Ghi nhận tình trạng</button></div><h2>Đo định kỳ cùng ${esc(S.patient.display_name)}</h2><p class="muted">Không cần bảng hỏi hô hấp. Có thể để trống ghi chú và chuẩn bị đo ngay.</p><form id="routine-form"><label>Mục đích<input name="reason" maxlength="500" value="Đo định kỳ"></label><details class="optional-context"><summary>Thêm hoàn cảnh đo (tùy chọn)</summary><label>Thời điểm<select name="time_of_day"><option value="">Chưa ghi nhận</option><option value="morning">Buổi sáng</option><option value="afternoon">Buổi chiều</option><option value="evening">Buổi tối</option></select></label><label>Hoàn cảnh<select name="activity"><option value="">Chưa ghi nhận</option><option value="resting">Đang nghỉ</option><option value="after_activity">Sau vận động</option><option value="other">Khác</option></select></label><label>Cảm nhận / ghi chú<textarea name="note" maxlength="500" rows="2"></textarea></label></details><label class="check-label"><input name="confirmed" type="checkbox" required>Đã chọn đúng ${esc(S.patient.display_name)} · mã …${esc(S.patient._id.slice(-8))}</label><button type="submit" class="primary" ${!S.patient.consent?.granted||S.patient.status!=='active'?'disabled':''}>Chuẩn bị đo định kỳ →</button><p class="fine">Bước này chỉ tạo lần theo dõi; thiết bị chỉ nhận lệnh khi bạn bấm bắt đầu đo.</p></form></section>`;}

function focusedGuide(req){
  const instructions={created:['Đang chuẩn bị yêu cầu','Giữ thiết bị kết nối, chưa cần bấm nút.'],dispatched:['Đang gửi lệnh','Chờ ESP32 xác nhận, không gửi yêu cầu lần nữa.'],accepted:['Thiết bị đã nhận yêu cầu','Đặt tay thoải mái, chuẩn bị cố định ngón tay.'],waiting_confirmation:['Cố định tay, rồi bấm nút','Đặt ngón tay lên MAX30102, hướng cảm biến nhiệt vào da. Khi đèn xanh dương nháy kép, bấm ngắn nút rời GPIO33 bằng tay còn lại.'],waiting_contact:['Giữ yên để kiểm tra tiếp xúc','Không nhấc tay. Thiết bị sẽ bắt đầu khi tiếp xúc đủ ổn định.'],acquiring:['Đang thu tín hiệu — giữ yên tay','Một cửa sổ thu kéo dài khoảng 15 giây. Nếu phải thu lại, thời gian có thể dài hơn. Chờ tiếng báo thu xong.'],uploading:['Đã thu xong — có thể nhấc tay','Giữ thiết bị có nguồn và mạng trong khi gửi dữ liệu.'],analyzing:['Đang lưu và phân tích','Dữ liệu đã thu đang được kiểm tra; chờ kết quả xuất hiện.'],reconciling:['Đang xác minh trạng thái','Chưa tạo yêu cầu mới hoặc ngắt nguồn khi chưa rõ kết quả.']};
  const [title,desc]=instructions[req.state]||['Theo dõi tiến trình','Giữ thiết bị kết nối.'];
  return `<section class="measurement-coach" aria-live="polite"><span class="mini-icon blue">${icon('pulse')}</span><div><span class="eyebrow">ĐANG ĐO CHO ${esc(S.patient.display_name)}</span><h2>${esc(title)}</h2><p>${esc(desc)}</p></div></section>`;
}
const familyBaseVisits=visits;
visits=()=>{
  let html=familyBaseVisits();
  if(S.patient&&!S.visit){
    if(!S.intakeMode)return heading('NHẬT KÝ GIA ĐÌNH','Lần theo dõi','Chọn cách theo dõi phù hợp hôm nay.')+selectedStrip()+routineForm()+recentFamilyVisits();
    return `<div class="mode-picker"><button class="secondary" data-action="family-mode" data-mode="routine">Đo định kỳ</button><button class="primary" data-action="family-mode" data-mode="intake">Ghi nhận tình trạng</button></div>`+html;
  }
  const active=S.requests.find(r=>!TERMINAL_REQ.has(r.state));
  if(active){
    const coach=focusedGuide(active);
    if(S.focusMode)return heading('THEO DÕI TRÊN THIẾT BỊ','Một lần đo, tập trung hơn.','Giữ đúng thành viên và làm theo hướng dẫn của thiết bị.')+selectedStrip()+`<div class="section-heading"><span>Mã hồ sơ …${esc(S.patient._id.slice(-8))}</span><button class="text-button" data-action="toggle-focus">Xem toàn bộ lần theo dõi</button></div>`+coach+focusedMeasurementPanel(active);
    html=html.replace('<div class="visit-workspace">',coach+'<button class="text-button" data-action="toggle-focus">Mở màn hình đo tập trung</button><div class="visit-workspace">');
  }
  return html;
};

function journalPanel(){
  const v=S.visit;if(!v||v.active_request_id)return '';
  const j=v.family_journal||{},a=v.answers||{};
  const tod=j.time_of_day??a.time_of_day?.value??'',activity=j.activity??a.activity_context?.value??'',note=j.note??a.self_note?.value??v.notes??'';
  return `<section class="panel journal-panel"><h2>Nhật ký lần theo dõi</h2><p class="muted">Có thể bổ sung sau đo; ghi chú không thay đổi chỉ số hoặc kết quả đã lưu.</p><form id="journal-form"><div class="onset-grid"><label>Thời điểm<select name="time_of_day">${[['','Chưa ghi nhận'],['morning','Buổi sáng'],['afternoon','Buổi chiều'],['evening','Buổi tối']].map(([k,l])=>`<option value="${k}" ${tod===k?'selected':''}>${l}</option>`).join('')}</select></label><label>Hoàn cảnh<select name="activity">${[['','Chưa ghi nhận'],['resting','Đang nghỉ'],['after_activity','Sau vận động'],['other','Khác']].map(([k,l])=>`<option value="${k}" ${activity===k?'selected':''}>${l}</option>`).join('')}</select></label></div><label>Cảm nhận / ghi chú<textarea name="note" maxlength="1000" rows="3">${esc(note)}</textarea></label><button class="secondary" type="submit">Lưu nhật ký</button></form></section>`;
}
function focusedMeasurementPanel(req){
  return `<section class="panel"><div class="section-heading"><h2>Tiến trình trên thiết bị</h2><span class="pill blue-pill">${esc(REQUEST_STATE_LABEL[req.state]||req.state)}</span></div>${progressSteps(req)}${req.cancel_requested?'<p class="inline-note">Đã gửi yêu cầu hủy; đang chờ xác nhận từ thiết bị.</p>':`<button class="secondary danger-btn" data-action="cancel-measurement" data-id="${esc(req._id)}">Hủy yêu cầu đo</button>`}</section><details class="panel top-gap"><summary>Thiết bị và chi tiết kỹ thuật</summary>${measurementPanel()}</details>${S.demo?`<section class="panel top-gap"><h2>Mô phỏng · dữ liệu giả</h2><div class="actions"><button class="secondary" data-action="sim-device" data-sim="step_next">Tiến 1 bước trạng thái</button><button class="secondary" data-action="sim-device" data-sim="complete_good">Hoàn tất đo tín hiệu tốt</button></div></section>`:''}`;
}
function completedMeasurementPanel(req,r){
  return `<section class="panel completed-summary"><div class="section-heading"><div><span class="eyebrow">KẾT QUẢ ĐÃ LƯU</span><h2>${date(r.computed_at)}</h2></div><span class="pill ${r.outcome==='usable'?'ok':'neutral'}">${esc(OUTCOME_LABEL[r.outcome]||r.outcome)}</span></div>${resultCards(r)}<p class="fine">Dấu — là chưa đủ dữ liệu/chất lượng, không phải giá trị 0. Nhiệt độ là nhiệt độ bề mặt.</p><div class="actions"><button class="primary" data-action="new-visit-panel">Đo định kỳ mới</button>${['partial','quality_failed'].includes(r.outcome)?`<button class="secondary" data-action="start-measurement" ${S.controlEnabled?'':'disabled'}>Đo lại phiên chưa đạt</button>`:''}<button class="secondary" data-action="jump-journal">Thêm ghi chú</button><button class="text-button" data-action="open-results">Xem lịch sử</button></div></section>${chartDetails(r)}${journalPanel()}<details class="panel top-gap"><summary>Thông tin kỹ thuật và các lần thử (${S.requests.length})</summary>${progressSteps(req)}<dl class="info-list"><dt>Yêu cầu</dt><dd>${esc(req._id)}</dd><dt>Phiên raw</dt><dd>${esc(r.session_id)}</dd><dt>Thuật toán</dt><dd>${esc(r.algorithm_version)}</dd></dl>${S.requests.map(a=>`<p>${date(a.created_at)} · ${esc(REQUEST_STATE_LABEL[a.state]||a.state)} · ${esc(a.device_reason||'')}</p>`).join('')}</details>`;
}
const familyBaseMeasurementPanel=measurementPanel;
measurementPanel=()=>{
  const req=S.requests[0],result=S.results.find(r=>r.is_current&&r.assignment_current&&r.selected_for_assessment)||S.results[0];
  if(req&&TERMINAL_REQ.has(req.state)&&result?.request_id===req._id)return completedMeasurementPanel(req,result);
  let html=familyBaseMeasurementPanel();
  if(S.visit?.questionnaire_version==='family-routine-v1')html=html.replace('1. Ghi nhận tình trạng','1. Đo định kỳ').replace('2. Đã xác nhận thông tin','2. Đúng thành viên');
  return html+(S.requests[0]&&TERMINAL_REQ.has(S.requests[0].state)?journalPanel():'');
};

function chartDetails(r){return `<details class="panel chart-details" id="chart-details" ${S.showCharts?'open':''}><summary>Xem biểu đồ tín hiệu & nhiệt độ</summary><p class="fine">Dành cho khi bạn muốn xem kỹ chất lượng tín hiệu.</p>${waveformPanel(r)}</details>`;}

function filteredFamilyRows(){
  const rows=S.patient&&S.familyHistory?.patient_id===S.patient._id?S.familyHistory.results:S.results;
  return (rows||[]).filter(r=>{const d=r.computed_at?localDay(r.computed_at):'';return (!S.dateFrom||d>=S.dateFrom)&&(!S.dateTo||d<=S.dateTo);});
}
function trendPanel(){
  const rows=filteredFamilyRows().slice().sort((a,b)=>new Date(a.computed_at)-new Date(b.computed_at));
  const key=S.trendKey,unit=key==='bpm'?'bpm':key==='spo2'?'%':'°C';
  const points=rows.map(r=>({r,t:new Date(r.computed_at).getTime(),v:r.metrics?.[key]?.technical_valid&&Number.isFinite(r.metrics[key].value)?r.metrics[key].value:null}));
  const valid=points.filter(p=>p.v!==null&&Number.isFinite(p.t));let graph='';
  if(valid.length){
    let lo=Math.min(...valid.map(p=>p.v)),hi=Math.max(...valid.map(p=>p.v));const pad=(hi-lo)*.15||1;lo-=pad;hi+=pad;
    const first=Math.min(...points.map(p=>p.t)),last=Math.max(...points.map(p=>p.t)),x=t=>60+(last===first?280:(t-first)/(last-first)*560),y=v=>180-(v-lo)/(hi-lo)*145;
    let path='',connected=false;
    for(const p of points){if(p.v===null){connected=false;continue;}path+=(connected?'L':'M')+x(p.t).toFixed(2)+','+y(p.v).toFixed(2);connected=true;}
    graph=`<svg class="trend-svg" viewBox="0 0 660 230" role="img" aria-label="Lịch sử ${esc(key)} theo ngày">${[0,1,2,3,4].map(i=>`<line class="chart-grid" x1="60" x2="620" y1="${35+i*145/4}" y2="${35+i*145/4}"/><text x="52" y="${39+i*145/4}" text-anchor="end">${(hi-i*(hi-lo)/4).toFixed(1)}</text>`).join('')}<path d="${path}" fill="none" stroke="#3979d9" stroke-width="2"/>${valid.map(p=>`<circle cx="${x(p.t)}" cy="${y(p.v)}" r="4" fill="#3979d9"><title>${esc(date(p.r.computed_at))}: ${p.v.toFixed(1)} ${unit}</title></circle>`).join('')}<text x="60" y="208">${esc(date(valid[0].r.computed_at))}</text><text x="620" y="224" text-anchor="end">${esc(date(valid.at(-1).r.computed_at))}</text><text x="330" y="18" text-anchor="middle">${unit} · các phiên đã lưu</text></svg>`;
  }else graph='<p class="muted">Chưa có giá trị đạt kiểm tra kỹ thuật cho chỉ số này trong khoảng ngày đã chọn.</p>';
  return `<section class="panel"><div class="section-heading"><h2>Thay đổi qua các lần đo</h2><span>${rows.length} phiên trong khoảng đã chọn</span></div><div class="segmented-control">${[['bpm','Nhịp mạch'],['spo2','SpO₂'],['surface_temperature','Nhiệt độ']].map(([k,l])=>`<button data-action="trend-key" data-key="${k}" aria-pressed="${key===k}">${l}</button>`).join('')}</div>${graph}<p class="fine">Chỉ nối các số đạt kiểm tra kỹ thuật, ngắt đường tại phiên thiếu chất lượng. ${rows.length-valid.length} phiên không có số đủ điều kiện cho chỉ số này. Nhiệt độ trung vị chưa ổn định vẫn xem được trong chi tiết, không dùng nối đường. Biểu đồ không phân loại sức khỏe.</p></section>`;
}

function familyResults(){
  const rows=filteredFamilyRows(),candidate=selectedResult(),r=rows.some(row=>row._id===candidate?._id)?candidate:null,scope=JSON.stringify([S.patient?._id,S.dateFrom,S.dateTo]);
  if(S.resultPageScope!==scope){S.resultPageScope=scope;S.resultPage=0;}
  const pages=Math.max(1,Math.ceil(rows.length/5));S.resultPage=Math.max(0,Math.min(S.resultPage,pages-1));
  const start=S.resultPage*5;
  return `${heading('NHẬT KÝ GIA ĐÌNH','Kết quả & lịch sử','Xem lại từng phiên của một thành viên, không so sánh số đo giữa nhiều người.')}${!S.patient?empty('Chọn thành viên trước','Chọn người thân để xem nhật ký và lịch sử.',primary('Chọn thành viên','go-people')):selectedStrip()+`<section class="panel"><div class="actions"><label>Từ ngày<input id="family-date-from" type="date" value="${esc(S.dateFrom)}"></label><label>Đến ngày<input id="family-date-to" type="date" value="${esc(S.dateTo)}"></label><button class="text-button" data-action="clear-dates">Xóa bộ lọc ngày</button><button class="secondary" data-action="refresh-family-history">Tải lại lịch sử</button></div>${S.familyHistory?.truncated?'<p class="inline-note">Đang hiển thị tối đa 100 lần theo dõi / 500 kết quả gần nhất, không phải toàn bộ lịch sử.</p>':''}${S.historyLoading?'<p role="status">Đang tải lịch sử thành viên…</p>':''}</section>${trendPanel()}<section class="panel" id="result-history-panel" tabindex="-1"><h2>Các kết quả đã lưu (${rows.length})</h2><p class="muted">5 kết quả mỗi trang. Bấm phiên để tới ngay thông số và đồ thị.</p><div class="result-history">${rows.slice(start,start+5).map(historyRow).join('')||'<p>Chưa có phiên trong khoảng ngày đã chọn.</p>'}</div><nav class="result-pagination" aria-label="Phân trang kết quả"><span>Trang ${S.resultPage+1}/${pages} · ${rows.length?start+1:0}–${Math.min(start+5,rows.length)} / ${rows.length}</span><div class="actions"><button class="secondary" data-action="result-page" data-page="${S.resultPage-1}" ${S.resultPage===0?'disabled':''}>← Trước</button><button class="secondary" data-action="result-page" data-page="${S.resultPage+1}" ${S.resultPage===pages-1?'disabled':''}>Sau →</button></div></nav></section>${r?`<section id="result-detail" class="result-detail" tabindex="-1"><div class="section-heading"><h2>Phiên đang xem · ${date(r.computed_at)}</h2><button class="secondary" data-action="export-history">Xuất lịch sử thành viên</button></div>${resultCards(r)}<p class="fine">${esc(r.session_id)} · ${esc(OUTCOME_LABEL[r.outcome]||r.outcome)}</p>${journalPanel()}${chartDetails(r)}<details class="panel"><summary>Thông tin kỹ thuật của phiên</summary><dl class="info-list"><dt>Phiên raw</dt><dd>${esc(r.session_id)}</dd><dt>Thuật toán</dt><dd>${esc(r.algorithm_version)}</dd><dt>Ghi chú kỹ thuật</dt><dd>${(r.rejection_reasons||[]).map(esc).join(' · ')||'Không có'}</dd></dl></details></section>`:empty('Chọn một phiên để xem chi tiết','Các chỉ số và biểu đồ sẽ hiện ngay tại đây.')}`}`;
}
results=familyResults;

function remindersPage(){
  const p=S.patient,r=p?.family_reminder||{enabled:false,time:'08:00',weekdays:[0,1,2,3,4,5,6]};
  return heading('THEO THÓI QUEN CỦA BẠN','Lịch nhắc đo','Lời nhắc nhẹ nhàng theo từng thành viên. Không tự khởi động đo hoặc phát còi trên ESP32.')+`<div class="inline-note">Lời nhắc chỉ xuất hiện khi đang đăng nhập và mở website này. Đóng trang hoặc tắt máy sẽ không nhận được nhắc. Giờ Việt Nam (UTC+7).</div>`+(!p?empty('Chọn thành viên để đặt lịch','Mỗi người có thể có giờ và ngày đo riêng.',primary('Chọn thành viên','go-people')):selectedStrip()+`<section class="panel"><form id="reminder-form"><label class="check-label"><input name="enabled" type="checkbox" ${r.enabled?'checked':''}>Bật nhắc cho ${esc(p.display_name)}</label><label>Giờ nhắc<input name="time" type="time" required value="${esc(r.time)}"></label><fieldset class="weekday-picker"><legend>Ngày trong tuần</legend>${['T2','T3','T4','T5','T6','T7','CN'].map((d,i)=>`<label><input type="checkbox" name="weekday" value="${i}" ${r.weekdays.includes(i)?'checked':''}>${d}</label>`).join('')}</fieldset><button type="submit" class="primary">Lưu lịch nhắc</button></form><p class="fine">Có thể để sau 15 phút hoặc bỏ nhắc trong ngày. Khi đã có lần đo hoàn tất hôm nay, lời nhắc hôm nay được ẩn.</p></section>`);
}
function helpPage(){return heading('HIỂU ĐỂ SỬ DỤNG ĐÚNG','Hiểu kết quả','Một vài giải thích ngắn trước khi xem các con số.')+`<div class="feature-grid">${[['Nhịp mạch · bpm','Ước tính số nhịp mỗi phút từ dao động tín hiệu quang học. Tay chuyển động hoặc tiếp xúc không đều có thể khiến không báo số.'],['SpO₂ · %','Ước tính từ tín hiệu RED và IR, chưa hiệu chuẩn như thiết bị y tế. Một con số hiển thị không tự chứng minh độ chính xác.'],['Nhiệt độ bề mặt · °C','MLX90614 đọc nhiệt độ vùng da hướng vào cảm biến. Không phải thân nhiệt và không dùng riêng để kết luận sốt.']].map(([title,body])=>`<article class="panel"><h2>${title}</h2><p>${body}</p></article>`).join('')}</div><section class="panel top-gap"><h2>Vì sao có dấu — hoặc “chưa ổn định”?</h2><p>Dấu — nghĩa là thiếu dữ liệu hoặc chưa đạt kiểm tra chất lượng; không phải chỉ số bằng 0. Nhiệt độ trung vị có thể vẫn hiện để ghi nhận, kèm cảnh báo khi các lần đọc dao động.</p><h3>Cách làm một lần đo dễ lặp lại</h3><p>Đặt thiết bị chắc chắn, giữ ngón tay thoải mái và cố định, hướng cảm biến nhiệt vào cùng vùng da; sau đó bấm nút khi thiết bị yêu cầu. Không ép chặt hoặc di chuyển tay trong lúc thu.</p><h3>Phạm vi của An Tâm</h3><p>Lưu chỉ số, hoàn cảnh và lịch sử để tiện xem lại hoặc trao đổi với nhân viên y tế. Không chẩn đoán, kê thuốc, kết luận khỏe mạnh hoặc tự điều chỉnh điều trị dựa vào các số này.</p></section>`;}
function privacyPage(){
  const p=S.patient,request=p?.family_privacy_request;
  return heading('BẠN BIẾT DỮ LIỆU ĐƯỢC DÙNG THẾ NÀO','Dữ liệu & quyền','Quản lý bản ghi theo dõi của thành viên đang chọn.')+`<section class="panel"><h2>Ai có thể xem?</h2><p>Tài khoản operator và admin thuộc cùng không gian được phép xem các hồ sơ trong không gian đó. Hiện chưa có quyền riêng cho từng thành viên hoặc tính năng chia sẻ công khai.</p><p>Bạn đang đăng nhập: <strong>${esc(S.ctx.login)}</strong> · ${S.ctx.role==='admin'?'Admin: quản lý và phê duyệt yêu cầu xóa':'Operator: theo dõi, xuất lịch sử và gửi yêu cầu xóa'}.</p><p>Đổi người phải chọn lại hồ sơ. Đăng xuất khi dùng máy chung; ứng dụng không lưu hồ sơ vào localStorage.</p></section>`+(!p?empty('Chọn thành viên','Chọn người cần xuất hoặc yêu cầu xóa dữ liệu.',primary('Chọn thành viên','go-people')):selectedStrip()+`<section class="panel"><h2>Xuất lịch sử</h2><p>Tải JSON gồm hồ sơ, các lần theo dõi và kết quả trong phạm vi lịch sử trả về. Bản đã tải nằm trên máy của bạn và ứng dụng không thể thu hồi.</p><button class="secondary" data-action="export-history">Xuất lịch sử của ${esc(p.display_name)}</button></section><section class="panel top-gap"><h2>Yêu cầu xóa dữ liệu</h2><p>Gửi yêu cầu để admin xem xét. Gửi yêu cầu chưa xóa dữ liệu; việc xóa sau phê duyệt cần tác vụ nền và hoàn tất đối soát thiết bị.</p>${request?.state==='requested'?'<p class="inline-note">Đã ghi nhận yêu cầu xóa, đang chờ admin.</p>':'<button class="secondary danger-btn" data-action="privacy-request">Gửi yêu cầu xóa hồ sơ & lịch sử</button>'}${request?.state==='requested'&&S.ctx.role==='admin'?'<button class="secondary danger-btn" data-action="approve-deletion">Phê duyệt chuyển sang chờ xóa</button>':''}</section>`)+`${S.deletionJob?`<section class="panel top-gap"><h2>Yêu cầu đang xử lý</h2><p>Mã ${esc(S.deletionJob.job_id||S.deletionJob._id)} · trạng thái ${esc(S.deletionJob.state)}. ${S.deletionJob.lifecycle_enabled?'Tác vụ nền đang bật; chưa coi là xóa xong cho đến khi trạng thái done.':'Tác vụ nền xóa đang tắt. Dữ liệu chưa được xóa.'}</p><button class="secondary" data-action="deletion-status">Kiểm tra trạng thái</button></section>`:''}`;
}

const familyBaseShell=shell;
shell=()=>{
  const original=S.view,extra={reminders:remindersPage,help:helpPage,privacy:privacyPage};
  // The existing shell delegates only its original five views. Replace the known
  // device content for extra pages, while leaving the sidebar/current heading intact.
  let html=familyBaseShell();
  if(extra[original])html=html.replace(devices(),extra[original]());
  html=html.replace('<main id="main" class="main-content" tabindex="-1">','<main id="main" class="main-content" tabindex="-1">'+reminderBanner());
  return html;
};

const familyBaseLoadPatient=loadPatient;
loadPatient=async id=>{Object.assign(S,{familyHistory:null,dateFrom:'',dateTo:'',showCharts:false,intakeMode:false});await familyBaseLoadPatient(id);if(S.patient?._id===id){const found=S.familyMembers.some(p=>p._id===id);S.familyMembers=found?S.familyMembers.map(p=>p._id===id?{...p,...S.patient}:p):[...S.familyMembers,S.patient];}};
const familyBaseLoadVisit=loadVisit;
loadVisit=async(...args)=>{const before=S.requests[0]?.state;await familyBaseLoadVisit(...args);if(S.ctx&&S.requests[0]?.state==='completed'&&before!=='completed'){await loadFamily(true);S.familyHistory=null;}if(S.view==='results'){await loadFamilyHistory();render();}};
const familyBaseClearSession=clearSession;
clearSession=()=>{Object.assign(S,{familyMembers:[],familyLoaded:false,familyHistory:null,historyLoading:null,dateFrom:'',dateTo:'',deletionJob:null,showCharts:false});familyBaseClearSession();};

function downloadHistory(data){const blob=new Blob([JSON.stringify(data,null,2)],{type:'application/json;charset=utf-8'}),url=URL.createObjectURL(blob),a=document.createElement('a');a.href=url;a.download='antam-history-'+data.member._id+'.json';document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(url),1000);}

document.addEventListener('click',event=>{
  const b=event.target.closest('[data-action]');if(!b)return;const action=b.dataset.action;
  if(action==='family-mode'){S.intakeMode=b.dataset.mode==='intake';render();return;}
  if(action==='toggle-focus'){S.focusMode=!S.focusMode;render();return;}
  if(action==='jump-journal'){$('#journal-form')?.scrollIntoView({block:'center',behavior:'auto'});$('#journal-form textarea')?.focus();return;}
  if(action==='trend-key'){S.trendKey=b.dataset.key;render();return;}
  if(action==='clear-dates'){S.dateFrom='';S.dateTo='';S.resultPage=0;render();return;}
  if(action==='family-member')guarded(b,async()=>{await loadPatient(b.dataset.id);S.view='visits';render();});
  if(action==='refresh-family-history')guarded(b,async()=>{await loadFamilyHistory(true);render();});
  if(action==='reminder-snooze'||action==='reminder-done')guarded(b,async()=>{await api('family/'+b.dataset.id+'/reminder-action','POST',{action:action==='reminder-snooze'?'snooze':'done'});await loadFamily(true);if(S.patient?._id===b.dataset.id)S.patient=S.familyMembers.find(p=>p._id===b.dataset.id)||S.patient;render();notify(action==='reminder-snooze'?'Sẽ nhắc lại sau 15 phút khi trang còn mở.':'Đã bỏ nhắc hôm nay.');});
  if(action==='export-history'&&S.patient){const p=S.patient,epoch=S.epoch;openConfirm('Xuất lịch sử của '+p.display_name,'Bản JSON được tải về máy, gồm thông tin cá nhân và các bản ghi theo dõi. Chỉ lưu tại nơi bạn tin cậy.',async()=>{const d=await api('family/'+p._id+'/export','POST',{confirmed_patient_id:p._id});if(epoch===S.epoch&&S.patient?._id===p._id)downloadHistory(d.export);});}
  if(action==='privacy-request'&&S.patient){const p=S.patient;openConfirm('Gửi yêu cầu xóa của '+p.display_name,'Yêu cầu được lưu để admin xem xét. Bước này chưa xóa hồ sơ hoặc lịch sử.',async()=>{const d=await api('family/'+p._id+'/privacy-request','POST',{expected_version:p.version});if(S.patient?._id===p._id)S.patient=d.patient;await loadFamily(true);render();notify('Đã gửi yêu cầu. Dữ liệu chưa bị xóa.');});}
  if(action==='approve-deletion'&&S.patient){const p=S.patient;openConfirm('Phê duyệt yêu cầu xóa của '+p.display_name,'Hồ sơ sẽ chuyển sang chờ xóa và không còn trong danh sách hoạt động. Tác vụ nền có thể xóa vĩnh viễn khi được bật. Chỉ tiếp tục khi đã xác minh đúng người và không còn lần đo đang hoạt động.',async()=>{const d=await api('family/'+p._id+'/approve-deletion','POST',{confirmed_patient_id:p._id,expected_version:p.version});S.deletionJob=d;S.patient=null;S.visits=[];S.visit=null;S.results=[];S.requests=[];S.familyHistory=null;await loadFamily(true);render();});}
  if(action==='deletion-status'&&S.deletionJob)guarded(b,async()=>{const d=await api('deletions/'+(S.deletionJob.job_id||S.deletionJob._id));S.deletionJob={...d.job,lifecycle_enabled:d.lifecycle_enabled};render();});
});
document.addEventListener('change',event=>{const t=event.target;if(t.id==='family-date-from'||t.id==='family-date-to'){const from=t.id==='family-date-from'?t.value:S.dateFrom,to=t.id==='family-date-to'?t.value:S.dateTo;if(from&&to&&from>to){notify('Ngày bắt đầu phải trước hoặc bằng ngày kết thúc.',true);t.value=t.id==='family-date-from'?S.dateFrom:S.dateTo;return;}S.dateFrom=from;S.dateTo=to;S.resultPage=0;render();}});
document.addEventListener('toggle',event=>{if(event.target.id==='chart-details'){S.showCharts=event.target.open;if(S.showCharts)ensureWaveform();}},true);
document.addEventListener('submit',event=>{
  const form=event.target;if(!['routine-form','reminder-form','journal-form'].includes(form.id))return;
  event.preventDefault();if(!form.reportValidity())return;const button=form.querySelector('button[type="submit"]');
  guarded(button,async()=>{
    const p=S.patient,epoch=S.epoch;if(!p)return;
    if(form.id==='routine-form'){
      const answers={};for(const [name,id] of [['time_of_day','time_of_day'],['activity','activity_context']])if(form.elements[name].value)answers[id]={type:'choice',value:form.elements[name].value};
      if(form.elements.note.value.trim())answers.self_note={type:'text',value:form.elements.note.value.trim()};
      const d=await api('visits/routine','POST',{patient_id:p._id,expected_patient_version:p.version,confirmed:form.elements.confirmed.checked,reason:form.elements.reason.value.trim()||'Đo định kỳ',answers,operation_id:S.visitOp||(S.visitOp=op())});
      if(epoch!==S.epoch||S.patient?._id!==p._id)return;const routineOperation=S.visitOp;try{await loadPatient(p._id);await loadVisit(d.visit._id,'visits');}catch(e){if(epoch===S.epoch&&S.patient?._id===p._id)S.visitOp=routineOperation;throw e;}notify('Đã chuẩn bị lần đo định kỳ. Kiểm tra thành viên và bấm bắt đầu khi sẵn sàng.');
    }
    if(form.id==='reminder-form'){
      const weekdays=Array.from(form.querySelectorAll('[name="weekday"]:checked')).map(n=>Number(n.value));
      if(!weekdays.length)throw new Error('Chọn ít nhất một ngày trong tuần.');
      const d=await api('family/'+p._id+'/preferences','POST',{expected_version:p.version,reminder:{enabled:form.elements.enabled.checked,time:form.elements.time.value,weekdays}});
      if(epoch!==S.epoch||S.patient?._id!==p._id)return;S.patient=d.patient;await loadFamily(true);render();notify('Đã lưu lịch nhắc trên website.');
    }
    if(form.id==='journal-form'){
      const v=S.visit,d=await api('visits/'+v._id+'/journal','POST',{expected_version:v.version,entry:{time_of_day:form.elements.time_of_day.value,activity:form.elements.activity.value,note:form.elements.note.value}});
      if(epoch!==S.epoch||S.patient?._id!==p._id||S.visit?._id!==v._id)return;S.visit=d.visit;S.visits=S.visits.map(a=>a._id===d.visit._id?d.visit:a);S.familyHistory=null;render();notify('Đã lưu nhật ký; các chỉ số đã đo được giữ nguyên.');
    }
  });
});

setInterval(()=>{if(!S.ctx||S.busy||S.requests.some(r=>!TERMINAL_REQ.has(r.state)))return;const key=dueReminders().map(p=>p._id).join(',');if(key!==S.reminderDueKey&&!['INPUT','SELECT','TEXTAREA'].includes(document.activeElement?.tagName)){S.reminderDueKey=key;render();}},60000);


setInterval(async()=>{
  if(!S.ctx)return;
  try{await api('session');}
  catch(e){if(e.status===401){clearSession();notify('Phiên đã hết hạn. Vui lòng đăng nhập lại.',true);}else notify('Chưa kiểm tra được kết nối. Dữ liệu chưa lưu vẫn được giữ trên màn hình.',true);}
},30000);

setInterval(async()=>{
  if(!S.ctx||S.busy)return;
  const hasActiveReq=S.visit&&S.requests.some(r=>!TERMINAL_REQ.has(r.state));
  const hasPendingProbe=S.devices.some(d=>d.pending_query&&['pending','retry','inflight'].includes(d.pending_query.state));
  if((S.view==='visits'&&S.visit&&S.visit.status!=='draft'&&(hasActiveReq||hasPendingProbe))){
    try{await loadVisit(S.visit._id,null,{keepDraft:true});}catch{}
  }else if(S.view==='devices'&&hasPendingProbe){
    try{await loadDevices();render();}catch{}
  }
},3000);

(async()=>{
  try{
    const boot=await api('bootstrap');S.ready=boot.login_ready;S.controlEnabled=Boolean(boot.control_enabled);
    try{
      const d=await api('session');Object.assign(S,{ctx:d.context,csrf:d.csrf,demo:d.demo,controlEnabled:d.control_enabled});
      await Promise.all([loadPeople(),ensureQuestionnaire(),loadDevices()]);
    }catch(e){if(e.status!==401)notify(e.message,true);}
    render();
  }catch(e){render();notify(e.message,true);}
})();
