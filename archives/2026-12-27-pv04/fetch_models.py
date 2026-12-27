"""Optional public inference download. Does not overwrite pre-existing files."""
import sys,subprocess,hashlib,json
from pathlib import Path
root=Path(__file__).resolve().parent
models=json.loads((root/'models.json').read_bytes())
(root/'weights').mkdir(exist_ok=True)
for m,rec in models.items():
 path=root/'weights'/(m+'.gguf')
 source='https://huggingface.co/{repo}/resolve/{revision}/{file}'.format(**rec)
 target=path if path.exists() else path.with_suffix('.download')
 if not path.exists():
  if target.exists():raise ValueError(str(target)+' already exists')
  subprocess.run(['curl','-fL','--retry','2',source,'-o',str(target)],check=True)
 with open(target,'rb') as f:
  if hashlib.file_digest(f,'sha256').hexdigest()!=rec['sha256']:raise ValueError('Digest mismatch '+m)
 if path!=target:target.rename(path)
 print(m,'verified')

