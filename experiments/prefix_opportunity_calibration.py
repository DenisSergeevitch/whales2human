"""External Kogia marked-start method calibration; no biological inference."""
import argparse, ast, csv, hashlib, random
from collections import Counter, defaultdict
from pathlib import Path
import numpy as np
from scipy.optimize import minimize
from scipy.special import expit

PINS = {
    "all_bursts_revised.csv": "1b7170fd862d064c76580b9f64d7bc001ba83ccaa1635c6b576aef34bda90b1e",
    "encounters_social_timing.csv": "3a8e89a12d141b1c86225a67d35a7e8e7d827e91fffd21288ac7b54e1f8dc542",
}
S=10**9
def read(folder,name):
    p=folder/name
    assert hashlib.sha256(p.read_bytes()).hexdigest()==PINS[name]
    return list(csv.DictReader(p.open(newline="")))

def load(folder, coalesce=False):
    meta={r["encounter_id"]:r for r in read(folder,"encounters_social_timing.csv")}
    groups=defaultdict(list); bad=defaultdict(set)
    for i,r in enumerate(read(folder,"all_bursts_revised.csv")):
        e=r["encounter_id"]; m=meta[e]; assert r["recording_key"]==m["recording_key"]
        try:
            ici=ast.literal_eval(r["ici_ms"]); gaps=[round(float(g)*S/1000) for g in ici]
            assert len(gaps)==int(r["n_clicks"])-1 and all((0<=g if coalesce else 0<g) and g<=2*S+1 for g in gaps)
            start=round(float(r["t_start_s"])*S)
            clicks=tuple(np.cumsum([start]+gaps,dtype=np.int64).tolist())
            assert abs(clicks[-1]-round(float(r["t_end_s"])*S))<=S//1000
            assert -S//1000<=clicks[0] and clicks[-1]<=round(float(m["wav_duration_s"])*S)+S//1000
            if coalesce: clicks=tuple(dict.fromkeys(clicks))
            groups[e].append(dict(i=i,track=int(r["source_track"]),clicks=clicks,
                                  start=clicks[0],third=clicks[2] if len(clicks)>=3 else None))
        except (ValueError,TypeError,SyntaxError,AssertionError,IndexError):
            bad[e].add(i)
    for e,m in meta.items():
        if m["time_warning"]!="used_wav_duration": bad[e].add(-1)
    return meta,groups,bad

