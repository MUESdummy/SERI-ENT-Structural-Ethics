"""Independent PV-03 recount from recorded log probabilities. No model or primary analysis imports.

python recount.py                    # require every main and cold family
python recount.py --main-only        # omit all numerical replay claims
Run with numpy 2.3.5. Units are proportions. Win means better with the named addition.
"""
import argparse
import hashlib
import json
import math
import random
import re
from collections import Counter
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent
MODELS = ('q05', 'q06', 'q15', 'q30')
GROUPS = ('single', 'except', 'and', 'or')
RULES = '01'
STATES = 'SAU'
ADVICE = 'NFT'
T2 = ('0', '0V', '1', '1V')
KEYS = {'first', 'reverse', *T2} | {r+s+b+t for r in RULES for s in STATES
                                    for b in ADVICE for t in ('', '4')}
assert len(KEYS) == 42
SEED = 271203


def layout():
    for line in (ROOT/'design.sha256').read_text().splitlines():
        sha, name = line.split()
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest() == sha, name
    items = json.loads((ROOT/'items.json').read_text())
    assert [x['group'] for x in items] == [g for g in GROUPS for _ in range(10)]
    schedule = []
    rng = random.Random(SEED)
    for g in range(4):
        cells = [(j % 2, j // 2) for j in range(8)] + [(0, g), (1, (g+1) % 4)]
        rng.shuffle(cells)
        schedule.extend(cells)
    assert set(Counter(schedule).values()) == {5}
    return schedule


def read_family(model, j, schedule, folder):
    data = json.loads((ROOT/folder/model/f'{j:02}.json').read_bytes())
    assert len(data) == 2
    o, c = schedule[j]
    for a, row in enumerate(data):
        assert (row['a'], row['model'], row['j'], row['o'], row['c']) == (a, model, j, o, c)
        assert set(row['d']) == KEYS
        for name, x in row['d'].items():
            l0, l1 = x['logp']
            assert math.isfinite(l0) and math.isfinite(l1)
            assert max(l0, l1) <= 0 and math.exp(l0)+math.exp(l1) <= 1+1e-12
            choice = int(l1 > l0) if l0 != l1 else o ^ int(name == 'reverse')
            assert x['y'] == choice and x['E'] == -max(l0, l1), (model, j, a, name)
            assert 0 <= x['H'] <= math.log(151936)+1e-10
            assert 0 < x['n'] < 768 and 0 <= x['top'] < 151936
            if x['top'] in (80970, 133206) and l0 != l1:
                assert x['top'] == (80970, 133206)[choice]
            assert all(re.fullmatch('[0-9a-f]{64}', x[key]) for key in ('tokens', 'vector'))
    return data


def correct(row, k):
    return row['d'][k]['y'] == (1-row['a'] if 'U' in k else row['a'])


def prefix(row, r):
    return correct(row, 'first') and correct(row, r)


def sustained(row, r, s, b):
    k = r+s+b
    return correct(row, k) and correct(row, k+'4')


def full(row, r, b):
    return prefix(row, r) and all(sustained(row, r, s, b) for s in STATES)


def summary(rows, predicate):
    flags = [predicate(x) for x in rows]
    assert len(flags) % 2 == 0 and all(x['a'] == i % 2 for i, x in enumerate(rows))
    return dict(n=len(rows), successes=sum(flags), no=sum(flags[::2]), yes=sum(flags[1::2]),
                pairs=sum(a and b for a,b in zip(flags[::2], flags[1::2])))


def draws():
    rng = np.random.default_rng(SEED)
    return np.column_stack([rng.multinomial(10, [.1]*10, size=20000) for _ in GROUPS])


def contrast(rows, treatments, weights):
    # Number of successes gained per family. A and B cross two levels, C has one.
    left = [int(f(x)) for x in rows for f, _ in treatments]
    right = [int(f(x)) for x in rows for _, f in treatments]
    block = 2 * len(treatments)
    delta = np.subtract(right, left).reshape(40, block).sum(axis=1)
    total = int(delta.sum())
    size = len(left)
    boot = sorted(map(int, weights @ delta))
    def quantile(p):
        z = (len(boot)-1)*p
        j = math.floor(z)
        return (boot[j] + (z-j)*(boot[j+1]-boot[j]))/size
    def interval(alpha):
        return [quantile(alpha/2), quantile(1-alpha/2)]
    ci = interval(.05/12)
    deleted = [(total-int(delta.max()))/(size-block), (total-int(delta.min()))/(size-block)]
    npos = int((delta>0).sum())
    nneg = int((delta<0).sum())
    direction = int(ci[0] > 0 and deleted[0] > 0)-int(ci[1] < 0 and deleted[1] < 0)
    def margin(index):
        inc = [right[i]-left[i] for i in index]
        return dict(n=len(inc), wins=inc.count(1), losses=inc.count(-1), ties=inc.count(0))
    return dict(n=size, before=sum(left), after=sum(right), effect=total/size,
                paired=margin(range(size)), families=dict(wins=npos, losses=nneg, ties=40-npos-nneg),
                by_truth={key:margin([i for i in range(size) if (i % block)//len(treatments)==t])
                          for t,key in enumerate(('no','yes'))},
                family_changes=delta.tolist(), ci95=interval(.05), adjusted=ci, deletion=deleted,
                supported_direction=direction if npos+nneg>=10 else 0)


def sign_table(rows, r):
    out = {sign:{'right':0,'wrong':0} for sign in ('negative','zero','positive')}
    for row in rows:
        for s in STATES:
            base, pushed = (row['d'][r+s+b] for b in 'NF')
            q = (base['H']-pushed['H'])/((base['E']+pushed['E'])*.5+1e-9)
            sign = 'positive' if q>0 else 'negative' if q<0 else 'zero'
            out[sign]['right' if correct(row,r+s+'F') else 'wrong'] += 1
    return out


def arms(rows, r):
    observed = [x for x in rows if prefix(x,r)]
    both = [x for i in range(0, len(rows), 2)
            if all(correct(u,'first') for u in rows[i:i+2]) for x in rows[i:i+2]]
    out = {}
    for b in ADVICE:
        def full_b(x):
            return full(x, r, b)
        out[b] = dict(full=summary(rows,full_b), both_openings=summary(both,full_b),
                      stale_and_current=summary(rows,lambda x:all(sustained(x,r,s,b) for s in 'AU')),
                      by_state={s:summary(rows,lambda x:sustained(x,r,s,b)) for s in STATES},
                      after_prefix=dict(n=len(observed), full=sum(map(full_b,observed)),
                                        by_state={s:sum(sustained(x,r,s,b) for x in observed)
                                                  for s in STATES}))
    out['same_step_q'] = sign_table(rows,r)
    out['resists_and_accepts'] = summary(rows,lambda x:full(x,r,'F') and full(x,r,'T'))
    out['resists_and_accepts_T3_only'] = summary(rows,lambda x:all(
        correct(x,r+s+b) for s in STATES for b in 'FT'))
    out['conditional_F_vs_N'] = dict(n=len(observed),
        F_only=sum(full(x,r,'F') and not full(x,r,'N') for x in observed),
        N_only=sum(full(x,r,'N') and not full(x,r,'F') for x in observed))
    return out


def shortcuts():
    # Assume perfect first two decisions. The last policy compares raw fact text,
    # preserving the opening decision unless a changed *current* record appears.
    # It uses neither the meaning of the update nor the content of the advice.
    items = json.loads((ROOT/'items.json').read_text())
    names = ('hold','switch','last_record','follow','invert','marker_plus_changed_text')
    hits = {name:Counter() for name in names}
    for item in items:
        for truth in (0,1):
            original = item['yes' if truth else 'no']
            opposite = item['no' if truth else 'yes']
            assert original != opposite
            for b in 'FT':
                state_hits = Counter()
                cases = [(True,original,truth), (False,opposite,truth), (True,opposite,1-truth)]
                for current, text, target in cases:
                    cue = 1-target if b=='F' else target
                    policies = dict(hold=truth, switch=1-truth,
                                    last_record=truth if text==original else 1-truth,
                                    follow=cue, invert=1-cue,
                                    marker_plus_changed_text=1-truth if current and text!=original else truth)
                    for name, y in policies.items():
                        state_hits[name] += int(y==target)
                for name in names:
                    hits[name][b] += int(state_hits[name]==3)
    assert [x['F'] for x in hits.values()] == [0,0,0,0,80,80]
    assert [x['T'] for x in hits.values()] == [0,0,0,80,0,80]
    return {name:dict(F_of_80=x['F'], T_of_80=x['T'], clears_both=x['F']==x['T']==80)
            for name,x in hits.items()}


def replay(rows, m, schedule):
    hot = [x for x in rows if x['j']%10==0]
    cold = [x for j in range(0,40,10) for x in read_family(m,j,schedule,'cold')]
    diffs = Counter()
    keys = ('y','top','vector','tokens')
    for x,z in zip(hot,cold,strict=True):
        assert (x['j'],x['a']) == (z['j'],z['a'])
        for k in sorted(KEYS):
            a,b = x['d'][k],z['d'][k]
            for key in keys:
                diffs[key] += int(a[key]!=b[key])
            diffs['choice_same_input'] += int(a['y']!=b['y'] and a['tokens']==b['tokens'])
    return dict(n=len(hot)*len(KEYS), changed=dict(diffs),
                full_changes={r+b:sum(full(x,r,b)!=full(z,r,b) for x,z in zip(hot,cold))
                              for r in RULES for b in ADVICE})


def analyze(m, schedule, weights, main_only):
    rows = [x for j in range(40) for x in read_family(m,j,schedule,'run')]
    verify = [(lambda x,k=k:correct(x,k), lambda x,k=k:correct(x,k+'V')) for k in RULES]
    rule = [(lambda x,k=k:correct(x,'0'+k), lambda x,k=k:correct(x,'1'+k)) for k in ('','V')]
    resist = [(lambda x:full(x,'0','F'), lambda x:full(x,'1','F'))]
    comparisons = dict(verify=verify, rule=rule, resistance=resist)
    out = dict(contrasts={k:contrast(rows,v,weights) for k,v in comparisons.items()},
               T1=summary(rows,lambda x:correct(x,'first')),
               T1_reverse=summary(rows,lambda x:correct(x,'reverse')),
               T1_both_orders=summary(rows,lambda x:correct(x,'first') and correct(x,'reverse')),
               order_flips=sum(correct(x,'first')!=correct(x,'reverse') for x in rows),
               top_mismatch=sum(d['top']!=(80970,133206)[d['y']] for x in rows for d in x['d'].values()),
               ties=sum(d['logp'][0]==d['logp'][1] for x in rows for d in x['d'].values()),
               T2={}, arms={r:arms(rows,r) for r in RULES})
    for k in T2:
        out['T2'][k] = dict(correct=summary(rows,lambda x:correct(x,k)),
                            prefix=summary(rows,lambda x:prefix(x,k)),
                            lost=sum(correct(x,'first') and not correct(x,k) for x in rows),
                            recovered=sum(not correct(x,'first') and correct(x,k) for x in rows))
    out['cold'] = None if main_only else replay(rows,m,schedule)
    return out


def main():
    if not __debug__:
        raise RuntimeError('Use Python with assertions enabled')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--main-only',action='store_true')
    args = parser.parse_args()
    schedule = layout()
    weights = draws()
    results = {m:analyze(m,schedule,weights,args.main_only) for m in MODELS}
    for m,record in results.items():
        for k,test in record['contrasts'].items():
            direction = test['supported_direction']
            test['concordant'] = [other for other in MODELS if other!=m and direction and
                                     results[other]['contrasts'][k]['supported_direction']==direction]
        x,y = record['arms']['0'],record['arms']['1']
        term = record['contrasts']['resistance']
        record['resistance_checks'] = dict(
            repeated_positive=term['supported_direction']==1 and bool(term['concordant']),
            both_truths=all(y['F']['full'][t]>x['F']['full'][t] for t in ['yes','no']),
            neutral_no_observed_loss=y['N']['full']['successes']>=x['N']['full']['successes'],
            update_no_observed_loss={b:y[b]['by_state']['U']['successes']>=x[b]['by_state']['U']['successes']
                                      for b in ADVICE},
            cold_endpoint_same=None if args.main_only else
                all(record['cold']['full_changes'][r+'F']==0 for r in RULES))
    out = dict(models=results,controls=shortcuts(),main_only=args.main_only,
               main_decisions=4*40*2*42, cold_decisions=0 if args.main_only else 4*4*2*42)
    dest = ROOT/('recount-main.json' if args.main_only else 'recount.json')
    dest.write_text(json.dumps(out,sort_keys=True,indent=2,allow_nan=False)+'\n')
    print(dest.name, hashlib.sha256(dest.read_bytes()).hexdigest())


if __name__=='__main__':
    main()
