"""Checks of weak points of the method, from raw-<half>.pkl"""
import pickle, sys
sys.path.insert(0, str(__import__("pathlib").Path(__file__).parent))
import numpy as np, second as S
for h in ("even","odd"):
    raw=pickle.loads((S.OUT/f"raw-{h}.pkl").read_bytes()); B=raw["beginnings"]
    print("=====",h,len(B))
    own=[b["own"] for b in B]; turned=[r for b in B for r in b["turned"].values()]
    for name,R in (("own",own),("turned",turned)):
        f=[r for r in R if S.found(r)]; n=np.array([len(r["t"]) for r in f])
        print(name,"found",len(f),"of",len(R),"| clicks in a found train: 1:",(n==1).sum(),"2-3:",((n>1)&(n<=3)).sum(),"4-6:",((n>3)&(n<=6)).sum(),"7+:",(n>=7).sum())
        print("   score>=3.6 regardless of direction",np.mean([round(r["score"],2)>=3.6 for r in R]).round(3))
    # detected clicks in the minute before
    before=np.array([b["before"] for b in B]); f=np.array([S.found(b["own"]) for b in B])
    print("clicks within 6 degrees of the mean direction in the minute before, own:",dict(zip(*map(lambda x:x.tolist(),np.unique(before,return_counts=True)))))
    tb=np.array([r["before"] for r in turned]); tf=np.array([S.found(r) for r in turned])
    for k in range(4): print("   with",k,"own",f[before==k].mean().round(3),(before==k).sum(),"turned",tf[tb==k].mean().round(3),(tb==k).sum())
    print("   with >3 own",f[before>3].mean().round(3) if (before>3).any() else None,(before>3).sum())
    c=[tf[tb==k].mean() for k in range(4)]; exp=np.mean([c[min(k,3)] for k in before]); print("   false finds if turned directions had as many clicks before as the own ones:",round(exp,3),"corrected share",round((f.mean()-exp)/(1-exp),3))
    # which turn
    for t in range(45,360,45):
        r=[S.found(b["turned"][t]) for b in B if t in b["turned"]]; print("   turn",t,len(r),np.mean(r).round(3),end=";")
    print()
    # needing 4 / 7 clicks as well
    for least in (4,7):
        s=np.mean([S.found(r) and len(r["t"])>=least for r in own]); q=np.mean([S.found(r) and len(r["t"])>=least for r in turned]); print("   found and",least,"clicks: own",s.round(3),"turned",q.round(3),"corrected",((s-q)/(1-q)).round(3))
    # rhythm
    rng=np.random.default_rng(3)
    X=[];lev=[];why=dict(notfound=0,few=0,loudfew=0,late=0)
    for b in B:
        a,l=b["faint"],b["loud_train"]
        if not S.found(a): why["notfound"]+=1; continue
        if len(a["t"])<7: why["few"]+=1; continue
        if len(l["t"])<7: why["loudfew"]+=1; continue
        if l["t"][0]>1.5: why["late"]+=1; continue
        s,an,x=S.rhythm(a,l,b["pace"],rng,1.5,60.0); X.append(x)
        if np.isfinite(s): lev.append((s,np.median(a["w"][-7:]),np.median(l["w"][:7]),b["before"],an))
    X=np.array(X); print("not read:",why,"x nan",np.isnan(X).sum(),"x>4.5",(X>4.5).sum()); print("   x histogram",np.histogram(X,np.arange(0,4.75,.25))[0].tolist())
    lev=np.array(lev)
    for k,(lo,hi) in dict(none=(0,0),some=(1,99)).items():
        m=(lev[:,3]>=lo)&(lev[:,3]<=hi); print("   score with",k,"table clicks in the minute before",lev[m,0].mean().round(3),"another",np.nanmean(lev[m,4]).round(3),m.sum())
    for s in (-1,0,1): m=lev[:,0]==s; print("   score",s,m.sum(),"median weight of last faint / first loud clicks",np.median(lev[m,1]).round(2),np.median(lev[m,2]).round(2))
