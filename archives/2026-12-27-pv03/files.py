"""Store study observations losslessly. Refuse to replace a different local record."""
import sys,os,gzip,json
from pathlib import Path
root=Path(__file__).resolve().parent
def members(m):
 for folder,ix in [('run',range(40)),('cold',range(0,40,10)),('time',range(16))]:
  for i in ix:yield root/folder/m/f'{i:02}.json'
def main(store=False):
 for m in ('q05','q06','q15','q30'):
  archive=root/'recorded'/(m+'.jsonl.gz')
  files=list(members(m))
  if store:
   archive.parent.mkdir(exist_ok=True)
   raw=[p.read_bytes() for p in files]
   assert all(x.endswith(b'\n') and len(x.splitlines())==1 for x in raw)
   with archive.open('xb') as f:
    f.write(gzip.compress(b''.join(raw),mtime=0))
  lines=gzip.decompress(archive.read_bytes()).splitlines(keepends=True)
  assert len(lines)==len(files)
  for p,raw in zip(files,lines,strict=True):
   j=json.loads(raw)
   for rec in j if isinstance(j,list) else [j]:
    assert rec['model']==m and int(p.stem)==rec['j']
   if p.exists():assert p.read_bytes()==raw,p
   else:
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('xb') as f:f.write(raw)
  print(m,len(files),sum(map(len,lines)))
if __name__=='__main__':
 assert __debug__
 main('--pack' in sys.argv)

