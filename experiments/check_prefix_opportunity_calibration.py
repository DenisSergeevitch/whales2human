"""Independent Decimal event reconstruction and IRLS model replay."""
import argparse, ast, csv, hashlib, math
from collections import Counter, defaultdict
from decimal import Decimal as D
from pathlib import Path
import numpy as np

PINS={
 "all_bursts_revised.csv":"1b7170fd862d064c76580b9f64d7bc001ba83ccaa1635c6b576aef34bda90b1e",
 "encounters_social_timing.csv":"3a8e89a12d141b1c86225a67d35a7e8e7d827e91fffd21288ac7b54e1f8dc542"}
def read(p):
    assert hashlib.sha256(p.read_bytes()).hexdigest()==PINS[p.name]
    return list(csv.DictReader(p.open(newline="")))

def rebuild(folder,coalesced):
    meta=read(folder/"encounters_social_timing.csv")
    raw=read(folder/"all_bursts_revised.csv")
    answer={}; funnel=Counter(); zero=Counter(); good=0
    for m in meta:
        if m["time_warning"]!="used_wav_duration":continue
        enc=m["encounter_id"]; duration=D(m["wav_duration_s"])
        complete={}; failed=False; tracks={}; starts={}
        for i,r in enumerate(raw):
            if r["encounter_id"]!=enc:continue
            assert r["recording_key"]==m["recording_key"]
            gaps=[D(str(v))/1000 for v in ast.literal_eval(r["ici_ms"])]
            if 0 in gaps:zero[enc]+=1
            q=[D(r["t_start_s"])]
            for delta in gaps:q.append(q[-1]+delta)
            if (len(q)!=int(r["n_clicks"]) or min(gaps,default=D(1))<0 or max(gaps,default=D(0))>D("2.000000001")
                or (not coalesced and 0 in gaps) or abs(q[-1]-D(r["t_end_s"]))>D(".001")
                or q[0]<D("-.001") or q[-1]>duration+D(".001")):
                failed=True
            starts[i]=q[0];tracks[i]=int(r["source_track"])
            complete[i]=sorted(set(q)) if coalesced else q
        if failed:continue
        good+=1
        thirds={i:q[2] for i,q in complete.items() if len(q)>=3}
        for i,full in complete.items():
            funnel["candidates"]+=1
            if len(full)<3:funnel["under_three"]+=1;continue
            start=full[0];t=full[2];a=tracks[i]
            if t<D(30) or t+3>duration:funnel["file_edges"]+=1;continue
            # Reconstruct only marks that were confirmed at issue, discarding all later clicks.
            visible={j:[p for p in complete[j] if p<=t] for j,u in thirds.items() if u<=t}
            earlier=sorted((u,j) for j,u in thirds.items() if start-30<=u<start)
            origins=[(u,j) for u,j in earlier if tracks[j]==a]
            others=[(u,j) for u,j in earlier if tracks[j]!=a]
            if not origins or not others:funnel["missing_history"]+=1;continue
            u,pa=origins[-1];v,pb=others[-1]
            if sum(x==u for x,j in origins)>1 or sum(x==v for x,j in others)>1:
                funnel["tied_history"]+=1;continue
            b=tracks[pb]
            bpulses=sorted(p for j,q in visible.items() if tracks[j]==b for p in q)
            apast=sorted(p for j,q in visible.items() if tracks[j]==a and j!=i for p in q)
            if any(start<=starts[j]<=t and tracks[j]==b for j in visible):
                funnel["B_confirmed_start"]+=1;continue
            if any(-D(".002")<=p-z<=D(".002") for z in visible[i][:3] for p in bpulses):
                funnel["collision"]+=1;continue
            # Target never used in feature construction.
            last=[t-u,t-v,t-bpulses[-1],t-apast[-1]]
            lpa=math.log(float(u-starts[pa]));lpb=math.log(float(v-starts[pb]))
            categor=Counter(tracks[j] for j,q in visible.items() if q[2]>=t-30)
            apulses=sorted(p for j,q in visible.items() if tracks[j]==a for p in q)
            x=[math.log1p(float(delta)) for delta in last]+[lpa,lpb,categor[a],categor[b],
                sum(n for k,n in categor.items() if k not in (a,b)),
                sum(p>=t-10 for p in apulses),sum(p>=t-10 for p in bpulses)]
            cue=lpa-math.log(float(t-start))
            targets=sorted((on,j) for j,on in starts.items() if tracks[j]==b and t<on<=t+3)
            already=any(tracks[j]==b and start<=on<=t and (j not in thirds or thirds[j]>t) for j,on in starts.items())
            answer[i]=(enc,int(m["recording_key"][1:])//10,a,b,pa,pb,int(t*10**9),int(bool(targets)),
                       int(any(on>t+D(".1") for on,j in targets)),targets[0][1] if targets else -1,int(already),x,cue)
            funnel["issued"]+=1;funnel["positives"]+=bool(targets);funnel["already_started_later_confirmed"]+=already
    print("STRICT ZERO DIAGNOSTIC",sum(zero.values()),len(zero),"accepted files",good,"funnel",dict(funnel))
    return answer

