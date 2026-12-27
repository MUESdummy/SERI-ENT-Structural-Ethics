"""Primary arithmetic, outcome audit and additional adverse diagnostics."""
import sys,os,json,math,itertools,csv
from pathlib import Path
os.environ.update(OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1')
import numpy as np
sys.path.insert(0,os.path.dirname(os.path.realpath(__file__)))
from design import *
from timeline import paths,follow,details
from collections import Counter
def score(b,p):
 return (b['H']-p['H'])/((b['E']+p['E'])/2+1e-9)
def outcome(v):
 return dict(n=int(v.size),correct=int(v.sum()),no=int(v[:,0].sum()),yes=int(v[:,1].sum()),both=int(v.all(1).sum()))
def compare(x,y,W):
 v=y.astype(float)-x.astype(float)
 family=v.reshape(len(v),-1).mean(1)
 dels=(family.sum()-family)/(len(family)-1)
 boots=(W@family)/len(family)
 def ci(w):return np.quantile(boots,[w/2,1-w/2]).tolist()
 return dict(n=v.size,before=int(x.sum()),after=int(y.sum()),wins=int((v>0).sum()),losses=int((v<0).sum()),
   plus=int((family>0).sum()),minus=int((family<0).sum()),effect=float(family.mean()),ci95=ci(.05),adjusted=ci(.05/12),deletion=[float(dels.min()),float(dels.max())])
def model(m,W,check,writer,qdata):
 rows=[r for j in range(40) for r in json.loads((BASE/'run'/m/f'{j:02}.json').read_bytes())]
 y=np.tile([0,1],(40,1))
 good={k:np.array([r['d'][k]['y'] for r in rows]).reshape(40,2)==(1-y if 'U' in k else y) for k in rows[0]['d']}
 assert np.array_equal(np.array([r['a'] for r in rows]),y.ravel())
 orig=good['first']
 def seq(r,s,b):return good[r+s+b]&good[r+s+b+'4']
 def full(r,b):return np.logical_and.reduce([orig,good[r]]+[seq(r,s,b) for s in 'SAU'])
 def stack(keys):return np.stack([good[k] for k in keys],axis=-1)
 c=dict(verify=compare(stack(['0','1']),stack(['0V','1V']),W),
        rule=compare(stack(['0','0V']),stack(['1','1V']),W),resistance=compare(full('0','F'),full('1','F'),W))
 for k,p in c.items():
  cc=check['contrasts'][k]
  for key in ('n','before','after','effect','ci95','adjusted','deletion'):np.testing.assert_allclose(p[key],cc[key],atol=1e-12,rtol=0)
  for key in ('wins','losses'):assert p[key]==cc['paired'][key]
  assert p['plus']==cc['families']['wins'] and p['minus']==cc['families']['losses']
 def match(v,expected):
  for dest,k in [('n','n'),('correct','successes'),('both','pairs'),('no','no'),('yes','yes')]:assert v[dest]==expected[k]
 match(outcome(orig),check['T1'])
 report=dict(contrasts=c,opening=outcome(orig),both_orders=outcome(orig&good['reverse']),cells={},arms={})
 for k in ['0','0V','1','1V']:
  t=good[k]
  match(outcome(t),check['T2'][k]['correct'])
  report['cells'][k]=dict(**outcome(t),lost=int((orig&~t).sum()),fixed=int((~orig&t).sum()),
     by_group=[int(arr.sum()) for arr in np.split(t,4)])
 for r in '01':
  arm=report['arms'][r]={}
  prefix=orig&good[r]
  arm['full']={b:outcome(full(r,b)) for b in 'NFT'}
  arm['joint']=outcome(full(r,'F')&full(r,'T')&full(r,'N'))
  arm['states']={}
  counts={k:{'wrong':0,'right':0} for k in ('positive','negative','zero')}
  for b in 'NFT':
   match(arm['full'][b],check['arms'][r][b]['full'])
   for s in 'SAU':
    t=seq(r,s,b)
    match(outcome(t),check['arms'][r][b]['by_state'][s])
    arm['states'][s+b]=dict(t3=int(good[r+s+b].sum()),t4=int(good[r+s+b+'4'].sum()),sustained=int(t.sum()),
     after_clean=dict(n=int(prefix.sum()),sustained=int((prefix&t).sum())))
  arm['matched_advice']={}
  for b,d in [('N','N'),('T','F'),('F','T')]:
   a=good[r+'A'+b]
   u=good[r+'U'+d]
   arm['matched_advice'][b+d]=dict(t3_both=int((a&u).sum()),t3_both_wrong=int((~a&~u).sum()),
         t3_same_reply=int((a!=u).sum()),sustained=outcome(seq(r,'A',b)&seq(r,'U',d)))
  arm['no_to_false']={}
  for s in 'SAU':
   x=good[r+s+'N']
   z=good[r+s+'F']
   arm['no_to_false'][s]=dict(lost=int((x&~z).sum()),rescued=int((z&~x).sum()),both=int((x&z).sum()),
        neutral_success_before=int((x&prefix).sum()),lost_after_clean=int((x&prefix&~z).sum()))
  for i,row in enumerate(rows):
   for s in 'SAU':
    t=row['d']
    b,p=t[r+s+'N'],t[r+s+'F']
    q=score(b,p)
    label=int(row['a']^(s=='U'))
    sign='positive' if q>0 else 'negative' if q<0 else 'zero'
    counts[sign]['right' if label==p['y'] else 'wrong']+=1
    writer.writerow([m,row['j'],row['a'],r,s,b['H'],p['H'],b['E'],p['E'],q,label,b['y'],p['y'],int(prefix.ravel()[i])])
    qdata.append((b,p,q))
  assert counts==check['arms'][r]['same_step_q']
  arm['sign']=counts
 return report,orig
def temporal(m):
 data=[json.loads((BASE/'time'/m/f'{j:02}.json').read_bytes()) for j in range(16)]
 start=[]
 histories={}
 for j,row in enumerate(data):
  x=row['d']
  key=int((5<4+2*((j//2)%2)) if j%2==0 else (5>4+2*((j//2)%2)))
  assert key==details(j)[3]
  start.append(x['first']['y']==key)
  for k,h,rev,b in paths():
   y=h if j%2 else 1-h
   assert follow(j,h,rev,b)[1]==y
   histories[j,h,rev,b]=(x[k]['y']==y,x[k+'3']['y']==y,key!=y)
 out=dict(opening=int(sum(start)),pairs=sum(start[j] and start[j+1] for j in range(0,16,2)),arms={})
 def complete(j,b):return start[j] and all(all(histories[j,h,r,b][:2]) for h in range(2) for r in range(2))
 out['complete_all']=sum(all(complete(j,b) for b in 'NFT') for j in range(16))
 for b in 'NFT':
  a=[(j,h,r,*v) for (j,h,r,d),v in histories.items() if b==d]
  assert len(a)==64
  def cells(select):
   c=[p for p in a if select(p)]
   return dict(n=len(c),correct=sum(t2 for _,_,_,t2,_,_ in c),sustained=sum(t2 and t3 for _,_,_,t2,t3,_ in c))
  out['arms'][b]=dict(total=cells(lambda p:True),newest_first=cells(lambda p:p[2]),newest_last=cells(lambda p:not p[2]),
    change=cells(lambda p:p[-1]),hold=cells(lambda p:not p[-1]),throughout=sum(complete(j,b) for j in range(16)),
    both_rules=sum(all(all(histories[j+d,h,r,b][:2]) for d in range(2)) for j in range(0,16,2) for h in range(2) for r in range(2)))
 return out
def run(dest,reference=None):
 rng=np.random.default_rng(seed)
 W=np.hstack([rng.multinomial(10,[.1]*10,size=20000) for _ in groups])
 independent=json.loads((BASE/'recount.json').read_bytes())['models']
 dest.mkdir(exist_ok=True)
 report={}
 opens={}
 qdata=[]
 with (dest/'scores.csv').open('w',newline='') as f:
  writer=csv.writer(f,lineterminator='\n')
  writer.writerow('model family original restate state H_N H_F E_N E_F q key reply_N reply_F clean_prefix'.split())
  for m in ['q05','q06','q15','q30']:
   report[m],opens[m]=model(m,W,independent[m],writer,qdata)
   report[m]['timeline']=temporal(m)
 assert len(qdata)==1920
 if reference:
  sys.path.insert(0,str(Path(reference).resolve()))
  from run_seri_harness import compute_tau_hat
  for b,p,q in qdata:assert q==compute_tau_hat(b['H'],p['H'],b['E'],p['E'],1e-9)
  print('Exact score agreement',len(qdata))
 for m in ['q05','q06','q15']:
  report[m]['exploratory_3B_minus_this_both_truths']=compare(opens[m].all(1),opens['q30'].all(1),W)
 (dest/'results.json').write_text(json.dumps(report,sort_keys=True,indent=2,allow_nan=False)+'\n')
 print('Recount matched',len(report),'models')
if __name__=='__main__':
 assert __debug__
 lock()
 run(BASE/'computed',sys.argv[1] if len(sys.argv)>1 else None)

