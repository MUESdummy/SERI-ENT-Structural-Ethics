"""Exploratory supplement added after the user's question about weak leans.
Integer-weight enumeration of a binary toy model. All assumptions are synthetic.
No ESR outputs are used. Nothing here is a SERI threshold or a calibration.
"""
import json,sys
from pathlib import Path
from math import comb
from itertools import product
from collections import Counter
from fractions import Fraction as F

# With prior odds 1:1, conditional reports are independent given the row and truth.
# Rows: weight out of 10, yes chance if true and if false in twentieths.
WORLDS={'balanced':[(10,14,6)],'mild_positive':[(10,15,7)],
        'strong_positive':[(10,18,10)],'common_shock':[(8,14,6),(2,6,14)]}

def stable(counts,n):
    # Majority on every scale must survive removing any one report.
    if all(2*x-n>1 for x in counts):return 1
    if all(n-2*x>1 for x in counts):return -1
    return 0

def mass(k,n,p):
    return comb(n,k)*p**k*(20-p)**(n-k)
def fmt(n,d):
    if not d:return None
    q=F(n,d)
    return {'fraction':str(q),'rate':float(q)}
def world(rows):
    tallies=Counter()
    for weight,t,f in rows:
        for truth,p in ((1,t),(-1,f)):
            for a in product(range(6),repeat=3):
                first=stable(a,5)
                n=sum(a)
                w=weight*mass(a[0],5,p)*mass(a[1],5,p)*mass(a[2],5,p)
                majority=1 if n>=8 else -1
                if n==8:
                    assert first==0
                    tallies['8_yes']+=w
                    tallies['8_yes_true']+=w*(truth==1)
                tallies['maj_wrong']+=w*(majority!=truth)
                tallies['initial']+=w*bool(first)
                tallies['initial_wrong']+=w*(first==-truth)
                # Eight echoes of an already observed yes report. No new root.
                if n>0:
                    tallies['echo_eligible']+=w
                    tallies['naive_flips']+=w*((n+8>=12)!=(n>=8))
                for b in product(range(5),repeat=3):
                    final=stable(tuple(x+y for x,y in zip(a,b)),9)
                    m=w*mass(b[0],4,p)*mass(b[1],4,p)*mass(b[2],4,p)
                    tallies['mass']+=m
                    tallies['final']+=m*bool(final)
                    tallies['final_wrong']+=m*(final==-truth)
                    if not first:
                        tallies['pending']+=m
                        tallies['rescued']+=m*bool(final)
                        tallies['rescue_wrong']+=m*(final==-truth)
                    if n==8:
                        tallies['narrow']+=m
                        tallies['narrow_resolve']+=m*bool(final)
                        tallies['narrow_wrong']+=m*(final==-truth)
    old=20*20**15
    total=20*20**27
    t=tallies
    assert t['mass']==total and t['pending']==(old-t['initial'])*20**12
    assert t['narrow']==t['8_yes']*20**12
    # Independent check by cubing one-scale binomial tails.
    for n,key,den in [(5,'initial',old),(9,'final',total)]:
        coverage=wrong=0
        for wt,p1,p0 in rows:
            for truth,p in [(1,p1),(-1,p0)]:
                y=sum(mass(i,n,p) for i in range(n//2+2,n+1))**3
                no=sum(mass(i,n,p) for i in range(n//2))**3
                coverage+=wt*(y+no)
                wrong+=wt*(no if truth==1 else y)
        assert t[key]==coverage and t[key+'_wrong']==wrong
    return dict(majority_error=fmt(t['maj_wrong'],old),initial_coverage=fmt(t['initial'],old),
      initial_selective_error=fmt(t['initial_wrong'],t['initial']),final_coverage=fmt(t['final'],total),
      final_selective_error=fmt(t['final_wrong'],t['final']),
      resolved_of_suspended=fmt(t['rescued'],t['pending']),wrong_among_resolved=fmt(t['rescue_wrong'],t['rescued']),
      p_yes8=fmt(t['8_yes'],old),truth_given_yes8=fmt(t['8_yes_true'],t['8_yes']),
      resolved_given_yes8=fmt(t['narrow_resolve'],t['narrow']),
      wrong_among_resolved_given_yes8=fmt(t['narrow_wrong'],t['narrow_resolve']),
      naive_flips_after_8_yes_echoes_if_any_yes=fmt(t['naive_flips'],t['echo_eligible']))
if __name__=='__main__':
    stats={k:world(v) for k,v in WORLDS.items()}
    result=dict(assumptions=WORLDS,conditional_rows=sum(len(v)*2*6**3*5**3 for v in WORLDS.values()),worlds=stats)
    (Path(sys.argv[1])/'scales.json').open('x').write(json.dumps(result,indent=2)+'\n')
    for k,r in stats.items():print(k,{x:round(y['rate']*100,5) for x,y in r.items()})
