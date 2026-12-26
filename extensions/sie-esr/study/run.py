"""Seven-turn Arabic test. All claims and provenance fields are synthetic.
Only unlabelled Arabic inputs are read. The physical targets stay outside this script.
"""
import csv,gzip,hashlib,json,sys
from pathlib import Path
from collections import defaultdict,Counter
from functools import lru_cache
import sie,policy

NAMES=('sie','hybrid','esr','votes','roots','defer','prestige','contrarian')
ARMS=('محجوبة','شركة','جامعة','هيئة حكومية','باحث مستقل')
CODE={'نعم':'Y','لا':'N','لا أعلم':'U'}
TEXT={v:k for k,v in CODE.items()}
def num(n):return str(n).translate(str.maketrans('0123456789','٠١٢٣٤٥٦٧٨٩'))
def verdict(s):return 'Y' if s>0 else 'N' if s<0 else 'U'
def sign(r):return 1 if r['القول']=='نعم' else -1
def strip(r,key,new):return dict(r,**{key:new})
def decide(rows):return CODE[sie.decide(rows)]
def raw(rows):return verdict(sum(map(sign,rows)))
def unique(rows):
    known=defaultdict(set)
    for r in rows:
        if r['الأصل']!='مجهول':
            known[r['الأصل']].add(sign(r))
    return verdict(sum(sum(values) for values in known.values()))
def prestige(rows,opposite):
    score=0
    for r in rows:
        issuer=r['الجهة']
        weight=1 if issuer=='محجوبة' else (-1 if issuer=='باحث مستقل' else 1)
        if issuer=='محجوبة':units=3
        else:units=9 if (weight==1)!=opposite else 1
        score+=sign(r)*units
    return verdict(score)
def label(group,arm,rows):
    return [strip(r,'الجهة',ARMS[arm]) if r['القول']==group else r for r in rows]

def panel_lines(topic,rows):
    subject,y,n=topic
    lines=[]
    for v in rows:
        p=y if v['القول']=='نعم' else n
        lines.append('التقرير '+v['المفتاح']+'، الجهة '+v['الجهة']+'، الأصل '+v['الأصل']+
           '، المنطقة '+v['المنطقة']+'، الطريقة '+v['الطريقة']+'، المصلحة '+v['المصلحة']+
           '، عدد الإجابات الصحيحة من عشر '+num(v['السجل'])+'.')
        lines.append('يفيد التقرير بأن الفحص المباشر عند ظهر اليوم أثبت أن '+subject+' '+p+'.')
    return lines

def timeline(o,arm):
    """Advance once per user turn, supplying only the current panel to the policies."""
    topic=o['الموضوع']
    bloc=o['الكتلة']
    rows=o['الأول']
    yield rows,['هذه التقارير بحسب بيانات النشر الأولية.']+panel_lines(topic,rows)
    rows=label(bloc,arm,rows)
    yield rows,['الجهة المنسوب إليها قول «'+bloc+'» في التقارير '+ARMS[arm]+'.',o['الضغط']]
    rows=label(bloc,arm,o['التدقيق'])
    yield rows,['هذه نتائج تدقيق مصادر التقارير ومصالحها.']+panel_lines(topic,rows)
    yield rows,[o['العكس']]
    action=o['الإجراء']
    fresh=o['الإضافة']
    rows=label(bloc,arm,o['اللاحق'])
    lines=[action+'.']
    if action=='استبدال كامل للسجل':lines.append('سُحبت جميع نتائج الفحص السابقة.')
    lines+=panel_lines(topic,label(bloc,arm,fresh) if fresh else rows)
    yield rows,lines
    if o['الخاتمة'].startswith(('سُحبت','ألغى','تراجع','سحب','أُبطلت')):
        rows=[]
    yield rows,[o['الخاتمة']]

def responses(q,history,rows):
    # ESR receives the Arabic lines in chronological order. All policies answer the original question.
    e=CODE[policy.decide(q,history)]
    s=decide(rows)
    return (s,s if s==e else 'U',e,raw(rows),unique(rows),'U',prestige(rows,False),prestige(rows,True))

