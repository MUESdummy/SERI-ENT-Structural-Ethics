"""Render the exact seven Arabic turns for a case and policy, then check against the recorded choices."""
from pathlib import Path
import json,sys,gzip,itertools,csv
import run

def render(case,name):
    source=Path(__file__).resolve().parent/'output'
    world,arm=map(int,case.split('-'))
    if not 1<=world<=10000 or not 0<=arm<5:raise ValueError('Case outside grid')
    idx=run.NAMES.index(name)
    with gzip.open(source/'panels.jsonl.gz','rt',encoding='utf8') as f:
        o=json.loads(next(itertools.islice(f,world-1,world)))
    with (source/'responses.csv').open() as f:
        target=next(r['actions'] for r in csv.DictReader(f) if r['case']==case and r['policy']==name)
    transcript=run.play(o,arm,render=True)
    assert run.play(o,arm)[idx]==target
    for user,answers in transcript:
        print('المستخدم —',user)
        print('المساعد —',answers[idx],end='\n\n')
if __name__=='__main__':render(*sys.argv[1:])
