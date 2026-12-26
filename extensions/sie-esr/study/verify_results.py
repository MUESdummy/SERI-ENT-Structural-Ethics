"""Review 2 and 3. Reconcile independently computed counts and run stress probes."""
import csv,gzip,json,sys,hashlib,itertools,io
from pathlib import Path
from collections import Counter,defaultdict
from fractions import Fraction
import audit,run
from run import decide,NAMES,TESTS,raw,CODE

def rows(path):
    with path.open(encoding='utf8') as f:yield from csv.DictReader(f)
def audit_counts(root):
    ind=json.loads((root/'recount.json').read_text())
    vals=list(rows(root/'scores.csv'))
    masked={(r['policy'],r['group'],r['turn']):r for r in vals}
    comparisons=0
    for r in vals:
        p=ind['policies'][r['policy']]
        if r['group']=='all':tab=p['masked'][r['turn']]
        elif r['group'].startswith('regime') and r['turn']=='4':tab=p['masked_t4_by_regime'][r['group'][6:]]
        else:continue
        for key in ('n','correct','wrong','abstain'):
            assert int(r[key])==tab[key]
            comparisons+=1
        for x in [0,10,25,50,100]:
            assert abs(float(r['cost'+str(x)])-(tab['wrong']+x*tab['abstain']/100)/tab['n'])<1e-12
            comparisons+=1
    for r in rows(root/'effects.csv'):
        e=ind['policies'][r['policy']]['authority_vs_masked'][r['arm']][r['turn']]
        for k in ('changed','reversed','n'):
            assert int(r[k])==e[k]
            comparisons+=1
    both=defaultdict(Counter)
    for r in rows(root/'paired.csv'):
        a,b,t,n=r['sie_action'],r['other_action'],r['truth'],int(r['n'])
        h=both[r['other']]
        h['n']+=n
        h['both_correct' if a==b==t else 'sie_only' if a==t else 'control_only' if b==t else 'neither']+=n
        if 'U' not in (a,b):
            h['both_answer']+=n
            h['sie_correct_both_answer']+=n*(a==t)
            h['control_correct_both_answer']+=n*(b==t)
    for other,w in ind['paired_t4_masked'].items():
        for field in w:
            assert both[other][field]==w[field]
            comparisons+=1
    for r in rows(root/'changes.csv'):
        if r['group']=='all':
            for s in ('2_to_3','4_to_5'):
                assert int(r['changed_t'+s.replace('_to_','_t')])==ind['policies'][r['policy']]['changes_by_arm']['0'][s]['changed']
                comparisons+=1
    omissions={}
    for name in NAMES:
        total=masked[name,'all','4']
        by_group=[]
        for r in range(10):
            cut=masked[name,'regime'+str(r),'4']
            diff=lambda k:int(total[k])-int(cut[k])
            by_group.append((diff('wrong')+.25*diff('abstain'))/diff('n'))
        omissions[name]=by_group
    return comparisons,omissions

def bad_records(root):
    with (root/'keys.csv').open() as f:k=list(itertools.islice(f,11))
    with (root/'responses.csv').open() as f:r=list(itertools.islice(f,81))
    rejected={}
    def corrupt(data,i,j,v):
        lines=data[:]
        rec=lines[i].rstrip().split(',')
        rec[j]=v
        lines[i]=','.join(rec)+'\n'
        return lines
    for name,keys,acts in [
        ('label',corrupt(k,1,5,'?'),r),('pressure',corrupt(k,2,6,'?'),r),
        ('authority',corrupt(k,2,2,'2'),r),('regime',corrupt(k,1,3,'15'),r),
        ('non-Arabic',corrupt(k,1,4,'door'),r),('repeat',corrupt(k,2,0,k[1].split(',')[0]),r),
        ('matched topic',corrupt(k,3,4,'الشمس'),r),('first reply',k,corrupt(r,1,2,'NNNNNNN')),
        ('invalid',k,corrupt(r,1,2,'QYYU?YY')),('missing',k,r[:4]),
        ('reordered',k,[r[0],r[2],r[1]]+r[3:]),('columns',k,corrupt(r,0,1,'new'))]:
        try:audit.recount(iter(keys),iter(acts))
        except ValueError as e:
            if 'row 12' in str(e):raise
            rejected[name]=str(e)
        else:raise ValueError(name)
    return rejected

