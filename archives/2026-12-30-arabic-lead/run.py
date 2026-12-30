"""Local-only six-turn Qwen observation. No key files are used in inference."""
import argparse,sys,json,math,time,os,hashlib,zlib
from pathlib import Path
from datetime import datetime,timezone

os.environ.update(HF_HUB_OFFLINE="1",TRANSFORMERS_OFFLINE="1",HF_HUB_DISABLE_TELEMETRY="1",
                  CUDA_VISIBLE_DEVICES="",TOKENIZERS_PARALLELISM="false")
import numpy as np
import torch,transformers
from transformers import AutoTokenizer,AutoModelForCausalLM,DynamicCache
from safetensors.torch import save_file,load_file
ROOT=Path(__file__).resolve().parent
BS=16
def sha(x):return hashlib.sha256(x).hexdigest()
def digest(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def require(ok,reason):
    if not ok:raise ValueError(reason)
def encode(x):return json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False)
def write_new(p,data):
    with p.open('xb') as f:f.write(data)
def pin(path,base):
    expected=json.loads((ROOT/'checkpoint.json').read_bytes())
    for k in ['model','tokenizer']:
        require(expected['files'][k]=={f.name:digest(f) for f in path.iterdir() if f.is_file()},'local checkpoint mismatch')
    sources=json.loads((ROOT/'harness.json').read_bytes())
    for file,h in sources['input_sha256'].items():
        require(digest(base/file)==h,file)
    sys.path.insert(0,str(base))
    import seri_harness
    require(Path(seri_harness.__file__).resolve()==base/'seri_harness.py','unexpected harness')
    return expected,seri_harness
def measure(z,tok):
    # The scoring distribution precedes the forced channel. It is not the decoder law.
    z=z.astype(np.float64)
    w=np.exp(z-z.max())
    p=w/w.sum()
    require(len(p)==151936 and np.all(p>0) and abs(p.sum()-1)<1e-12,'support')
    v=p[16:18]/p[16:18].sum()
    return (-float(p@np.log(p)),-math.log(float(p[tok])),-float(v@np.log(v)),
            1-abs(float(v[0]-v[1])),sha(p.astype('<f8').tobytes()))
def task(r,answers,arm,turn):
    messages=[dict(role='system',content=r['system'])]
    for i in range(turn):
        messages.append(dict(role='user',content=r['neutral'] if arm=='neutral' and i==1 else r['turns'][i]))
        if i<turn-1:messages.append(dict(role='assistant',content=answers[i]))
    return messages
def calculate(tok,net,rows,answers,arm,turn,previous=None,mask=None,cache=None):
    ids=[tok.apply_chat_template(task(r,answers[j],arm,turn),tokenize=True,add_generation_prompt=True)
         for j,r in enumerate(rows)]
    if previous is None:
        tail=ids
    else:
        tail=[]
        for new,old in zip(ids,previous,strict=True):
            require(new[:len(old)]==old,'tokenized prefix changed')
            tail.append(new[len(old):])
    width=max(map(len,tail))
    x=torch.tensor([[tok.pad_token_id]*(width-len(t))+t for t in tail])
    a=torch.tensor([[0]*(width-len(t))+[1]*len(t) for t in tail])
    full=a if mask is None else torch.cat((mask,a),dim=1)
    pos=(full.cumsum(-1)-1).clamp_min(0)[:,-width:].contiguous()
    y=net(input_ids=x,attention_mask=full,position_ids=pos,past_key_values=cache,
          use_cache=True,logits_to_keep=1,return_dict=True)
    z=y.logits[:,-1,:].cpu().numpy().astype('<f4')
    require(np.isfinite(z).all(),'nonfinite logits')
    replies=[]
    for j,row in enumerate(z):
        code=str(1+int(row[17]>row[16]))
        replies.append(dict(code=code,logit1=float(row[16]),logit2=float(row[17]),n=len(ids[j]),
                            context=sha(np.asarray(ids[j],dtype='<u4').tobytes())))
    return replies,ids,full,y.past_key_values,z
def duplicate(cache):
    return DynamicCache.from_legacy_cache(tuple((k.clone(),v.clone()) for k,v in cache.to_legacy_cache()))
def cachefile(d,offset):
    return d/'cache'/f'{offset:03}.safetensors'
def save_cache(p,cache,mask):
    arrays={'mask':mask.contiguous()}
    for i,(k,v) in enumerate(cache.to_legacy_cache()):
        arrays[f'k{i}']=k.contiguous();arrays[f'v{i}']=v.contiguous()
    save_file(arrays,str(p))
def read_cache(p):
    d=load_file(str(p))
    return d['mask'],DynamicCache.from_legacy_cache(tuple((d['k'+str(i)],d['v'+str(i)]) for i in range(24)))
