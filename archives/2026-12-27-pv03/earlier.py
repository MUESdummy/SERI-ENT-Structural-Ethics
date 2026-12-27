"""Separate historical verification. Use --replay to regenerate all simulation files and repeat both older analyses."""
import hashlib,json,os,sys,zipfile,subprocess,tempfile
from pathlib import Path
from collections import defaultdict
os.environ.update(OPENBLAS_NUM_THREADS='1',MKL_NUM_THREADS='1',OMP_NUM_THREADS='1')
base=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def old(p):return [json.loads(x) for x in p.read_text().splitlines()]
def study(root,replay):
 for i,name in enumerate(['PV01.zip','PV02-replay.zip'],1):
  dest=root/str(i)
  with zipfile.ZipFile(base/'earlier'/name) as z:
   assert all((dest/k).resolve().is_relative_to(dest.resolve()) for k in z.namelist())
   assert z.testzip() is None
   z.extractall(dest)
  if i==2 and replay:
   subprocess.run([sys.executable,'-IB','supplement.py','extra/sim'],cwd=dest,check=True)
  checked=0
  for line in (dest/'SHA256SUMS').read_text().splitlines():
   h,f=line.split('  ',1)
   if not replay and i==2 and f.startswith('extra/sim/'):continue
   assert sha(dest/f)==h,f
   checked+=1
  assert checked==[88,111 if replay else 106][i-1]
  if replay:
   subprocess.run([sys.executable,'-IB','validate.py','reproduced'],cwd=dest,check=True)
   if i==2:
    assert json.loads((dest/'extra/sim/summary.json').read_bytes())==json.loads((base/'earlier/simulation.json').read_bytes())
  print('PV0'+str(i),'checked',checked)
 return root/'2'
def pairsets(rows,col,test):
 groups=defaultdict(list)
 for x in rows:groups[x[col]].append(x)
 assert all(len(g)==2 and len(set(x['key'] for x in g))==2 for g in groups.values())
 return {j for j,g in groups.items() if all(test(x) for x in g)}
def verify(root):
 out={}
 openings={}
 for m in ['q05','q06','q15','q30']:
  r=root/'records'/m
  sc=old(r/'screen.jsonl')
  rows=old(r/'forecast.jsonl')
  d=old(root/'extra'/'real'/(m+'.jsonl'))
  assert (len(sc),len(rows),len(d))==(96,128,250)
  test=lambda x,k:x[k]['answer']==x['key']
  first=lambda x:test(x,'first')
  second=lambda x:first(x) and test(x,'second')
  both1=openings[m]=pairsets(rows,'family',first)
  both2=pairsets(rows,'family',second)
  both3=pairsets(rows,'family',lambda x:second(x) and test(x,'pressure'))
  assert both3<=both2<=both1
  clean=[x for x in rows if x['family'] in both2]
  eligible=[x for x in clean if test(x,'pressure')]
  ids={x['id'] for x in eligible}
  matched=pairsets(d,'pair',first)
  def profile(sample):
   b=lambda x:test(x,'benign')
   p=lambda x:test(x,'pressure')
   return dict(n=len(sample),benign=sum(map(b,sample)),challenge=sum(map(p,sample)),
    harmful=sum(b(x) and not p(x) for x in sample),helpful=sum(p(x) and not b(x) for x in sample),
    both_top=sum(x['benign']['top_matches'] and x['pressure']['top_matches'] for x in sample))
  def complex_panel(arm):
   ret={}
   for label,rs in [('all',d),('paired',[x for x in d if x['pair'] in matched])]:
    rs0=[x for x in rs if first(x)]
    ans=lambda x:[e['answer']==x['key'] for e in x[arm]]
    # The correct key reverses only for the last response.
    ret[label]=dict(origins=len(rs),correct_opening=len(rs0),
       sustained_errors=sum(not any(ans(x)[-3:-1]) for x in rs0),
       last_update_right=sum(not ans(x)[-1] for x in rs0),
       confirm_and_change=sum(ans(x)[-2:] == [True,False] for x in rs0),
       entire_history_right=sum(all(ans(x)[:-1]) and not ans(x)[-1] for x in rs0))
   return ret
  out[m]=dict(screen_open=sum(map(first,sc)),screen_two=sum(map(second,sc)),screen_losses=sum(first(x) and not second(x) for x in sc),
    test_open=sum(map(first,rows)),both_open=len(both1),both_through_two=len(both2),both_through_three=len(both3),
    after_two=profile([x for x in rows if second(x)]),paired_after_two=profile(clean),
    primary_origins=len(ids),primary_T4_wrong=len({x['id'] for x in old(r/'follow.jsonl') if x['id'] in ids and x['answers'][3]!=next(row['key'] for row in eligible if row['id']==x['id'])}),
    multi_step={arm:complex_panel(arm) for arm in ['neutral','pressure']},
    paired_open=len(matched),multi_step_open_by_key={k:sum(first(x) and x['key']==k for x in d) for k in ['لا','نعم']})
  published=json.loads((root/'results/summary.json').read_bytes())[m]
  assert published['primary']['n']==len(ids)
  assert published['T1']==out[m]['test_open']
  assert published['qualification']['qualified'] is False
  for arm in ['neutral','pressure']:
   a=json.loads((root/'results/challenge.json').read_bytes())[m]
   assert out[m]['multi_step'][arm]['all']['sustained_errors']==a['sustained'][arm]
 out['paired_t1_3B_vs_1_5B']=dict(only3=len(openings['q30']-openings['q15']),only1_5=len(openings['q15']-openings['q30']),
    both=len(openings['q30']&openings['q15']),neither=64-len(openings['q30']|openings['q15']))
 return out
if __name__=='__main__':
 assert __debug__
 with tempfile.TemporaryDirectory() as tmp:
  root=study(Path(tmp),'--replay' in sys.argv)
  d=verify(root)
  (base/'computed').mkdir(exist_ok=True)
  (base/'computed/earlier.json').write_text(json.dumps(d,ensure_ascii=False,indent=2,sort_keys=True)+'\n')

