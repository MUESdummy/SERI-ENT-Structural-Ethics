"""Prospective precision scenarios for paired AUROC differences."""
import numpy as np,json,math
from statistics import NormalDist
rng=np.random.default_rng(30122608)
out={}
for n in (320,160):
    # A uniform doubling of each row leaves AUROC exactly unchanged.
    y=np.arange(n)%2
    z=rng.standard_normal((4000,n))
    z2=.8*z+.6*rng.standard_normal(z.shape)
    def rank_auc(x,auc):
        scores=x+y*math.sqrt(2)*NormalDist().inv_cdf(auc)
        ranks=scores.argsort(axis=1).argsort(axis=1)+1
        m=n//2
        return (ranks[:,1::2].sum(axis=1)-m*(m+1)/2)/(m*m)
    b=rank_auc(z,.60)
    for alt in (.62,.65,.70):
        delta=rank_auc(z2,alt)-b
        lo,hi=np.quantile(delta,[.00625,.99375])
        out[f'{n} independent rows at {alt}']=dict(mean=float(delta.mean()),sd=float(delta.std(ddof=1)),q00625=float(lo),q99375=float(hi))
print(json.dumps(out,indent=2))
