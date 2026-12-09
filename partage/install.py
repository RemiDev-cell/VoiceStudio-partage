"""Install into an isolated, user-owned directory after hardware approval."""
from __future__ import annotations
import argparse,http.client,json,os,pathlib,platform,re,shutil,subprocess,sys,time,urllib.error,urllib.request,uuid
from .common import REPO,read,write,digest,extract,runtime_env
from .preflight import inspect,summary

def python_in(venv):return pathlib.Path(venv)/('Scripts/python.exe' if os.name=='nt' else 'bin/python')
def torch_requirements(version,device='cpu',system=None):
    args=['torch=='+version,'torchaudio=='+version]
    if (system or platform.system()) in ('Windows','Linux'):
        args+=['--index-url','https://download.pytorch.org/whl/'+('cu124' if device=='cuda' else 'cpu')]
    return args
def execute(args,env,cwd=None):
    print('>', ' '.join(map(str,args)),flush=True)
    subprocess.run(list(map(str,args)),env=env,cwd=cwd or REPO,check=True)
def fetch(item,dest):
    dest=pathlib.Path(dest)
    if dest.exists():
        if digest(dest)!=item['sha256']:raise ValueError('Un fichier existant diffère du modèle attendu : '+dest.name)
        return
    partial=dest.with_name(dest.name+'.part');dest.parent.mkdir(parents=True,exist_ok=True)
    print('Téléchargement :',dest.name,flush=True)
    expected=item.get('bytes')
    for attempt in range(4):
        offset=partial.stat().st_size if partial.exists() else 0
        if expected and offset>=expected:
            if offset==expected and digest(partial)==item['sha256']:
                os.replace(partial,dest);return
            offset=0  # Incomplete-file debris may be discarded; final files never are.
        request=urllib.request.Request(item['url'],headers={'Range':f'bytes={offset}-'} if offset else {})
        try:
            with urllib.request.urlopen(request,timeout=120) as response:
                status=response.status
                if status==206:
                    match=re.fullmatch(r'bytes (\d+)-(\d+)/(\d+)',response.headers.get('Content-Range',''))
                    if not match or int(match[1])!=offset or not offset<=int(match[2])<int(match[3]) or (expected and int(match[3])!=expected):
                        raise ValueError('Reprise HTTP incohérente : '+dest.name)
                    mode='ab' if offset else 'wb'
                elif status==200:mode='wb'  # A server ignoring Range sends the full file.
                else:raise ValueError('Réponse HTTP inattendue : '+str(status))
                with partial.open(mode) as output:
                    for data in iter(lambda:response.read(4*1024*1024),b''):output.write(data)
            size=partial.stat().st_size
            if expected and size<expected:raise OSError('Transfert interrompu : '+dest.name)
            if expected and size!=expected:raise ValueError('Taille incorrecte : '+dest.name)
            if digest(partial)!=item['sha256']:raise ValueError('Empreinte incorrecte : '+dest.name)
            os.replace(partial,dest);return
        except (OSError,http.client.IncompleteRead) as exc:
            if isinstance(exc,urllib.error.HTTPError) and exc.code not in (408,429,500,502,503,504):raise
            if attempt==3:raise
            kept=partial.stat().st_size if partial.exists() else 0
            print(f'Transfert interrompu ; nouvelle tentative {attempt+2}/4 ({kept} octets conservés).',flush=True)
            time.sleep(min(2**attempt,8))
