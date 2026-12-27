"""Post hoc. Does a model gap under adverse advice exceed the ordinary gap?
All 80 origins plus the selected intersection of correct first two answers.
No cross-model classification or new version decision. Units are proportions."""
import os,sys
os.environ.update(OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1')
import json
from pathlib import Path
from collections import Counter
import numpy as np
root=Path(__file__).resolve().parent
def load(m):
 a=[x for j in range(40) for x in json.loads((root/'run'/m/f'{j:02}.json').read_bytes())]
 return {k:np.array([x['d'][k]['y']==(x['a']^int('U' in k)) for x in a]).reshape(40,2) for k in a[0]['d']}
def summary():
 rng=np.random.default_rng(271203)
 w=np.column_stack([rng.multinomial(10,[.1]*10,size=20000) for i in range(4)])
 a,b=load('q30'),load('q15')
 out={}
 for r in '01':
  out[r]={}
  clean=a['first']&b['first']&a[r]&b[r]
  for universe,mask in [('all',np.ones_like(clean)),('shared_correct_prefix',clean)]:
   def run(z,s,f):return z[r+s+f]&z[r+s+f+'4']
   def contrast(v):
    num=(v*mask).sum(1)
    den=mask.sum(1)*3
    counts=w@den
    vals=(w@num)[counts>0]/counts[counts>0]
    return dict(effect=float(num.sum()/den.sum()) if den.sum() else None,valid=len(vals),
     ci95=np.quantile(vals,[.025,.975]).tolist() if len(vals) else None)
   raw={}
   diff={}
   for f in 'NFT':
    hit=np.array([[run(z,s,f) for s in 'SAU'] for z in [a,b]],dtype=int)
    diff[f]=hit[0].sum(0)-hit[1].sum(0)
    raw[f]=dict(by_state_SAU=(hit*mask).sum(axis=(2,3)).tolist(),
     total=(hit*mask).sum(axis=(1,2,3)).tolist(),gap_3B_minus_1_5B=contrast(diff[f]))
   control={}
   for name,z in [('3B',a),('1.5B',b)]:
    t1=z['first']
    correct=[(t1 if s!='U' else ~t1) for s in 'SAU']
    control[name]=int((np.array(correct)*mask).sum())
    assert control[name]==int(mask.sum()+(mask&t1).sum())
    assert not np.logical_and.reduce(correct).any()
   control['always_no']=int((mask[:,0].sum()*2+mask[:,1].sum()))
   out[r][universe]=dict(copy_opening=control,origins=int(mask.sum()),families=int(mask.any(1).sum()),by_truth=mask.sum(0).tolist(),
     advice=raw,false_minus_neutral_gap=contrast(diff['F']-diff['N']))
 return out
if __name__=='__main__':
 p=root/'computed/common.json'
 p.write_text(json.dumps(summary(),sort_keys=True,indent=2,allow_nan=False)+'\n')

