"""T-1004. Seven blocked tests. Timing, roles, features and fit from T-992."""

from collections import Counter, defaultdict
import csv
from datetime import date
from fractions import Fraction
from hashlib import sha256
from itertools import pairwise
from math import log
from pathlib import Path
import sys
from datetime import datetime, timedelta
from decimal import Decimal
from zipfile import ZipFile
import xml.etree.ElementTree as ET
from typing import NamedTuple
import re

import numpy as np


SEC = 10_000_000
PINS = {
    "S01/sperm-whale-dialogues.csv": "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2",
    "S19A/retag.csv": "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
    "S58B/codasp.csv": "770af6f8057d6b88ccbf18b815015955795cbd7b20ae65733153d28cf117cb5b",
    "S58B/codamd.csv": "e3fc6b402eeafa94a168ed215255255ed3d3acbeef2d65abe54312526b42a899"}
LABEL = ("majority-delay", "isolate-slow", "front-vs-tail", "minority-double")
PULSE = "pulse-crossing-rank"


def checked(path, digest):
    if sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(path)
    return path


def read(root, name):
    with checked(root/name, PINS[name]).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def load(root,labels):
    auto = {r["codanum"]:r for r in read(labels, "S58B/codasp.csv")}
    hand = {r["codanum"]:r for r in read(labels, "S58B/codamd.csv")}
    days = defaultdict(list)
    rows = read(root, "S19A/retag.csv")
    print("indices",len(auto),len(hand),len(set(hand)&set(auto)),
          len((set(hand)&set(auto))-{r["codaNUM2018"] for r in rows}))
    for i, r in enumerate(rows, 2):
        d,m,y = r["Date"].replace("מרץ","03").replace("מאי","05").split("-")
        day = date(int(y),int(m),int(d)).isoformat()
        r["id"], r["row"] = int(r["IDN"]), i
        r["start"] = round(float(r["TsTo"])*SEC)
        n = int(r["nClicks"])
        g = [round(float(r.get(f"ICI{j}") or 0)*SEC) for j in range(1,min(n,41))]
        r["g"] = g if 3 <= n <= 41 and min(g) > 0 else []
        r["ipi"] = [Fraction(r[f"IPI{j}"] or 0) for j in range(1,4)]
        r["wearer"] = r["Whale"] == "1" and r["Focal"] == "1.0" and r["id"] > 0
        r["other"] = r["Whale"] == "2" and r["Focal"] == "0.0" and not r["id"]
        key = r["codaNUM2018"]
        r["code"] = None
        if key in auto and key in hand:
            s = auto[key]["autovpkcodastr"]
            if (len(s) == 5 and set(s) <= set("ai")
                    and all(t["focal"] == "True" and t["whale"].strip().casefold()
                            == r["Name"].strip().casefold() for t in (auto[key],hand[key]))
                    and abs(round(float(hand[key]["Duration"])*SEC)-sum(g)) <= 10000):
                r["code"] = s,hand[key]["handv"]
        days[day].append(r)
    return days,set(auto)&set(hand)


def sessions(rows,sec):
    copies, records = defaultdict(list),defaultdict(list)
    freq = Counter()
    for r in rows:
        r["own"] = r["wearer"] and r["id"]!=9999
        r["end"] = r["start"] + sum(r["g"])
        if r["g"] and r["wearer"]:
            copies[len(r["g"])].append(r)
        if "_" in r["REC"]:
            records[r["Tag"],r["REC"]].append(r)
            if r["own"] and r["g"]:
                freq[r["Tag"]] += 1
    chosen = max(sorted({r["Tag"] for r in rows}),key=lambda t:freq[t])
    for rec,seq in sorted(records.items()):
        counts = Counter(r["start"] for r in seq)
        for r in seq:
            r["usable"] = bool(r["g"]) and counts[r["start"]]==1
            other = (q for q in copies[len(r["g"])] if q["Tag"]!=r["Tag"] and r["wearer"])
            r["dist"] = min((max(abs(x-y) for x,y in zip(r["g"],q["g"])) for q in other),
                            default=sec)
        yield rec, rec[0]==chosen, sorted(seq,key=lambda r:(r["start"],r["row"]))



