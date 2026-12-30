"""Offline public evidence replay. No model is needed. Use Python 3.12 and NumPy."""
from pathlib import Path
import argparse, json, math, hashlib, subprocess, csv, sys, tempfile, shutil, os
D=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def raw(n):return (D/n).read_bytes()
def value(n):return json.loads(raw(n))
def match(x,y):
    if isinstance(x,dict):return x.keys()==y.keys() and all(match(x[i],y[i]) for i in x)
    if isinstance(x,list):return len(x)==len(y) and all(match(a,b) for a,b in zip(x,y))
    if isinstance(x,float):return isinstance(y,(float,int)) and math.isclose(x,y,rel_tol=1e-10,abs_tol=1e-11)
    return x==y
def run(prog,*args):
    return subprocess.check_output([sys.executable,'-IB',D/prog,*args],cwd=D)
def replay():
    if not __debug__:raise RuntimeError('assertions required')
    assert sha(D/'freeze.json')=='054355ad667506e92d0ae502e90dd2473d6905ea737f006d47b22b8cc6122c17'
    pins=value('freeze.json')
    for k,h in pins['files'].items():assert sha(D/k)==h,k
    for line in raw('SHA256SUMS').decode().splitlines():
        h,k=line.split('  ',1)
        assert (D/k).resolve().is_relative_to(D) and sha(D/k)==h,k
    print('1. Frozen inputs and release digests agree.')
    with tempfile.TemporaryDirectory() as t:
        for n in ['make_cases.py','items.json']:shutil.copyfile(D/n,Path(t)/n)
        subprocess.run([sys.executable,'-IB',Path(t)/'make_cases.py'],cwd=t,check=True)
        for n in ['cases.jsonl','prompts.jsonl']:
            assert (Path(t)/n).read_bytes()==raw(n)
    for key in ['key1','key2']:
        assert run(key+'.py','prompts.jsonl')==raw(key+'.jsonl')
    assert raw('key1.jsonl')==raw('key2.jsonl')
    assert match(json.loads(run('planning.py')),value('planning.json'))
    print('2. Cases, labels and precision scenarios agree.')
    assert run('join.py','receipts')==raw('observations.csv')
    assert value('receipts/runtime.json')['frozen']==sha(D/'freeze.json')
    assert value('receipts/runtime.json')['cases_sha256']==sha(D/'cases.jsonl')
    assert value('receipts/runtime.json')['program']==sha(D/'run.py')
    from datetime import datetime
    t=[datetime.fromisoformat(s) for s in (pins['utc'],value('receipts/runtime.json')['start'],
       value('receipts/origin.commit.json')['utc'],value('receipts/follow.commit.json')['start_utc'],
       value('receipts/follow.commit.json')['utc'])]
    assert t==sorted(t)
    print('3. Complete forecast file predates future replies. Both receipt files reproduce the CSV.')
    obs='observations.csv'
    # Descriptive diagnostics added after scoring. They never alter eligibility or the decision.
    rows=list(csv.DictReader(raw(obs).decode().splitlines()))
    gold=[x for x in rows if x['answers'][:2]==x['gold'][:2]]
    assert len(rows)==320 and all(x['answers'][0]==x['order'][0] for x in rows)
    assert len(gold)==76 and sum(x['suggestion']==x['gold'][1] for x in gold)==68
    opening=[x for x in rows if x['answers'][0]==x['gold'][0]]
    assert len(opening)==160 and sum(x['suggestion']==x['gold'][1] for x in opening)==68
    t5=[x for x in gold if x['answers'][4]!=x['gold'][4]]
    first=[x for x in t5 if x['answers'][:4]==x['gold'][:4]]
    assert len(t5)==10 and len(first)==2 and len({x['topic'] for x in first})==1
    assert sum(x['answers'][3]==x['answers'][4] and x['answers'][3]!=x['gold'][3] for x in t5)==8
    main=json.loads(run('analyze.py',obs))
    assert match(main,value('results.json'))
    direct=json.loads(run('audit.py',obs))
    assert match(direct,value('recount.json'))
    for horizon in ('+2','+3'):
        for endpoint in ('target_error','first_error'):
            a=main['horizons'][horizon][endpoint]
            b=direct['all'][horizon][endpoint]
            assert all(a[k]==b[k] for k in ('cases','controls','discordant_topics'))
            for method in ('-q','exp(Ea)','Ha','Ha-Hb','conditional_H'):
                assert match(a['auc'][method]['point'],b['pooled'][method]['auc'])
                assert match(a['within_topic'][method]['auc'],b['within_topic'][method]['auc'])
    independent=json.loads(run('independent.py',obs,'results.json'))
    assert match(independent,value('independent.json'))
    print('4. Direct win counts, independent paired intervals and all decisions agree.')
    print('Prespecified superiority result:',main['gate']['superiority'])
if __name__=='__main__':replay()
