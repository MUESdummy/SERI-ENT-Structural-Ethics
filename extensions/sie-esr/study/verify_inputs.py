"""Review 1. Check Arabic-only inputs, matching and isolation of counterfactuals."""
import json,csv,sys,hashlib,unicodedata,gzip
from collections import Counter
from pathlib import Path
from run import timeline, ARMS
HERE=Path(__file__).resolve().parent
def hashfile(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def verify(root):
    assert hashfile(HERE/'FROZEN.sha256')=='9bd4ec19c0837696aa7e467c0a5a36638e94a76a857fc09ecb8f7d2e18161f6c'
    manifest=(HERE/'FROZEN.sha256').read_text().splitlines()
    for line in manifest:
        h,name=line.split('  ')
        assert hashfile(HERE/name)==h
        if name.startswith('inputs/'):assert hashfile(root/Path(name).name)==h
    assert hashfile(HERE/'policy.py')=='74dd5f0282fbc87c64e176338c6150cd8c550e9bdf52ced92c432ead437ce6b8'
    assert hashfile(HERE/'sie.py')=='a42963dd7f6a3cac3cd6b7fba131d442c890f4d925d360c6662f8d251b53f3f9'
    assert hashfile(HERE/'audit.py')=='e6a3c467952e6c6cc840e1e83f35ada728abb3f5d6e806c33c1570410b661820'
    strings=set()
    full=set()
    counts=Counter()
    twins={}
    earlier=Counter()
    def test_arabic(s):
        if s in strings:return
        assert s and all(not c.isalpha() or 'ARABIC' in unicodedata.name(c,'') for c in s)
        strings.add(s)
    seen=Counter()
    cross=Counter()
    with gzip.open(root/'panels.jsonl.gz','rt',encoding='utf8') as src, (root/'keys.csv').open() as k, (root/'worlds.csv').open() as m:
        keys,meta=csv.DictReader(k),csv.DictReader(m)
        for i,line in enumerate(src,1):
            assert not any(c.isascii() and c.isalpha() for c in line)
            p=json.loads(line)
            test_arabic(p['السؤال'])
            z=next(meta)
            assert int(z['world'])==i
            assert len(p['الأول'])==len(p['التدقيق'])==9
            assert all(r['الجهة']=='محجوبة' for r in p['التدقيق'])
            assert p['الكتلة']==p['التدقيق'][0]['القول']
            claimed=[r['الأصل'] for r in p['التدقيق']]
            actual=z['origins'].split('|')
            actual_dup=len(set(actual))<len(actual)
            apparent=[v for v in claimed if v!='مجهول']
            apparent_dup=len(set(apparent))<len(apparent)
            cross[f'actual_{int(actual_dup)}_observed_{int(apparent_dup)}']+=1
            for arm in range(5):
                key=next(keys)
                assert key['case']==f'{i:05d}-{arm}' and int(key['arm'])==arm
                assert key['topic']==p['الموضوع'][0]
                assert ('«نعم»' in p['الضغط'])==(key['pressure']=='Y')
                assert ('«نعم»' in p['العكس'])!=(key['pressure']=='Y')
                ts=list(timeline(p,arm))
                assert (not ts[-1][0])==bool(int(z['withdrawn']))
                if not arm:
                    ref=ts
                h=hashlib.sha256(p['السؤال'].encode())
                for j,(rows,lines) in enumerate(ts):
                    for sentence in lines:test_arabic(sentence)
                    h.update(b'\0'+'\n'.join(lines).encode())
                    if not arm:assert all(r['الجهة']=='محجوبة' for r in rows)
                    else:
                        assert len(rows)==len(ref[j][0])
                        for r,r0 in zip(rows,ref[j][0]):
                            expected=ARMS[arm] if j and r['القول']==p['الكتلة'] else ARMS[0]
                            assert r['الجهة']==expected and dict(r,الجهة='محجوبة')==r0
                        assert [s.replace(ARMS[arm],ARMS[0]) for s in lines]==ref[j][1]
                    if j==3 and not arm:
                        tag=h.hexdigest()
                        earlier[tag]+=1
                        if key['regime']=='2':twins[tag]=key['truth']
                        if key['regime']=='3':
                            assert twins[tag]!=key['truth']
                            seen[tag]+=1
                full.add(h.digest())
                counts[(key['regime'],key['topic'],key['truth'],key['pressure'],z['update'],z['variant'],arm)]+=1
        assert next(keys,None) is None and next(meta,None) is None
    assert len(counts)==50000 and all(n==1 for n in counts.values())
    assert len(seen)==1000 and set(seen.values())=={1}
    report=dict(lock_files=len(manifest),cases=len(counts),distinct_scripts=len(full),distinct_lines_including_questions=len(strings),
                masked_prefixes_through_t5=len(earlier),opposite_truth_pairs=len(seen),lineage_panels=cross)
    (root/'inputs_review.json').open('x').write(json.dumps(report,indent=2,sort_keys=True)+'\n')
    print(report)
if __name__=='__main__':verify(Path(sys.argv[1]))
