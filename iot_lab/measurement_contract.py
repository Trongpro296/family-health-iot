"""DATA-01 specification shared with the opt-in DATA-03 worker.

Validates new control/status envelopes. Raw v2 validation remains in model.py.
No broker, database, sensor, clinical decisions, or production state changes.
"""
import copy
import hashlib
import json
from pathlib import Path
import struct
from jsonschema import Draft202012Validator

ROOT=Path(__file__).resolve().parents[1]/'contracts/measurement-v1'
SCHEMA=json.loads((ROOT/'schema.json').read_text(encoding='utf-8'))
LIMITS={'command':1024,'status':1536,'status_ack':512,'device_status':768}
ACTIVE=['accepted','waiting_confirmation','waiting_contact','acquiring','uploading','complete']
TERMINAL={'complete','failed','cancelled','rejected'}

class ContractError(ValueError):
    def __init__(self,code):
        self.code=code
        super().__init__(code)

def canonical(value):
    return json.dumps(value,sort_keys=True,separators=(',',':'),ensure_ascii=True,allow_nan=False).encode('utf-8')

def digest(value):
    return hashlib.sha256(canonical(value)).hexdigest()

def status_digest(status):
    return digest({k:v for k,v in status.items() if k!='digest'})

def _pairs(items):
    result={}
    for k,v in items:
        if k in result:raise ContractError('duplicate_key')
        result[k]=v
    return result

def validate_message(kind,payload):
    if kind not in LIMITS:raise ContractError('unknown_kind')
    try:
        if isinstance(payload,(bytes,str)):
            wire=payload.encode('utf-8') if isinstance(payload,str) else payload
            if len(wire)>LIMITS[kind]:raise ContractError('payload_too_large')
            message=json.loads(wire,object_pairs_hook=_pairs)
        else:
            message=copy.deepcopy(payload);wire=canonical(message)
        if len(wire)>LIMITS[kind]:raise ContractError('payload_too_large')
        schema={**SCHEMA,'oneOf':[{'$ref':f'#/$defs/{kind}'}]}
        if list(Draft202012Validator(schema).iter_errors(message)):
            raise ContractError('bad_payload')
        if any(isinstance(v,str) and (not v.isascii() or any(ord(c)<32 for c in v))
               for v in message.values()):raise ContractError('bad_payload')
        if kind=='command':
            if not 0<message['expires_at_s']-message['issued_at_s']<=30:
                raise ContractError('invalid_command_lifetime')
            nulls=[message[k] is None for k in ('request_id','lease_token','fence')]
            if any(nulls) and not all(nulls):raise ContractError('partial_identity')
        elif kind=='status':
            if message['clock_synced'] != (message['reported_at_s'] is not None):
                raise ContractError('invalid_clock_metadata')
            if (message['sample_count']==1500) != (message['samples_sha256'] is not None):
                raise ContractError('invalid_raw_metadata')
            if message['state'] in ('failed','cancelled','rejected') and message['reason']=='none':
                raise ContractError('missing_failure_reason')
            if message['digest']!=status_digest(message):raise ContractError('digest_mismatch')
        elif kind=='device_status':
            if (message['active_request_id'] is None)!=(message['active_fence'] is None):
                raise ContractError('partial_identity')
            if message['phase']=='idle' and (message['active_request_id'] is not None or
                    message['raw_pending'] or message['metadata_pending']):
                raise ContractError('false_idle')
        return message
    except ContractError:raise
    except (ValueError,TypeError,UnicodeError,OverflowError) as exc:
        raise ContractError('bad_payload') from exc

def check_command_time(command,now_s,clock_synced,boot_id):
    """For a previously unseen command, after schema validation/duplicate lookup."""
    if command['type']=='query':return
    if not clock_synced:raise ContractError('clock_untrusted')
    if not command['issued_at_s']<=now_s<command['expires_at_s']:raise ContractError('expired')
    if command['expected_boot_id']!=boot_id:raise ContractError('boot_mismatch')

def validate_topic(kind,message,topic,retained=False):
    suffix={'command':'measurement_control','status':'measurement_status',
            'device_status':'measurement_status','status_ack':'measurement_status_ack'}[kind]
    if topic!=f"iot/{message['device_id']}/{suffix}":raise ContractError('device_topic_mismatch')
    if retained:raise ContractError('retained_message')

def apply_status(record,payload):
    """Reference ordering/identity reducer; persistence and ACK belong to DATA-04.

    Returns (new_record, disposition). A terminal device state never means that
    the backend assessment is complete or that a device lease may be released.
    """
    status=validate_message('status',payload)
    for key in ('device_id','request_id','lease_token','fence'):
        if record[key]!=status[key]:raise ContractError('identity_conflict')
    revision=record.get('last_revision',0)
    if status['revision']<revision:return copy.deepcopy(record),'stale'
    if status['revision']==revision:
        if record.get('status_digest')!=status['digest']:raise ContractError('revision_conflict')
        return copy.deepcopy(record),'duplicate'
    old=record.get('device_state');new=status['state']
    if old in TERMINAL:raise ContractError('terminal_conflict')
    if old and new=='rejected':raise ContractError('invalid_transition')
    if old in ACTIVE and new in ACTIVE and ACTIVE.index(new)<ACTIVE.index(old):
        raise ContractError('invalid_transition')
    session=record.get('session_id')
    if session and status['session_id']!=session:raise ContractError('session_conflict')
    updated=copy.deepcopy(record)
    updated.update(last_revision=status['revision'],status_digest=status['digest'],
                   device_state=new,session_id=status['session_id'])
    return updated,'applied'

def samples_digest(red,ir,rate=100):
    if len(red)!=1500 or len(ir)!=1500 or rate!=100:raise ContractError('invalid_raw_shape')
    packed=bytearray(b'SLRAW1\0'+struct.pack('<HH',rate,len(red)))
    for a,b in zip(red,ir):
        if any(isinstance(v,bool) or not isinstance(v,int) or not 0<=v<=262143 for v in (a,b)):
            raise ContractError('invalid_adc')
        packed.extend(struct.pack('<II',a,b))
    return hashlib.sha256(packed).hexdigest()

def check_ack(status,ack):
    status=validate_message('status',status);ack=validate_message('status_ack',ack)
    if any(status[key]!=ack[key] for key in ('device_id','request_id','revision','digest')):
        raise ContractError('ack_mismatch')
    if ack['finalized'] and status['state'] not in TERMINAL:
        raise ContractError('premature_finalization')
    return ack['finalized']

def idle_proven(snapshot,query_command_id,minimum_fence):
    snapshot=validate_message('device_status',snapshot)
    # Caller must verify device, fresh query time/boot, and terminal metadata too.
    return (snapshot['command_id']==query_command_id and snapshot['phase']=='idle' and
            snapshot['active_request_id'] is None and snapshot['active_fence'] is None and
            snapshot['last_fence']>=minimum_fence)