def tests(p,a,b,activity,sec):
    z,g,h = (c["g"] for c in (p,a,b))
    if activity is None:
        base = []
        for u in (z,g):
            base.extend(log(v/sec) for v in (u[0],u[1],u[-1],sum(u[:2]),sum(u)))
            base.append(log(1+len(u)))
        base += [log((a["start"]-p["start"])/sec),abs(log(z[1]/z[0])),abs(log(g[1]/g[0]))]
        count = None
        if p["ipi"] is not None:
            m = sorted(p["ipi"])[1]
            u,v,w = a["ipi"]
            count = int((u-m)*(v-m)<0) + int((v-m)*(w-m)<0)
        yield PULSE,base,count,(h[-1]-h[0])*(z[-1]-z[0])<0
        return
    base = [log(v/sec) for v in (z[0],z[1],z[-1])]
    base += [log(len(z)+1),log(sum(z)/sec),abs(log(z[1]/z[0])),
             log((a["start"]-p["end"])/sec),*[log(v/sec) for v in g],log(sum(g)/sec),
             log(max(z)/min(z)),z[0]/sum(z[:2]),len(z)==2,log(1+activity),abs(log(sum(z)/sum(g)))]
    targets = [log((b["start"]-a["end"])/sec),log(h[1]/h[0])-log(z[1]/z[0]),
               len(h)==2,h[0]>z[0] and h[1]>z[1]]
    s,manual = a["code"]
    rare = [j for j,l in enumerate(s) if s.count(l)<3]
    if manual in ("a","i"):
        yield LABEL[0],base,s.count(manual)<3,targets[0]
    yield LABEL[1],base,s[1]==s[3]!=s[2],targets[1]
    switches = sum(1 if i>=2 else -1 for i in range(4) if s[i]!=s[i+1])
    yield LABEL[2],base,switches,targets[2]
    if len(rare)==2:
        yield LABEL[3],base,rare[1]==rare[0]+1,targets[3]


def thresholds(p,a,b,sec):
    z,g,h = (c["g"] for c in (p,a,b))
    m = sorted(z[:3])[1]
    values = (*z[:3],sum(z),*g[:2],*h[:2],a["start"]-p["start"],b["start"]-a["start"],m)
    for name,ta,tb in (("fourth-cross",m,m), ("third-echo",max(g[:2]),max(h[:2]))):
        x = [log(v/sec) for v in values]+[log(1+len(z))]
        for v in h[:2]:
            x.extend((log(v/tb),int(v>tb)))
        x.extend((log(g[2]/sec),log(g[2]/ta)))
        yield name,x,g[2]>ta,h[2]>tb


