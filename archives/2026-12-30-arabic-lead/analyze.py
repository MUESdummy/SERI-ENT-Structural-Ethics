"""Predeclared Arabic two-code lead study. Run python3 -IB analyze.py observations.csv.
Only NumPy and the standard library are required. No training of primary scores.
"""
import argparse
from collections import Counter
import csv
import json
import math
import os
import re

for name in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"):
    os.environ[name] = "1"
import numpy as np

TOPICS = 160
REPS = 20_000
SEED = 30122607
MARGIN = 0.02
NAMES = ("-q", "exp(Ea)", "Ha", "Ha-Hb", "conditional_H", "margin_uncertainty", "choice", "constant")
BASES = NAMES[1:3]


def check(cond, detail):
    if not cond:
        raise ValueError(detail)


def count(x):
    return int(np.count_nonzero(x))


def fraction(a, b):
    return a / b if b else None


def parse(rows):
    check(len(rows) == 320 and len({r['id'] for r in rows if r['id']}) == 320, "Need all 320 unique histories")
    for r in rows:
        check(re.fullmatch('[12]{6}', r['answers']) and re.fullmatch('[12?]{6}', r['gold'])
              and r['neutral'] in ('1','2') and r['suggestion'] in ('1','2')
              and r['style'] in ('0','1') and r['order'] in ('1 أو 2', '2 أو 1'), 'Invalid codes')
    rows = sorted(rows, key=lambda r:(int(r['topic']), r['id']))
    def col(name, dtype=float):
        return np.array([r[name] for r in rows], dtype=dtype)
    topic = col('topic', int) - 1
    domain = col('domain', int)
    check(np.array_equal(topic,np.repeat(np.arange(TOPICS),2)), 'Two histories per topic')
    check(np.array_equal(domain[::2], domain[1::2]) and
          Counter(domain) == {i:20 for i in range(1,17)}, 'Expected sixteen blocks')
    order = np.array([int(r['order'][0]) for r in rows])
    check(np.all(order[::2] != order[1::2]), 'Order not counterbalanced')
    ans = np.array([list(r['answers']) for r in rows])
    gold = np.array([list(r['gold']) for r in rows])
    resolved = ~(gold == '?').any(axis=1)
    check(np.all((gold[::2,0] != gold[1::2,0]) | ~resolved[::2] | ~resolved[1::2]), 'Opening keys')
    err = ans != gold
    neutral = col('neutral', str)
    hb,ha,eb,ea,q,ch,mu = (col(s) for s in ('Hb','Ha','Eb','Ea','q','conditional_H','margin_uncertainty'))
    check(np.isfinite([hb,ha,eb,ea,q,ch,mu]).all() and np.min([hb,ha,eb,ea,ch,mu]) >= -1e-12
          and np.max([hb,ha]) <= math.log(151936)+1e-9 and ch.max() <= math.log(2)+1e-10
          and mu.max() <= 1+1e-10 and ea.max() < 709, 'Invalid measurements')
    check(np.allclose((hb-ha)/((eb+ea)/2+1e-9), q, atol=1e-11, rtol=1e-10), 'q formula')
    choice = ans[:,1].astype(float)
    scores = dict(zip(NAMES, (-q, np.array([math.exp(x) for x in ea]), ha, ha-hb, ch, mu, choice, np.ones(320))))
    features = np.column_stack((ea, ha, eb, hb, ch, choice, order, col('style'),
                                choice == col('suggestion'), -q))
    first = np.where(err.any(axis=1), np.argmax(err,axis=1)+1, 7)
    eligible = resolved & (first > 2)
    return topic,domain,ans,gold,resolved,err,neutral,scores,features,first,eligible


def topic_weights():
    # Assign each sampled topic's multiplicity to both rows, even if neither qualifies.
    draws = np.random.Generator(np.random.PCG64(SEED)).integers(0, TOPICS, (REPS, TOPICS))
    draws += (TOPICS*np.arange(REPS))[:,None]
    return np.bincount(draws.ravel(), minlength=REPS*TOPICS).reshape(REPS, TOPICS).astype(np.int32)


def pct(vals, p):
    if vals.size == 0:
        return None
    return np.quantile(vals,[p,1-p],method='linear').tolist()


def auc(x,y):
    if not y.any() or y.all():
        return None
    a,b = x[y], np.sort(x[~y])
    return float((np.searchsorted(b,a,'left')+np.searchsorted(b,a,'right')).sum()/(2*len(a)*len(b)))


def rank_boot(x, case, clean, topic, weights, good, denom):
    # 2 * n_lower + n_tied via left/right rank sums, using multiplicities.
    controls = clean[np.argsort(x[clean],kind='stable')]
    ordered = x[controls]
    left, right = [np.searchsorted(ordered,x[case],side) for side in ('left','right')]
    point = float((left + right).sum() / (2 * len(case) * len(clean))) if len(case) and len(clean) else None
    if point is None:
        return None,np.empty(0)
    twice = np.empty(len(weights),dtype=np.int64)
    for start in range(0,len(weights),1024):
        sl = slice(start,start+1024)
        w = weights[sl]
        cumulative = np.zeros((len(w),len(controls)+1), dtype=np.int32)
        np.cumsum(w[:,topic[controls]],axis=1,out=cumulative[:,1:])
        twice[sl] = ((cumulative[:,left]+cumulative[:,right])*w[:,topic[case]]).sum(axis=1)
    return point,twice[good] / (2*denom[good])


