"""Independent Decimal/NumPy matrix reconstruction of frozen tempo-view audit."""
from collections import defaultdict, Counter
import csv, hashlib, importlib.util, sys
from decimal import Decimal as D, InvalidOperation
from pathlib import Path
import numpy as np

def main(source,scorer,detail,flanks_only=False):
    assert hashlib.sha256(Path(source).read_bytes()).hexdigest()=="1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
    assert hashlib.sha256(Path(scorer).read_bytes()).hexdigest()=="5bc8433d073521173f62cb4d41f9a700155a0d9537ab3c3da41bb12033c7e015"
    roster=[("2014-04-16","106a","106b"),("2014-04-24","114a","114b"),
            ("2014-04-29","119a","119b"),("2015-03-02","061b"),
            ("2015-03-19","078a","078b","078c"),("2015-03-26","085a"),
            ("2015-03-31","090a","090b")]
    dayof={"sw"+tag:d for d,*tags in roster for tag in tags}
    data={}; recs=defaultdict(list); windows=defaultdict(list)
    for i,r in enumerate(csv.DictReader(open(source,encoding="utf-8-sig")),2):
        tag=r["REC"][:6]
        if tag not in dayof:continue
        try:t=D(r["TsTo"])
        except InvalidOperation:continue
        if not t.is_finite():continue
        try:
            k=int(r["nClicks"]);g=[D(r["ICI"+str(j)]) for j in range(1,5)] if k>=5 else []
            span=sum(g) if len(g)==4 and all(z.is_finite() and z>0 for z in g) else None
        except (InvalidOperation,ValueError):span=None
        data[i]=(r["REC"],t,span);recs[r["REC"]].append(i)
    for rec,ids in recs.items():
        ids=sorted(ids,key=lambda i:(data[i][1],i))
        for i in range(len(ids)-4):
            q=ids[i:i+5];ts=[data[j][1] for j in q]
            if any(not D(0)<ts[j+1]-ts[j]<=D(12) for j in range(4)):continue
            if min(ts[2]-ts[1],ts[3]-ts[2])<=D(".020"):continue
            windows[rec[:6]].append((q[2],ts))
    # Enumerate Cartesian distance matrices on block subsets as a broad
    # necessary prefilter, then exact Decimal five-position comparisons.
    def raw(a,b):
        if not a or not b:return []
        aa=np.array([list(map(float,x[1])) for x in a])
        bb=np.array([list(map(float,x[1])) for x in b])
        # Every offset lies within 10 ms of the same four-flank median.
        # Thus their range cannot exceed 20 ms. Broad 1 ns padding here
        # only avoids float-boundary rejection; exact test follows.
        keep=[]
        for start in range(0,len(a),128):
            delta=bb[None,:,:]-aa[start:start+128,None,:]
            tested=delta[:,:,[0,1,3,4]] if flanks_only else delta
            mask=(np.ptp(tested,axis=2)<=.020000001)
            for i,j in np.argwhere(mask):
                x=a[start+int(i)];y=b[int(j)]
                offsets=[v-u for u,v in zip(x[1],y[1])]
                flank=sorted(offsets[:2]+offsets[3:]);mid=(flank[1]+flank[2])/2
                if all(abs(z-mid)<=D(".010") for z in (flank if flanks_only else offsets)):keep.append((x[0],y[0]))
        return keep
    def unambiguous(q):
        return [(a,b) for a,b in q if sum(x==a for x,y in q)==1 and sum(y==b for x,y in q)==1]
    matches=[];ctrl=[];census=[]
    for d,p,*alts in roster:
        p="sw"+p;a=windows[p];b=[w for t in alts for w in windows["sw"+t]]
        others=[w for t,dd in dayof.items() if dd!=d for w in windows[t]]
        r=raw(a,b);z=raw(a,others);m=unambiguous(r);c=unambiguous(z)
        matches+=m;ctrl+=c;census.append((d,len(r),len(a)*len(b),len(z),len(a)*len(others),len(m),len(c)))
    def label(i,j):
        a,b=data[i][2],data[j][2]
        if a is None and b is None:return "neither_valid"
        if a is None or b is None:return "one_invalid"
        return "agrees" if max(a,b)<=D("1.05")*min(a,b) else "numeric_disagreement"
    expected={(r["kind"],int(r["primary"]),int(r["alternate"]),r["class"]) for r in csv.DictReader(open(detail))}
    got={("same",a,b,label(a,b)) for a,b in matches}|{("control",a,b,"") for a,b in ctrl}
    assert got==expected,(len(got),len(expected),got^expected)
    print("ALL MATCHES IDENTICAL",len(matches),len(ctrl),Counter(label(a,b) for a,b in matches))
    for x in census:print("CHECK_DATE",*x)
    # Pinned parent reconstruction supplies the frozen case membership;
    # all alternate assignments and classes below use our Decimal links.
    spec=importlib.util.spec_from_file_location("parent9",scorer);m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m;spec.loader.exec_module(m)
    groups,_,claims=m.load(Path(source));events,*_=m.select(groups,m.disputed_rows(claims));assert len(events)==54
    mapping=dict(matches)
    def cls(a,b):
        return "slower" if b>a*D("1.05") else "faster" if a>b*D("1.05") else "unchanged"
    counts=Counter();complete=[]
    for e in events:
        ids=[h.row for h in (*e.history,e.cue,e.target)];alt=[mapping.get(i) for i in ids]
        counts["cases"]+=1;counts["cue_link"]+=alt[3]!=None;counts["target_link"]+=alt[4]!=None
        counts["cue_target_valid"]+=all(j is not None and data[j][2] is not None for j in alt[3:])
        if not all(j is not None and data[j][2] is not None for j in alt):continue
        if len({data[j][0] for j in alt})!=1:continue
        v=[data[j][2] for j in ids];w=[data[j][2] for j in alt]
        aa,bb=cls(v[2],v[3]),cls(v[1],v[4]);xx,yy=cls(w[2],w[3]),cls(w[1],w[4])
        counts["full"]+=1;counts["A_agrees"]+=aa==xx;counts["B_agrees"]+=bb==yy;counts["both_agree"]+=aa==xx and bb==yy
        complete.append((e.day,ids,alt,aa,xx,bb,yy))
    print("CHECK_PR9",dict(counts))
    for e in complete:print("CHECK_FULL",e)
    assert counts==Counter(cases=54,cue_link=4,target_link=4,cue_target_valid=4,full=4,A_agrees=4,B_agrees=4,both_agree=4)
if __name__=="__main__":
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument("source");parser.add_argument("scorer");parser.add_argument("detail")
    parser.add_argument("--flanks-only",action="store_true")
    args=parser.parse_args()
    main(args.source,args.scorer,args.detail,args.flanks_only)
