"""HTTP/security/workflow integration on loopback and isolated fake MongoDB."""
import http.client,json,sys,threading,unittest
from pathlib import Path
from datetime import timedelta
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parent))
from server import create_server,Portal
from health_auth import token_id
from pymongo.errors import AutoReconnect

class PortalTests(unittest.TestCase):
    def test_telegram_routes_scoped_csrf_and_demo_isolation(self):
        self.demo();patient=self.patients()[0];base='/api/family/'+patient['_id']
        self.assertEqual(self.request(base+'/telegram')[1]['telegram']['state'],'unlinked')

        status,result,_=self.request(base+'/telegram-link','POST',{})
        self.assertEqual(status,200,result)
        self.assertTrue(result['telegram']['demo'])
        self.assertEqual(result['telegram']['url'],'')
        self.assertGreater(result['telegram']['qr']['size'],20)
        self.assertEqual(self.request(base+'/telegram-link','POST',{},extra={'X-CSRF-Token':'wrong'})[0],403)
        self.assertEqual(self.request(base+'/telegram-demo-confirm','POST',{})[0],200)
        current=self.request(base+'/telegram')[1]['telegram']
        self.assertEqual(current['state'],'linked')
        self.assertNotIn('chat_id',current)
        self.assertEqual(self.request(base+'/telegram-test','POST',{'confirmed_patient_id':'pat_'+'f'*32,'connection_version':current['connection_version']})[0],400)
        args={'confirmed_patient_id':patient['_id'],'connection_version':current['connection_version']}
        self.assertEqual(self.request(base+'/telegram-test','POST',args)[0],200)
        with patch.object(self.server.portal,'telegram',wraps=self.server.portal.telegram) as access:
            self.assertEqual(self.request('/api/family/pat_'+'f'*32+'/telegram')[0],404)
            access.assert_not_called()
        self.assertEqual(self.request(base+'/telegram-unlink','POST',args)[0],200)
        self.assertEqual(self.request(base+'/telegram')[1]['telegram']['state'],'unlinked')

    def test_telegram_production_adapter_scope_before_binding_and_test_message(self):
        import tempfile
        from unittest.mock import Mock
        from telegram_web import TelegramWeb
        from telegram_link import LinkStore
        row=self.demo();patient=self.patients()[0];base='/api/family/'+patient['_id']
        with tempfile.TemporaryDirectory() as directory:
            client=Mock();client.call.return_value={'message_id':123}
            self.server.portal._telegram=TelegramWeb(token='fake-private-token',bot_id=7,username='antam_family_bot',path=Path(directory)/'links.sqlite3',client=client)
            row['demo']=False
            status,data,_=self.request(base+'/telegram-link','POST',{})
            self.assertEqual(status,200,data)
            self.assertFalse(data['telegram']['demo'])
            self.assertNotIn('fake-private-token',json.dumps(data))
            store=LinkStore(Path(directory)/'links.sqlite3')
            with store.db:store.db.execute("UPDATE links SET state='linked',chat_id=456,user_id=456,confirmed=1")
            store.db.close()
            args={'confirmed_patient_id':patient['_id'],'connection_version':data['telegram']['connection_version']}
            self.assertEqual(self.request(base+'/telegram-demo-confirm','POST',{})[0],403)
            self.assertEqual(self.request(base+'/telegram-test','POST',args)[0],200)
            self.assertEqual(client.call.call_args.kwargs['chat_id'],456)
            other='/api/family/'+self.patients()[1]['_id']+'/telegram-test'
            self.assertEqual(self.request(other,'POST',args)[0],400)
            self.assertEqual(client.call.call_count,1)
            self.assertEqual(self.request(base+'/telegram-unlink','POST',args)[0],200)
            self.assertEqual(self.request(base+'/telegram')[1]['telegram']['state'],'unlinked')
    def test_delegated_auth_still_blocks_revoked_sessions(self):
        from unittest.mock import patch
        row=self.demo();api=row['api']
        with patch.object(api,'peek',wraps=api.peek) as duplicate:
            self.assertEqual(self.request('/api/patients')[0],200)
            duplicate.assert_not_called()
        api.records.db.auth_sessions.update_one({'_id':token_id(row['token'])},{'$set':{'revoked':True}})
        self.assertEqual(self.request('/api/patients')[0],401)
    @classmethod
    def setUpClass(cls):
        cls.server=create_server(0);cls.thread=threading.Thread(target=cls.server.serve_forever,daemon=True);cls.thread.start()
    @classmethod
    def tearDownClass(cls):cls.server.shutdown();cls.server.server_close();cls.thread.join()
    def setUp(self):
        self.server.portal=Portal();self.cookie='';self.csrf='';self.host=f'127.0.0.1:{self.server.server_port}'
    def request(self,path,method='GET',body=None,extra=None):
        headers={'Host':self.host}
        if self.cookie:headers['Cookie']=self.cookie
        if body is not None:headers.update({'Content-Type':'application/json','Origin':'http://'+self.host,'X-CSRF-Token':self.csrf})
        headers.update(extra or {})
        conn=http.client.HTTPConnection('127.0.0.1',self.server.server_port,timeout=15)
        conn.request(method,path,body=json.dumps(body) if body is not None else None,headers=headers)
        response=conn.getresponse();raw=response.read();out=dict(response.getheaders());status=response.status;conn.close()
        data=json.loads(raw) if 'application/json' in out.get('Content-Type','') else raw.decode('utf-8')
        return status,data,out
    def demo(self):
        status,data,headers=self.request('/api/demo','POST',{})
        self.assertEqual(status,200,data);self.cookie=headers['Set-Cookie'].split(';')[0];self.csrf=data['csrf']
        return next(iter(self.server.portal.sessions.values()))
    def patients(self):return self.request('/api/patients')[1]['patients']

    def routine(self,p,op='op_'+'a'*32):
        st,data,_=self.request('/api/visits/routine','POST',{'patient_id':p['_id'],'confirmed':True,'expected_patient_version':p['version'],'operation_id':op})
        self.assertEqual(st,200,data);return data['visit']

    def test_family_routine_no_questionnaire_idempotent_and_no_implicit_start(self):
        row=self.demo();p=self.patients()[0];v=self.routine(p)
        self.assertEqual(v['status'],'submitted');self.assertEqual(v['questionnaire_version'],'family-routine-v1')
        self.assertEqual(v['answers'],{});self.assertEqual(v['scope']['rules'],'not_applied')
        self.assertEqual(self.routine(p)['_id'],v['_id'])
        self.assertEqual(row['api'].records.db.measurement_requests.count_documents({}),0)
        args={'patient_id':p['_id'],'confirmed':True,'expected_patient_version':p['version'],'operation_id':'op_'+'a'*32,'reason':'different'}
        self.assertEqual(self.request('/api/visits/routine','POST',args)[0],409)
        self.assertEqual(self.request('/api/visits/routine','POST',{**args,'operation_id':'op_'+'b'*32,'answers':{'chest_pain_or_pressure':{'type':'boolean','value':False}}})[0],400)
        self.assertEqual(self.request('/api/visits/routine','POST',{**args,'patient_id':'pat_'+'e'*32})[0],404)
        self.assertEqual(self.request('/api/questionnaire?version=family-routine-v1')[1]['questionnaire']['purpose'],'routine_tracking')

    def test_family_preferences_journal_conflicts_and_reminder_snooze(self):
        row=self.demo();p=self.patients()[0];v=self.routine(p)
        args={'expected_version':p['version'],'reminder':{'enabled':True,'time':'08:30','weekdays':[0,2,4]}}
        st,d,_=self.request('/api/family/'+p['_id']+'/preferences','POST',args);self.assertEqual(st,200,d)
        self.assertEqual(d['patient']['family_reminder']['delivery'],'website_open')
        self.assertEqual(self.request('/api/family/'+p['_id']+'/preferences','POST',args)[0],409)
        self.assertEqual(self.request('/api/family/'+p['_id']+'/preferences','POST',{**args,'reminder':{'enabled':True,'time':'25:00','weekdays':[0]}})[0],400)
        st,d,_=self.request('/api/family/'+p['_id']+'/reminder-action','POST',{'action':'snooze'});self.assertEqual(st,200,d)
        self.assertIn('snoozed_until',d['patient']['family_reminder'])
        st,d,_=self.request('/api/family/'+p['_id']+'/reminder-action','POST',{'action':'done'});self.assertEqual(st,200,d)
        self.assertIn('acknowledged_date',d['patient']['family_reminder'])
        entry={'time_of_day':'morning','activity':'resting','note':'Cảm nhận tự ghi'}
        st,j,_=self.request('/api/visits/'+v['_id']+'/journal','POST',{'expected_version':v['version'],'entry':entry});self.assertEqual(st,200,j)
        self.assertEqual(j['visit']['family_journal']['note'],entry['note'])
        self.assertEqual(j['visit']['notes'],v['notes']);self.assertEqual(j['visit']['answers'],{})
        self.assertEqual(self.request('/api/visits/'+v['_id']+'/journal','POST',{'expected_version':v['version'],'entry':entry})[0],409)
        row['api'].records.db.assessments.update_one({'_id':v['_id']},{'$set':{'active_request_id':'req_'+'f'*32}})
        self.assertEqual(self.request('/api/visits/'+v['_id']+'/journal','POST',{'expected_version':j['visit']['version'],'entry':entry})[0],409)

    def test_family_history_export_and_privacy_request_do_not_purge(self):
        row=self.demo();p=self.patients()[0];v=self.routine(p)
        self.assertEqual(self.request('/api/demo/device/simulate','POST',{'action':'probe_ready'})[0],200)
        st,d,_=self.request('/api/measurements','POST',{'assessment_id':v['_id'],'device_id':'TEST-HOME-DEMO','operation_id':'op_'+'b'*32});self.assertEqual(st,200,d)
        self.assertEqual(self.request('/api/demo/device/simulate','POST',{'action':'complete_good','request_id':d['request']['_id']})[0],200)
        st,h,_=self.request('/api/family/'+p['_id']+'/history');self.assertEqual(st,200,h);self.assertEqual(len(h['results']),1)
        self.assertEqual(h['results'][0]['assessment_id'],v['_id'])
        saved_request=d['request']['_id']
        row['api'].records.db.measurement_requests.delete_one({'_id':saved_request})
        # Saved results outlive request TTL; assignment still authorizes history.
        self.assertEqual(len(self.request('/api/family/'+p['_id']+'/history')[1]['results']),1)
        st,exp,_=self.request('/api/family/'+p['_id']+'/export','POST',{'confirmed_patient_id':p['_id']});self.assertEqual(st,200,exp)
        self.assertEqual(exp['export']['format'],'antam-family-history-v1');self.assertEqual(len(exp['export']['results']),1)
        self.assertEqual(self.request('/api/family/'+p['_id']+'/export','POST',{'confirmed_patient_id':'pat_'+'e'*32})[0],400)
        self.assertEqual(self.request('/api/family/pat_'+'e'*32+'/history')[0],404)
        foreign='pat_'+'f'*32
        row['api'].records.db.patients.insert_one({'_id':foreign,'site_id':'site_'+'f'*32,'schema_version':1,'display_name':'FOREIGN'})
        self.assertEqual(self.request('/api/family/'+foreign+'/history')[0],404)
        st,ov,_=self.request('/api/family');self.assertEqual(st,200,ov);self.assertTrue(next(m for m in ov['members'] if m['_id']==p['_id'])['last_measurement_at'])
        current=self.request('/api/patients/'+p['_id'])[1]['patient']
        st,req,_=self.request('/api/family/'+p['_id']+'/privacy-request','POST',{'expected_version':current['version']});self.assertEqual(st,200,req)
        self.assertEqual(req['patient']['status'],'active')
        st,repeat,_=self.request('/api/family/'+p['_id']+'/privacy-request','POST',{'expected_version':current['version']});self.assertEqual(st,200,repeat)
        self.assertEqual(repeat['patient']['version'],req['patient']['version'])
        self.assertEqual(row['api'].records.db.data_deletion_jobs.count_documents({}),0)
        st,_,_=self.request('/api/family/'+p['_id']+'/approve-deletion','POST',{'confirmed_patient_id':p['_id'],'expected_version':req['patient']['version']});self.assertEqual(st,401)
        # Revocation still applies to the new API family boundary.
        row['api'].records.db.auth_sessions.update_one({'_id':token_id(row['token'])},{'$set':{'revoked':True}})
        self.assertEqual(self.request('/api/family')[0],401)

    def test_family_new_endpoints_enforce_csrf_and_admin_approval(self):
        row=self.demo();p=self.patients()[0]
        body={'expected_version':p['version']}
        self.assertEqual(self.request('/api/family/'+p['_id']+'/privacy-request','POST',body,extra={'X-CSRF-Token':'bad'})[0],403)
        req=self.request('/api/family/'+p['_id']+'/privacy-request','POST',body)[1]['patient']
        # Upgrade only the isolated synthetic fixture membership for approval test.
        actor=row['api'].auth.resolve(row['token']);db=row['api'].records.db
        db.users.update_one({'_id':actor.user_id},{'$set':{'memberships':[{'site_id':actor.site_id,'role':'admin'}]}})
        st,d,_=self.request('/api/family/'+p['_id']+'/approve-deletion','POST',{'confirmed_patient_id':p['_id'],'expected_version':req['version']});self.assertEqual(st,200,d)
        self.assertEqual(d['state'],'pending')
        self.assertIsNotNone(db.patients.find_one({'_id':p['_id']}))
        st,status,_=self.request('/api/deletions/'+d['job_id']);self.assertEqual(st,200,status);self.assertEqual(status['job']['state'],'pending')

    def test_website_is_standalone_and_static_paths_do_not_expose_workspace(self):
        status,html,headers=self.request('/');self.assertEqual(status,200)
        self.assertIn('An Tâm',html);self.assertNotIn('streamlit',html.lower());self.assertNotIn('Signal Lab',html)
        self.assertIn("frame-ancestors 'none'",headers['Content-Security-Policy'])
        self.assertEqual(self.request('/../iot_lab/.env')[0],404)
        self.assertEqual(self.request('/api/patients')[0],401)

    def test_demo_is_isolated_per_browser_and_cookie_is_httponly(self):
        self.demo();first=self.cookie;p=self.patients();self.assertEqual(len(p),3)
        self.cookie='';self.demo();self.assertNotEqual(first,self.cookie)
        contexts=list(self.server.portal.sessions.values());self.assertEqual(len(contexts),2)
        self.assertIsNot(contexts[0]['api'].records.db.client,contexts[1]['api'].records.db.client)
        self.assertEqual(len([r for r in p if r['display_name']=='Nguyễn Minh An']),2)

    def test_create_retry_edit_and_consent(self):
        row=self.demo();args={'display_name':'DEMO test','birth':None,'consent_granted':False,'operation_id':'op_'+'1'*32}
        self.assertEqual(self.request('/api/patients','POST',args)[0],400)
        args['consent_granted']=True
        status,data,headers=self.request('/api/patients','POST',args);self.assertEqual(status,200)
        again=self.request('/api/patients','POST',args)[1];self.assertEqual(data,again)
        pid=data['patient']['_id'];self.assertEqual(len(self.patients()),4)
        edit={'display_name':'DEMO updated','birth':{'precision':'year','value':1990},'consent_granted':True,'expected_version':1}
        self.assertEqual(self.request('/api/patients/'+pid,'PATCH',edit)[1]['patient']['version'],2)
        self.assertEqual(self.request('/api/patients/'+pid,'PATCH',edit)[0],409)

    def test_visit_confirmation_idempotence_and_fixed_owner(self):
        self.demo();a,b=self.patients()[:2]
        args={'patient_id':a['_id'],'reason':'DEMO visit','confirmed':False,'expected_patient_version':1,'operation_id':'op_'+'2'*32}
        self.assertEqual(self.request('/api/visits','POST',args)[0],400)
        args['confirmed']=True
        status,first,_=self.request('/api/visits','POST',args);self.assertEqual(status,200,first)
        self.assertEqual(self.request('/api/visits','POST',args)[1],first)
        self.assertEqual(self.request('/api/visits','POST',{**args,'patient_id':b['_id']})[0],409)
        self.assertEqual(self.request('/api/visits?patient_id='+b['_id'])[1]['visits'],[])
        self.assertEqual(self.request('/api/results?assessment_id='+first['visit']['_id'])[1]['results'],[])

    def test_origin_host_csrf_and_logout(self):
        _,_,headers=self.request('/api/demo','POST',{})
        self.assertIn('HttpOnly',headers['Set-Cookie']);self.assertIn('SameSite=Strict',headers['Set-Cookie'])
        self.cookie=headers['Set-Cookie'].split(';')[0];self.csrf=self.request('/api/session')[1]['csrf']
        self.assertEqual(self.request('/api/logout','POST',{},extra={'Origin':'https://foreign.example'})[0],403)
        self.assertEqual(self.request('/api/logout','POST',{},extra={'X-CSRF-Token':'wrong'})[0],403)
        self.assertEqual(self.request('/api/patients',extra={'Host':'foreign.example'})[0],403)
        self.assertEqual(self.request('/api/logout','POST',{})[0],200)
        self.assertEqual(self.request('/api/patients')[0],401)

    def test_session_poll_does_not_extend_idle(self):
        row=self.demo();api=row['api'];db=api.records.db
        sid=token_id(row['token']);before=db.auth_sessions.find_one({'_id':sid})['last_seen']
        api.records.clock=lambda:before+timedelta(minutes=10)
        self.assertEqual(self.request('/api/session')[0],200)
        self.assertEqual(db.auth_sessions.find_one({'_id':sid})['last_seen'],before)
        api.records.clock=lambda:before+timedelta(minutes=16)
        self.assertEqual(self.request('/api/session')[0],401)

    def test_cross_site_profile_cannot_be_read(self):
        row=self.demo();pid='pat_'+'f'*32
        row['api'].records.db.patients.insert_one({'_id':pid,'site_id':'site_'+'b'*32,'schema_version':1,'display_name':'FOREIGN'})
        self.assertEqual(self.request('/api/patients/'+pid)[0],404)

    def test_uncertain_commit_retry_does_not_duplicate(self):
        row=self.demo();api=row['api'];original=api._routes['patients.create'];once=[True]
        def interrupt(*a,**kw):
            result=original(*a,**kw)
            if once[0]:once[0]=False;raise AutoReconnect('synthetic SECRET_CONNECTION')
            return result
        api._routes['patients.create']=interrupt
        args={'display_name':'DEMO interrupted','consent_granted':True,'operation_id':'op_'+'3'*32}
        status,error,_=self.request('/api/patients','POST',args);self.assertEqual(status,503);self.assertNotIn('SECRET',str(error))
        self.assertEqual(self.request('/api/patients','POST',args)[0],200)
        self.assertEqual(row['api'].records.db.patients.count_documents({'display_name':'DEMO interrupted'}),1)

    def test_missing_production_config_does_not_fallback_to_collector(self):
        with patch('server.config.MONGO_APP_URI',''),patch('server.config.HEALTH_SITE_ID',''):
            self.assertFalse(self.request('/api/bootstrap')[1]['login_ready'])
            self.assertEqual(self.request('/api/login','POST',{'login':'test','password':'test'})[0],409)

    def _full_answers(self,**overrides):
        base={
            'symptom_course':{'type':'choice','value':'worsening'},
            'activity_impact':{'type':'choice','value':'moderate'},
            'has_cough':{'type':'boolean','value':True},
            'cough_duration':{'type':'choice','value':'3_to_7d'},
            'cough_productive':{'type':'boolean','value':False},
            'shortness_of_breath':{'type':'boolean','value':False},
            'chest_pain_or_pressure':{'type':'boolean','value':False},
            'confusion_or_drowsiness':{'type':'boolean','value':False},
            'fever_chills_reported':{'type':'unknown','value':None},
        }
        base.update(overrides)
        return base

    def test_ui02_intake_draft_branch_pruning_idempotence_and_submit(self):
        self.demo()
        p_a,p_b=self.patients()[:2]
        st,qdata,_=self.request('/api/questionnaire?version=respiratory-intake-draft-v1')
        self.assertEqual(st,200)
        self.assertEqual(qdata['questionnaire']['review_status'],'demo_only')

        # Create draft on patient A.
        st,created,_=self.request('/api/visits','POST',{
            'patient_id':p_a['_id'],'reason':'Ho và mệt nhẹ','confirmed':True,
            'expected_patient_version':p_a['version'],'operation_id':'op_'+'a'*32
        })
        self.assertEqual(st,200,created)
        vid=created['visit']['_id']

        # Save draft with cough=True (visible branch answers) + UTC+7 onset instant.
        ans=self._full_answers()
        st,upd1,_=self.request('/api/visits/'+vid,'PATCH',{
            'expected_version':1,'operation_id':'op_'+'b'*32,
            'onset':{'precision':'instant','value':'2026-12-01T10:30:00+07:00','source':'reported'},
            'notes':'Khởi phát từ sáng','answers':ans
        })
        self.assertEqual(st,200,upd1)
        self.assertEqual(upd1['visit']['version'],2)
        self.assertIn('cough_duration',upd1['visit']['answers'])
        self.assertIn('2026-12-01T03:30:00',upd1['visit']['onset']['value'])

        # Retrying identical PATCH with same operation_id returns idempotently without 409.
        st,upd_retry,_=self.request('/api/visits/'+vid,'PATCH',{
            'expected_version':1,'operation_id':'op_'+'b'*32,
            'onset':{'precision':'instant','value':'2026-12-01T10:30:00+07:00','source':'reported'},
            'notes':'Khởi phát từ sáng','answers':ans
        })
        self.assertEqual(st,200,upd_retry)
        self.assertEqual(upd_retry['visit']['version'],2)

        # Changing has_cough to False prunes hidden branch answers; unknown fever stays distinct.
        st,upd2,_=self.request('/api/visits/'+vid,'PATCH',{
            'expected_version':2,'operation_id':'op_'+'c'*32,
            'answers':{**ans,'has_cough':{'type':'boolean','value':False}}
        })
        self.assertEqual(st,200,upd2)
        self.assertNotIn('cough_duration',upd2['visit']['answers'])
        self.assertNotIn('cough_productive',upd2['visit']['answers'])
        self.assertEqual(upd2['visit']['answers']['fever_chills_reported'],{'type':'unknown','value':None})

        # Reloading visit from backend preserves saved draft and patient B remains unaffected.
        st,reloaded,_=self.request('/api/visits/'+vid)
        self.assertEqual(st,200)
        self.assertEqual(reloaded['visit']['notes'],'Khởi phát từ sáng')
        self.assertTrue(reloaded['evaluation']['ready_to_submit'])
        self.assertEqual(self.request('/api/visits?patient_id='+p_b['_id'])[1]['visits'],[])

        # Removing a required question blocks submit with 400.
        incomplete=self._full_answers(has_cough={'type':'boolean','value':False})
        incomplete.pop('chest_pain_or_pressure')
        st,upd3,_=self.request('/api/visits/'+vid,'PATCH',{
            'expected_version':3,'answers':incomplete
        })
        self.assertEqual(st,200)
        self.assertFalse(upd3['evaluation']['ready_to_submit'])
        st,fail_sub,_=self.request('/api/visits/'+vid+'/submit','POST',{'expected_version':4,'operation_id':'op_'+'d'*32})
        self.assertEqual(st,400,fail_sub)

        # Restore required answer with 'unknown' -> submit succeeds & idempotent retry works.
        st,upd4,_=self.request('/api/visits/'+vid,'PATCH',{
            'expected_version':4,'answers':{**incomplete,'chest_pain_or_pressure':{'type':'unknown','value':None}}
        })
        self.assertEqual(st,200)
        st,sub,_=self.request('/api/visits/'+vid+'/submit','POST',{'expected_version':5,'operation_id':'op_'+'e'*32})
        self.assertEqual(st,200,sub)
        self.assertEqual(sub['visit']['status'],'submitted')
        st,sub_retry,_=self.request('/api/visits/'+vid+'/submit','POST',{'expected_version':5,'operation_id':'op_'+'e'*32})
        self.assertEqual(st,200)
        self.assertEqual(sub_retry['visit']['_id'],vid)

    def test_ui03_probe_busy_cancel_remeasure_and_result_flow(self):
        row=self.demo()
        p_a=self.patients()[0]
        # Production-flag guard: simulate endpoint rejected if demo=False.
        row['demo']=False
        self.assertEqual(self.request('/api/demo/device/simulate','POST',{'action':'probe_ready'})[0],403)
        row['demo']=True

        # Create and submit an assessment on patient A.
        v=self.request('/api/visits','POST',{
            'patient_id':p_a['_id'],'reason':'Khó thở nhẹ','confirmed':True,
            'expected_patient_version':p_a['version'],'operation_id':'op_'+'1'*32,
            'answers':self._full_answers(has_cough={'type':'boolean','value':False})
        })[1]['visit']
        v=self.request('/api/visits/'+v['_id']+'/submit','POST',{'expected_version':v['version'],'operation_id':'op_'+'2'*32})[1]['visit']

        # Before probe, device is not ready -> measurement request rejected 409.
        devs=self.request('/api/devices?assessment_id='+v['_id'])[1]['devices']
        self.assertEqual(len(devs),1);self.assertFalse(devs[0]['ready_for_request'])
        self.assertEqual(self.request('/api/measurements','POST',{
            'assessment_id':v['_id'],'device_id':'TEST-HOME-DEMO','operation_id':'op_'+'3'*32
        })[0],409)

        # Probe + simulated idle observation makes device ready.
        self.assertEqual(self.request('/api/devices/TEST-HOME-DEMO/probe','POST',{})[0],200)
        self.assertEqual(self.request('/api/demo/device/simulate','POST',{'action':'probe_ready'})[0],200)
        devs=self.request('/api/devices?assessment_id='+v['_id'])[1]['devices']
        self.assertTrue(devs[0]['ready_for_request'])

        # Simulate background busy patient -> device shows busy without leaking other patient ID/name.
        self.assertEqual(self.request('/api/demo/device/simulate','POST',{'action':'hold_busy'})[0],200)
        busy_devs=self.request('/api/devices?assessment_id='+v['_id'])[1]['devices']
        self.assertTrue(busy_devs[0]['busy']);self.assertFalse(busy_devs[0]['owned_by_assessment'])
        self.assertNotIn('Trần Ngọc Mai',str(busy_devs))
        self.assertEqual(self.request('/api/measurements','POST',{
            'assessment_id':v['_id'],'device_id':'TEST-HOME-DEMO','operation_id':'op_'+'4'*32
        })[0],409)

        # Release busy -> create measurement request idempotently.
        self.assertEqual(self.request('/api/demo/device/simulate','POST',{'action':'release_busy'})[0],200)
        st,m1,_=self.request('/api/measurements','POST',{
            'assessment_id':v['_id'],'device_id':'TEST-HOME-DEMO','operation_id':'op_'+'4'*32
        })
        self.assertEqual(st,200,m1)
        st,m1_retry,_=self.request('/api/measurements','POST',{
            'assessment_id':v['_id'],'device_id':'TEST-HOME-DEMO','operation_id':'op_'+'4'*32
        })
        self.assertEqual(st,200);self.assertEqual(m1['request']['_id'],m1_retry['request']['_id'])

        # Cannot create a second concurrent request while first is active.
        self.assertEqual(self.request('/api/measurements','POST',{
            'assessment_id':v['_id'],'device_id':'TEST-HOME-DEMO','operation_id':'op_'+'5'*32
        })[0],409)

        # Cancel puts request in reconciling (NOT falsely cancelled), then device confirms cancel.
        st,cancelling,_=self.request('/api/measurements/'+m1['request']['_id']+'/cancel','POST',{})
        self.assertEqual(st,200);self.assertEqual(cancelling['request']['state'],'reconciling')
        self.assertTrue(cancelling['request']['cancel_requested'])
        self.assertEqual(self.request('/api/demo/device/simulate','POST',{
            'action':'cancel_on_device','request_id':m1['request']['_id']
        })[0],200)
        reqs=self.request('/api/measurements?assessment_id='+v['_id'])[1]['requests']
        self.assertEqual(reqs[0]['state'],'cancelled')

        # Second attempt simulates poor signal -> needs_remeasure, failed attempt preserved.
        m2=self.request('/api/measurements','POST',{
            'assessment_id':v['_id'],'device_id':'TEST-HOME-DEMO','operation_id':'op_'+'6'*32
        })[1]['request']
        self.assertEqual(self.request('/api/demo/device/simulate','POST',{
            'action':'complete_poor','request_id':m2['_id']
        })[0],200)
        v_after_poor=self.request('/api/visits/'+v['_id'])[1]['visit']
        self.assertEqual(v_after_poor['status'],'needs_remeasure')

        # Third attempt completes good signal -> usable result attached to patient A & assessment.
        m3=self.request('/api/measurements','POST',{
            'assessment_id':v['_id'],'device_id':'TEST-HOME-DEMO','operation_id':'op_'+'7'*32
        })[1]['request']
        self.assertEqual(self.request('/api/demo/device/simulate','POST',{
            'action':'complete_good','request_id':m3['_id']
        })[0],200)
        reqs=self.request('/api/measurements?assessment_id='+v['_id'])[1]['requests']
        self.assertEqual(len(reqs),3)
        res=self.request('/api/results?assessment_id='+v['_id'])[1]['results']
        self.assertTrue(len(res)>=1)
        current=next(r for r in res if r['is_current'] and r['selected_for_assessment'])
        self.assertEqual(current['outcome'],'usable')
        self.assertAlmostEqual(current['metrics']['bpm']['value'],80,delta=3)
        self.assertIsNone(current['clinical_level'])
        # Every saved attempt remains selectable, including a quality failure.
        self.assertEqual(len(res),2)
        for saved in res:
            status,body,_=self.request('/api/results/'+saved['_id']+'/waveform')
            self.assertEqual(status,200,body)
            wave=body['waveform']
            self.assertEqual(wave['session_id'],saved['session_id'])
            self.assertEqual(wave['count'],1500)
            self.assertEqual(len(wave['red']),1500)
            self.assertEqual(len(wave['ir']),1500)
            self.assertEqual(len(wave['filtered']),1500)
            self.assertIn('0.5',wave['filter_label'])
            if saved['metrics']['surface_temperature']['technical_valid']:
                self.assertGreaterEqual(len(wave['temperatures']),5)
            self.assertNotIn('lease_token',str(wave))
        # A cross-site result may not leak samples through the plot endpoint.
        foreign={**current,'_id':'res_'+'f'*64,'site_id':'site_'+'b'*32,
                 'device_id':'TEST-FOREIGN','request_id':'req_'+'f'*32}
        row['api'].records.db.assessment_results.insert_one(foreign)
        self.assertEqual(self.request('/api/results/'+foreign['_id']+'/waveform')[0],404)
        row['api'].records.db.raw_inbox.delete_one({'session_id':current['session_id']})
        self.assertEqual(self.request('/api/results/'+current['_id']+'/waveform')[0],409)

    def test_dev_fixture_cookie_isolation_and_login_blocked(self):
        import subprocess
        from dev_fixture import create_dev_fixture_server
        default_portal=Portal()
        self.assertEqual(default_portal.cookie_name,'antam_sid')
        self.assertFalse(default_portal.demo_only)

        # Default server keeps antam_sid session; dev fixture uses antam_dev_sid and blocks login.
        prod_row=self.demo()
        prod_cookie=self.cookie
        self.assertTrue(prod_cookie.startswith('antam_sid='))

        dev_srv=create_dev_fixture_server(0)
        dev_thread=threading.Thread(target=dev_srv.serve_forever,daemon=True)
        dev_thread.start()
        try:
            dev_host=f'127.0.0.1:{dev_srv.server_port}'
            def dev_req(path,method='GET',body=None,extra=None):
                headers={'Host':dev_host}
                if body is not None:headers.update({'Content-Type':'application/json','Origin':'http://'+dev_host})
                for k,v in (extra or {}).items():
                    if v is None:headers.pop(k,None)
                    else:headers[k]=v
                conn=http.client.HTTPConnection('127.0.0.1',dev_srv.server_port,timeout=15)
                conn.request(method,path,body=json.dumps(body) if body is not None else None,headers=headers)
                resp=conn.getresponse();raw=resp.read();hdrs=dict(resp.getheaders());st=resp.status;conn.close()
                return st,json.loads(raw),hdrs

            with patch('server.config.MONGO_APP_URI','mongodb://fake'),patch('server.config.HEALTH_SITE_ID','site_'+'1'*32),patch('server.config.MEASUREMENT_CONTROL_ENABLED',True):
                st,boot,_=dev_req('/api/bootstrap')
                self.assertEqual(st,200)
                self.assertFalse(boot['login_ready'])
                self.assertFalse(boot['control_enabled'])
                st_login,_,_=dev_req('/api/login','POST',{'login':'a','password':'b'})
                self.assertEqual(st_login,409)

            self.assertEqual(dev_req('/api/demo','POST',{},extra={'Origin':'https://foreign.example'})[0],403)
            self.assertEqual(dev_req('/api/demo','POST',{},extra={'Origin':None})[0],403)

            st,demo_data,demo_hdrs=dev_req('/api/demo','POST',{})
            self.assertEqual(st,200,demo_data)
            set_cookie=demo_hdrs['Set-Cookie']
            self.assertTrue(set_cookie.startswith('antam_dev_sid='))
            self.assertNotIn('antam_sid=',set_cookie)
            self.assertIn('HttpOnly',set_cookie)
            dev_cookie=set_cookie.split(';')[0]

            # Sending both cookies to default portal keeps antam_sid intact; dev logout keeps antam_sid intact.
            self.assertEqual(self.request('/api/session',extra={'Cookie':f'{prod_cookie}; {dev_cookie}'})[0],200)
            self.assertEqual(dev_req('/api/logout','POST',{},extra={'Cookie':dev_cookie,'X-CSRF-Token':'bad'})[0],403)
            st_out,_,out_hdrs=dev_req('/api/logout','POST',{},extra={'Cookie':f'{prod_cookie}; {dev_cookie}','X-CSRF-Token':demo_data['csrf']})
            self.assertEqual(st_out,200)
            self.assertTrue(out_hdrs['Set-Cookie'].startswith('antam_dev_sid=;'))
            self.assertEqual(self.request('/api/session')[0],200)
            self.assertIn(next(iter(self.server.portal.sessions)),prod_cookie)
        finally:
            dev_srv.shutdown();dev_srv.server_close();dev_thread.join()

        # Verify standalone subprocess never reads health_portal/.env Atlas/MQTT credentials.
        probe=subprocess.run([sys.executable,str(Path(__file__).resolve().parent/'dev_fixture.py'),'--check'],
            capture_output=True,text=True,timeout=15)
        self.assertEqual(probe.returncode,0,probe.stderr)
        self.assertIn('ISOLATED_OK cookie=antam_dev_sid demo_only=True',probe.stdout)

if __name__=='__main__':unittest.main()