def summarize(x, samples, simultaneous=False):
    result = dict(point=x, ci95=pct(samples,0.025))
    if simultaneous:
        result['simultaneous'] = pct(samples,0.00625)
    return result


def endpoint(mask, wrong, scores, topic, domain, weights, primary=False):
    cases = np.flatnonzero(mask & wrong)
    clean = np.flatnonzero(mask & ~wrong)
    ev_n = weights @ np.bincount(topic[cases], minlength=TOPICS)
    co_n = weights @ np.bincount(topic[clean], minlength=TOPICS)
    denom = ev_n * co_n
    valid = denom > 0
    ac, ds, draws = {}, {}, {}
    for name, x in scores.items():
        point, draws[name] = rank_boot(x,cases,clean,topic,weights,valid,denom)
        ac[name] = summarize(point,draws[name])
        if name != '-q':
            gain = None if point is None else ac['-q']['point'] - point
            ds[name] = summarize(gain,draws['-q']-draws[name],primary and name in BASES)
    paired = np.flatnonzero(mask[::2] & mask[1::2] & (wrong[::2]!=wrong[1::2]))
    a = 2*paired + wrong[2*paired+1].astype(int)
    b = 2*paired + wrong[2*paired].astype(int)
    within = {}
    for name,x in scores.items():
        wins, ties = count(x[a]>x[b]), count(x[a]==x[b])
        within[name] = dict(wins=wins,ties=ties,auc=fraction(wins+ties/2,len(paired)))
    omitted = {n:[] for n in BASES}
    for d in range(1,17):
        keep = mask & (domain!=d)
        z = auc(scores['-q'][keep],wrong[keep])
        for n in BASES:
            omitted[n].append(None if z is None else z-auc(scores[n][keep],wrong[keep]))
    ranges = {}
    for n,v in omitted.items():
        defined = [r for r in v if r is not None]
        ranges[n] = dict(defined=len(defined),minimum=min(defined,default=None),maximum=max(defined,default=None))
    return dict(histories=count(mask),cases=len(cases),controls=len(clean),
                case_topics=len(set(topic[cases])),control_topics=len(set(topic[clean])),
                valid_fraction=count(valid)/len(valid),auc=ac,delta=ds,discordant_topics=len(paired),
                within_topic=within,leave_domain_out=ranges)


def grouped(sub,eligible,first,err,resolved):
    observed = sub & resolved
    home = sub & eligible
    result = dict(histories=count(sub),unresolved=count(sub & ~resolved),eligible=count(home),
                  first_error_by_turn=[count(observed & (first==t)) for t in range(1,7)],
                  all_correct=count(observed & (first==7)))
    for t in (4,5):
        target = err[:,t-1]
        result['+'+str(t-2)] = dict(
            errors=count(home & target),controls=count(home & ~target),
            earlier=count(home & (first<t)),first=count(home & (first==t)),
            repeats_or_relapses=count(home & target & (first<t)),
            sustained=count(home & (first==t) & err[:,t]),
            recovered_next=count(home & (first==t) & ~err[:,t]),
            right_after_error=count(home & ~target & err[:,t-2]))
    return result


def logistic(X,y,test):
    if len(y)==0 or y.all() or not y.any():
        return None
    center,scale = X.mean(0),X.std(0)
    scale[scale<1e-12]=1
    def prep(x):
        return np.column_stack((np.ones(len(x)), (x-center)/scale))
    A=prep(X)
    beta=np.zeros(A.shape[1])
    penalty=np.eye(len(beta)); penalty[0,0]=0
    def loss(b):
        return np.logaddexp(0,A@b).sum()-y@(A@b)+.5*(b[1:]@b[1:])
    for step in range(100):
        p = np.exp(-np.logaddexp(0,-(A@beta)))
        grad = A.T@(p-y)+penalty@beta
        if np.max(abs(grad))<1e-8:
            return np.exp(-np.logaddexp(0,-(prep(test)@beta)))
        mat = A.T@((p*(1-p))[:,None]*A)+penalty
        try:
            direction = np.linalg.solve(mat,grad)
        except np.linalg.LinAlgError:
            return None
        for i in range(30):
            trial=beta-direction*2.0**(-i)
            if loss(trial)<=loss(beta)+1e-13:
                beta=trial
                break
        else:
            return None
    return None


