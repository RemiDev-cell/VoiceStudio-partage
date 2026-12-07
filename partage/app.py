"""Original VoiceStudio API/UI plus the shared dialogue workspace."""
import contextlib,os,pathlib,sqlite3,sys,time,uuid
from .common import REPO,read,write,runtime_env
ROOT=pathlib.Path(os.environ['VOICE_SHARED_ROOT']).resolve();CONFIG=read(ROOT/'installation.json')
os.environ.update(runtime_env(ROOT,int(os.environ.get('VOICE_SHARED_PORT',CONFIG['port']))))
sys.path[:0]=[str(pathlib.Path(CONFIG['upstream'])/'backend'),CONFIG['upstream']]
from services import tts_backend
from .engine_adapter import SharedBackend
tts_backend._REGISTRY[SharedBackend.id]=SharedBackend
from main import app
from fastapi import APIRouter,HTTPException,Request
from fastapi.responses import FileResponse,HTMLResponse
from .catalogue import installed,LANGUAGES
from .jobs import prepare_job,get_job,parse_text
router=APIRouter(prefix='/partage')
@router.get('',response_class=HTMLResponse)
@router.get('/',response_class=HTMLResponse)
def workspace():return (REPO/'partage/ui.html').read_text(encoding='utf-8')
@router.get('/health')
def health():return {'instance_id':CONFIG['instance_id'],'distribution':'VoiceStudio-partage','device':CONFIG['device']}
@router.get('/api/catalogue')
def catalogue():
    return {'voices':[{k:v[k] for k in ('id','name','language','gender','default_style')}|{'styles':list(v['styles'])} for v in installed(ROOT)],
            'languages':LANGUAGES,'device':CONFIG['device'],'diagnostic':read(ROOT/'diagnostic.json')}
@router.post('/api/parse')
async def parse(request:Request):
    try:
        p=await request.json();return {'rows':parse_text(p['text'],installed(ROOT),p.get('default_voice'))}
    except (ValueError,KeyError) as exc:raise HTTPException(400,str(exc))
@router.post('/api/jobs')
async def create_job(request:Request):
    try:return prepare_job(ROOT,await request.json())
    except (ValueError,KeyError) as exc:raise HTTPException(400,str(exc))
@router.get('/api/jobs/{job_id}')
def job(job_id:str):
    try:return get_job(ROOT,job_id)
    except (ValueError,FileNotFoundError) as exc:raise HTTPException(404,str(exc))
@router.get('/api/jobs/{job_id}/audio')
def audio(job_id:str):
    try:
        item=get_job(ROOT,job_id)
        if item['status']!='done':raise ValueError('La génération n’est pas terminée')
        return FileResponse(ROOT/'data/outputs/shared'/job_id/item['output'],media_type='audio/mpeg',filename=item['output'])
    except (ValueError,FileNotFoundError,KeyError) as exc:raise HTTPException(404,str(exc))
@router.get('/api/references/{voice_id}/{style}')
def reference(voice_id:str,style:str):
    voice=next((v for v in installed(ROOT) if v['id']==voice_id),None)
    if not voice or style not in voice['styles']:raise HTTPException(404,'Référence introuvable')
    return FileResponse(voice['styles'][style],media_type='audio/wav')
@router.post('/api/voices')
async def add_voice(request:Request):
    try:
        form=await request.form();name=str(form.get('name','')).strip();language=str(form.get('language','')).strip()
        if not name or len(name)>100:raise ValueError('Indiquer un nom de profil, au maximum 100 caractères')
        if language not in LANGUAGES:raise ValueError('Langue non prise en charge par le moteur installé')
        files={key.removeprefix('reference_'):value for key,value in form.multi_items() if key.startswith('reference_') and getattr(value,'filename',None)}
        allowed={'neutre','curieux','reflexion','surprise','confusion','correction','satisfaction','amusement'}
        if 'neutre' not in files or not set(files).issubset(allowed):raise ValueError('Fournir au moins une référence neutre')
        if any(v['name'].casefold()==name.casefold() for v in installed(ROOT)):raise ValueError('Un profil porte déjà ce nom')
        import numpy as np,soundfile as sf
        from scipy.signal import resample_poly
        import math,io
        voice_id=uuid.uuid4().hex[:8];styles={};originals=ROOT/'data/voice-sources'/voice_id;originals.mkdir(parents=True)
        for style,upload in files.items():
            payload=await upload.read(32*1024*1024+1)
            if len(payload)>32*1024*1024:raise ValueError('Chaque référence doit faire moins de 32 Mo')
            x,sr=sf.read(io.BytesIO(payload),dtype='float32',always_2d=True);x=x.mean(axis=1)
            if not np.isfinite(x).all() or not 3<=len(x)/sr<=180:raise ValueError('Prévoir une référence propre entre 3 et 180 secondes')
            (originals/(style+pathlib.Path(upload.filename).suffix.lower())).write_bytes(payload)
            div=math.gcd(sr,24000);x=resample_poly(x,24000//div,sr//div)
            gain=min(10**(-23/20)/max(float(np.sqrt(np.mean(x*x))),1e-8),10**(-1/20)/max(float(np.max(np.abs(x))),1e-8));x*=gain
            path=ROOT/'data/voices'/f'{voice_id}-{style}.wav';sf.write(path,x,24000,subtype='PCM_16');styles[style]=str(path)
        import shutil
        shutil.copyfile(styles['neutre'],ROOT/'data/voices'/f'{voice_id}.wav')
        entry={'id':voice_id,'name':name,'language':language,'gender':str(form.get('gender','')),'default_style':'neutre','styles':styles,
               'generation':{'exaggeration':.4,'cfg_weight':.35,'temperature':.65,'seed':20261204},'source':'local','status':'listening_validation_pending'}
        data=read(ROOT/'data/shared-catalogue.json');data['voices'].append(entry);write(ROOT/'data/shared-catalogue.json',data)
        with contextlib.closing(sqlite3.connect(ROOT/'data/omnivoice.db')) as db,db:
            db.execute('INSERT INTO voice_profiles(id,name,language,ref_audio_path,kind,seed,created_at) VALUES(?,?,?,?,?,?,?)',
                       (voice_id,name,LANGUAGES[language],voice_id+'.wav','clone',20261204,time.time()))
        return {'id':voice_id,'name':name,'status':'listening_validation_pending'}
    except (ValueError,KeyError,RuntimeError) as exc:raise HTTPException(400,str(exc))
app.include_router(router)
