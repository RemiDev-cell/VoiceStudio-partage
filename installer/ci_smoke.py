"""CI qualification of native wheels/imports; does not claim model synthesis."""
import json,os,pathlib,platform,shutil,subprocess,sys,tempfile
REPO=pathlib.Path(__file__).resolve().parents[1];sys.path.insert(0,str(REPO))
from partage.common import read,write,extract,runtime_env
from partage.install import python_in,torch_requirements,fetch
root=pathlib.Path(tempfile.gettempdir())/('VoiceStudio partage ci' if platform.system()=='Linux' else 'VoiceStudio-partage-ci');root.mkdir(exist_ok=True)
for folder in ('envs','runtime','engines','data','tmp','logs'):(root/folder).mkdir(exist_ok=True)
env=runtime_env(root);env.pop('HF_HUB_OFFLINE',None);env['UV_NO_CONFIG']='1'
uv=shutil.which('uv')
def run(args):subprocess.run(list(map(str,args)),cwd=REPO,env=env,check=True)
d=read(REPO/'distribution.json')
if platform.system()=='Linux':
    (root/'tools').mkdir(exist_ok=True)
    archive=root/'tmp/uv-linux.tar.gz';fetch(d['uv']['linux-x64'],archive)
    extract(archive,root/'tmp/uv-linux')
    uv=root/'tools/uv';shutil.copyfile(root/'tmp/uv-linux/uv-x86_64-unknown-linux-gnu/uv',uv);uv.chmod(0o700)
    assert subprocess.check_output([str(uv),'--version'],text=True).split()[1]==d['uv']['linux-x64']['version']
run([uv,'python','install',d['python'],'--no-bin','--no-registry'])
for key,item in d['sources'].items():extract(REPO/item['file'],root/('runtime' if key=='voicestudio' else 'engines'))
extract(REPO/d['frontend']['file'],root/'runtime/voicestudio')
for name,version in [('backend','2.8.0'),('engine','2.6.0')]:
    venv=root/'envs'/name;run([uv,'venv','--python',d['python'],'--managed-python',venv]);python=python_in(venv)
    args=[uv,'pip','install','--python',python,*torch_requirements(version)]
    run(args);run([uv,'pip','install','--python',python,'-r',REPO/f'installer/requirements-{name}.txt'])
for project in ('Perth-ff1c8ac55a976971245cdd53c18d6131ca00d993','chatterbox'):run([uv,'pip','install','--python',python_in(root/'envs/engine'),'--no-deps',root/'engines'/project])
write(root/'installation.json',{'instance_id':'ci','root':str(root),'device':'cpu','port':3916,'upstream':str(root/'runtime/voicestudio'),'backend_python':str(python_in(root/'envs/backend')),'engine_python':str(python_in(root/'envs/engine')),'checkpoint':str(root/'models')})
write(root/'diagnostic.json',{'qualification':'CI imports only; no model synthesis'})
run([python_in(root/'envs/backend'),'-m','partage.manage','--root',root,'import'])
run([python_in(root/'envs/engine'),'-m','partage.worker','--check','--root',root])
run([python_in(root/'envs/backend'),REPO/'installer/ci_api.py'])
run([python_in(root/'envs/backend'),'-m','unittest','discover','-s','tests','-p','test_french_processing.py','-v'])
driver=subprocess.check_output([uv,'python','find','--managed-python',d['python']],env=env,text=True).strip()
run([driver,REPO/'installer/ci_launcher.py','--root',root,*(['--linux-shell'] if platform.system()=='Linux' else [])])
