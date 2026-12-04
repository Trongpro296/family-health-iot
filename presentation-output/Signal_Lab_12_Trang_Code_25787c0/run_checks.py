from pathlib import Path
import subprocess,os,json,sys
R=Path(__file__).resolve().parent
py='D:/Project/IOT/report-work/report-test-env/Scripts/python.exe'
env=dict(os.environ);env['PATH']='C:/mingw64/bin;'+env['PATH'];env['PYTHONIOENCODING']='utf-8'
jobs=[('unit',['-m','unittest','discover','-s','tests','-p','test_*.py','-v']),('ui',['tests/test_ui.py']),('mongo_ui',['tests/test_ui_mongo.py']),('extended_ui',['tests/run_ui_extended.py']),('system',['tests/run_system_test.py'])]
res=[]
for name,args in jobs:
 p=subprocess.run([py,'-B']+args,cwd='D:/Project/IOT/iot_lab',env=env,capture_output=True)
 (R/'validation'/f'{name}-tests.log').write_bytes(p.stdout+p.stderr)
 tail=(p.stdout+p.stderr).decode('utf-8',errors='replace')[-650:]
 res.append({'name':name,'exit_code':p.returncode,'tail':tail})
 print(name,p.returncode,tail,flush=True)
(R/'validation/tests-summary.json').write_text(json.dumps(res,ensure_ascii=False,indent=2),encoding='utf-8')
