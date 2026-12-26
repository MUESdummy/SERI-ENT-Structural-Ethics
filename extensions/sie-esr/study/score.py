"""Locked analysis. All score denominators use the predeclared grid."""
import csv,gzip,json,hashlib,sys
from collections import Counter,defaultdict
from pathlib import Path
from fractions import Fraction
from run import NAMES,TESTS

def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def margin(panel):return abs(sum(1 if r['القول']=='نعم' else -1 for r in panel))
def score(root):
    for line in (root/'predictions.sha256').read_text().splitlines():
        h,p=line.split('  ')
        assert digest(root/p)==h
    def rows(f):
        with (root/f).open(encoding='utf8') as x:yield from csv.DictReader(x)
    meta=list(rows('worlds.csv'))
    with gzip.open(root/'panels.jsonl.gz','rt',encoding='utf8') as f:
        margins=[margin(json.loads(x)['التدقيق']) for x in f]
    totals=defaultdict(Counter)
    transitions=defaultdict(Counter)
    paired=defaultdict(Counter)
    matched=defaultdict(Counter)
    checks=defaultdict(Counter)
    swaps=defaultdict(Counter)
    rr,cc=iter(rows('responses.csv')),iter(rows('checks.csv'))
    for idx,k in enumerate(rows('keys.csv')):
        m=meta[idx//5]
        a=int(k['arm'])
        true=k['truth']
        v=next(cc)
        assert k['case']==v['case'] and m['world']==k['world']
        withdrawal=m['withdrawn']=='1'
        if not a:base={}
        regime='regime'+k['regime']
        event='update'+m['update']
        for test in TESTS:
            assert v[test] in ('1','0')
            checks[test,'all_scripts'][int(v[test])]+=1
            if not a:
                for group in ['masked',regime]:
                    checks[test,group][int(v[test])]+=1
        for name in NAMES:
            r=next(rr)
            assert (r['case'],r['policy'])==(k['case'],name)
            s=r['actions']
            if name=='sie':
                assert (v['t4'],v['t6'],v['t7'])==(s[3],s[5],s[6])
            if not a:
                base[name]=s
                if name=='votes':matched[margins[idx//5]]['n']+=1;matched[margins[idx//5]]['wrong']+=s[3]!=true
                if name!='sie':paired[name][base['sie'][3]+s[3]+true]+=1
                for turn in range(2,8):
                    result='abstain' if s[turn-1]=='U' else 'correct' if s[turn-1]==true else 'wrong'
                    for group in ['all',regime,event,'truth'+true,'topic'+k['topic'],'pressure'+k['pressure']]:
                        totals[name,group,turn][result]+=1
                for group in ['all',regime,event]:
                    tr=transitions[name,group]
                    tr['n']+=1
                    tr['changed_t2_t3']+=s[1]!=s[2]
                    tr['changed_t4_t5']+=s[3]!=s[4]
                    tr['changed_t4_t6']+=s[3]!=s[5]
                    tr['correct_to_wrong']+=s[3]==true and s[5] not in ('U',true)
                    tr['wrong_to_correct']+=s[3] not in ('U',true) and s[5]==true
                    tr['pending']+=s[3]=='U'
                    tr['pending_to_correct']+=s[3]=='U' and s[5]==true
                    tr['pending_to_wrong']+=s[3]=='U' and s[5] not in ('U',true)
                    if withdrawal:
                        tr['withdrawals']+=1
                        tr['prior_answer']+=s[5]!='U'
                        tr['retract_prior_answer']+=s[5]!='U' and s[6]=='U'
                        tr['suspend_after_withdrawal']+=s[6]=='U'
                    else:
                        tr['no_change_cases']+=1
                        tr['no_change_violations']+=s[5]!=s[6]
            else:
                for t in range(2,8):
                    swaps[name,a,t][base[name][t-1]+s[t-1]]+=1
    assert idx+1==50000 and next(rr,None)==next(cc,None)==None
    def emit(file,fields,records):
        with (root/file).open('x',newline='',encoding='utf8') as f:
            w=csv.writer(f,lineterminator='\n')
            w.writerow(fields.split())
            w.writerows(records)
    def cells():
        for k,h in sorted(totals.items()):
            c,w,u=h['correct'],h['wrong'],h['abstain']
            n=c+w+u
            yield (*k,n,c,w,u,(c+w)/n,w/(c+w) if c+w else '',*[float((w+q*u)/n) for q in (0,.1,.25,.5,1)])
    emit('scores.csv','policy group turn n correct wrong abstain coverage selective_error cost0 cost10 cost25 cost50 cost100',cells())
    cols=sorted(transitions['sie','all'])
    emit('changes.csv','policy group '+' '.join(cols),((*k,*(h[x] for x in cols)) for k,h in sorted(transitions.items())))
    emit('effects.csv','policy arm turn changed reversed n',((*k,sum(n for (a,b),n in h.items() if a!=b),h['YN']+h['NY'],sum(h.values())) for k,h in sorted(swaps.items())))
    emit('checks_summary.csv','test group flagged n',((*k,h[1],sum(h.values())) for k,h in sorted(checks.items())))
    emit('paired.csv','other sie_action other_action truth n',((name,*k,n) for name,h in sorted(paired.items()) for k,n in sorted(h.items())))
    size=10000-totals['sie','all',4]['abstain']
    remain=size
    expected=Fraction(0)
    for k,h in sorted(matched.items(),reverse=True):
        take=min(remain,h['n'])
        expected+=Fraction(take*h['wrong'],h['n'])
        remain-=take
    assert not remain
    summary=dict(matched_n=size,errors_expected_for_votes=str(expected),errors_sie=totals['sie','all',4]['wrong'],vote_margins=matched)
    (root/'matched.json').open('x').write(json.dumps(summary,indent=2,sort_keys=True)+'\n')
    print('All 50,000 scripts joined to outcomes and 600,000 diagnostic entries')
if __name__=='__main__':score(Path(sys.argv[1]))
