"""Repeatable DATA-02 synthetic fixtures, restricted to *_test databases."""
from health_records import Actor, InvalidRecord

SITE='site_11111111111141118111111111111111'
ADMIN='usr_22222222222242228222222222222222'
OPERATOR='usr_33333333333343338333333333333333'
PATIENT_A='pat_44444444444444448444444444444444'
PATIENT_B='pat_55555555555545558555555555555555'
ASSESSMENT_A='asm_66666666666646668666666666666666'
ASSESSMENT_B='asm_77777777777747778777777777777777'
FIXTURE='data02-demo-v1'

def seed_demo(repository):
    if not repository.db.name.endswith('_test'):raise InvalidRecord('test_database_required')
    actor=Actor(ADMIN,SITE)
    def operation(session):
        now=repository.now()
        def add(collection,row):
            existing=collection.find_one({'_id':row['_id']},session=session)
            if existing:
                if existing.get('fixture')!=FIXTURE:raise InvalidRecord('fixture_id_conflict')
                return existing
            row['fixture']=FIXTURE
            collection.insert_one(row,session=session)
            return row
        add(repository.db.sites,{'_id':SITE,'schema_version':1,'site_id':SITE,
            'code':'TEST-SITE-DATA02','display_name':'DEMO — Điểm đo DATA-02',
            'enabled':True,'is_demo':True,'version':1,'created_at':now,'updated_at':now})
        for user,role in ((ADMIN,'admin'),(OPERATOR,'operator')):
            add(repository.db.users,{'_id':user,'schema_version':1,
                'login':'data02-demo-'+role,'password_hash':'!disabled','login_enabled':False,
                'enabled':True,'is_demo':True,'memberships':[{'site_id':SITE,'role':role}],
                'version':1,'created_at':now,'updated_at':now})
        repository._role(actor,session,admin=True)
        for patient_id,assessment_id,label in ((PATIENT_A,ASSESSMENT_A,'A'),(PATIENT_B,ASSESSMENT_B,'B')):
            patient=add(repository.db.patients,repository._patient_document(actor,patient_id,
                'DEMO — Người trùng tên',{'precision':'year','value':1995},True,True))
            document=repository._assessment_document(actor,patient,assessment_id,
                'DEMO '+label+' — kiểm tra luồng ghi nhận',
                {'cough':{'type':'boolean','value':False},'breathlessness':{'type':'unknown','value':None},
                 'optional_note':{'type':'null','value':None}},None,'Dữ liệu giả, không phải hồ sơ thật.',
                'respiratory-intake-draft-v1')
            add(repository.db.assessments,document)
        return {'site_id':SITE,'admin_id':ADMIN,'operator_id':OPERATOR,
                'patient_ids':[PATIENT_A,PATIENT_B],'assessment_ids':[ASSESSMENT_A,ASSESSMENT_B]}
    return repository._write(operation)
