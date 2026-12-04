"""Server-side authentication for the new health-record API, not the legacy UI.

Tokens are returned once and only SHA256 token IDs are stored. Actor/site are
resolved server-side; repository calls recheck revocation, expiry and generation.
Bootstrap is an explicit trusted provisioning call, never exposed by the gateway.
"""
import hashlib,hmac,re,secrets,unicodedata
from datetime import timedelta
from uuid import uuid4
from pymongo.errors import CollectionInvalid
from health_records import Actor,AccessDenied,InvalidRecord,RecordConflict,RecordNotFound,identifier

IDLE=timedelta(minutes=15)
ABSOLUTE=timedelta(hours=8)

def password_hash(password):
    if not isinstance(password,str) or not 1<=len(password)<=128 or '\x00' in password:
        raise InvalidRecord('password_length_1_to_128_required')
    salt=secrets.token_bytes(16)
    value=hashlib.scrypt(password.encode(),salt=salt,n=32768,r=8,p=1,maxmem=64*1024*1024,dklen=32)
    return 'scrypt$32768$8$1$'+salt.hex()+'$'+value.hex()

def verify_password(password,encoded):
    try:
        if not isinstance(password,str) or not 1<=len(password)<=128 or '\x00' in password:return False
        parts=encoded.split('$')
        if len(parts)!=6 or parts[:4]!=['scrypt','32768','8','1']:return False
        salt=bytes.fromhex(parts[4]);expected=bytes.fromhex(parts[5])
        if len(salt)!=16 or len(expected)!=32:return False
        actual=hashlib.scrypt(password.encode(),salt=salt,n=32768,r=8,p=1,maxmem=64*1024*1024,dklen=32)
        return hmac.compare_digest(actual,expected)
    except (ValueError,TypeError,AttributeError):return False

def login_key(value):
    if not isinstance(value,str):raise InvalidRecord('invalid_login')
    value=unicodedata.normalize('NFKC',value).casefold().strip()
    if not re.fullmatch(r'[a-z0-9][a-z0-9_.@-]{2,63}',value):raise InvalidRecord('invalid_login')
    return value

def token_id(token):
    if not isinstance(token,str) or not re.fullmatch(r'[A-Za-z0-9_-]{43}',token):raise AccessDenied('invalid_session')
    return 'ses_'+hashlib.sha256(token.encode()).hexdigest()

def check_session_actor(records,actor,session=None,*,touch=True):
    now=records.now()
    row=records.db.auth_sessions.find_one({'_id':actor.session_id,'user_id':actor.user_id,
        'site_id':actor.site_id,'revoked':False,'expires_at':{'$gt':now},'last_seen':{'$gt':now-IDLE}},session=session)
    user=records.db.users.find_one({'_id':actor.user_id,'enabled':True,'login_enabled':True},session=session)
    if not row or not user or row['auth_version']!=user.get('auth_version',0):raise AccessDenied('session_expired_or_revoked')
    if not touch:return
    changed=records.db.auth_sessions.update_one({'_id':row['_id'],'revoked':False},
        {'$set':{'last_seen':now},'$inc':{'activity_version':1}},session=session)
    if changed.matched_count!=1:raise AccessDenied('session_revoked')

