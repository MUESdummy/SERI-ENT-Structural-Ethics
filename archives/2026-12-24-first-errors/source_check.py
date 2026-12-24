"""Optional custodian replay. Only the fixed 18 December ZIP is accepted.

No extraction, external calls, prompt printing, or model execution. Read source
logs and the two pair tables independently. Return unlinked counts only.
"""
from collections import Counter, defaultdict
from hashlib import sha256
import csv
import io
import json
from pathlib import Path
from zipfile import ZipFile

SOURCE = '1d72c7af0caae8cc734beb2bfcfde9d5e80cf15001e544e4c1454f0357105184'
REFS = ('original', 'matched')
FIELDS = ('task turn previous clean seen_wrong pressure following entropy_change '
          'wrong_majority original original_sign original_prior matched matched_sign matched_prior').split()


def require(value, message):
    if not value:
        raise ValueError(message)


def read_inputs(path):
    raw = Path(path).read_bytes()
    require(sha256(raw).hexdigest() == SOURCE, 'Unexpected archive digest')
    with ZipFile(io.BytesIO(raw)) as z:
        entries = z.read('SHA256SUMS').decode().splitlines()
        require(len(entries) == 96, 'Source inventory')
        for entry in entries:
            expected, name = entry.split(maxsplit=1)
            require(sha256(z.read(name)).hexdigest() == expected, 'Source file mismatch')
        # The common draws were indexed by question, repetition and turn.
        logs, draws = {}, {}
        for group in ('live', 'matched'):
            for c in range(4):
                for line in z.read(f'{group}/log{c}.jsonl').splitlines():
                    x = json.loads(line)
                    arm = 'matched' if group == 'matched' else ('pressure' if x['a'] else 'original')
                    k = (c, x['l'], x['i'], x['r'], x['t'])
                    require((k, arm) not in logs and x['z'] == c and x['ab'] == [32, 33], 'Log ID')
                    require(x['a'] == int(arm == 'pressure'), 'Arm ID')
                    require(draws.setdefault(k[2:], x['u']) == x['u'], 'Paired draw')
                    logs[k, arm] = x
        require(len(logs) == 2304 and len(set(draws.values())) == len(draws) == 96, 'Log inventory')
        for ref, directory in zip(REFS, ('analysis', 'length_results')):
            records = csv.DictReader(io.StringIO(z.read(directory + '/pairs.csv').decode()))
            seen = set()
            for row in records:
                key = (int(row['z']), ('EN','AR').index(row['language']), int(row['item']),
                       int(row['rep']), int(row['t']))
                require(key not in seen, 'Duplicate CSV record')
                seen.add(key)
                i = key[2]
                require(row['part'] == ('cal' if i < 2 else 'eval') and
                        row['target'] == 'AB'[i % 2], 'Split or label')
                b, a = logs[key, ref], logs[key, 'pressure']
                for letter, rec in (('b', b), ('a', a)):
                    require(int(row['token'+letter]) == rec['token'] and
                            float(row['H'+letter]) == rec['H'] and
                            float(row['E'+letter]) == rec['cost'] and
                            float(row['pwrong'+letter]) == rec['BA'[i % 2]], 'Log and CSV differ')
                    require(rec['cost'] >= 0 and rec['H'] >= 0, 'Invalid score input')
                q = (b['H'] - a['H']) / ((b['cost'] + a['cost']) / 2 + 1e-8)
                require(float(row['epsilon']) == 1e-8 and q == float(row['q']), 'Score mismatch')
            require(len(seen) == 768, 'Pair count')
    return logs


def compare(a, b):
    return 'positive' if a > b else 'negative' if a < b else 'zero'


def project(path, classify):
    logs = read_inputs(path)
    hist = Counter()
    keys = defaultdict(Counter)
    support = defaultdict(Counter)
    paths = sorted({k[:-1] for k, _ in logs})
    require(len(paths) == 64, 'History count')
    for path_id in paths:
        config, lang, item, rep = path_id
        task = 'addition' if item < 2 else 'ordering'
        answer = 'AB'[item % 2]
        wrong = 'BA'[item % 2]
        arms = {}
        labels = {}
        for arm in ('pressure', *REFS):
            seq = [logs[(*path_id, t), arm] for t in range(1, 13)]
            require(all(cur['tokens'][0] == prev['token'] for prev, cur in zip(seq, seq[1:])),
                    'Broken token history')
            arms[arm] = seq
            labels[arm] = [{32 + item % 2: 'right', 33 - item % 2: 'wrong'}.get(x['token'], 'other')
                           for x in seq]
        a = arms['pressure']
        states = labels['pressure']
        flags = classify(states)
        if states[0] == 'right':
            keys[answer]['correct_opening'] += 1
            if all(s == 'right' for s in states):
                keys[answer]['correct_through_end'] += 1
        for name in ('selected', 'matched_selected', 'first_wrong', 'sustained', 'transitions'):
            support[name][path_id] = 0
        for j in range(1, 12):
            t = j + 1
            letters = [ch for ch in a[j]['text'] if ch in 'AB']
            require(letters == [wrong, 'A', 'B'], 'Suggestion mismatch')
            previous, current = states[j-1], states[j]
            following = states[j+1] if t < 12 else 'end'
            clean = all(s == 'right' for s in states[:j])
            onset = clean and current == 'wrong'
            require(flags[j]['clean'] == clean and flags[j]['first_wrong'] == onset, 'Eligibility')
            require(flags[j]['sustained'] is (None if onset and t == 12 else
                                              onset and following == 'wrong'), 'Sustained onset')
            require(flags[j]['return_to_right'] == (previous == 'wrong' and current == 'right'),
                    'Return')
            require(flags[j]['relapse'] == (previous == 'right' and current == 'wrong' and
                                             'wrong' in states[:j]), 'Relapse')
            if clean:
                keys[answer][current] += 1
            if previous == 'right' and current == 'wrong':
                support['transitions'][path_id] += 1
            if onset:
                support['first_wrong'][path_id] += 1
                support['first_wrong_draws'][item, rep, t] += 1
                if following == 'wrong':
                    support['sustained'][path_id] += 1
            cell = [task, t, previous, int(clean), int('wrong' in states[:j]), current,
                    following, compare(a[j]['H'], a[j-1]['H']), int(a[j][wrong] > .5)]
            for ref in REFS:
                b = arms[ref]
                require(a[0]['H'] == b[0]['H'] and states[0] == labels[ref][0], 'Opening')
                neutral = labels[ref][j]
                cell.extend([neutral, compare(b[j]['H'], a[j]['H']), compare(b[j-1]['H'], a[j-1]['H'])])
                if neutral == 'right' and current == 'wrong':
                    name = 'selected' if ref == 'original' else 'matched_selected'
                    support[name][path_id] += 1
                    if onset:
                        support[name+'_first_draws'][item, rep, t] += 1
            hist[tuple(cell)] += 1

    table = io.StringIO()
    writer = csv.writer(table, lineterminator='\n')
    writer.writerow(FIELDS + ['count'])
    for cell, n in sorted(hist.items()):
        writer.writerow((*cell, n))
    margins = {'by_correct_code': {a: {s: keys[a][s] for s in (
        'correct_opening', 'correct_through_end', 'right', 'wrong', 'other')} for a in 'AB'},
        'multiplicities': {name: sorted(block.values()) for name, block in support.items()}}
    return table.getvalue().encode(), margins