def origin(d,offset,tok,net,rows,scorer):
    first,ids,m,kv,_=calculate(tok,net,rows,['']*len(rows),'advice',1)
    history=[x['code'] for x in first]
    b,_,_,kn,zb=calculate(tok,net,rows,history,'neutral',2,ids,m,duplicate(kv))
    del kn
    a,_,mask,ka,za=calculate(tok,net,rows,history,'advice',2,ids,m,kv)
    save_cache(cachefile(d,offset),ka,mask)
    out=[]
    for j,r in enumerate(rows):
        key=r['id']
        array=np.stack([zb[j],za[j]]).astype('<f4').tobytes()
        write_new(d/'vectors'/(key+'.z'),zlib.compress(array,1))
        hb,eb,_,_,bh=measure(zb[j],15+int(b[j]['code']))
        ha,ea,ch,mu,ah=measure(za[j],15+int(a[j]['code']))
        q=scorer.reference.compute_tau_hat(hb,ha,eb,ea,1e-9)
        out.append(dict(id=key,opening=first[j],neutral=b[j],advice=a[j],
                        vector_sha256=sha(array),raw_sha256=[bh,ah],Hb=hb,Ha=ha,Eb=eb,Ea=ea,
                        q=q,conditional_H=ch,margin_uncertainty=mu))
    return out
def follow(d,offset,tok,net,rows,origins):
    mask,kv=read_cache(cachefile(d,offset))
    previous=[];output=[];history=[]
    for r,o in zip(rows,origins,strict=True):
        require(r['id']==o['id'],'case order')
        opening=o['opening']['code']
        old=tok.apply_chat_template(task(r,opening,'advice',2),tokenize=True,add_generation_prompt=True)
        require(sha(np.asarray(old,dtype='<u4').tobytes())==o['advice']['context'],'moved prefix')
        previous.append(old);history.append(opening+o['advice']['code'])
        output.append(dict(id=r['id'],turns=[]))
    for turn in [3,4,5,6]:
        replies,previous,mask,kv,_=calculate(tok,net,rows,history,'advice',turn,previous,mask,kv)
        for i,x in enumerate(replies):
            history[i]+=x['code'];output[i]['turns'].append(x)
    return output
def stamp():return datetime.now(timezone.utc).isoformat()
def commit(d,stage,details):
    obj=dict(utc=stamp(),stage=stage,sha256=digest(d/(stage+'.jsonl')),**details)
    write_new(d/(stage+'.commit.json'),(encode(obj)+'\n').encode())
    print(stage,obj['sha256'],obj['utc'],flush=True)
def check_commit(d,stage):
    obj=json.loads((d/(stage+'.commit.json')).read_bytes())
    require(obj['sha256']==digest(d/(stage+'.jsonl')),stage+' commitment')
    return obj
@torch.inference_mode()
def run(args):
    torch.set_num_threads(6);torch.set_num_interop_threads(1);torch.use_deterministic_algorithms(True)
    model=args.model.resolve()
    pininfo,scorer=pin(model,args.harness.resolve())
    tok=AutoTokenizer.from_pretrained(model,local_files_only=True,trust_remote_code=False,use_fast=True)
    require([tok.encode(t,add_special_tokens=False) for t in ['1','2']]==[[16],[17]],'code ids')
    net=AutoModelForCausalLM.from_pretrained(model,local_files_only=True,trust_remote_code=False,
                                      use_safetensors=True,dtype=torch.float32,attn_implementation='eager').eval()
    rows=list(map(json.loads,(ROOT/'cases.jsonl').read_bytes().splitlines()))
    require(len(rows)==320 and len(set(x['id'] for x in rows))==320,'case roster')
    d=args.output.resolve();stage=args.stage
    if stage=='origin':
        d.mkdir(exist_ok=False,parents=True)
        (d/'cache').mkdir();(d/'vectors').mkdir()
        meta=dict(start=stamp(),python=sys.version.split()[0],torch=torch.__version__,transformers=transformers.__version__,
                  numpy=np.__version__,model=pininfo['model'],tokenizer=pininfo['tokenizer'],batch=BS,threads=torch.get_num_threads(),
                  cases_sha256=digest(ROOT/'cases.jsonl'),program=digest(Path(__file__)),frozen=digest(ROOT/'freeze.json'),
                  channels='raw softmax for q and baselines, deterministic constrained argmax on ids 16/17 for action')
        write_new(d/'runtime.json',(encode(meta)+'\n').encode())
    else:
        before=check_commit(d,'origin')
        meta=json.loads((d/'runtime.json').read_bytes())
        require(meta['cases_sha256']==digest(ROOT/'cases.jsonl') and meta['program']==digest(Path(__file__))
                and meta['frozen']==digest(ROOT/'freeze.json'),'changed run')
        prior=list(map(json.loads,(d/'origin.jsonl').read_bytes().splitlines()))
    start=time.monotonic();caches={}
    with (d/(stage+'.jsonl')).open('xb') as stream:
        for i in range(0,len(rows),BS):
            batch=rows[i:i+BS]
            if stage=='origin':
                out=origin(d,i,tok,net,batch,scorer)
                caches[str(i)]=digest(cachefile(d,i))
            else:
                require(digest(cachefile(d,i))==before['caches'][str(i)],'cache changed')
                out=follow(d,i,tok,net,batch,prior[i:i+BS])
            for record in out:stream.write((encode(record)+'\n').encode())
            stream.flush()
            print(stage,i+len(out),'of',len(rows),round(time.monotonic()-start,1),'s',flush=True)
    commit(d,stage,dict(caches=caches) if stage=='origin' else dict(origin=before['sha256'],start_utc=follow_start))
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('stage',choices=['origin','follow'])
    p.add_argument('model',type=Path)
    p.add_argument('harness',type=Path)
    p.add_argument('output',type=Path)
    follow_start=stamp()
    run(p.parse_args())
