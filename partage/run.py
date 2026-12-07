"""Start only the isolated instance, then open its shared workspace."""
import argparse,json,os,pathlib,socket,subprocess,sys,time,urllib.request,webbrowser
from .common import REPO,read,runtime_env

def probe(port):
    try:
        with urllib.request.urlopen(f'http://127.0.0.1:{port}/partage/health',timeout=1) as response:return json.load(response)
    except Exception:return None

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--root',required=True);parser.add_argument('--no-browser',action='store_true');args=parser.parse_args()
    root=pathlib.Path(args.root).expanduser().resolve();config=read(root/'installation.json');port=config['port']
    existing=probe(port)
    if existing and existing.get('instance_id')==config['instance_id']:
        print('Cette instance est déjà ouverte.')
        if not args.no_browser:webbrowser.open(f'http://127.0.0.1:{port}/partage')
        return
    while True:
        with socket.socket() as test:
            try:test.bind(('127.0.0.1',port));break
            except OSError:port+=1
    env=runtime_env(root,port);env['VOICE_SHARED_PORT']=str(port)
    subprocess.run([config['backend_python'],'-m','partage.manage','--root',str(root),'import'],cwd=REPO,env=env,check=True)
    logpath=root/'logs/server.log';logpath.parent.mkdir(exist_ok=True)
    sys.path.insert(0,str(pathlib.Path(config['upstream'])/'backend'))
    from core.contained_subprocess import spawn_owned
    with logpath.open('ab') as log:
        process=spawn_owned([config['backend_python'],'-m','uvicorn','partage.app:app','--host','127.0.0.1','--port',str(port)],cwd=REPO,env=env,stdout=log,stderr=log,stdin=subprocess.PIPE,creationflags=subprocess.CREATE_NO_WINDOW if os.name=='nt' else 0)
        try:
            for attempt in range(240):
                result=probe(port)
                if result and result.get('instance_id')==config['instance_id']:break
                if process.poll() is not None:raise RuntimeError('Le serveur ne démarre pas. Consulter '+str(logpath))
                time.sleep(1)
            else:raise RuntimeError('Délai de démarrage dépassé. Consulter '+str(logpath))
            print(f'VoiceStudio partagé : http://127.0.0.1:{port}/partage\nGarder cette fenêtre ouverte. Ctrl+C pour arrêter cette instance.',flush=True)
            if not args.no_browser:webbrowser.open(f'http://127.0.0.1:{port}/partage')
            process.wait()
        except KeyboardInterrupt:print('Arrêt de cette instance…')
        finally:
            if process.poll() is None:
                process.terminate()
                try:process.wait(timeout=20)
                except subprocess.TimeoutExpired:process.kill();process.wait()
            if process.stdin:process.stdin.close()

if __name__=='__main__':main()
