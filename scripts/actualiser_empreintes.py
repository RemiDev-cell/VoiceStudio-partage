"""Refresh delivered-file hashes after a reviewed repository change."""
import hashlib,pathlib
ROOT=pathlib.Path(__file__).resolve().parents[1]
EXCLUDE={'.git','__pycache__','.venv','venv','node_modules','.DS_Store','Thumbs.db'}
files=sorted(p for p in ROOT.rglob('*') if p.is_file() and not EXCLUDE.intersection(p.relative_to(ROOT).parts) and p.name!='SHA256SUMS.txt' and p.suffix not in ('.pyc','.pyo'))
for path in files:
    if path.suffix in {'.py','.txt','.md','.json','.html','.yml','.yaml','.command','.cmd','.ps1'} or path.name in {'.gitattributes','.gitignore','LICENSE'}:
        path.write_bytes(path.read_bytes().replace(b'\r\n',b'\n'))
lines=[hashlib.sha256(p.read_bytes()).hexdigest()+'  '+p.relative_to(ROOT).as_posix() for p in files]
(ROOT/'SHA256SUMS.txt').write_text('\n'.join(lines)+'\n',encoding='utf-8',newline='\n')
print(str(len(files))+' fichiers livrés enregistrés. Exécuter ensuite verifier_catalogue.py.')
