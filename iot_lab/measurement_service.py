"""DATA-03 request/lease/outbox service. No patient data is sent to devices.

Live use is opt-in; device request-status ingestion/assignment is DATA-04.
DB mutation uses DATA-02 transactions; publisher injection permits offline tests.
"""
import copy
from datetime import datetime,timedelta
import re
from uuid import uuid4
from pymongo import ReturnDocument
from pymongo.errors import CollectionInvalid,DuplicateKeyError
from health_records import (Actor,AccessDenied,InvalidRecord,InvalidState,
                            RecordConflict,RecordNotFound,identifier)
from measurement_contract import canonical,digest,validate_message,validate_topic,idle_proven

REQUEST_TERMINAL={'completed','failed','cancelled','rejected','expired'}
PENDING={'pending','retry','inflight'}
FRESH_SECONDS=15

class DeviceBusy(RecordConflict): pass
class DeviceNotReady(InvalidState): pass

def device_id(value):
    if not isinstance(value,str) or not re.fullmatch(r'[A-Za-z0-9_-]{1,31}',value):
        raise InvalidRecord('invalid_device_id')
    return value

def json_values(value):
    if isinstance(value,datetime):return value.isoformat(timespec='milliseconds')
    if isinstance(value,dict):return {k:json_values(v) for k,v in value.items()}
    if isinstance(value,list):return [json_values(v) for v in value]
    return value

