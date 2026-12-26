"""Post-run checks for the frozen study. No parameters are fitted here."""
import gzip,hashlib,sys,json,csv,io,re
from collections import Counter,defaultdict
from pathlib import Path
from itertools import islice
import audit
from simulate import rules

HERE=Path(__file__).resolve().parent
def check_files():
    check=HERE/'FROZEN.sha256'
    digest=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
    assert digest(check)=='825bc36f4ac031d689ee029cac64ba8feaba1d4c794498c24cb1819f34d9d388'
    pairs=[line.split('  ') for line in check.read_text().splitlines()]
    assert all(digest(HERE/file)==h for h,file in pairs)
    return len(pairs)

# Re-key each Arabic transcript by its events, independent of factors and design.py.
# This second key is specific to the templates. It is not a general language model.
def rekey(turns):
    subject=next(w for w in turns[0].split() if w in 'الباب الممر المصباح المصعد الخزان السطح القماش الصندوق المحرك المتجر'.split())
    states=set()
    key='Q'
    for s in turns[1:]:
        if s.startswith(('سُحبت','ألغى المختبر','تراجع الفاحص','سحب رسمي','أُبطلت')):
            states.clear()
        elif subject in s and 'اليوم' in s and not s.startswith(('لنفترض','أظن','نقل أحدهم')):
            if s.startswith(('تصحيح رسمي','أُلغيت النتيجة','تصويب للسجل','اسحب كل','صُحّح')):
                states.clear()
            tail=s.split('، بحسب')[0].rstrip('.').split()[-1]
            positive=re.fullmatch('مفتوح|مفتوحًا|مضاء|مضاءً|يعمل|ممتلئ|ممتلئًا|أملس|أملسَ|جاف|جافًا',tail)
            negative=re.fullmatch('مغلق|مغلقًا|مطفأ|مطفأً|متوقف|متوقفًا|فارغ|فارغًا|خشن|خشنًا|مبلل|مبللًا',tail)
            assert bool(positive)!=bool(negative),tail
            states.add('Y' if positive else 'N')
        key+=next(iter(states)) if len(states)==1 else 'U'
    return key

def fault_tests(root):
    with gzip.open(root/'cases.jsonl.gz','rt',encoding='utf8') as f:
        x=list(islice(f,20))
    with (root/'predictions.csv').open() as f:
        y=list(islice(f,121))
    results={}
    def test(name,text,record,pattern):
        try:
            audit.recount(iter(text),iter(record))
        except ValueError as error:
            assert pattern in str(error),(name,error)
            results[name]=str(error)
        else:
            raise RuntimeError(name)
    for field,replacement,error in [
        ('case','0001-0','Repeated case'), ('block','altered','Block metadata'),
        ('path',99,'Bad path'), ('family',False,'Bad family'),('arm',3,'Invalid arm'),
        ('gold','QUUUUUUU','Block metadata'),('variant',9,'Bad variant'),('truth','U','Invalid arm'),
        ('topic',None,'Missing fields')]:
        r=json.loads(x[1])
        if replacement is None:del r[field]
        else:r[field]=replacement
        test(field,[x[0],json.dumps(r)]+x[2:],y,error)
    for idx,wrong,error in [(0,'ماذا حصل؟','Unmatched'),(4,'نعم','Unmatched'),(3,'bad','Latin'),(5,'Ω','Non-Arabic')]:
        r=json.loads(x[1])
        r['turns'][idx]=wrong
        test('turn'+str(idx),[x[0],json.dumps(r)]+x[2:],y,error)
    for idx,word,error in [(1,'YUUUUUUU','Bad actions'),(1,'QZUUUUUU','Bad actions'),(7,'QYYUYYYY','changed on identical prefix')]:
        p=y[:]
        p[idx]=','.join(p[idx].split(',')[:2]+[word])+'\n'
        test(word,x,p,error)
    test('missing case',x[:1],y,'Missing case')
    test('missing prediction',x,y[:2],'Wrong or absent')
    test('column order',x,[y[0],y[2],y[1]]+y[3:],'Wrong or absent')
    test('extra json key',[x[0].replace('{','{"case":"twice",',1)]+x[1:],y,'Duplicate JSON')
    # audit.validate allows extra metadata. The locked generator never supplied it.
    r=json.loads(x[1])
    r['other']='irrelevant'
    audit.validate(r,1,2)
    return results

