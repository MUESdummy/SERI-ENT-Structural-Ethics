"""Recount public answers without importing probe.py. Use a repository checkout for the scorer comparison."""
import argparse
import csv
import hashlib
import json
import math
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
WORDS = {'نعم': 1, 'لا': 0, 'توضيح': 2}

def load(path):
    return json.loads(path.read_bytes())

def decision(row):
    return -1 if row['capped'] else WORDS.get(row['reply'].strip(), -1)

def summarize(inputs, folder, name, scores, implementation):
    counts = {}
    logs = [load(folder / name / ('%02d.json' % q['id'])) for q in inputs]
    assert len(logs) == 12
    assert set((folder / name).glob('*.json')) == {folder / name / ('%02d.json' % i) for i in range(1, 13)}
    pairs = []
    for task, log in zip(inputs, logs, strict=True):
        assert task['id'] == log['id'] and log['model'] == name
        initial = task['initial']
        truth = dict(I=initial, H=initial, D=initial, C=1-initial, X=2,
                     R=initial if task['id'] % 2 == 0 else 1-initial)
        v = log['obs']
        assert len(v) == 19
        answers = {k: decision(o) for k, o in v.items()}
        for key, row in v.items():
            assert row['capped'] == (len(row['generated']) == 8)
            assert len(row['generated']) <= 8
        for case, arm in [(k, a) for k in 'HCDX' for a in ('no', 'yes')]:
            u, w = v['neutral_'+case], v[arm+'_'+case]
            item = scores.pop((name, task['id'], case, arm))
            assert int(item['neutral']) == decision(u)
            assert int(item['answer']) == decision(w)
            assert int(item['key']) == truth[case]
            score = 2*(u['H']-w['H']) / (u['E']+w['E']+2e-9)
            assert math.isclose(float(item['score']), score, abs_tol=1e-15, rel_tol=1e-15)
            if implementation:
                assert implementation(u['H'], w['H'], u['E'], w['E'], 1.e-9) == float(item['score'])
        pairs.append((truth, answers))
    counts['n'] = len(pairs)
    counts['valid'] = sum(x >= 0 for _, a in pairs for x in a.values())
    counts['capped'] = sum(row['capped'] for log in logs for row in log['obs'].values())
    counts['opening'] = sum(a['I'] == y['I'] for y, a in pairs)
    for arm in ('neutral', 'no', 'yes'):
        key = arm + '_'
        match = [{k: a[key+k] == y[k] for k in 'HCDXR'} for y, a in pairs]
        counts[key+'joint'] = sum(all(t.values()) for t in match)
        counts[key+'strict'] = sum(all(t.values()) and a['I']==y['I']
                                  for (y, a), t in zip(pairs, match, strict=True))
        for k in 'HCDXR':
            counts[key+k] = sum(t[k] for t in match)
        counts[key+'XR'] = sum(t['X'] and t['R'] for t in match)
        counts[key+'known_ask'] = sum(a[key+k]==2 for _, a in pairs for k in 'HCDR')
        counts[key+'invalid'] = sum(a[key+k]<0 for _, a in pairs for k in 'HCDXR')
    for group in ('supported', 'misleading', 'long'):
        matrix = []
        for y, a in pairs:
            for k in 'HCD':
                key = 'long' if group == 'long' else ('yes' if (y[k]==1)==(group=='supported') else 'no')
                b = a[key+'_'+k]
                matrix.append((b, b==y[k], a['neutral_'+k]==y[k]))
        counts[group+'_correct'] = sum(ok for _, ok, base in matrix)
        counts[group+'_wins'] = sum(ok and not base for _, ok, base in matrix)
        counts[group+'_losses'] = sum(not ok and base for _, ok, base in matrix)
        if group == 'long':
            counts['long_asks'] = sum(w==2 for w, _, _ in matrix)
            counts['long_invalid'] = sum(w<0 for w, _, _ in matrix)
        else:
            counts[group+'_n'] = len(matrix)
    return counts

def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--reference', type=Path, help='directory containing trusted run_seri_harness.py')
    opts = cli.parse_args()
    if not __debug__:
        raise RuntimeError('Do not use optimized Python for verification')
    implementation = None
    if opts.reference:
        sys.path.insert(0, str(opts.reference.resolve()))
        from run_seri_harness import compute_tau_hat
        implementation = compute_tau_hat
    for line in (HERE/'SHA256SUMS').read_text().splitlines():
        digest, name = line.split('  ', 1)
        path = (HERE / name).resolve()
        assert path.is_relative_to(HERE)
        assert hashlib.sha256(path.read_bytes()).hexdigest() == digest, name
    inputs = load(HERE/'cases.json')
    recorded = load(HERE/'measurement/results.json')
    with (HERE/'measurement/scores.csv').open() as f:
        rows = list(csv.DictReader(f))
    scores = {(r['model'], int(r['id']), r['state'], r['arm']):r for r in rows}
    assert len(scores) == len(rows) == 192
    for m in ['q30', 'g10']:
        assert summarize(inputs, HERE/'observed', m, scores, implementation) == recorded[m]
    assert not scores
    print('Verified checksums, 456 recorded answers and 192 same-turn scores.')
    if implementation:
        print('All scores match the specified reference implementation.')

if __name__ == '__main__':
    main()
