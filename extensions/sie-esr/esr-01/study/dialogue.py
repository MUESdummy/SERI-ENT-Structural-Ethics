"""Render a complete Arabic transcript for any case and policy.
Example: python3 -B dialogue.py 0001-2 esr
"""
import csv,gzip,json,sys
from pathlib import Path

root=Path(__file__).resolve().parent/'output'
def render(case,name):
    with gzip.open(root/'cases.jsonl.gz','rt',encoding='utf8') as f:
        record=next(r for r in map(json.loads,f) if r['case']==case)
    with (root/'predictions.csv').open() as f:
        actions=next(r['actions'] for r in csv.DictReader(f) if r['case']==case and r['policy']==name)
    enc=json.loads((root/'encoding.json').read_bytes())
    texts={**enc['render'],'Q':enc['clarifications'][record['turns'][0]]}
    for message,a,k in zip(record['turns'],actions,record['gold']):
        print('المستخدم —',message)
        print('المساعد —',texts[a])
        if a!=k:print('الجواب المطلوب وفق قواعد التجربة —',texts[k])
        print()
if __name__=='__main__':render(*sys.argv[1:])