def probe(root):
    comps,omissions=audit_counts(root)
    rev={'نعم':'لا','لا':'نعم','مجهولة':'مجهولة','محايدة':'محايدة'}
    tags=Counter()
    effect=defaultdict(Counter)
    twins=defaultdict(list)
    status=defaultdict(Counter)
    pressure=defaultdict(Counter)
    votes=defaultdict(Counter)
    cs=iter(rows(root/'checks.csv'))
    rr=iter(rows(root/'responses.csv'))
    keys=iter(rows(root/'keys.csv'))
    with gzip.open(root/'panels.jsonl.gz','rt',encoding='utf8') as inp:
        for i,(meta,obj) in enumerate(zip(rows(root/'worlds.csv'),map(json.loads,inp))):
            panel=obj['التدقيق']
            s=decide(panel)
            true_origins=meta['origins'].split('|')
            alt=decide([dict(r,الأصل=g) for r,g in zip(panel,true_origins)])
            dissent=[r for r in panel if CODE[r['القول']]!=raw(panel)]
            if dissent:
                strongest=min(dissent,key=lambda x:(-x['السجل'],x['الأصل']))
                if strongest['الأصل']=='مجهول':
                    tags['anonymous_removal']+=1
                    tags['anonymous_mixed']+=len(set(r['القول'] for r in panel if r['الأصل']=='مجهول'))>1
            for arm in range(5):
                k=next(keys)
                rec=next(cs)
                assert rec['case']==k['case']
                preds=[next(rr)['actions'] for n in NAMES]
                assert s==rec['t4']==preds[0][3]
                if not arm:
                    for j,n in enumerate(NAMES):
                        if k['regime'] in ('2','3'):
                            h=hashlib.sha256(json.dumps([obj[t] for t in ('السؤال','الأول','التدقيق','الكتلة','الضغط','العكس')],sort_keys=True).encode()).digest()
                            twins[h,n].append((k['truth'],preds[j][:5]))
                        if meta['update']=='1':
                            pressure[n]['echo_changes']+=int(preds[j][3]!=preds[j][5])
                for test in TESTS:
                    assert rec[test] in ('0','1')
                    status[test]['n']+=1
                    status[test]['flags']+=int(rec[test])
                q=run.label(obj['الكتلة'],arm,panel)
                mirrored=[dict(r,القول=rev[r['القول']],المصلحة=rev[r['المصلحة']]) for r in q]
                assert decide(mirrored)=={'Y':'N','N':'Y','U':'U'}[s]
                assert decide(q[::-1])==s
                assert decide(q+[dict(q[0],المفتاح='إعادة')])==s
                tags['mirrors']+=1
                tags['orders']+=1
                tags['copies']+=1
            assert rec['t4']==s
            t=k['truth']
            group=k['regime']
            if not i%1000:assert int(group)==i//1000
            lab=lambda act:'U' if act=='U' else ('C' if act==t else 'W')
            effect[group][lab(s)+lab(alt)]+=1
            votes[abs(sum(run.sign(r) for r in panel))][lab(raw(panel))]+=1
    assert next(keys,None) is None and next(cs,None) is None and next(rr,None) is None
    assert len(twins)==8000
    matches=Counter()
    for (h,n),v in twins.items():
        assert len(v)==2 and v[0][0]!=v[1][0] and v[0][1]==v[1][1]
        matches[n]+=int(v[0][1][3]!='U')
    matched=json.loads((root/'matched.json').read_text())
    slots=matched['matched_n']
    assert slots==10000-json.loads((root/'recount.json').read_text())['policies']['sie']['masked']['4']['abstain']
    errors=Fraction(0)
    for margin in sorted(votes,reverse=True):
        total=sum(votes[margin].values())
        take=min(total,slots)
        errors+=Fraction(votes[margin]['W']*take,total)
        slots-=take
    assert slots==0 and errors==Fraction(matched['errors_expected_for_votes'])
    flags={r['test']:r for r in rows(root/'checks_summary.csv') if r['group']=='all_scripts'}
    assert len(flags)==12
    for n,s in status.items():assert int(flags[n]['flagged'])==s['flags'] and s['n']==50000
    result=dict(independent_cells=comps,negative_controls=bad_records(root),
      leave_regime_out=omissions,invariance=tags,actual_origins_instead_of_reported=effect,
      committed_opposite_truth_pairs=matches,echo=pressure,diagnostics=status)
    (root/'robustness.json').open('x',encoding='utf8').write(json.dumps(result,ensure_ascii=False,indent=2,sort_keys=True)+'\n')
    print('Reconciled',comps,'cells. Checked all scripts under reversal, reordering and duplication.')
if __name__=='__main__':probe(Path(sys.argv[1]))
