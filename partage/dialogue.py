"""Approved dialogue recipes, selected by stable participant IDs."""
import math
from .common import REPO,read,inside

def recipe_for(rows,voices):
    participants={row['voice_id'] for row in rows}
    for relative in read(REPO/'projet.json').get('dialogue_settings',[]):
        recipe=read(inside(REPO,relative))
        if recipe.get('status')!='accepted' or participants!=set(recipe['voice_ids']):continue
        if any(voices[key]['language']!=recipe['language_id'] for key in participants):continue
        if recipe['volume_alignment']['method'] not in ('match_to_quietest_integrated_lufs','calibrated_per_segment_lufs_v5'):raise ValueError('Méthode d’équilibrage du dialogue non prise en charge')
        if recipe['volume_alignment']['method']=='calibrated_per_segment_lufs_v5' and any(not voices[key].get('postprocessing') for key in participants):raise ValueError('Profils V5 requis pour cette recette')
        return recipe
    return None

def pause_for(recipe,style,next_style,voice_id=None,next_voice_id=None):
    if next_style is None:return 0
    transition=str(voice_id)+':'+style+'->'+str(next_voice_id)+':'+next_style
    if transition in recipe['pauses'].get('voice_transitions_seconds',{}):return recipe['pauses']['voice_transitions_seconds'][transition]
    return recipe['pauses']['transitions_seconds'].get(style+'->'+next_style,recipe['pauses']['default_seconds'])

def calibrated_levels(clips,voice_ids,sr=24000):
    """Report levels after V5 per-reply calibration; do not impose another pair's gains."""
    import numpy as np,soundfile as sf
    from .audio import temporary_directory,measure
    levels={}
    with temporary_directory() as folder:
        for index,key in enumerate(dict.fromkeys(voice_ids)):
            path=folder/f'voice-{index}.wav'
            sf.write(path,np.concatenate([x for identity,x in zip(voice_ids,clips) if identity==key]),sr,subtype='FLOAT')
            levels[key]=float(measure(path)['input_i'])
    if not all(math.isfinite(value) for value in levels.values()):raise ValueError('Niveaux vocaux non mesurables')
    return {'method':'calibrated_per_segment_lufs_v5','input_levels_lufs':levels,'voice_gain_db':{key:0.0 for key in levels},'recalculated_for_this_text':True}

def align_levels(clips,voice_ids,sr=24000):
    import numpy as np,soundfile as sf
    from .audio import temporary_directory,measure
    before={}
    with temporary_directory() as folder:
        for index,key in enumerate(dict.fromkeys(voice_ids)):
            path=folder/f'voice-{index}.wav'
            sf.write(path,np.concatenate([x for identity,x in zip(voice_ids,clips) if identity==key]),sr,subtype='PCM_16')
            before[key]=measure(path)
    levels={key:float(value['input_i']) for key,value in before.items()}
    if not all(math.isfinite(value) for value in levels.values()):raise ValueError('Répliques trop courtes ou silencieuses pour équilibrer les voix ; allonger le texte.')
    target=min(levels.values());gains={key:round(target-value,3) for key,value in levels.items()}
    return [x*10**(gains[key]/20) for key,x in zip(voice_ids,clips)],{'method':'match_to_quietest_integrated_lufs','input_levels_lufs':levels,'target_lufs':target,'voice_gain_db':gains,'recalculated_for_this_text':True}