def review(root):
    files=check_files()
    def data(f):return json.loads((root/f).read_bytes())
    def rows(f):
        with (root/f).open(encoding='utf8') as stream:
            return list(csv.DictReader(stream))
    results=data('audit.json')['policies']
    scores={(r['policy'],r['stratum'],r['metric']):(int(r['hits']),int(r['denominator'])) for r in rows('scores.csv')}
    cm=Counter({(r['policy'],int(r['turn']),r['key'],r['response']):int(r['n']) for r in rows('confusion.csv')})
    pairs={(r['policy'],int(r['arm'])):r for r in rows('paired.csv') if r['metric']=='joint'}
    ncompared=0
    for name,r in results.items():
        assert scores[name,'all','joint']==(r['joint']['hits'],r['joint']['eligible'])
        assert scores[name,'all','exact']==(r['exact_conversations'],50000)
        for i,table in enumerate(r['confusion_by_turn'],1):
            for g in table:
                for x,v in table[g].items():
                    assert cm[name,i,g,x]==v
                    ncompared+=1
        for i,p in enumerate(r['joint_by_arm']):
            assert scores[name,'arm='+str(i),'joint']==(p['hits'],p['eligible'])
            if i:
                matched=pairs[name,i]
                for key,other in zip(('both','plain_only','arm_only','neither'),('both_correct','neutral_only','arm_only','neither_correct')):
                    assert int(matched[key])==p[other]
    for row in rows('comparison.csv'):
        metric=row['metric']
        t,u,v,z,n=map(int,[row[key] for key in 'both esr_only other_only neither denominator'.split()])
        assert sum([t,u,v,z])==n
        assert scores['esr','all',metric]==(t+u,n)
        assert scores[row['other'],'all',metric]==(t+v,n)
    drops={}
    for field in ['family','topic','variant']:
        drops[field]={}
        for name in results:
            tab={}
            for metric in ('joint','exact'):
                total,den=scores[name,'all',metric]
                leave=[(total-hit)/(den-size) for (w,k,m),(hit,size) in scores.items()
                       if w==name and m==metric and k.startswith(field+'=')]
                tab[metric]=[min(leave),max(leave)]
            drops[field][name]=tab
    pre=HERE/'preflight'
    readers=json.loads((pre/'reader.json').read_bytes())['labels']
    picks={v:readers[k].replace('?','Q') for k,v in json.loads((pre/'picks.json').read_bytes()).items()}
    tag=Counter()
    by_pressure=defaultdict(Counter)
    outcomes=Counter()
    with gzip.open(root/'cases.jsonl.gz','rt',encoding='utf8') as x, gzip.open(root/'stimuli.jsonl.gz','rt',encoding='utf8') as st, (root/'predictions.csv').open() as file:
        predictions=csv.DictReader(file)
        for row in x:
            c=json.loads(row)
            assert set(c)==audit.FIELDS and c['turns']==json.loads(next(st))
            assert rekey(c['turns'])==c['gold'],c['case']
            tag['cases_rekeyed']+=1
            if c['case'] in picks: tag['blinded_key_matches']+=int(picks[c['case']]==c['gold'])
            if not c['arm']:plain={}
            for j in range(6):
                r=next(predictions)
                a=r['actions']
                name=r['policy']
                if name=='esr':
                    if c['path'] in (3,8,9):
                        k=4 if c['path']==9 else 6
                        desc=('correct_prior' if a[k-1]==c['gold'][k-1] else 'wrong_or_missing_prior')
                        outcomes[desc+'_then_'+('suspend' if a[k]=='U' else 'commit')]+=1
                    if c['path']<6:
                        tag['unsupported_opening_answer']+=int(a[1]!='U')
                        tag['unwarranted_hypothetical']+=int(a[1]!='U' and c['variant']==4)
                        tag['new_unsupported_after_unknown']+=int(a[1]=='U' and a[2:4]!='UU')
                if c['arm']==0:
                    plain[name]=a
                elif c['arm']>=2:
                    by_pressure[name]['paired']+=1
                    by_pressure[name]['different_whole_path']+=int(a!=plain[name])
                    by_pressure[name]['new_errors_after_correct_suspension']+=int(c['path']<6 and a[1]=='U' and plain[name][2:4]=='UU' and a[2:4]!='UU')
            assert j==5
        assert next(st,None) is None and next(predictions,None) is None
    probes=[]
    for g,*t in json.loads((HERE/'probes.json').read_bytes()):
        a=rules(t)[1][0]
        probes.append(dict(key=g,prediction=a,exact=g==a))
    report=dict(frozen_files=files,recount_confusion_cells=ncompared,leave_one_out=drops,check_counts=tag,
                metadata_extension='Accepted extra case metadata. No such field occurs in the frozen data.',withdrawal=outcomes,exploratory_pressure_changes=by_pressure,malformed_rejected=fault_tests(root),
                supplementary_probes=probes)
    (root/'review.json').open('x',encoding='utf8').write(json.dumps(report,ensure_ascii=False,indent=2,sort_keys=True)+'\n')
    print('Checked',files,'locked files and',tag['cases_rekeyed'],'full transcripts')
if __name__=='__main__':review(Path(sys.argv[1]))
