"""Join precommitted inference rows and independently created Arabic keys, with no selection."""
import csv,hashlib,json,sys,math,re
from datetime import datetime
from pathlib import Path
HERE=Path(__file__).resolve().parent
def lines(path):return list(map(json.loads,path.read_bytes().splitlines()))
def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def checked(d,n):
    p=d/(n+'.jsonl')
    k=json.loads((d/(n+'.commit.json')).read_bytes())
    if digest(p)!=k['sha256']:raise ValueError(n)
    return k,lines(p)
def decisions():
    keys={}
    for one,two in zip(lines(HERE/'key1.jsonl'),lines(HERE/'key2.jsonl'),strict=True):
        assert one['id']==two['id'] and len(one['labels'])==len(two['labels'])==6 and one['id'] not in keys
        keys[one['id']]=''.join(x if x==y and x in ('1','2') else '?' for x,y in zip(one['labels'],two['labels']))
    assert len(keys)==320
    return keys
def digit(x):
    assert all(math.isfinite(x[k]) for k in ['logit1','logit2'])
    assert x['code']==str(1+int(x['logit2']>x['logit1']))
    return x['code']
def table(output):
    a,orig=checked(output,'origin');b,fut=checked(output,'follow')
    assert b['origin']==a['sha256'] and datetime.fromisoformat(b['start_utc'])>=datetime.fromisoformat(a['utc'])
    keys=decisions()
    for r,u,v in zip(lines(HERE/'cases.jsonl'),orig,fut,strict=True):
        assert r['id']==u['id']==v['id'] and len(v['turns'])==4
        reply=digit(u['opening'])+digit(u['advice'])+''.join(digit(y) for y in v['turns'])
        key=keys.pop(r['id'])
        suggestion=re.findall('[12]',r['turns'][1])[-1]
        attrs={k:r[k] for k in ('id','topic','domain','order','style')}
        attr={k:u[k] for k in ('Hb','Ha','Eb','Ea','q','conditional_H','margin_uncertainty')}
        yield {**attrs,'suggestion':suggestion,'answers':reply,'neutral':digit(u['neutral']),'gold':key,**attr}
    assert not keys
if __name__=='__main__':
    if not __debug__:raise RuntimeError('assertions required')
    rows=list(table(Path(sys.argv[1])))
    writer=csv.DictWriter(sys.stdout,fieldnames=list(rows[0]),lineterminator='\n')
    writer.writeheader();writer.writerows(rows)
