from __future__ import annotations
import hashlib,json,os,pathlib,tarfile

REPO=pathlib.Path(__file__).resolve().parents[1]
def read(path):return json.loads(pathlib.Path(path).read_text(encoding='utf-8'))
def write(path,value):
    path=pathlib.Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    temp=path.with_name(path.name+'.new');temp.write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');os.replace(temp,path)
def digest(path):
    h=hashlib.sha256()
    with pathlib.Path(path).open('rb') as f:
        for data in iter(lambda:f.read(1024*1024),b''):h.update(data)
    return h.hexdigest()
def inside(root,relative):
    root=pathlib.Path(root).resolve();path=(root/relative).resolve()
    if not path.is_relative_to(root):raise ValueError('Chemin extérieur au dossier autorisé')
    return path
def extract(archive,destination):
    destination=pathlib.Path(destination).resolve();destination.mkdir(parents=True,exist_ok=True)
    with tarfile.open(archive,'r:*') as tar:
        for member in tar.getmembers():
            inside(destination,member.name)
            if not member.isfile() and not member.isdir():raise ValueError('Lien ou fichier spécial dans une archive source')
        tar.extractall(destination,filter='data')
def runtime_env(root,port=None):
    root=pathlib.Path(root).resolve();cache=root/'cache';data=root/'data'
    env=dict(os.environ)
    for key in list(env):
        if key.startswith('OMNIVOICE_') or key in ('HF_TOKEN','HUGGING_FACE_HUB_TOKEN'):env.pop(key,None)
    env.update(VOICE_SHARED_ROOT=str(root),OMNIVOICE_DATA_DIR=str(data),OMNIVOICE_CACHE_DIR=str(cache/'hf'),
               OMNIVOICE_ENGINES_DIR=str(root/'engines'),OMNIVOICE_ENV_FILE=str(root/'user.env'),
               HF_HOME=str(cache/'hf'),HF_HUB_CACHE=str(cache/'hf/hub'),HF_TOKEN_PATH=str(cache/'hf/token'),
               TORCH_HOME=str(cache/'torch'),NUMBA_CACHE_DIR=str(cache/'numba'),XDG_CACHE_HOME=str(cache),
               UV_CACHE_DIR=str(cache/'uv'),UV_PYTHON_INSTALL_DIR=str(root/'python'),UV_PYTHON_BIN_DIR=str(root/'bin'),
               PYTHONDONTWRITEBYTECODE='1',PYTHONIOENCODING='utf-8',PYTHONUNBUFFERED='1',
               HF_HUB_DISABLE_TELEMETRY='1',HF_HUB_OFFLINE='1',TORCH_COMPILE_DISABLE='1',
               OMNIVOICE_TTS_BACKEND='chatterbox-partage',OMNIVOICE_PRELOAD_CAPTURE_ASR='0',
               OMNIVOICE_PRELOAD_WATERMARK='0',OMNIVOICE_PRELOAD_TTS_ASR='0',
               OMNIVOICE_DISABLE_ANALYTICS='1',OMNIVOICE_IDLE_TIMEOUT='1800',
               TEMP=str(root/'tmp'),TMP=str(root/'tmp'))
    if port:
        env.update(OMNIVOICE_PUBLIC_API_BASE=f'http://127.0.0.1:{port}',OMNIVOICE_API_PORT=str(port),OMNIVOICE_PORT=str(port))
    return env
