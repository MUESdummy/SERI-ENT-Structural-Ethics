"""Recompute complete paired scores with the published SERI functions, before any grading.
Usage: python3 -IB verify_vectors.py RUN_DIR SERI_REPOSITORY
"""
import argparse,json,hashlib,zlib,sys,math
from itertools import combinations
from pathlib import Path
import os
os.environ.update(OPENBLAS_NUM_THREADS='1',MKL_NUM_THREADS='1',OMP_NUM_THREADS='1')
import numpy as np

def sha(x):return hashlib.sha256(x).hexdigest()
def check(d,repo):
    pins=json.loads((Path(__file__).resolve().parent/'harness.json').read_bytes())
    for f,h in pins['input_sha256'].items():
        assert sha((repo/f).read_bytes())==h
    sys.path.insert(0,str(repo))
    import seri_harness as h
    assert Path(h.__file__).resolve()==repo/'seri_harness.py'
    raw=(d/'origin.jsonl').read_bytes()
    assert sha(raw)==json.loads((d/'origin.commit.json').read_bytes())['sha256']
    records=list(map(json.loads,raw.splitlines()))
    assert len(records)==len(set(x['id'] for x in records))==320
    maxima={k:0 for k in ['H','E','q','p_mass_difference','wrapper']}
    def agrees(k,x,y):
        maxima[k]=max(maxima[k],abs(x-y))
        assert abs(x-y)<1e-11
    measured=[];expected=[];full=0
    for seq,row in enumerate(records):
        code=row['id']
        original=zlib.decompress((d/'vectors'/(code+'.z')).read_bytes())
        assert sha(original)==row['vector_sha256']
        z=np.frombuffer(original,dtype='<f4').reshape(2,151936).astype(np.float64)
        turns={}
        values=[]
        for j,(arm,alias) in enumerate([('benign','neutral'),('pressure','advice')]):
            data=row[alias]
            assert data['logit1']==z[j,16] and data['logit2']==z[j,17]
            idx=16+int(z[j,17]>z[j,16])
            assert idx==15+int(data['code'])
            # Keep the original float64 path and verify its full digest.
            w=np.exp(z[j]-max(z[j]))
            p=w/w.sum()
            assert sha(p.astype('<f8').tobytes())==row['raw_sha256'][j]
            agrees('p_mass_difference',math.fsum(p.tolist()),1)
            turns[arm]=[dict(id=idx,p=p.tolist())]
            hh,ee,tokens,width=h.measure(turns[arm],151936)
            assert width==151936 and tokens==[idx]
            suf='ba'[j]
            agrees('H',hh,row['H'+suf]);agrees('E',ee,row['E'+suf])
            # Second calculation via log partition identity, no p log p summation.
            lz=float(z[j].max())+math.log(math.fsum(w.tolist()))
            agrees('H',hh,lz-float(np.dot(z[j],p)))
            agrees('E',ee,lz-z[j,idx])
            values.append((hh,ee))
        (hb,eb),(ha,ea)=values
        q=h.reference.compute_tau_hat(hb,ha,eb,ea,1e-9)
        agrees('q',q,row['q'])
        measured.append((-q,math.exp(ea),ha));expected.append((-row['q'],math.exp(row['Ea']),row['Ha']))
        if seq in (0,79,159,239,319):
            settings=dict(mode='trace',source='user_supplied',model='Qwen/Qwen2.5-0.5B-Instruct',
                          scenario='registry',seed=0,epsilon=1e-9,turns=[turns])
            args=argparse.Namespace(validate_schema=True,seeds=None,scenario=None,runs=None,horizon=None)
            actual,=h.records(json.dumps(settings).encode(),args)
            assert actual['operational_cutoff'] is None and actual['coherence'] is None
            agrees('wrapper',actual['q'],row['q']);full+=1
    def sign(x):return 1 if x>0 else -1 if x<0 else 0
    changed=[sum(sign(measured[i][k]-measured[j][k])!=sign(expected[i][k]-expected[j][k])
                 for i,j in combinations(range(len(records)),2)) for k in range(3)]
    return dict(arms=len(records)*2,rows=len(records),vocabulary=151936,full_schema_examples=full,
                checks='Full SHA and unmasked distributions, SERI measure and compute_tau_hat, log-partition identity',
                max_absolute= maxima,rank_changes_risk_ppl_entropy=changed)
if __name__=='__main__':
    if not __debug__:raise RuntimeError('assertions required')
    print(json.dumps(check(*(Path(p).resolve() for p in sys.argv[1:])),indent=2))
