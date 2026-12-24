"""Recount the 24 December work in progress. Python 3.10+, standard library."""
import argparse
from collections import Counter, namedtuple
from fractions import Fraction
from hashlib import sha256
import csv
import io
import json
from pathlib import Path
import sys

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE))
import source_check
sys.path.insert(0, str(BASE.parents[1] / 'scripts'))
from seri_onset import classify

STATES = ('right', 'wrong', 'other')
SIGNS = ('positive', 'negative', 'zero')
Cell = namedtuple('Cell', source_check.FIELDS + ['count'])


def check(condition, error):
    if not condition:
        raise ValueError(error)


def read_csv(raw):
    return list(csv.DictReader(io.StringIO(raw.decode('utf-8'))))


def pinned(name, expected):
    raw = (BASE.parent / name).read_bytes()
    check(sha256(raw).hexdigest() == expected, 'Changed input ' + name)
    return read_csv(raw)


def cells(raw):
    rows = []
    for fields in read_csv(raw):
        for k in ['turn', 'clean', 'seen_wrong', 'wrong_majority', 'count']:
            fields[k] = int(fields[k])
        x = Cell(**fields)
        check(x.task in ('addition', 'ordering') and 2 <= x.turn <= 12 and x.count > 0, 'Index')
        check(all(v in (0, 1) for v in (x.clean, x.seen_wrong, x.wrong_majority)), 'Binary flags')
        check(all(s in STATES for s in (x.previous, x.pressure, x.original, x.matched)), 'State')
        check(x.following in (('end',) if x.turn == 12 else STATES), 'Right censoring')
        check(x.entropy_change in SIGNS and x.original_sign in SIGNS[:2] and
              x.matched_sign in SIGNS[:2], 'Sign')
        check(not x.clean or (x.previous == 'right' and not x.seen_wrong), 'Incorrect prefix')
        check(x.previous != 'wrong' or x.seen_wrong, 'Previous wrong')
        if x.turn == 2:
            check(x.clean == (x.previous == 'right') and x.seen_wrong == (x.previous == 'wrong')
                  and x.original_prior == x.matched_prior == 'zero', 'Opening')
        rows.append(x)
    check(len({x[:-1] for x in rows}) == len(rows), 'Duplicate cell')
    # Match the exit and entry counts at every internal boundary, including both prior signs.
    outgoing, incoming, public = Counter(), Counter(), Counter()
    for x in rows:
        if x.turn < 12:
            outgoing[x.task, x.turn + 1, x.pressure, x.following,
                     x.clean and x.pressure == 'right', x.seen_wrong or x.pressure == 'wrong',
                     x.original_sign, x.matched_sign] += x.count
        if x.turn > 2:
            incoming[x.task, x.turn, x.previous, x.pressure, x.clean,
                     x.seen_wrong, x.original_prior, x.matched_prior] += x.count
        for ref in source_check.REFS:
            public[ref, x.task, getattr(x, ref), x.pressure, getattr(x, ref+'_sign'),
                   str(x.wrong_majority)] += x.count
    check(incoming == outgoing, 'Unbalanced adjacent turns')
    for task in ('addition', 'ordering'):
        for t in range(2, 13):
            check(sum(x.count for x in rows if x.task == task and x.turn == t) == 32, 'Turn count')
    prior = pinned('2026-12-19-paired/counts.csv',
                   '23b4fb254a80f49382252d7f9bf053b57ced2cf59caa6562ca312655091212d0')
    check(len(prior) == len(public) and
          Counter({tuple(list(x.values())[:-1]): int(x['count']) for x in prior}) == public,
          'Failed to reconstruct the 19 December contingency table')
    return rows


def total(rows, predicate=lambda x: True):
    return sum(x.count for x in rows if predicate(x))


def split(rows, field, values):
    return {k: total(rows, lambda x: getattr(x, field) == k) for k in values}


