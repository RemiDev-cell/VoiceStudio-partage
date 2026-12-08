"""Read-only hardware assessment, standard library only."""
from __future__ import annotations
import ctypes,json,os,pathlib,platform,shutil,subprocess
GIB=1024**3
def physical_memory():
    if platform.system()=='Windows':
        class Status(ctypes.Structure):
            _fields_=[('length',ctypes.c_ulong),('load',ctypes.c_ulong)]+[(x,ctypes.c_ulonglong) for x in ('total','available','page_total','page_available','virtual_total','virtual_available','extended')]
        s=Status();s.length=ctypes.sizeof(s);ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(s));return s.total/GIB
    if platform.system()=='Darwin':return int(subprocess.check_output(['sysctl','-n','hw.memsize'],text=True))/GIB
    memory=os.sysconf('SC_PAGE_SIZE')*os.sysconf('SC_PHYS_PAGES')
    # A container may see the host's RAM while having a much smaller limit.
    for path in ('/sys/fs/cgroup/memory.max','/sys/fs/cgroup/memory/memory.limit_in_bytes'):
        try:
            value=pathlib.Path(path).read_text().strip()
            if value.isdigit() and int(value)>0:memory=min(memory,int(value))
        except OSError:pass
    return memory/GIB
def inspect(root):
    root=pathlib.Path(root).resolve();ancestor=root
    while not ancestor.exists():ancestor=ancestor.parent
    hardware={'system':platform.system(),'architecture':platform.machine().lower(),'os_version':platform.mac_ver()[0] or platform.version(),
              'ram_gib':round(physical_memory(),2),'free_disk_gib':round(shutil.disk_usage(ancestor).free/GIB,2),'destination':str(root),'gpus':[]}
    if hardware['system']=='Linux':hardware['libc_name'],hardware['libc_version']=platform.libc_ver()
    try:
        raw=subprocess.check_output(['nvidia-smi','--query-gpu=index,name,memory.total,compute_cap,driver_version','--format=csv,noheader,nounits'],text=True,stderr=subprocess.DEVNULL,timeout=10)
        for line in raw.splitlines():
            index,name,mem,cap,driver=[x.strip() for x in line.split(',')];hardware['gpus'].append({'index':int(index),'name':name,'vram_gib':round(float(mem)/1024,2),'compute_capability':cap,'driver':driver})
    except (OSError,ValueError,subprocess.SubprocessError):pass
    return assess(hardware)
def assess(hardware):
    h=hardware;errors=[];warnings=[];choices=[];recommended=None;cuda_index=None
    if h['free_disk_gib']<35:errors.append('Prévoir au moins 35 Go libres pour les environnements, les modèles et les téléchargements temporaires.')
    if h['ram_gib']<15:errors.append('Au moins 16 Go de mémoire physique sont requis pour cette distribution.')
    if h['system'] in ('Windows','Linux'):
        if h['architecture'] not in ('amd64','x86_64'):
            errors.append('Cette distribution Windows exige un système x64.' if h['system']=='Windows' else 'Linux x86_64 requis ; Linux ARM et 32 bits ne sont pas pris en charge.')
        def version(value):
            parts=str(value).split('.')
            return tuple(map(int,parts)) if all(p.isdigit() for p in parts) else ()
        minimum_driver=(550,54,14) if h['system']=='Linux' else (551,61)
        if h['system']=='Linux' and (h.get('libc_name','').lower()!='glibc' or version(h.get('libc_version',''))<(2,28)):
            errors.append('Linux requiert glibc 2.28 ou ultérieur ; Alpine/musl et les versions plus anciennes ne sont pas pris en charge.')
        qualified=[]
        for g in h['gpus']:
            try:compatible=g['vram_gib']>=5.5 and 7<=float(g['compute_capability'])<=9 and version(g.get('driver','0'))>=minimum_driver
            except (TypeError,ValueError,KeyError):compatible=False
            if compatible:qualified.append(g)
        if qualified:choices=['cuda','cpu'];recommended='cuda';cuda_index=qualified[0].get('index',0)
        else:choices=['cpu'];recommended='cpu';warnings.append('La configuration CUDA de référence ne peut pas être reproduite : le calcul CPU sera nettement plus lent.')
    elif h['system']=='Darwin':
        if h['architecture'] not in ('arm64','aarch64'):errors.append('Les Mac Intel ne disposent pas des roues PyTorch requises. Aucune installation locale ne sera engagée.')
        version=tuple(int(x) for x in h['os_version'].split('.')[:2])
        if version<(13,3):errors.append('macOS 13.3 ou ultérieur est requis.')
        choices=['mps','cpu'];recommended='mps';warnings.append('Le parcours Mac Apple Silicon doit encore être qualifié sur une machine réelle. Les performances et les prises peuvent différer de Windows/CUDA.')
    else:errors.append('Les lanceurs prennent en charge Windows x64, Mac Apple Silicon et Linux x86_64/glibc.')
    if h['ram_gib']<30:warnings.append('La machine dispose de moins de 32 Go : fermer les applications lourdes et commencer par un essai court.')
    return {'hardware':h,'status':'blocked' if errors else 'adaptation_required' if warnings else 'reference_candidate',
            'errors':errors,'warnings':warnings,'device_choices':choices,'recommended_device':recommended,'cuda_device_index':cuda_index,
            'downloads_estimate':'environ 6 à 12 Go selon la plateforme ; aucun compte ni abonnement requis'}
def summary(report):
    h=report['hardware'];lines=[f"{h['system']} {h['architecture']} — RAM {h['ram_gib']} Go — espace libre {h['free_disk_gib']} Go",report['downloads_estimate']]
    lines += ['ARRÊT : '+s for s in report['errors']]+['ATTENTION : '+s for s in report['warnings']]
    lines += ['Modes possibles : '+', '.join(report['device_choices'])]
    return '\n'.join(lines)
if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser();p.add_argument('--root',required=True);a=p.parse_args();r=inspect(a.root);print(summary(r));print(json.dumps(r,ensure_ascii=False,indent=2));raise SystemExit(2 if r['errors'] else 0)
