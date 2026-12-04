"""DATA-02 repositories. No sensor, MQTT, UI, diagnosis or raw mutations.

Actor is trusted server-side session context, NOT authentication by itself.
Membership/role/enabled status are re-read from Mongo on every operation.
Writes require Mongo transactions; tests may inject a transaction runner.
"""
from dataclasses import dataclass
from datetime import date, datetime, timedelta, timezone
import copy
import hashlib
import json
import math
import re
import unicodedata
from uuid import uuid4

from pymongo import ReturnDocument, ReadPreference
from pymongo.errors import CollectionInvalid,DuplicateKeyError
from pymongo.read_concern import ReadConcern
from pymongo.write_concern import WriteConcern

UTC=timezone.utc
UNSET=object()
KEY=re.compile(r'^[a-z][a-z0-9_]{0,63}$')

class RecordError(ValueError): pass
class InvalidRecord(RecordError): pass
class AccessDenied(RecordError): pass
class RecordNotFound(RecordError): pass
class RecordConflict(RecordError): pass
class InvalidState(RecordError): pass

@dataclass(frozen=True)
class Actor:
    user_id: str
    site_id: str
    session_id: str | None = None

def identifier(value,prefix):
    if not isinstance(value,str) or not re.fullmatch(prefix+r'_[0-9a-f]{32}',value):
        raise InvalidRecord('invalid_'+prefix+'_id')
    return value

def text(value,name,maximum=2000,empty=False):
    if not isinstance(value,str):raise InvalidRecord('invalid_'+name)
    value=unicodedata.normalize('NFC',value).strip()
    if (not empty and not value) or len(value)>maximum or any(ord(c)<32 for c in value):
        raise InvalidRecord('invalid_'+name)
    return value

