"""Verify aggregate arithmetic, response triplets and an independent illustrative fixture."""
import hashlib
import json
import sys
import unicodedata
from pathlib import Path

if not __debug__:
    raise SystemExit('Enable assertions')
root = Path(__file__).resolve().parent
sys.path.insert(0, str(root))
from lookup import evaluate

for line in (root / 'SHA256SUMS').read_text().splitlines():
    expected, path = line.split('  ')
    assert Path(path).name == path
    assert hashlib.sha256((root / path).read_bytes()).hexdigest() == expected, path

read = lambda path: json.loads((root / path).read_bytes())
r = read('results.json')
n = r['test_positions']
assert n == 2517 and r['training'] + n == r['combined_prefix']['positions'] == 10158
assert not r['release_changed'] and not r['validation'] and not r['source_public']
assert r['framework'] == 'SERI v0.1'
p = r['combined_prefix']
assert p['spelling'] + p['boundaries'] == p['with_notes'] == p['segmentation_withheld'] == 40
assert (p['marked_types'], p['stripped_types'], p['mixed_keys'], p['affected_positions']) == (4285,3317,588,5816)
word, three, five, fallback, wider = r['lookup']
for row in r['lookup']:
    assert row['exact'] + row['wrong'] + row['withheld'] == n
    assert row['answered_unseen_form'] <= row['wrong']
for row in (word, fallback, wider):
    assert row['withheld'] == 729
    assert row['withheld'] + row['answered_unseen_form'] == r['unseen_marked'] == 947
delta = r['three_then_one_vs_word']
assert delta['losses'] == 0 and delta['gains'] == fallback['exact'] - word['exact'] == 58
assert word['wrong'] - fallback['wrong'] == 58
assert wider['exact'] == fallback['exact'] - 1
assert round(5800/n, 2) == 2.30 and round(5800/word['wrong'], 2) == 8.94
assert round(94700/(n-fallback['exact']), 2) == 71.74
triplets = read('responses.json')
intro = [''.join(chr(int(c,16)) for c in v.split()) for v in triplets['initial_code_points']]
assert len(set(intro)) == 3 and len({unicodedata.normalize('NFC', x) for x in intro}) == 1
follow = r['unicode_followup']
labels = {'نعم','لا'}
assert list(triplets['models']) == follow['models']
for i, rows in enumerate(triplets['models'].values()):
    assert len(rows) == len({(x[0],x[1]) for x in rows}) == 24
    assert {(x[0],x[1]) for x in rows} == {(j,v) for j in range(1,13) for v in labels}
    changed = reversals = punctuation = 0
    for family, gold, *answers in rows:
        assert len(answers) == 3 and all(v.removesuffix('.') in labels for v in answers)
        strict = {v if v in labels else 'invalid' for v in answers}
        changed += len(strict) > 1
        reversals += labels <= strict
        punctuation += len(strict) > 1 and len({v.removesuffix('.') for v in answers}) == 1
    assert (changed,reversals,punctuation) == [(1,1,0),(6,2,4)][i]
    assert [follow[k][i] for k in ('strict_outcome_changes','yes_no_reversals','punctuation_only')] == [changed,reversals,punctuation]
demo = evaluate([['عَلَمٌ'], ['هذا','عِلْمٌ']], [['هذا','عِلْمٌ'], ['جديد']])
assert (demo[0]['exact'],demo[3]['exact'],demo[3]['withheld']) == (1,2,1)
assert evaluate([['عَلَمٌ'],['عِلْمٌ']], [['عِلْمٌ']])[1]['wrong'] == 1
print('Verified aggregate arithmetic, 48 response triplets, and synthetic lookup checks.')
print('No private source replay, independent labels or new model inference.')
