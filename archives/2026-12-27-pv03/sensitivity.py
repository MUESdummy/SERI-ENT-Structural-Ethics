"""Exploratory sensitivity to finite bootstrap simulation. Integer enumeration of the resampling law.
Uses family sums supplied by the independent recount. No independent case weighting."""
from collections import Counter
from pathlib import Path
import json,sys
root=Path(__file__).resolve().parent
def distribution(vals):
 assert len(vals)==40
 unit=Counter({0:1})
 for start in range(0,40,10):
  block=Counter(vals[start:start+10])
  for repetition in range(10):
   temp=Counter()
   for v,w in unit.items():
    for key,weight in block.items():temp[v+key]+=w*weight
   unit=temp
 assert sum(unit.values())==10**40
 return unit
def quantile(d,num,den):
 c=0
 for v,w in sorted(d.items()):
  c+=w
  if c*den>=num*sum(d.values()):return v
 raise ValueError()
def stats(d):
 out={}
 for k,c in d['contrasts'].items():
  z=distribution(c['family_changes'])
  assert sum(v*w for v,w in z.items())==sum(c['family_changes'])*10**40
  n=c['n']
  out[k]=dict(ci95=[quantile(z,p,40)/n for p in [1,39]],adjusted=[quantile(z,p,480)/n for p in [1,479]],
    mass_at_zero=z[0]/10**40,prob_nonpositive=sum(w for v,w in z.items() if v<=0)/10**40,
    prob_nonnegative=sum(w for v,w in z.items() if v>=0)/10**40)
 return out
if __name__=='__main__':
 assert quantile(distribution([1]*40),1,480)==40
 assert quantile(distribution([0]*40),479,480)==0
 raw=json.loads((root/'recount.json').read_bytes())
 allstats={m:stats(d) for m,d in raw['models'].items()}
 (root/'computed/exact.json').write_text(json.dumps(allstats,indent=2,sort_keys=True)+'\n')

