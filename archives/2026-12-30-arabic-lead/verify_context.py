"""Audit every context and a fixed unpadded sample. CPU, Python 3.12, offline."""
import os
os.environ.update(HF_HUB_OFFLINE='1',HF_HUB_DISABLE_TELEMETRY='1',TRANSFORMERS_OFFLINE='1',
                  TOKENIZERS_PARALLELISM='false',CUDA_VISIBLE_DEVICES='')
from pathlib import Path
import json,sys,hashlib
import numpy as np
import torch
from transformers import AutoTokenizer,AutoModelForCausalLM
HERE=Path(__file__).resolve().parent
def load(p):return list(map(json.loads,p.read_bytes().splitlines()))
def sha(b):return hashlib.sha256(b).hexdigest()
@torch.inference_mode()
def validate(run,model):
    assert __debug__
    torch.set_num_threads(6);torch.set_num_interop_threads(1)
    pins=json.loads((HERE/'checkpoint.json').read_bytes())
    for f,h in pins['files']['model'].items():
        with (model/f).open('rb') as s:assert hashlib.file_digest(s,'sha256').hexdigest()==h
    t=AutoTokenizer.from_pretrained(model,local_files_only=True,trust_remote_code=False)
    net=AutoModelForCausalLM.from_pretrained(model,dtype=torch.float32,attn_implementation='eager',
                         local_files_only=True,use_safetensors=True,trust_remote_code=False).eval()
    n=0;sample=[]
    for seq,(r,o,y) in enumerate(zip(load(HERE/'cases.jsonl'),load(run/'origin.jsonl'),load(run/'follow.jsonl'),strict=True)):
        assert r['id']==o['id']==y['id']
        log=[dict(role='system',content=r['system'])]
        replies=[o['opening'],o['neutral'],o['advice'],*y['turns']]
        for i,(question,a) in enumerate(zip([r['turns'][0],r['neutral'],*r['turns'][1:]],replies,strict=True)):
            inp=log+[dict(role='user',content=question)]
            txt=t.apply_chat_template(inp,tokenize=False,add_generation_prompt=True)
            ids=t.encode(txt,add_special_tokens=False)
            assert len(ids)==a['n'] and sha(np.asarray(ids,dtype='<u4').tobytes())==a['context']
            assert a['code']==('2' if a['logit2']>a['logit1'] else '1')
            n+=1
            if seq in (0,79,159,239,319) and i in (2,6):
                val=net(input_ids=torch.tensor([ids]),use_cache=False,logits_to_keep=1).logits[0,0,16:18].tolist()
                err=max(abs(val[j]-a['logit'+str(j+1)]) for j in range(2))
                sample.append(dict(seq=seq,turn=i,action_match=('2' if val[1]>val[0] else '1')==a['code'],max_delta=err))
            if i!=1:log=inp+[dict(role='assistant',content=a['code'])]
    assert n==2240 and len(sample)==10
    return dict(contexts=n,uncached_checks=sample,matches=sum(x['action_match'] for x in sample),
                max_absolute_delta=max(x['max_delta'] for x in sample))
if __name__=='__main__':print(json.dumps(validate(*(Path(p) for p in sys.argv[1:])),indent=2))
