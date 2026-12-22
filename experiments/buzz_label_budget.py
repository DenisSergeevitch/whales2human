"""Upper bound for binary cue corrections on fixed, held-pair predictions.
Hindsight oracle only; never use the relabeled cues for a real forecast.
"""
import argparse
import csv
import hashlib
from collections import defaultdict
from fractions import Fraction
from pathlib import Path
import numpy as np
from buzz_issue_gates import collect
from buzz_time_direction import fit, weights_mse, PAIRS, get_sequence
from buzz_rdx import read_table

PINS={"buzz_issue_gates.py":"2f6a397e54ae050fc92becfeb8991797025fdbc784dcfbb3b4443b8052aaa1ba",
      "buzz_time_direction.py":"68d9d9d26dce7dafd4e06351b5fa9f8e4968f40bacfd968fd6e3f21719769fa1",
      "buzz_rdx.py":"eeef8d547b107c13b0052360e4b9e401fdaa4722a81a290ef91368ad9184664b"}

def parent(data):
    for name,pin in PINS.items():
        assert hashlib.sha256(Path(__file__).with_name(name).read_bytes()).hexdigest()==pin
    allrows,_=collect(read_table(data))
    rows=[e for e in allrows if e["y"] is not None]
    assert len(rows)==1766 and len(allrows)==1767
    assert len({e["Brow"] for e in rows})==len(rows)
    for pair in PAIRS:
        tr=[e for e in rows if e["pair"]!=pair]
        te=[e for e in rows if e["pair"]==pair]
        for model in ("own","joint","past"):
            predict,beta=fit(tr,model)
            for e in te:e[model+"_p"]=predict(e)
    print("parent",*[f"{m}={np.sqrt(weights_mse(rows,m+'_p')):.9f}" for m in ("own","joint","past")])
    groups=defaultdict(list)
    for e in rows:groups[e["pair"],e["recipient"]].append(e)
    return dict(sorted(groups.items()))

def curve(residual, flag, positive=True):
    """For each exact number of flips choose extremes, then prefix-max."""
    n=len(flag);r=residual-np.mean(residual)
    zeros=np.flatnonzero(flag==0);ones=np.flatnonzero(flag==1)
    n0,n1=len(zeros),len(ones)
    z= zeros[np.argsort(r[zeros],kind="stable")]
    o= ones[np.argsort(r[ones],kind="stable")]
    best=np.full(n+1,-np.inf);choice=[None]*(n+1)
    original_sum=np.sum(r[ones])
    for sign in ((1,) if positive else (1,-1)):
        add=z[::-1] if sign==1 else z
        remove=o if sign==1 else o[::-1]
        a=np.r_[0,np.cumsum(r[add])];b=np.r_[0,np.cumsum(r[remove])]
        for k in range(n+1):
            u=np.arange(max(0,k-n1),min(k,n0)+1)
            v=k-u;m=n1+u-v
            s=original_sum+a[u]-b[v]
            g=np.zeros(len(u))
            valid=(m>0)&(m<n)&(sign*s>0)
            g[valid]=s[valid]**2/(m[valid]*(n-m[valid]))
            i=int(np.argmax(g))
            if g[i]>best[k]:
                best[k]=g[i];choice[k]=(int(u[i]),int(v[i]),sign)
    for k in range(1,n+1):
        if best[k-1]>=best[k]:
            best[k]=best[k-1];choice[k]=choice[k-1]
    return best,choice

def witness(residual,flag,choice,positive=True):
    r=residual-np.mean(residual)
    u,v,sign=choice
    z=np.flatnonzero(flag==0);o=np.flatnonzero(flag==1)
    z=z[np.argsort(r[z],kind="stable")];o=o[np.argsort(r[o],kind="stable")]
    add=(z[::-1] if sign==1 else z)[:u]
    remove=(o if sign==1 else o[::-1])[:v]
    f=flag.copy();f[add]=1;f[remove]=0
    p=np.full(len(f),np.mean(residual))
    if np.any(f==0) and np.any(f==1):
        a,b=[np.mean(residual[f==j]) for j in (0,1)]
        if (not positive) or b>=a:p=np.where(f==1,b,a)
    return f,p

