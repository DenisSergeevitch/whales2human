"""Frozen S160W dose forecast. Only aggregate outcomes are emitted."""
import argparse,csv,hashlib,json,math,warnings
from pathlib import Path
from datetime import datetime,timezone
import numpy as np
import rdata
FILES={"Supplementary_data.Rdata":"aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8","reference.csv":"e15928740edb2c4bf55448881eb01d27ce74e74dec62c82b9da954c380af6f61"}
GROUPS9=[("241",["241a","241b"]),("243",["243a"]),("244-245",["244a","245a"]),("248",["248b"]),("250",["250a"]),("253",["253c"]),("254",["254a"]),("255",["255b","255c"]),("259",["259b"])]
GROUPS7=["241","243","244-245","248","250","253-254-255","259"]
MAP9={"sw19_"+tag:g for g,short in GROUPS9 for tag in short}
MAP7={tag:"253-254-255" if g in ["253","254","255"] else g for tag,g in MAP9.items()}
REASONS=["missing run history/follow-up","missing flag/variant mask","invalid depth","shallow","invalid history context","invalid range","eligible"]
def utc(s): return int(datetime.fromisoformat(s).replace(tzinfo=timezone.utc).timestamp()*1000)
def load(root):
    root=Path(root)
    for f,h in FILES.items():assert hashlib.sha256((root/f).read_bytes()).hexdigest()==h,f
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        workspace=rdata.read_rda(root/"Supplementary_data.Rdata")
    m=workspace["mtab"];assert len(m)==17710
    A={k:np.asarray(m[k],float) for k in ["datetime","SEL_max_incr","SL_hrange_min","NS","TS","depth_first","BUZZ_pres","fluken","solarnoon","Bathy_First"]}
    A["t"]=np.rint(A.pop("datetime")*1000).astype(np.int64)
    A["tag"]=np.asarray(m["ind"],str);A["fit"]=np.asarray(workspace["fitBool_exposures"],float).reshape(-1)==1
    A["orig"]=A["BUZZ_pres"].copy();A["chart"]=np.zeros(len(m),bool);fix={}
    for r in csv.DictReader((root/"reference.csv").open()):
        l,j=int(r["first_row"])-1,int(r["last_row"])
        assert np.all(A["tag"][l:j]==r["deployment"])
        A["chart"][l:j]=True
        if int(r["add_starts_per_row"])>0:
            assert np.all(A["BUZZ_pres"][l:j]==0)
            A["BUZZ_pres"][l:j]=1
            fix[r["deployment"]]=fix.get(r["deployment"],0)+j-l
    assert fix=={"sw19_244a":140,"sw19_255b":117},fix
    A["bad"]=np.zeros(len(m),bool)
    for tag,a,b in [("sw19_244a","2019-09-02T15:51","2019-09-02T20:14"),("sw19_255b","2019-09-12T11:04","2019-09-12T18:41")]:
        A["bad"]|=(A["tag"]==tag)&(A["t"]>=utc(a))&(A["t"]<=utc(b))
    return A
def runs(A):
    out={}
    for tag in MAP9:
        ix=np.flatnonzero(A["tag"]==tag); ix=ix[np.argsort(A["t"][ix],kind="stable")]
        ts=A["t"][ix]; unique=np.r_[True,ts[1:]!=ts[:-1]]&np.r_[ts[1:]!=ts[:-1],True]
        ok=unique&A["fit"][ix]&np.isfinite(A["SEL_max_incr"][ix])&(A["SEL_max_incr"][ix]>0)&(A["NS"][ix]==0)&(A["TS"][ix]==0)
        seq=[];active=[]
        for i,good in zip(ix,ok):
            if not good or (active and A["t"][i]-A["t"][active[-1]]!=60000):
                if active:seq.append(np.array(active));active=[]
            if good:active.append(i)
        if active:seq.append(np.array(active))
        out[tag]=seq
    return out
