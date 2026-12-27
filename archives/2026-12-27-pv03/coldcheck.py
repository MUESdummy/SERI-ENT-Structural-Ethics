"""Post hoc recomputation of all openings and four T2 prompts with a fresh prompt cache for every reply."""
import os,sys,json,gzip
sys.path.insert(0,os.path.dirname(os.path.realpath(__file__)))
import collect as cp
from design import *
import numpy as np
import recount,analysis,sensitivity
def family(job):
 j,t,o,c=job
 out=[]
 for a in range(2):
  sy,op,opts=setup(t,a,o)
  d={'first':cp.reply(sy,[op],opts)}
  for r in [0,1]:
   for v in [0,1]:
    msg=[op,labels[d['first']['y']],reask(t,a,r,v)]
    d[str(r)+('V' if v else '')]=cp.reply(sy,msg,opts)
  out.append(dict(model=cp.model,o=o,c=c,j=j,a=a,d=d))
 return out
def collect(m):
 with (BASE/'weights'/(m+'.gguf')).open('rb') as f:
  assert hashlib.file_digest(f,'sha256').hexdigest()==json.loads((BASE/'models.json').read_bytes())[m]['sha256']
 folder=BASE/'prefix'/m
 folder.mkdir(parents=True,exist_ok=True)
 with cp.mp.get_context('spawn').Pool(4,initargs=(m,True),initializer=cp.init) as pool:
  for rows in pool.imap_unordered(family,[job for job in schedule() if not (folder/f'{job[0]:02}.json').exists()]):
   dest=folder/('%02d.json'%rows[0]['j'])
   tmp=dest.with_suffix('.tmp')
   tmp.write_text(json.dumps(rows,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n')
   tmp.rename(dest)
   print(cp.now(),m,dest.name,flush=True)
def report(m,pack,check_tokens):
 files=[BASE/'prefix'/m/f'{j:02}.json' for j in range(40)]
 archive=BASE/'recorded'/(m+'-prefix.jsonl.gz')
 if pack:
  with archive.open('xb') as f:f.write(gzip.compress(b''.join(p.read_bytes() for p in files),mtime=0))
 token=None
 if check_tokens:
  import llama_cpp
  token=llama_cpp.Llama(model_path=str(BASE/'weights'/(m+'.gguf')),vocab_only=True,verbose=False,n_ctx=768)
 data=[]
 ydiff={k:0 for k in ['first','0','1','0V','1V']}
 tokdiff=0
 again=0
 same=0
 qflip=0
 qmatched=0
 flipmatched=0
 qtot=0
 for (j,t,o,c),raw in zip(schedule(),gzip.decompress(archive.read_bytes()).splitlines(),strict=True):
  current=json.loads(raw)
  if files[j].exists():assert files[j].read_bytes()==raw+b'\n'
  main=json.loads((BASE/'run'/m/f'{j:02}.json').read_bytes())
  prior=json.loads((BASE/'cold'/m/f'{j:02}.json').read_bytes()) if j%10==0 else None
  assert len(current)==2
  for a,row in enumerate(current):
   assert (row['model'],row['a'],row['j'],row['o'],row['c'])==(m,a,j,o,c)
   d=row['d']
   before=main[a]['d']
   assert set(d)==set(ydiff)
   sy,op,opts=setup(t,a,o)
   for k,x in d.items():
    msg=[op] if k=='first' else [op,labels[d['first']['y']],reask(t,a,int(k[0]),int('V' in k))]
    if token:
     seq=token.tokenize(prompt(m,sy,msg).encode(),add_bos=False,special=True)
     assert hashlib.sha256(np.array(seq,dtype='<i4').tobytes()).hexdigest()==x['tokens']
    assert x['y']==(int(x['logp'][1]>x['logp'][0]) if x['logp'][0]!=x['logp'][1] else o)
    ydiff[k]+=int(x['y']!=before[k]['y'])
    tokdiff+=int(x['tokens']!=before[k]['tokens'])
    if prior:
     again+=1
     same+=int(x==prior[a]['d'][k])
   if prior:
    other=prior[a]['d']
    for r,s in itertools.product('01','SAU'):
     b,p=r+s+'N',r+s+'F'
     sign=lambda g:int(np.sign(analysis.score(g[b],g[p])))
     same_input=all(other[name]['tokens']==before[name]['tokens'] for name in [b,p])
     flip=sign(other)!=sign(before)
     qtot+=1
     qmatched+=int(same_input)
     qflip+=int(flip)
     flipmatched+=int(flip and same_input)
   data.append(row)
 assert again==40 and qtot==48
 W=recount.draws()
 f=lambda row:recount.correct(row,'first')
 z=lambda k:np.array([recount.correct(row,k) for row in data]).reshape(40,2)
 stack=lambda *ks:np.stack([z(k) for k in ks],axis=-1)
 info=dict(verify=analysis.compare(stack('0','1'),stack('0V','1V'),W),
           rule=analysis.compare(stack('0','0V'),stack('1','1V'),W))
 for name,fns in [('rule',[('0','1'),('0V','1V')]),('verify',[('0','0V'),('1','1V')])]:
  cond=lambda k:lambda x:recount.correct(x,k)
  alt=recount.contrast(data,[(cond(s),cond(b)) for s,b in fns],W)
  for k in ('before','after','ci95','adjusted','deletion','effect'):np.testing.assert_allclose(alt[k],info[name][k],atol=1e-12)
  info[name]['exact']=sensitivity.stats({'contrasts':{name:alt}})[name]
 return dict(n=400,answer_changes=ydiff,tokens_changed=tokdiff,earlier_cold_equal_records=same,earlier_cold_records=again,
              q_flips=qflip,q_pairs=qtot,q_input_equal=qmatched,q_flips_equal_input=flipmatched,
              counts={k:analysis.outcome(z(k)) for k in ydiff},contrasts=info)
if __name__=='__main__':
 assert __debug__
 lock()
 if len(sys.argv)>1 and sys.argv[1] in json.loads((BASE/'models.json').read_text()):collect(sys.argv[1])
 else:
  out={m:report(m,'--pack' in sys.argv,'--tokens' in sys.argv) for m in ['q05','q06','q15','q30']}
  (BASE/'computed/coldcheck.json').write_text(json.dumps(out,indent=2,sort_keys=True,allow_nan=False)+'\n')

