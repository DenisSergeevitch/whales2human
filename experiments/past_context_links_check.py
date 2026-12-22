"""Independent Decimal/NumPy Cartesian recount; no import of past scorer."""
import argparse
import ast
import csv
import hashlib
import importlib.util
import sys
from collections import Counter, defaultdict
from decimal import Decimal as D, InvalidOperation
from pathlib import Path
import numpy as np

ROSTER=[("2014-04-16","106a","106b"),("2014-04-24","114a","114b"),
 ("2014-04-29","119a","119b"),("2015-03-02","061b"),("2015-03-19","078a","078b","078c"),
 ("2015-03-26","085a"),("2015-03-31","090a","090b")]
HASH="1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
PARENT="5bc8433d073521173f62cb4d41f9a700155a0d9537ab3c3da41bb12033c7e015"

def check_hash(path,expected):
    if hashlib.sha256(path.read_bytes()).hexdigest()!=expected:raise ValueError("Unexpected input")

def inventory(source):
    check_hash(source,HASH)
    tag_day={"sw"+t:d for d,*ts in ROSTER for t in ts}
    data={};recs=defaultdict(list);windows=defaultdict(list)
    with source.open(encoding="utf-8-sig",newline="") as f:
        for i,r in enumerate(csv.DictReader(f),2):
            rec=r["REC"];tag=rec[:6]
            if tag not in tag_day:continue
            try:t=D(r["TsTo"])
            except InvalidOperation:continue
            if not t.is_finite():continue
            try:
                n=int(r["nClicks"]);g=[D(r[f"ICI{k}"]) for k in range(1,5)] if n>=5 else []
                span=sum(g) if len(g)==4 and all(z.is_finite() and z>0 for z in g) else None
            except (InvalidOperation,ValueError):span=None
            data[i]=(rec,t,span);recs[rec].append(i)
    for rec,v in recs.items():
        v.sort(key=lambda i:(data[i][1],i))
        for j in range(len(v)-4):
            q=v[j:j+5];ts=[data[i][1] for i in q]
            gaps=[b-a for a,b in zip(ts,ts[1:])]
            if min(gaps)<=0 or max(gaps)>12 or gaps[-1]<=D(".020"):continue
            windows[rec[:6]].append((q[-1],ts))
    return data,windows,tag_day

def raw(a,b,remove):
    if not a or not b:return []
    aa=np.array([list(map(float,x[1])) for x in a])
    bb=np.array([list(map(float,x[1])) for x in b])
    out=[]
    for i in range(0,len(a),128):
        delta=bb[None,:,:]-aa[i:i+128,None,:]
        tested=delta[:,:,:4] if remove else delta
        filter=np.ptp(tested,axis=2)<=.020000001
        for x,y in np.argwhere(filter):
            aid,at=a[i+int(x)];bid,bt=b[int(y)]
            d=[v-u for u,v in zip(at,bt)];s=sorted(d[:4]);mid=(s[1]+s[2])/2
            if all(abs(z-mid)<=D(".010") for z in (d[:4] if remove else d)):
                out.append((aid,bid,mid))
    return out

def unique(q):
    counts_a=Counter(x for x,y,z in q);counts_b=Counter(y for x,y,z in q)
    return {(x,y):z for x,y,z in q if counts_a[x]==counts_b[y]==1}

def label(data,a,b):
    x,y=data[a][2],data[b][2]
    if x is None and y is None:return "neither_valid"
    if x is None or y is None:return "one_invalid"
    return "agrees" if max(x,y)<=D("1.05")*min(x,y) else "numeric_disagreement"

def category(a,b):
    return "slower" if b>a*D("1.05") else "faster" if a>b*D("1.05") else "unchanged"

def parent(args):
    check_hash(args.parent,PARENT)
    spec=importlib.util.spec_from_file_location("parent9",args.parent)
    m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m;spec.loader.exec_module(m)
    groups,_,claims=m.load(args.source);events,*_=m.select(groups,m.disputed_rows(claims))
    assert len(events)==54
    return events

