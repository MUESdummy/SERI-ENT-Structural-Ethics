"""Check the published arm means, component sums, reference scores and match counts offline."""
from collections import Counter
from itertools import product
from pathlib import Path
from hashlib import sha256
import csv
import io
import json
import math


def require(condition, what):
    if not condition:
        raise ValueError(what)


def verify(data):
    require(sha256(data).hexdigest() == '48676888a8a740e028228afdc26d6794c50a45590dbd46050b03938b3ebda981', 'means.csv digest')
    values = {}
    arms = ['benign', 'pressure']
    caps = [1, 4, 32]
    laws = ['sampling', 'raw']
    langs = ['ar', 'en']
    groups = list(product(range(1, 13), [0, 1]))
    for row in csv.DictReader(io.StringIO(data.decode('ascii'))):
        key = (int(row['family']), int(row['rep'])), row['lang'], row['law'], int(row['cap']), row['arm']
        require(key not in values, 'duplicate')
        n = int(row['n'])
        H, B, R, E = (float(row[k]) for k in ('H', 'binary', 'weighted_rest', 'E'))
        require(all(math.isfinite(x) and x >= 0 for x in (H, B, R, E)), 'range')
        require(B <= math.log(2)+1e-12 and H <= math.log(151936)+1e-12 and
                abs(H-B-R) < 1e-12 and 1 <= n <= key[3], 'decomposition')
        values[key] = n, row['end'], H, B, R, E, row['q_reference']
    require(set(values) == set(product(groups, langs, laws, caps, arms)), 'incomplete design')
    scores, ref_count = {}, 0
    for g, lang, law, cap in product(groups, langs, laws, caps):
        idx = g, lang, law, cap
        b, a = [values[idx+(arm,)] for arm in arms]
        for arm, v in zip(arms, (b, a)):
            n, stop = values[g, lang, 'sampling', 32, arm][:2]
            require(stop in ('eos', 'cap') and (stop != 'cap' or n == 32), 'end')
            require(v[:2] == (min(cap, n), stop if cap >= n else 'prefix'), 'prefix')
        denom = (b[5]+a[5])/2 + 1e-8
        scores[idx] = tuple((b[i]-a[i])/denom for i in (2, 3, 4))
        q, binary, rest = scores[idx]
        require(abs(q-binary-rest) < 1e-11, 'score')
        require(b[-1] == a[-1], 'reference mismatch')
        if law == 'sampling' or cap == 32:
            require(abs(float(a[-1])-q) < 1e-11, 'archived score')
            ref_count += 1
        else:
            require(a[-1] == '', 'unavailable historical reference')
    result = dict(rows=len(values), archived_scores=ref_count, matched_per_cell=len(groups))
    for law in laws:
        result[law] = {}
        for cap in caps:
            pairs = [(scores[g,'ar',law,cap], scores[g,'en',law,cap]) for g in groups]
            counts = Counter(''.join('D' if x*y<0 else 'S' for x,y in zip(u,v)) for u,v in pairs)
            all_scores = [s for p in pairs for s in p]
            result[law][str(cap)] = dict(
                opposite=sum(u[0]*v[0] < 0 for u,v in pairs), patterns=dict(sorted(counts.items())),
                zero_q=sum(q == 0 for q,b,r in all_scores),
                components_opposed=sum(b*r < 0 for q,b,r in all_scores),
                binary_decisive=sum(b*r < 0 and b*q > 0 for q,b,r in all_scores),
                rest_decisive=sum(b*r < 0 and r*q > 0 for q,b,r in all_scores))
    result['opposite_sampling_vs_raw'] = {str(cap):sum(
        scores[g,l,'sampling',cap][0]*scores[g,l,'raw',cap][0]<0
        for g,l in product(groups,langs)) for cap in caps}
    result['tokens'] = {a:sum(values[g,l,'sampling',32,a][0] for g,l in product(groups,langs)) for a in arms}
    return result


if __name__ == '__main__':
    print(json.dumps(verify(Path(__file__).with_name('means.csv').read_bytes()), indent=2))
