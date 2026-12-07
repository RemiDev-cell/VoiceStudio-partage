import argparse,os,pathlib,sys
from .common import read,runtime_env
def main():
    p=argparse.ArgumentParser();p.add_argument('--root',required=True);p.add_argument('action',choices=['import']);a=p.parse_args()
    root=pathlib.Path(a.root).resolve();config=read(root/'installation.json');os.environ.update(runtime_env(root))
    sys.path[:0]=[str(pathlib.Path(config['upstream'])/'backend'),config['upstream']]
    from core.config import ensure_dirs
    ensure_dirs()
    from .catalogue import import_bundled
    voices=import_bundled(root)
    print('Profils disponibles :',', '.join(v['name'] for v in voices),flush=True)
if __name__=='__main__':main()
