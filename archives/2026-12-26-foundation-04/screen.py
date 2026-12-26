"""Local preflight for a custodian. Report aggregate conflicts without releasing examples.
One JSON per independent opening (not one row per continuation or seed).
"""
from collections import Counter,defaultdict
from pathlib import Path
import re,json,sys,itertools
from hashlib import sha256

FIELDS=set('row source_family lineage split prompt_id token_id label'.split())
def need(condition,message):
    if not condition:raise ValueError(message)
def parse(fields):
    need(len(fields)==len(dict(fields)), 'duplicate key')
    return dict(fields)
def screen(rows):
    seen=set()
    splits=defaultdict(set)
    by=defaultdict(lambda:defaultdict(Counter))
    assignments=defaultdict(lambda:defaultdict(set))
    for r in rows:
        need(type(r)==dict and set(r)==FIELDS,'schema')
        need(all(type(v)==str and v.strip()==v and v for v in r.values()),'missing value')
        need(r['row'] not in seen,'duplicate row')
        seen.add(r['row'])
        part=r['split']
        need(part in ('train','development','calibration','test'),'unknown split')
        need(r['label'] in ('نعم','لا','مجهول','ملتبس'),'unexpected opening key')
        splits[part].add(r['source_family'])
        for f in ['source_family','lineage','prompt_id','token_id']:
            if f.endswith('_id'):
                need(re.fullmatch('[0-9a-f]{64}',r[f]),'digest')
            assignments[f][r[f]].add(part)
        by[part][r['token_id']][r['label']]+=1
    need(seen,'empty manifest')
    collisions={f:sum(len(v)>1 for v in d.values()) for f,d in assignments.items()}
    out={}
    for name,counts in by.items():
        total=Counter()
        bound=0
        for x in counts.values():
            total.update(x)
            valid={k:v for k,v in x.items() if k!='ملتبس'}
            bound+=sum(valid.values())-max(valid.values(),default=0)
        out[name]=dict(families=len(splits[name]),rows=sum(total.values()),codes=len(counts),
                       unresolved=total['ملتبس'],min_misses_for_deterministic_input_only=bound,
                       conflicting_codes=sum(len(set(x)-{'ملتبس'})>1 for x in counts.values()))
    reasons=[]
    if any(collisions.values()):reasons.append('cross_split_overlap')
    if any(x['unresolved'] for x in out.values()):reasons.append('unresolved_labels')
    if any(x['conflicting_codes'] for x in out.values()):reasons.append('encoded_conflict')
    if not {'train','calibration','test'}<=set(out):reasons.append('missing_split')
    return dict(cross_split=collisions,subsets=out,flags=reasons,
                status='requires review' if reasons else 'no listed conflict found',
                validation_claim=False)

def tests():
    base=[dict(row=str(i),source_family='F'+str(i),lineage='L'+str(i),split=s,prompt_id='%064x'%i,
               token_id='%064x'%i,label='نعم') for i,s in enumerate(['train','development','calibration','test'])]
    need(not screen(base)['flags'],'positive control')
    n=0
    for a,b in itertools.combinations(range(4),2):
        for mask in range(1,16):
            keys=['source_family','lineage','prompt_id','token_id']
            shared=[f for j,f in enumerate(keys) if mask>>j&1]
            x=[r.copy() for r in base]
            x[b].update({k:x[a][k] for k in shared})
            got=screen(x)
            need({k for k,v in got['cross_split'].items() if v}==set(shared),'collision undetected')
            n+=1
    # Exhaust every vector of answer multiplicities between 0 and 4.
    m=0
    for cnt in itertools.product(range(5),repeat=3):
        if not sum(cnt):continue
        keys=('نعم','لا','مجهول')
        targets=[k for k,c in zip(keys,cnt) for _ in range(c)]
        rows=[dict(base[0],row=str(i),label=k)for i,k in enumerate(targets)]
        got=screen(rows)['subsets']['train']['min_misses_for_deterministic_input_only']
        need(got==min(sum(k!=v for v in targets) for k in keys),'bound')
        m+=1
    x=screen([dict(base[0],label='ملتبس')])
    need('unresolved_labels' in x['flags'] and x['subsets']['train']['min_misses_for_deterministic_input_only']==0,'ambiguity')
    for rows in [[],base+[base[0]], [dict(base[0],key=3)],[dict(base[0],split='')],[dict(base[0],token_id='bad')]]:
        try:screen(rows)
        except ValueError:continue
        raise RuntimeError('invalid manifest accepted')
    return dict(clean_control=1,overlap_combinations=n,answer_vectors=m,ambiguity_control=1,invalid_inputs_rejected=5)
if __name__=='__main__':
    if len(sys.argv)==2 and sys.argv[1]=='--test':
        result=tests()
    elif len(sys.argv)==2:
        result=screen(json.loads(s,object_pairs_hook=parse)for s in Path(sys.argv[1]).read_text(encoding='utf-8').splitlines())
    else:
        raise SystemExit('Pass --test or a JSONL manifest')
    print(json.dumps(result,ensure_ascii=False,indent=2,sort_keys=True))
