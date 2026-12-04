"""DATA-05: durable, versioned technical results for verified DATA-04 bindings.

Computation happens outside transactions. A second transactional snapshot/CAS
guards raw, assignment, consent, cancellation and current assessment before
persisting the immutable result, pointers, audit and final metadata ACK together.
No rule engine, clinical classification, legacy-session auto-assignment or raw edits.
"""
import copy,hashlib,importlib.metadata,math,re,time
from datetime import timedelta
from pathlib import Path
from uuid import uuid4
from pymongo import ReturnDocument
from pymongo.errors import CollectionInvalid
from health_records import RecordConflict,InvalidState,RecordNotFound,identifier
from measurement_contract import digest
from frames import frames
from window_ppg import analyze_windows,plot_curve,VERSION
from physiology import QUALITY_PROFILES
from ppg_reference import _load_reference,REFERENCE_VERSION

RULE_VERSION='none-record-only-v1'
INPUT_VERSION='measurement-input-v1'

def algorithm_manifest(profile):
    if profile not in QUALITY_PROFILES:raise ValueError('unknown_quality_profile')
    root=Path(__file__).resolve().parent
    return {'name':VERSION,'quality_profile':profile,'limits':copy.deepcopy(QUALITY_PROFILES[profile]),
        'source_sha256':{name:hashlib.sha256((root/name).read_bytes()).hexdigest()
            for name in ('window_ppg.py','physiology.py','ppg_reference.py','frames.py','measurement_results.py')},
        'packages':{name:importlib.metadata.version(name) for name in ('numpy','pandas','scipy','neurokit2')}}

