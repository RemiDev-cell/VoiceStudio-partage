"""Validated trim, gain and joins, recalculated for each generated segment."""
import contextlib,json,pathlib,re,shutil,subprocess,tempfile,uuid
import numpy as np,soundfile as sf,imageio_ffmpeg

def ffmpeg():return imageio_ffmpeg.get_ffmpeg_exe()

@contextlib.contextmanager
def temporary_directory():
    # Inherit the destination ACL, including when launched from a Windows sandbox.
    path=pathlib.Path(tempfile.gettempdir())/('voicestudio-'+uuid.uuid4().hex)
    path.mkdir()
    try:yield path
    finally:shutil.rmtree(path)
def measure(path):
    p=subprocess.run([ffmpeg(),'-hide_banner','-nostdin','-i',str(path),'-af','loudnorm=I=-20:TP=-1.5:LRA=11:print_format=json','-f','null','-'],capture_output=True,text=True,check=True)
    return json.loads(re.findall(r'\{[^{}]+\}',p.stderr,re.S)[-1])
def process_segment(samples,sr=24000):
    samples=np.asarray(samples,dtype=np.float32).copy()
    if not len(samples) or not np.isfinite(samples).all():raise ValueError('Audio vide ou invalide')
    frame_size=round(sr*.01);frames=np.pad(samples,(0,(-len(samples))%frame_size)).reshape(-1,frame_size)
    active=np.flatnonzero(np.sqrt(np.mean(frames*frames,axis=1))>.00316)
    if not len(active):raise ValueError('Le moteur n’a produit que du silence')
    begin=max(0,int(active[0]*frame_size-.06*sr));end=min(len(samples),int((active[-1]+1)*frame_size+.06*sr));samples=samples[begin:end]
    with temporary_directory() as folder:
        path=pathlib.Path(folder)/'segment.wav';sf.write(path,samples,sr,subtype='PCM_16');level=measure(path)
    gain=min(-20-float(level['input_i']),-1.5-float(level['input_tp']));samples*=10**(gain/20)
    fade=min(round(.004*sr),len(samples)//4)
    if fade:samples[:fade]*=np.linspace(0,1,fade);samples[-fade:]*=np.linspace(1,0,fade)
    return samples.astype(np.float32)
def pause_after(style,next_style):
    if next_style is None:return 0
    return {('curieux','reflexion'):.22,('reflexion','satisfaction'):.18,('satisfaction','curieux'):.24}.get((style,next_style),.22)

def process_voice_segment(samples,voice,style,sr=24000):
    settings=voice.get('postprocessing')
    if not settings:return process_segment(samples,sr)
    from .voice_processing import process_expressive_segment
    return process_expressive_segment(samples,settings,style,sr)
def export_mp3(samples,target,sr=24000):
    target=pathlib.Path(target)
    if target.exists():raise FileExistsError('Cet export existe déjà : choisir un autre nom')
    target.parent.mkdir(parents=True,exist_ok=True)
    with temporary_directory() as folder:
        raw=pathlib.Path(folder)/'dialogue.wav';sf.write(raw,samples,sr,subtype='PCM_16')
        subprocess.run([ffmpeg(),'-v','error','-nostdin','-i',str(raw),'-ar',str(sr),'-ac','1','-c:a','libmp3lame','-b:a','192k','-map_metadata','-1',str(target)],check=True)
    subprocess.run([ffmpeg(),'-v','error','-nostdin','-i',str(target),'-f','null','-'],capture_output=True,check=True)