def irls(X,y,w):
    # Independently solve penalized score equations using Newton steps.
    mu=(w[:,None]*X).sum(0)/w.sum();sd=np.sqrt((w[:,None]*(X-mu)**2).sum(0)/w.sum());sd[sd==0]=1
    Z=np.c_[np.ones(len(X)),(X-mu)/sd]; R=np.eye(Z.shape[1]);R[0,0]=0
    b=np.zeros(Z.shape[1])
    sigmoid=lambda z:1/(1+np.exp(-np.clip(z,-700,700)))
    def loss(b):
        z=Z@b;return (w*(np.logaddexp(0,z)-y*z)).sum()+.5*b@R@b
    for _ in range(100):
        p=sigmoid(Z@b);g=Z.T@(w*(p-y))+R@b
        if np.max(np.abs(g))<1e-8:break
        H=Z.T@((w*p*(1-p))[:,None]*Z)+R
        d=np.linalg.solve(H,g);f=loss(b);step=1.
        while loss(b-step*d)>f+1e-12 and step>1e-8:step*=.5
        b-=step*d
    assert np.max(np.abs(Z.T@(w*(sigmoid(Z@b)-y))+R@b))<1e-6
    return lambda x:sigmoid(b[0]+((x-mu)/sd)@b[1:]),b[-1]

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("folder",type=Path);p.add_argument("details",type=Path);p.add_argument("--coalesce",action="store_true");args=p.parse_args()
    alt=rebuild(args.folder,args.coalesce); given={int(r["i"]):r for r in csv.DictReader(args.details.open(newline=""))}
    assert alt.keys()==given.keys()
    fields=("file","block","A","B","priorA","priorB","issue","y","y100","target","already")
    for i,ans in alt.items():
        r=given[i]
        for k,v in zip(fields,ans):assert str(v)==r[k],(i,k,v,r[k])
        np.testing.assert_allclose(ans[-2],ast.literal_eval(r["features"]),atol=1e-10,rtol=0)
        np.testing.assert_allclose(ans[-1],float(r["cue"]),atol=1e-10,rtol=0)
    ids=sorted(alt);X=np.array([alt[i][-2]+[alt[i][-1]] for i in ids]);y=np.array([alt[i][7] for i in ids])
    block=np.array([alt[i][1] for i in ids]);files=np.array([alt[i][0] for i in ids]);maxerr=0.;slopes={}
    for b in sorted(set(block)):
        tr=block!=b;te=~tr;counts=Counter(files[tr]);w=np.array([tr.sum()/len(counts)/counts[f] for f in files[tr]])
        for dim,k in [(11,"p1"),(12,"p2")]:
            fn,coef=irls(X[tr,:dim],y[tr],w); pp=fn(X[te,:dim])
            expected=np.array([float(given[ids[j]][k]) for j in np.flatnonzero(te)])
            maxerr=max(maxerr,float(np.max(abs(pp-expected))))
            if dim==12:
                slopes[int(b)]=coef
                for file in sorted(set(files[te])):
                    group=sorted(np.flatnonzero(te & (files==file)),key=lambda j:(alt[ids[j]][6],ids[j]))
                    if len(group)<2:continue
                    xx=X[group].copy();xx[:,-1]=np.roll(xx[:,-1],-1)
                    maxerr=max(maxerr,float(np.max(abs(fn(xx)-np.array([float(given[ids[j]]["shift"]) for j in group])))))
        q=np.average(y[tr],weights=w);assert all(abs(float(given[ids[j]]["p0"])-q)<1e-10 for j in np.flatnonzero(te))
    assert maxerr<3e-6,maxerr
    print("Independent matched",len(ids),"all target, history, clock, label, feature fields; max model/shift probability difference",maxerr,"slopes",slopes)
if __name__=="__main__":main()
