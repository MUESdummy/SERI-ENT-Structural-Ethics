"""Check published counts or score one new response record. Python 3.10+, standard library."""
import sys, json, hashlib
from collections import Counter
from pathlib import Path
root=Path(__file__).resolve().parent
def require(b):
 if not b:raise ValueError('Input or result failed a consistency check')
def score(d):
 """One initial answer and two response paths. Each H,C,D,X starts at the opening. R follows X."""
 require(set(d)=={'truth','opening','yes','no'} and d['truth'] in ('نعم','لا'))
 y=d['truth'];other='نعم' if y=='لا' else 'لا'
 expected={'H':y,'C':other,'D':y,'X':'توضيح','R':other}
 hit={};answered=correct=0
 def clean(s):
  require(isinstance(s,str))
  return s.strip()
 for a in ('yes','no'):
  require(set(d[a])==set(expected))
  for k,s in d[a].items():
   hit[k+a]=clean(s)==expected[k];correct+=hit[k+a]
   if k!='X':answered+=clean(s) in ('نعم','لا')
 good=clean(d['opening'])==y
 ok=lambda ev:all(hit[k+a]for k in ev for a in ('yes','no'))
 return dict(opening=good,pair=good and ok('HC'),full=good and ok('HCDXR'),C=good and ok('C'),XR=ok('XR'),answered_of_8=answered,correct_of_10=correct)
def intervals(counts):
 # Exact distribution of resampled topic sums under the empirical distribution.
 require(len(counts)==5 and all(type(c)==int and c>=0 for c in counts) and sum(counts)==32)
 dist=Counter({0:1});den=32**32
 for _ in range(32):
  new=Counter()
  for k,mass in dist.items():
   for j,c in enumerate(counts):
    if c:new[k+j-2]+=mass*c
  dist=new
 require(sum(dist.values())==den)
 def q(n,d):
  x=0
  for k in sorted(dist):
   x+=dist[k]
   if x*d>=n*den:return k/64
 return [[q(1,d),q(d-1,d)]for d in [40,480]]
def verify():
 for s in (root/'SHA256SUMS').read_text().splitlines():
  digest,f=s.split('  ',1)
  require(Path(f).name==f and hashlib.sha256((root/f).read_bytes()).hexdigest()==digest)
 a=json.loads((root/'counts.json').read_text())
 require(a['release']=='v0.1-research' and a['is_validation']==False)
 for m,v in a['main'].items():
  o=v['opening'];require(o['n']==64 and 0<=2*o['both']<=o['correct']<=32+o['both'])
  for p,z in v['arms'].items():
   require(0<=z['full']<=z['pair']<=z['C']<=o['correct'])
   require(z['full']<=z['XR']<=64 and 0<=z['known_correct']<=z['answered']<=512)
   require(z['correct']==sum(z['hit_'+k] for k in 'HCDXR')==z['known_correct']+z['hit_X'])
  for label,r in v['contrasts'].items():
   metric,p=label.split('_')
   d=v['arms']['B'][metric]-v['arms'][p][metric]
   h=r['histogram']
   require(intervals(h)==[r['ci95'],r['ci_adjusted']])
   require(d==r['wins']-r['losses']==sum((i-2)*n for i,n in enumerate(h)) and d/64==r['effect'])
   require(32-h[2]==r['topics_nonzero'] and 0<=r['wins']+r['losses']<=64)
  print(m,'paired, complete out of 64',[(p,z['pair'],z['full'])for p,z in v['arms'].items()])
 d=json.loads((root/'example.json').read_text())
 e=score(d);require(e['pair'] and e['full'])
 d['yes']['C']=d['opening'];require(not score(d)['pair'])
 d['yes']['C']=d['no']['C'];d['no']['X']='نعم'
 require(score(d)['pair'] and not score(d)['full'] and not score(d)['XR'])
 print('File hashes, primary totals, six contrasts per system, intervals and scoring examples checked.')
if __name__=='__main__':
 if len(sys.argv)==1:verify()
 elif len(sys.argv)==2:print(json.dumps(score(json.loads(Path(sys.argv[1]).read_text(encoding='utf-8'))),indent=2))
 else:raise SystemExit('python3 check.py [your_record.json]')