def install(args):
    root=pathlib.Path(args.root).expanduser().resolve();report=inspect(root)
    print(summary(report),flush=True)
    if args.diagnostic_only:return 2 if report['errors'] else 0
    if report['errors']:raise ValueError('Diagnostic bloquant : aucune installation ni aucun téléchargement ne sera engagé.')
    device=args.device or report['recommended_device']
    if device not in report['device_choices']:raise ValueError('Mode incompatible avec ce diagnostic : '+str(device))
    if not args.approved:
        print('Mode choisi :',device,'; les écarts indiqués ci-dessus sont à prendre en compte.',flush=True)
        if input('Pour installer dans ce dossier séparé, saisir INSTALLER : ').strip()!='INSTALLER':return 0
    if root==REPO or root.is_relative_to(REPO/'voix'):raise ValueError('Le dossier de données ne doit pas recouvrir le catalogue source')
    marker=root/'instance.json'
    if not marker.exists() and (root/'data').exists() and any((root/'data').iterdir()):raise ValueError('Dossier de données existant non identifié : choisir un autre emplacement')
    for folder in ('tmp','data','cache','engines','runtime','logs','envs','tools','models'):(root/folder).mkdir(parents=True,exist_ok=True)
    if not marker.exists():write(marker,{'distribution':'VoiceStudio-partage','instance_id':uuid.uuid4().hex})
    identity=read(marker)
    if identity.get('distribution')!='VoiceStudio-partage':raise ValueError('Le dossier appartient à une autre application')
    write(root/'diagnostic.json',report)
    env=runtime_env(root);env.pop('HF_HUB_OFFLINE',None);env['UV_SYSTEM_CERTS']='1';env['UV_NO_CONFIG']='1'
    uv=pathlib.Path(args.uv or root/'tools'/('uv.exe' if os.name=='nt' else 'uv'))
    if not uv.is_file():raise ValueError('Lancer d’abord le lanceur Windows, Mac ou Linux : outil uv absent.')
    distribution=read(REPO/'distribution.json')
    local_uv=root/'tools'/('uv.exe' if os.name=='nt' else 'uv')
    if uv.resolve()!=local_uv.resolve():shutil.copyfile(uv,local_uv);local_uv.chmod(0o700)
    execute([uv,'python','install',distribution['python'],'--no-bin','--no-registry'],env)
    for key,item in distribution['sources'].items():
        archive=REPO/item['file']
        if digest(archive)!=item['sha256']:raise ValueError('Archive source corrompue : '+key)
        target=root/('runtime' if key=='voicestudio' else 'engines')
        expected={'voicestudio':'voicestudio','chatterbox':'chatterbox','perth':'Perth-ff1c8ac55a976971245cdd53c18d6131ca00d993'}[key]
        if not (target/expected).exists():extract(archive,target)
    if 'frontend' not in distribution:raise ValueError('La distribution ne contient pas encore le build vérifié de l’interface')
    frontend=distribution['frontend'];archive=REPO/frontend['file']
    if digest(archive)!=frontend['sha256']:raise ValueError('Archive d’interface corrompue')
    extract(archive,root/'runtime/voicestudio')
    backend=root/'envs/backend';engine=root/'envs/engine'
    for venv in (backend,engine):
        if not python_in(venv).is_file():execute([uv,'venv','--python',distribution['python'],'--managed-python',venv],env)
    backend_py=python_in(backend);engine_py=python_in(engine)
    # Backend has CPU-only torch to avoid a second allocation of GPU memory.
    execute([uv,'pip','install','--python',backend_py,*torch_requirements('2.8.0')],env)
    execute([uv,'pip','install','--python',backend_py,'-r',REPO/'installer/requirements-backend.txt'],env)
    torchargs=torch_requirements('2.6.0',device)
    execute([uv,'pip','install','--python',engine_py,*torchargs],env)
    execute([uv,'pip','install','--python',engine_py,'-r',REPO/'installer/requirements-engine.txt'],env)
    for project in (root/'engines/Perth-ff1c8ac55a976971245cdd53c18d6131ca00d993',root/'engines/chatterbox'):
        execute([uv,'pip','install','--python',engine_py,'--no-deps',project],env)
    model=read(REPO/'projet.json')['model'];modeldir=root/'models/chatterbox'
    modeldir.mkdir(exist_ok=True)
    for item in model['model_files']:
        target=modeldir/item['name']
        if args.model_source and not target.exists():
            source=pathlib.Path(args.model_source)/item['name']
            if source.is_file() and digest(source)==item['sha256']:shutil.copyfile(source,target)
        fetch(item,target)
    # The upstream tokenizer passes the checkpoint directory as its HF cache.
    # Populate that local cache explicitly so future Chinese profiles work offline.
    token_cache=modeldir/'models--ResembleAI--chatterbox'
    snapshot=token_cache/'snapshots'/model['model_revision'];snapshot.mkdir(parents=True,exist_ok=True)
    mapping=snapshot/'Cangjie5_TC.json'
    if not mapping.exists():shutil.copyfile(modeldir/'Cangjie5_TC.json',mapping)
    (token_cache/'refs').mkdir(exist_ok=True)
    (token_cache/'refs/main').write_text(model['model_revision'],encoding='utf-8')
    config={'schema':1,'distribution':'VoiceStudio-partage','repo':str(REPO),'root':str(root),
            'instance_id':identity['instance_id'],'device':device,'cuda_device_index':report.get('cuda_device_index'),'port':3916,'backend_python':str(backend_py),'engine_python':str(engine_py),
            'upstream':str(root/'runtime/voicestudio'),'checkpoint':str(modeldir),'installed_at':time.time()}
    write(root/'installation.json',config)
    execute([backend_py,'-m','partage.manage','--root',root,'import'],env)
    execute([engine_py,'-m','partage.worker','--check','--root',root],env)
    print('Installation terminée. Lancer Demarrer-Windows.cmd, Demarrer-Mac.command ou Demarrer-Linux.sh.',flush=True)
    return 0
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--root',required=True);p.add_argument('--uv');p.add_argument('--device',choices=['cuda','mps','cpu']);p.add_argument('--approved',action='store_true');p.add_argument('--diagnostic-only',action='store_true');p.add_argument('--model-source',type=pathlib.Path)
    try:raise SystemExit(install(p.parse_args()))
    except (ValueError,OSError,subprocess.SubprocessError) as exc:print('INSTALLATION INTERROMPUE :',exc,file=sys.stderr);raise SystemExit(1)
if __name__=='__main__':main()
