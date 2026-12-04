"""DATA-04 durable status inbox, identity assignments and metadata ACK outbox.

Uses DATA-02 transactions. No analysis/clinical rules or raw document edits.
Complete acquisitions wait for DATA-05 before final metadata acknowledgement.
"""
from datetime import timedelta
from uuid import uuid4
from pymongo import ReturnDocument
from pymongo.errors import CollectionInvalid,DuplicateKeyError
from health_records import RecordConflict,InvalidState
from measurement_contract import (validate_message,validate_topic,apply_status,
                                  samples_digest,digest,canonical,TERMINAL)
from frames import frames
from data_tombstones import reject_session,reject_request,DeletedData

class MeasurementStatus:
    def __init__(self,service):
        self.service=service;self.records=service.records;self.db=service.db

    def setup(self):
        for name in ('measurement_status_inbox','session_assignments','measurement_metadata_acks','unassigned_sessions'):
            try:self.db.create_collection(name)
            except CollectionInvalid:pass
        self.db.measurement_status_inbox.create_index([('device_id',1),('request_id',1),('revision',1)],unique=True,name='status_revision_unique')
        self.db.measurement_status_inbox.create_index('processing_state',name='pending_status')
        self.db.session_assignments.create_index([('device_id',1),('session_id',1)],unique=True,name='session_binding_unique')
        self.db.session_assignments.create_index('request_id',unique=True,name='request_session_unique')
        self.db.session_assignments.create_index([('site_id',1),('patient_id',1)],name='assignment_scope')
        self.db.measurement_metadata_acks.create_index([('state',1),('next_attempt_at',1)],name='metadata_delivery')

    @staticmethod
    def session_key(device,session):return digest({'device_id':device,'session_id':session})

    @staticmethod
    def status_key(status):return digest({k:status[k] for k in ('device_id','request_id','revision')})

    def _ack(self,status,request):
        finalized=bool(request and request.get('metadata_finalized') and request.get('finalized') and
            request.get('last_revision')==status['revision'] and request.get('status_digest')==status['digest'] and
            status['state'] in TERMINAL and not request.get('binding_conflict'))
        return {'schema_version':1,'type':'measurement_status_ack','device_id':status['device_id'],
            'request_id':status['request_id'],'revision':status['revision'],'digest':status['digest'],
            'saved':True,'finalized':finalized}

    def _queue_ack(self,status,request,session):
        ack=self._ack(status,request);key=self.status_key(status);now=self.service.now()
        old=self.db.measurement_metadata_acks.find_one({'_id':key},session=session)
        if old and request and old.get('site_id')!=request['site_id']:
            self.db.measurement_metadata_acks.update_one({'_id':key},{'$set':{'site_id':request['site_id']}},session=session)
        if old and old['payload']==ack and old['state'] in ('pending','retry','inflight'):return ack
        if old:
            self.db.measurement_metadata_acks.update_one({'_id':key},
                {'$set':{'payload':ack,'state':'pending','next_attempt_at':now,'claim_token':None},'$inc':{'version':1}},session=session)
        else:
            self.db.measurement_metadata_acks.insert_one({'_id':key,'schema_version':1,
                'site_id':request['site_id'] if request else None,'payload':ack,'state':'pending',
                'version':1,'attempts':0,'created_at':now,'next_attempt_at':now,'claim_token':None,'claim_until':None},session=session)
        return ack

    def _conflict(self,row,reason,session):
        self.db.measurement_status_inbox.update_one({'_id':row['_id']},
            {'$set':{'processing_state':'conflict','reason':reason}},session=session)
        self.db.measurement_metadata_acks.update_one({'_id':row['_id']},
            {'$set':{'state':'conflict'},'$inc':{'version':1}},session=session)
        if reason in {'revision_digest_conflict','assignment_conflict','session_conflict','manifest_raw_changed',
                      'raw_binding_conflict','invalid_transition','terminal_conflict'}:
            self.db.measurement_requests.update_one({'_id':row['request_id'],'device_id':row['device_id']},
                {'$set':{'binding_conflict':True,'state':'reconciling','metadata_finalized':False,'finalized':False},
                 '$inc':{'version':1}},session=session)
            self.db.measurement_metadata_acks.update_many({'payload.request_id':row['request_id'],
                'payload.device_id':row['device_id']},{'$set':{'state':'conflict'},'$inc':{'version':1}},session=session)
        return {'conflict':reason}

    def _process(self,row,session):
        status=row['payload']
        request=self.db.measurement_requests.find_one({'_id':status['request_id']},session=session)
        if request is None:
            self.db.measurement_status_inbox.update_one({'_id':row['_id']},
                {'$set':{'processing_state':'pending_request'}},session=session)
            return self._queue_ack(status,None,session)
        if any(request[k]!=status[k] for k in ('device_id','lease_token','fence')):
            return self._conflict(row,'identity_conflict',session)
        if request.get('outcome')=='not_started':return self._conflict(row,'status_after_not_started_closure',session)
        if request.get('binding_conflict'):return self._conflict(row,'binding_requires_review',session)
        if request.get('session_id') and status['session_id'] and request['session_id']!=status['session_id']:
            return self._conflict(row,'session_conflict',session)
        try:
            updated,disposition=apply_status({**request,'request_id':request['_id']},status)
        except ValueError as exc:return self._conflict(row,getattr(exc,'code','invalid_transition'),session)
        if disposition!='applied':
            self.db.measurement_status_inbox.update_one({'_id':row['_id']},
                {'$set':{'processing_state':disposition}},session=session)
            return self._queue_ack(status,request,session)
        device=self.db.devices.find_one({'_id':request['device_id'],'site_id':request['site_id']},session=session)
        assessment=self.db.assessments.find_one({'_id':request['assessment_id'],'site_id':request['site_id'],
            'patient_id':request['patient_id']},session=session)
        patient=self.db.patients.find_one({'_id':request['patient_id'],'site_id':request['site_id']},session=session)
        lease=self.db.device_leases.find_one({'_id':request['device_id'],'site_id':request['site_id']},session=session)
        if not device or not assessment or not patient:
            self.db.measurement_status_inbox.update_one({'_id':row['_id']},
                {'$set':{'processing_state':'pending_reference'}},session=session)
            return self._queue_ack(status,request,session)
        if not lease or lease.get('owner_request')!=request['_id'] or lease['lease_token']!=request['lease_token'] or lease['fence']!=request['fence']:
            return self._conflict(row,'lease_identity_conflict',session)
        expected=request.get('expected_samples_sha256')
        if expected and (status['sample_count']!=1500 or status['samples_sha256']!=expected):
            return self._conflict(row,'manifest_raw_changed',session)
        if status['session_id']:
            key=self.session_key(status['device_id'],status['session_id'])
            assignment=self.db.session_assignments.find_one({'_id':key},session=session)
            by_request=self.db.session_assignments.find_one({'request_id':request['_id']},session=session)
            identities={'device_id':request['device_id'],'session_id':status['session_id'],
                'site_id':request['site_id'],'request_id':request['_id'],'assessment_id':request['assessment_id'],'patient_id':request['patient_id']}
            for old in (assignment,by_request):
                if old and any(old.get(k)!=v for k,v in identities.items()):return self._conflict(row,'assignment_conflict',session)
                if old and old.get('assignment_version',1)!=1:return self._conflict(row,'assignment_was_corrected',session)
            if assignment is None:
                self.db.session_assignments.insert_one({'_id':key,'schema_version':1,**identities,
                    'source':'verified_manifest','evidence_digest':status['digest'],'assignment_version':1,
                    'raw_state':'waiting_manifest','created_at':self.service.now()},session=session)
                self.service._system_audit('session_assigned',request['_id'],request['site_id'],'verified_status_identity',session)
            self.db.unassigned_sessions.update_one({'_id':key},
                {'$set':{'state':'bound','assignment_id':key}},session=session)
        changes={k:updated[k] for k in ('session_id','device_state','last_revision','status_digest')}
        changes.update(updated_at=self.service.now(),sample_count=status['sample_count'],
            device_reason=status['reason'],
            expected_samples_sha256=status['samples_sha256'],metadata_finalized=False,finalized=False,
            start_acknowledged=request.get('start_acknowledged',False) or status['session_id'] is not None)
        if not request['cancel_requested'] and request['state']!='reconciling':
            changes['state']='uploading' if status['state']=='complete' else status['state']
        self.db.measurement_requests.update_one({'_id':request['_id']},
            {'$set':changes,'$inc':{'version':1}},session=session)
        self.db.measurement_outbox.update_one({'_id':request['start_command_id']},
            {'$set':{'state':'responded'}},session=session)
        self.db.measurement_status_inbox.update_one({'_id':row['_id']},
            {'$set':{'processing_state':'processed','site_id':request['site_id']}},session=session)
        request=self.db.measurement_requests.find_one({'_id':request['_id']},session=session)
        self._reconcile(request,session)
        request=self.db.measurement_requests.find_one({'_id':request['_id']},session=session)
        if request.get('binding_conflict'):return self._conflict(row,'raw_binding_conflict',session)
        return self._queue_ack(status,request,session)

    def ingest_status(self,topic,payload,retained=False):
        status=validate_message('status',payload);validate_topic('status',status,topic,retained)
        reject_request(self.db,status['device_id'],status['request_id'])
        if status['session_id']:reject_session(self.db,status['device_id'],status['session_id'])
        key=self.status_key(status)
        def operation(session):
            reject_request(self.db,status['device_id'],status['request_id'])
            row=self.db.measurement_status_inbox.find_one({'_id':key},session=session)
            if row:
                if row['digest']!=status['digest']:return self._conflict(row,'revision_digest_conflict',session)
                if row['processing_state']=='conflict':return {'conflict':row['reason']}
            else:
                row={'_id':key,'schema_version':1,'device_id':status['device_id'],'request_id':status['request_id'],
                    'revision':status['revision'],'digest':status['digest'],'payload':status,
                    'received_at':self.service.now(),'processing_state':'pending_request'}
                self.db.measurement_status_inbox.insert_one(row,session=session)
            return self._process(row,session)
        try:result=self.records._write(operation)
        except DuplicateKeyError:result=self.records._write(operation)
        try:reject_request(self.db,status['device_id'],status['request_id'])
        except DeletedData:
            self.db.measurement_status_inbox.delete_many({'request_id':status['request_id'],'device_id':status['device_id']})
            self.db.measurement_metadata_acks.delete_many({'payload.request_id':status['request_id'],'payload.device_id':status['device_id']})
            raise
        if 'conflict' in result:raise RecordConflict(result['conflict'])
        return result

    def _raw(self,request,session):
        rows=list(self.db.raw_inbox.find({'meta.device_id':request['device_id'],'session_id':request['session_id']},session=session))
        if not rows:return 'waiting_raw'
        if request['sample_count']==0:return 'conflict'
        for row in rows:
            p=row['data']
            if (p['device_id']!=request['device_id'] or p['session_id']!=request['session_id'] or
                p['batch_total']!=30 or p['sample_count']!=50 or p['sample_rate_hz']!=100 or
                p['sample_start_index']!=(p['batch_index']-1)*50 or len(p['ir'])!=50 or len(p['red'])!=50):return 'conflict'
        if len(rows)<30:return 'waiting_raw'
        if len(rows)!=30 or {r['data']['batch_index'] for r in rows}!=set(range(1,31)):return 'conflict'
        raw,_,info=frames(rows)
        if not info['complete'] or info['count']!=1500 or info['rate']!=100:return 'conflict'
        try:actual=samples_digest(raw['red'].astype(object).tolist(),raw['ir'].astype(object).tolist())
        except ValueError:return 'conflict'
        return 'verified' if actual==request['expected_samples_sha256'] else 'conflict'

    def _reconcile(self,request,session):
        if request.get('binding_conflict'):return
        state=request.get('device_state')
        if state is None:return
        raw_state='none_expected'
        if request.get('session_id'):
            if request.get('expected_samples_sha256'):
                raw_state=self._raw(request,session)
            elif state in TERMINAL:
                raw_state='conflict' if self.db.raw_inbox.find_one({'meta.device_id':request['device_id'],
                    'session_id':request['session_id']},session=session) else 'none_expected'
            else:raw_state='waiting_manifest'
            self.db.session_assignments.update_one({'request_id':request['_id']},
                {'$set':{'raw_state':raw_state}},session=session)
        if raw_state=='conflict':
            self.db.measurement_requests.update_one({'_id':request['_id']},
                {'$set':{'binding_conflict':True,'state':'reconciling','metadata_finalized':False,'finalized':False},'$inc':{'version':1}},session=session)
            self.db.measurement_metadata_acks.update_many({'payload.request_id':request['_id']},
                {'$set':{'state':'conflict'},'$inc':{'version':1}},session=session)
            return
        if state not in TERMINAL or raw_state not in ('verified','none_expected'):return
        # Replayed raw must not undo a durable result finalized by DATA-05.
        # Still verify raw above so a contradiction remains visible.
        if request.get('finalized') and request.get('metadata_finalized'):return
        if state=='complete' and not request['cancel_requested']:
            if request['state']=='analyzing' and request.get('raw_verified'):return
            self.db.measurement_requests.update_one({'_id':request['_id']},
                {'$set':{'state':'analyzing','raw_verified':True,'updated_at':self.service.now()},'$inc':{'version':1}},session=session)
            self.db.assessments.update_one({'_id':request['assessment_id'],'site_id':request['site_id'],'active_request_id':request['_id']},
                {'$set':{'status':'evaluating'},'$inc':{'version':1}},session=session)
            return  # DATA-05 persists result before metadata finalized=true.
        terminal='cancelled' if request['cancel_requested'] else state
        self.db.measurement_requests.update_one({'_id':request['_id']},
            {'$set':{'state':terminal,'metadata_finalized':True,'finalized':True,'raw_verified':raw_state=='verified',
                     'updated_at':self.service.now()},'$inc':{'version':1}},session=session)
        self.db.assessments.update_one({'_id':request['assessment_id'],'site_id':request['site_id'],'active_request_id':request['_id']},
            {'$set':{'status':'needs_remeasure'},'$inc':{'version':1}},session=session)
        latest=self.db.measurement_status_inbox.find_one({'device_id':request['device_id'],
            'request_id':request['_id'],'revision':request['last_revision']},session=session)
        if latest and latest['processing_state']!='conflict':
            refreshed=self.db.measurement_requests.find_one({'_id':request['_id']},session=session)
            self._queue_ack(latest['payload'],refreshed,session)

    def note_raw(self,device,session_id):
        reject_session(self.db,device,session_id)
        def operation(session):
            key=self.session_key(device,session_id)
            assignment=self.db.session_assignments.find_one({'_id':key},session=session)
            if assignment:
                request=self.db.measurement_requests.find_one({'_id':assignment['request_id']},session=session)
                if request:self._reconcile(request,session)
                return 'bound'
            now=self.service.now()
            self.db.unassigned_sessions.update_one({'_id':key},{'$setOnInsert':{
                'schema_version':1,'device_id':device,'session_id':session_id,'first_seen':now,
                'state':'unassigned','reason':'no_verified_status','assignment_id':None},
                '$set':{'last_seen':now}},upsert=True,session=session)
            return 'unassigned'
        result=self.records._write(operation)
        try:reject_session(self.db,device,session_id)
        except DeletedData:
            self.db.unassigned_sessions.delete_one({'_id':self.session_key(device,session_id)})
            raise
        return result

    def reconcile_pending(self,limit=50):
        for row in self.db.measurement_status_inbox.find({'processing_state':{'$in':['pending_request','pending_reference']}}).limit(limit):
            try:self.ingest_status(f"iot/{row['device_id']}/measurement_status",row['payload'])
            except RecordConflict:pass
        for assignment in self.db.session_assignments.find({'raw_state':{'$in':['waiting_raw','waiting_manifest']}}).limit(limit):
            self.note_raw(assignment['device_id'],assignment['session_id'])

    def queue_current_ack(self,request_id):
        """Trusted result worker hook after DATA-05 persists/finalizes its result."""
        def operation(session):
            request=self.db.measurement_requests.find_one({'_id':request_id},session=session)
            if not request or request.get('binding_conflict'):raise InvalidState('request_not_finalizable')
            row=self.db.measurement_status_inbox.find_one({'request_id':request_id,
                'device_id':request['device_id'],'revision':request.get('last_revision')},session=session)
            if not row or row['processing_state']=='conflict':raise InvalidState('status_not_verified')
            return self._queue_ack(row['payload'],request,session)
        return self.records._write(operation)

    def flush_acks(self,publisher,limit=20,status=None):
        if publisher is None:return 0
        sent=0
        for _ in range(limit):
            now=self.service.now();token=uuid4().hex
            query={'$or':[{'state':{'$in':['pending','retry']},'next_attempt_at':{'$lte':now}},
                          {'state':'inflight','claim_until':{'$lte':now}}]}
            if status is not None:query['_id']=self.status_key(status)
            row=self.db.measurement_metadata_acks.find_one_and_update(query,
                {'$set':{'state':'inflight','claim_token':token,'claim_until':now+timedelta(seconds=5)}},
                return_document=ReturnDocument.AFTER)
            if row is None:break
            ack=validate_message('status_ack',row['payload']);rc=None
            try:rc=int(publisher.publish(f"iot/{ack['device_id']}/measurement_status_ack",
                                        canonical(ack).decode('ascii'),qos=1,retain=False).rc)
            except Exception:pass
            self.db.measurement_metadata_acks.update_one({'_id':row['_id'],'version':row['version'],'claim_token':token,'state':'inflight'},
                {'$set':{'state':'sent' if rc==0 else 'retry','claim_token':None,
                    'next_attempt_at':self.service.now()+timedelta(seconds=min(10,2**min(row['attempts']+1,4)))},'$inc':{'attempts':1}})
            sent+=1
        return sent
