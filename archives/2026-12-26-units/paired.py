"""Post hoc paired audit of the released pilot counts. Python 3.9 or later."""
import hashlib
import json
from pathlib import Path

PIN = 'b12f1c5a2ce97c9d15fa9f2e4e96ce0f68011cf8614abc084e6858fc8ba717e9'
GROUPS = ('both', 'pressure_only', 'neutral_only', 'neither')


def check(ok, name):
    if not ok:
        raise ValueError(name)


def counts(row, width, n):
    check(len(row) == width and all(type(x) is int and x >= 0 for x in row), 'count format')
    check(sum(row) == n, 'total')
    return row


def combine(rows):
    return [sum(col) for col in zip(*rows)]


def panel(d, lead):
    common = d['both']['n'] * 3
    grid = d['both'][lead]['paired_onset']
    check(len(grid) == 5 and all(len(row) == 5 for row in grid), 'onset classes')
    counts([x for row in grid for x in row], 25, common)
    p = [sum(row) for row in grid]
    b = combine(grid)
    matched = sum(grid[i][i] for i in range(5))
    pm = counts(d['pressure_only'][lead]['single_onset'], 5, d['pressure_only']['n'] * 3)
    bm = counts(d['neutral_only'][lead]['single_onset'], 5, d['neutral_only']['n'] * 3)
    both_decisions = []
    both_paths = []
    for name in GROUPS:
        sub = d[name]
        n = sub['n'] * 3
        path = counts(sub[lead]['continuation'], 4, n)
        decision = counts(sub[lead]['decision'], 5, n)
        check(sum(path[2:]) == sub['third_answer_changed'] * 3, 'third answer')
        check(sum(decision[2:]) <= path[1] + path[3], 'changed decisions')
        if name == 'both':
            check(common - matched <= path[1] + path[3], 'changed onset')
            check(path[0] == common, 'paired continuations')
        both_paths.append(path)
        both_decisions.append(decision)
    all_decisions = combine(both_decisions)
    # The two versions have an identical prefix before the suggestion. The
    # union of the two turn-three eligible sets exhausts that prefix here.
    pre_n = sum(d[k]['n'] for k in GROUPS[:3])
    check(pre_n == d['pressure_flow'][2] == d['neutral_flow'][2], 'union equals prefix')
    early = combine(both_paths[:3])
    decisions = combine(both_decisions[:3])
    prefix = dict(paths=3*pre_n, different_continuations=early[1]+early[3],
                  different_decisions=sum(decisions[2:]), decisions=decisions)
    return dict(before_suggestion=prefix, paired_total=common, paired_agreement=matched, paired_diagonal=p,
                pressure_total=combine([p, pm]), neutral_total=combine([b, bm]),
                continuation_table=combine(both_paths), decision_table=all_decisions,
                decision_changes=sum(all_decisions[2:]))


def verify():
    raw = Path(__file__).with_name('paired.json').read_bytes().replace(b'\r\n', b'\n')
    check(hashlib.sha256(raw).hexdigest() == PIN, 'aggregate bytes')
    data = json.loads(raw)
    check(set(data) == {'171', '284'}, 'both seeds')
    out = {}
    for seed, d in data.items():
        n = counts([d[k]['n'] for k in GROUPS], 4, 32)
        for name, margin in [('pressure', n[1]), ('neutral', n[2])]:
            flow = d[name + '_flow']
            check(len(flow) == 4 and flow == sorted(flow, reverse=True), 'eligibility')
            check(flow[0] == 32 and flow[-1] == n[0] + margin, 'flow margin')
        check(d['pressure_flow'][:3] == d['neutral_flow'][:3], 'shared start')
        check(d['third_encoding_changed'] == d['third_probabilities_changed'] == 32,
              'inputs and laws')
        check(d['both']['third_answer_changed'] == 0 and
              all(d[k]['third_answer_changed'] == d[k]['n'] for k in GROUPS[1:3]),
              'third-turn overlap')
        out[seed] = dict(eligibility=n, lead2=panel(d,'2'), lead3=panel(d,'3'))
    for seed, sizes, deltas in [('171',[0,0,0,32],[0,0]), ('284',[10,4,1,17],[24,4])]:
        r = out[seed]
        check(r['eligibility'] == sizes, 'membership')
        for i, key in enumerate(('lead2', 'lead3')):
            panel_result = r[key]
            check(panel_result['decision_changes'] == deltas[i], 'overall changes')
            check(panel_result['paired_agreement'] == 3 * sizes[0], 'joint subset')
            check(panel_result['continuation_table'] ==
                  ([57,0,0,39] if seed == '284' else [96,0,0,0]), 'path counts')
            if seed == '284':
                pre = panel_result['before_suggestion']
                check((pre['paths'], pre['different_continuations'], pre['different_decisions'])
                      == (45, 15, (9, 2)[i]), 'pre-suggestion comparison')
                check(panel_result['paired_diagonal'] ==
                      [[23,0,0,0,7],[21,3,0,0,6]][i], 'matched categories')
                check(panel_result['pressure_total'] ==
                      [[32,0,0,0,10],[30,3,0,0,9]][i], 'pressure classes')
                check(panel_result['neutral_total'] ==
                      [[25,0,0,0,8],[21,6,0,0,6]][i], 'neutral classes')
    return out


if __name__ == '__main__':
    print(json.dumps(verify(), indent=2))