def build(folder, coalesce=False):
    meta,groups,bad=load(folder, coalesce); out=[]; gates=Counter(); per=defaultdict(Counter)
    for e,m in sorted(meta.items()):
        g=groups[e]; c=per[e]
        if bad[e]:
            c["excluded_file"]=1; c["failed_rows"]=len(bad[e]-{-1})
            c["duration_warning"]=int(-1 in bad[e]);continue
        D=round(float(m["wav_duration_s"])*S)
        for a in g:
            c["candidates"]+=1
            q=a["third"]; start=a["start"]; A=a["track"]
            if q is None: c["under_three"]+=1; continue
            if q<30*S or q+3*S>D: c["file_edges"]+=1; continue
            prior=[r for r in g if r["third"] is not None and start-30*S<=r["third"]<start]
            own=[r for r in prior if r["track"]==A]; other=[r for r in prior if r["track"]!=A]
            if not own or not other: c["missing_history"]+=1;continue
            def latest(seq):
                t=max(r["third"] for r in seq)
                return [r for r in seq if r["third"]==t]
            aa,bb=latest(own),latest(other)
            if len(aa)!=1 or len(bb)!=1: c["tied_history"]+=1;continue
            pa,pb=aa[0],bb[0]; B=pb["track"]
            visible=[r for r in g if r["third"] is not None and r["third"]<=q]
            if any(r["track"]==B and start<=r["start"]<=q for r in visible):
                c["B_confirmed_start"]+=1;continue
            def visclick(r):return [v for v in r["clicks"] if v<=q]
            if any(abs(v-w)<=2*S//1000 for r in visible if r["track"]==B for v in visclick(r) for w in a["clicks"][:3]):
                c["collision"]+=1;continue
            def last(track,skip=None):
                return max(v for r in visible if r["track"]==track and r["i"]!=skip for v in visclick(r))
            def count(track):
                return sum(q-10*S<=v for r in visible if r["track"]==track for v in visclick(r))
            recent=[r for r in visible if q-30*S<=r["third"]<=q]
            la=np.log((pa["third"]-pa["start"])/S);lb=np.log((pb["third"]-pb["start"])/S)
            f=[np.log1p((q-pa["third"])/S),np.log1p((q-pb["third"])/S),
               np.log1p((q-last(B))/S),np.log1p((q-last(A,a["i"]))/S),la,lb,
               sum(r["track"]==A for r in recent),sum(r["track"]==B for r in recent),
               sum(r["track"] not in (A,B) for r in recent),count(A),count(B)]
            cue=la-np.log((q-start)/S)
            target=sorted((r["start"],r["i"]) for r in g if r["track"]==B and q<r["start"]<=q+3*S)
            started=sum(r["track"]==B and start<=r["start"]<=q and (r["third"] is None or r["third"]>q) for r in g)
            c["issued"]+=1; c["positives"]+=bool(target); c["already_started_later_confirmed"]+=bool(started)
            out.append(dict(file=e,block=int(m["recording_key"][1:])//10,i=a["i"],A=A,B=B,
                            priorA=pa["i"],priorB=pb["i"],issue=q,features=list(map(float,f)),cue=float(cue),
                            y=int(bool(target)),y100=int(any(v>q+S//10 for v,_ in target)),
                            target=target[0][1] if target else -1,already=int(bool(started))))
        gates.update(c)
    return out,per,gates

def model(train, cols):
    X=np.array([r["features"]+[r["cue"]] for r in train])[:,:cols]
    y=np.array([r["y"] for r in train]); ns=Counter(r["file"] for r in train)
    w=np.array([len(train)/len(ns)/ns[r["file"]] for r in train])
    if not cols: return lambda r: float(np.average(y,weights=w)), 0.
    mu=np.average(X,axis=0,weights=w); sd=np.sqrt(np.average((X-mu)**2,axis=0,weights=w));sd[sd==0]=1
    Z=np.column_stack([np.ones(len(X)),(X-mu)/sd])
    def obj(b):
        z=Z@b; v=np.dot(w,np.logaddexp(0,z)-y*z)+np.dot(b[1:],b[1:])/2
        grad=Z.T@(w*(expit(z)-y));grad[1:]+=b[1:]
        return v,grad
    fit=minimize(obj,np.zeros(cols+1),jac=True,method="L-BFGS-B",options={"ftol":1e-14,"gtol":1e-9,"maxiter":2000})
    assert fit.success, fit.message
    def predict(r):
        x=np.array(r["features"]+[r["cue"]])[:cols]
        return float(expit(fit.x[0]+((x-mu)/sd)@fit.x[1:]))
    return predict,float(fit.x[-1])

def score(rows, name, y="y", weighted=True):
    losses=defaultdict(list)
    for r in rows:losses[r["file"]].append((r[name]-r[y])**2)
    if not losses:return float("nan")
    if weighted:return float(np.mean([np.mean(v) for v in losses.values()]))
    return float(np.mean([x for v in losses.values() for x in v]))

def report(rows,per,gates):
    print("GATES",dict(gates))
    for k,c in sorted(per.items()):print("FILE GATES",k,dict(c))
    blocks=sorted({r["block"] for r in rows}); files=sorted({r["file"] for r in rows})
    print("SUPPORT",len(rows),len(files),len(blocks),sum(r["y"] for r in rows),sum(r["already"] for r in rows))
    if len(blocks)<2 or len({r["y"] for r in rows})<2:
        print("INCONCLUSIVE no fit support"); return
    slopes={}
    for b in blocks:
        train=[r for r in rows if r["block"]!=b]; test=[r for r in rows if r["block"]==b]
        if len({r["y"] for r in train})<2:
            print("INCONCLUSIVE one-class training",b);return
        for name,cols in (("p0",0),("p1",11),("p2",12)):
            fit,coef=model(train,cols)
            for r in test:r[name]=fit(r)
            if name=="p2":
                slopes[b]=coef
                for file in sorted({r["file"] for r in test}):
                    chunk=sorted((r for r in test if r["file"]==file),key=lambda r:(r["issue"],r["i"]))
                    if len(chunk)>1:
                        for r,n in zip(chunk,chunk[1:]+chunk[:1]):r["shift"]=fit({**r,"cue":n["cue"]})
        print("BLOCK",b,len(test),sum(r["y"] for r in test),score(test,"p1"),score(test,"p2"),slopes[b])
    a,b=score(rows,"p1"),score(rows,"p2")
    print("PRIMARY",score(rows,"p0"),a,b,a-b,"pooled",score(rows,"p1",weighted=False),score(rows,"p2",weighted=False))
    gains={}
    for f in files:
        rr=[r for r in rows if r["file"]==f];gains[f]=score(rr,"p1")-score(rr,"p2")
        print("FILE SCORE",f,len(rr),sum(r["y"] for r in rr),score(rr,"p1"),score(rr,"p2"),gains[f])
    largest=max(files,key=lambda f:(sum(r["file"]==f for r in rows),f))
    omit=[r for r in rows if r["file"]!=largest];drop=score(omit,"p1")-score(omit,"p2")
    print("OMIT LARGEST",largest,len(omit),drop)
    shifted=[r for r in rows if "shift" in r]
    act,rot=score(shifted,"p2"),score(shifted,"shift")
    print("SHIFT",len(shifted),score(shifted,"p1"),act,rot)
    print("100MS",sum(r["y100"] for r in rows),score(rows,"p1","y100"),score(rows,"p2","y100"))
    print("BLOCK OMIT",[(k,score([r for r in rows if r["block"]!=k],"p1")-score([r for r in rows if r["block"]!=k],"p2")) for k in blocks])
    vals=[[gains[f] for f in files if next(r["block"] for r in rows if r["file"]==f)==k] for k in blocks]
    rng=random.Random(1346);dist=[]
    for _ in range(10000):
        chosen=rng.choices(vals,k=len(vals));dist.append(sum(sum(v) for v in chosen)/sum(map(len,chosen)))
    print("BLOCK BOOTSTRAP",np.quantile(dist,[.025,.975]))
    support=len(rows)>=100 and len(files)>=10 and len(blocks)>=5 and 20<=sum(r["y"] for r in rows)<=len(rows)-20
    print("VERDICT", "INCONCLUSIVE" if not support else "PASS" if a-b>=.005 and sum(v>0 for v in slopes.values())*3>=2*len(blocks) and sum(v>0 for v in gains.values())*2>=len(files) and drop>0 and act<rot else "FAIL",
          "positive slopes/files",sum(v>0 for v in slopes.values()),sum(v>0 for v in gains.values()))
    for r in sorted(rows,key=lambda r:(r["p1"]-r["y"])**2-(r["p2"]-r["y"])**2)[:3]:
        print("WORST",r["file"],r["i"],r["B"],r["target"],r["y"],r["p1"],r["p2"])

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("folder",type=Path);p.add_argument("--details",type=Path,required=True)
    p.add_argument("--coalesce",action="store_true",help="Post-primary sensitivity only")
    arg=p.parse_args();rows,per,g=build(arg.folder,arg.coalesce);report(rows,per,g)
    if rows:
        keys=list(dict.fromkeys(k for r in rows for k in r))
        with arg.details.open("w",newline="") as f:
            w=csv.DictWriter(f,fieldnames=keys);w.writeheader();w.writerows(rows)

if __name__=="__main__":main()
