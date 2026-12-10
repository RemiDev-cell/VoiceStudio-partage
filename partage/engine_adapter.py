import os,pathlib,re
from services.subprocess_backend import SubprocessBackend
from .common import REPO,read
from .catalogue import LANGUAGES,reference_settings
from .text import chunks

def config():return read(pathlib.Path(os.environ['VOICE_SHARED_ROOT'])/'installation.json')
class SharedBackend(SubprocessBackend):
    id='chatterbox-partage';display_name='Chatterbox V3 — profils partagés'
    gpu_compat=('cuda','mps','cpu');min_vram_gb=4.0;supports_cloning=True;supports_voice_design=False;_DEFAULT_SAMPLE_RATE=24000
    @classmethod
    def is_available(cls):
        try:
            c=config();return pathlib.Path(c['engine_python']).is_file() and (pathlib.Path(c['checkpoint'])/'t3_mtl23ls_v3.safetensors').is_file(),'Profils partagés installés'
        except (OSError,ValueError,KeyError):return False,'Installer d’abord cette distribution'
    @classmethod
    def venv_python(cls):return pathlib.Path(config()['engine_python'])
    @classmethod
    def sidecar_script(cls):return REPO/'partage/sidecar_entry.py'
    @property
    def supported_languages(self):return list(LANGUAGES)
    @property
    def sample_rate(self):return 24000
    @property
    def recv_timeout_s(self):return 1800.0
    def generate_raw(self,text,**kwargs):return super().generate(text,**kwargs)
    def generate(self,text,**kwargs):
        import torch
        from .audio import process_voice_segment
        voice=reference_settings(pathlib.Path(os.environ['VOICE_SHARED_ROOT']),kwargs['ref_audio'])
        reference=pathlib.Path(kwargs['ref_audio']).resolve()
        style=next((key for key,path in voice['styles'].items() if pathlib.Path(path).resolve()==reference),voice['default_style'])
        output=[]
        for index,chunk in enumerate(chunks(text)):
            parameters=dict(kwargs)
            if parameters.get('seed') is not None:parameters['seed']=int(parameters['seed'])+index
            audio=self.generate_raw(chunk,**parameters).squeeze().numpy()
            if output:output.append(torch.zeros(4320))
            output.append(torch.from_numpy(process_voice_segment(audio,voice,style,24000)))
        return torch.cat(output).unsqueeze(0)
