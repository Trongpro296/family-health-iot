"""Authenticated application boundary for UI-01..05; never exposes raw Actor input.

No bootstrap/service lifecycle/DB objects are callable from this allowlist.
The existing local legacy measurement dashboard is not this application API.
"""
from health_records import HealthRecords,AccessDenied
from health_auth import HealthAuth
from health_questionnaire import get_questionnaire,DEFAULT_QUESTIONNAIRE_VERSION
from measurement_service import MeasurementService
from measurement_status import MeasurementStatus
from measurement_results import MeasurementResults
from health_governance import HealthGovernance
from family_tracking import FamilyTracking

class HealthAPI:
    def __init__(self,db,site_id,*,clock=None,transaction_runner=None):
        self.records=HealthRecords(db,clock=clock,transaction_runner=transaction_runner,require_sessions=True)
        self.auth=HealthAuth(self.records,site_id)
        self.measurements=MeasurementService(self.records)
        self.results=MeasurementResults(MeasurementStatus(self.measurements))
        self.governance=HealthGovernance(self.results)
        self.family=FamilyTracking(self)
        self._routes={
            'family.overview':self.family.overview,'family.history':self.family.history,
            'family.preferences':self.family.preferences,'family.reminder_action':self.family.reminder_action,
            'family.journal':self.family.journal,'family.export':self.family.export_history,
            'family.privacy_request':self.family.request_delete,
            'session.get':self._session_info,
            'questionnaire.get':self._questionnaire_info,
            'patients.create':self.records.create_patient,'patients.get':self.records.get_patient,
            'patients.list':self.records.list_patients,'patients.update':self.records.update_patient,
            'patients.archive':self.records.archive_patient,'assessments.create':self.records.create_assessment,
            'assessments.get':self.records.get_assessment,'assessments.list':self.records.list_assessments,
            'assessments.update':self.records.update_assessment,'assessments.submit':self.records.submit_assessment,
            'assessments.cancel':self.records.cancel_assessment,
            'devices.list':self.measurements.list_devices,'devices.probe':self.measurements.probe_device,
            'measurements.create':self.measurements.create_request,'measurements.get':self.measurements.get_request,
            'measurements.list':self.measurements.list_requests,'measurements.cancel':self.measurements.cancel_request,
            'results.get':self.results.get_result,
            'results.waveform':self.results.get_waveform,
            'results.list':self.results.list_results,'results.reanalyze':self.results.request_reanalysis,
            'assignments.correct':self.governance.correct_assignment,'patients.delete':self.governance.request_delete_patient,
            'assessments.delete':self.governance.request_delete_assessment,'deletions.get':self.governance.get_deletion,
            'deletions.retry':self.governance.retry_deletion,
            'assessments.export':self.governance.export_assessment,'users.create':self.auth.create_user,
            'users.change':self.auth.change_user}

    def login(self,login,password):return self.auth.login(login,password)
    def logout(self,token):return self.auth.logout(token)

    def _questionnaire_info(self,actor,version=DEFAULT_QUESTIONNAIRE_VERSION):
        self.records._role(actor)
        return get_questionnaire(version)

    def _session_info(self,actor):
        user=self.records.db.users.find_one({'_id':actor.user_id})
        site=self.records.db.sites.find_one({'_id':actor.site_id})
        role=next(m['role'] for m in user['memberships'] if m['site_id']==actor.site_id)
        return {'user_id':actor.user_id,'login':user['login'],'site_id':actor.site_id,
                'site_name':site.get('display_name',site.get('code','Điểm tiếp nhận')),'role':role}

    def peek(self,token):
        self.auth.peek(token)

    def call(self,token,operation,**arguments):
        actor=self.auth.resolve(token)
        if operation not in self._routes or any(k in arguments for k in ('actor','site_id','session_id_override')):
            raise AccessDenied('operation_not_allowed')
        return self._routes[operation](actor,**arguments)
