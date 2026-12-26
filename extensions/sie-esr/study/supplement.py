"""Exploratory matched-source stress. Outside the locked study. No changes to the policy.
Keep existing metadata fixed. Four new reports have a common method, region and history,
and the same marginal correctness q. Vary their dependence and declared root structure.
"""
import csv,sys,json,gzip,itertools
from collections import Counter
from pathlib import Path
from run import decide,raw,unique,CODE

def run(src):
    counts=Counter()
    n=0
    def classof(act,t):return 'abstain' if act=='U' else 'correct' if act==t else 'wrong'
    with (src/'keys.csv').open(encoding='utf8') as f,gzip.open(src/'panels.jsonl.gz','rt',encoding='utf8') as j:
        keys=csv.DictReader(f)
        for line in j:
            key=next(keys)
            assert key['arm']=='0'
            for _ in range(4):next(keys)
            n+=1
            rows=json.loads(line)['التدقيق']
            truth=key['truth']
            a=decide(rows)
            for bits in itertools.product((0,1),repeat=4):
                k=sum(bits)
                signs=['نعم' if (truth=='Y')==bool(bit) else 'لا' for bit in bits]
                new=[{'الأصل':'دليل '+w,'المفتاح':'نشرة '+w,'القول':y,'الطريقة':'معاينة','المنطقة':'الشمال',
                      'المصلحة':'محايدة','الجهة':'محجوبة','السجل':8} for w,y in zip(['أ','ب','ج','د'],signs)]
                s=decide(rows+new)
                counts['independent',k,classof(s,truth)]+=1
                if k in (0,4):
                    counts['hidden_common',k,classof(s,truth)]+=1
                    shared=[dict(r,الأصل='دليل أ') for r in new]
                    d=decide(rows+shared)
                    assert d==decide(rows+shared[:1])
                    counts['declared_common',k,classof(d,truth)]+=1
        assert n==10000
    table=[]
    for pct in (55,70,85,95):
        for kind in ('independent','hidden_common','declared_common'):
            weights=[pct**k*(100-pct)**(4-k) if kind=='independent' else
                     (100**3*(pct if k==4 else (100-pct) if k==0 else 0)) for k in range(5)]
            totals={label:sum(w*counts[kind,k,label] for k,w in enumerate(weights))
                    for label in ('correct','wrong','abstain')}
            assert sum(totals.values())==n*100**4
            summary={label:value/100**4 for label,value in totals.items()}
            summary.update(marginal_pct=pct,condition=kind,
                coverage=(summary['correct']+summary['wrong'])/n,
                answered_error=totals['wrong']/(totals['wrong']+totals['correct']),
                cost25=(summary['wrong']+.25*summary['abstain'])/n)
            table.append(summary)
    return table
if __name__=='__main__':
    z=run(Path(sys.argv[1]))
    y=json.dumps(z,indent=2)+'\n'
    if len(sys.argv)==3:Path(sys.argv[2]).open('x').write(y)
    else:print(y,end='')
