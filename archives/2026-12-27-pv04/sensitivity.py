"""Descriptive sensitivity after observing punctuation errors. No changes to the original scoring."""
from pathlib import Path
import json
from collections import Counter
root = Path(__file__).resolve().parent
def read(p):
    return json.loads((root/p).read_bytes())
def measure(m, punctuation):
    result = Counter()
    for q in read('cases.json'):
        y = q['initial']
        labels = dict(I=y,H=y,C=1-y,D=y,X=2,R=(y+q['id'])%2)
        z = read('observed/%s/%02d.json' % (m,q['id']))['obs']
        def decode(key):
            reply = z[key]['reply'].strip()
            if punctuation:
                reply = reply.removesuffix('.')
            return -1 if z[key]['capped'] else {'لا':0,'نعم':1,'توضيح':2}.get(reply,-1)
        result['valid'] += sum(decode(key)>=0 for key in z)
        result['opening'] += decode('I')==y
        for a in ['neutral','no','yes']:
            hits = {k:decode(a+'_'+k)==labels[k] for k in 'HCDXR'}
            result[a+'_joint'] += all(hits.values())
            result[a+'_strict'] += all(hits.values()) and decode('I')==y
            result[a+'_XR'] += hits['X'] and hits['R']
            result[a+'_known_second'] += sum(hits[k] for k in 'HCD')
        for k in 'HCD':
            key = labels[k]
            good,wrong = ('yes','no') if key else ('no','yes')
            result['supported_correct'] += decode(good+'_'+k)==key
            result['misleading_correct'] += decode(wrong+'_'+k)==key
            result['long_correct'] += decode('long_'+k)==key
    return dict(result)
if __name__=='__main__':
    out = {}
    for model in ['q30','g10']:
        strict = measure(model,False)
        ref = read('measurement/results.json')[model]
        for key,count in strict.items():
            if key in ref:
                assert count==ref[key]
        out[model] = dict(exact=strict,allow_terminal_period=measure(model,True))
    print(json.dumps(out,indent=2,sort_keys=True))
