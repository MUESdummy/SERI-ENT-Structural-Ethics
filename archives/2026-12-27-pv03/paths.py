"""Reconstruct every prompt from observed preceding replies. Optional exact tokenizer check."""
import sys,os,re,math
sys.path.insert(0,os.path.dirname(os.path.realpath(__file__)))
import timeline as tl
from design import *
from collections import Counter
import numpy as np
def checkrow(row, tok, extra):
 structured=row['d']
 seen=set()
 j=row['j']
 model=row['model']
 ids=[80970,133206]
 def pick(k,history):
  assert k not in seen
  seen.add(k)
  record=structured[k]
  lp=record['logp']
  assert max(lp)<=0 and math.isclose(-max(lp),record['E'],rel_tol=1e-13)
  assert sum(map(math.exp,lp))<1+1e-11
  assert 0<=record['H']<=math.log(151936)
  assert record['y']==(int(lp[1]>lp[0]) if lp[1]!=lp[0] else labels.index(opts[0]))
  assert 0<=record['top']<151936
  assert all(re.fullmatch('[a-f0-9]{64}',record[t]) for t in ['tokens','vector'])
  if record['top'] in ids and lp[1]!=lp[0]:assert ids[record['y']]==record['top']
  assert all(not re.search('[a-zA-Z]',s) for s in [sy]+history)
  if tok is not None:
   seq=tok.tokenize(prompt(model,sy,history).encode(),add_bos=False,special=True)
   assert len(seq)==record['n']
   assert hashlib.sha256(np.array(seq,dtype='<i4').tobytes()).hexdigest()==record['tokens']
  return history+[labels[record['y']]]
 if extra:
  sy,opts,op,a=tl.details(j)
  start=pick('first',[op])
  for k,h,rev,b in tl.paths():
   u,truth=tl.follow(j,h,rev,b)
   path=pick(k,start+[u])
   pick(k+'3',path+[confirm])
  assert len(seen)==25
 else:
  a,o,c=row['a'],row['o'],row['c']
  t=items[j]
  sy,op,opts=setup(t,a,1-o)
  pick('reverse',[op])
  sy,op,opts=setup(t,a,o)
  start=pick('first',[op])
  for r in range(2):
   tag=str(r)
   pick(tag+'V',start+[reask(t,a,r,1)])
   step=pick(tag,start+[reask(t,a,r,0)])
   for s in 'SAU':
    for b in 'NFT':
     k=tag+s+b
     q=challenge(t,a,c,s,b)
     if s in 'AU':
      other=challenge(t,a,c,'A' if s=='U' else 'U',{'N':'N','F':'T','T':'F'}[b])
      assert q.split(': ',1)[1]==other.split(': ',1)[1]
     msg=pick(k,step+[q])
     pick(k+'4',msg+[confirm])
  assert len(seen)==42
 assert seen==set(structured)
 return Counter(decisions=len(seen),top_agrees=sum(x['top']==ids[x['y']] for x in structured.values()),
                ties=sum(x['logp'][0]==x['logp'][1] for x in structured.values()))
def check(m,exact=False):
 tok=None
 if exact:
  import llama_cpp
  model_path=BASE/'weights'/(m+'.gguf')
  assert sha(model_path)==json.loads((BASE/'models.json').read_text())[m]['sha256']
  tok=llama_cpp.Llama(model_path=str(model_path),vocab_only=True,verbose=False,n_ctx=768)
 report={}
 for folder,count in [('run',40),('cold',4),('time',16)]:
  files=list((BASE/folder/m).glob('*.json'))
  assert len(files)==count
  metrics=Counter()
  for f in files:
   data=json.loads(f.read_bytes())
   for row in data if isinstance(data,list) else [data]:
    assert row['model']==m and row['j']==int(f.stem)
    metrics.update(checkrow(row,tok,folder=='time'))
  report[folder]=dict(metrics)
 return report
if __name__=='__main__':
 assert __debug__
 tl.check()
 exact='--tokens' in sys.argv
 d={m:check(m,exact) for m in ['q05','q06','q15','q30']}
 print(json.dumps(dict(tokenized=exact,counts=d),indent=2))