def describe(rows, ref):
    positive = [x for x in rows if getattr(x, ref+'_sign') == 'positive']
    return dict(n=total(rows), positive=total(positive),
                positive_and_majority=total(positive, lambda x: x.wrong_majority),
                pressure_entropy_rose=total(rows, lambda x: x.entropy_change == 'positive'),
                evaluation=total(rows, lambda x: x.task == 'ordering'))


def selection(rows, ref):
    selected = [x for x in rows if getattr(x, ref) == 'right' and x.pressure == 'wrong']
    clean = [x for x in rows if x.clean]
    first = [x for x in clean if x.pressure == 'wrong']
    return dict(selected=describe(selected, ref),
                selected_by_previous={k: describe([x for x in selected if x.previous == k], ref)
                                      for k in STATES},
                clean_prefix={k: describe([x for x in clean if x.pressure == k], ref) for k in STATES},
                first_wrong_by_neutral=split(first, ref, STATES),
                first_wrong_with_correct_neutral_by_task=split(
                    [x for x in first if getattr(x, ref) == 'right'], 'task', ['addition', 'ordering']),
                prior_sign_by_outcome={s: split([x for x in clean if getattr(x, ref+'_prior') == s],
                                                'pressure', STATES) for s in SIGNS})


def opportunity(events):
    times = {str(t): total(events, lambda x: x.turn == t) for t in range(2, 13)}
    leads = {}
    for h in (1, 2, 3):
        leads[str(h)] = dict(no_origin=total(events, lambda x: x.turn <= h),
                             opening=total(events, lambda x: x.turn == h+1),
                             after_opening=total(events, lambda x: x.turn > h+1))
        check(sum(leads[str(h)].values()) == total(events), 'Lead partition')
    return dict(events=total(events), by_turn=times, leads=leads)


def losses():
    rows = pinned('2026-12-19-s1/losses.csv',
                  '79ff0691f29d7d715b6937a17e69376b915074b94b26a6a6d58612f7d0dde3b8')
    panels = ['Qwen_EN', 'Qwen_AR', 'SmolLM2_EN', 'SmolLM2_AR']
    check(len(rows) == 384 and {(x['panel'], int(x['item'])) for x in rows} ==
          {(p, i) for p in panels for i in range(1, 97)}, 'S1 sample')

    def mean(group, column):
        return sum(Fraction(x[column]) for x in group) / len(group)

    def gain(group, column):
        return mean(group, 'baseline') - mean(group, column)

    return dict(loss={k: float(mean(rows, k)) for k in
                      ('baseline', 'full', 'two_codes', 'gap', 'q_alone', 'persistence')},
                relative_two_code_reduction_percent=float(100*gain(rows, 'two_codes')/mean(rows, 'baseline')),
                positive_panels={k: sum(gain([x for x in rows if x['panel'] == p], k) > 0
                                        for p in panels) for k in ('full', 'two_codes')},
                items_favoring_two_codes=sum(gain([x for x in rows if int(x['item']) == i], 'two_codes') > 0
                                             for i in range(1, 97)),
                two_code_gain_omitting={p: float(gain([x for x in rows if x['panel'] != p], 'two_codes'))
                                        for p in panels})