def extract(A,variant="primary"):
    marks=A["orig" if variant=="original" else "BUZZ_pres"];data=[];exc={};inventory={}
    for tag,seq in runs(A).items():
        inventory[tag]=[len(r) for r in seq]
        for order,run in enumerate(seq,1):
            label=f"{tag}/{order}";counts=dict.fromkeys(REASONS,0);exc[label]=counts
            for k in range(len(run)):
                if k<5 or k+2>=len(run):counts[REASONS[0]]+=1;continue
                required=run[k-5:k+3];past=required[:5];target=required[5:];i=target[0];cue=past[3]
                buzz=marks[required]
                if not np.isin(buzz,[0.,1.]).all() or (variant=="omit" and A["bad"][required].any()) or (variant=="chart" and not A["chart"][required].all()):
                    counts[REASONS[1]]+=1;continue
                dep=A["depth_first"][required[:6]]
                if not np.isfinite(dep).all() or np.any(dep< -10):counts[REASONS[2]]+=1;continue
                dep=np.maximum(dep,0.)
                if dep[5]<100:counts[REASONS[3]]+=1;continue
                fl=A["fluken"][past];hour=A["solarnoon"][past[-1]];bathy=A["Bathy_First"][past[-1]]
                if not np.isfinite(fl).all() or np.any(fl<0) or not np.isfinite(hour) or not np.isfinite(bathy) or bathy>=0:
                    counts[REASONS[4]]+=1;continue
                rang=A["SL_hrange_min"][[past[0],cue]]
                if not np.isfinite(rang).all() or np.any(rang<=0) or np.any(rang>25):counts[REASONS[5]]+=1;continue
                elapsed=k-2
                R=[np.log1p(dep[5]),(dep[5]-dep[4])/100,(dep[5]-dep[0])/100,np.mean(np.abs(np.diff(dep)))/100,buzz[4],np.mean(buzz[:5]),fl[-1],np.mean(fl),np.sin(2*np.pi*hour/24),np.cos(2*np.pi*hour/24),np.log1p(abs(bathy))]
                J=R+[elapsed,order,rang[1],rang[1]-rang[0]]
                future=A["SEL_max_incr"][run[k+3]] if k+3<len(run) else np.nan
                data.append((MAP7[tag],MAP9[tag],tag,label,int(A["t"][i]),elapsed,J,float(A["SEL_max_incr"][cue]),buzz[5:].copy(),float(future)))
                counts[REASONS[6]]+=1
    assert data
    names=["g","g9","tag","run","t","elapsed","X","dose","Y","future"]
    return {n:np.array([r[k] for r in data]) for k,n in enumerate(names)},exc,inventory
def subset(d,idx):return {k:v[idx] for k,v in d.items()}
def weights(d,ix):
    G=d["g"][ix];T=d["tag"][ix];R=d["run"][ix];w=np.zeros(len(ix));groups=np.unique(G)
    for g in groups:
        gg=G==g;tags=np.unique(T[gg])
        for tag in tags:
            tt=gg&(T==tag);runs=np.unique(R[tt])
            for r in runs:
                rr=tt&(R==r);w[rr]=1/(len(groups)*len(tags)*len(runs)*rr.sum())
    assert np.isclose(w.sum(),1)
    return w
def standard(a,b,w):
    m=np.sum(a*w[:,None],axis=0);s=np.sqrt(np.sum((a-m)**2*w[:,None],axis=0));s=np.where(s<1e-12,1,s)
    return (a-m)/s,(b-m)/s,s
def design(a,b,w):
    x,z,_=standard(a,b,w)
    return np.column_stack([np.ones(len(x)),x,x*x]),np.column_stack([np.ones(len(z)),z,z*z])
def folds(d,penalty,cols=15):
    y=d["Y"].mean(axis=1)
    for g in np.unique(d["g"]):
        tr=np.flatnonzero(d["g"]!=g);te=np.flatnonzero(d["g"]==g);w=weights(d,tr)
        a,b=design(d["X"][tr,:cols],d["X"][te,:cols],w)
        G=np.einsum("ni,nj,n->ij",a,a,w);G.flat[::len(G)+1]+=penalty;G[0,0]-=penalty
        rhs=np.einsum("ni,n,n->i",a,w,y[tr])
        yield g,tr,te,w,a,b,G,rhs,y[tr]
def fit(f,dose=None,penalty=.1):
    g,tr,te,w,a,b,G,rhs,y=f
    if dose is None:
        beta=np.linalg.solve(G,rhs);return np.clip(np.sum(b*beta,axis=1),0,1),None
    x,z,sd=standard(dose[tr,None],dose[te,None],w);x=x[:,0];z=z[:,0]
    c=np.einsum("ni,n,n->i",a,w,x)
    system=np.block([[G,c[:,None]],[c[None,:],np.array([[np.sum(w*x*x)+penalty]])]])
    beta=np.linalg.solve(system,np.r_[rhs,np.sum(w*x*y)])
    return np.clip(np.sum(b*beta[:-1],axis=1)+z*beta[-1],0,1),float(beta[-1]/sd[0])
def group_loss(d,p,g):
    ix=np.flatnonzero(d["g"]==g);y=d["Y"][ix];l=np.mean((p[ix,None]-y)**2,axis=1)
    return float(np.sum(weights(d,ix)*l))
