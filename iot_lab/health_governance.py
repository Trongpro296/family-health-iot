"""DATA-06 scoped corrections, explicit deletion requests and escaped HTML export."""
import copy,json,re
from datetime import timedelta
from html import escape
from uuid import uuid4
from pymongo.errors import CollectionInvalid
from health_records import InvalidRecord,InvalidState,RecordConflict,RecordNotFound,identifier

CORRECTION_REASONS={'operator_identification_error','verified_record_mismatch'}
DELETION_REASONS={'privacy_request','duplicate_record','admin_cleanup'}

class HealthGovernance:
    def __init__(self,results):
        self.results=results;self.records=results.records;self.db=results.db

    def setup(self):
        for name in ('assignment_corrections','data_deletion_jobs','purge_sessions','deleted_sessions','deleted_requests'):
            try:self.db.create_collection(name)
            except CollectionInvalid:pass
        self.db.assignment_corrections.create_index([('site_id',1),('request_id',1),('at',-1)],name='correction_history')
        self.db.assignment_corrections.create_index('expires_at',expireAfterSeconds=0,name='correction_retention')
        self.db.data_deletion_jobs.create_index('scope_key',unique=True,name='deletion_scope_unique')
        self.db.data_deletion_jobs.create_index([('state',1),('next_attempt_at',1)],name='deletion_delivery')
        self.db.purge_sessions.create_index('parent_job',name='purge_parent')
        for name in ('deleted_sessions','deleted_requests'):
            self.db[name].create_index('expires_at',expireAfterSeconds=0,name='tombstone_retention')

    def _audit(self,actor,action,target,reason,session):
        now=self.records.now()
        self.db.assessment_audit.insert_one({'_id':'aud_'+uuid4().hex,'schema_version':1,
            'site_id':actor.site_id,'actor':actor.user_id,'action':action,'target_id':target,
            'reason':reason,'at':now,'expires_at':now+timedelta(days=90)},session=session)

    def correct_assignment(self,actor,device_id,session_id,target_assessment_id,expected_version,*,reason,evidence_ref):
        if not isinstance(device_id,str) or not re.fullmatch(r'[A-Za-z0-9_-]{1,31}',device_id):raise InvalidRecord('invalid_device_id')
        if not isinstance(session_id,str) or not re.fullmatch(r'[A-Za-z0-9_.:-]{1,79}',session_id):raise InvalidRecord('invalid_session_id')
        if reason not in CORRECTION_REASONS:raise InvalidRecord('correction_reason_required')
        if not isinstance(evidence_ref,str) or not re.fullmatch(r'evd_[0-9a-f]{32}',evidence_ref):raise InvalidRecord('opaque_evidence_reference_required')
        self.records._version(expected_version);identifier(target_assessment_id,'asm')
        def operation(session):
            self.records._role(actor,session,admin=True)
            assignment=self.db.session_assignments.find_one({'device_id':device_id,'session_id':session_id,'site_id':actor.site_id},session=session)
            if not assignment:raise RecordNotFound('assignment_not_found')
            if assignment['assignment_version']!=expected_version:raise RecordConflict('assignment_version_conflict')
            r=self.db.measurement_requests.find_one({'_id':assignment['request_id'],'site_id':actor.site_id},session=session)
            lease=self.db.device_leases.find_one({'_id':device_id,'site_id':actor.site_id},session=session)
            if not r or not r.get('finalized') or not r.get('metadata_finalized') or r.get('binding_conflict') or not lease or lease.get('owner_request'):
                raise InvalidState('closed_reconciled_request_required')
            old=self.records._assessment(actor,assignment['assessment_id'],session)
            target=self.records._assessment(actor,target_assessment_id,session)
            if target['_id']==old['_id']:raise InvalidRecord('binding_unchanged')
            if old.get('active_request_id') or target.get('active_request_id') or target.get('current_result_id'):
                raise InvalidState('assessment_busy_or_has_result')
            if target['status'] not in ('submitted','needs_remeasure'):raise InvalidState('target_assessment_not_ready')
            original_patient=self.records._patient(actor,old['patient_id'],session)
            patient=self.records._patient(actor,target['patient_id'],session)
            self.records._guard_patient(actor,original_patient,session)
            if patient['_id']!=original_patient['_id']:self.records._guard_patient(actor,patient,session)
            now=self.records.now();correction_id='cor_'+uuid4().hex;new_version=expected_version+1
            correction={'_id':correction_id,'schema_version':1,'site_id':actor.site_id,'request_id':r['_id'],
                'device_id':device_id,'session_id':session_id,'actor':actor.user_id,'reason':reason,
                'evidence_ref':evidence_ref,'old_patient_id':assignment['patient_id'],'old_assessment_id':old['_id'],
                'new_patient_id':target['patient_id'],'new_assessment_id':target['_id'],
                'before_version':expected_version,'after_version':new_version,'at':now,'expires_at':now+timedelta(days=90)}
            self.db.assignment_corrections.insert_one(correction,session=session)
            changed=self.db.session_assignments.update_one({'_id':assignment['_id'],'assignment_version':expected_version},
                {'$set':{'patient_id':target['patient_id'],'assessment_id':target['_id'],'assignment_version':new_version,
                    'source':'admin_correction','correction_id':correction_id,'current_result_id':None,'needs_recompute':True}},session=session)
            if changed.matched_count!=1:raise RecordConflict('assignment_changed')
            changed=self.db.measurement_requests.update_one({'_id':r['_id'],'version':r['version']},
                {'$set':{'patient_id':target['patient_id'],'assessment_id':target['_id'],'current_result_id':None,
                    'needs_recompute':True,'updated_at':now,'origin_binding':r.get('origin_binding',{
                        'patient_id':assignment['patient_id'],'assessment_id':old['_id']}),'correction_id':correction_id},
                 '$inc':{'version':1}},session=session)
            if changed.matched_count!=1:raise RecordConflict('request_changed')
            self.db.assessment_results.update_many({'request_id':r['_id'],'site_id':actor.site_id,
                'superseded_by_assignment':{'$ne':True}}, {'$set':{'superseded_by_assignment':True,
                    'superseded_at':now,'superseded_reason':'assignment_corrected','correction_id':correction_id}},session=session)
            self.db.analysis_jobs.update_many({'request_id':r['_id'],'state':{'$in':['pending','retry','running']}},
                {'$set':{'state':'stale','claim_token':None,'error_code':'assignment_corrected'}},session=session)
            if old.get('result_request_id')==r['_id']:
                self.db.assessments.update_one({'_id':old['_id'],'version':old['version']},
                    {'$set':{'current_result_id':None,'result_request_id':None,'status':'needs_remeasure'},'$inc':{'version':1}},session=session)
            self.db.assessments.update_one({'_id':target['_id'],'version':target['version']},
                {'$set':{'current_result_id':None,'result_request_id':r['_id'],'status':'needs_remeasure'},'$inc':{'version':1}},session=session)
            recompute='not_available'
            try:
                key=self.results._prepare(r['_id'],revision=True,session=session)
                recompute='queued' if key.startswith('ana_') else 'already_saved'
            except (InvalidState,RecordConflict) as exc:recompute=str(exc)
            self.db.assignment_corrections.update_one({'_id':correction_id},{'$set':{'recompute_state':recompute}},session=session)
            self._audit(actor,'assignment_corrected',r['_id'],reason,session)
            return {**correction,'recompute_state':recompute}
        return self.records._write(operation)

    def _delete_request(self,actor,kind,target_id,expected_version,reason):
        if reason not in DELETION_REASONS:raise InvalidRecord('deletion_reason_required')
        self.records._version(expected_version)
        identifier(target_id,'pat' if kind=='patient' else 'asm')
        def operation(session):
            self.records._role(actor,session,admin=True)
            collection=self.db.patients if kind=='patient' else self.db.assessments
            row=collection.find_one({'_id':target_id,'site_id':actor.site_id},session=session)
            if not row:raise RecordNotFound(kind+'_not_found')
            scope=actor.site_id+':'+kind+':'+target_id
            existing=self.db.data_deletion_jobs.find_one({'scope_key':scope},session=session)
            if existing:
                if existing['reason']!=reason:raise RecordConflict('deletion_intent_conflict')
                return existing['_id']
            now=self.records.now();job_id='del_'+uuid4().hex
            changed=collection.update_one({'_id':target_id,'version':expected_version},
                {'$set':{'status':'deletion_pending','updated_at':now},'$inc':{'version':1}},session=session)
            if changed.matched_count!=1:raise RecordConflict('version_conflict')
            self.db.data_deletion_jobs.insert_one({'_id':job_id,'schema_version':1,'scope_key':scope,
                'site_id':actor.site_id,'kind':kind,'target_id':target_id,
                'patient_id':target_id if kind=='patient' else row['patient_id'],
                'requested_by':actor.user_id,'reason':reason,'state':'pending','created_at':now,
                'next_attempt_at':now,'attempts':0,'claim_token':None,'claim_until':None},session=session)
            self._audit(actor,'deletion_requested',target_id,reason,session)
            return job_id
        return self.records._write(operation)

    def request_delete_patient(self,actor,patient_id,expected_version,*,reason):
        return self._delete_request(actor,'patient',patient_id,expected_version,reason)

    def request_delete_assessment(self,actor,assessment_id,expected_version,*,reason):
        return self._delete_request(actor,'assessment',assessment_id,expected_version,reason)

    def get_deletion(self,actor,job_id):
        self.records._role(actor,admin=True);identifier(job_id,'del')
        row=self.db.data_deletion_jobs.find_one({'_id':job_id,'site_id':actor.site_id})
        if not row:raise RecordNotFound('deletion_not_found')
        return {k:v for k,v in row.items() if k not in ('claim_token','claim_until')}

    def retry_deletion(self,actor,job_id):
        identifier(job_id,'del')
        def operation(session):
            self.records._role(actor,session,admin=True)
            row=self.db.data_deletion_jobs.find_one({'_id':job_id,'site_id':actor.site_id},session=session)
            if not row:raise RecordNotFound('deletion_not_found')
            if row['state'] not in ('retry','blocked','waiting_reconciliation'):raise InvalidState('deletion_not_retryable')
            self.db.data_deletion_jobs.update_one({'_id':job_id,'state':row['state']},
                {'$set':{'state':'pending','claim_token':None,'next_attempt_at':self.records.now()}},session=session)
            self._audit(actor,'deletion_retry_requested',row['target_id'],row['reason'],session)
        self.records._write(operation)

    def export_assessment(self,actor,assessment_id,*,confirmed_patient_id):
        def operation(session):
            self.records._role(actor,session)
            a=self.records._assessment(actor,assessment_id,session)
            if confirmed_patient_id!=a['patient_id']:raise InvalidRecord('patient_confirmation_mismatch')
            patient=self.records._patient(actor,a['patient_id'],session)
            if patient['status']!='active' or not patient['consent']['granted']:raise InvalidState('patient_not_available')
            self.records._guard_patient(actor,patient,session)
            result=self.db.assessment_results.find_one({'_id':a.get('current_result_id'),'site_id':actor.site_id,
                'patient_id':patient['_id'],'assessment_id':a['_id'],'superseded_by_assignment':{'$ne':True}},session=session)
            if result:
                assignment=self.db.session_assignments.find_one({'request_id':result['request_id'],'site_id':actor.site_id,
                    'patient_id':patient['_id'],'assessment_id':a['_id'],'assignment_version':result['assignment_version']},session=session)
                if not assignment or assignment.get('current_result_id')!=result['_id']:raise InvalidState('result_assignment_not_current')
                self.db.session_assignments.update_one({'_id':assignment['_id'],'assignment_version':assignment['assignment_version']},
                    {'$inc':{'export_activity_version':1}},session=session)
            esc=lambda value:escape(str(value),quote=True)
            body=['<!doctype html><html lang="vi"><meta charset="utf-8"><title>Phiếu ghi nhận</title><body>',
                '<h1>Phiếu ghi nhận sức khỏe</h1><p>'+esc(patient['display_name'])+'</p>',
                '<p>Mã hồ sơ: '+esc(patient['_id'])+'</p><p>Lượt: '+esc(a['_id'])+'</p>',
                '<p>Lý do: '+esc(a['reason'])+'</p><p>Ghi chú: '+esc(a['notes'])+'</p>',
                '<pre>'+esc(json.dumps(a['answers'],ensure_ascii=False,sort_keys=True))+'</pre>']
            if result:
                for key,metric in result['metrics'].items():
                    value=metric['value'] if metric['technical_valid'] else 'Chưa có kết quả'
                    body.append('<p>'+esc(key)+': '+esc(value)+' '+esc(metric['unit'])+'</p>')
                body.append('<p>Phiên bản: '+esc(result['algorithm_version'])+'</p>')
            else:body.append('<p>Chưa có kết quả hiện hành đã lưu.</p>')
            body.append('<p>Chỉ số nguyên mẫu chưa hiệu chuẩn, không phải chẩn đoán. Bản tải về nằm ngoài khả năng thu hồi của ứng dụng.</p></body></html>')
            self._audit(actor,'assessment_exported',a['_id'],'confirmed_patient_export',session)
            return ''.join(body)
        return self.records._write(operation)