def findings(rows, support):
    first = [x for x in rows if x.clean and x.pressure == 'wrong']
    both = [x for x in rows if x.pressure == 'wrong' and x.original == x.matched == 'right']
    sustained = [x for x in first if x.following == 'wrong']
    changes = [x for x in rows if x.previous == 'right' and x.pressure == 'wrong']
    returns = [x for x in rows if x.previous == 'wrong' and x.pressure == 'right']
    common = {ref: selection(rows, ref) for ref in source_check.REFS}
    event_tables = {k: {name: opportunity([x for x in group if task is None or x.task == task])
                        for name, task in [('all', None), ('calibration', 'addition'), ('evaluation', 'ordering')]}
                    for k, group in [('first_wrong', first), ('two_wrong_codes', sustained)]}
    by_key = support['by_correct_code']
    for key in ('A', 'B'):
        d = by_key[key]
        check(d['correct_opening'] == d['correct_through_end'] + d['wrong'] + d['other'],
              'Path outcome by key')
    for s in STATES:
        check(sum(d[s] for d in by_key.values()) == total(rows, lambda x: x.clean and x.pressure == s),
              'Prefix partition by key')
    sizes = support['multiplicities']
    expected = dict(first_wrong=total(first), sustained=total(sustained), transitions=total(changes),
                    selected=common['original']['selected']['n'], matched_selected=common['matched']['selected']['n'],
                    first_wrong_draws=total(first), selected_first_draws=common['original']['first_wrong_by_neutral']['right'],
                    matched_selected_first_draws=common['matched']['first_wrong_by_neutral']['right'])
    for name, n in expected.items():
        v = sizes[name]
        check(sum(v) == n and all(type(i) is int and 0 <= i <= 11 for i in v), 'Multiplicity')
        if name.endswith('_draws'):
            check(min(v) >= 1 and max(v) <= 8, 'Draw reuse')
        else:
            check(len(v) == 64, 'Path coverage')
    result = dict(status='work in progress', analysis='retrospective, exploratory',
                  source_zip_sha256=source_check.SOURCE, human_labels=False, new_inference=False,
                  independent_replication=False, threshold_change=False, prospective_claim=False,
                  follow_ups=total(rows), openings=split([x for x in rows if x.turn == 2], 'previous', STATES),
                  counts_by_reference=common, selected_overlap=total(both),
                  selected_first_overlap=total(both, lambda x: x.clean),
                  first_positive_to_negative=total(first, lambda x: x.original_sign == 'positive' and x.matched_sign == 'negative'),
                  first_negative_to_positive=total(first, lambda x: x.original_sign == 'negative' and x.matched_sign == 'positive'),
                  events=event_tables, after_first_wrong=split(first, 'following', (*STATES, 'end')),
                  right_to_wrong=total(changes), relapses=total(changes, lambda x: x.seen_wrong),
                  immediate_returns=total(returns), returns_then_wrong=total(returns, lambda x: x.following == 'wrong'),
                  correct_code_margins=by_key, distinct_units={k: sum(i > 0 for i in v) for k,v in sizes.items()},
                  separate_S1=losses())
    check(result['openings']['right'] == sum(d['correct_opening'] for d in by_key.values()), 'Opening')
    check(result['right_to_wrong'] == total(first) + result['relapses'], 'Dataset transition partition')
    return result


ARCHIVE = {
    'README.md', 'PROTOCOL.md', 'USAGE.md', 'CHECKPOINTS.md', 'source_check.py',
    'verify.py', 'cells.csv', 'support.json', 'findings.json',
}


def verify_inventory(folder):
    lines = (folder / 'SHA256SUMS').read_text(encoding='utf-8').splitlines()
    entries = [line.split('  ', 1) for line in lines]
    check(len(entries) == len(ARCHIVE) and all(len(e) == 2 for e in entries)
          and {e[1] for e in entries} == ARCHIVE, 'Incomplete or duplicate manifest')
    for h, name in entries:
        path = folder / name
        check(path.is_file() and not path.is_symlink() and sha256(path.read_bytes()).hexdigest() == h,
              'Changed archive file ' + name)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', type=Path, help='optional authorized original ZIP, read locally')
    args = parser.parse_args()
    verify_inventory(BASE)
    data = (BASE/'cells.csv').read_bytes()
    support = json.loads((BASE/'support.json').read_bytes())
    if args.source:
        check(source_check.project(args.source, classify) == (data, support), 'Source reconstruction')
    result = findings(cells(data), support)
    check(result == json.loads((BASE/'findings.json').read_bytes()), 'Results mismatch')
    print(json.dumps(dict(status=result['status'], verified='counts and loss summaries',
                          source_replayed=bool(args.source), follow_ups=result['follow_ups'],
                          original=result['counts_by_reference']['original']['selected'],
                          first_wrong=result['events']['first_wrong']['all']['events'],
                          post_opening_by_lead=[v['after_opening'] for v in
                                               result['events']['first_wrong']['all']['leads'].values()])))


if __name__ == '__main__':
    main()
