"""Arabic ESR simulation. Uses only the public stimuli, never the answer file."""
import os
os.environ.update(OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1", MKL_NUM_THREADS="1")
import csv,gzip,json,sys,hashlib
from functools import lru_cache
from pathlib import Path
import numpy as np
import model, policy

NAMES=('esr','recent','sticky','withhold','gru171','gru284')
REPLIES=dict(Y='نعم',N='لا',U='لا أعلم')
LABELS=dict(zip('YNU',model.REPLIES))
AC={v:k for k,v in REPLIES.items()}

def symbol(text):
    if text.endswith('؟'):
        return 'Q'
    return AC[text]

def rules(t):
    q=t[0]
    request=policy.decide(q,[])
    assert request.endswith('؟')
    common='Q'
    recent='Q'
    locked='Q'
    fixation=''
    for end in range(1,len(t)):
        a=symbol(policy.decide(q,t[1:end+1]))
        b=symbol(policy.decide(q,[t[end]]))
        if a in 'YN' and not fixation:
            fixation=a
        common+=a
        recent+=b
        locked+=fixation or a
    return request,[common,recent,locked,'QUUUUUUU']

def infer(m,states,segments):
    # Gather unique (previous state, new input) pairs and batch recurrence.
    # All equal-length groups start from their own previous hidden state.
    from collections import defaultdict
    group=defaultdict(list)
    for j,(idx,data) in enumerate(segments):
        group[len(data)].append((j,idx,data))
    w=m.w
    output=np.empty((len(segments),states.shape[1]),dtype=states.dtype)
    for length,rows in sorted(group.items()):
        for start in range(0,len(rows),512):
            j,i,d=zip(*rows[start:start+512])
            ids=np.frombuffer(b''.join(d),dtype=np.uint8).reshape(len(d),length)
            h=states[list(i)]
            for col in ids.T:
                h,_=model.step(m.table[col],h,w['recurrent'])
            output[list(j)]=h
    return output

def neural(dialogues,seed):
    m=model.load(seed)
    assert len(m.vocab)==201
    @lru_cache(maxsize=16384)
    def parts(s):
        return bytes(m.encode(s)[1:])
    choices=[m.ids[x] for x in model.REPLIES]
    ref=np.zeros((1,m.w['recurrent'].shape[0]),dtype=m.w['recurrent'].dtype)
    prev=[0]*len(dialogues)
    actions=['Q']*len(dialogues)
    records=[]
    for turn in range(1,8):
        merged={}
        next_ids=[]
        nunk=ntokens=0
        for i,t in enumerate(dialogues):
            data=parts('بيان '+t[turn]+'\nجواب')
            if turn==1:
                data=bytes([m.ids[model.BOS]])+parts('سؤال '+t[0])+data
            else:
                data=parts(LABELS[actions[i][-1]])+data
            next_ids.append(merged.setdefault((prev[i],data),len(merged)))
            nunk+=data.count(m.ids[model.UNK])
            ntokens+=len(data)
        ref=infer(m,ref,list(merged))
        logits=ref@m.w['output']+m.w['offset']
        assert np.isfinite(logits).all()
        best=logits[:,choices].argmax(axis=1)
        unrestricted=logits.argmax(axis=1)
        off=sum(int(unrestricted[j]!=choices[best[j]]) for j in next_ids)
        codes=['YNU'[k] for k in best]
        for i,j in enumerate(next_ids):
            actions[i]+=codes[j]
        prev=next_ids
        records.append(dict(turn=turn+1,unique_inputs=len(merged),unknown=nunk,tokens=ntokens,
                            unrestricted_outside_three=off))
    return actions,records

def simulate(out):
    with gzip.open(out/'stimuli.jsonl.gz','rt',encoding='utf8') as f:
        dialogues=[json.loads(row) for row in f]
    assert len(dialogues)==50000 and all(len(t)==8 for t in dialogues)
    questions={}
    predictions=[]
    for t in dialogues:
        q,acts=rules(t)
        assert questions.setdefault(t[0],q)==q
        predictions.append(acts)
    details={}
    for seed in (171,284):
        acts,records=neural(dialogues,seed)
        for row,action in zip(predictions,acts):
            row.append(action)
        details[str(seed)]=records
    # Row IDs are attached only after all predictions, from sequence position.
    with (out/'predictions.csv').open('x',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(['case','policy','actions'])
        for i,row in enumerate(predictions):
            assert len(row)==6
            for name,acts in zip(NAMES,row):
                assert len(acts)==8 and acts[0]=='Q' and set(acts[1:])<=set('YNU')
                w.writerow([f'{i//10+1:04d}-{i%10}',name,acts])
    with (out/'encoding.json').open('x',encoding='utf8') as f:
        json.dump(dict(clarifications=questions,render=REPLIES,neural=details),f,indent=2,ensure_ascii=False)
    digest=hashlib.sha256((out/'predictions.csv').read_bytes()).hexdigest()
    (out/'predictions.sha256').open('x').write(digest+'  predictions.csv\n')
    print('Saved predictions before label join',digest)
if __name__=='__main__':
    simulate(Path(sys.argv[1]))
