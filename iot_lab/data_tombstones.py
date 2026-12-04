"""Minimal technical tombstones prevent replay from recreating purged health data."""
from measurement_contract import digest

class DeletedData(ValueError):pass

def session_key(device,session):return digest({'device_id':device,'session_id':session})

def session_deleted(db,device,session):
    return db.deleted_sessions.find_one({'_id':session_key(device,session)}) is not None

def reject_session(db,device,session):
    if session_deleted(db,device,session):raise DeletedData('session_deleted_by_policy')

def reject_request(db,device,request):
    if db.deleted_requests.find_one({'_id':request,'device_id':device}) is not None:
        raise DeletedData('request_deleted_by_policy')
