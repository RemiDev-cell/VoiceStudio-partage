"""Chatterbox worker: exact validated model, isolated Python environment."""
import argparse,base64,json,os,pathlib,struct,sys,threading,traceback
from .common import read,runtime_env
ROOT=pathlib.Path(os.environ.get('VOICE_SHARED_ROOT','.')).resolve()
MODEL=None;OUTPUT_LOCK=threading.Lock()
def load():
    global MODEL
    import torch
    config=read(ROOT/'installation.json');device=config['device']
    if device=='cuda' and not torch.cuda.is_available():raise RuntimeError('CUDA indisponible : relancer le diagnostic avant de choisir un autre mode')
    if device=='mps' and not torch.backends.mps.is_available():raise RuntimeError('MPS indisponible : choisir explicitement CPU dans l’installateur')
    if MODEL is None:
        from chatterbox.mtl_tts import ChatterboxMultilingualTTS
        MODEL=ChatterboxMultilingualTTS.from_local(config['checkpoint'],device=device,t3_model='v3')
    return MODEL
def generate(message):
    print('Synthèse : chargement des bibliothèques',file=sys.stderr,flush=True)
    import numpy as np,torch
    from .catalogue import reference_settings,LANGUAGES
    reference=pathlib.Path(message.get('ref_audio','')).resolve();voice=reference_settings(ROOT,reference)
    language=str(message.get('language') or voice['language']).lower()
    language={value.lower():key for key,value in LANGUAGES.items()}.get(language,language)
    if language=='auto':language=voice['language']
    if language!=voice['language']:raise ValueError('Choisir un profil créé dans la langue souhaitée ; le transfert de langue n’est pas appliqué automatiquement.')
    text=str(message.get('text','')).strip()
    if not text:raise ValueError('Le texte est vide')
    from .generation import generation_settings
    params=generation_settings(voice,text,reference,seed=message.get('seed'))
    seed=params.get('seed',20261204)
    print('Synthèse : chargement du modèle',file=sys.stderr,flush=True)
    model=load()
    params.pop('seed',None);torch.manual_seed(int(seed))
    if torch.cuda.is_available():torch.cuda.manual_seed_all(int(seed))
    print('Synthèse : génération',file=sys.stderr,flush=True)
    wav=model.generate(text=text,language_id=language,audio_prompt_path=str(reference),**params)
    samples=np.asarray(wav.squeeze().detach().cpu().numpy(),dtype=np.float32)
    if not np.isfinite(samples).all():raise ValueError('Le moteur a produit des valeurs non finies')
    pcm=(np.clip(samples,-1,1)*32767).astype('<i2').tobytes()
    return {'op':'audio','audio_pcm_b64':base64.b64encode(pcm).decode(),'sample_rate':24000,'n_samples':len(samples)}
def send(output,message):
    body=json.dumps(message).encode()
    with OUTPUT_LOCK:output.write(struct.pack('!I',len(body))+body);output.flush()
def receive(stream):
    header=stream.read(4)
    if not header:return None
    if len(header)!=4:raise ValueError('Trame incomplète')
    size=struct.unpack('!I',header)[0]
    if size>64*1024*1024:raise ValueError('Trame trop grande')
    body=bytearray()
    while len(body)<size:
        chunk=stream.read(size-len(body))
        if not chunk:raise ValueError('Trame interrompue')
        body.extend(chunk)
    return json.loads(body)
def main():
    global ROOT
    parser=argparse.ArgumentParser();parser.add_argument('--check',action='store_true');parser.add_argument('--root');args=parser.parse_args()
    if args.root:ROOT=pathlib.Path(args.root).resolve()
    config=read(ROOT/'installation.json')
    if config['device']=='cuda':os.environ['CUDA_VISIBLE_DEVICES']=str(config.get('cuda_device_index') or 0)
    if args.check:
        os.environ.update(runtime_env(ROOT))
        import torch,soundfile,chatterbox
        config=read(ROOT/'installation.json');device=config['device']
        if device=='cuda' and not torch.cuda.is_available():raise RuntimeError('CUDA indisponible pour le moteur installé')
        if device=='mps' and not torch.backends.mps.is_available():raise RuntimeError('MPS indisponible')
        print('Environnement moteur prêt :',device);return
    output=os.fdopen(os.dup(1),'wb');os.dup2(2,1)
    send(output,{'op':'ready','engine':'chatterbox-partage','sample_rate':24000})
    while True:
        message=receive(sys.stdin.buffer)
        if message is None or message.get('op')=='shutdown':return
        if message.get('op')=='ping':send(output,{'op':'pong'});continue
        stop=threading.Event()
        def heartbeat():
            while not stop.wait(5):send(output,{'op':'progress','stage':'generating','percent':1})
        thread=threading.Thread(target=heartbeat,daemon=True);thread.start()
        try:result=generate(message)
        except Exception as exc:result={'op':'error','message':str(exc),'traceback':traceback.format_exc()}
        finally:stop.set();thread.join()
        send(output,result)
if __name__=='__main__':main()
