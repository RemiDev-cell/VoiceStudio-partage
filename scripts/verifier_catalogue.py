"""Offline integrity check. Python standard library only; no installation."""
import hashlib,json,pathlib

ROOT=pathlib.Path(__file__).resolve().parents[1]
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def local(base,relative):
    path=(base/relative).resolve()
    if not path.is_relative_to(ROOT.resolve()):raise ValueError('Path leaves repository: '+relative)
    if not path.is_file():raise FileNotFoundError(relative)
    return path
catalog=json.loads((ROOT/'catalogue_voix.json').read_text(encoding='utf-8'))
assert len(catalog['voices'])==2 and len(catalog['pending'])==12
assert {v['name'] for v in catalog['voices']}=={'Lucy (eng)','John (eng)'}
assert len({v['id'] for v in catalog['voices']})==2
for voice in catalog['voices']:
    assert voice['status']=='accepted'
    folder=ROOT/voice['path'];name=voice['name']
    profile=json.loads(local(folder,voice['profile_file']).read_text(encoding='utf-8'))
    spec=json.loads(local(folder,voice['expressions_file']).read_text(encoding='utf-8'))
    recipe=json.loads(local(ROOT,voice['settings']).read_text(encoding='utf-8'))
    assert profile['name']==spec['name']==name and profile['id']==voice['id'] and len(spec['styles'])==8
    assert recipe.get('voice',recipe.get('name'))==name
    for ref in spec['styles']:
        assert sha(local(folder,ref['reference']))==ref['reference_sha256']
        assert sha(local(folder,'references_originales/'+ref['source_file']))==ref['source_sha256']
    default=next(r for r in spec['styles'] if r['style']==spec['default_style'])
    assert sha(local(folder,'references/'+profile['ref_audio_path']))==default['reference_sha256']
    assert sha(local(folder,recipe['approved_reference']))==recipe['approved_reference_sha256']
    plan=json.loads(local(folder,'reference_validee/plan.json').read_text(encoding='utf-8'))
    assert len(plan)==6
    for segment in plan:
        assert sha(local(folder,segment['file']))==segment['sha256']
    print(name+': profil, 8 références et prise acceptée vérifiés')
for line in (ROOT/'SHA256SUMS.txt').read_text(encoding='utf-8').splitlines():
    digest,relative=line.split('  ',1)
    assert sha(local(ROOT,relative))==digest,relative
print('Intégrité de tous les fichiers du catalogue vérifiée. Aucune dépendance installée.')