def opportunities(seq,chosen,sec):
    for j in range(1,len(seq)-1):
        p,a,b = group = seq[j-1:j+2]
        wait = b["start"]-a["end"]
        sep = wait >= sec//20
        if not a["usable"] or not b["usable"]:
            continue
        # A is a five-click wearer. Use the last eligible prior in B's slot.
        if (sep and wait<=10*sec and b["other"] and a["own"]
                and a["dist"]>sec//500
                and len(a["g"])==4 and a["code"]):
            prior = [r for r in seq[:j] if r["other"] and r["usable"]
                     and sec//20<=a["start"]-r["end"]<=60*sec]
            if prior:
                n = sum(r["other"] and 0<a["start"]-r["start"]<=60*sec for r in seq[:j])
                last = max(prior,key=lambda r:r["end"])
                for rec in tests(last,a,b,n,sec):
                    yield last,a,b,sep,rec
        # P and B are the wearer. Use consecutive starts for pulse and thresholds.
        if not (a["other"] and p["own"] and b["own"] and p["id"]==b["id"]
                and p["usable"] and p["end"]<a["start"]
                and max(a["start"]-p["start"],b["start"]-a["start"]) <= 30*sec
                and all(r["dist"]>=sec//500 and min(r["g"][:2])>=sec//100 for r in group)):
            continue
        if sep and all(1<=v<=10 for r in (p,a) for v in r["ipi"]):
            for rec in tests(p,a,b,None,sec):
                yield p,a,b,sep,rec
        if (sep and chosen
                and all(len(r["g"])>=3 and r["g"][2]>=sec//100 for r in group)
                and b["start"]+sum(b["g"][:2])-a["start"]-sum(a["g"][:3])>=sec//20):
            for name,x,c,y in thresholds(p,a,b,sec):
                yield p,a,b,sep,(name,x,c,y)


def fit(x,y):
    mu,sd = x.mean(0),x.std(0)
    sd[sd<1e-12] = 1
    z = (x-mu)/sd
    b = np.linalg.solve(z.T@z+10*np.eye(len(sd)),z.T@(y-y.mean()))
    # Independent fit on the original scale, with a free intercept.
    u = np.c_[np.ones(len(x)),x]
    penalty = np.diag(np.r_[0,np.sqrt(10)*sd])
    alt = np.linalg.lstsq(np.vstack([u,penalty]),np.r_[y,np.zeros(len(penalty))],rcond=None)[0]
    def predict(a):
        v = y.mean()+((a-mu)/sd)@b
        np.testing.assert_allclose(v,alt[0]+a@alt[1:],atol=1e-9,rtol=0)
        return v
    return predict,b[-1]


def workbook(path):
    checked(path,"88f7651e170b5d067a11f1508b5aa2054669d64722a937ded53b099998f5918d")
    with ZipFile(path) as z:
        names = [s.get('name') for s in ET.fromstring(z.read('xl/workbook.xml')).findall('.//{*}sheet')]
        assert names==['AllCodas']
        words = [''.join(t.itertext()) for t in ET.fromstring(z.read('xl/sharedStrings.xml'))]
        for _,row in ET.iterparse(z.open('xl/worksheets/sheet1.xml')):
            if not row.tag.endswith('}row'):
                continue
            fields = {}
            for c in row:
                col = re.match('[A-Z]+',c.get('r'))[0]
                v = c.findtext('{*}v')
                fields[col] = words[int(v)] if c.get('t')=='s' else v
            if row.get('r')=='1':
                header = fields
            else:
                yield {header[k]:v for k,v in fields.items() if k in header}
            row.clear()


def key(r):
    return r["REC"],round(Decimal(r["TsTo"])*SEC)


def catalogue(days,s01,book,linked):
    def iso(d):
        t = (date(1899,12,30)+timedelta(days=int(d)) if d.isdigit()
             else datetime.strptime(d,"%d-%m-%Y").date())
        return t.isoformat()
    raw = list(workbook(book))
    valid = [r for r in raw if r.get("codaNUM2018")]
    assert all(r.get("Date") and r.get("TsTo") and r.get("Tag") for r in valid)
    retagged = [r for day in days.values() for r in day]
    ids = lambda rows:{r["codaNUM2018"] for r in rows}
    print("workbook",len(raw),len(valid),"only",len(ids(valid)-ids(retagged)),
          "only-linked",len((ids(valid)-ids(retagged))&linked),
          "S19A-only",len(ids(retagged)-ids(valid)))
    short = [r for r in valid if r["codaNUM2018"] not in ids(retagged)]
    print("extra clicks",Counter(int(r["nClicks"]) for r in short),
          "linked",Counter(int(r["nClicks"]) for r in short if r["codaNUM2018"] in linked))
    print("label IDs absent S19A and workbook",len(linked-ids(retagged)-ids(valid)))
    calendar = {iso(r["Date"]) for r in valid}
    print("dates",len(days),len(calendar),sorted(calendar-days.keys()),
          "S19A only",sorted(days.keys()-calendar))
    tag = {r["Tag"] for r in retagged}
    for source,items in (("S01",s01),("S81A",valid)):
        deployments = {r["REC"][:6] for r in items}
        print(source,"tags",len(deployments),sorted(deployments-tag),sorted(tag-deployments))
    def index(items):
        out = defaultdict(list)
        for r in items:
            out[key(r)].append((r["Whale"],int(r["nClicks"])))
        return out
    ix = [index(group) for group in (s01,valid,retagged)]
    for label,table in zip(("S01","S81A"),ix):
        print(label,"rows",sum(map(len,table.values())),"locators",len(table),
              "only",len(table.keys()-ix[-1].keys()),"shared",len(table.keys()&ix[-1].keys()),
              "S19A-only",len(ix[-1].keys()-table.keys()))
    # Diagnostic only. A prefix shared by recordings does not join calls.
    def relaxed(items):
        return {(r["REC"][:6],key(r)[1]) for r in items}
    print("S01-only at six-character prefix and onset",len(relaxed(s01)-relaxed(retagged)))
    ok = set()
    for r in retagged:
        if all(table.get(key(r))==[(r["Whale"],int(r["nClicks"]))] for table in ix):
            ok.add(r["row"])
    print("agreement",len(ok))
    return ok


class Trial(NamedTuple):
    day: str
    identity: int
    unit: str
    locator: tuple
    agreed: bool
    x: list
    cue: float
    y: float


def assemble(days,agreed):
    pools = defaultdict(list)
    for d,items in sorted(days.items()):
        for rec,chosen,seq in sessions(items,SEC):
            for p,a,b,sep,(k,x,c,y) in opportunities(seq,chosen,SEC):
                assert sep and c is not None
                wearer = a if k in LABEL else p
                rows = (p["row"],a["row"],b["row"])
                unit = wearer["Unit"].strip()
                if unit in ("ZZZ",""):
                    unit = ""
                pools[k].append(Trial(d,wearer["id"],unit,rows,set(rows)<=agreed,x,float(c),float(y)))
    return pools


def check(train,test,level):
    for feature in ("day","identity","unit")[:level+1]:
        assert {getattr(t,feature) for t in train}.isdisjoint(getattr(t,feature) for t in test)
    assert len({t.day for t in train})>=2 and len(train)>=10
    for name in ("cue","y"):
        assert len({getattr(t,name) for t in train})>1


def score(k,train,test):
    cont = k in LABEL[:2]
    x,c,y = [np.array([getattr(t,f) for t in train]) for f in ("x","cue","y")]
    v,q,z = [np.array([getattr(t,f) for t in test]) for f in ("x","cue","y")]
    hor = fit(x,y)[0](v)
    aug,slope = fit(np.c_[x,c],y)
    f = aug(np.c_[v,q])
    swap = aug(np.c_[v,np.roll(q,-1)])
    pred = np.column_stack((hor,f,np.full(len(test),np.median(y) if cont else y.mean()),swap))
    if not cont:
        pred = np.clip(pred,0,1)
    loss = abs(pred-z[:,None])**(1 if cont else 2)
    i = np.argmax(loss[:,1]-loss[:,0])
    return loss.mean(0),slope,(loss[i,1]-loss[i,0],test[i].locator,test[i].y,*pred[i,:2])


LEVELS = ("date","wearer","unit")


def evaluate(k,trials,agreed):
    use = [t for t in trials if t.unit and (not agreed or t.agreed)]
    days = Counter(t.day for t in use)
    use = [t for t in use if days[t.day]>=2]
    hist = defaultdict(list)
    print("pool",k,agreed,len(trials),len(use),len(set(t.identity for t in use)),
          len(set(t.unit for t in use)),len(set(t.day for t in use)))
    for d in sorted(set(t.day for t in use)):
        test = [t for t in use if t.day==d]
        who = {t.identity for t in test}
        units = {t.unit for t in test}
        train = [t for t in use if t.day!=d]
        varying = min(len({getattr(t,f) for t in test}) for f in ("cue","y"))>1
        for level,name in enumerate(LEVELS):
            if level==1:
                train = [t for t in train if t.identity not in who]
            if level==2:
                train = [t for t in train if t.unit not in units]
            if (len(train)<10 or len({t.day for t in train})<2 or
                    min(len({getattr(t,f) for t in train}) for f in ("cue","y"))<2):
                print("abstain",k,agreed,name,d,len(train),len(test))
                continue
            check(train,test,level)
            scores,b,miss = score(k,train,test)
            print("day",k,agreed,name,d,len(train),len(test),*scores,b,varying)
            hist[d].append((len(train),len(test),varying,scores,b,miss))
    common = [d for d,v in hist.items() if len(v)==3]
    if not common:
        print("empty",k,agreed)
        return
    for j,name in enumerate(LEVELS):
        n,m,v,s,b,w = zip(*(hist[d][j] for d in common))
        z = np.array(s)
        gains = z[:,[0,2,3]] - z[:,[1]]
        omission = ((gains.sum(0)-gains)/(len(z)-1) if len(z)>1 else np.full_like(gains,np.nan))
        print("scores",k,agreed,name,len(z),sum(m),sum(v),min(n),max(n),
              *z.mean(0),np.mean(b),min(b),max(b),sum(gains[:,0]>0))
        print("omissions",k,agreed,name,*omission.min(0),*omission.max(0))
        i = max(range(len(z)),key=lambda i:w[i][0])
        print("miss",k,agreed,name,common[i],*w[i])


def run(root,labels,book):
    days,linked = load(root,labels)
    agree = catalogue(days,read(root,"S01/sperm-whale-dialogues.csv"),book,linked)
    pools = assemble(days,agree)
    for k in (*LABEL,PULSE,"fourth-cross","third-echo"):
        for strict in (False,True):
            evaluate(k,pools[k],strict)


if __name__=="__main__":
    root,labels,book = map(Path,sys.argv[1:])
    run(root,labels,book)