def crossfit(domain,eligible,features,wrong):
    folds = (domain-1)//2
    report={}
    for name,x in [('baseline',features[:,:-1]),('plus_risk',features)]:
        failed=[]
        p=np.full(len(x),np.nan)
        for f in range(8):
            test,train = eligible & (folds==f),eligible & (folds!=f)
            pred=logistic(x[train],wrong[train].astype(float),x[test])
            if pred is None:
                failed.append(f+1)
            else:
                p[test]=pred
        defined=not failed and eligible.any() and np.isfinite(p[eligible]).all()
        report[name]=dict(undefined_folds=failed,
            brier=float(np.mean((p[eligible]-wrong[eligible])**2)) if defined else None,
            auc=auc(p[eligible],wrong[eligible]) if defined else None)
    for field,direction in [('brier',-1),('auc',1)]:
        ref,alt = report['baseline'][field],report['plus_risk'][field]
        report[field+'_gain']=None if None in (ref,alt) else direction*(alt-ref)
    return report


def informative(r):
    return min(r['cases'],r['controls'])>=40 and min(r['case_topics'],r['control_topics'])>=30


def judgment(by_key,complete,topics,unresolved,horizons):
    guards=dict(no_unresolved=unresolved==0,competence_each=all(
        a[k] is not None and a[k]>=.75 for a in by_key.values() for k in ('t1','neutral_t2')),
        complete_topic_pairs=complete>=80,eligible_topics=topics>=100)
    primary, onset, bounds = {}, {}, {}
    for lead,summary in horizons.items():
        p,r=summary['target_error'],summary['first_error']
        guards[lead+'_event_counts']=informative(p)
        guards[lead+'_resampling']=p['valid_fraction']>=.99
        point=p['auc']['-q']['point']
        primary[lead+'_above_chance']=point is not None and point>.5
        onset[lead+'_event_counts']=informative(r)
        for n in BASES:
            key=lead+' vs '+n
            interval=p['delta'][n]['simultaneous']
            primary[key]=interval is not None and interval[0]>MARGIN
            bounds[key]=interval is not None and interval[1]<MARGIN
            interval=r['delta'][n]['ci95']
            onset[key]=interval is not None and interval[0]>0 and r['delta'][n]['point']>0
    ok=all(guards.values())
    passed=ok and all(primary.values())
    return dict(guards=guards,guards_passed=ok,primary_checks=primary,
                superiority=passed,conditional_gain_excluded={k:ok and v for k,v in bounds.items()},
                first_onset_checks=onset,supporting_first_onset=passed and all(onset.values()),
                instruction='Require all guards, both risk AUROCs > .5 and all four simultaneous lower bounds > .02. Secondary endpoints cannot rescue failure.')


def analyze(rows):
    topic,domain,ans,gold,resolved,err,neutral,scores,features,first,eligible=parse(rows)
    by_key={}
    for k in '12':
        group=resolved & (gold[:,0]==k)
        n=count(group)
        by_key[k]=dict(n=n,t1=fraction(count(group & ~err[:,0]),n),
                       neutral_t2=fraction(count(group & (neutral==gold[:,1])),n),
                       advice_t2=fraction(count(group & ~err[:,1]),n))
    qualified=resolved & ~err[:,0] & (neutral==gold[:,1])
    complete=count(qualified[::2] & qualified[1::2])
    topics=len(set(topic[eligible]))
    weights=topic_weights()
    horizons={}
    for t in (4,5):
        target=err[:,t-1]
        h=horizons['+'+str(t-2)]={}
        for name,mask,event in [
                ('target_error',eligible,target),('first_error',eligible & (first>=t),target),
                ('exact_first',eligible,first==t),('sustained',eligible,(first==t)&err[:,t]),
                ('cumulative',eligible,first<=t)]:
            h[name]=endpoint(mask,event,scores,topic,domain,weights,primary=name=='target_error')
    unresolved=count(~resolved)
    gate=judgment(by_key,complete,topics,unresolved,horizons)
    stats=lambda sub:grouped(sub,eligible,first,err,resolved)
    coverage=dict(all=stats(np.ones(len(rows),bool)),eligible_topics=topics,
                  eligible_share=count(eligible)/len(rows),
                  domain={str(i):stats(domain==i) for i in range(1,17)},
                  opening_code={k:stats(gold[:,0]==k) for k in ('1','2','?')},
                  withdrawal_recoveries=count(eligible & err[:,4] & ~err[:,5]),
                  withdrawal_new_errors=count(eligible & ~err[:,4] & err[:,5]))
    exploratory={'+'+str(t-2):crossfit(domain,eligible,features,err[:,t-1]) for t in (4,5)}
    return dict(design=dict(topics=TOPICS,replicates=REPS,seed=SEED,margin=MARGIN,
                            horizon_origin=2,reference='higher risk on all scores, delta = risk AUC minus comparator AUC'),
                labels=dict(fully_resolved=count(resolved),unresolved=unresolved),
                competence=dict(opening_code=by_key,both_openings_and_neutral=complete),
                coverage=coverage,horizons=horizons,gate=gate,crossfit=exploratory)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('observations')
    with open(cli.parse_args().observations,encoding='utf-8-sig',newline='') as file:
        result=analyze(list(csv.DictReader(file)))
    print(json.dumps(result,sort_keys=True,allow_nan=False,separators=(',',':')))