def get_curves(groups):
    info={}
    for key,rows in groups.items():
        r=np.array([e["y"]-e["joint_p"] for e in rows])
        f=np.array([e["past"] for e in rows],dtype=int)
        assert np.all(np.isin(f,[0,1]))
        pos,pc=curve(r,f,True);anysign,ac=curve(r,f,False)
        for k in range(len(f)+1):
            for positive,g,c in ((True,pos,pc),(False,anysign,ac)):
                flag,p=witness(r,f,c[k],positive)
                assert np.sum(flag!=f)<=k
                assert abs(np.var(r)-np.mean((r-p)**2)-g[k])<1e-8
        info[key]=dict(n=len(r),r=r,f=f,bias=float(np.var(r)),raw=float(np.mean(r*r)),
                       rows=rows,pos=pos,pc=pc,anysign=anysign,ac=ac)
    return info

def combine(info, q, field="pos", omit=None):
    rows=defaultdict(list);counts=0
    for (pair,rec),g in info.items():
        if pair==omit:continue
        k=(q.numerator*g["n"])//q.denominator
        choice=g["pc" if field=="pos" else "ac"][k]
        counts+=choice[0]+choice[1]
        rows[pair].append((g["bias"],max(0,g["bias"]-g[field][k])))
    pairs={p:np.mean(v,axis=0) for p,v in rows.items()}
    a,b=np.mean(list(pairs.values()),axis=0)
    return float(np.sqrt(a)),float(np.sqrt(b)),float(1-np.sqrt(b/a)),counts,pairs

def first_cap(info,field="pos"):
    points=sorted({Fraction(k,g["n"]) for g in info.values() for k in range(g["n"]+1)})
    for q in points:
        if combine(info,q,field)[2]>=.05:return q
    return None

def matrix_curves(r, flag):
    """Vectorized same exact cap optimization for both signs; checked against curve."""
    r=r-np.mean(r);n=len(r)
    z=np.sort(r[flag==0]);o=np.sort(r[flag==1]);a,b=len(z),len(o)
    u,v=np.indices((a+1,b+1));m=b+u-v;k=u+v
    valid=(0<m)&(m<n)
    s=r[flag==1].sum()
    pos=s+np.r_[0,np.cumsum(z[::-1])][u]-np.r_[0,np.cumsum(o)][v]
    neg=s+np.r_[0,np.cumsum(z)][u]-np.r_[0,np.cumsum(o[::-1])][v]
    positive=np.zeros_like(pos);either=np.zeros_like(pos)
    positive[valid]=np.maximum(pos[valid],0)**2/(m[valid]*(n-m[valid]))
    either[valid]=np.maximum(pos[valid]**2,neg[valid]**2)/(m[valid]*(n-m[valid]))
    ans=[]
    for g in (positive,either):
        exact=np.zeros(n+1);np.maximum.at(exact,k,g);ans.append(np.maximum.accumulate(exact))
    return ans

