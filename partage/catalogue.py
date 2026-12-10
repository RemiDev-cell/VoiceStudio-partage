from __future__ import annotations
import contextlib,pathlib,shutil,sqlite3,time
from .common import REPO,read,write,inside,digest

LANGUAGES={'en':'English','fr':'French','es':'Spanish','de':'German','it':'Italian','ja':'Japanese','zh':'Chinese',
           'ar':'Arabic','da':'Danish','el':'Greek','fi':'Finnish','he':'Hebrew','hi':'Hindi','ko':'Korean','ms':'Malay',
           'nl':'Dutch','no':'Norwegian','pl':'Polish','pt':'Portuguese','ru':'Russian','sv':'Swedish','sw':'Swahili','tr':'Turkish'}
def bundled(repo=REPO):
    result=[]
    for item in read(pathlib.Path(repo)/'catalogue_voix.json')['voices']:
        if item.get('status')!='accepted':continue
        folder=inside(repo,item['path']);spec=read(inside(folder,item['expressions_file']));profile=read(inside(folder,item['profile_file']))
        if spec['language_id'] not in LANGUAGES:raise ValueError('Langue non prise en charge : '+spec['language_id'])
        styles={}
        for ref in spec['styles']:
            path=inside(folder,ref['reference'])
            if digest(path)!=ref['reference_sha256']:raise ValueError('Référence corrompue : '+str(path))
            styles[ref['style']]=str(path)
        assert spec['default_style'] in styles
        result.append({'id':item['id'],'name':item['name'],'language':spec['language_id'],'gender':item.get('gender',''),
                       'default_style':spec['default_style'],'styles':styles,'generation':spec['generation'],'profile':profile,'source':'bundled'})
        if item.get('aliases'):result[-1]['aliases']=item['aliases']
        if spec.get('generation_overrides'):
            result[-1]['generation_overrides']=spec['generation_overrides']
        if spec.get('postprocessing'):
            from .voice_processing import validate_processing
            validate_processing(spec['postprocessing'])
            result[-1]['postprocessing']=spec['postprocessing']
    if len({v['id'] for v in result})!=len(result):raise ValueError('Identifiants de voix en double')
    return result
def installed(root):return read(pathlib.Path(root)/'data/shared-catalogue.json')['voices']
def import_bundled(root,repo=REPO):
    root=pathlib.Path(root);dest=root/'data/voices';dest.mkdir(parents=True,exist_ok=True)
    catalogfile=root/'data/shared-catalogue.json'
    existing=read(catalogfile)['voices'] if catalogfile.exists() else []
    merged={v['id']:v for v in existing}
    for voice in bundled(repo):
        copied={}
        for style,reference in voice['styles'].items():
            target=dest/f"{voice['id']}-{style}.wav"
            if target.exists() and digest(target)!=digest(reference):raise ValueError('Référence locale modifiée : '+str(target))
            if not target.exists():shutil.copyfile(reference,target)
            copied[style]=str(target)
        voice['styles']=copied;neutral=dest/f"{voice['id']}.wav"
        if neutral.exists() and digest(neutral)!=digest(copied[voice['default_style']]):raise ValueError('La référence locale par défaut a été modifiée')
        if not neutral.exists():shutil.copyfile(copied[voice['default_style']],neutral)
        merged[voice['id']]=voice
    voices=list(merged.values());write(catalogfile,{'schema':1,'voices':voices})
    # Initialize the original VoiceStudio schema only inside this distribution.
    from core.db import init_db
    init_db()
    database=root/'data/omnivoice.db'
    with contextlib.closing(sqlite3.connect(database)) as db,db:
        columns={row[1] for row in db.execute('PRAGMA table_info(voice_profiles)')}
        for voice in voices:
            row={'id':voice['id'],'name':voice['name'],'language':LANGUAGES[voice['language']],
                 'ref_audio_path':voice['id']+'.wav','kind':'clone','seed':voice['generation'].get('seed'),
                 'description':'Profil de la distribution partagée','ref_text':'','instruct':'','created_at':time.time()}
            row={k:v for k,v in row.items() if k in columns}
            previous=db.execute('SELECT name FROM voice_profiles WHERE id=?',(voice['id'],)).fetchone()
            if previous:
                if voice.get('source')=='bundled' and previous[0] in voice.get('aliases',[]):
                    db.execute('UPDATE voice_profiles SET name=? WHERE id=?',(voice['name'],voice['id']))
                continue
            names=list(row);db.execute('INSERT INTO voice_profiles ('+','.join(names)+') VALUES ('+','.join('?' for _ in names)+')',[row[n] for n in names])
    return voices
def reference_settings(root,reference):
    candidate=pathlib.Path(reference).resolve()
    for voice in installed(root):
        paths=[pathlib.Path(p).resolve() for p in voice['styles'].values()]+[(pathlib.Path(root)/'data/voices'/f"{voice['id']}.wav").resolve()]
        if candidate in paths:return voice
    raise ValueError('Référence absente du catalogue de cette instance')
