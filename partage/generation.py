"""Resolve validated per-phrase settings without changing other voice defaults."""
import pathlib
import unicodedata

def _text(value):
    return ' '.join(unicodedata.normalize('NFC',str(value)).split())

def generation_settings(voice,text,reference,seed=None):
    params=dict(voice['generation'])
    if seed is not None:params['seed']=seed
    rules=voice.get('generation_overrides',[])
    if not rules:return params
    ref=pathlib.Path(reference).resolve()
    styles={style for style,path in voice['styles'].items() if pathlib.Path(path).resolve()==ref}
    for rule in rules:
        if rule['language']!=voice['language'] or rule['style'] not in styles:continue
        if _text(rule['text'])!=_text(text):continue
        if rule.get('reference_sha256'):
            from .common import digest
            if digest(ref)!=rule['reference_sha256']:continue
        override=rule['generation']
        if set(override)-{'exaggeration','cfg_weight','temperature','seed'}:
            raise ValueError('Paramètre de correction vocale non pris en charge')
        params.update(override)
    return params
