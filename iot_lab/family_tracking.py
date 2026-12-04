"""Family portal features over existing scoped collections. No clinical rules.

Browser-open reminders are preferences, never autonomous MQTT/measurement jobs.
Journal edits are separate from immutable analysis inputs/results.
"""
import copy,re
from datetime import timedelta,timezone
from pymongo import ReturnDocument
from health_records import InvalidRecord,InvalidState,RecordConflict,identifier,text,instant

LOCAL=timezone(timedelta(hours=7))

class FamilyTracking:
    def __init__(self,api):
        self.api=api;self.records=api.records;self.db=self.records.db

    def preferences(self,actor,patient_id,expected_version,*,reminder):
        self.records._version(expected_version)
        if not isinstance(reminder,dict) or set(reminder)!={'enabled','time','weekdays'}:raise InvalidRecord('invalid_reminder')
        if type(reminder['enabled']) is not bool or not isinstance(reminder['time'],str) or not re.fullmatch(r'(?:[01]\d|2[0-3]):[0-5]\d',reminder['time']):raise InvalidRecord('invalid_reminder')
        days=reminder['weekdays']
        if not isinstance(days,list) or not days or len(days)>7 or any(type(d) is not int or not 0<=d<=6 for d in days) or len(set(days))!=len(days):raise InvalidRecord('invalid_reminder')
        clean={'enabled':reminder['enabled'],'time':reminder['time'],'weekdays':sorted(days),'timezone':'Asia/Ho_Chi_Minh','delivery':'website_open'}
        def operation(session):
            self.records._role(actor,session);p=self.records._patient(actor,patient_id,session);self.records._guard_patient(actor,p,session)
            clean['updated_at']=self.records.now()
            row=self.db.patients.find_one_and_update({'_id':patient_id,'site_id':actor.site_id,'version':expected_version},
                {'$set':{'family_reminder':clean,'updated_at':self.records.now()},'$inc':{'version':1}},return_document=ReturnDocument.AFTER,session=session)
            if row is None:raise RecordConflict('version_conflict')
            self.records._audit(actor,'family_reminder_changed',patient_id,expected_version,row['version'],session)
            return row
        return self.records._write(operation)

    def reminder_action(self,actor,patient_id,*,action):
        if action not in ('snooze','done'):raise InvalidRecord('invalid_reminder_action')
        def operation(session):
            self.records._role(actor,session);p=self.records._patient(actor,patient_id,session);self.records._guard_patient(actor,p,session)
            now=self.records.now();key='family_reminder.'+('snoozed_until' if action=='snooze' else 'acknowledged_date')
            value=now+timedelta(minutes=15) if action=='snooze' else now.astimezone(LOCAL).date().isoformat()
            row=self.db.patients.find_one_and_update({'_id':patient_id,'site_id':actor.site_id,'version':p['version']},
                {'$set':{key:value,'updated_at':now},'$inc':{'version':1}},return_document=ReturnDocument.AFTER,session=session)
            if row is None:raise RecordConflict('version_conflict')
            self.records._audit(actor,'family_reminder_'+action,patient_id,p['version'],row['version'],session)
            return row
        return self.records._write(operation)

    def journal(self,actor,assessment_id,expected_version,*,entry):
        self.records._version(expected_version)
        if not isinstance(entry,dict) or set(entry)!={'time_of_day','activity','note'}:raise InvalidRecord('invalid_journal')
        if entry['time_of_day'] not in ('','morning','afternoon','evening') or entry['activity'] not in ('','resting','after_activity','other'):raise InvalidRecord('invalid_journal')
        clean={**entry,'note':text(entry['note'],'journal_note',1000,empty=True)}
        def operation(session):
            self.records._role(actor,session);a=self.records._assessment(actor,assessment_id,session)
            if a.get('active_request_id'):raise InvalidState('active_request_must_finish_first')
            p=self.records._patient(actor,a['patient_id'],session);self.records._guard_patient(actor,p,session)
            clean['updated_at']=self.records.now();clean['actor_id']=actor.user_id
            row=self.db.assessments.find_one_and_update({'_id':assessment_id,'site_id':actor.site_id,'version':expected_version},
                {'$set':{'family_journal':clean,'updated_at':self.records.now()},'$inc':{'version':1}},return_document=ReturnDocument.AFTER,session=session)
            if row is None:raise RecordConflict('version_conflict')
            self.records._audit(actor,'family_journal_updated',assessment_id,expected_version,row['version'],session)
            return row
        return self.records._write(operation)

    def _history_rows(self,actor,patient_id,session=None):
        self.records._role(actor,session);self.records._patient(actor,patient_id,session)
        visits=list(self.db.assessments.find({'site_id':actor.site_id,'patient_id':patient_id,'status':{'$ne':'deletion_pending'}},session=session).sort([('created_at',-1),('_id',-1)]).limit(101))
        truncated=len(visits)>100;visits=visits[:100];ids=[a['_id'] for a in visits]
        # History metadata only: verify current assignment,
        # do not fetch 30 raw packets for every point in a longitudinal chart.
        rows=list(self.db.assessment_results.find({'site_id':actor.site_id,'patient_id':patient_id,'assessment_id':{'$in':ids},'superseded_by_assignment':{'$ne':True}},session=session).sort([('computed_at',-1),('revision',-1)]).limit(501))
        truncated=truncated or len(rows)>500;rows=rows[:500]
        request_ids=[r['request_id'] for r in rows]
        reqs={r['_id']:r for r in self.db.measurement_requests.find({'_id':{'$in':request_ids},'site_id':actor.site_id,'patient_id':patient_id},session=session)}
        assignments={r['request_id']:r for r in self.db.session_assignments.find({'request_id':{'$in':request_ids},'site_id':actor.site_id,'patient_id':patient_id},session=session)}
        good=[]
        for r in rows:
            req=reqs.get(r['request_id']);binding=assignments.get(r['request_id'])
            if not binding or any(binding.get(k)!=r.get(k) for k in ('site_id','patient_id','assessment_id','device_id','session_id','assignment_version')):continue
            if req and (req.get('binding_conflict') or any(req.get(k)!=r.get(k) for k in ('site_id','patient_id','assessment_id','device_id','session_id'))):continue
            if binding.get('current_result_id')!=r['_id'] and (not req or req.get('current_result_id')!=r['_id']):continue
            good.append({k:copy.deepcopy(r.get(k)) for k in ('_id','assessment_id','patient_id','request_id','session_id','computed_at','metrics','quality','outcome','revision','algorithm_version')})
        # Select one saved revision per measurement, not multiple algorithm revisions.
        latest={}
        for r in good:latest.setdefault(r['request_id'],r)
        return visits,list(latest.values()),truncated

    def history(self,actor,patient_id):
        visits,rows,truncated=self._history_rows(actor,patient_id)
        return {'patient_id':patient_id,'visits':visits,'results':rows,'truncated':truncated,'limit_visits':100,'limit_results':500,'server_time':self.records.now()}

    def overview(self,actor):
        patients=self.records.list_patients(actor,limit=100)
        ids=[p['_id'] for p in patients];last={}
        for a in self.db.assessments.find({'site_id':actor.site_id,'patient_id':{'$in':ids},'status':'completed'}).sort([('updated_at',-1),('_id',-1)]):
            if a['patient_id'] not in last:last[a['patient_id']]=a.get('measured_at') or a.get('received_at') or a.get('updated_at')
            if len(last)==len(ids):break
        return {'members':[{**p,'last_measurement_at':last.get(p['_id'])} for p in patients],'limit':100,'server_time':self.records.now()}

    def request_delete(self,actor,patient_id,expected_version):
        self.records._version(expected_version)
        def operation(session):
            self.records._role(actor,session);p=self.records._patient(actor,patient_id,session)
            if p.get('family_privacy_request',{}).get('state')=='requested':return p
            self.records._guard_patient(actor,p,session)
            row=self.db.patients.find_one_and_update({'_id':patient_id,'site_id':actor.site_id,'version':expected_version},
                {'$set':{'family_privacy_request':{'state':'requested','requested_at':self.records.now(),'requested_by':actor.user_id}},'$inc':{'version':1}},return_document=ReturnDocument.AFTER,session=session)
            if row is None:raise RecordConflict('version_conflict')
            self.records._audit(actor,'family_privacy_requested',patient_id,expected_version,row['version'],session)
            return row
        return self.records._write(operation)

    def export_history(self,actor,patient_id,*,confirmed_patient_id):
        if patient_id!=confirmed_patient_id:raise InvalidRecord('patient_confirmation_mismatch')
        def operation(session):
            self.records._role(actor,session);p=self.records._patient(actor,patient_id,session);self.records._guard_patient(actor,p,session)
            visits,rows,truncated=self._history_rows(actor,patient_id,session)
            self.records._audit(actor,'family_history_exported',patient_id,p['version'],p['version'],session)
            return {'format':'antam-family-history-v1','exported_at':self.records.now(),'member':{'_id':p['_id'],'display_name':p['display_name'],'birth':p['birth']},
                'patient_id':patient_id,'visits':visits,'results':rows,'truncated':truncated,'limit_visits':100,'limit_results':500,
                'notice':'Bản ghi theo dõi, không phải chẩn đoán. Bản tải về nằm ngoài khả năng thu hồi của ứng dụng.'}
        return self.records._write(operation)