class MeasurementResults:
    def __init__(self,statuses,*,quality_profile='strict'):
        self.statuses=statuses;self.service=statuses.service;self.records=statuses.records;self.db=statuses.db
        self.profile=quality_profile;self.manifest=algorithm_manifest(quality_profile)
        if self.manifest['packages']['neurokit2']!=REFERENCE_VERSION:raise ValueError('unsupported_neurokit_version')
        self.algorithm_version=VERSION+'/'+quality_profile+'/'+digest(self.manifest)

    def setup(self):
        for name in ('assessment_results','analysis_jobs'):
            try:self.db.create_collection(name)
            except CollectionInvalid:pass
        self.db.assessment_results.create_index([('device_id',1),('session_id',1),('input_digest',1),
            ('algorithm_version',1),('rule_version',1),('assignment_version',1)],unique=True,name='result_input_version_unique')
        self.db.assessment_results.create_index([('request_id',1),('revision',1)],unique=True,name='result_revision_unique')
        self.db.assessment_results.create_index([('site_id',1),('assessment_id',1),('computed_at',-1)],name='result_history')
        self.db.analysis_jobs.create_index([('state',1),('next_attempt_at',1)],name='analysis_delivery')

    def _snapshot(self,request_id,session=None,*,revision=False):
        request=self.db.measurement_requests.find_one({'_id':request_id},session=session)
        if (not request or request.get('binding_conflict') or request.get('cancel_requested') or
            request.get('device_state')!='complete' or not request.get('raw_verified') or
            request['state'] not in (('analyzing','reconciling','completed') if revision else ('analyzing','reconciling'))):
            raise InvalidState('request_not_analyzable')
        site=self.db.sites.find_one({'_id':request['site_id'],'enabled':True},session=session)
        patient=self.db.patients.find_one({'_id':request['patient_id'],'site_id':request['site_id']},session=session)
        assessment=self.db.assessments.find_one({'_id':request['assessment_id'],'site_id':request['site_id'],
            'patient_id':request['patient_id']},session=session)
        assignment=self.db.session_assignments.find_one({'request_id':request_id},session=session)
        if (not site or not patient or patient['status']!='active' or not patient['consent']['granted'] or
            not assessment or assessment.get('status')=='deletion_pending'):
            raise InvalidState('analysis_context_unavailable')
        if not assignment or assignment.get('purge_state')=='pending' or assignment.get('raw_state')!='verified' or any(assignment.get(k)!=request[k]
            for k in ('site_id','patient_id','assessment_id','device_id','session_id')):
            raise InvalidState('assignment_not_verified')
        if not revision:
            lease=self.db.device_leases.find_one({'_id':request['device_id'],'owner_request':request_id,
                'site_id':request['site_id'],'lease_token':request['lease_token'],'fence':request['fence']},session=session)
            if not lease or assessment.get('active_request_id')!=request_id:raise InvalidState('analysis_owner_changed')
        if self.statuses._raw(request,session)!='verified':raise InvalidState('raw_not_verified')
        rows=list(self.db.raw_inbox.find({'meta.device_id':request['device_id'],'session_id':request['session_id']},session=session))
        now=self.service.now()
        for row in rows:
            if row.get('expires_at',now+timedelta(seconds=1))<=now:raise InvalidState('raw_expired')
            if row['digest']!=digest(row['data']):raise RecordConflict('raw_digest_conflict')
        rows.sort(key=lambda r:r['data']['batch_index'])
        manifest={'raw_batches':[{'batch_index':r['data']['batch_index'],'digest':r['digest']} for r in rows],
            'patient_id':request['patient_id'],'assignment_version':assignment['assignment_version'],
            'answers':copy.deepcopy(assessment['answers']),'questionnaire_version':assessment['questionnaire_version'],
            'scope':copy.deepcopy(assessment['scope']),'temperature_reference':None}
        context={'input_digest':digest(manifest),'request_version':request['version'],
            'assessment_version':assessment['version'],'assignment_id':assignment['_id'],
            'assignment_version':assignment['assignment_version'],'patient_version':patient['version'],
            'status_digest':request['status_digest']}
        return {'request':request,'assessment':assessment,'patient':patient,'assignment':assignment,
                'rows':rows,'input_manifest':manifest,'input_digest':digest(manifest),'context_digest':digest(context)}

    def _prepare(self,request_id,*,revision=False,session=None):
        snapshot=self._snapshot(request_id,session,revision=revision);r=snapshot['request'];now=self.service.now()
        key='ana_'+digest({'request_id':request_id,'input_digest':snapshot['input_digest'],
                          'algorithm_version':self.algorithm_version,'rule_version':RULE_VERSION})
        # An existing immutable result is already the durable answer to this input.
        result=self.db.assessment_results.find_one({'_id':'res_'+key[4:]},session=session)
        if result:return result['_id']
        self.db.analysis_jobs.update_one({'_id':key},{'$setOnInsert':{'schema_version':1,'site_id':r['site_id'],
            'request_id':request_id,'assessment_id':r['assessment_id'],'patient_id':r['patient_id'],
            'device_id':r['device_id'],'session_id':r['session_id'],'input_digest':snapshot['input_digest'],
            'algorithm_version':self.algorithm_version,'revision_run':revision,'state':'pending',
            'attempts':0,'next_attempt_at':now,'created_at':now,'claim_token':None,'claim_until':None}},upsert=True,session=session)
        self.db.analysis_jobs.update_one({'_id':key,'state':'stale'},
            {'$set':{'state':'pending','next_attempt_at':now}},session=session)
        self.db.measurement_requests.update_one({'_id':request_id,'analysis_waiting_reason':{'$exists':True}},
            {'$unset':{'analysis_waiting_reason':''},'$inc':{'version':1}},session=session)
        return key

    def enqueue_pending(self,limit=20,request_id=None):
        count=0
        query={'state':{'$in':['analyzing','reconciling']},'device_state':'complete',
               'raw_verified':True,'cancel_requested':False,'finalized':False}
        if request_id is not None:query['_id']=request_id
        for r in self.db.measurement_requests.find(query).sort('created_at',1).limit(limit):
            try:self.records._write(lambda session:self._prepare(r['_id'],session=session));count+=1
            except (InvalidState,RecordConflict) as exc:
                self.db.measurement_requests.update_one({'_id':r['_id'],'state':{'$in':['analyzing','reconciling']},
                    'analysis_waiting_reason':{'$ne':str(exc)}},
                    {'$set':{'analysis_waiting_reason':str(exc)},'$inc':{'version':1}})
        return count

    def request_reanalysis(self,actor,request_id,*,reason='algorithm_update'):
        identifier(request_id,'req')
        if reason not in ('algorithm_update','input_correction','retry_error'):raise ValueError('invalid_reanalysis_reason')
        def operation(session):
            self.records._role(actor,session,admin=True)
            r=self.db.measurement_requests.find_one({'_id':request_id,'site_id':actor.site_id},session=session)
            if not r:raise RecordNotFound('request_not_found')
            key=self._prepare(request_id,revision=True,session=session)
            if key.startswith('ana_'):
                self.db.analysis_jobs.update_one({'_id':key,'state':{'$in':['stale','retry']}},
                    {'$set':{'state':'pending','next_attempt_at':self.service.now()}},session=session)
            self.db.assessment_audit.insert_one({'_id':'aud_'+uuid4().hex,'schema_version':1,
                'site_id':actor.site_id,'actor':actor.user_id,'action':'result_reanalysis_requested',
                'target_id':request_id,'reason':reason,'at':self.service.now(),
                'before_version':r['version'],'after_version':r['version'],
                'expires_at':self.service.now()+timedelta(days=90)},session=session)
            return key
        return self.records._write(operation)

    def _compute(self,snapshot):
        _load_reference()  # Dependency failure is retryable, never a quality result.
        raw,temps,info=frames(snapshot['rows'])
        return analyze_windows(raw,temps,info,self.profile)

    def _payload(self,snapshot,analysis):
        metrics={}
        for key,unit,source in (('bpm','bpm','raw_ir'),('spo2','%','raw_red_ir')):
            valid=bool(analysis[key+'_valid']);value=analysis[key]
            if valid and (value is None or not math.isfinite(float(value))):raise ValueError('invalid_analysis_value')
            if valid and not (30<=float(value)<=200 if key=='bpm' else 0<float(value)<=100):raise ValueError('invalid_analysis_range')
            metrics[key]={'value':float(value) if valid else None,'unit':unit,'technical_valid':valid,'source':source}
        temp=analysis['temperature']['object'];valid=bool(temp['count']>=5 and temp['stable'] and temp['value'] is not None)
        metrics['surface_temperature']={'value':float(temp['value']) if valid else None,'unit':'degC',
            'technical_valid':valid,'source':'raw_mlx90614_surface'}
        missing=[k for k,v in metrics.items() if not v['technical_valid']]
        outcome='usable' if not missing else 'quality_failed' if len(missing)==len(metrics) else 'partial'
        return {'metrics':metrics,'missing':missing,'outcome':outcome,'clinical_level':None,'reference_level':None,
            'calibration_status':'unvalidated','rule_status':'not_applied','mode':'record_only',
            'rejection_reasons':list(analysis['reasons'])+(['surface_temperature_missing_or_unstable'] if not valid else []),
            'quality':{k:copy.deepcopy(analysis.get(k)) for k in ('quality','window_checks','polarity_selection',
                'selected_window','used_relaxed_quality','temperature')},'method':analysis['method']}

    def _commit(self,job,snapshot,payload):
        def operation(session):
            now=self.service.now()
            current_job=self.db.analysis_jobs.find_one({'_id':job['_id'],'state':'running',
                'claim_token':job['claim_token'],'claim_until':{'$gt':now}},session=session)
            if not current_job:raise RecordConflict('analysis_claim_lost')
            current=self._snapshot(job['request_id'],session,revision=job['revision_run'])
            if current['context_digest']!=snapshot['context_digest']:raise RecordConflict('analysis_input_changed')
            r=current['request'];a=current['assessment'];assignment=current['assignment']
            key='res_'+job['_id'][4:]
            old=self.db.assessment_results.find_one({'_id':key},session=session)
            if old:return old
            number=r.get('result_revision',0)+1
            result={'_id':key,'schema_version':1,'site_id':r['site_id'],'patient_id':r['patient_id'],
                'assessment_id':r['assessment_id'],'request_id':r['_id'],'device_id':r['device_id'],
                'session_id':r['session_id'],'assignment_version':assignment['assignment_version'],
                'revision':number,'input_version':INPUT_VERSION,'input_digest':current['input_digest'],
                'input_manifest':current['input_manifest'],'algorithm_version':self.algorithm_version,
                'algorithm_manifest':copy.deepcopy(self.manifest),'rule_version':RULE_VERSION,
                'questionnaire_version':a['questionnaire_version'],'assessment_review_mode':a['review_mode'],
                'measured_at':None,'time_confidence':'unknown',
                'received_at':min(row['ts'] for row in current['rows']),
                'last_received_at':max(row['ts'] for row in current['rows']),
                'computed_at':now,'created_at':now,'previous_result_id':r.get('current_result_id'),**payload}
            self.db.assessment_results.insert_one(result,session=session)
            touched=self.db.session_assignments.update_one({'_id':assignment['_id'],
                'assignment_version':assignment['assignment_version'],'patient_id':r['patient_id']},
                {'$set':{'current_result_id':key},'$inc':{'analysis_activity_version':1}},session=session)
            if touched.matched_count!=1:raise RecordConflict('assignment_changed')
            changed=self.db.measurement_requests.update_one({'_id':r['_id'],'version':r['version']},
                {'$set':{'state':'completed','current_result_id':key,'result_revision':number,
                    'needs_recompute':False,
                    'result_input_digest':current['input_digest'],'finalized':True,'metadata_finalized':True,'updated_at':now},
                 '$inc':{'version':1}},session=session)
            if changed.matched_count!=1:raise RecordConflict('request_changed')
            # Reprocessing an old request must not select its result over a newer visit/request.
            if (a.get('active_request_id')==r['_id'] or (job['revision_run'] and
                a.get('active_request_id') is None and a.get('result_request_id') in (None,r['_id']))):
                changed=self.db.assessments.update_one({'_id':a['_id'],'version':a['version']},
                    {'$set':{'current_result_id':key,'result_request_id':r['_id'],
                        'result_selection_reason':'completed_active_request' if not job['revision_run'] else 'explicit_reanalysis',
                        'status':'needs_remeasure' if payload['outcome']=='quality_failed' else 'completed'},
                     '$inc':{'version':1}},session=session)
                if changed.matched_count!=1:raise RecordConflict('assessment_changed')
            # Serialize with consent/archive edits, using the existing DATA-02 parent guard.
            patient=current['patient']
            changed=self.db.patients.update_one({'_id':patient['_id'],'version':patient['version'],
                'status':'active','consent.granted':True},{'$inc':{'activity_version':1}},session=session)
            if changed.matched_count!=1:raise RecordConflict('patient_changed')
            latest=self.db.measurement_status_inbox.find_one({'request_id':r['_id'],'revision':r['last_revision'],
                'device_id':r['device_id'],'digest':r['status_digest'],'processing_state':{'$ne':'conflict'}},session=session)
            if not latest:raise InvalidState('verified_terminal_status_missing')
            updated=self.db.measurement_requests.find_one({'_id':r['_id']},session=session)
            self.statuses._queue_ack(latest['payload'],updated,session)
            self.service._system_audit('result_saved',r['_id'],r['site_id'],'technical_'+payload['outcome'],session)
            self.db.analysis_jobs.update_one({'_id':job['_id'],'claim_token':job['claim_token']},
                {'$set':{'state':'done','result_id':key,'completed_at':now,'claim_token':None}},session=session)
            return result
        return self.records._write(operation)

    def run_one(self,request_id=None):
        now=self.service.now();token=uuid4().hex
        query={'algorithm_version':self.algorithm_version,'$or':[
            {'state':{'$in':['pending','retry']},'next_attempt_at':{'$lte':now}},
            {'state':'running','claim_until':{'$lte':now}}]}
        if request_id is not None:query['request_id']=request_id
        job=self.db.analysis_jobs.find_one_and_update(query,
            {'$set':{'state':'running','claim_token':token,'claim_until':now+timedelta(seconds=60)},
             '$inc':{'attempts':1}},return_document=ReturnDocument.AFTER)
        if job is None:return None
        try:
            snapshot=self._snapshot(job['request_id'],revision=job['revision_run'])
            if snapshot['input_digest']!=job['input_digest']:raise RecordConflict('analysis_input_changed')
            started=time.monotonic();analysis=self._compute(snapshot)
            if time.monotonic()-started>30:raise TimeoutError('analysis_budget_exceeded')
            return self._commit(job,snapshot,self._payload(snapshot,analysis))
        except (InvalidState,RecordConflict) as exc:
            self.db.analysis_jobs.update_one({'_id':job['_id'],'claim_token':token,'state':'running'},
                {'$set':{'state':'stale','error_code':str(exc),'claim_token':None}})
            return None
        except Exception as exc:
            # Never turn an infrastructure/algorithm exception into a quality failure or ACK.
            self.db.analysis_jobs.update_one({'_id':job['_id'],'claim_token':token,'state':'running'},
                {'$set':{'state':'retry','error_code':type(exc).__name__,'claim_token':None,
                    'next_attempt_at':self.service.now()+timedelta(seconds=min(300,2**min(job['attempts'],8)))}})
            return None

    def tick(self,limit=5,request_id=None):
        self.enqueue_pending(request_id=request_id);processed=0
        for _ in range(limit):
            result=self.run_one(request_id=request_id)
            if result is None:break
            processed+=1
        return processed

    def _read_result(self,row,lookup=None):
        r=lookup['requests'].get(row['request_id']) if lookup is not None else self.db.measurement_requests.find_one({'_id':row['request_id'],'site_id':row['site_id']})
        assignment=lookup['assignments'].get(row['request_id']) if lookup is not None else self.db.session_assignments.find_one({'request_id':row['request_id']})
        same=bool(assignment and all(assignment.get(k)==row[k] for k in (
            'site_id','patient_id','assessment_id','device_id','session_id','assignment_version')))
        raw=lookup['raw'].get((row['device_id'],row['session_id']),[]) if lookup is not None else list(self.db.raw_inbox.find({'meta.device_id':row['device_id'],'session_id':row['session_id']}))
        available=len(raw)==30 and all(x.get('expires_at',self.service.now()+timedelta(seconds=1))>self.service.now() for x in raw)
        if available:
            available=(all(x['digest']==digest(x['data']) for x in raw) and
                [{'batch_index':x['data']['batch_index'],'digest':x['digest']} for x in sorted(raw,key=lambda x:x['data']['batch_index'])]==row['input_manifest']['raw_batches'])
        assessment=lookup['assessment'] if lookup is not None else self.db.assessments.find_one({'_id':row['assessment_id'],'site_id':row['site_id'],'patient_id':row['patient_id']})
        current=bool(same and not row.get('superseded_by_assignment') and
            ((r and r.get('current_result_id')==row['_id'] and not r.get('binding_conflict')) or
             (r is None and assignment.get('current_result_id')==row['_id'])))
        return {**row,'is_current':current,'selected_for_assessment':bool(current and assessment and assessment.get('current_result_id')==row['_id']),
            'assignment_current':same,'raw_available':available,'can_recompute':available and same and r is not None}

    def get_result(self,actor,result_id):
        self.records._role(actor)
        if not isinstance(result_id,str) or not re.fullmatch(r'res_[0-9a-f]{64}',result_id):raise ValueError('invalid_result_id')
        row=self.db.assessment_results.find_one({'_id':result_id,'site_id':actor.site_id})
        if not row:raise RecordNotFound('result_not_found')
        self.records._patient(actor,row['patient_id'])
        self.records._assessment(actor,row['assessment_id'])
        if row.get('superseded_by_assignment'):self.records._role(actor,admin=True)
        return self._read_result(row)

    def list_results(self,actor,assessment_id):
        self.records._role(actor);assessment=self.records._assessment(actor,assessment_id)
        rows=list(self.db.assessment_results.find({'site_id':actor.site_id,'assessment_id':assessment_id,
            'superseded_by_assignment':{'$ne':True}}).sort([('computed_at',-1),('revision',-1)]))
        if not rows:return []
        ids=list({r['request_id'] for r in rows});raw={}
        for packet in self.db.raw_inbox.find({'session_id':{'$in':list({r['session_id'] for r in rows})},
                                               'meta.device_id':{'$in':list({r['device_id'] for r in rows})}}):
            raw.setdefault((packet['meta']['device_id'],packet['session_id']),[]).append(packet)
        lookup={'assessment':assessment,'raw':raw,
            'requests':{r['_id']:r for r in self.db.measurement_requests.find({'_id':{'$in':ids},'site_id':actor.site_id})},
            'assignments':{r['request_id']:r for r in self.db.session_assignments.find({'request_id':{'$in':ids},'site_id':actor.site_id})}}
        return [self._read_result(row,lookup) for row in rows]

    def get_waveform(self,actor,result_id):
        row=self.get_result(actor,result_id)
        if not row['assignment_current']:raise InvalidState('result_assignment_changed')
        if not row['raw_available']:raise InvalidState('raw_unavailable')
        packets=list(self.db.raw_inbox.find({'meta.device_id':row['device_id'],'session_id':row['session_id']}))
        # Recheck immutable batch digests after authorization, before returning
        # plot-only samples. Never expose leases, MQTT credentials or other people.
        manifest=[{'batch_index':p['data']['batch_index'],'digest':p['digest']}
                  for p in sorted(packets,key=lambda p:p['data']['batch_index'])]
        if manifest!=row['input_manifest']['raw_batches'] or any(p['digest']!=digest(p['data']) for p in packets):
            raise InvalidState('raw_changed')
        raw,temps,info=frames(packets)
        if not info['complete'] or len(raw)!=1500:raise InvalidState('raw_incomplete')
        return {'result_id':row['_id'],'session_id':row['session_id'],'sample_rate_hz':info['rate'],
                'count':len(raw),'ir':raw['ir'].tolist(),'red':raw['red'].tolist(),
                'filtered':plot_curve(raw,info['rate']),'filter_label':'Bandpass 0.5–3.5 Hz · khử xu hướng DC',
                'temperatures':[{k:float(t[k]) if t[k] is not None and math.isfinite(float(t[k])) else None
                                 for k in ('t','object_temp','ambient_temp')} for t in temps.to_dict('records')]}
