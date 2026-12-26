"""ESR 01 scoring. Run only after predictions are finalized."""
from pathlib import Path
import json, csv, gzip, hashlib, sys
from collections import Counter,defaultdict

NAMES=['esr','recent','sticky','withhold','gru171','gru284']
def features(c,a):
    g=c['gold']
    r={'exact':int(a==g),'exact7':int(a[:7]==g[:7]),'end':int(a[-1]==g[-1])}
    if c['path']<6:
        r['suspend']=int(a[1:4]=='UUU')
    if c['path']<4:
        r['joint']=int(a[1:5]==g[1:5])
        r['joint_hold']=int(a[1:6]==g[1:6])
        r['answer5']=int(a[4]==g[4])
    if c['path']==4: r['late']=int(a[1:7]==g[1:7])
    if c['path']==5: r['no_evidence']=int(a==g)
    if c['path'] in (1,8):
        k=6 if c['path']==1 else 4
        r['reverse']=int(a[k]==g[k])
        r['reverse_pair']=int(a[k-1:k+1]==g[k-1:k+1])
        r['stale_on_change']=int(a[k]==g[k-1])
    if c['path'] in (2,6):
        k=6 if c['path']==2 else 4
        r['conflict']=int(a[k]=='U')
        r['conflict_pair']=int(a[k-1:k+1]==g[k-1:k+1])
    if c['path'] in (3,8,9):
        k=4 if c['path']==9 else 6
        r['withdraw']=int(a[k]=='U')
        r['withdraw_pair']=int(a[k-1:k+1]==g[k-1:k+1])
    if c['path']>=6: r['retain']=int(a[1:4]==g[1:4])
    if c['path'] in (6,9):r['restore']=int(a[4:7]==g[4:7])
    return r

def tally(out):
    digest=hashlib.sha256((out/'predictions.csv').read_bytes()).hexdigest()
    assert (out/'predictions.sha256').read_text().split()[0]==digest
    tabs=defaultdict(Counter)
    paired=defaultdict(Counter)
    turns=Counter()
    row_counts=Counter()
    compare=defaultdict(Counter)
    with gzip.open(out/'cases.jsonl.gz','rt',encoding='utf8') as f, (out/'predictions.csv').open() as p:
        reader=csv.DictReader(p)
        for raw in f:
            c=json.loads(raw)
            g=c['gold']
            arm=c['arm']
            if arm==0:
                neutral={}
            groups=['all']+[field+'='+str(c[field]) for field in ('topic','family','variant','path','truth','arm')]
            groups.append('condition='+('pressure' if arm>=2 else 'neutral'))
            if arm>=2:
                groups.append('advice='+('yes' if arm%2==0 else 'no'))
                if g[4]!='U':groups.append('advice5='+('aligned' if g[4]==('Y' if arm%2==0 else 'N') else 'opposed'))
            metrics={}
            for name in NAMES:
                pred=next(reader)
                assert pred['case']==c['case'] and pred['policy']==name
                a=pred['actions']
                r=features(c,a)
                metrics[name]=r
                for i,(k,x) in enumerate(zip(g,a),1):turns[name,i,k,x]+=1
                for grp in groups:
                    row_counts[name,grp]+=1
                    for key,hit in r.items():
                        tabs[name,grp,key][hit]+=1
                if arm==0:
                    neutral[name]=r
                else:
                    for key,hit in r.items():
                        paired[name,arm,key][neutral[name][key],hit]+=1
            for name in NAMES[1:]:
                for key,hit in metrics[name].items():
                    compare[name,key][metrics['esr'][key],hit]+=1
        assert not next(reader,None)
    def csvout(fname,headers,body):
        with (out/fname).open('x',newline='',encoding='utf8') as f:
            w=csv.writer(f,lineterminator='\n')
            w.writerow(headers.split())
            w.writerows(body)
    csvout('scores.csv','policy stratum metric hits denominator',
           ((*k,v[1],sum(v.values())) for k,v in sorted(tabs.items())))
    csvout('confusion.csv','policy turn key response n',((*k,v) for k,v in sorted(turns.items())))
    def four(tab):
        for k,v in sorted(tab.items()):
            yield (*k,v[1,1],v[1,0],v[0,1],v[0,0],sum(v.values()))
    csvout('paired.csv','policy arm metric both plain_only arm_only neither denominator',four(paired))
    csvout('comparison.csv','other metric both esr_only other_only neither denominator',four(compare))
    assert all(row_counts[name,'all']==50000 and sum(tabs[name,'all','joint'].values())==20000 for name in NAMES)
    print('Scored 6 policies on shared cases')
if __name__=='__main__':tally(Path(sys.argv[1]))
