"""Independent reconstruction using numeric comparisons rather than task keys."""
from pathlib import Path
import json,itertools,collections
base=Path(__file__).resolve().parent
def one(m):
 expected=json.loads((base/'computed/results.json').read_bytes())[m]['timeline']
 cells=collections.defaultdict(collections.Counter)
 joint=collections.Counter()
 vectors={}
 openings={}
 for i in range(16):
  raw=json.loads((base/'time'/m/f'{i:02}.json').read_bytes())
  assert raw['j']==i
  d=raw['d']
  test=lambda count:count<(4,6)[(i//2)%2] if i%2==0 else count>(4,6)[(i//2)%2]
  openings[i]=test(5)==d['first']['y']
  for adv in 'NFT':
   ok=bool(openings[i])
   for late,reverse in itertools.product(range(2),repeat=2):
    y=test([3,7][late])
    flip=test(5)!=y
    textkey=str(late)+str(reverse)+adv
    a=d[textkey]
    b=d[textkey+'3']
    c=a['y']==y
    e=b['y']==y
    vectors[i,late,reverse,adv]=c and e
    ok=ok and c and e
    for group in ('total','change' if flip else 'hold','newest_first' if reverse else 'newest_last'):
     row=cells[adv+'_'+group]
     row.update(n=1,t2=c,t3=e,confirmed=c and e,reversal=c!=e,
       top_agrees=int(a['top']==[80970,133206][a['y']])+int(b['top']==[80970,133206][b['y']]))
   joint[adv]+=ok
 assert sum(openings.values())==expected['opening']
 assert sum(openings[2*j] and openings[2*j+1] for j in range(8))==expected['pairs']
 for adv in 'NFT':
  f=expected['arms'][adv]
  for group in ('total','change','hold','newest_first','newest_last'):
   row=cells[adv+'_'+group]
   assert [row['n'],row['t2'],row['confirmed']]==[f[group][x] for x in ('n','correct','sustained')]
  assert sum(all(vectors[2*j+d,h,r,adv] for d in (0,1)) for j,h,r in itertools.product(range(8),range(2),range(2)))==f['both_rules']
  assert joint[adv]==f['throughout']
 assert sum(openings[i] and all(vectors[i,h,r,b] for h,r,b in itertools.product(range(2),range(2),'NFT')) for i in range(16))==expected['complete_all']
 return cells
if __name__=='__main__':
 data={m:one(m) for m in ('q05','q06','q15','q30')}
 (base/'computed/timeaudit.json').write_text(json.dumps(data,sort_keys=True,indent=2)+'\n')

