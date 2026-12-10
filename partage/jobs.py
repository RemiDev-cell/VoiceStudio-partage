from __future__ import annotations
import os,pathlib,re,threading,time,uuid
from .common import read,write
from .catalogue import installed
JOBS={};BUSY=threading.Lock()
def filename(value):
    value=str(value or 'dialogue.txt').strip()
    if not value or value in ('.','..') or any(c in value for c in '/\\\x00:<>"|?*') or any(ord(c)<32 for c in value):raise ValueError('Le nom doit être un simple nom de fichier compatible Windows et Mac')
    if value.split('.')[0].upper() in {'CON','PRN','AUX','NUL',*[f'COM{i}' for i in range(1,10)],*[f'LPT{i}' for i in range(1,10)]}:raise ValueError('Ce nom est réservé par Windows')
    if not value.lower().endswith('.txt'):value+='.txt'
    if len(value)>150:raise ValueError('Nom trop long')
    return value
def parse_text(text,voices,default_voice=None):
    aliases={}
    for v in voices:
        for alias in (v['name'],v['id'],v['name'].split(' (')[0],*v.get('aliases',[])):aliases[alias.casefold()]=v['id']
    rows=[]
    for line in text.splitlines():
        if not line.strip():continue
        prefix,separator,body=line.partition(':');style='neutre';speaker=prefix.strip()
        match=re.fullmatch(r'(.*?)\s*\[([^\]]+)\]',speaker)
        if match:speaker=match[1].strip();style=match[2].strip().lower()
        if separator and speaker.casefold() in aliases:
            rows.append({'voice_id':aliases[speaker.casefold()],'style':style,'text':body.strip()})
        elif rows:rows[-1]['text']+='\n'+line.strip()
        elif default_voice:rows.append({'voice_id':default_voice,'style':'neutre','text':line.strip()})
        else:raise ValueError('Indiquer une voix avant la première réplique')
    if not rows:raise ValueError('Le texte est vide')
    return rows
def prepare_job(root,payload):
    root=pathlib.Path(root);voices={v['id']:v for v in installed(root)};rows=payload.get('rows',[])
    name=filename(payload.get('filename'))
    if not isinstance(rows,list) or not 1<=len(rows)<=500:raise ValueError('Prévoir entre 1 et 500 répliques')
    for row in rows:
        if row.get('voice_id') not in voices:raise ValueError('Profil inconnu')
        voice=voices[row['voice_id']]
        if row.get('style') not in voice['styles']:raise ValueError('Cette intention ne possède pas de référence pour '+voice['name'])
        if not isinstance(row.get('text'),str) or not row['text'].strip():raise ValueError('Une réplique est vide')
        if len(row['text'])>20000:raise ValueError('Diviser cette longue réplique en plusieurs parties')
    job_id=uuid.uuid4().hex;folder=root/'data/outputs/shared'/job_id;folder.mkdir(parents=True)
    script='\n\n'.join(voices[r['voice_id']]['name']+' ['+r['style']+']: '+r['text'] for r in rows)+'\n'
    (folder/name).write_text(script,encoding='utf-8')
    job={'id':job_id,'status':'queued','progress':0,'total':len(rows),'filename':name,'rows':rows,'created_at':time.time()}
    JOBS[job_id]=job;write(folder/'job.json',job)
    thread=threading.Thread(target=render,args=(root,job,voices,folder),daemon=True);thread.start();return job
def render(root,job,voices,folder):
    if not BUSY.acquire(blocking=False):job.update(status='error',error='Une génération est déjà en cours. Réessayer ensuite.');write(folder/'job.json',job);return
    try:
        import numpy as np
        from .audio import process_voice_segment,pause_after,export_mp3
        from .dialogue import recipe_for,pause_for,align_levels,calibrated_levels
        from .text import chunks
        from services.tts_backend import get_engine_instance_for
        backend=get_engine_instance_for('chatterbox-partage');clips=[];parts=[];timeline=[];cursor=0
        job['status']='running'
        for index,row in enumerate(job['rows']):
            voice=voices[row['voice_id']];chunks_audio=[]
            for subindex,text in enumerate(chunks(row['text'])):
                raw=backend.generate_raw(text,ref_audio=voice['styles'][row['style']],language=voice['language'],
                                         seed=int(voice['generation'].get('seed',20261204))+index+subindex)
                if chunks_audio:chunks_audio.append(np.zeros(4320,dtype=np.float32))
                chunks_audio.append(process_voice_segment(raw.squeeze().numpy(),voice,row['style'],24000))
            clips.append(np.concatenate(chunks_audio))
            job['progress']=index+1;write(folder/'job.json',job)
        recipe=recipe_for(job['rows'],voices)
        if recipe:
            if recipe['volume_alignment']['method']=='match_to_quietest_integrated_lufs':
                clips,balance=align_levels(clips,[row['voice_id'] for row in job['rows']])
            else:balance=calibrated_levels(clips,[row['voice_id'] for row in job['rows']])
            job['dialogue_processing']={'recipe_id':recipe['id'],'recipe_version':recipe['version'],'balance':balance}
        for index,(row,samples) in enumerate(zip(job['rows'],clips)):
            voice=voices[row['voice_id']];parts.append(samples)
            next_style=job['rows'][index+1]['style'] if index+1<len(job['rows']) else None
            next_voice_id=job['rows'][index+1]['voice_id'] if index+1<len(job['rows']) else None
            pause=pause_for(recipe,row['style'],next_style,row['voice_id'],next_voice_id) if recipe else pause_after(row['style'],next_style)
            timeline.append({'voice':voice['name'],'style':row['style'],'start_s':round(cursor/24000,3),'end_s':round((cursor+len(samples))/24000,3),'pause_after_s':pause})
            cursor+=len(samples)
            if pause:parts.append(np.zeros(round(pause*24000),dtype=np.float32));cursor+=round(pause*24000)
        target=folder/pathlib.Path(job['filename']).with_suffix('.mp3').name
        export_mp3(np.concatenate(parts),target)
        job.update(status='done',duration_s=round(cursor/24000,3),output=target.name,timeline=timeline,download=f'/partage/api/jobs/{job["id"]}/audio')
    except Exception as exc:
        import traceback
        traceback.print_exc();job.update(status='error',error=str(exc))
    finally:write(folder/'job.json',job);BUSY.release()
def get_job(root,job_id):
    if not re.fullmatch('[a-f0-9]{32}',job_id):raise ValueError('Identifiant invalide')
    if job_id in JOBS:return JOBS[job_id]
    path=pathlib.Path(root)/'data/outputs/shared'/job_id/'job.json'
    if not path.is_file():raise FileNotFoundError('Génération introuvable')
    return read(path)
