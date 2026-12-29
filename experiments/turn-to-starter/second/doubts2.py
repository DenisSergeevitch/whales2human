"""More checks: beginnings that are not beginnings, the ceiling, other readings"""
import pickle, sys
sys.path.insert(0, str(__import__("pathlib").Path(__file__).parent))
import numpy as np, second as S
T=S.click_table()
cos=lambda d:np.cos(np.radians(d))
for h in ("even","odd"):
    B=pickle.loads((S.OUT/f"raw-{h}.pkl").read_bytes())["beginnings"]; rng=np.random.default_rng(5)
    print("=====",h,len(B),"weeks",len({b["week"] for b in B}))
    rows=[]; hit=[]; tail=dict(table=0,echo_or_other=0,none=0); lastw=[]
    for b in B:
        t,u,*_=T[b["recording"]]; v=S.unit(b["bearing"],b["height"]); near=u@v>=cos(6); p=b["pace"]; t0=b["begin"]
        s,a,x=S.rhythm(b["faint"],b["loud_train"],p,rng,1.5,60.0)
        l=lx=np.nan
        if b["cut"]: l,_,lx=S.rhythm(*b["same"],p,rng,b["cut"]+.5)
        prev=t[near&(t<t0-.05)&(t>t0-4.5*p)]
        # table clicks of the loud minute that the train holds
        tb=t[near&(t>=t0-.005)&(t<=t0+50)]-t0+1; tr=b["loud_train"]["t"]
        if len(tr) and len(tb): hit.append(np.mean([np.min(abs(tr-z))<.01 for z in tb]))
        if l==-1:
            z=b["same"][0]["t"][-1]+t0-1; every=abs(t-z)<.01
            tail["table" if (every&near).any() else "echo_or_other" if every.any() else "none"]+=1
        # the ceiling from the clicks of the table alone
        q=t[near&(t>=t0-.005)&(t<t0+(b["cut"] or 0)-1-.05)]; r=t[near&(t>=t0+(b["cut"] or 0)-1-.005)&(t<=t0+60)]
        c=S.mark(q,r[0],S.step(r[:7],p),p)[0] if b["cut"] and len(q)>=7 and len(r)>=7 else np.nan
        rows.append((b["week"],s,a,l,len(prev),b["before"],b["loud"],c,S.found(b["own"]),sum(S.found(z) for z in b["turned"].values()),len(b["turned"])))
    R=np.array(rows,float); w,s,a,l,prev,before,loud,c,f,tf,tn=R.T
    ok=np.isfinite(s)
    print("table clicks within 6 degrees that the loud train holds, middle share",np.median(hit).round(3),"mean",np.mean(hit).round(3))
    print("ceiling -1: last click of the first part is",tail)
    m=lambda z,k:np.nanmean(z[k]).round(3)
    sh=lambda k,ce=l:((np.nanmean(s[k])-np.nanmean(a[k&ok]))/(np.nanmean(ce[k])-np.nanmean(a[k&ok]))).round(3)
    for name,k in (("all",before>=0),("at most 3 clicks round the mean direction before",before<=3),("none before",before==0),("no table click in the last 4.5 paces",prev==0),("a table click in the last 4.5 paces",prev>0),("loud < 14.5",loud<14.5),("loud 14.5+",loud>=14.5)):
        fs,ts=f[k].mean(),tf[k].sum()/tn[k].sum()
        print(f"  {name}: {k.sum()} beginnings, found {fs:.3f} turned {ts:.3f} corrected {(fs-ts)/(1-ts):.3f} | read {(ok&k).sum()} score {m(s,k)} another {m(a,k&ok)} same {m(l,k)} share {sh(k)}")
    both=ok&np.isfinite(l); print("  only beginnings with both scores:",both.sum(),"score",m(s,both),"another",m(a,both),"same",m(l,both),"share",sh(both))
    print("  ceiling from the table clicks alone",m(c,c>-9),np.isfinite(c).sum(),"share with it",sh(before>=0,c))