def instant(value,name):
    if isinstance(value,str):
        try:value=datetime.fromisoformat(value.replace('Z','+00:00'))
        except ValueError as exc:raise InvalidRecord('invalid_'+name) from exc
    if not isinstance(value,datetime) or value.tzinfo is None or value.utcoffset() is None:
        raise InvalidRecord('timezone_required_'+name)
    return value.astimezone(UTC).replace(microsecond=value.microsecond//1000*1000)

def birth_value(value,today):
    if value is None:return None
    if not isinstance(value,dict) or set(value)!={'precision','value'}:raise InvalidRecord('invalid_birth')
    precision=value['precision'];raw=value['value']
    if precision=='year':
        if isinstance(raw,bool) or not isinstance(raw,int) or not today.year-130<=raw<=today.year:
            raise InvalidRecord('invalid_birth_year')
    elif precision=='date':
        if not isinstance(raw,str):raise InvalidRecord('invalid_birth_date')
        try:parsed=date.fromisoformat(raw)
        except ValueError as exc:raise InvalidRecord('invalid_birth_date') from exc
        if parsed.isoformat()!=raw or parsed>today or parsed.year<today.year-130:
            raise InvalidRecord('invalid_birth_date')
    else:raise InvalidRecord('invalid_birth_precision')
    return copy.deepcopy(value)

def age_group(birth,today):
    if birth is None:return 'unknown'
    if birth['precision']=='year':
        difference=today.year-birth['value']
        return 'adult' if difference>=19 else 'minor' if difference<18 else 'unknown'
    d=date.fromisoformat(birth['value'])
    years=today.year-d.year-((today.month,today.day)<(d.month,d.day))
    return 'adult' if years>=18 else 'minor'

def typed_answers(value):
    if not isinstance(value,dict) or len(value)>100:raise InvalidRecord('invalid_answers')
    result={}
    for key,answer in value.items():
        if not isinstance(key,str) or not KEY.fullmatch(key):raise InvalidRecord('invalid_question_key')
        if not isinstance(answer,dict) or set(answer)!={'type','value'}:raise InvalidRecord('invalid_answer')
        kind=answer['type'];v=answer['value']
        if kind=='boolean':
            if type(v) is not bool:raise InvalidRecord('invalid_boolean_answer')
        elif kind=='number':
            if isinstance(v,bool) or not isinstance(v,(float,int)) or abs(v)>1e12 or not math.isfinite(v):
                raise InvalidRecord('invalid_number_answer')
        elif kind in ('text','choice'):v=text(v,'answer',2000 if kind=='text' else 120,empty=kind=='text')
        elif kind=='datetime':v=instant(v,'answer')
        elif kind in ('null','unknown'):
            if v is not None:raise InvalidRecord('invalid_unknown_answer')
        else:raise InvalidRecord('invalid_answer_type')
        result[key]={'type':kind,'value':v}
    return result

def onset_value(value):
    if value is None:return {'value':None,'precision':'unknown','source':'reported'}
    if not isinstance(value,dict) or set(value)!={'value','precision','source'} or value['source']!='reported':
        raise InvalidRecord('invalid_onset')
    result=copy.deepcopy(value)
    if value['precision']=='unknown':
        if value['value'] is not None:raise InvalidRecord('invalid_onset')
    elif value['precision']=='instant':result['value']=instant(value['value'],'onset')
    elif value['precision']=='date':
        try:
            if not isinstance(value['value'],str) or date.fromisoformat(value['value']).isoformat()!=value['value']:
                raise ValueError()
        except ValueError as exc:raise InvalidRecord('invalid_onset') from exc
    else:raise InvalidRecord('invalid_onset')
    return result

class HealthRecords:
    def __init__(self,db,*,clock=None,transaction_runner=None,require_sessions=False):
        if not db.codec_options.tz_aware:raise InvalidRecord('timezone_aware_database_required')
        self.db=db
        self.clock=clock or (lambda:datetime.now(UTC))
        self.transaction_runner=transaction_runner
        self.require_sessions=require_sessions

    def now(self):return instant(self.clock(),'clock')

    def setup(self):
        """Explicit provision step, not called by collector or every UI read."""
        for name in ('sites','users','patients','assessments','assessment_audit','app_operations'):
            try:self.db.create_collection(name)
            except CollectionInvalid:pass
        self.db.sites.create_index('code',unique=True,name='site_code_unique')
        self.db.users.create_index('login',unique=True,name='user_login_unique')
        self.db.patients.create_index([('site_id',1),('status',1),('name_key',1)],name='patient_scope_name')
        self.db.assessments.create_index([('site_id',1),('patient_id',1),('created_at',-1),('_id',-1)],name='assessment_history')
        self.db.assessments.create_index('expires_at',expireAfterSeconds=0,name='assessment_retention')
        self.db.assessment_audit.create_index([('site_id',1),('target_id',1),('at',-1)],name='audit_target')
        self.db.assessment_audit.create_index('expires_at',expireAfterSeconds=0,name='audit_retention')
        self.db.app_operations.create_index('expires_at',expireAfterSeconds=0,name='app_operation_retention')

    def _write(self,operation):
        if self.transaction_runner is not None:return self.transaction_runner(operation)
        with self.db.client.start_session() as session:
            return session.with_transaction(operation,read_concern=ReadConcern('snapshot'),
                                            write_concern=WriteConcern('majority'),
                                            read_preference=ReadPreference.PRIMARY)

    def _role(self,actor,session=None,admin=False,*,touch_session=True):
        if not isinstance(actor,Actor):raise AccessDenied('server_actor_required')
        if self.require_sessions and actor.session_id is None:raise AccessDenied('authentication_required')
        if actor.session_id is not None:
            from health_auth import check_session_actor
            check_session_actor(self,actor,session,touch=touch_session)
        identifier(actor.user_id,'usr');identifier(actor.site_id,'site')
        site=self.db.sites.find_one({'_id':actor.site_id,'enabled':True},session=session)
        user=self.db.users.find_one({'_id':actor.user_id,'enabled':True},session=session)
        roles={m.get('role') for m in (user or {}).get('memberships',[]) if m.get('site_id')==actor.site_id}
        allowed={'admin'} if admin else {'operator','admin'}
        if not site or not roles.intersection(allowed):raise AccessDenied('access_denied')

    def _patient(self,actor,patient_id,session=None):
        identifier(patient_id,'pat')
        row=self.db.patients.find_one({'_id':patient_id,'site_id':actor.site_id},session=session)
        if row is None:raise RecordNotFound('patient_not_found')
        if row.get('status') in ('deletion_pending','purged'):raise RecordNotFound('patient_not_found')
        if row.get('schema_version')!=1:raise InvalidState('unsupported_patient_schema')
        return row

    def _assessment(self,actor,assessment_id,session=None):
        identifier(assessment_id,'asm')
        row=self.db.assessments.find_one({'_id':assessment_id,'site_id':actor.site_id},session=session)
        if row is None:raise RecordNotFound('assessment_not_found')
        if row.get('status')=='deletion_pending':raise RecordNotFound('assessment_not_found')
        if row.get('schema_version')!=1:raise InvalidState('unsupported_assessment_schema')
        self._patient(actor,row['patient_id'],session)
        return row

    @staticmethod
    def _version(version):
        if type(version) is not int or not 1<=version<2147483647:raise InvalidRecord('invalid_version')

    def _audit(self,actor,action,target,old,new,session):
        now=self.now()
        self.db.assessment_audit.insert_one({'_id':'aud_'+uuid4().hex,'schema_version':1,
            'site_id':actor.site_id,'actor':actor.user_id,'action':action,'target_id':target,
            'reason':'operator_action','at':now,'before_version':old,'after_version':new,
            'expires_at':now+timedelta(days=90)},session=session)

    def _guard_patient(self,actor,patient,session):
        # Touch the parent inside the transaction, so concurrent archive/consent
        # edits conflict instead of committing a child against a stale snapshot.
        if patient['status']!='active' or not patient['consent']['granted']:
            raise InvalidState('patient_not_available')
        result=self.db.patients.update_one({'_id':patient['_id'],'site_id':actor.site_id,
            'version':patient['version'],'status':'active','consent.granted':True},
            {'$inc':{'activity_version':1}},session=session)
        if result.matched_count!=1:raise RecordConflict('patient_changed')

    def _patient_document(self,actor,patient_id,display_name,birth,consent_granted,is_demo):
        if consent_granted is not True:raise InvalidRecord('consent_required')
        if type(is_demo) is not bool:raise InvalidRecord('invalid_demo_flag')
        now=self.now();name=text(display_name,'display_name',120)
        return {'_id':patient_id,'schema_version':1,'site_id':actor.site_id,
            'display_name':name,'name_key':unicodedata.normalize('NFKC',name).casefold(),
            'birth':birth_value(birth,now.astimezone(timezone(timedelta(hours=7))).date()),
            'consent':{'granted':True,'at':now,'actor':actor.user_id,'version':1},
            'is_demo':is_demo,'status':'active','version':1,'activity_version':0,
            'created_at':now,'updated_at':now}

    def _operation(self,actor,kind,operation_id,values,session,target_id=None):
        if operation_id is None:return None
        identifier(operation_id,'op')
        encoded=json.dumps(values,sort_keys=True,separators=(',',':'),default=lambda value:value.isoformat())
        intent=hashlib.sha256(encoded.encode()).hexdigest()
        key=hashlib.sha256((actor.site_id+'|'+actor.user_id+'|'+kind+'|'+operation_id).encode()).hexdigest()
        old=self.db.app_operations.find_one({'_id':key},session=session)
        if old:
            if old['intent_digest']!=intent:raise RecordConflict('operation_intent_conflict')
            return old['target_id']
        if target_id is not None:
            self.db.app_operations.insert_one({'_id':key,'site_id':actor.site_id,'actor_id':actor.user_id,
                'kind':kind,'intent_digest':intent,'target_id':target_id,'created_at':self.now(),
                'expires_at':self.now()+timedelta(days=1)},session=session)
        return None

    def create_patient(self,actor,*,display_name,consent_granted,birth=None,is_demo=False,operation_id=None):
        patient_id='pat_'+uuid4().hex
        def operation(session):
            self._role(actor,session)
            row=self._patient_document(actor,patient_id,display_name,birth,consent_granted,is_demo)
            values={k:row[k] for k in ('display_name','birth','is_demo')}
            values['consent_granted']=consent_granted
            previous=self._operation(actor,'patient_create',operation_id,values,session)
            if previous:return self._patient(actor,previous,session)
            self.db.patients.insert_one(row,session=session)
            self._operation(actor,'patient_create',operation_id,values,session,target_id=patient_id)
            self._audit(actor,'patient_created',patient_id,None,1,session)
            return copy.deepcopy(row)
        try:return self._write(operation)
        except DuplicateKeyError:
            if operation_id is None:raise
            return self._write(operation)

    def get_patient(self,actor,patient_id):
        self._role(actor)
        return self._patient(actor,patient_id)

    def list_patients(self,actor,*,name=None,include_archived=False,limit=50):
        self._role(actor)
        if type(limit) is not int or not 1<=limit<=100:raise InvalidRecord('invalid_limit')
        if type(include_archived) is not bool:raise InvalidRecord('invalid_archive_filter')
        query={'site_id':actor.site_id}
        if include_archived:query['status']={'$in':['active','archived']}
        if not include_archived:query['status']='active'
        if name is not None:query['name_key']=unicodedata.normalize('NFKC',text(name,'name',120)).casefold()
        rows=list(self.db.patients.find(query).sort([('created_at',-1),('_id',-1)]).limit(limit))
        if any(row.get('schema_version')!=1 for row in rows):raise InvalidState('unsupported_patient_schema')
        return rows

    def update_patient(self,actor,patient_id,expected_version,*,display_name=UNSET,birth=UNSET,consent_granted=UNSET):
        self._version(expected_version)
        def operation(session):
            self._role(actor,session);old=self._patient(actor,patient_id,session)
            if old['status']!='active':raise InvalidState('patient_archived')
            patch={}
            if display_name is not UNSET:
                name=text(display_name,'display_name',120)
                patch.update(display_name=name,name_key=unicodedata.normalize('NFKC',name).casefold())
            if birth is not UNSET:patch['birth']=birth_value(birth,self.now().astimezone(timezone(timedelta(hours=7))).date())
            if consent_granted is not UNSET:
                if type(consent_granted) is not bool:raise InvalidRecord('invalid_consent')
                patch['consent']={'granted':consent_granted,'at':self.now(),'actor':actor.user_id,'version':old['consent']['version']+1}
            if not patch:raise InvalidRecord('empty_update')
            patch['updated_at']=self.now()
            row=self.db.patients.find_one_and_update({'_id':patient_id,'site_id':actor.site_id,'version':expected_version},
                {'$set':patch,'$inc':{'version':1}},return_document=ReturnDocument.AFTER,session=session)
            if row is None:raise RecordConflict('version_conflict')
            self._audit(actor,'patient_updated',patient_id,expected_version,row['version'],session)
            return row
        return self._write(operation)

    def archive_patient(self,actor,patient_id,expected_version):
        self._version(expected_version)
        def operation(session):
            self._role(actor,session,admin=True);self._patient(actor,patient_id,session)
            row=self.db.patients.find_one_and_update({'_id':patient_id,'site_id':actor.site_id,'version':expected_version,'status':'active'},
                {'$set':{'status':'archived','updated_at':self.now()},'$inc':{'version':1}},
                return_document=ReturnDocument.AFTER,session=session)
            if row is None:raise RecordConflict('version_or_state_conflict')
            self._audit(actor,'patient_archived',patient_id,expected_version,row['version'],session)
            return row
        return self._write(operation)

    def create_assessment(self,actor,patient_id,*,reason,answers=None,onset=None,notes='',questionnaire_version='respiratory-intake-draft-v1',operation_id=None,expected_patient_version=None,strict_questionnaire=False):
        assessment_id='asm_'+uuid4().hex
        def operation(session):
            self._role(actor,session);patient=self._patient(actor,patient_id,session)
            if expected_patient_version is not None:
                self._version(expected_patient_version)
                if patient['version']!=expected_patient_version:raise RecordConflict('patient_version_conflict')
            clean_answers=answers
            if strict_questionnaire:
                from health_questionnaire import sanitize_answers
                clean_answers=sanitize_answers(questionnaire_version,answers)
            row=self._assessment_document(actor,patient,assessment_id,reason,clean_answers,onset,notes,questionnaire_version)
            values={k:row[k] for k in ('patient_id','reason','answers','onset','notes','questionnaire_version')}
            previous=self._operation(actor,'assessment_create',operation_id,values,session)
            if previous:return self._assessment(actor,previous,session)
            self._guard_patient(actor,patient,session)
            self.db.assessments.insert_one(row,session=session)
            self._operation(actor,'assessment_create',operation_id,values,session,target_id=assessment_id)
            self._audit(actor,'assessment_created',assessment_id,None,1,session)
            return copy.deepcopy(row)
        try:return self._write(operation)
        except DuplicateKeyError:
            if operation_id is None:raise
            return self._write(operation)

    def _assessment_document(self,actor,patient,assessment_id,reason,answers,onset,notes,questionnaire_version):
        now=self.now()
        return {'_id':assessment_id,'schema_version':1,'site_id':actor.site_id,'patient_id':patient['_id'],
                'actor_id':actor.user_id,'reason':text(reason,'reason',500),
                'answers':typed_answers({} if answers is None else answers),'onset':onset_value(onset),
                'notes':text(notes,'notes',2000,empty=True),
                'questionnaire_version':text(questionnaire_version,'questionnaire_version',64),
                'review_mode':'demo_only' if patient['is_demo'] else 'record_only',
                'scope':{'age_group':age_group(patient['birth'],now.astimezone(timezone(timedelta(hours=7))).date()),'rules':'unreviewed'},
                'patient_version':patient['version'],'status':'draft','version':1,
                'patient_context':{'birth':copy.deepcopy(patient['birth']),'consent_version':patient['consent']['version']},
                'measured_at':None,'received_at':None,'time_confidence':'unknown',
                'created_at':now,'updated_at':now,'expires_at':None}

    def get_assessment(self,actor,assessment_id):
        self._role(actor)
        return self._assessment(actor,assessment_id)

    def list_assessments(self,actor,patient_id,*,limit=50):
        self._role(actor);self._patient(actor,patient_id)
        if type(limit) is not int or not 1<=limit<=100:raise InvalidRecord('invalid_limit')
        rows=list(self.db.assessments.find({'site_id':actor.site_id,'patient_id':patient_id})
                  .sort([('created_at',-1),('_id',-1)]).limit(limit))
        if any(row.get('schema_version')!=1 for row in rows):raise InvalidState('unsupported_assessment_schema')
        return rows

    def _change_assessment(self,actor,assessment_id,expected_version,patch,submit=False,*,strict_questionnaire=False,operation_id=None):
        self._version(expected_version)
        op_kind='assessment_submit' if submit else 'assessment_update'
        def operation(session):
            self._role(actor,session);old=self._assessment(actor,assessment_id,session)
            if operation_id is not None:
                op_values={'assessment_id':assessment_id,'expected_version':expected_version,'submit':submit,'patch':patch}
                previous=self._operation(actor,op_kind,operation_id,op_values,session)
                if previous:return self._assessment(actor,previous,session)
            if old['status']!='draft':raise InvalidState('assessment_not_draft')
            patient=self._patient(actor,old['patient_id'],session)
            self._guard_patient(actor,patient,session)
            updates=copy.deepcopy(patch)
            if strict_questionnaire:
                from health_questionnaire import sanitize_answers,evaluate_intake
                current_answers=updates.get('answers',old['answers'])
                cleaned=sanitize_answers(old['questionnaire_version'],current_answers)
                updates['answers']=cleaned
                if submit:
                    current_age=age_group(patient['birth'],self.now().astimezone(timezone(timedelta(hours=7))).date())
                    current_onset=updates.get('onset',old['onset'])
                    intake=evaluate_intake(old['questionnaire_version'],cleaned,age_group_value=current_age,
                        onset=current_onset,review_mode=old.get('review_mode','record_only'))
                    if not intake['ready_to_submit']:raise InvalidRecord('questionnaire_incomplete')
                    scope_info={'age_group':current_age,'rules':intake['rules_status'],'in_scope':intake['in_scope'],
                        'out_of_scope_reasons':intake['out_of_scope_reasons']}
            updates['updated_at']=self.now()
            if submit:
                if not strict_questionnaire:
                    scope_info={'age_group':age_group(patient['birth'],self.now().astimezone(timezone(timedelta(hours=7))).date()),'rules':'unreviewed'}
                updates.update(status='submitted',submitted_at=self.now(),patient_version=patient['version'],
                    patient_context={'birth':copy.deepcopy(patient['birth']),'consent_version':patient['consent']['version']},
                    scope=scope_info)
            row=self.db.assessments.find_one_and_update({'_id':assessment_id,'site_id':actor.site_id,'version':expected_version,'status':'draft'},
                {'$set':updates,'$inc':{'version':1}},return_document=ReturnDocument.AFTER,session=session)
            if row is None:raise RecordConflict('version_conflict')
            if operation_id is not None:
                self._operation(actor,op_kind,operation_id,{'assessment_id':assessment_id,'expected_version':expected_version,'submit':submit,'patch':patch},session,target_id=assessment_id)
            self._audit(actor,'assessment_submitted' if submit else 'assessment_updated',assessment_id,expected_version,row['version'],session)
            return row
        try:return self._write(operation)
        except DuplicateKeyError:
            if operation_id is None:raise
            return self._write(operation)

    def update_assessment(self,actor,assessment_id,expected_version,*,answers=UNSET,onset=UNSET,reason=UNSET,notes=UNSET,strict_questionnaire=False,operation_id=None):
        patch={}
        if answers is not UNSET:patch['answers']=typed_answers(answers)
        if onset is not UNSET:patch['onset']=onset_value(onset)
        if reason is not UNSET:patch['reason']=text(reason,'reason',500)
        if notes is not UNSET:patch['notes']=text(notes,'notes',2000,empty=True)
        if not patch:raise InvalidRecord('empty_update')
        return self._change_assessment(actor,assessment_id,expected_version,patch,
            strict_questionnaire=strict_questionnaire,operation_id=operation_id)

    def submit_assessment(self,actor,assessment_id,expected_version,*,strict_questionnaire=False,operation_id=None):
        return self._change_assessment(actor,assessment_id,expected_version,{},submit=True,
            strict_questionnaire=strict_questionnaire,operation_id=operation_id)

    def cancel_assessment(self,actor,assessment_id,expected_version):
        self._version(expected_version)
        def operation(session):
            self._role(actor,session);old=self._assessment(actor,assessment_id,session)
            if old['status']=='cancelled':return old
            if old['status'] not in ('draft','submitted','needs_remeasure'):raise InvalidState('assessment_not_cancellable')
            if old.get('active_request_id'):raise InvalidState('active_request_must_cancel_first')
            patient=self._patient(actor,old['patient_id'],session)
            self._guard_patient(actor,patient,session)
            now=self.now()
            row=self.db.assessments.find_one_and_update(
                {'_id':assessment_id,'site_id':actor.site_id,'version':expected_version,'status':old['status'],'active_request_id':{'$in':[None]}},
                {'$set':{'status':'cancelled','cancelled_at':now,'updated_at':now},'$inc':{'version':1}},
                return_document=ReturnDocument.AFTER,session=session)
            if row is None:raise RecordConflict('version_or_state_conflict')
            self._audit(actor,'assessment_cancelled',assessment_id,expected_version,row['version'],session)
            return row
        return self._write(operation)
