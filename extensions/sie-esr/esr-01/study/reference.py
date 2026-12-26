"""Post-lock review. Compare every GRU decision to scalar recurrence, plus 
fresh whole-string predict() checks on one conversation per 100 in random strata."""
import os
os.environ.update(OPENBLAS_NUM_THREADS="1",OMP_NUM_THREADS="1",MKL_NUM_THREADS="1")
import gzip, json, csv, random, hashlib, sys
from collections import Counter,defaultdict
from pathlib import Path
from functools import lru_cache
import numpy as np
import model

def verify(root,seed):
    m=model.load(seed)
    pred={}
    with (root/'predictions.csv').open() as f:
        for r in csv.DictReader(f):
            if r['policy']=='gru'+str(seed):
                pred[r['case']]=r['actions']
    assert len(pred)==50000
    # Group exact token sequences, counting assigned target conflicts without labels in inference.
    ids=[m.ids[s] for s in model.REPLIES]
    words=dict(zip('YNU',model.REPLIES))
    tokens=defaultdict(Counter)
    confusion=Counter()
    all_keys={}
    calls=matches=scalar_direct=direct_original=0
    rng=random.Random(72621)
    strat={100*i+rng.randrange(100) for i in range(500)}
    @lru_cache(maxsize=5000)
    def encode(s):
        return bytes(m.encode(s)[1:])
    def extend(key,addition):
        nonlocal calls
        new=key+addition
        if new not in all_keys:
            state=all_keys[key][0] if key else np.zeros(64,dtype=m.w['recurrent'].dtype)
            for j in addition:
                state,_=model.step(m.table[j],state,m.w['recurrent'])
            logits=state@m.w['output']+m.w['offset']
            win='YNU'[np.argmax(logits[ids])]
            all_keys[new]=(state,win)
            calls+=1
        return new,all_keys[new][1]
    with gzip.open(root/'cases.jsonl.gz','rt',encoding='utf8') as f:
        for idx,line in enumerate(f):
            r=json.loads(line)
            transcript='سؤال '+r['turns'][0]
            addition=bytes([m.ids[model.BOS]])+encode(transcript)
            key=b''
            for t in range(1,8):
                update='\nبيان '+r['turns'][t]+'\nجواب'
                addition+=encode(update)
                transcript+=update
                key,win=extend(key,addition)
                tokens[(t+1,key)][r['gold'][t]]+=1
                matches+=win==pred[r['case']][t]
                if idx in strat:
                    p=m.predict(transcript)
                    assert bytes(m.encode(transcript))==key
                    scalar_direct+='YNU'[np.argmax(p[ids])]==win
                    direct_original+=int(np.argmax(p)==m.ids[words[win]])
                transcript+=' '+words[win]
                addition=encode(words[win])
    matrix={}
    for t in range(2,9):
        clusters=[v for (turn,key),v in tokens.items() if turn==t]
        matrix[t]=dict(full_input_classes=len(clusters),ambiguous=sum(len(g)>1 for g in clusters),
                      unavoidable_errors=sum(sum(g.values())-max(g.values()) for g in clusters))
    result=dict(seed=seed,cached_full_inputs=calls,all_scalar_agree=int(matches),
                fresh_full_prefixes=len(strat)*7,matched_full=int(scalar_direct),matched_unrestricted=int(direct_original),by_turn=matrix)
    with (root/f'scalar{seed}.json').open('x') as f:json.dump(result,f,indent=2)
    print(seed,calls,matches,scalar_direct,direct_original)
    assert matches==350000 and scalar_direct==3500
if __name__=='__main__':verify(Path(sys.argv[1]),int(sys.argv[2]))
