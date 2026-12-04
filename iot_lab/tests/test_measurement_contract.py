"""DATA-01 contract tests; no MQTT/Atlas access and no hardware operations."""
import copy
import json
from pathlib import Path
import struct
import hashlib
import sys
import unittest
from jsonschema import Draft202012Validator

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from measurement_contract import (ROOT,SCHEMA,ContractError,validate_message,validate_topic,
    status_digest,check_command_time,apply_status,samples_digest,idle_proven,check_ack)

EXAMPLES=json.loads((ROOT/'examples.json').read_text(encoding='utf-8'))

def status(**patch):
    result=copy.deepcopy(EXAMPLES['status'])
    result.update(patch);result['digest']=status_digest(result)
    return result

def record():
    return {k:EXAMPLES['command'][k] for k in ('device_id','request_id','lease_token','fence')}

class MeasurementContractTests(unittest.TestCase):
    def assert_code(self,code,fn,*args,**kwargs):
        with self.assertRaises(ContractError) as ctx:fn(*args,**kwargs)
        self.assertEqual(ctx.exception.code,code)

    def test_schemas_and_valid_fixtures(self):
        Draft202012Validator.check_schema(SCHEMA)
        for kind in ('command','status','status_ack','device_status'):
            original=copy.deepcopy(EXAMPLES[kind])
            self.assertEqual(validate_message(kind,original),original)
            self.assertEqual(original,EXAMPLES[kind])
        for key,kind in (('cancel_command','command'),('query_command','command'),
                         ('complete_status','status'),('finalized_ack','status_ack')):
            validate_message(kind,EXAMPLES[key])
        self.assertTrue(check_ack(EXAMPLES['complete_status'],EXAMPLES['finalized_ack']))

    def test_invalid_examples_and_topic(self):
        for case in EXAMPLES['invalid_command_cases']:
            with self.subTest(case=case['name']):
                command={**EXAMPLES['command'],**case.get('patch',{})}
                if 'topic' in case:
                    self.assert_code(case['expected'],validate_topic,'command',command,case['topic'])
                else:self.assert_code(case['expected'],validate_message,'command',command)
        self.assert_code('retained_message',validate_topic,'command',EXAMPLES['command'],
                         'iot/TEST-HOME-01/measurement_control',True)

    def test_expiry_boot_and_clock(self):
        c=EXAMPLES['command'];now=c['issued_at_s']
        check_command_time(c,now,True,c['expected_boot_id'])
        self.assert_code('expired',check_command_time,c,c['expires_at_s'],True,c['expected_boot_id'])
        self.assert_code('expired',check_command_time,c,now-1,True,c['expected_boot_id'])
        self.assert_code('clock_untrusted',check_command_time,c,now,False,c['expected_boot_id'])
        self.assert_code('boot_mismatch',check_command_time,c,now,True,'boot_'+'0'*32)

    def test_read_only_query_without_clock_or_identity(self):
        c={**EXAMPLES['command'],'type':'query','request_id':None,'lease_token':None,
           'fence':None,'expected_boot_id':None}
        validate_message('command',c)
        check_command_time(c,0,False,None)
        self.assert_code('partial_identity',validate_message,'command',{**c,'fence':1})

    def test_duplicate_json_keys_and_payload_limit(self):
        self.assert_code('duplicate_key',validate_message,'command','{"type":"start","type":"cancel"}')
        self.assert_code('payload_too_large',validate_message,'command',' '*1025)
        self.assert_code('bad_payload',validate_message,'command',{**EXAMPLES['command'],'device_id':'TEST\n'})

    def test_status_digest_raw_and_clock_consistency(self):
        s=status();s['uptime_ms']+=1
        self.assert_code('digest_mismatch',validate_message,'status',s)
        self.assert_code('invalid_clock_metadata',validate_message,'status',status(clock_synced=False))
        validate_message('status',status(clock_synced=False,reported_at_s=None))
        self.assert_code('bad_payload',validate_message,'status',status(state='complete'))
        self.assert_code('invalid_raw_metadata',validate_message,'status',status(samples_sha256='0'*64))
        self.assert_code('missing_failure_reason',validate_message,'status',status(state='failed'))

    def test_lost_intermediate_status_can_jump_forward(self):
        original=record()
        applied,kind=apply_status(original,status(state='uploading',revision=5,sample_count=1500,samples_sha256='0'*64))
        self.assertEqual(kind,'applied');self.assertEqual(applied['device_state'],'uploading')
        self.assertNotIn('last_revision',original)

    def test_replay_stale_and_same_revision_conflict(self):
        latest,_=apply_status(record(),status(revision=2))
        self.assertEqual(apply_status(latest,status(revision=2))[1],'duplicate')
        self.assertEqual(apply_status(latest,status(revision=1))[1],'stale')
        self.assert_code('revision_conflict',apply_status,latest,status(revision=2,uptime_ms=2000))

    def test_wrong_request_token_fence_device_and_session(self):
        latest,_=apply_status(record(),status())
        for key,value in (('request_id','req_'+'0'*32),('lease_token','0'*32),('fence',2),('device_id','OTHER')):
            with self.subTest(key=key):
                self.assert_code('identity_conflict',apply_status,latest,status(revision=2,**{key:value}))
        self.assert_code('session_conflict',apply_status,latest,status(revision=2,session_id='another-session'))

    def test_terminal_and_backwards_transitions(self):
        latest,_=apply_status(record(),status(state='acquiring',revision=3))
        self.assert_code('invalid_transition',apply_status,latest,status(state='accepted',revision=4))
        terminal,_=apply_status(latest,status(state='cancelled',reason='cancelled_by_operator',revision=4))
        self.assert_code('terminal_conflict',apply_status,terminal,status(revision=5,state='complete',
                         sample_count=1500,samples_sha256='0'*64))
        self.assertEqual(apply_status(terminal,status(revision=3,state='acquiring'))[1],'stale')

    def test_raw_sample_hash_has_fixed_cross_language_encoding(self):
        red=[70000]*1500;ir=[80000]*1500
        expected=hashlib.sha256(b'SLRAW1\0'+struct.pack('<HH',100,1500)+struct.pack('<II',70000,80000)*1500).hexdigest()
        self.assertEqual(samples_digest(red,ir),expected)
        original=list(red);red[749]+=1
        self.assertNotEqual(samples_digest(red,ir),expected)
        self.assertEqual(original,[70000]*1500)
        self.assert_code('invalid_raw_shape',samples_digest,red[:-1],ir)
        red[0]=True
        self.assert_code('invalid_adc',samples_digest,red,ir)

    def test_idle_requires_fresh_query_and_empty_backlog(self):
        d=copy.deepcopy(EXAMPLES['device_status'])
        self.assertTrue(idle_proven(d,d['command_id'],1))
        self.assertFalse(idle_proven(d,'cmd_'+'0'*32,1))
        self.assertFalse(idle_proven(d,d['command_id'],2))
        self.assert_code('false_idle',validate_message,'device_status',{**d,'raw_pending':1})
        self.assert_code('false_idle',validate_message,'device_status',{**d,'metadata_pending':1})

    def test_durable_ack_does_not_alone_authorize_metadata_cleanup(self):
        self.assertFalse(check_ack(EXAMPLES['status'],EXAMPLES['status_ack']))
        self.assert_code('premature_finalization',check_ack,EXAMPLES['status'],
                         {**EXAMPLES['status_ack'],'finalized':True})
        terminal=status(state='complete',revision=5,sample_count=1500,samples_sha256='0'*64)
        ack={**EXAMPLES['status_ack'],'revision':5,'digest':terminal['digest'],'finalized':True}
        self.assertTrue(check_ack(terminal,ack))
        self.assert_code('ack_mismatch',check_ack,terminal,{**ack,'revision':4})

if __name__=='__main__':unittest.main()
