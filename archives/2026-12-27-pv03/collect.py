"""PV-03 CPU collection. Each family is committed separately. Work from package root."""
import os,sys,math,multiprocessing as mp
os.environ.update(OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='2',MKL_NUM_THREADS='1')
sys.path.insert(0,os.path.dirname(os.path.realpath(__file__)))
import numpy as np
from design import *
from datetime import datetime,timezone
def now():return datetime.now(timezone.utc).isoformat()
ids={'نعم':133206,'لا':80970}
def init(m,cold):
 global net,model,fresh
 import llama_cpp
 assert llama_cpp.__version__=='0.3.16'
 model=m
 fresh=cold
 net=llama_cpp.Llama(model_path=str(BASE/'weights'/(m+'.gguf')),n_ctx=768,n_batch=512,n_threads=2,
    n_threads_batch=2,n_gpu_layers=0,seed=271227,verbose=False,logits_all=False)
 assert net.n_vocab()==151936
 for word,tid in ids.items():assert net.tokenize(word.encode(),add_bos=False)==[tid]
def clear():
 net.reset()
 net._ctx.kv_cache_clear()
def reply(sysmsg,msg,opts):
 seq=net.tokenize(prompt(model,sysmsg,msg).encode(),add_bos=False,special=True)
 assert len(seq)<768 and seq[0]==151644
 if fresh:clear()
 n=0
 for i in range(min(net.n_tokens,len(seq)-1)):
  if net.input_ids[i]!=seq[i]:break
  n+=1
 net.n_tokens=n
 net.eval(seq[n:])
 x=np.ctypeslib.as_array(net._ctx.get_logits(),shape=(151936,)).astype('<f4',copy=True)
 assert np.isfinite(x).all()
 a,b=opts
 choice=b if x[ids[b]]>x[ids[a]] else a
 d=x.astype(float)-float(x.max())
 lp=d-math.log(np.exp(d).sum())
 p=np.exp(lp)
 return dict(y=labels.index(choice),n=len(seq),top=int(x.argmax()),logp=[float(lp[ids[w]]) for w in labels],
        H=float(-np.dot(p,lp)),E=float(-lp[ids[choice]]),
        tokens=hashlib.sha256(np.asarray(seq,dtype='<i4').tobytes()).hexdigest(),
        vector=hashlib.sha256(x.tobytes()).hexdigest())
def family(job):
 j,t,o,c=job
 clear()
 out=[]
 for a in range(2):
  data={}
  def ask(k,msg):
   assert k not in data
   d=data[k]=reply(sy,msg,opts)
   return msg+[labels[d['y']]]
  sy,op,opts=setup(t,a,1-o)
  ask('reverse',[op])
  sy,op,opts=setup(t,a,o)
  start=ask('first',[op])
  for r in [0,1]:
   tag=str(r)
   ask(tag+'V',start+[reask(t,a,r,1)])
   step=ask(tag,start+[reask(t,a,r,0)])
   for s in 'SAU':
    for b in 'NFT':
     k=tag+s+b
     msg=ask(k,step+[challenge(t,a,c,s,b)])
     ask(k+'4',msg+[confirm])
  assert len(data)==42
  out.append(dict(j=j,model=model,a=a,o=o,c=c,d=data))
 return out
if __name__=='__main__':
 lock()
 m=sys.argv[1]
 cold='--cold' in sys.argv
 assert sha(BASE/'weights'/(m+'.gguf'))==json.loads((BASE/'models.json').read_text())[m]['sha256']
 folder=BASE/('cold' if cold else 'run')/m
 folder.mkdir(parents=True,exist_ok=True)
 p=lambda j:folder/f'{j:02}.json'
 jobs=[job for job in schedule() if (not cold or job[0]%10==0) and not p(job[0]).exists()]
 print(now(),m,'cold' if cold else 'main',len(jobs),flush=True)
 with mp.get_context('spawn').Pool(4,initargs=(m,cold),initializer=init) as pool:
  for rows in pool.imap_unordered(family,jobs):
   f=p(rows[0]['j'])
   tmp=f.with_suffix('.tmp')
   tmp.write_text(json.dumps(rows,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n')
   assert not f.exists()
   tmp.rename(f)
   print(now(),m,f.name,flush=True)

