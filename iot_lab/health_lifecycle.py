"""Resumable graph purge. Time-series deletes are deliberately outside transactions.

Transactional tombstones/hiding come first, per-session TS cleanup is idempotent,
then normal collections and final audit commit together. Never run on unreviewed
production configuration; collector integration is separately opt-in.
"""
from datetime import timedelta
from uuid import uuid4
from pymongo import ReturnDocument
from health_records import Actor,InvalidState,RecordConflict
from data_tombstones import session_key
from measurement_service import REQUEST_TERMINAL
import config

class HealthLifecycle:
    def __init__(self,governance):
        self.gov=governance;self.records=governance.records;self.db=governance.db

    def setup(self):
        self.gov.setup()
        self.db.data_deletion_jobs.create_index('expires_at',expireAfterSeconds=0,name='deletion_history_retention')
        self.db.purge_sessions.create_index('expires_at',expireAfterSeconds=0,name='purge_history_retention')

    def _scope(self,job):return {'site_id':job['site_id'],('patient_id' if job['kind']=='patient' else 'assessment_id'):job['target_id']}

    def _audit(self,job,action,session):
        now=self.records.now()
        self.db.assessment_audit.insert_one({'_id':'aud_'+uuid4().hex,'schema_version':1,
            'site_id':job['site_id'],'actor':'service:lifecycle','action':action,'target_id':job['target_id'],
            'reason':job['reason'],'at':now,'expires_at':now+timedelta(days=90)},session=session)

    def _unsettled(self,requests,session):
        ids=[r['_id'] for r in requests]
        leases=list(self.db.device_leases.find({'owner_request':{'$in':ids}},session=session)) if ids else []
        owners={l['owner_request'] for l in leases}
        return [r for r in requests if r['_id'] in owners or r.get('binding_conflict') or
            r['state'] not in REQUEST_TERMINAL or not r.get('finalized') or
            (not r.get('metadata_finalized') and r.get('outcome')!='not_started')]

    def _stage(self,job):
        def operation(session):
            now=self.records.now()
            current=self.db.data_deletion_jobs.find_one({'_id':job['_id'],'state':'running',
                'claim_token':job['claim_token'],'claim_until':{'$gt':now}},session=session)
            if not current:raise RecordConflict('deletion_claim_lost')
            requests=list(self.db.measurement_requests.find(self._scope(job),session=session))
            active=self._unsettled(requests,session)
            if active:
                if job['reason']!='retention_expired':
                    for r in active:
                        if not r.get('cancel_requested') and r['state'] not in REQUEST_TERMINAL:
                            self.db.measurement_requests.update_one({'_id':r['_id'],'version':r['version']},
                                {'$set':{'cancel_requested':True,'cancel_reason':'data_deletion',
                                    'state':'reconciling','updated_at':now},'$inc':{'version':1}},session=session)
                self.db.data_deletion_jobs.update_one({'_id':job['_id'],'claim_token':job['claim_token']},
                    {'$set':{'state':'waiting_reconciliation','waiting_requests':len(active),
                        'next_attempt_at':now+timedelta(seconds=30),'claim_token':None}},session=session)
                return None
            ids=[r['_id'] for r in requests]
            self.db.analysis_jobs.update_many({'request_id':{'$in':ids},'state':{'$in':['pending','retry','running']}},
                {'$set':{'state':'stale','claim_token':None,'error_code':'deletion_pending'}},session=session)
            keys=[]
            for assignment in self.db.session_assignments.find(self._scope(job),session=session):
                key=session_key(assignment['device_id'],assignment['session_id']);keys.append(key)
                child={'_id':key,'site_id':job['site_id'],'parent_job':job['_id'],'device_id':assignment['device_id'],
                    'session_id':assignment['session_id'],'request_id':assignment['request_id'],
                    'patient_id':assignment['patient_id'],'assignment_version':assignment['assignment_version'],
                    'state':'pending','created_at':now}
                self.db.purge_sessions.update_one({'_id':key},{'$setOnInsert':child},upsert=True,session=session)
                marker={'_id':key,'site_id':job['site_id'],'device_id':assignment['device_id'],
                    'session_id':assignment['session_id'],'request_id':assignment['request_id'],
                    'reason':'data_deleted','at':now,'expires_at':now+timedelta(days=90)}
                self.db.deleted_sessions.update_one({'_id':key},{'$setOnInsert':marker},upsert=True,session=session)
                self.db.deleted_requests.update_one({'_id':assignment['request_id']},{'$setOnInsert':{
                    '_id':assignment['request_id'],'device_id':assignment['device_id'],'site_id':job['site_id'],
                    'reason':'data_deleted','at':now,'expires_at':now+timedelta(days=90)}},upsert=True,session=session)
                self.db.session_assignments.update_one({'_id':assignment['_id'],'assignment_version':assignment['assignment_version']},
                    {'$set':{'purge_state':'pending'}},session=session)
            # Preserve previously staged keys after a crash removes some assignments.
            keys=sorted(set(keys+current.get('session_keys',[])))
            self.db.data_deletion_jobs.update_one({'_id':job['_id'],'claim_token':job['claim_token']},
                {'$set':{'session_keys':keys,'phase':'purging_sessions'}},session=session)
            return keys
        return self.records._write(operation)

    def _purge_session(self,key):
        child=self.db.purge_sessions.find_one({'_id':key})
        if not child or child['state']=='done':return
        assignment=self.db.session_assignments.find_one({'device_id':child['device_id'],'session_id':child['session_id']})
        if assignment and (assignment['site_id']!=child['site_id'] or assignment['patient_id']!=child['patient_id'] or
                assignment['assignment_version']!=child['assignment_version'] or assignment.get('purge_state')!='pending'):
            raise RecordConflict('purge_binding_changed')
        if not self.db.deleted_sessions.find_one({'_id':key}):raise RecordConflict('purge_tombstone_missing')
        query={'meta.device_id':child['device_id'],'session_id':child['session_id']}
        processed_ids=[r['batch_id'] for r in self.db.processed_timeseries.find(query,{'batch_id':1})]
        # MongoDB time-series writes/deletes must not be placed in a transaction.
        self.db.raw_timeseries.delete_many(query)
        self.db.processed_timeseries.delete_many(query)
        from monitoring import identity
        notification_ids=[identity(child['device_id'],child['session_id'],channel) for channel in ('bpm','spo2','object_temp')]
        def operation(session):
            self.db.raw_inbox.delete_many(query,session=session)
            self.db.processed_registry.delete_many({'_id':{'$in':processed_ids}},session=session)
            self.db.session_summaries.delete_many({'device_id':child['device_id'],'session_id':child['session_id']},session=session)
            self.db.notifications.delete_many({'_id':{'$in':notification_ids}},session=session)
            self.db.unassigned_sessions.delete_one({'_id':key},session=session)
            self.db.session_assignments.delete_many({'device_id':child['device_id'],'session_id':child['session_id'],
                'site_id':child['site_id'],'patient_id':child['patient_id'],'assignment_version':child['assignment_version']},session=session)
            self.db.purge_sessions.update_one({'_id':key},{'$set':{'state':'done','finished_at':self.records.now(),
                'expires_at':self.records.now()+timedelta(days=90)}},session=session)
        self.records._write(operation)

    def _finish(self,job,keys):
        def operation(session):
            now=self.records.now()
            current=self.db.data_deletion_jobs.find_one({'_id':job['_id'],'claim_token':job['claim_token'],
                'state':'running','claim_until':{'$gt':now}},session=session)
            if not current:raise RecordConflict('deletion_claim_lost')
            if any(not self.db.purge_sessions.find_one({'_id':key,'state':'done'},session=session) for key in keys):
                raise InvalidState('sessions_not_purged')
            requests=list(self.db.measurement_requests.find(self._scope(job),session=session))
            if self._unsettled(requests,session):raise InvalidState('request_became_active')
            ids=[r['_id'] for r in requests]
            for r in requests:
                self.db.deleted_requests.update_one({'_id':r['_id']},{'$setOnInsert':{'_id':r['_id'],
                    'device_id':r['device_id'],'site_id':job['site_id'],'at':now,'reason':'data_deleted',
                    'expires_at':now+timedelta(days=90)}},upsert=True,session=session)
            counts={}
            outbox_scope={'$or':[{'request_id':{'$in':ids}},{'lease_owner':{'$in':ids}}]}
            query_ids=[row['_id'] for row in self.db.measurement_outbox.find(outbox_scope,{'_id':1},session=session)]
            self.db.device_observations.delete_many({'$or':[{'_id':{'$in':query_ids}},
                {'payload.active_request_id':{'$in':ids}}]},session=session)
            for name in ('measurement_outbox','measurement_status_inbox','analysis_jobs'):
                query=outbox_scope if name=='measurement_outbox' else {'request_id':{'$in':ids}}
                if name=='analysis_jobs':query={'$or':[query,self._scope(job)]}
                counts[name]=self.db[name].delete_many(query,session=session).deleted_count
            counts['measurement_metadata_acks']=self.db.measurement_metadata_acks.delete_many({'payload.request_id':{'$in':ids}},session=session).deleted_count
            counts['assessment_results']=self.db.assessment_results.delete_many(self._scope(job),session=session).deleted_count
            counts['measurement_requests']=self.db.measurement_requests.delete_many(self._scope(job),session=session).deleted_count
            assessment_scope={'site_id':job['site_id'],('patient_id' if job['kind']=='patient' else '_id'):job['target_id']}
            receipt_targets=[row['_id'] for row in self.db.assessments.find(assessment_scope,{'_id':1},session=session)]
            if job['kind']=='patient':receipt_targets.append(job['target_id'])
            counts['app_operations']=self.db.app_operations.delete_many({'site_id':job['site_id'],
                'target_id':{'$in':receipt_targets}},session=session).deleted_count
            counts['assessments']=self.db.assessments.delete_many(assessment_scope,session=session).deleted_count
            if job['kind']=='patient':counts['patients']=self.db.patients.delete_one({'_id':job['target_id'],
                'site_id':job['site_id'],'status':'deletion_pending'},session=session).deleted_count
            self._audit(job,'data_purged',session)
            self.db.data_deletion_jobs.update_one({'_id':job['_id'],'claim_token':job['claim_token']},
                {'$set':{'state':'done','phase':'complete','counts':counts,'finished_at':now,'claim_token':None,
                    'exports_notice':'downloaded_copies_cannot_be_recalled','unassigned_raw_notice':'unknown_owner_follows_raw_TTL',
                    'expires_at':now+timedelta(days=90)}},session=session)
        self.records._write(operation)

    def run_one(self,job_id=None):
        now=self.records.now();token=uuid4().hex
        query={'$or':[{'state':{'$in':['pending','retry','waiting_reconciliation']},'next_attempt_at':{'$lte':now}},
                      {'state':'running','claim_until':{'$lte':now}}]}
        if job_id:query['_id']=job_id
        job=self.db.data_deletion_jobs.find_one_and_update(query,{'$set':{'state':'running','claim_token':token,
            'claim_until':now+timedelta(minutes=5)},'$inc':{'attempts':1}},return_document=ReturnDocument.AFTER)
        if not job:return 'idle'
        try:
            keys=self._stage(job)
            if keys is None:return 'waiting_reconciliation'
            for key in keys:self._purge_session(key)
            self._finish(job,keys);return 'done'
        except Exception as exc:
            if isinstance(exc,RecordConflict) and str(exc)=='deletion_claim_lost':return 'claim_lost'
            self.db.data_deletion_jobs.update_one({'_id':job['_id'],'claim_token':token,'state':'running'},
                {'$set':{'state':'blocked' if isinstance(exc,RecordConflict) else 'retry','claim_token':None,
                    'error_code':str(exc) if isinstance(exc,(RecordConflict,InvalidState)) else type(exc).__name__,
                    'next_attempt_at':self.records.now()+timedelta(seconds=30)}})
            return 'retry'

    def _live_raw(self,device,session):
        now=self.records.now();query={'meta.device_id':device,'session_id':session}
        if self.db.raw_inbox.find_one({**query,'$or':[{'expires_at':{'$gt':now}},
                {'expires_at':{'$exists':False},'ts':{'$gt':now-timedelta(days=config.RETENTION_DAYS)}}]}):return True
        return any(self.db[name].find_one({**query,'ts':{'$gt':now-timedelta(days=config.RETENTION_DAYS)}})
                   for name in ('raw_timeseries','processed_timeseries'))

    def cleanup_terminal_requests(self,limit=20,request_id=None):
        now=self.records.now();query={'state':{'$in':list(REQUEST_TERMINAL)},'updated_at':{'$lte':now-timedelta(days=30)}}
        if request_id:query['_id']=request_id
        cleaned=0
        for item in self.db.measurement_requests.find(query).sort([('retention_checked_at',1),('_id',1)]).limit(limit):
            def operation(session):
                r=self.db.measurement_requests.find_one({'_id':item['_id'],'version':item['version']},session=session)
                if not r or self._unsettled([r],session):return False
                if r.get('session_id') and self._live_raw(r['device_id'],r['session_id']):return False
                if self.db.analysis_jobs.find_one({'request_id':r['_id'],'state':{'$in':['pending','retry','running']}},session=session):return False
                if self.db.measurement_metadata_acks.find_one({'payload.request_id':r['_id'],'state':{'$ne':'sent'}},session=session):return False
                if self.db.measurement_outbox.find_one({'request_id':r['_id'],'state':{'$in':['pending','retry','inflight']}},session=session):return False
                self.db.deleted_requests.update_one({'_id':r['_id']},{'$setOnInsert':{'_id':r['_id'],'site_id':r['site_id'],
                    'device_id':r['device_id'],'reason':'terminal_retention','at':now,'expires_at':now+timedelta(days=90)}},upsert=True,session=session)
                outbox_scope={'$or':[{'request_id':r['_id']},{'lease_owner':r['_id']}]}
                query_ids=[row['_id'] for row in self.db.measurement_outbox.find(outbox_scope,{'_id':1},session=session)]
                for name in ('measurement_status_inbox','measurement_outbox','analysis_jobs'):
                    self.db[name].delete_many(outbox_scope if name=='measurement_outbox' else {'request_id':r['_id']},session=session)
                self.db.measurement_metadata_acks.delete_many({'payload.request_id':r['_id']},session=session)
                self.db.device_observations.delete_many({'$or':[{'payload.active_request_id':r['_id']},
                    {'_id':{'$in':query_ids}}]},session=session)
                self.db.measurement_requests.delete_one({'_id':r['_id'],'version':r['version']},session=session)
                return True
            cleaned+=bool(self.records._write(operation))
            self.db.measurement_requests.update_one({'_id':item['_id']},{'$set':{'retention_checked_at':now}})
        return cleaned

    def enqueue_expired_assessments(self,limit=20,assessment_id=None):
        now=self.records.now();query={'status':{'$in':['completed','needs_remeasure','cancelled','out_of_scope']}}
        if assessment_id:query['_id']=assessment_id
        count=0
        for item in self.db.assessments.find(query).sort([('retention_checked_at',1),('_id',1)]).limit(limit):
            def operation(session):
                a=self.db.assessments.find_one({'_id':item['_id'],'version':item['version']},session=session)
                if not a or a.get('active_request_id'):return False
                latest=self.db.assessment_results.find_one({'assessment_id':a['_id'],'site_id':a['site_id']},sort=[('computed_at',-1)],session=session)
                since=max(a.get('updated_at',a['created_at']),(latest or {}).get('computed_at',a['created_at']))
                if since>now-timedelta(days=90):return False
                assignments=list(self.db.session_assignments.find({'assessment_id':a['_id'],'site_id':a['site_id']},session=session))
                if any(self._live_raw(x['device_id'],x['session_id']) for x in assignments):return False
                requests=list(self.db.measurement_requests.find({'assessment_id':a['_id'],'site_id':a['site_id']},session=session))
                if self._unsettled(requests,session):return False
                key=a['site_id']+':assessment:'+a['_id']
                if self.db.data_deletion_jobs.find_one({'scope_key':key},session=session):return False
                job_id='del_'+uuid4().hex
                self.db.assessments.update_one({'_id':a['_id'],'version':a['version']},
                    {'$set':{'status':'deletion_pending'},'$inc':{'version':1}},session=session)
                self.db.data_deletion_jobs.insert_one({'_id':job_id,'schema_version':1,'scope_key':key,'site_id':a['site_id'],
                    'kind':'assessment','target_id':a['_id'],'patient_id':a['patient_id'],'requested_by':'service:retention',
                    'reason':'retention_expired','state':'pending','created_at':now,'next_attempt_at':now,
                    'attempts':0,'claim_token':None,'claim_until':None},session=session)
                return True
            count+=bool(self.records._write(operation))
            self.db.assessments.update_one({'_id':item['_id']},{'$set':{'retention_checked_at':now}})
        return count