def coverage(data,links,events):
    mp={a:b for a,b in links};cnt=Counter();out=[]
    for e in events:
        ids=[h.row for h in (*e.history,e.cue,e.target)];alt=[mp.get(i) for i in ids]
        cnt["cases"]+=1;cnt["cue_link"]+=alt[3] is not None
        if not all(j is not None and data[j][2] is not None for j in alt[:4]):continue
        if len({data[j][0] for j in alt[:4]})!=1:continue
        cnt["four_inputs"]+=1
        delta=links[ids[3],alt[3]]
        issue=data[ids[3]][1]+data[ids[3]][2]
        prefix=max(data[j][1]+data[j][2]-delta for j in alt[:4])-issue
        onset=data[alt[3]][1]-delta-issue
        for name,cut in [("strict",D("-.01")),("zero",D(0)),("loose",D(".01"))]:
            cnt["prefix_"+name]+=prefix<=cut;cnt["onset_"+name]+=onset<=cut
        five=alt[-1] is not None and data[alt[-1]][0]==data[alt[3]][0] and data[alt[-1]][2] is not None
        cls=None
        if five:
            cnt["five"]+=1
            q=[data[i][2] for i in ids];r=[data[i][2] for i in alt]
            a,b=category(q[2],q[3]),category(q[1],q[4])
            c,d=category(r[2],r[3]),category(r[1],r[4])
            cls=(a,c,b,d);cnt["both_agree"]+=a==c and b==d
        out.append((e.day,ids,alt,float(prefix*1000),float(onset*1000),five,cls))
    return cnt,out

def main(args):
    data,w,tag_day=inventory(args.source);events=parent(args)
    with args.details.open(newline="") as f:
        expected={(r["mode"],r["kind"],int(r["primary"]),int(r["alternate"])):
                  (float(r["offset"]),r["class"]) for r in csv.DictReader(f)}
    mode=None;exp_parent=defaultdict(list);exp_counts={}
    for l in args.score.read_text().splitlines():
        if l.startswith("MODE "):mode=l.split()[1]
        elif l.startswith("PARENT_INPUT "):exp_parent[mode].append(ast.literal_eval(l[len("PARENT_INPUT "):]))
        elif l.startswith("PARENT_TOTAL "):exp_counts[mode]=ast.literal_eval(l[len("PARENT_TOTAL "):])
    got={}
    for name,remove in [("center",False),("four_prior",True)]:
        same={};control={}
        for d,p,*alts in ROSTER:
            a=w["sw"+p];b=[v for t in alts for v in w["sw"+t]]
            other=[v for t,dd in tag_day.items() if dd!=d for v in w[t]]
            m=raw(a,b,remove);c=raw(a,other,remove)
            same.update(unique(m));control.update(unique(c))
            print("CHECK_DATE",name,d,len(m),len(c))
        for kind,links in [("same",same),("control",control)]:
            for (a,b),delta in links.items():got[name,kind,a,b]=(float(delta),label(data,a,b) if kind=="same" else "")
        # Recompute the parent input timing with independent Decimal arithmetic.
        cnt,actual=coverage(data,same,events)
        assert dict(+cnt)=={k:v for k,v in exp_counts[name].items() if v}
        assert len(actual)==len(exp_parent[name])
        for x,y in zip(actual,exp_parent[name]):
            assert x[:3]==y[:3] and x[5:]==y[5:]
            assert max(abs(x[i]-y[i]) for i in (3,4))<1e-6
        print("CHECK_PARENT",name,dict(cnt),"margin identities verified",len(actual))
    assert got.keys()==expected.keys()
    maxerr=0.
    for k,(o,c) in got.items():
        p,d=expected[k];assert c==d;maxerr=max(maxerr,abs(o-p))
    assert maxerr<1e-8
    print("ALL EXACT LINKS / CLASSES",len(got),"offset max seconds",maxerr)
if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    for k in ("source","parent","details","score"):p.add_argument("--"+k,type=Path,required=True)
    main(p.parse_args())
