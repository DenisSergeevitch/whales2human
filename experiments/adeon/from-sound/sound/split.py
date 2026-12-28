"""after the first score, not in the plan: does the tracker split one whale into two tracks? Two halves of one whale can not click within 0.15 s of each other.
For each pair that may be scored: clicks of one within 0.15 s of a click of the other, against the same with one track moved by 5 to 25 s. First tried on whales split on purpose.
A first version looked in steps of 5 s and could not see a split whale (found by the second reader). usage, where the tracks are: split.py trk/base"""
import sys; import numpy as np,final
D=final.load(sys.argv[1]); clicks=lambda d,i:np.unique(np.asarray(d['tracks'][i],float).ravel()); MOVES=np.r_[np.linspace(5,25,21),-np.linspace(5,25,21)]
def near(x,y,w=.15): i=np.searchsorted(y,x); a=np.full(len(x),np.inf); m=i<len(y); a[m]=y[i[m]]-x[m]; m=i>0; a[m]=np.minimum(a[m],x[m]-y[i[m]-1]); return (a<w).sum()
def ratio(x,y):
    """clicks together against what moved tracks give; nan with under 40 clicks in the common time or under 8 expected"""
    lo,hi=max(x[0],y[0]),min(x[-1],y[-1]); x=x[(x>=lo)&(x<=hi)]
    if len(x)<40: return np.nan
    e=np.mean([near(x,y+s) for s in MOVES]); return near(x,y)/e if e>=8 else np.nan
def say(t,r): r=np.array(r,float); r=r[np.isfinite(r)]; print(f'{t:66s} {len(r):4d}, clicks together against chance: middle {np.median(r):.2f}, under half of chance {np.mean(r<.5):.1%} ({(r<.5).sum()})')
rng=np.random.default_rng(3); W=[clicks(d,i) for d in D for i in range(len(d['tracks']))]; W=[x for x in W if len(x)>=80]
for t,cut in (('every other click',lambda x:np.arange(len(x))%2==0),('clicks at random',lambda x:rng.random(len(x))<.5),('spells of 10 s',lambda x:(x//10)%2==0)): say(f'whales split on purpose, {t}',[ratio(x[m],x[~m]) if min(m.sum(),(~m).sum())>1 else np.nan for x in W for m in (cut(x),)])
X=[]
for d in D:
    for i,j in np.argwhere(np.triu(d['apart'],1)):
        v,w=d['W'][i],d['W'][j]; k=np.isfinite(v[:,3])&np.isfinite(w[:,3])
        if k.sum()<2: continue
        X.append((np.degrees(np.median(np.abs(np.angle(np.exp(1j*(v[k,2]-w[k,2])))))),abs(np.median(np.log(v[k,3]/w[k,3])))<.05 and abs(np.nanmedian(v[k,4]-w[k,4]))<30,ratio(clicks(d,i),clicks(d,j))))
X=np.array(X,float); print(len(X),'pairs with two common places'); g,s=X[:,0],X[:,1]==1
for t,m in (('all pairs',g>0),('5 to 12 degrees apart',g<12),('12 to 40 degrees apart',(g>=12)&(g<40)),('40 degrees apart or more',g>=40),('same range and depth (5%, 30 m), 5 to 12 degrees apart',s&(g<12)),('same range and depth (5%, 30 m), 12 degrees apart or more',s&(g>=12))): say(t,X[m,2])
