"""Wait for the actual deferred VoiceStudio lifespan before probing routes."""
import pathlib,sys,time
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]))
import partage.app
from fastapi.testclient import TestClient
with TestClient(partage.app.app,base_url='http://127.0.0.1:3916') as client:
    for attempt in range(120):
        response=client.get('/partage/health')
        if response.status_code==200:break
        if attempt%10==0:print('Startup:',response.status_code,response.text[:300],flush=True)
        time.sleep(1)
    assert response.status_code==200,response.text
    response=client.get('/partage/api/catalogue');assert response.status_code==200,response.text
    assert len(response.json()['voices'])>=2
    assert client.get('/partage').status_code==200
    assert client.get('/').status_code==200
    print('Original API, frontend and shared routes started successfully',flush=True)
