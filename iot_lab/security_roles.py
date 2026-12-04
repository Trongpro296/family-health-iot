"""Provider-neutral DB privilege matrix, not an Atlas API create-role payload.

Provision with a database/Atlas administrator. Application roles cannot grant
row-level site isolation; HealthAPI/repositories enforce it server-side.
"""
def role_matrix():
    app={name:['find'] for name in ('sites','devices','device_observations','raw_inbox','deleted_sessions','deleted_requests')}
    app.update({name:['find','insert','update'] for name in ('users','patients','assessments','measurement_requests',
        'device_leases','measurement_outbox','session_assignments','assessment_results','analysis_jobs',
        'assignment_corrections','data_deletion_jobs','auth_sessions','app_operations')})
    app['assessment_audit']=['insert'];app['auth_attempts']=['find','insert','update','remove']
    service={name:['find'] for name in ('sites','users')}
    service['devices']=['find','update']
    service.update({name:['find','insert','update','remove'] for name in ('patients','assessments','measurement_requests',
        'device_leases','measurement_outbox','measurement_status_inbox','measurement_metadata_acks',
        'device_observations','session_assignments','unassigned_sessions','assessment_results','analysis_jobs',
        'data_deletion_jobs','purge_sessions','deleted_sessions','deleted_requests','raw_inbox','raw_timeseries',
        'processed_timeseries','processed_registry','session_summaries','notifications','occurrences',
        'schedules','monitor_settings','alert_events','alert_states','alert_commands','quarantine','app_operations')})
    service['assessment_audit']=['insert']
    return {'format':'provider_neutral_permission_matrix','app':app,'service':service,
            'schema_provisioner':{'database_actions':['createCollection','createIndex','collMod','listCollections'],
                                  'runtime_use':False},
            'account_provisioner':{'atlas_administrator_required':True,'runtime_use':False}}

def role_store(role,database=None):
    import config
    from storage import MongoStore
    if role not in ('app','service','schema'):raise ValueError('unknown_database_role')
    uri={'app':config.MONGO_APP_URI,'service':config.MONGO_SERVICE_URI,'schema':config.MONGO_SCHEMA_URI}[role]
    if not uri:raise ValueError('explicit_'+role+'_database_credential_required')
    return MongoStore(uri=uri,database=database)
