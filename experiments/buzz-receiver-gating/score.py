"""Frozen minute-level gating experiment; no source rows in output."""
import argparse, csv, hashlib, json, math, warnings
from datetime import datetime, timezone
from pathlib import Path
import numpy as np
import rdata

FILES = {
    "Manuscript_mtab_etab.Rd":"966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb",
    "Supplementary_data.Rdata":"aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8",
    "reference.csv":"e15928740edb2c4bf55448881eb01d27ce74e74dec62c82b9da954c380af6f61"}
GROUPS = [
    ("2005-07-18","sw05_",["199a","199b","199c"]),
    ("2017-07-01","sw17_",["182a","182b"]),
    ("2017-07-05","sw17_",["186a","186b"]),
    ("2019-08-29/30","sw19_",["241a","241b"]),
    ("2019-09-02","sw19_",["244a","245a"]),
    ("2019-09-12","sw19_",["254a","255b","255c"]),
    ("2019-09-16","sw19_",["259a","259b"])]
REASONS = ["B missing","B mask/depth","B flag","A cue/window missing","A mask/depth","A flag","shallow","A preflag nonzero","eligible"]
def utc(s): return int(datetime.fromisoformat(s).replace(tzinfo=timezone.utc).timestamp()*1000)
def load(root):
    root=Path(root)
    for name,h in FILES.items():
        assert hashlib.sha256((root/name).read_bytes()).hexdigest()==h,name
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        a=rdata.read_rda(root/"Manuscript_mtab_etab.Rd")["mtab"]
        bdata=rdata.read_rda(root/"Supplementary_data.Rdata")
        b=bdata["mtab"]
    assert len(a)==26165 and len(b)==17710
    out={}
    for frame,tag,time,buzz in [(a,"Tag_ID","Start_UTC","nBUZZ"),(b,"ind","datetime","BUZZ_pres")]:
        tags=np.asarray(frame[tag],str)
        depth=np.asarray(frame["depth_first"],float)
        sec=np.asarray(frame[time],float)
        flag=np.asarray(frame[buzz],float)
        if frame is a:
            flag=np.where(np.isfinite(flag)&(flag>=0), (flag>0).astype(float), np.nan)
            session=np.asarray(frame["Session"],str)
            base=session=="Baseline"
            exposure=~base & ~np.isin(session, ["","<NA>","nan","None","NA"])
            chart=np.ones(len(frame),bool)
        else:
            flag=np.where(np.isin(flag,[0.,1.]),flag,np.nan)
            base=np.asarray(bdata["fitBool_baseline"],float).reshape(-1)==1
            exposure=np.asarray(bdata["fitBool_exposures"],float).reshape(-1)==1
            chart=np.zeros(len(frame),bool)
        orig=flag.copy()
        repaired={}
        if frame is b:
            for r in csv.DictReader((root/"reference.csv").open()):
                i,j=int(r["first_row"])-1,int(r["last_row"])
                assert np.all(tags[i:j]==r["deployment"]),r
                chart[i:j]=True
                if int(r["add_starts_per_row"])>0:
                    assert np.all(flag[i:j]==0),r
                    flag[i:j]=1
                    repaired[r["deployment"]]=repaired.get(r["deployment"],0)+j-i
            assert repaired=={"sw19_244a":140,"sw19_255b":117},repaired
        for tagid in np.unique(tags):
            loc=np.flatnonzero((tags==tagid)&np.isfinite(sec))
            tm=np.rint(sec[loc]*1000).astype(np.int64)
            order=np.argsort(tm,kind="stable"); loc=loc[order]; tm=tm[order]
            first=tm[exposure[loc]].min() if exposure[loc].any() else np.iinfo(np.int64).max
            unique=np.r_[True,tm[1:]!=tm[:-1]] & np.r_[tm[:-1]!=tm[1:],True] if len(tm) else np.array([],bool)
            # Retain duplicated time markers as invalid rather than bridge them.
            bad=np.zeros(len(tm),bool)
            for tid,start,end in [("sw19_244a","2019-09-02T15:51","2019-09-02T20:14"),("sw19_255b","2019-09-12T11:04","2019-09-12T18:41")]:
                if tagid==tid: bad=(tm>=utc(start))&(tm<=utc(end))
            out[tagid]=dict(t=tm,d=depth[loc],flag=flag[loc],orig=orig[loc],base=base[loc],pre=tm<first,chart=chart[loc],bad=bad,unique=unique)
    for _,prefix,tags in GROUPS:
        assert all(prefix+x in out for x in tags), (prefix,tags)
    return out

