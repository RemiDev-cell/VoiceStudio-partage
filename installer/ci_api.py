"""Wait for the actual deferred VoiceStudio lifespan before probing routes."""
import pathlib,sys,time
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]))
import partage.app
from partage.catalogue import bundled,installed
from fastapi.testclient import TestClient
with TestClient(partage.app.app,base_url='http://127.0.0.1:3916') as client:
    for attempt in range(120):
        response=client.get('/partage/health')
        if response.status_code==200:break
        if attempt%10==0:print('Startup:',response.status_code,response.text[:300],flush=True)
        time.sleep(1)
    assert response.status_code==200,response.text
    response=client.get('/partage/api/catalogue');assert response.status_code==200,response.text
    expected={v['id']:v for v in bundled()}
    actual={v['id']:v for v in response.json()['voices']}
    assert expected.keys()<=actual.keys(), 'A bundled profile is missing from the running API'
    imported={v['id']:v for v in installed(partage.app.ROOT)}
    for key,voice in expected.items():
        assert actual[key]['name']==voice['name'] and actual[key]['language']==voice['language']
        assert set(actual[key]['styles'])==set(voice['styles'])
        assert imported[key]['generation']==voice['generation']
        assert imported[key].get('generation_overrides',[])==voice.get('generation_overrides',[])
        assert imported[key].get('postprocessing')==voice.get('postprocessing')
    assert client.get('/partage').status_code==200
    assert client.get('/').status_code==200
    print('All bundled profiles, references and corrected generation settings imported:',len(expected),flush=True)
    print('Original API, frontend and shared routes started successfully',flush=True)