class MeasurementService:
    def __init__(self,records):
        self.records=records;self.db=records.db

    def now(self):return self.records.now()

    def _system_audit(self,action,request_id,site,reason,session):
        now=self.now()
        self.db.assessment_audit.insert_one({'_id':'aud_'+uuid4().hex,'schema_version':1,
            'site_id':site,'actor':'service:measurement_worker','action':action,
            'target_id':request_id,'reason':reason,'at':now,'expires_at':now+timedelta(days=90)},session=session)

    def setup(self):
        for name in ('devices','measurement_requests','device_leases','measurement_outbox','device_observations'):
            try:self.db.create_collection(name)
            except CollectionInvalid:pass
        self.db.measurement_requests.create_index([('site_id',1),('actor_id',1),('operation_id',1)],unique=True,name='request_operation_unique')
        self.db.measurement_requests.create_index([('site_id',1),('assessment_id',1),('created_at',-1)],name='request_history')
        self.db.measurement_outbox.create_index([('state',1),('next_attempt_at',1)],name='measurement_dispatch')
        self.db.measurement_outbox.create_index('request_id',name='outbox_request')
        self.db.devices.create_index([('site_id',1),('enabled',1)],name='device_scope')
        # No TTL for an owned/reconciling lease or unfinalized request/outbox.

    def _device(self,actor,device,session=None):
        device_id(device)
        row=self.db.devices.find_one({'_id':device,'site_id':actor.site_id},session=session)
        if row is None:raise RecordNotFound('device_not_found')
        if row.get('schema_version')!=1:raise InvalidState('unsupported_device_schema')
        return row

    def register_device(self,actor,device):
        device_id(device)
        def operation(session):
            self.records._role(actor,session,admin=True);now=self.now()
            self.db.devices.update_one({'_id':device},{'$setOnInsert':{
                'schema_version':1,'site_id':actor.site_id,'mode':'HOME_ASSESSMENT',
                'protocol_version':1,'enabled':True,'version':1,'created_at':now,'updated_at':now,
                'observed_boot_id':None,'observed_at':None,'last_seen':None,'clock_synced':False}},upsert=True,session=session)
            row=self._device(actor,device,session)
            self.db.device_leases.update_one({'_id':device},{'$setOnInsert':{
                'schema_version':1,'site_id':actor.site_id,'version':1,'state':'reconciling',
                'fence':0,'owner_request':None,'lease_token':None,'deadline':None,'created_at':now,'updated_at':now,
                'embedded_start':None,'request_snapshot':None,'query_id':None}},upsert=True,session=session)
            return row
        return self.records._write(operation)

    def _outbox(self,device,site,kind,request=None,boot=None,actor_id=None):
        now=self.now();command_id='cmd_'+uuid4().hex
        payload={'schema_version':1,'type':kind,'device_id':device,'command_id':command_id,
            'request_id':request['_id'] if request else None,
            'lease_token':request['lease_token'] if request else None,
            'fence':request['fence'] if request else None,'expected_boot_id':boot,
            'issued_at_s':int(now.timestamp()),'expires_at_s':int(now.timestamp())+30}
        validate_message('command',payload)
        return {'_id':command_id,'schema_version':1,'site_id':site,'actor_id':actor_id,
            'device_id':device,'request_id':payload['request_id'],'type':kind,
            'payload':payload,'payload_digest':digest(payload),'state':'pending','attempts':0,
            'created_at':now,'not_after':datetime.fromtimestamp(payload['expires_at_s'],tz=now.tzinfo),
            'first_attempt_at':None,'next_attempt_at':now,'claim_token':None,'claim_until':None}

    def _query(self,lease,session):
        now=self.now()
        existing=self.db.measurement_outbox.find_one({'_id':lease.get('query_id')},session=session)
        if existing and existing['state'] in PENDING and existing['not_after']>now and (
                existing.get('first_attempt_at') is None or now-existing['first_attempt_at']<timedelta(seconds=FRESH_SECONDS)):
            return existing
        if existing and existing['state'] in PENDING:
            self.db.measurement_outbox.update_one({'_id':existing['_id']},{'$set':{'state':'expired'}},session=session)
        job=self._outbox(lease['_id'],lease['site_id'],'query')
        job['lease_owner']=lease.get('owner_request');job['lease_fence']=lease['fence']
        self.db.measurement_outbox.insert_one(job,session=session)
        changed=self.db.device_leases.update_one({'_id':lease['_id'],'version':lease['version']},
            {'$set':{'query_id':job['_id'],'updated_at':now},'$inc':{'version':1}},session=session)
        if changed.matched_count!=1:raise RecordConflict('lease_changed')
        return job

    def list_devices(self,actor,*,assessment_id=None):
        self.records._role(actor)
        active_req_id=None
        if assessment_id is not None:
            assessment=self.records._assessment(actor,assessment_id)
            active_req_id=assessment.get('active_request_id')
        now=self.now()
        rows=list(self.db.devices.find({'site_id':actor.site_id}).sort('_id',1).limit(50))
        out=[]
        for d in rows:
            lease=self.db.device_leases.find_one({'_id':d['_id'],'site_id':actor.site_id}) or {}
            observed_at=d.get('observed_at')
            age_s=max(0.0,(now-observed_at).total_seconds()) if observed_at else None
            fresh=bool(observed_at is not None and (now-observed_at)<timedelta(seconds=FRESH_SECONDS))
            lease_state=lease.get('state','reconciling')
            owner_req=lease.get('owner_request')
            busy=bool(lease_state!='idle' or owner_req is not None)
            owned_by_assessment=bool(active_req_id and owner_req and owner_req==active_req_id)
            reasons=[]
            if not d.get('enabled'):reasons.append('device_disabled')
            if d.get('mode')!='HOME_ASSESSMENT':reasons.append('wrong_mode')
            if d.get('protocol_version')!=1:reasons.append('unsupported_protocol')
            if not d.get('clock_synced'):reasons.append('clock_untrusted')
            if observed_at is None:reasons.append('never_observed')
            elif not fresh:reasons.append('observation_stale')
            if busy:reasons.append('device_busy' if owner_req else 'device_reconciling')
            if lease.get('fence',0)>=2147483647:reasons.append('fence_exhausted')
            query_info=None
            if lease.get('query_id'):
                q=self.db.measurement_outbox.find_one({'_id':lease['query_id'],'site_id':actor.site_id})
                if q:
                    query_info={'command_id':q['_id'],'state':q['state'],'attempts':q.get('attempts',0),
                        'first_attempt_at':q.get('first_attempt_at'),'not_after':q.get('not_after')}
            out.append({
                '_id':d['_id'],'site_id':d['site_id'],'mode':d.get('mode'),
                'protocol_version':d.get('protocol_version'),'enabled':bool(d.get('enabled')),
                'last_seen':d.get('last_seen'),'observed_at':observed_at,
                'age_seconds':round(age_s,1) if age_s is not None else None,
                'fresh':fresh,'clock_synced':bool(d.get('clock_synced')),
                'observed_boot_id':d.get('observed_boot_id'),
                'lease_state':lease_state,'busy':busy,
                'owned_by_assessment':owned_by_assessment,
                'ready_for_request':len(reasons)==0,'readiness_reasons':reasons,
                'pending_query':query_info,
            })
        return out

    def probe_device(self,actor,device):
        def operation(session):
            self.records._role(actor,session);self._device(actor,device,session)
            lease=self.db.device_leases.find_one({'_id':device,'site_id':actor.site_id},session=session)
            if lease is None:raise DeviceNotReady('device_not_provisioned')
            return self._query(lease,session)
        return self.records._write(operation)

    def create_request(self,actor,assessment_id,device,operation_id):
        if not isinstance(actor,Actor):raise AccessDenied('server_actor_required')
        identifier(operation_id,'op');identifier(assessment_id,'asm');device_id(device)
        intent=digest({'assessment_id':assessment_id,'device_id':device})
        request_id='req_'+uuid4().hex;token=uuid4().hex
        key={'site_id':actor.site_id,'actor_id':actor.user_id,'operation_id':operation_id}
        def operation(session):
            self.records._role(actor,session)
            previous=self.db.measurement_requests.find_one(key,session=session)
            if previous:
                if previous['intent_digest']!=intent:raise RecordConflict('operation_conflict')
                return previous
            assessment=self.records._assessment(actor,assessment_id,session)
            if assessment.get('active_request_id'):raise DeviceBusy('assessment_busy')
            allow_remeasure=assessment['status'] in ('submitted','needs_remeasure')
            if assessment['status']=='completed' and assessment.get('current_result_id'):
                cur_res=self.db.assessment_results.find_one({'_id':assessment['current_result_id'],'site_id':actor.site_id},session=session)
                if cur_res and cur_res.get('outcome') in ('partial','quality_failed'):
                    allow_remeasure=True
            if not allow_remeasure:
                raise InvalidState('assessment_not_available')
            patient=self.records._patient(actor,assessment['patient_id'],session)
            registry=self._device(actor,device,session);now=self.now()
            if (not registry.get('enabled') or registry.get('mode')!='HOME_ASSESSMENT' or
                registry.get('protocol_version')!=1 or not registry.get('clock_synced') or
                registry.get('observed_at') is None or now-registry['observed_at']>=timedelta(seconds=FRESH_SECONDS)):
                raise DeviceNotReady('fresh_home_device_required')
            lease=self.db.device_leases.find_one({'_id':device,'site_id':actor.site_id},session=session)
            if not lease or lease['state']!='idle' or lease.get('owner_request'):
                raise DeviceBusy('device_busy')
            if lease['fence']>=2147483647:raise DeviceNotReady('fence_exhausted')
            request={'_id':request_id,'schema_version':1,**key,'assessment_id':assessment_id,
                'patient_id':patient['_id'],'device_id':device,'intent_digest':intent,
                'input_digest':digest(json_values({k:assessment[k] for k in (
                    'patient_id','patient_version','answers','onset','reason','notes','scope','questionnaire_version')})),
                'lease_token':token,'fence':lease['fence']+1,'state':'created','version':1,
                'session_id':None,'device_state':None,'start_acknowledged':False,
                'cancel_requested':False,'cancel_outbox':None,'finalized':False,'metadata_finalized':False,
                'created_at':now,'updated_at':now,'deadline':now+timedelta(seconds=600),
                'phase_budgets_seconds':{'confirmation':120,'search':60,'upload':300,'analysis':30}}
            job=self._outbox(device,actor.site_id,'start',request,registry['observed_boot_id'],actor.user_id)
            request.update(start_command_id=job['_id'],start_expires_at=job['not_after'],
                phase_deadlines={'start':job['not_after'],'confirmation':None,'search':None,'upload':None,'analysis':None})
            self.records._guard_patient(actor,patient,session)
            claimed=self.db.device_leases.update_one({'_id':device,'site_id':actor.site_id,
                'state':'idle','version':lease['version'],'owner_request':None},
                {'$set':{'state':'held','fence':request['fence'],'owner_request':request_id,
                    'lease_token':token,'deadline':request['deadline'],'embedded_start':job,
                    'request_snapshot':request,'query_id':None,'updated_at':now},'$inc':{'version':1}},session=session)
            if claimed.matched_count!=1:raise DeviceBusy('device_busy')
            self.db.measurement_requests.insert_one(request,session=session)
            self.db.measurement_outbox.insert_one(job,session=session)
            changed=self.db.assessments.update_one({'_id':assessment_id,'site_id':actor.site_id,
                'version':assessment['version'],'status':assessment['status']},
                {'$set':{'status':'waiting_measurement','active_request_id':request_id,'updated_at':now},
                 '$inc':{'version':1}},session=session)
            if changed.matched_count!=1:raise RecordConflict('assessment_changed')
            self.records._audit(actor,'measurement_requested',request_id,None,1,session)
            return request
        try:return self.records._write(operation)
        except DuplicateKeyError:
            self.records._role(actor)
            previous=self.db.measurement_requests.find_one(key)
            if previous and previous['intent_digest']==intent:return previous
            raise RecordConflict('operation_conflict')

    def get_request(self,actor,request_id):
        self.records._role(actor);identifier(request_id,'req')
        row=self.db.measurement_requests.find_one({'_id':request_id,'site_id':actor.site_id})
        if row is None:raise RecordNotFound('request_not_found')
        self.records._patient(actor,row['patient_id'])
        return row

    def list_requests(self,actor,assessment_id):
        self.records._role(actor)
        self.records._assessment(actor,assessment_id)
        rows=list(self.db.measurement_requests.find({'site_id':actor.site_id,'assessment_id':assessment_id})
                  .sort([('created_at',-1),('_id',-1)]).limit(50))
        out=[]
        for r in rows:
            assignment=self.db.session_assignments.find_one({'request_id':r['_id'],'site_id':actor.site_id})
            outbox=self.db.measurement_outbox.find_one({'_id':r.get('start_command_id'),'site_id':actor.site_id})
            cancel_outbox=r.get('cancel_outbox')
            cancel_state=None
            if cancel_outbox:
                co=self.db.measurement_outbox.find_one({'_id':cancel_outbox.get('_id'),'site_id':actor.site_id})
                if co:cancel_state={'state':co['state'],'attempts':co.get('attempts',0)}
            item={k:v for k,v in r.items() if k not in ('lease_token','cancel_outbox')}
            item['start_outbox']={'state':outbox['state'],'attempts':outbox.get('attempts',0)} if outbox else None
            item['cancel_outbox_state']=cancel_state
            item['assignment']={'raw_state':assignment.get('raw_state'),'source':assignment.get('source'),
                'assignment_version':assignment.get('assignment_version')} if assignment else None
            out.append(item)
        return out

    def cancel_request(self,actor,request_id):
        identifier(request_id,'req')
        def operation(session):
            self.records._role(actor,session)
            request=self.db.measurement_requests.find_one({'_id':request_id,'site_id':actor.site_id},session=session)
            if request is None:raise RecordNotFound('request_not_found')
            if request['actor_id']!=actor.user_id:self.records._role(actor,session,admin=True)
            if request['state'] in REQUEST_TERMINAL or request['cancel_requested']:return request
            row=self.db.measurement_requests.find_one_and_update({'_id':request_id,'version':request['version']},
                {'$set':{'cancel_requested':True,'state':'reconciling','updated_at':self.now()},'$inc':{'version':1}},
                return_document=ReturnDocument.AFTER,session=session)
            if row is None:raise RecordConflict('request_changed')
            self.records._audit(actor,'measurement_cancel_requested',request_id,request['version'],row['version'],session)
            return row
        return self.records._write(operation)

    def repair_and_reconcile(self,limit=50):
        """Restart recovery from durable lease, never from the latest raw session."""
        for item in self.db.device_leases.find().limit(limit):
            def operation(session):
                lease=self.db.device_leases.find_one({'_id':item['_id']},session=session)
                if lease.get('owner_request') is None:
                    if lease['state']=='reconciling':self._query(lease,session)
                    return
                request=self.db.measurement_requests.find_one({'_id':lease['owner_request']},session=session)
                if request is None:
                    request=copy.deepcopy(lease['request_snapshot'])
                    if not request:raise InvalidState('missing_request_snapshot')
                    request['state']='reconciling'
                    self.db.measurement_requests.insert_one(request,session=session)
                    self._system_audit('request_recovered',request['_id'],lease['site_id'],'lease_snapshot',session)
                    self.db.device_leases.update_one({'_id':lease['_id']},
                        {'$set':{'state':'reconciling','updated_at':self.now()},'$inc':{'version':1}},session=session)
                    lease['state']='reconciling'
                    lease['version']+=1
                if (request['_id']!=lease['owner_request'] or request['device_id']!=lease['_id'] or
                    request['site_id']!=lease['site_id'] or any(request[k]!=lease[k] for k in ('lease_token','fence'))):
                    raise RecordConflict('lease_identity_conflict')
                embedded=lease.get('embedded_start')
                if embedded and not request.get('start_acknowledged'):
                    self.db.measurement_outbox.update_one({'_id':embedded['_id']},
                        {'$setOnInsert':embedded},upsert=True,session=session)
                now=self.now()
                if request['cancel_requested']:
                    registry=self.db.devices.find_one({'_id':lease['_id']},session=session)
                    cancel=request.get('cancel_outbox')
                    if not cancel or cancel['not_after']<=now:
                        cancel=self._outbox(lease['_id'],lease['site_id'],'cancel',request,registry['observed_boot_id'])
                        self.db.measurement_requests.update_one({'_id':request['_id']},
                            {'$set':{'cancel_outbox':cancel,'updated_at':now},'$inc':{'version':1}},session=session)
                    self.db.measurement_outbox.update_one({'_id':cancel['_id']},
                        {'$setOnInsert':cancel},upsert=True,session=session)
                needs_query=(request['cancel_requested'] or request.get('finalized') or request['state'] in REQUEST_TERMINAL or
                    lease['state']=='reconciling' or lease['deadline']<=now or
                    (not request.get('start_acknowledged') and request['start_expires_at']<=now))
                if needs_query:
                    if lease['state']!='reconciling':
                        changed=self.db.device_leases.update_one({'_id':lease['_id'],'version':lease['version']},
                            {'$set':{'state':'reconciling','updated_at':now},'$inc':{'version':1}},session=session)
                        if changed.matched_count!=1:raise RecordConflict('lease_changed')
                        lease['version']+=1;lease['state']='reconciling'
                    if request['state'] not in REQUEST_TERMINAL and request['state']!='reconciling':
                        self.db.measurement_requests.update_one({'_id':request['_id']},
                            {'$set':{'state':'reconciling','updated_at':now},'$inc':{'version':1}},session=session)
                    self._query(lease,session)
            self.records._write(operation)

    def _start_allowed(self,job):
        request=self.db.measurement_requests.find_one({'_id':job['request_id']})
        lease=self.db.device_leases.find_one({'_id':job['device_id']})
        if not request or not lease or request['state'] not in ('created','dispatched') or request.get('cancel_requested') or request.get('start_acknowledged'):
            return False
        if (lease.get('owner_request')!=request['_id'] or lease['lease_token']!=request['lease_token'] or
                lease['fence']!=request['fence']):return False
        try:
            actor=Actor(request['actor_id'],request['site_id']);self.records._role(actor)
            patient=self.records._patient(actor,request['patient_id'])
            device=self._device(actor,job['device_id'])
            allowed=(patient['status']=='active' and patient['consent']['granted'] and device['enabled'] and
                     device['mode']=='HOME_ASSESSMENT' and device['protocol_version']==1 and
                     device['observed_boot_id']==job['payload']['expected_boot_id'])
        except (AccessDenied,RecordNotFound,InvalidState):allowed=False
        if not allowed:
            self.db.measurement_requests.update_one({'_id':request['_id']},
                {'$set':{'cancel_requested':True,'state':'reconciling','cancel_reason':'authorization_or_device_changed',
                         'updated_at':self.now()},'$inc':{'version':1}})
        return allowed

    def tick(self,publisher,limit=20):
        self.repair_and_reconcile()
        now=self.now()
        self.db.measurement_outbox.update_many({'state':{'$in':list(PENDING)},'not_after':{'$lte':now}},
                                               {'$set':{'state':'expired'}})
        if publisher is None:return 0
        attempts=0
        for _ in range(limit):
            now=self.now();claim=uuid4().hex
            job=self.db.measurement_outbox.find_one_and_update({'not_after':{'$gt':now},
                '$or':[{'state':{'$in':['pending','retry']},'next_attempt_at':{'$lte':now}},
                       {'state':'inflight','claim_until':{'$lte':now}}]},
                {'$set':{'state':'inflight','claim_token':claim,'claim_until':now+timedelta(seconds=5)}},
                sort=[('next_attempt_at',1),('_id',1)],return_document=ReturnDocument.AFTER)
            if job is None:break
            try:
                validate_message('command',job['payload'])
                if (digest(job['payload'])!=job['payload_digest'] or
                    job['payload']['command_id']!=job['_id'] or
                    job['payload']['device_id']!=job['device_id'] or
                    job['payload']['request_id']!=job['request_id']):
                    raise RecordConflict('outbox_digest_or_identity_conflict')
            except ValueError:
                self.db.measurement_outbox.update_one({'_id':job['_id'],'claim_token':claim},
                    {'$set':{'state':'conflict'}})
                self.db.device_leases.update_one({'_id':job['device_id']},{'$set':{'state':'reconciling'}})
                continue
            owner=self.db.device_leases.find_one({'_id':job['device_id']})
            allowed=bool(owner)
            if job['type']=='query':allowed=allowed and owner.get('query_id')==job['_id']
            elif job['type']=='cancel':allowed=allowed and owner.get('owner_request')==job['request_id'] and owner['fence']==job['payload']['fence'] and owner['lease_token']==job['payload']['lease_token']
            elif job['type']=='start':allowed=allowed and self._start_allowed(job)
            if not allowed:
                self.db.measurement_outbox.update_one({'_id':job['_id'],'claim_token':claim,'state':'inflight'},
                                                    {'$set':{'state':'suppressed'}})
                continue
            if self.now()>=job['not_after']:
                self.db.measurement_outbox.update_one({'_id':job['_id'],'claim_token':claim},
                    {'$set':{'state':'expired'}})
                continue
            started=job.get('first_attempt_at') or now
            self.db.measurement_outbox.update_one({'_id':job['_id'],'claim_token':claim},
                {'$set':{'first_attempt_at':started,'last_attempt_at':now},'$inc':{'attempts':1}})
            if job['type']=='start':
                self.db.measurement_requests.update_one({'_id':job['request_id'],'state':'created'},
                    {'$set':{'state':'dispatched','updated_at':now},'$inc':{'version':1}})
            rc=None;error=None
            try:
                info=publisher.publish(f"iot/{job['device_id']}/measurement_control",canonical(job['payload']).decode('ascii'),qos=1,retain=False)
                rc=int(info.rc)
            except Exception as exc:error=type(exc).__name__
            attempts+=1
            # A synchronous reply can finish this job during publish; do not undo it.
            self.db.measurement_outbox.update_one({'_id':job['_id'],'claim_token':claim,'state':'inflight'},
                {'$set':{'state':'retry','last_transport_rc':rc,'last_error_type':error,
                    'next_attempt_at':self.now()+timedelta(seconds=min(10,2**min(job['attempts']+1,4))),
                    'claim_token':None,'claim_until':None}})
        return attempts

    def record_device_observation(self,topic,payload,retained=False):
        snapshot=validate_message('device_status',payload)
        validate_topic('device_status',snapshot,topic,retained)
        def operation(session):
            now=self.now()
            job=self.db.measurement_outbox.find_one({'_id':snapshot['command_id'],'type':'query','device_id':snapshot['device_id']},session=session)
            if not job or job.get('first_attempt_at') is None or now-job['first_attempt_at']>=timedelta(seconds=FRESH_SECONDS):
                raise InvalidState('stale_or_unsent_query')
            old=self.db.device_observations.find_one({'_id':job['_id']},session=session)
            if old:
                if old['digest']!=digest(snapshot):raise RecordConflict('query_response_conflict')
                return 'duplicate'
            lease=self.db.device_leases.find_one({'_id':snapshot['device_id'],'site_id':job['site_id']},session=session)
            if not lease or lease.get('query_id')!=job['_id']:raise InvalidState('superseded_query')
            registry=self.db.devices.find_one({'_id':snapshot['device_id']},session=session)
            if registry is None or snapshot['last_fence']<registry.get('last_fence',0):
                raise RecordConflict('device_fence_regressed')
            self.db.device_observations.insert_one({'_id':job['_id'],'schema_version':1,'site_id':job['site_id'],
                'device_id':snapshot['device_id'],'boot_id':snapshot['boot_id'],'payload':snapshot,
                'digest':digest(snapshot),'received_at':now},session=session)
            self.db.measurement_outbox.update_one({'_id':job['_id']},{'$set':{'state':'responded'}},session=session)
            self.db.devices.update_one({'_id':snapshot['device_id'],'site_id':job['site_id']},
                {'$set':{'observed_boot_id':snapshot['boot_id'],'observed_at':now,'last_seen':now,
                    'clock_synced':snapshot['clock_synced'],'last_fence':snapshot['last_fence']}},session=session)
            empty=idle_proven(snapshot,job['_id'],0)
            owner=lease.get('owner_request')
            if job.get('lease_owner')!=owner or job['lease_fence']!=lease['fence']:
                return 'different_owner'
            if owner is None:
                if empty:
                    changed=self.db.device_leases.update_one({'_id':lease['_id'],'version':lease['version']},
                        {'$set':{'state':'idle','fence':max(lease['fence'],snapshot['last_fence'])},'$inc':{'version':1}},session=session)
                    if changed.matched_count!=1:raise RecordConflict('lease_changed')
                return 'idle' if empty else 'busy'
            request=self.db.measurement_requests.find_one({'_id':owner},session=session)
            if snapshot['active_request_id']==owner and snapshot['active_fence']==lease['fence']:
                updates={'start_acknowledged':True,'updated_at':now}
                if request['state'] in ('created','dispatched'):updates['state']='accepted'
                self.db.measurement_requests.update_one({'_id':owner},{'$set':updates,'$inc':{'version':1}},session=session)
                self.db.measurement_outbox.update_one({'_id':request['start_command_id']},{'$set':{'state':'responded'}},session=session)
                return 'active'
            no_session_terminal=(request.get('device_state') in ('rejected','failed','cancelled') and
                                 request.get('metadata_finalized') and request.get('finalized'))
            never_started=(empty and snapshot['clock_synced'] and snapshot['last_fence']<request['fence'] and
                not request.get('binding_conflict') and not request.get('start_acknowledged') and
                (request.get('device_state') is None or no_session_terminal) and request.get('session_id') is None and
                now>=request['start_expires_at'] and job['created_at']>=request['start_expires_at'])
            finalized=(empty and snapshot['last_fence']>=request['fence'] and request['state'] in REQUEST_TERMINAL and
                       not request.get('binding_conflict') and
                       request.get('finalized') and request.get('metadata_finalized') and
                       request.get('device_state') in ('complete','failed','cancelled','rejected'))
            if never_started or finalized:
                if never_started:
                    self.db.measurement_requests.update_one({'_id':owner},{'$set':{
                        'state':request['state'] if no_session_terminal else 'cancelled' if request['cancel_requested'] else 'expired',
                        'finalized':True,'outcome':'not_started','closure_query_id':job['_id'],'updated_at':now},
                        '$inc':{'version':1}},session=session)
                else:
                    # Touch the request in this transaction: a concurrent status
                    # conflict must serialize with release, not produce write skew.
                    touched=self.db.measurement_requests.update_one({'_id':owner,'version':request['version']},
                        {'$set':{'closure_query_id':job['_id'],'updated_at':now},'$inc':{'version':1}},session=session)
                    if touched.matched_count!=1:raise RecordConflict('request_changed')
                changed=self.db.device_leases.update_one({'_id':lease['_id'],'owner_request':owner,'version':lease['version']},
                    {'$set':{'state':'idle','owner_request':None,'lease_token':None,'deadline':None,
                        'embedded_start':None,'request_snapshot':None,'updated_at':now},'$inc':{'version':1}},session=session)
                if changed.matched_count!=1:raise RecordConflict('lease_changed')
                self.db.assessments.update_one({'_id':request['assessment_id'],'site_id':request['site_id'],'active_request_id':owner},
                    {'$set':{'active_request_id':None,**({'status':'needs_remeasure'} if never_started else {})},'$inc':{'version':1}},session=session)
                self.db.measurement_outbox.update_many({'request_id':owner,'state':{'$in':list(PENDING)}},
                    {'$set':{'state':'suppressed'}},session=session)
                self._system_audit('lease_released',owner,lease['site_id'],
                    'not_started_proven' if never_started else 'terminal_finalized',session)
                return 'released_not_started' if never_started else 'released_finalized'
            return 'reconciling'
        return self.records._write(operation)