def locate(T,desired):
    ts=T["t"]; l=np.searchsorted(ts,desired-500); r=np.searchsorted(ts,desired+500,side="right")
    return int(l) if r-l==1 and T["unique"][l] else -1
def mask(T,idx,variant):
    ok=T["base"][idx] & np.isfinite(T["d"][idx]) & (T["d"][idx]>=0)
    if variant=="pre": ok &= T["pre"][idx]
    if variant=="omit": ok &= ~T["bad"][idx]
    return np.all(ok)
def flags(T,idx,variant): return T["orig" if variant=="original" else "flag"][idx]
def extract(tables,variant="primary"):
    rows=[]; exclusions={}
    for g,(_,prefix,tags) in enumerate(GROUPS):
        for aa in tags:
            for bb in tags:
                if aa==bb: continue
                di=prefix+aa+">"+prefix+bb; A=tables[prefix+aa]; B=tables[prefix+bb]
                exc=dict.fromkeys(REASONS,0); exclusions[di]=exc
                for k,t in enumerate(B["t"]):
                    bi=[locate(B,t+j*60000) for j in [-4,-3,-2,-1,0]]
                    if min(bi)<0 or bi[-1]!=k: exc[REASONS[0]]+=1; continue
                    if not mask(B,bi,variant): exc[REASONS[1]]+=1; continue
                    bf=flags(B,bi,variant)
                    if not np.all(np.isfinite(bf)) or (variant=="chart" and not np.all(B["chart"][bi])): exc[REASONS[2]]+=1; continue
                    j=np.searchsorted(A["t"],t-120000,side="right")-1
                    if j<0 or A["t"][j]<=t-180000 or not A["unique"][j]: exc[REASONS[3]]+=1; continue
                    s=A["t"][j]; ai=[locate(A,s+h*60000) for h in [-4,-3,-2,-1,0,1]]
                    if min(ai)<0 or ai[-2]!=j: exc[REASONS[3]]+=1; continue
                    if not mask(A,ai,variant): exc[REASONS[4]]+=1; continue
                    af=flags(A,ai[:-1],variant)
                    if not np.all(np.isfinite(af)) or (variant=="chart" and not np.all(A["chart"][ai[:-1]])): exc[REASONS[5]]+=1; continue
                    bd,ad=B["d"][bi],A["d"][ai]
                    if bd[-1]<100 or ad[-1]<100: exc[REASONS[6]]+=1; continue
                    if af[-2]!=0: exc[REASONS[7]]+=1; continue
                    I=float(not (bf[-3] or bf[-2])); C=float(af[-1]); y=float(bf[-1])
                    R=[np.log1p(bd[-1]),(bd[-1]-bd[-2])/100,(bd[-1]-bd[0])/100,np.mean(np.abs(np.diff(bd)))/100,bf[-2],sum(bf[:-1])/4,I]
                    J=R+[np.log1p(ad[-1]),(ad[-1]-ad[-2])/100,(ad[-1]-ad[1])/100,np.mean(np.abs(np.diff(ad)))/100,(ad[-1]-bd[-1])/100,abs(ad[-1]-bd[-1])/100,sum(af[:3])/3,af[2],(t-s-60000)/60000]
                    f=np.searchsorted(A["t"],t+60000); future=np.nan
                    if f<len(A["t"]) and A["t"][f]<t+120000 and A["unique"][f]:
                        prev=locate(A,A["t"][f]-60000)
                        if prev>=0 and mask(A,[prev,f],variant):
                            ff=flags(A,[prev,f],variant)
                            if np.isfinite(ff).all() and ff[0]==0: future=float(ff[1])
                    rows.append((g,di,int(t),J,C,y,int(sum(af[:3])),int(bd[-1]//200),future))
                    exc[REASONS[8]]+=1
    assert rows
    return dict(g=np.array([r[0] for r in rows]),direction=np.array([r[1] for r in rows]),t=np.array([r[2] for r in rows]),X=np.array([r[3] for r in rows]),C=np.array([r[4] for r in rows]),y=np.array([r[5] for r in rows]),older=np.array([r[6] for r in rows]),depthband=np.array([r[7] for r in rows]),future=np.array([r[8] for r in rows])),exclusions

def subset(d,keep): return {k:v[keep] for k,v in d.items()}
def weights(d,indices):
    groups=d["g"][indices]; ds=d["direction"][indices]; w=np.zeros(len(indices))
    for group in np.unique(groups):
        here=groups==group
        dirs=np.unique(ds[here])
        for direction in dirs:
            mask=here&(ds==direction); w[mask]=1/(len(np.unique(groups))*len(dirs)*sum(mask))
    assert np.isclose(w.sum(),1)
    return w
def standard(x,z,w):
    mu=w@x; sd=np.sqrt(w@((x-mu)**2)); sd=np.where(sd<1e-12,1,sd)
    return (x-mu)/sd,(z-mu)/sd,sd
def context(x,z,w):
    xx,zz,_=standard(x,z,w); gate=np.arange(x.shape[1])!=6
    return np.column_stack([np.ones(len(x)),xx,xx**2,x[:,6,None]*xx[:,gate]]),np.column_stack([np.ones(len(z)),zz,zz**2,z[:,6,None]*zz[:,gate]])
def folds(d,penalty,cols=16):
    for g in np.unique(d["g"]):
        tr=np.flatnonzero(d["g"]!=g); te=np.flatnonzero(d["g"]==g)
        w=weights(d,tr); u,v=context(d["X"][tr,:cols],d["X"][te,:cols],w)
        y=d["y"][tr]; gram=u.T@(w[:,None]*u); gram.flat[::len(gram)+1]+=penalty; gram[0,0]-=penalty
        yield g,tr,te,w,u,v,gram,u.T@(w*y)
def fit(f,d,c=None,interaction=False,penalty=.1):
    g,tr,te,w,u,v,gram,rhs=f
    if c is None: return np.clip(v@np.linalg.solve(gram,rhs),0,1),None
    ac=c[:,None] if not interaction else np.column_stack([c,c*d["X"][:,6]])
    a,b,sd=standard(ac[tr],ac[te],w)
    cross=u.T@(w[:,None]*a); extra=a.T@(w[:,None]*a)+penalty*np.eye(a.shape[1])
    system=np.block([[gram,cross],[cross.T,extra]])
    beta=np.linalg.solve(system,np.r_[rhs,a.T@(w*d["y"][tr])])
    pred=np.clip(v@beta[:v.shape[1]]+b@beta[v.shape[1]:],0,1)
    return pred,float(beta[-1]/sd[-1]) if interaction else None
def evaluate(d,p,group):
    ix=np.flatnonzero(d["g"]==group)
    return float(weights(d,ix)@((p[ix]-d["y"][ix])**2))
def score(d,penalty=.1,c=None,prepped=None,full=True,return_predictions=False):
    c=d["C"] if c is None else c
    groups=np.unique(d["g"]); names=["P","R","J","C","G"] if full else ["C","G"]
    pred={k:np.full(len(c),np.nan) for k in names}; slopes={}
    if full:
        for f in folds(d,penalty,7):
            g,tr,te,w,*_=f; pred["P"][te]=w@d["y"][tr]; pred["R"][te],_=fit(f,d,penalty=penalty)
    for f in (folds(d,penalty) if prepped is None else prepped):
        g,tr,te,*_=f
        if full: pred["J"][te],_=fit(f,d,penalty=penalty)
        pred["C"][te],_=fit(f,d,c,penalty=penalty)
        pred["G"][te],slopes[int(g)]=fit(f,d,c,True,penalty)
    bygroup=[]
    for g in groups:
        sel=d["g"]==g
        row={"group":GROUPS[g][0],"n":int(sum(sel)),"brier":{k:evaluate(d,p,g) for k,p in pred.items()},"interaction":slopes[int(g)]}
        if full:
            row["directions"]={di:{"n":int(sum(sel&(d["direction"]==di))),"brier":{k:float(np.mean((p[sel&(d["direction"]==di)]-d["y"][sel&(d["direction"]==di)])**2)) for k,p in pred.items()}} for di in np.unique(d["direction"][sel])}
            row["strata"]={}
            for i in [0,1]:
                for j in [0,1]:
                    here=sel&(d["X"][:,6]==i)&(c==j); n=int(sum(here))
                    row["strata"][f"I{i}C{j}"]={"n":n,"positive":int(sum(d["y"][here])),"rate":float(np.mean(d["y"][here])) if n else None}
            row["supported"]=row["n"]>=100 and all(x["n"]>=10 for x in row["strata"].values())
        row["gain"]=row["brier"]["C"]-row["brier"]["G"]; bygroup.append(row)
    brier={k:float(np.mean([r["brier"][k] for r in bygroup])) for k in names}
    gain=brier["C"]-brier["G"]
    if not full: return gain
    gains=np.array([r["gain"] for r in bygroup]); rng=np.random.default_rng(20261228)
    ci=np.quantile(rng.choice(gains,(10000,len(gains)),replace=True).mean(axis=1),[.025,.975])
    support=sum(r["supported"] for r in bygroup); pos=int(sum(gains>0)); ps=sum(r["interaction"]>0 for r in bygroup)
    out={"n":len(c),"groups":len(groups),"supported":support,"brier":brier,"gain":gain,"relative_gain":gain/brier["C"],"relative_gain_over_joint":(brier["J"]-brier["G"])/brier["J"],"positive_dates":pos,"positive_slopes":ps,"bootstrap95":ci.tolist(),"sign_test_one_sided":sum(math.comb(len(groups),k) for k in range(pos,len(groups)+1))/2**len(groups),"largest_date_omitted_gain":float(np.delete(gains,np.argmax([r["n"] for r in bygroup])).mean()) if len(groups)>1 else None,"delete_one_gains":{r["group"]:float(np.delete(gains,i).mean()) for i,r in enumerate(bygroup)},"bygroup":bygroup}
    out["verdict"]="under-supported" if support<5 else ("exploratory support" if gain/brier["C"]>=.01 and brier["G"]<min(brier["J"],brier["R"]) and pos>=math.ceil(.75*len(groups)) and ps>=math.ceil(.75*len(groups)) and ci[0]>0 else "not supported")
    return (out,pred) if return_predictions else out
def decoys(d,observed):
    cells={}
    for i,k in enumerate(zip(d["g"],d["direction"],d["X"][:,6],d["older"],d["depthband"])):
        cells.setdefault(k,[]).append(i)
    cell=[np.array(sorted(v,key=lambda i:d["t"][i])) for v in cells.values() if len(v)>1]
    rng=np.random.default_rng(20261229); prep=list(folds(d,.1)); gains=[]; changed=[]
    for _ in range(199):
        cue=d["C"].copy()
        for ix in cell: cue[ix]=np.roll(cue[ix],int(rng.integers(1,len(ix))))
        changed.append(float(np.mean(cue!=d["C"])))
        gains.append(score(d,c=cue,prepped=prep,full=False))
    return {"draws":199,"gains":gains,"mean":float(np.mean(gains)),"quantiles":np.quantile(gains,[.025,.5,.975]).tolist(),"fraction_ge_observed":float(np.mean(np.asarray(gains)>=observed)),"mean_fraction_changed":float(np.mean(changed)),"cells":len(cells),"rotatable_cells":len(cell)}
def run(root):
    tables=load(root); d,exc=extract(tables); print("primary",len(d["C"]),flush=True)
    out={"primary":score(d),"exclusions":exc}
    print("primary",out["primary"]["brier"],out["primary"]["verdict"],flush=True)
    out["permutation"]=decoys(d,out["primary"]["gain"]); print("rotation done",flush=True)
    future=subset(d,np.isfinite(d["future"])); out["future"]={"past":score(future),"future":score(future,c=future["future"])}
    keep=[]; previous={}
    for i,(di,t) in enumerate(zip(d["direction"],d["t"])):
        if di not in previous or t-previous[di]>=300000: keep.append(i); previous[di]=t
    out["sensitivities"]={"nonoverlap":score(subset(d,keep)),"lambda_003":score(d,.03),"lambda_03":score(d,.3)}
    for variant in ["original","omit","pre","chart"]:
        dv,ex=extract(tables,variant); print(variant,len(dv["C"]),flush=True)
        out["sensitivities"][variant]=score(dv); out["sensitivities"][variant]["exclusions"]=ex
    return out
if __name__=="__main__":
    parser=argparse.ArgumentParser(); parser.add_argument("input_dir"); parser.add_argument("--output",required=True); a=parser.parse_args()
    out=run(a.input_dir)
    Path(a.output).write_text(json.dumps(out,indent=2,sort_keys=True,allow_nan=False)+"\n")
