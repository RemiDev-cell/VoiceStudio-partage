"""Check launch readiness and process-tree cleanup without touching other apps."""
import argparse,json,pathlib,subprocess,sys,time,urllib.request
REPO=pathlib.Path(__file__).resolve().parents[1];sys.path.insert(0,str(REPO))
from partage.common import read,runtime_env
from partage.run import probe
p=argparse.ArgumentParser();p.add_argument('--root',required=True);p.add_argument('--linux-shell',action='store_true');args=p.parse_args();root=pathlib.Path(args.root).resolve();config=read(root/'installation.json')
if probe(config['port']):raise RuntimeError('Test requires its own free configured port; no existing process will be stopped')
with (root/'logs/launcher-test.log').open('wb') as log:
    command=['bash',str(REPO/'Demarrer-Linux.sh'),'--no-browser'] if args.linux_shell else [sys.executable,'-m','partage.run','--root',str(root),'--no-browser']
    env=runtime_env(root);env['VOICE_SHARED_HOME']=str(root)
    process=subprocess.Popen(command,cwd=REPO,env=env,stdout=log,stderr=log)
    try:
        for attempt in range(180):
            health=probe(config['port'])
            if health and health['instance_id']==config['instance_id']:break
            if process.poll() is not None:
                log.flush()
                print((root/'logs/launcher-test.log').read_text(encoding='utf-8',errors='replace')[-10000:],flush=True)
                if (root/'logs/server.log').is_file():print((root/'logs/server.log').read_text(encoding='utf-8',errors='replace')[-10000:],flush=True)
                raise RuntimeError('Launcher failed; exit='+str(process.returncode))
            time.sleep(1)
        else:raise RuntimeError('Launcher readiness timed out')
        print('Launcher ready. Checking cleanup on parent termination.',flush=True)
    finally:
        if process.poll() is None:process.terminate()
        process.wait(timeout=30)
    for attempt in range(40):
        if probe(config['port']) is None:break
        time.sleep(.5)
    else:raise RuntimeError('The instance survived its launcher')
print('PASS: launched isolated instance and removed its server process tree',flush=True)
