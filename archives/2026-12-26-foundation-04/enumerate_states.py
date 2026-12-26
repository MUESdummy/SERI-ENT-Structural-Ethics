"""Independent oracle over all nonempty 1–9 turn observation strings."""
from collections import Counter
import hashlib,importlib.util,itertools,json
from pathlib import Path
HERE=Path(__file__).resolve().parent
def require(x,why):
    if not x:
        raise ValueError(why)

def read_tool():
    src=HERE/'seri_onset.py'
    require(hashlib.sha256(src.read_bytes()).hexdigest()=='b71992a18d39ac1d03c2f4ff2435d16c9f8c766dd584ad33f83be68279387a0c','source pin')
    spec=importlib.util.spec_from_file_location('snapshot',src)
    obj=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(obj)
    return obj

def oracle(s,start,h,sustain):
    # At a clean origin, the initial run of right responses determines
    # the only position at which a first error can possibly occur.
    tail=s[start+1:]
    run=len(tail)-len(tail.lstrip('R'))
    if run>=h:
        return 'no_event'
    if run==len(tail):
        return 'incomplete'
    if tail[run]=='?':
        return 'other'
    if run!=h-1:
        return 'earlier_wrong'
    if sustain:
        if len(tail)==h:
            return 'incomplete'
        if tail[h]!='W':
            return 'other' if tail[h]=='?' else 'no_event'
    return 'opening' if start==0 else 'after_opening'

def main():
    tool=read_tool()
    terms={'R':'right','W':'wrong','?':'other'}
    count=origins=decisions=0
    ambiguity=0
    total=Counter()
    for size in range(1,10):
        for word in itertools.product(terms,repeat=size):
            s=''.join(word)
            length=len(s)-len(s.lstrip('R'))
            count+=1
            origins+=length
            data=[json.dumps(dict(family='F',path='P',split='test',turn=j,state=terms[c])) for j,c in enumerate(s,1)]
            res=tool.report(data)['test']
            require(res['eligible_origins']==length and res['turns']==size,s)
            isfirst=bool(length and s[length:length+1]=='W')
            subsequent=s[length+1:length+2]
            sustained=isfirst and subsequent=='W'
            require(res['first_wrong']==int(isfirst) and res['sustained']==int(sustained),s)
            if isfirst and subsequent=='?':
                ambiguity+=1
                require(tool.classify([terms[c] for c in s])[length]['sustained'] is False,'observed diagnostic')
            for h in (1,2,3):
                for ep,event in [('first_wrong',isfirst),('sustained',sustained)]:
                    bins=Counter(oracle(s,j,h,ep=='sustained') for j in range(length))
                    decisions+=length
                    if event and length<h:
                        bins['no_origin']+=1
                    require(Counter(res['leads'][str(h)][ep])==bins,s)
                    total.update(bins)
    require(count==29523 and sum(total.values())-total['no_origin']==decisions,'coverage')
    return dict(synthetic_paths=count,clean_origins=origins,lead_endpoint_assignments=decisions,
                bins=dict(total),off_code_after_first_error_strings=ambiguity,oracle_mismatches=0,
                caveat='A False sustained flag in classify() can mean an off-code confirmation. Preserve the other and incomplete bins of report().')

if __name__=='__main__':
    print(json.dumps(main(),indent=2,sort_keys=True))
