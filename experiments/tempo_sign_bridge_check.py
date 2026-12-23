"""Independent six-proxy gate recount and augmented least-squares cross-check."""
import argparse
import collections as C
import csv
from decimal import Decimal
import itertools
from pathlib import Path
import numpy as np
import tempo_sign_bridge as b

DAYS={"2014-04-16":("106a","106b"),"2014-04-24":("114b","114a"),
      "2014-04-29":("119a","119b"),"2015-03-02":("061b",),
      "2015-03-19":("078a","078b","078c"),"2015-03-26":("085a",),
      "2015-03-31":("090a","090b")}
T=10_000_000; EPS=20_000; W=16*T

def check_six(src):
    # A row is (locator, REC, local role, integer click times); parse with
    # decimal arithmetic rather than the parent float conversion.
    alltags={t for ts in DAYS.values() for t in ts}
    rows=C.defaultdict(list)
    with src.open(newline="",encoding="utf-8-sig") as f:
        for i,r in enumerate(csv.DictReader(f),2):
            tag=r["REC"][2:6]
            if tag not in alltags:continue
            t=int(round(Decimal(r["TsTo"])*T))
            times=[t]
            for k in range(1,int(r["nClicks"])):
                times.append(times[-1]+int(round(Decimal(r[f"ICI{k}"])*T)))
            rows[tag].append((i,r["REC"],int(r["Whale"]),tuple(times)))
    def near(a,c):
        if len(a[3])<5 or len(c[3])<5: return False
        return max(abs((a[3][k]-a[3][k-1])-(c[3][k]-c[3][k-1])) for k in range(1,5))<=EPS
    out=set();disputed=set()
    for day,tags in DAYS.items():
        for i,t in enumerate(tags):
            for u in tags[i+1:]:
                for a,c in itertools.product(rows[t],rows[u]):
                    if a[2]==c[2]==1 and near(a,c):disputed.update((a[0],c[0]))
        tag=tags[0];records=C.defaultdict(list)
        for a in rows[tag]:records[a[1]].append(a)
        # Explicit minimum other-mark clock in the tolerance instead of
        # calling the parent's competing()/clean().
        marks=sorted((z,a[0]) for a in rows[tag] for z in a[3])
        import bisect
        mt=[z for z,_ in marks]
        conflicts={}
        for z,i in marks:
            j=bisect.bisect_left(mt,z-EPS)
            k=bisect.bisect_right(mt,z+EPS)
            others=[u for u,row in marks[j:k] if i!=row]
            if others:conflicts[z,i]=min(others)
        def clean(a,until):
            return (a[0] not in disputed and len(a[3])>=5 and a[3][4]<=until
                    and not any(conflicts.get((z,a[0]),until+1)<=until for z in a[3][:5]))
        used=set()
        for seq in records.values():
            seq.sort(key=lambda a:(a[3][0],a[0]))
            own=[a for a in seq if a[2]==1]
            cues=[a for a in seq if a[2]!=1 and len(a[3])>=5]
            for cue in sorted(cues,key=lambda a:a[3][4]):
                st,cut=cue[3][0],cue[3][4]
                if not clean(cue,cut):continue
                if any(st<=z<=cut for a in own for z in a[3]):continue
                past=[a for a in own if st-W<=a[3][0]<st]
                if not past:continue
                prev=past[-1]
                if len(prev[3])<5 or prev[3][4]>=st:continue
                if not clean(prev,st-1) or near(prev,cue) or prev[0] in used:continue
                used.add(prev[0])
                # Earliest target, including short or disputed target, not a
                # later substitute. No motion availability assertion.
                targets=[a for a in own if cut<a[3][0]<=cut+W]
                if not targets:continue
                target=targets[0]
                if len(target[3])<5 or not clean(target,target[3][4]+EPS) or near(target,cue):continue
                out.add((day,prev[0],cue[0],target[0]))
    return out,disputed

def alternative_fit(rows,family,scale,change,alpha,day):
    # Independently build design and response matrices, then solve using
    # a ridge-augmented least squares design including intercept column.
    def feature(r):
        if family=="parent":
            x=list(r.parent9)
            if scale=="raw":x[0],x[1],x[2],x[7]=[np.exp(x[i]) for i in [0,1,2,7]]
            return x
        if scale=="log":return [np.log(r.prev),*r.reduced,np.log(r.incoming)]
        return [r.prev,*r.reduced,r.incoming]
    X=np.array([feature(r) for r in rows])
    truth=np.array([r.current for r in rows])
    prev=np.array([r.prev for r in rows])
    if scale=="log":truth=np.log(truth);prev=np.log(prev)
    Y=truth-prev if change else truth
    test=np.array([r.day==day for r in rows])
    preds=[];coefs=[]
    for p in (X.shape[1]-1,X.shape[1]):
        data=X[:,:p];train=data[~test]
        mean=np.mean(train,axis=0);std=np.sqrt(np.mean((train-mean)**2,axis=0))
        std[std<=1e-12]=1
        z=(data-mean)/std
        design=np.column_stack([np.ones(len(rows)),z])
        penalty=np.column_stack([np.zeros(p),np.sqrt(alpha)*np.eye(p)])
        a=np.vstack([design[~test],penalty])
        y=np.r_[Y[~test],np.zeros(p)]
        coef=np.linalg.lstsq(a,y,rcond=None)[0]
        preds.append(design[test]@coef)
        if p==X.shape[1]:
            decoy=design[test].copy()
            orig=decoy.copy()
            groups=C.defaultdict(list)
            ti=np.flatnonzero(test)
            for k,i in enumerate(ti):groups[rows[i].rec,rows[i].role].append(k)
            for inds in groups.values():
                if len(inds)<2:
                    decoy[inds]=np.nan
                    continue
                inds.sort(key=lambda j:(rows[ti[j]].onset,rows[ti[j]].cue))
                decoy[inds,-1]=orig[inds[1:]+inds[:1],-1]
            preds.append(decoy@coef)
        coefs.append(coef[-1])
    return test,np.array(preds),coefs[-1]

def main(args):
    p9=b.module(args.pr9,"check_pr9",b.SHA9);p6=b.module(args.pr6,"check_pr6",b.SHA6)
    b.checked(args.dialogues,b.SHA)
    r9,_=b.nine(args.dialogues,p9);r6=b.six(args.dialogues,p6)
    events,disputed=check_six(args.dialogues)
    primary={r.key for r in r6}
    assert primary==events,(primary-events,events-primary)
    assert b.six_inventory(args.dialogues,p6)[1]==disputed
    print("Independent gates verified",len(events),"events and",len(disputed),"disputed rows")
    max_pred=max_coef=0.;folds=count=0
    for family,rows in [("reduced",r9),("reduced",r6),("parent",r9)]:
        for scale,change,alpha in itertools.product(("log","raw"),(False,True),(1,10)):
            result=b.bridge(rows,family,scale,change,alpha)
            for d in sorted({r.day for r in rows}):
                mask,pred,coef=alternative_fit(rows,family,scale,change,alpha,d)
                actual=result["linear"][:,mask]
                assert np.array_equal(np.isnan(pred),np.isnan(actual))
                max_pred=max(max_pred,float(np.nanmax(abs(pred-actual))))
                max_coef=max(max_coef,abs(coef-result["slopes"][d]))
                folds+=1;count+=int(np.isfinite(pred).sum())
    assert max_pred<1e-8 and max_coef<1e-8
    print("Verified",folds,"folds,",count,"predictions; max difference",max_pred,
          "coefficient max",max_coef)

if __name__=="__main__":
    main(b.arguments())