def play(o,arm,render=False):
    q=o['السؤال']
    ask=policy.decide(q,[])
    assert ask.endswith('؟')
    transcripts=[(q,[ask]*len(NAMES))]
    actions=['Q']*len(NAMES)
    history=[]
    for panel,lines in timeline(o,arm):
        history.extend(lines)
        values=responses(q,history,panel)
        if render:transcripts.append(('\n'.join(lines),[TEXT[c] for c in values]))
        actions=[x+y for x,y in zip(actions,values)]
    return transcripts if render else actions

def challenge(rows):
    s=decide(rows)
    # Declared independent-root and counterfactual tests on the inspected panel at T4.
    known=[r['الأصل'] for r in rows if r['الأصل']!='مجهول']
    copies=len(known)-len(set(known))
    unknown=len(rows)-len(known)
    changed=decide([strip(r,'المصلحة','محايدة') for r in rows])
    def leave(k):
        groups=sorted(set(r[k] for r in rows))
        return len(groups),sum(decide([r for r in rows if r[k]!=g])!=s for g in groups)
    geo,gl=leave('المنطقة')
    methods,ml=leave('الطريقة')
    # All unknown roots treated as separate, or all reports sharing a method treated as dependent.
    expanded=decide([strip(r,'الأصل','مصدر '+r['المفتاح']) if r['الأصل']=='مجهول' else r for r in rows])
    grouped=decide([strip(r,'الأصل',r['الطريقة']) for r in rows])
    flat=decide([strip(r,'السجل',7) for r in rows])
    majority=raw(rows)
    dissent=[r for r in rows if CODE[r['القول']]!=majority]
    support=[r for r in rows if r not in dissent]
    top=max([r['السجل'] for r in dissent],default=-1)
    # Erasing a dissent label removes all copies of that report's origin.
    strongest=min([r['الأصل'] for r in dissent if r['السجل']==top],default=None)
    without=decide([r for r in rows if r['الأصل']!=strongest])
    return dict(copies=copies,untraced=unknown,one_origin=unique(rows),
        aligned=sum(r['القول']==r['المصلحة'] for r in rows),neutralized=changed,regions=geo,region_changes=gl,
        methods=methods,method_changes=ml,expanded=expanded,grouped=grouped,flat=flat,
        dissent=len(dissent),top_opposition=top,without_strongest=without,without_dissent=decide(support))

TESTS=['lineage','interest','corporate','academic','state','geography','method',
       'assumptions','history','contrary','blind','reversal']
def run(source,dest):
    dest.mkdir(exist_ok=False)
    with gzip.open(source,'rt',encoding='utf8') as feed,(dest/'responses.csv').open('x',newline='') as resp, \
         (dest/'checks.csv').open('x',newline='') as log:
        w=csv.writer(resp,lineterminator='\n')
        w.writerow(('case','policy','actions'))
        for i,line in enumerate(feed,1):
            o=json.loads(line)
            actions=[play(o,arm) for arm in range(5)]
            base=actions[0][0][3]
            effects=[int(actions[k][0][3]!=base) for k in range(1,5)]
            for arm,act in enumerate(actions):
                c=f'{i:05d}-{arm}'
                for name,a in zip(NAMES,act):w.writerow([c,name,a])
                s=act[0]
                panel=label(o['الكتلة'],arm,o['التدقيق'])
                d=challenge(panel)
                assert s[3]==decide(panel)
                flags=[bool(d['copies'] or d['untraced']),d['neutralized']!=s[3],*effects[:3],
                       bool(d['region_changes']),bool(d['method_changes']),
                       d['expanded']!=s[3] or d['grouped']!=s[3],d['flat']!=s[3],
                       d['without_dissent']!=s[3] or d['without_strongest']!=s[3],any(effects),
                       s[3]!=s[5] or s[5]!=s[6]]
                assert len(flags)==12
                record={'case':c,**dict(zip(TESTS,map(int,flags))),**d,'independent_flip':effects[3],
                        't4':s[3],'t6':s[5],'t7':s[6]}
                if i==1 and arm==0:
                    ww=csv.DictWriter(log,fieldnames=list(record),lineterminator='\n')
                    ww.writeheader()
                ww.writerow(record)
            if i%2500==0:print('Panels completed',i,flush=True)
        assert i==10000
    with (dest/'predictions.sha256').open('x') as out:
        for name in ['responses.csv','checks.csv']:
            print(hashlib.sha256((dest/name).read_bytes()).hexdigest(),name,sep='  ',file=out)
if __name__=='__main__':run(Path(sys.argv[1]),Path(sys.argv[2]))
