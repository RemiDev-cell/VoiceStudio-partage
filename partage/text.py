"""Preserve short utterances; split only long texts at sentence/word boundaries."""
import re

def chunks(text,limit=350):
    text=text.strip()
    if not text:raise ValueError('Le texte est vide')
    if len(text)<=limit:return [text]
    result=[]
    for sentence in re.split(r'(?<=[.!?。！？])\s*',text):
        sentence=sentence.strip()
        while len(sentence)>limit:
            cut=sentence.rfind(' ',0,limit+1)
            if cut<=0:cut=limit
            result.append(sentence[:cut].strip());sentence=sentence[cut:].strip()
        if sentence:result.append(sentence)
    return result
