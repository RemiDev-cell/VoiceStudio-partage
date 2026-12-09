"""Real Linux CPU/CUDA synthesis through the shipped HTTP API.

Run after ci_smoke.py (CPU default) or a normal Linux installation (--root and
--device cuda). This harness does not lower hardware thresholds, install drivers,
or alter any accepted voice recipe.
"""
import argparse,hashlib,json,os,pathlib,platform,shutil,socket,subprocess,sys,time,urllib.request
REPO=pathlib.Path(__file__).resolve().parents[1];sys.path.insert(0,str(REPO))
from partage.common import read,write,runtime_env
from partage.install import fetch
from partage.preflight import inspect
from partage.run import probe

ROOT=pathlib.Path('/tmp/VoiceStudio partage ci');OUT=REPO/'qualification-linux-results'

def container_environment():
    if pathlib.Path('/.dockerenv').exists() or pathlib.Path('/run/.containerenv').exists():return True
    try:
        if any(word in pathlib.Path('/proc/1/cgroup').read_text().lower() for word in ('docker','kubepods','containerd','lxc')):return True
    except OSError:pass
    try:return subprocess.run(['systemd-detect-virt','--container','--quiet'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL).returncode==0
    except OSError:return False

def request(base,path,payload=None):
    data=json.dumps(payload).encode('utf-8') if payload is not None else None
    req=urllib.request.Request(base+path,data=data,headers={'Content-Type':'application/json'} if data else {})
    with urllib.request.urlopen(req,timeout=30) as response:return response.read()

def main():
    global ROOT,OUT
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root',type=pathlib.Path,default=ROOT)
    parser.add_argument('--output',type=pathlib.Path,default=OUT)
    parser.add_argument('--device',choices=['cpu','cuda'],default='cpu')
    parser.add_argument('--require-native',action='store_true')
    args=parser.parse_args();ROOT=args.root.resolve();OUT=args.output.resolve()
    assert platform.system()=='Linux' and platform.machine()=='x86_64'
    OUT.mkdir(parents=True,exist_ok=True)
    assert not (OUT/'result.json').exists(),'Preserve earlier qualification results; use a new output directory'
    report={'head':subprocess.check_output(['git','rev-parse','HEAD'],cwd=REPO,text=True).strip(),
            'platform':platform.platform(),'kernel':platform.release(),'device':args.device,'hardware':inspect(ROOT),
            'container':container_environment(),'wsl_kernel':'microsoft' in platform.release().lower(),
            'cpu_description':pathlib.Path('/proc/cpuinfo').read_text().split('model name',1)[-1].splitlines()[0].lstrip(' :\t'),
            'cpu_count':os.cpu_count(),'thread_limit':os.environ.get('OMP_NUM_THREADS'),'cases':[],'success':False}
    write(OUT/'result.json',report)
    if args.require_native and (report['container'] or report['wsl_kernel']):raise RuntimeError('Native Linux required; WSL and containers do not qualify')
    print('Qualification hardware:',json.dumps(report['hardware']),flush=True)
    # CI dependency setup is intentional even if the CI host has less RAM than
    # the supported user minimum. Its measured limits remain explicit in results.
    config=read(ROOT/'installation.json');assert config['device']==args.device,'Install the requested device first; no silent CPU fallback'
    model=read(REPO/'projet.json')['model'];modeldir=ROOT/'models/chatterbox';modeldir.mkdir(parents=True,exist_ok=True)
    for item in model['model_files']:fetch(item,modeldir/item['name'])
    report['model_files']=[{'name':i['name'],'sha256':i['sha256']} for i in model['model_files']]
    cache=modeldir/'models--ResembleAI--chatterbox';snapshot=cache/'snapshots'/model['model_revision'];snapshot.mkdir(parents=True,exist_ok=True)
    shutil.copyfile(modeldir/'Cangjie5_TC.json',snapshot/'Cangjie5_TC.json')
    (cache/'refs').mkdir(exist_ok=True);(cache/'refs/main').write_text(model['model_revision'],encoding='utf-8')
    # ci_smoke just stopped a server. Its old port can remain in TIME_WAIT,
    # so qualify a fresh OS-selected port instead of assuming 3916 is reusable.
    with socket.socket() as reservation:
        reservation.bind(('127.0.0.1',0));config['port']=reservation.getsockname()[1]
    config['checkpoint']=str(modeldir);write(ROOT/'installation.json',config)
    backend=config['backend_python'];env=runtime_env(ROOT);env['VOICE_SHARED_HOME']=str(ROOT)
    if args.device=='cuda':
        env['CUDA_DEVICE_ORDER']='PCI_BUS_ID';env['CUDA_VISIBLE_DEVICES']=str(config.get('cuda_device_index') or 0)
        report['selected_physical_gpu_index']=config.get('cuda_device_index') or 0
    probe_code="""import json,sys,torch
device=sys.argv[1]
if device=='cuda':assert torch.cuda.is_available(),'CUDA unavailable; do not fall back to CPU'
x=torch.arange(1024,device=device,dtype=torch.float32);checksum=float((x*x).sum().item())
if device=='cuda':torch.cuda.synchronize()
r=dict(torch_version=torch.__version__,cuda_version=torch.version.cuda,tensor_device=str(x.device),checksum=checksum,cuda_available=torch.cuda.is_available())
if device=='cuda':r.update(gpu_name=torch.cuda.get_device_name(0),compute_capability=list(torch.cuda.get_device_capability(0)))
print(json.dumps(r))
"""
    report['torch_probe']=json.loads(subprocess.check_output([config['engine_python'],'-c',probe_code,args.device],env=env,text=True))
    assert report['torch_probe']['tensor_device'].startswith(args.device)
    report['gpu_samples']=[]
    def sample_gpu():
        if args.device!='cuda':return
        raw=subprocess.check_output(['nvidia-smi','--id='+str(report['selected_physical_gpu_index']),'--query-gpu=index,name,memory.used,utilization.gpu','--format=csv,noheader,nounits'],text=True,timeout=10).strip()
        report['gpu_samples'].append({'time':time.time(),'rows':raw.splitlines()})
    sample_gpu();write(OUT/'result.json',report)
    # Decode and analyse with the actual installed Linux backend, not a local PC.
    measure_code="""import json,sys,numpy as np,soundfile as sf
x,sr=sf.read(sys.argv[1],dtype='float32',always_2d=True)
assert len(x)>0 and np.isfinite(x).all()
print(json.dumps(dict(sample_rate=sr,channels=x.shape[1],duration_s=len(x)/sr,rms=float(np.sqrt(np.mean(x*x))),peak=float(np.max(np.abs(x))))))
"""
    from partage.catalogue import bundled
    voices={v['id']:v for v in bundled()}
    it=[dict(voice_id=key,style=voices[key]['generation_overrides'][0]['style'],text=voices[key]['generation_overrides'][0]['text']) for key in ('96d03129','8d449edc')]
    prefix='validation_linux_cuda_' if args.device=='cuda' else 'validation_linux_'
    cases=[(prefix+'anglais',[
               dict(voice_id='f121b871',style='curieux',text='How could we make this explanation clearer?'),
               dict(voice_id='8fa0d721',style='reflexion',text='Let me think about that for a moment.')]),
           (prefix+'espagnol',[
               dict(voice_id='6da72fc6',style='reflexion',text='Déjame pensar un momento en esta pregunta.'),
               dict(voice_id='c867fcac',style='satisfaction',text='Ahora lo entiendo. Este ejemplo es mucho más claro.')]),
           (prefix+'italien',it)]
    base='http://127.0.0.1:'+str(config['port']);started=time.monotonic()
    with (ROOT/'logs/audio-qualification.log').open('wb') as log:
        process=subprocess.Popen(['bash',str(REPO/'Demarrer-Linux.sh'),'--no-browser'],cwd=REPO,env=env,stdout=log,stderr=log)
        try:
            for attempt in range(240):
                health=probe(config['port'])
                if health and health['instance_id']==config['instance_id']:break
                if process.poll() is not None:raise RuntimeError('Linux launcher exited; inspect qualification logs')
                time.sleep(1)
            else:raise TimeoutError('Linux startup timed out')
            assert request(base,'/partage') and request(base,'/')
            catalog=json.loads(request(base,'/partage/api/catalogue'));assert set(voices)<={v['id'] for v in catalog['voices']}
            for basename,rows in cases:
                text='\n\n'.join(voices[r['voice_id']]['name']+' ['+r['style']+']: '+r['text'] for r in rows)+'\n'
                (OUT/(basename+'.txt')).write_text(text,encoding='utf-8')
                parsed=json.loads(request(base,'/partage/api/parse',{'text':text}));assert parsed['rows']==rows
                began=time.monotonic();job=json.loads(request(base,'/partage/api/jobs',{'filename':basename+'.txt','rows':rows}))
                last=None;heartbeat=0
                while time.monotonic()-began<2700:
                    job=json.loads(request(base,'/partage/api/jobs/'+job['id']))
                    sample_gpu()
                    state=(job['status'],job['progress'])
                    if state!=last or time.monotonic()-heartbeat>60:
                        print(basename,state,'elapsed',round(time.monotonic()-began),flush=True);last=state;heartbeat=time.monotonic()
                    if job['status']=='done':break
                    if job['status']=='error':raise RuntimeError(job.get('error',str(job)))
                    if process.poll() is not None:raise RuntimeError('Linux launcher stopped during synthesis')
                    time.sleep(1 if args.device=='cuda' else 3)
                else:raise TimeoutError('Synthesis timed out: '+basename)
                target=OUT/job['output'];assert target.name==basename+'.mp3'
                target.write_bytes(request(base,job['download']))
                metrics=json.loads(subprocess.check_output([backend,'-c',measure_code,str(target)],env=env,text=True))
                assert metrics['sample_rate']==24000 and metrics['channels']==1
                assert 2<metrics['duration_s']<90 and .001<metrics['rms']<.5 and 0<metrics['peak']<=1
                assert len(job['timeline'])==len(rows)
                for event,row in zip(job['timeline'],rows):
                    assert event['voice']==voices[row['voice_id']]['name'] and event['end_s']>event['start_s']
                if basename.endswith('espagnol'):assert job['dialogue_processing']['recipe_id']=='luis-alicia-es-419'
                write(OUT/(basename+'.json'),job)
                elapsed=round(time.monotonic()-began,2)
                case=dict(name=basename,voices=[voices[r['voice_id']]['name'] for r in rows],voice_ids=[r['voice_id'] for r in rows],
                          audio=target.name,sha256=hashlib.sha256(target.read_bytes()).hexdigest(),metrics=metrics,
                          elapsed_s=elapsed,real_time_factor=round(elapsed/metrics['duration_s'],2),
                          dialogue_processing=job.get('dialogue_processing'))
                report['cases'].append(case);write(OUT/'result.json',report)
                print('REAL LINUX AUDIO:',json.dumps(case),flush=True)
        finally:
            if process.poll() is None:process.terminate()
            try:process.wait(timeout=30)
            except subprocess.TimeoutExpired:process.kill();process.wait(timeout=10)
            for attempt in range(60):
                if not probe(config['port']):break
                time.sleep(.5)
            else:raise RuntimeError('Qualification server survived its own launcher')
            report['server_stopped']=True;report['total_elapsed_s']=round(time.monotonic()-started,2);write(OUT/'result.json',report)
    assert {key for case in report['cases'] for key in case['voice_ids']}==set(voices)
    if args.device=='cuda':
        memory=[int(row.rsplit(',',2)[-2].strip()) for sample in report['gpu_samples'] for row in sample['rows'] if row.rsplit(',',2)[-2].strip().isdigit()]
        report['observed_peak_gpu_memory_mib']=max(memory) if memory else None
        assert report['observed_peak_gpu_memory_mib'] and report['observed_peak_gpu_memory_mib']>1024,'No model-sized GPU allocation observed during real synthesis'
    report['success']=True;write(OUT/'result.json',report)
    print('PASS: real Linux '+args.device+' HTTP synthesis, six voices, three MP3 files and clean shutdown',flush=True)

if __name__=='__main__':main()