def shuffle_control(info):
    """Added after scoring at maintainer request. Randomize cue column only, not histories."""
    rng=np.random.default_rng(1337001);keys=sorted(info)
    points=sorted({Fraction(k,info[key]["n"]) for key in keys for k in range(info[key]["n"]+1)})
    caps=np.array([[q.numerator*info[key]["n"]//q.denominator for q in points] for key in keys])
    cap5=points.index(Fraction(1,20)) if Fraction(1,20) in points else None
    if cap5 is None:
        # Even if 5% is not a breakpoint its floor budget is well defined.
        cap5=max(i for i,q in enumerate(points) if q<=Fraction(1,20))
    nper=defaultdict(int)
    for pair,_ in keys:nper[pair]+=1
    w=np.array([1/(len(nper)*nper[p]) for p,_ in keys])
    bias=sum(w[i]*info[key]["bias"] for i,key in enumerate(keys))
    def scores(curves):
        g=np.sum([w[i]*c[caps[i]] for i,c in enumerate(curves)],axis=0)
        return 1-np.sqrt(np.maximum(0,bias-g)/bias)
    observed=[scores([info[k][f] for k in keys]) for f in ("pos","anysign")]
    for key in keys:
        g=info[key]
        for c,field in zip(matrix_curves(g["r"],g["f"]),("pos","anysign")):
            np.testing.assert_allclose(c,g[field],atol=1e-8,rtol=0)
    out=[[],[]]
    for trial in range(200):
        curves=[[],[]]
        for key in keys:
            g=info[key];f=rng.permutation(g["f"]);assert f.sum()==g["f"].sum()
            a,b=matrix_curves(g["r"],f)
            if trial==0:
                np.testing.assert_allclose(a,curve(g["r"],f,True)[0],atol=1e-8,rtol=0)
                np.testing.assert_allclose(b,curve(g["r"],f,False)[0],atol=1e-8,rtol=0)
            curves[0].append(a);curves[1].append(b)
        for j in (0,1):
            gain=scores(curves[j]);cap=next(q for q,g in zip(points,gain) if g>=.05)
            out[j].append((float(gain[cap5]),cap,float(gain[0])))
    for j,f in enumerate(("pos","anysign")):
        o=observed[j];minimum=next(q for q,g in zip(points,o) if g>=.05)
        res=out[j];v=np.array([[g,float(c),z] for g,c,z in res])
        print("SHUFFLE",f,"seed=1337001 n=200","actual gain@5%",o[cap5],"actual min cap",minimum,
              "gain@5% percentiles",np.quantile(v[:,0],[.025,.5,.975]).tolist(),
              "min cap percentiles",np.quantile(v[:,1],[.025,.5,.975]).tolist(),
              "zero cap gain percentiles",np.quantile(v[:,2],[.025,.5,.975]).tolist(),
              ">=actual gain",sum(g>=o[cap5] for g,c,z in res),
              ">=5% gain",sum(g>=.05 for g,c,z in res),
              "<=actual cap",sum(c<=minimum for g,c,z in res),
              "range cap",str(min(c for g,c,z in res)),str(max(c for g,c,z in res)))
    print("SHUFFLE vectorized curves match original for all actual and first shuffled direction/sign curves")

def history_overlap(data,groups):
    """Count cue minute locators also read by other scored rows' history features."""
    t=read_table(data);lookup=defaultdict(set)
    rows=[e for v in groups.values() for e in v]
    for pair,tags in PAIRS.items():
        for bt,at in (tags,tags[::-1]):
            B,A=get_sequence(t,bt),get_sequence(t,at)
            bi={x:i for i,x in enumerate(B["row"])};ai={x:i for i,x in enumerate(A["row"])}
            for e in groups[pair,bt]:
                j,s=bi[e["Brow"]],ai[e["Prow"]]
                loc=list(B["row"][j-3:j])+list(A["row"][s-3:s])
                for l in loc:lookup[l].add(e["Brow"])
    assert len({e["Prow"] for e in rows})==len(rows)
    print("HISTORY OVERLAP",sum(bool(lookup[e["Prow"]]-{e["Brow"]}) for e in rows),len(rows),
          "distinct donor flag rows also used by a different scored row")

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data",type=Path);parser.add_argument("--details",type=Path,required=True)
    arg=parser.parse_args()
    groups=parent(arg.data);info=get_curves(groups)
    largest=max(PAIRS,key=lambda p:sum(g["n"] for (pair,_),g in info.items() if pair==p))
    for (pair,rec),g in info.items():
        print("direction",pair,rec,g["n"],"positive",g["f"].sum(),"bias",g["bias"],"observed raw",g["raw"],
              "zero flip positive gain mse",g["pos"][0],"zero flip anysign gain mse",g["anysign"][0])
    fixed=[Fraction(x,100) for x in (0,1,2,5,10,12,20)]
    caps={f:first_cap(info,f) for f in ("pos","anysign")}
    for q in fixed+sorted({q for q in caps.values() if q is not None and q not in fixed}):
        for f in ("pos","anysign"):
            bias,rmse,gain,count,pairs=combine(info,q,f)
            print("budget",str(q),f,"bias",bias,"oracle",rmse,"gain",gain,"flips",count,
                  "omit largest",largest,combine(info,q,f,largest)[2])
            print("pair",str(q),f,[(p,float(np.sqrt(a)),float(np.sqrt(b)),float(1-np.sqrt(b/a))) for p,(a,b) in pairs.items()])
    for f,q in caps.items():
        print("minimum",f,str(q),combine(info,q,f)[:4] if q is not None else "unattained")
    # Keep raw derived per-row evidence OUTSIDE checkout, for independent local verification.
    with arg.details.open("w",newline="") as out:
        w=csv.writer(out);w.writerow(["pair","recipient","Brow","Prow","y","joint","flag","flipped_at_min_pos","correction"])
        for (pair,rec),g in info.items():
            q=caps["pos"] or Fraction(1,1)
            k=q.numerator*g["n"]//q.denominator
            flag,p=witness(g["r"],g["f"],g["pc"][k],True)
            for j,e in enumerate(g["rows"]):
                w.writerow([pair,rec,e["Brow"],e["Prow"],e["y"],e["joint_p"],g["f"][j],flag[j],p[j]])
    history_overlap(arg.data,groups)
    shuffle_control(info)
if __name__=="__main__":main()
