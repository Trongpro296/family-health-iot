// Behavioral checks of the real browser script with a small DOM/API harness.
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const source=fs.readFileSync(__dirname+'/public/app.js','utf8');
const listeners={},nodes={};let clock=0;
const context=vm.createContext({console,crypto:require('node:crypto').webcrypto,
  document:{querySelector:q=>nodes[q]||(nodes[q]={textContent:'',className:'',innerHTML:''}),
    addEventListener:(name,fn)=>{const previous=listeners[name];listeners[name]=previous?e=>{previous(e);fn(e);}:fn;}},window:{scrollTo(){}},
  setInterval(){},clearTimeout(){},queueMicrotask(){},
  setTimeout:(fn,ms)=>{clock+=ms;Promise.resolve().then(fn);return 1;},
  Date:class extends Date{static now(){return clock;}}});
vm.runInContext(source.slice(0,source.lastIndexOf('(async()=>{')),context);
vm.runInContext('render=()=>{};api=(...args)=>globalThis.fakeApi(...args);loadVisit=async()=>{};const originalGuard=guarded;guarded=(b,fn)=>{globalThis.actionDone=originalGuard(b,fn);};',context);
const run=s=>vm.runInContext(s,context);
function setup(){clock=0;run(`Object.assign(S,{ctx:{},view:'results',epoch:1,seq:1,busy:false,demo:false,controlEnabled:true,patient:{_id:'pat_a',display_name:'A'},visit:{_id:'asm_a'},devices:[{_id:'esp32-01'}],selectedDevice:'esp32-01',measureOp:null,results:[],resultId:null,waveform:null,waveformLoading:null,showCharts:true,familyMembers:[],familyHistory:null,dateFrom:'',dateTo:''});`);}
async function clickStart(){const button={dataset:{action:'start-measurement'},isConnected:true};listeners.click({target:{closest:()=>button}});await context.actionDone;}
(async()=>{
  setup();let polls=0,created=0,calls=[];
  context.fakeApi=async(path,method)=>{
    calls.push(path);
    if(path.endsWith('/probe'))return {query:{command_id:'cmd_new'}};
    if(path.startsWith('devices?')){polls++;return {control_enabled:true,devices:[{_id:'esp32-01',pending_query:{command_id:'cmd_new',state:polls===1?'pending':'responded'},ready_for_request:polls>1}]};}
    if(path==='measurements'&&method==='POST'){created++;return {request:{_id:'req_new'}};}
    throw Error(path);
  };
  await clickStart();assert.equal(created,1);assert.equal(polls,2);assert.equal(calls.at(-1),'measurements');
  setup();created=0;
  context.fakeApi=async path=>path.endsWith('/probe')?{query:{command_id:'cmd_busy'}}:{control_enabled:true,devices:[{_id:'esp32-01',pending_query:{command_id:'cmd_busy',state:'responded'},ready_for_request:false,readiness_reasons:['device_busy']}]};
  await clickStart();assert.equal(created,0);assert.match(nodes['#notice'].textContent,/đang phục vụ/);
  setup();let unexpected=0;
  context.fakeApi=async path=>{
    if(path.endsWith('/probe'))return {query:{command_id:'cmd_new'}};
    if(path==='measurements'){unexpected++;return {};}
    // An older observation is ready, but it is not the new query reply.
    return {control_enabled:true,devices:[{_id:'esp32-01',ready_for_request:true,pending_query:{command_id:'cmd_old',state:'responded'}}]};
  };
  await clickStart();assert.equal(unexpected,0);assert.match(nodes['#notice'].textContent,/chưa phản hồi/);
  setup();
  run(`S.visits=[{_id:'asm_a',reason:'test'}];S.results=[{_id:'res_new',session_id:'session_new',computed_at:null,metrics:{bpm:{technical_valid:true,value:82}},outcome:'partial',raw_available:true,is_current:true,assignment_current:true,selected_for_assessment:true},{_id:'res_old',session_id:'session_old',computed_at:null,metrics:{bpm:{technical_valid:true,value:75}},outcome:'partial',raw_available:true}];S.resultId='res_old';`);
  const html=run('results()');assert.match(html,/session_old/);assert.match(html,/session_new/);assert.match(html,/>75\.0</);assert.equal(run('selectedResult()._id'),'res_old');
  let resolve;
  context.fakeApi=()=>new Promise(r=>{resolve=r;});
  const pending=run('ensureWaveform()');
  run("S.patient={_id:'pat_b',display_name:'B'};S.waveform=null;");
  resolve({waveform:{session_id:'session_old'}});await pending;
  assert.equal(run('S.waveform'),null);
  setup();
  run(`globalThis.tempResult={_id:'res_temp',metrics:{surface_temperature:{value:null,technical_valid:false}},quality:{temperature:{object:{value:35.55001,count:15,stable:false}}},outcome:'partial'};`);
  const before=run('JSON.stringify(tempResult)');
  const tempHtml=run('resultCards(tempResult)');
  assert.match(tempHtml,/>35\.55</);assert.match(tempHtml,/Trung vị 15 lần đọc/);assert.match(tempHtml,/Chưa đạt kiểm tra ổn định/);
  assert.match(run('historyRow(tempResult)'),/Nhiệt độ chưa ổn định/);
  assert.equal(run('JSON.stringify(tempResult)'),before);
  run('tempResult.quality.temperature.object.value=null;');
  assert.equal(run("readingDisplay(tempResult,'surface_temperature').value"),null);
  run('tempResult.quality.temperature.object.value=35.5;tempResult.quality.temperature.object.count=0;');
  assert.equal(run("readingDisplay(tempResult,'surface_temperature').value"),null);
  assert.equal(run("readingDisplay(tempResult,'bpm').value"),null);
  const progress=run("progressSteps({state:'waiting_confirmation'})");
  assert.match(progress,/Cố định tay & bấm nút/);assert.match(progress,/Kiểm tra tiếp xúc/);assert.doesNotMatch(progress,/Chờ đặt tay/);
  assert.match(source,/dùng tay còn lại bấm ngắn nút rời GPIO33/);
  setup();
  run(`S.view='visits';S.questionnaire=null;S.devices=[];S.visit={_id:'asm_a',status:'completed',reason:'test'};
    S.requests=[{_id:'req_latest',state:'completed',device_id:'esp32-01'}];
    S.results=[{_id:'res_latest',request_id:'req_latest',session_id:'session_latest',raw_available:true,algorithm_version:'test',outcome:'partial',metrics:{}}];
    S.resultId='res_other';`);
  assert.equal(run('visibleWaveformResult()._id'),'res_latest');
  assert.match(run('measurementPanel()'),/Đang tải dữ liệu đúng phiên/);
  let waveCalls=0;
  context.fakeApi=async path=>{waveCalls++;assert.equal(path,'results/res_latest/waveform');return {waveform:{session_id:'session_latest',count:2,sample_rate_hz:100,ir:[100,110],red:[90,95],temperatures:[]}};};
  await run('ensureWaveform()');await run('ensureWaveform()');
  assert.equal(waveCalls,1);
  const inline=run('measurementPanel()');
  assert.match(inline,/Biểu đồ và chi tiết phiên đo/);assert.match(inline,/Tín hiệu IR/);assert.match(inline,/Tín hiệu RED/);assert.match(inline,/Nhiệt độ bề mặt/);
  run("S.requests.unshift({_id:'req_new',state:'waiting_confirmation'});");
  assert.equal(run('visibleWaveformResult()'),null);
  assert.doesNotMatch(run('measurementPanel()'),/Biểu đồ và chi tiết phiên đo/);
  setup();
  run(`S.visits=[];S.results=Array.from({length:11},(_,i)=>({_id:'page_res_'+i,session_id:'page_session_'+i,computed_at:null,metrics:{bpm:{technical_valid:true,value:70+i}},outcome:'partial',raw_available:false}));S.resultPageScope=null;`);
  let paged=run('results()');
  assert.equal((paged.match(/data-action="select-result"/g)||[]).length,5);
  assert.match(paged,/Trang 1\/3/);assert.doesNotMatch(paged,/data-id="page_res_5"/);
  const moves=[];
  nodes['#result-history-panel']={scrollIntoView(){moves.push('history');},focus(){}};
  nodes['#result-detail']={scrollIntoView(){moves.push('detail');},focus(){}};
  const click=(action,data={})=>listeners.click({target:{closest:()=>({dataset:{action,...data}})}});
  click('result-page',{page:'1'});paged=run('results()');
  assert.match(paged,/Trang 2\/3/);assert.match(paged,/data-id="page_res_5"/);assert.doesNotMatch(paged,/data-id="page_res_0"/);
  click('select-result',{id:'page_res_7'});
  assert.equal(run('selectedResult()._id'),'page_res_7');assert.equal(moves.at(-1),'detail');
  assert.match(run('resultCards(selectedResult())'),/>77\.0</);
  click('result-page',{page:'2'});paged=run('results()');
  assert.equal((paged.match(/data-action="select-result"/g)||[]).length,1);assert.match(paged,/Trang 3\/3/);
  click('result-page',{page:'3'});assert.equal(run('S.resultPage'),2);
  assert.equal(run('selectedResult()._id'),'page_res_7');
  run("S.patient={_id:'pat_other',display_name:'Other'};");run('results()');assert.equal(run('S.resultPage'),0);
  run('S.resultPage=20;');run('results()');assert.equal(run('S.resultPage'),2);
  setup();run('S.people=[];S.visits=[];S.devices=[];S.patient=null;');
  const familyHome=run('home()'),familyLogin=run('login()');
  assert.match(familyHome,/Mỗi thành viên/);assert.match(familyHome,/Chọn thành viên để đo/);
  assert.match(familyHome,/Theo dõi để hiểu hơn, không tự kết luận bệnh/);
  assert.match(familyLogin,/Không chẩn đoán, kê thuốc/);
  assert.match(run('people()'),/Thành viên gia đình/);
  assert.doesNotMatch(familyHome+familyLogin+run('people()'),/tiếp nhận|người đến/i);
  run(`S.patient={_id:'pat_a',display_name:'<img src=x>',birth:null};S.visit={_id:'asm_a',answers:{},onset:null,questionnaire_version:'test',version:1};S.evaluation={in_scope:true,ready_to_submit:true,missing_required:[],demo_attention_flags:[{label:'DEMO_TRIAGE_SHOULD_NOT_APPEAR'}]};S.questionnaire=null;`);
  assert.doesNotMatch(run('draftReview()'),/DEMO_TRIAGE_SHOULD_NOT_APPEAR/);
  assert.match(run('home()'),/&lt;img src=x&gt;/);
  setup();
  run(`S.familyOffset=Date.parse('2026-12-02T01:00:00Z');S.familyMembers=[{_id:'pat_a',display_name:'A',family_reminder:{enabled:true,time:'08:00',weekdays:[2]}}];`);
  assert.equal(run('dueReminders().length'),1);
  run("S.familyMembers[0].family_reminder.snoozed_until='2026-12-02T01:15:00Z';");
  assert.equal(run('dueReminders().length'),0);
  run("S.familyMembers[0].family_reminder.snoozed_until=null;S.familyMembers[0].family_reminder.acknowledged_date='2026-12-02';");
  assert.equal(run('dueReminders().length'),0);
  run("S.familyMembers[0].family_reminder.acknowledged_date=null;S.familyMembers[0].last_measurement_at='2026-12-02T00:30:00Z';");
  assert.equal(run('dueReminders().length'),0);
  run("S.familyMembers[0].last_measurement_at=null;S.familyMembers[0].family_reminder.enabled=false;");
  assert.equal(run('dueReminders().length'),0);
  setup();run(`S.familyHistory={patient_id:'pat_a',results:[{_id:'old',computed_at:'2026-12-01T12:00:00Z',metrics:{bpm:{technical_valid:true,value:80}}},{_id:'missing',computed_at:'2026-12-02T01:00:00Z',metrics:{bpm:{technical_valid:false,value:null}}},{_id:'new',computed_at:'2026-12-02T12:00:00Z',metrics:{bpm:{technical_valid:true,value:82}}}]};S.dateFrom='2026-12-02';S.dateTo='2026-12-02';`);
  assert.equal(run('filteredFamilyRows().length'),2);
  const trend=run('trendPanel()');assert.match(trend,/1 phiên không có số đủ điều kiện/);
  assert.doesNotMatch(trend,/NaN|undefined/);
  setup();run(`S.view='visits';S.visits=[];S.patient={_id:'pat_a',display_name:'A',consent:{granted:true},status:'active'};S.visit=null;S.intakeMode=false;`);
  assert.match(run('visits()'),/Không cần bảng hỏi hô hấp/);
  assert.match(run('chartDetails({_id:"r",raw_available:false})'),/id="chart-details" open/);
  run('S.showCharts=false;');assert.doesNotMatch(run('chartDetails({_id:"r",raw_available:false})'),/id="chart-details" open/);
  let routineBodies=[];
  run('loadPatient=async()=>{};loadVisit=async()=>{};S.visitOp=null;');
  context.fakeApi=async(path,method,body)=>{assert.equal(path,'visits/routine');routineBodies.push(body);if(routineBodies.length===1)throw Error('network');return {visit:{_id:'asm_routine'}};};
  const form={id:'routine-form',reportValidity:()=>true,querySelector:()=>({isConnected:false}),elements:{reason:{value:'Đo định kỳ'},time_of_day:{value:''},activity:{value:''},note:{value:''},confirmed:{checked:true}}};
  listeners.submit({target:form,preventDefault(){}});await context.actionDone;
  listeners.submit({target:form,preventDefault(){}});await context.actionDone;
  assert.equal(routineBodies.length,2);assert.equal(routineBodies[0].operation_id,routineBodies[1].operation_id);assert.equal(Object.keys(routineBodies[0].answers).length,0);
  setup();run('S.patient=null;S.familyHistory=null;S.results=[];');
  assert.match(run('results()'),/Chọn thành viên trước/);
  console.log('PASS: family forms/idempotent retry, reminders UTC+7/snooze, history dates/gaps, charts, patient and measurement isolation');
})().catch(e=>{console.error(e);process.exitCode=1;});