class HealthAuth:
    def __init__(self,records,site_id):
        identifier(site_id,'site');self.records=records;self.db=records.db;self.site_id=site_id
        self._dummy=password_hash('dummy-'+secrets.token_urlsafe(24))

    def setup(self):
        for name in ('auth_sessions','auth_attempts'):
            try:self.db.create_collection(name)
            except CollectionInvalid:pass
        self.db.auth_sessions.create_index('expires_at',expireAfterSeconds=0,name='session_expiry')
        self.db.auth_sessions.create_index('user_id',name='sessions_by_user')
        self.db.auth_attempts.create_index('expires_at',expireAfterSeconds=0,name='attempt_expiry')

    def _audit(self,action,actor,target,session):
        now=self.records.now()
        self.db.assessment_audit.insert_one({'_id':'aud_'+uuid4().hex,'schema_version':1,'site_id':self.site_id,
            'actor':actor,'action':action,'target_id':target,'reason':'authentication',
            'at':now,'expires_at':now+timedelta(days=90)},session=session)

    def _insert_user(self,login,encoded,role,session):
        if role not in ('operator','admin'):raise InvalidRecord('invalid_role')
        now=self.records.now();uid='usr_'+uuid4().hex
        self.db.users.insert_one({'_id':uid,'schema_version':1,'login':login_key(login),'password_hash':encoded,
            'enabled':True,'login_enabled':True,'auth_version':1,'version':1,
            'memberships':[{'site_id':self.site_id,'role':role}],'created_at':now,'updated_at':now},session=session)
        return uid

    def bootstrap_admin(self,login,password):
        """Trusted DB provisioner only; no application gateway route."""
        encoded=password_hash(password)
        def operation(session):
            site=self.db.sites.find_one({'_id':self.site_id,'enabled':True},session=session)
            if not site or site.get('auth_initialized'):raise AccessDenied('bootstrap_unavailable')
            if self.db.users.find_one({'enabled':True,'login_enabled':True,'memberships':{'$elemMatch':{
                'site_id':self.site_id,'role':'admin'}}},session=session):raise AccessDenied('bootstrap_unavailable')
            changed=self.db.sites.update_one({'_id':self.site_id,'auth_initialized':{'$ne':True}},
                {'$set':{'auth_initialized':True},'$inc':{'auth_management_version':1}},session=session)
            if changed.matched_count!=1:raise RecordConflict('bootstrap_race')
            uid=self._insert_user(login,encoded,'admin',session)
            self._audit('auth_bootstrap','service:provisioner',uid,session);return uid
        return self.records._write(operation)

    def create_user(self,actor,login,password,role='operator'):
        encoded=password_hash(password)
        def operation(session):
            self.records._role(actor,session,admin=True)
            if actor.site_id!=self.site_id:raise AccessDenied('wrong_site')
            uid=self._insert_user(login,encoded,role,session)
            self._audit('user_created',actor.user_id,uid,session);return uid
        return self.records._write(operation)

    def login(self,login,password):
        try:key=login_key(login)
        except InvalidRecord:key=None
        user=self.db.users.find_one({'login':key}) if key is not None else None
        encoded=(user or {}).get('password_hash','')
        valid=verify_password(password,encoded if encoded.startswith('scrypt$') else self._dummy)
        attempt_id=hashlib.sha256((self.site_id+'|'+str(key)).encode()).hexdigest()
        token=secrets.token_urlsafe(32)
        def operation(session):
            now=self.records.now();attempt=self.db.auth_attempts.find_one({'_id':attempt_id},session=session)
            if attempt and attempt.get('locked_until',now)<=now and now-attempt['window_started']>=IDLE:attempt=None
            current=self.db.users.find_one({'_id':user['_id']},session=session) if user else None
            site=self.db.sites.find_one({'_id':self.site_id,'enabled':True},session=session)
            permitted=bool(site and current and current.get('enabled') and current.get('login_enabled') and
                any(m.get('site_id')==self.site_id and m.get('role') in ('operator','admin') for m in current['memberships']))
            if attempt and attempt.get('locked_until',now)>now:
                self._audit('login_rejected','anonymous',attempt_id,session);return False
            if not valid or not permitted or current.get('password_hash')!=user.get('password_hash'):
                failures=(attempt or {}).get('failures',0)+1
                self.db.auth_attempts.update_one({'_id':attempt_id},{'$set':{
                    'failures':failures,'window_started':(attempt or {}).get('window_started',now),
                    'locked_until':now+IDLE if failures>=5 else now,'expires_at':now+timedelta(days=1)}},upsert=True,session=session)
                self._audit('login_rejected','anonymous',attempt_id,session);return False
            self.db.auth_attempts.delete_one({'_id':attempt_id},session=session)
            self.db.users.update_one({'_id':current['_id']},{'$inc':{'auth_activity_version':1}},session=session)
            self.db.auth_sessions.insert_one({'_id':token_id(token),'site_id':self.site_id,'user_id':current['_id'],
                'auth_version':current.get('auth_version',0),'created_at':now,'last_seen':now,
                'expires_at':now+ABSOLUTE,'revoked':False,'activity_version':0},session=session)
            self._audit('login_success',current['_id'],current['_id'],session);return True
        if not self.records._write(operation):raise AccessDenied('invalid_credentials_or_locked')
        return token

    def resolve(self,token):
        row=self.db.auth_sessions.find_one({'_id':token_id(token),'site_id':self.site_id})
        if not row:raise AccessDenied('invalid_session')
        actor=Actor(row['user_id'],self.site_id,row['_id'])
        self.records._role(actor);return actor

    def peek(self,token):
        """Validate without extending idle time; suitable for the UI guard timer."""
        row=self.db.auth_sessions.find_one({'_id':token_id(token),'site_id':self.site_id})
        if not row:raise AccessDenied('invalid_session')
        actor=Actor(row['user_id'],self.site_id,row['_id'])
        self.records._role(actor,touch_session=False);return actor

    def logout(self,token):
        sid=token_id(token)
        def operation(session):
            row=self.db.auth_sessions.find_one({'_id':sid,'site_id':self.site_id},session=session)
            if row and not row['revoked']:
                self.db.auth_sessions.update_one({'_id':sid},{'$set':{'revoked':True}},session=session)
                self._audit('logout',row['user_id'],row['user_id'],session)
        self.records._write(operation)

    def change_user(self,actor,user_id,*,enabled=None,role=None,password=None,redact=False):
        identifier(user_id,'usr')
        if enabled is not None and type(enabled) is not bool:raise InvalidRecord('invalid_enabled')
        if role is not None and role not in ('operator','admin'):raise InvalidRecord('invalid_role')
        if type(redact) is not bool:raise InvalidRecord('invalid_redact_flag')
        encoded=password_hash(password) if password is not None else None
        def operation(session):
            self.records._role(actor,session,admin=True)
            if actor.site_id!=self.site_id:raise AccessDenied('wrong_site')
            user=self.db.users.find_one({'_id':user_id,'memberships.site_id':self.site_id},session=session)
            if not user:raise RecordNotFound('user_not_found')
            if any(m.get('site_id')!=self.site_id for m in user['memberships']):
                raise AccessDenied('shared_account_requires_provisioner')
            self.db.sites.update_one({'_id':self.site_id},{'$inc':{'auth_management_version':1}},session=session)
            was_admin=any(m.get('site_id')==self.site_id and m.get('role')=='admin' for m in user['memberships'])
            if user.get('enabled') and user.get('login_enabled') and was_admin and (enabled is False or role=='operator' or redact):
                admins=self.db.users.count_documents({'enabled':True,'login_enabled':True,
                    'memberships':{'$elemMatch':{'site_id':self.site_id,'role':'admin'}}},session=session)
                if admins<=1:raise InvalidRecord('last_admin_required')
            changes={'updated_at':self.records.now()}
            if enabled is not None:changes['enabled']=enabled
            if role:changes['memberships']=[dict(m,role=role) if m.get('site_id')==self.site_id else m for m in user['memberships']]
            if encoded:changes['password_hash']=encoded
            if redact:changes.update(enabled=False,login_enabled=False,login='deleted-'+uuid4().hex,password_hash='!disabled',memberships=[],redacted=True)
            self.db.users.update_one({'_id':user_id},{'$set':changes,'$inc':{'auth_version':1,'version':1}},session=session)
            self.db.auth_sessions.update_many({'user_id':user_id},{'$set':{'revoked':True}},session=session)
            self._audit('user_redacted' if redact else 'user_access_changed',actor.user_id,user_id,session)
        self.records._write(operation)
