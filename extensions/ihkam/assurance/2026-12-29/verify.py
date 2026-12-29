"""Compare two offline working copies. No writes, network calls or project imports."""
from pathlib import Path
import sys, hashlib, json
NAMES={'README.md','ASSESSMENT.md','verify.py','status.json'}
def require(b):
    if not b:raise SystemExit('HOLD. Review the two public revisions, files and evidence before relying on them.')
def read(root,name):
    p=root/name
    require(p.is_file() and p.resolve()==p)
    return p.read_bytes()
def bundle(root):
    require(root.is_dir() and root.resolve()==root and {p.name for p in root.iterdir()}==NAMES|{'SHA256SUMS'})
    values={p:read(root,p) for p in NAMES|{'SHA256SUMS'}}
    rows=[ln.split('  ',1) for ln in values['SHA256SUMS'].decode().splitlines()]
    require(len(rows)==len(NAMES) and {n:h for h,n in rows}=={n:hashlib.sha256(values[n]).hexdigest() for n in NAMES})
    return values
def main(s,l):
    a=s/'extensions/ihkam'
    b=l/'reference'
    data=bundle(a/'assurance/2026-12-29')
    require(data==bundle(l/'assurance/2026-12-29'))
    d=json.loads(data['status.json'])
    require(d['state']=='hold' and d['as_of']=='2026-12-29' and d['outside_assessment']=='pending'
            and d['archive_trial']['permanent_owner_recovery']=='unverified'
            and d['protected_comparisons_pending']==8 and d['network']['actual_deployment']=='untested'
            and all(d[k] is False for k in ['automatic_adoption','launch_authorized',
                'public_export_from_restricted_sources','external_testing_open']))
    required=d['paired_public_evidence']
    require(set(required)=={'results.json','metadata.jsonld'})
    for n,blob in required.items():
        raw=read(a,'review/'+n)
        require(raw==read(b,'review/'+n))
        # Git object identity. The package inventories use SHA-256.
        require(hashlib.sha1(b'blob %d\0'%len(raw)+raw,usedforsecurity=False).hexdigest()==blob)
    rec=json.loads(read(a,'review/results.json'))
    require(rec['protected_comparisons']==dict(held=8,adjudicated=0) and
        all(rec[k] is False for k in ('independent_validation','raw_inputs_public',
            'external_testing_open','seri_scoring_changed','protected_semantics_used')))
    print('Matched public review, results and metadata. Scientific and release holds remain.')
if __name__=='__main__':
    if len(sys.argv)!=3:raise SystemExit('Use verify.py SERI_ROOT IHKAM_LANG_ROOT')
    main(*(Path(p).resolve() for p in sys.argv[1:]))

