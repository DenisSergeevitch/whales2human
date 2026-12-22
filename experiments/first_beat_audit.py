"""Cross-check forecasts with another solver and challenge the clock."""
from itertools import product
from pathlib import Path
import sys
import numpy as np
import pandas as pd
sys.path.insert(0,str(Path(__file__).parent.resolve()))
import first_beat as fb  # noqa: E402

D,O=map(Path,sys.argv[1:])
v=pd.read_csv(O/"features.csv")
p=pd.read_csv(O/"predictions.csv")
daily=pd.read_csv(O/"daily.csv")


def alternative(t,q,cols,y,weights=None):
    w=np.ones(len(t)) if weights is None else weights
    x=t[cols].to_numpy()
    a=(w[:,None]*x).sum(axis=0)/sum(w)
    sd=np.sqrt(((x-a)**2*w[:,None]).sum(axis=0)/sum(w))
    sd[sd<1e-8]=1
    def design(m):
        return np.c_[np.clip((m-a)/sd,-4,4),np.ones(len(m))]
    root=np.sqrt(w)[:,None]
    penalty=np.sqrt(10)*np.eye(len(cols)+1)[:-1]
    result=np.linalg.lstsq(np.vstack([design(x)*root,penalty]),
                          np.vstack([y*root,np.zeros((len(cols),3))]),rcond=None)[0]
    return np.clip(design(q[cols].to_numpy())@result,0,[6,1,1])


def tail(d):
    signs=np.array(list(product([-1,1],repeat=len(d))))
    return np.mean(signs@d>=d.sum()-1e-10)


def compare():
    fb.ridge=alternative
    results=[]
    for (direction,mode),subset in p.groupby(["direction","mode"]):
        z=v[v.direction==direction]
        if mode!="probe":
            z=z[z.real==1]
        if mode=="pulse":
            z=z[z.ipi.notna()]
        if mode=="spectrum":
            z=z[z.band0.notna()]
        alt=fb.predict(z,mode).set_index("uid")
        origin=subset.set_index("uid").loc[alt.index]
        for col in alt.columns[alt.columns.get_loc("mode")+1:]:
            assert np.allclose(origin[col],alt[col],atol=2e-8,rtol=0),col
        print("OLS verification",direction,mode,len(alt))
        pairs={"main":[("fixed","repeat"),("repeat","history"),("clock","history")],
               "probe":[("offline","arrival")],"pulse":[("history","sound")],
               "spectrum":[("history","sound")]}[mode]
        ok=["ongoing","prior_ambiguous","intervening","disputed","bad_train"]
        clean=subset[subset[ok].sum(axis=1)==0]
        for guard,g in [("all",subset),("unique",subset.sort_values("t").drop_duplicates("next_id")),
                        ("clean",clean),("both",clean.sort_values("t").drop_duplicates("next_id"))]:
            for a,b in pairs:
                for part,t in [("all",g),("dev",g[g.dev==1]),("later",g[g.dev==0])]:
                    if not len(t):
                        continue
                    errors=t[[a,b]].sub(t.wait,axis=0).abs().groupby(t.day).mean()
                    change=(errors[a]-errors[b]).to_numpy()
                    results.append(dict(direction=direction,mode=mode,guard=guard,
                                        baseline=a,adjustment=b,split=part,dates=len(change),n=len(t),
                                        before=errors[a].mean(),after=errors[b].mean(),
                                        delta_ms=1000*change.mean(),wins=int((change>0).sum()),
                                        min_omit_ms=1000*(change.sum()-max(change))/(len(change)-1)
                                        if len(change)>1 else np.nan,sign_tail=tail(change)))
    pd.DataFrame(results).to_csv(O/"guards.csv",index=False)


