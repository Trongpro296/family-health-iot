"""Server configuration and isolated per-browser demo for UI-01."""
import secrets
from pathlib import Path
import streamlit as st
import config
from health_api import HealthAPI
from health_records import HealthRecords
from security_roles import role_store

def configuration_ready():return bool(config.MONGO_APP_URI and config.HEALTH_SITE_ID)

@st.cache_resource
def configured_api():
    if not configuration_ready():raise ValueError('reception_not_configured')
    store=role_store('app')
    return HealthAPI(store.db,config.HEALTH_SITE_ID)

def demo_session():
    """Never falls back to the configured MongoDB; no tokens/accounts shared globally."""
    import mongomock
    from health_auth import HealthAuth
    client=mongomock.MongoClient(tz_aware=True);db=client.ui01_preview_test
    site='site_'+'a'*32
    records=HealthRecords(db,transaction_runner=lambda f:f(None));records.setup()
    db.sites.insert_one({'_id':site,'schema_version':1,'code':'PREVIEW','display_name':'Điểm tiếp nhận minh họa','enabled':True})
    auth=HealthAuth(records,site);auth.setup()
    password=secrets.token_urlsafe(24)
    auth.bootstrap_admin('preview_admin',password);admin=auth.resolve(auth.login('preview_admin',password))
    auth.create_user(admin,'preview_operator',password,'operator')
    token=auth.login('preview_operator',password)
    api=HealthAPI(db,site,transaction_runner=lambda f:f(None))
    for name,birth in [('Nguyễn Minh An',{'precision':'year','value':1985}),
                       ('Nguyễn Minh An',{'precision':'year','value':1998}),
                       ('Trần Ngọc Mai',None)]:
        api.call(token,'patients.create',display_name=name,birth=birth,consent_granted=True,is_demo=True)
    return api,token

def clear_patient_state(state):
    for key in list(state):
        if key.startswith(('ui01_edit_','ui01_confirm_','ui01_visit_')) or key in (
            'ui01_selected','ui01_assessment_id','ui01_assessment_patient','ui01_visit_operation'):
            state.pop(key,None)

def clear_private_state(state,notice=None):
    for key in list(state):
        if key.startswith('ui01_'):state.pop(key,None)
    if notice:state['ui01_notice']=notice