def score(d,penalty=.1,dose=None,full=True,prepared=None,return_predictions=False):
    dose=d["dose"] if dose is None else dose;groups=np.unique(d["g"]);names=["P","R","J","D"] if full else ["J","D"]
    pred={name:np.full(len(dose),np.nan) for name in names};slopes={}
    if full:
        for f in folds(d,penalty,11):
            g,tr,te,w,*_=f;pred["P"][te]=np.sum(w*d["Y"][tr].mean(axis=1));pred["R"][te],_=fit(f,penalty=penalty)
    for f in (folds(d,penalty) if prepared is None else prepared):
        g,tr,te,*_=f
        pred["J"][te],_=fit(f,penalty=penalty)
        pred["D"][te],slopes[g]=fit(f,dose,penalty)
    assert all(np.isfinite(p).all() for p in pred.values())
    bs={k:float(np.mean([group_loss(d,p,g) for g in groups])) for k,p in pred.items()}
    if not full:return bs["J"]-bs["D"]
    by=[]
    for g in groups:
        sel=d["g"]==g;n=int(sel.sum());pos=int(d["Y"][sel].sum());neg=3*n-pos;iqr=float(np.diff(np.quantile(dose[sel],[.25,.75]))[0]);scores={k:group_loss(d,p,g) for k,p in pred.items()}
        perrun={}
        for r in np.unique(d["run"][sel]):
            rr=sel&(d["run"]==r);perrun[r]={"n":int(rr.sum()),"marks":int(d["Y"][rr].sum()),"brier":{k:float(np.mean((p[rr,None]-d["Y"][rr])**2)) for k,p in pred.items()}}
        by.append({"group":str(g),"n":n,"positive_marks":pos,"negative_marks":neg,"dose_iqr":iqr,"supported":n>=30 and iqr>=5 and pos>=10 and neg>=10,"dose_slope":slopes[g],"brier":scores,"gain":scores["J"]-scores["D"],"runs":perrun})
    gain=bs["J"]-bs["D"];gains=np.array([r["gain"] for r in by]);n=len(groups)
    boot=np.quantile(np.random.default_rng(20261228).choice(gains,(10000,n),replace=True).mean(axis=1),[.025,.975]);positives=int(sum(gains>0));negative=sum(r["dose_slope"]<0 for r in by);support=sum(r["supported"] for r in by)
    passed=gain/bs["J"]>=.01 and bs["D"]<bs["R"] and positives>=math.ceil(.75*n) and negative>=math.ceil(.75*n) and boot[0]>0
    out={"n":len(dose),"groups":n,"supported":support,"brier":bs,"gain":gain,"relative_gain":gain/bs["J"],"positive_groups":positives,"negative_slopes":negative,"bootstrap95":boot.tolist(),"sign_tail":sum(math.comb(n,j) for j in range(positives,n+1))/2**n,"largest_omitted_gain":float(np.delete(gains,np.argmax([r["n"] for r in by])).mean()) if n>1 else None,"delete_one_gains":{r["group"]:float(np.delete(gains,i).mean()) for i,r in enumerate(by)},"bygroup":by,"verdict":"under-supported" if support<5 else ("exploratory forecast support" if passed else "not supported")}
    return (out,pred) if return_predictions else out
def decoys(d,obs):
    cells={}
    for i,k in enumerate(zip(d["run"],d["elapsed"]//8)):cells.setdefault(k,[]).append(i)
    rot=[np.array(sorted(v,key=lambda i:d["t"][i])) for v in cells.values() if len(v)>1]
    f=list(folds(d,.1));rng=np.random.default_rng(20261229);gains=[];changed=[]
    for _ in range(199):
        c=d["dose"].copy()
        for ix in rot:c[ix]=np.roll(c[ix],int(rng.integers(1,len(ix))))
        changed.append(float(np.mean(c!=d["dose"])))
        gains.append(score(d,dose=c,full=False,prepared=f))
    return {"draws":199,"gains":gains,"cells":len(cells),"rotatable":len(rot),"mean_changed":float(np.mean(changed)),"mean_gain":float(np.mean(gains)),"quantiles":np.quantile(gains,[.025,.5,.975]).tolist(),"fraction_ge_observed":float(np.mean(np.array(gains)>=obs))}
def run(root):
    A=load(root);d,exc,inv=extract(A)
    out={"inventory":inv,"exclusions":exc,"primary":score(d)}
    print("primary",out["primary"]["n"],out["primary"]["brier"],out["primary"]["verdict"],flush=True)
    out["rotation"]=decoys(d,out["primary"]["gain"]);print("rotation done",flush=True)
    common=subset(d,np.isfinite(d["future"]));out["future"]={"past":score(common),"future":score(common,dose=common["future"])}
    alt9=dict(d,g=d["g9"]);keep=[];last={}
    for i,(r,t) in enumerate(zip(d["run"],d["t"])):
        if r not in last or t-last[r]>=180000:keep.append(i);last[r]=t
    out["sensitivity"]={"nine_experiments":score(alt9),"nonoverlap":score(subset(d,keep)),"lambda_003":score(d,.03),"lambda_03":score(d,.3)}
    for v in ["original","omit","chart"]:
        dv,ex,_=extract(A,v);out["sensitivity"][v]=score(dv);out["sensitivity"][v]["exclusions"]=ex
    return out
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("input_dir");p.add_argument("--output",required=True);a=p.parse_args()
    Path(a.output).write_text(json.dumps(run(a.input_dir),indent=2,sort_keys=True,allow_nan=False)+"\n")
