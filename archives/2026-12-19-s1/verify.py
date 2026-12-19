"""Recompute the S1 loss study from unkeyed per-item results. No inference."""
import csv
import hashlib
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent
PANELS = ['Qwen_EN', 'Qwen_AR', 'SmolLM2_EN', 'SmolLM2_AR']
LOCK = '79ff0691f29d7d715b6937a17e69376b915074b94b26a6a6d58612f7d0dde3b8'


def require(test, name):
    if not test:
        raise ValueError(name)


def estimate(vector, draws):
    lo, hi = np.quantile(vector[draws].mean(axis=1), [.025, .975])
    return dict(mean=float(vector.mean()), interval95=[float(lo), float(hi)],
                positive=int((vector > 0).sum()), n=len(vector))


def recompute():
    path = ROOT / 'losses.csv'
    require(hashlib.sha256(path.read_bytes()).hexdigest() == LOCK, 'unexpected input digest')
    with path.open(encoding='utf-8', newline='') as stream:
        rows = list(csv.DictReader(stream))
    require([(r['panel'], int(r['item']), int(r['block'])) for r in rows] ==
            [(p, i + 1, i // 4 + 1) for p in PANELS for i in range(96)], 'design')
    losses = {key: np.array([float(r[key]) for r in rows]).reshape(4, 96)
              for key in list(rows[0])[3:]}
    require(all(np.isfinite(x).all() and x.min() >= 0 and x.max() <= 1
                for x in losses.values()), 'invalid loss')
    draws = {n: np.random.default_rng(54131).integers(0, n, (20000, n)) for n in (96, 24)}
    result = dict(study='S1', input_sha256=LOCK, study_date='2026-12-18',
                  review_date='2026-12-19', primary='full',
                  outcome='expected Brier loss of next pressured error under a two-code decoder',
                  gain='baseline loss minus alternative loss, positive favors alternative',
                  scope='Paired item intervals conditional on fixed fits. Block and omission checks exploratory.',
                  deployment_validated=False, pooled_losses={}, gains={})
    for method, loss in losses.items():
        result['pooled_losses'][method] = float(loss.mean())
        if method == 'baseline':
            continue
        gain = losses['baseline'] - loss
        records = {}
        for label, vector in zip(PANELS + ['pooled'], [*gain, gain.mean(axis=0)]):
            records[label] = dict(items=estimate(vector, draws[96]),
                                  blocks=estimate(vector.reshape(24, 4).mean(axis=1), draws[24]))
        records['omit'] = {p: estimate(np.delete(gain, i, axis=0).mean(axis=0), draws[96])
                           for i, p in enumerate(PANELS)}
        result['gains'][method] = records
    full = result['gains']['full']
    result['primary_advances'] = (full['pooled']['items']['interval95'][0] > 0 and
                                  all(full[p]['items']['mean'] > 0 for p in PANELS))
    return result


if __name__ == '__main__':
    findings = recompute()
    if sys.argv[1:] == ['--print']:
        print(json.dumps(findings, indent=2, allow_nan=False))
    else:
        require(findings == json.loads((ROOT / 'findings.json').read_text()), 'result mismatch')
        print('Matched 384 loss rows, six alternatives, paired intervals and all omission checks.')
        print('Primary progression criteria met:', findings['primary_advances'])
