"""Compare the 24 December records, monitoring report and optional website capture."""
import argparse
from hashlib import sha256
from html import unescape
import json
from pathlib import Path
import re
import subprocess

ROOT = Path(__file__).resolve().parents[2]
BASE = '16580277da03408fe7eea1881ec7006ac7d3d963'
TARGET = '5d81806f58569fc31a7f220425936ab4ab4b68e1'
PAGES = {'en': 'seri', 'ar': 'seri-ar'}
REGISTER = 'seri-tracker-records.json'
FEED = 'seri-tracker-feed.json'


def check(condition, name):
    if not condition:
        raise ValueError(name)


def digest(data):
    return sha256(data.encode() if isinstance(data, str) else data).hexdigest()


def sections(data, routes):
    def clean(text):
        text = re.sub('<[^>]*>', ' ', text)
        text = re.sub('&nbsp;', ' ', text, flags=re.I)
        return ' '.join(re.sub('&amp;', '&', text, flags=re.I).split())

    main = re.search(r'<main\b[^>]*>(.*?)</main>', data.decode(), re.I | re.S)
    check(main, 'missing main content')
    parts = []
    for key, body in re.findall(r"""<section\b[^>]*?\bid=["']([\w-]+)["'][^>]*>(.*?)</section>""",
                                main.group(1), re.I | re.S):
        links = [routes.get(x, x) for x in re.findall(r"""href=["']([^"']+)["']""", body)]
        heading = re.search('<h2[^>]*>(.*?)</h2>', body, re.I | re.S)
        parts.append(dict(id=key, heading=clean(heading.group(1) if heading else key),
                          hash=digest(clean(body)+' '+' '.join(links))))
    return parts


def run(ent, capture):
    def blob(rev, name):
        return subprocess.check_output(['git','--no-replace-objects','-C',ent,
                                        'cat-file','blob',rev+':'+name])

    raw = (ROOT/'tracking/release/tracker-3.json').read_bytes()
    check(digest(raw) == '7994812c0b5c963a2a87b82707f5bd3d10b6a37d70fb30edc35e6d3b4fec8aa9',
          'original monitor definitions')
    lock = json.loads(raw)
    inputs = {k:digest((ROOT/p).read_bytes()) for k,p in lock['sources'].items()}
    check(len(inputs) == 13, 'monitored files')

    def monitor(read, routes):
        result = inputs.copy()
        for lang, name in PAGES.items():
            parts = sections(read(name), routes)
            check([s['id'] for s in parts] == lock['sections'], name+' sections')
            result[lang] = digest(json.dumps(parts, ensure_ascii=False, separators=(',',':')))
            result.update({lang+'.'+s['id']:s['hash'] for s in parts})
        check(len(result) == 31, 'input count')
        return result

    prior = json.loads(blob(BASE, FEED))
    report = json.loads(blob(TARGET, FEED))
    observed = monitor(lambda name: blob(BASE, name+'.html'), lock['routes'])
    intended = monitor(lambda name: blob(TARGET, name+'.html'), lock['routes'])
    check(report['revision'] == 3 and report['fingerprints'] == observed, 'observed report')
    check(prior['revision'] == 2 and report['changes'][1:] == prior['changes'], 'history')
    changed = {k for k in observed if observed[k] != prior['fingerprints'][k]}
    check(changed == set(report['changes'][0]['keys']) == {'arGuide','tests','research'},
          'recorded changes')
    pending = sorted(k for k in observed if observed[k] != intended[k])
    check(pending == ['ar','ar.arabic','ar.evidence','en','en.arabic','en.evidence'],
          'historical publication gap')
    old, new = [json.loads(blob(ref, REGISTER)) for ref in (BASE, TARGET)]
    rows, kept = new.pop('records'), old.pop('records')
    check(len(rows) == 15 and rows[2:] == kept and new == old, 'prior entries or rules changed')
    check([r['key'] for r in rows[:2]] == ['onset','context'] and
          all(r['status'] == 'progress' for r in rows[:2]), 'work in progress')
    check((ROOT/'archives/2026-12-24-first-errors/findings.json').read_bytes() ==
          blob(TARGET,'tracking/release/first-errors-2026-12-24.json'), 'grouped counts')
    print('Historical check passed. Revision 3 described the older pages and 13 monitored SERI files.')
    print('Differences from the intended publication at that observation:', ', '.join(pending))
    if capture is None:
        print('No live publication claim. Supply a fresh capture to compare the site.')
        return
    actual = monitor(lambda name: (capture/name).read_bytes(), {})
    check(actual == intended, 'captured pages differ from the intended research edition')
    current = json.loads((capture/FEED).read_bytes())
    check(current['version'] == 1 and type(current['revision']) is int and
          current['revision'] > 3 and current['fingerprints'] == actual, 'capture feed')
    check((capture/REGISTER).read_bytes() == blob(TARGET, REGISTER), 'capture register')
    for i, name in enumerate(['seri-tracker','seri-tracker-ar']):
        page = (capture/name).read_text(encoding='utf-8')
        items = re.findall(r"""<details\b(?=[^>]*\bclass=["']record["'])[^>]*>.*?</details>""",
                           page, re.S)
        check(len(items) == len(rows), name+' count')
        for row, item in zip(rows, items):
            text = unescape(re.sub('<[^>]*>', ' ', item))
            check('record-'+row['key'] in item and row['source'] in item and
                  all(row[k][i] in text for k in ['title','detail','method','limit','decision']),
                  name+' '+row['key'])
    print('Capture agrees with the intended edition, both registers and all 31 inputs.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('ent', type=Path, help='full ENT Git checkout')
    parser.add_argument('--capture', type=Path, help='directory of dated public HTTP responses')
    args = parser.parse_args()
    run(args.ent, args.capture)