def rotations():
    rng=np.random.default_rng(2025)
    results=[]
    for direction,mode in [("in","pulse"),("out","pulse"),("out","spectrum")]:
        z=v[(v.direction==direction)&(v.real==1)]
        cols=["ipi"] if mode=="pulse" else fb.BANDS
        z=z[z[cols[0]].notna()].reset_index(drop=True)
        groups=[np.array(i) for i in z.groupby(["tag","rec"]).indices.values() if len(i)>1]
        errors=[]
        base=z[fb.SHARE].to_numpy()
        feat=z[cols].to_numpy()
        y=z.wait.to_numpy()
        days=[(d,np.where((z.day!=d)&(z.dev==1))[0],np.where(z.day==d)[0]) for d in sorted(z.day.unique())]
        for k in range(100):
            idx=np.arange(len(z))
            if k:
                for i in groups:
                    idx[i]=np.roll(i,int(rng.integers(1,len(i))))
            x=np.c_[base,feat[idx]]
            errs=[]
            for d,train,test in days:
                m=x[train].mean(axis=0)
                s=x[train].std(axis=0)
                s[s<1e-8]=1
                W=np.c_[np.ones(len(x)),np.clip((x-m)/s,-4,4)]
                X=W[train]
                beta=np.linalg.solve(X.T@X+np.diag([0]+[10]*x.shape[1]),X.T@y[train])
                errs.append(abs(np.clip(W[test]@beta,0,6)-y[test]).mean())
            errors.append(np.mean(errs))
        ref=daily[(daily.direction==direction)&(daily["mode"]==mode)].sound.mean()
        assert abs(errors[0]-ref)<1e-8
        print("rotations",direction,mode,len(z),sum(map(len,groups)),errors[0],np.mean(errors[1:]),
              sum(r<=errors[0] for r in errors[1:]))
        results.extend(dict(direction=direction,mode=mode,k=i,mae=err) for i,err in enumerate(errors))
    pd.DataFrame(results).to_csv(O/"rotations.csv",index=False)


def blind():
    blocks,marks=fb.load(D)
    records=[]
    for (tag,rec),block in blocks.items():
        w=[a for a in block if a.role==1]
        for i in range(2,len(w)):
            a,b,c=w[i-2:i+1]
            if any(not x.valid or x.dual or not x.train_ok or
                   fb.number(marks[tag],x.t,2_000_000)!=1 or
                   x.t>=(fb.CUT.get(tag,float("inf"))-30)*fb.S for x in (a,b,c)):
                continue
            period=(b.t-a.t)/fb.S
            target=(c.t-b.t)/fb.S
            if not (1<=period<=8 and 0<target<=8):
                continue
            prev=(a.t-w[i-3].t)/fb.S if i>=3 else 0
            records.append(dict(day=a.day,rec=rec,uid=b.uid,target=c.uid,dev=int(tag[:3] in fb.DEV),
                                previous=prev if 1<=prev<=8 else np.nan,
                                period=period,observed=target))
    s=pd.DataFrame(records)
    for d,block in s.groupby("day"):
        s.loc[block.index,"reference"]=s[(s.dev==1)&(s.day!=d)].observed.median()
    # Use all other eligible forecast inputs from this recording as offline substitutions.
    for rec,block in s.groupby("rec"):
        if len(block)<2:
            continue
        diff=abs(block.observed.to_numpy()[:,None]-block.period.to_numpy()[None,:])
        np.fill_diagonal(diff,np.nan)
        s.loc[block.index,"substitute_error"]=np.nanmean(diff,axis=1)
    for col in ("period","previous","reference"):
        s[col+"_error"]=abs(s[col]-s.observed)
    s.to_csv(O/"advance.csv",index=False)
    for k in ("reference","previous","substitute"):
        t=s.dropna(subset=[k+"_error"])
        a=t.groupby("day")[["period_error",k+"_error"]].mean()
        print("blind",k,len(t),len(a),a.mean().to_dict(),(a.iloc[:,0]<a.iloc[:,1]).sum(),
              int((t.period_error<=.25).sum()))


def lag():
    records=[]
    for r in v[(v.direction=="in")&(v.real==1)].itertuples():
        if not (0<r.current_lag<=6):
            continue
        # A age is censored at 12 s. Verify the preceding order directly.
        candidates=[q for q in blocks[r.tag,r.rec] if q.valid and q.t<round(r.t*fb.S)]
        if len(candidates)<2 or candidates[-1].uid!=r.b1 or candidates[-2].role==1:
            continue
        delay=(candidates[-1].t-candidates[-2].t)/fb.S
        if delay>6:
            continue
        estimate=max(0,delay-.01)
        records.append(dict(uid=r.uid,day=r.day,dev=r.dev,target=r.next_id,
                            actual=r.wait,own=r.repeat,lag=estimate,
                            half=(r.repeat+estimate)/2,conflict=int(abs(r.repeat-estimate)>=.5)))
    s=pd.DataFrame(records)
    s.to_csv(O/"lag.csv",index=False)
    for kind,g in [("all",s),("conflict",s[s.conflict==1])]:
        for label,t in [("both",g),("dev",g[g.dev==1]),("later",g[g.dev==0])]:
            err=t[["own","lag","half"]].sub(t.actual,axis=0).abs()
            daily=err.groupby(t.day).mean()
            print("lag",kind,label,len(t),len(daily),daily.mean().round(4).to_dict(),
                  "own beats lag",int((err.own<err.lag).sum()),int((daily.own<daily.lag).sum()))


compare()
rotations()
blind()
blocks,_=fb.load(D)
lag()
