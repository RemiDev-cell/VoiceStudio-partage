"""Build a portable, allowlisted validation report; never package raw logs or data."""
import argparse,hashlib,json,pathlib,platform,shutil,subprocess,sys
REPO=pathlib.Path(__file__).resolve().parents[1]
EXPECTED={'f121b871':'John - eng','8fa0d721':'Lucy - eng','6da72fc6':'Luis - esp','c867fcac':'Alicia - esp','96d03129':'Violetta - it','8d449edc':'Marco - it'}
NAMES=['validation_linux_cuda_'+x for x in ('anglais','espagnol','italien')]

def build(raw,output,stage,status,exit_code):
    raw=pathlib.Path(raw);output=pathlib.Path(output);output.mkdir(parents=True,exist_ok=True)
    try:data=json.loads((raw/'result.json').read_text(encoding='utf-8'))
    except (OSError,ValueError):data={}
    report={'schema':1,'status':status,'stage':stage,'exit_code':exit_code,'audio_validation':False,
            'listening_validation':'not_assessed','python':platform.python_version(),'cases':[],'expected_voices':EXPECTED}
    try:report['source_commit']=subprocess.check_output(['git','rev-parse','HEAD'],cwd=REPO,text=True,stderr=subprocess.DEVNULL).strip()
    except (OSError,subprocess.SubprocessError):report['source_commit']=None
    try:report['tracked_source_modified']=bool(subprocess.check_output(['git','status','--porcelain','--untracked-files=no'],cwd=REPO,text=True,stderr=subprocess.DEVNULL).strip())
    except (OSError,subprocess.SubprocessError):report['tracked_source_modified']=None
    report['source_sha256']={name:hashlib.sha256((REPO/name).read_bytes()).hexdigest() for name in ['Tester-Linux-NVIDIA.sh','Installer-Linux.sh','installer/qualify_linux_audio.py','installer/native_validation_report.py','installer/requirements-backend.txt','installer/requirements-engine.txt','catalogue_voix.json','projet.json','distribution.json','partage/worker.py','partage/generation.py','partage/jobs.py','partage/audio.py','partage/dialogue.py'] if (REPO/name).is_file()}
    for folder in ('John_v1','Lucy_v1','Luis_v1','Alicia_v1','Violetta_v2','Marco_v2'):
        base=REPO/'voix'/folder
        for path in [*base.glob('*.json'),*(base/'references').glob('*.wav')]:
            if path.is_file() and not path.is_symlink() and path.resolve().is_relative_to(REPO.resolve()):report['source_sha256'][path.relative_to(REPO).as_posix()]=hashlib.sha256(path.read_bytes()).hexdigest()
    report['model_files']=[{k:v for k,v in item.items() if k in ('name','sha256')} for item in data.get('model_files',[])]
    for key in ('platform','kernel','device','container','wsl_kernel','cpu_description','cpu_count','thread_limit','selected_physical_gpu_index','observed_peak_gpu_memory_mib','total_elapsed_s','server_stopped'):
        if key in data:report[key]=data[key]
    report['torch_probe']={k:v for k,v in data.get('torch_probe',{}).items() if k in ('torch_version','cuda_version','tensor_device','checksum','cuda_available','gpu_name','compute_capability')}
    hardware=data.get('hardware',{})
    if hardware:
        report['hardware']={'hardware':{k:v for k,v in hardware.get('hardware',{}).items() if k in ('system','architecture','os_version','ram_gib','free_disk_gib','gpus','libc_name','libc_version')},
                            'errors':hardware.get('errors',[]),'warnings':hardware.get('warnings',[])}
        report['hardware']['hardware']['gpus']=[{k:v for k,v in gpu.items() if k in ('index','name','vram_gib','compute_capability','driver')} for gpu in hardware.get('hardware',{}).get('gpus',[])]
    invalid=False
    for case in data.get('cases',[]):
        name=case.get('name')
        if name not in NAMES or not set(case.get('voice_ids',[]))<=EXPECTED.keys():invalid=True;continue
        audio=raw/(name+'.mp3')
        text=raw/(name+'.txt')
        if not audio.is_file() or audio.is_symlink() or not text.is_file() or text.is_symlink() or hashlib.sha256(audio.read_bytes()).hexdigest()!=case.get('sha256'):invalid=True;continue
        for extension in ('.mp3','.txt'):
            source=raw/(name+extension)
            if source.is_file() and not source.is_symlink():shutil.copyfile(source,output/source.name)
        row={k:case[k] for k in ('name','voice_ids','sha256','metrics','elapsed_s','real_time_factor','dialogue_processing') if k in case}
        row['voices']=[EXPECTED[key] for key in row['voice_ids']];row['audio']=name+'.mp3';report['cases'].append(row)
    participants={key for case in report['cases'] for key in case['voice_ids']}
    valid=(not invalid and status=='success' and exit_code==0 and data.get('success') is True and data.get('device')=='cuda'
           and data.get('container') is False and data.get('wsl_kernel') is False
           and data.get('torch_probe',{}).get('tensor_device','').startswith('cuda:')
           and data.get('observed_peak_gpu_memory_mib',0)>1024 and data.get('server_stopped') is True
           and participants==EXPECTED.keys() and len(report['cases'])==3 and {case['name'] for case in report['cases']}==set(NAMES))
    report['audio_validation']=valid
    if status=='success' and not valid:report['status']='incomplete';report['exit_code']=1
    (output/'rapport_validation.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    label={'success':'Succes technique','failed':'Echec','blocked':'Essai refuse','diagnostic_only':'Diagnostic seul','interrupted':'Interrompu','incomplete':'Incomplet'}.get(report['status'],report['status'])
    lines=['# Validation VoiceStudio Linux/NVIDIA','',f"Etat : **{label}** ; etape : {stage} ; code : {report['exit_code']}.",'',
           'Validation technique audio complete : '+('OUI' if valid else 'NON')+'.',
           'L’ecoute humaine reste a effectuer pour le naturel, l’accent et les raccords.','']
    if report.get('kernel'):lines.append('Noyau : '+str(report['kernel']))
    for gpu in report.get('hardware',{}).get('hardware',{}).get('gpus',[]):lines.append('GPU : '+str(gpu.get('name','?'))+' ; pilote '+str(gpu.get('driver','?'))+' ; VRAM '+str(gpu.get('vram_gib','?'))+' Gio.')
    if report['torch_probe']:lines.append('PyTorch : '+str(report['torch_probe'].get('torch_version','?'))+' ; CUDA '+str(report['torch_probe'].get('cuda_version','?'))+' ; calcul '+str(report['torch_probe'].get('tensor_device','?'))+'.')
    lines+=['',
           '| Voix | Audio | Duree | Calcul |','|---|---|---:|---:|']
    for case in report['cases']:lines.append('| '+', '.join(case['voices'])+' | '+case['audio']+' | '+str(case.get('metrics',{}).get('duration_s','?'))+' s | '+str(case.get('elapsed_s','?'))+' s |')
    lines+=['','Le rapport JSON contient le materiel, le pilote, les versions CUDA/PyTorch, les empreintes et le resultat des controles.',
            'Les journaux bruts, la base de donnees, les modeles et les fichiers de configuration ne sont pas inclus.',
            'Transmettre cette archive accompagnee, si possible, de vos remarques d’ecoute.']
    (output/'rapport_validation.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
    (output/'avis_ecoute.md').write_text('# Remarques d’ecoute facultatives\n\n- Anglais (John/Lucy) :\n- Espagnol (Luis/Alicia) :\n- Italien (Violetta/Marco) :\n- Volume des deux voix et fluidite des echanges :\n- Coupures, repetitions ou autre anomalie :\n\nA defaut, ce point reste non evalue ; le succes technique ne vaut pas validation d’ecoute.\n',encoding='utf-8')
    return report

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--raw',required=True);p.add_argument('--output',required=True);p.add_argument('--stage',required=True);p.add_argument('--status',required=True);p.add_argument('--exit-code',type=int,required=True);a=p.parse_args()
    report=build(a.raw,a.output,a.stage,a.status,a.exit_code)
    if a.status=='success' and not report['audio_validation']:raise SystemExit(1)
