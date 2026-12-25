"""Rejoin the issued forecasts to pulse measurements, retaining dissenting labels."""
import argparse
import csv
from collections import Counter, defaultdict
from decimal import Decimal as D
from hashlib import sha256
from itertools import combinations
from math import log2
from pathlib import Path
from statistics import median, mean

S01 = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
S19A = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
SEP, NEAR = D(".10"), D(".05")
BC = ("B", "C")


def rows(path, digest):
    assert sha256(path.read_bytes()).hexdigest() == digest
    with path.open(encoding="utf-8-sig", newline="") as src:
        return dict(enumerate(csv.DictReader(src),2))


def key(r):
    n = int(r["nClicks"])
    if n > 41:
        return None
    return (r.get("Tag",r["REC"][:6]),D(r["TsTo"]),n,tuple(D(r[f"ICI{k}"]) for k in range(1,n)))


def pulse(r):
    ipi = [D(r[f"IPI{k}"] or "0") for k in range(1,41)]
    valid = [p for p in ipi if p.is_finite() and p > 0 and p != 65535]
    return median(valid) if len(valid) >= 3 else None


def link(data):
    src = rows(data/"S01/sperm-whale-dialogues.csv",S01)
    dst = rows(data/"S19A/retagged.csv",S19A)
    counts = Counter(map(key,src.values()))
    dest = defaultdict(list)
    old = defaultdict(list)
    for i,r in dst.items():
        dest[key(r)].append(i)
        old[r["REC"],D(r["TsTo"])].append(i)
    mapping, exact = {}, {}
    changed = Counter()
    for line,r in src.items():
        k = key(r)
        if k and counts[k] == len(dest[k]) == 1:
            i = dest[k][0]
            p = pulse(dst[i])
            mapping[line] = (i,p)
            assert int(r["Whale"]) == int(dst[i]["Whale"])
            if old[r["REC"],k[1]] == [i]:
                exact[line] = (i,p)
            else:
                changed[dst[i]["REC"][:10]] += 1
    print("S01",len(src),"S19A",len(dst),"old",len(exact),"new",len(mapping),
          "unchanged roles",len(mapping),"new aliases",dict(changed))
    return exact,mapping


def assign(ids, mapping):
    if any(i not in mapping for i in ids[:3]):
        return "missing-template"
    p = [mapping[i][1] for i in ids[:3]]
    if any(i is None for i in p):
        return "invalid-template"
    if min(abs(a-b) for a,b in combinations(p,2)) <= SEP:
        return "unseparated"
    if ids[3] not in mapping or mapping[ids[3]][1] is None:
        return "missing-Y"
    y = mapping[ids[3]][1]
    near = [k for k in range(3) if abs(p[k]-y) <= NEAR and
            all(abs(p[j]-y)>SEP for j in range(3) if j!=k)]
    return "ABC"[near[0]] if len(near)==1 else "ambiguous"


def audit(ids, mapping, role):
    if any(i not in mapping for i in ids):
        return "missing-or-multiple"
    result = assign(ids,mapping)
    if result in BC:
        return "supports" if role == result else "opposite"
    return "like-A" if result == "A" else result


def trials(log,panel,exact,mapping):
    all_marks = Counter()
    sample = []
    for line in log.read_text().splitlines():
        fields = line.split()
        if fields[:2] != ["decision",panel]:
            continue
        r = fields[8]
        all_marks[r] += 1
        if r not in ("A","B","C","outside"):
            continue
        rec = fields[2]
        ids = tuple(map(int,fields[3:7]))
        old = audit(ids,exact,r)
        if r in BC:
            assert old == fields[12], (ids,old,fields[12])
        sample.append(dict(rec=rec,day=rec[2:5],ids=ids,role=r,shape="B" if float(fields[9])>=0 else "C",
                           p0=float(fields[10]),p1=float(fields[11]),old=old,
                           new=audit(ids,mapping,r),acoustic=assign(ids,mapping),
                           complete=all(i in mapping for i in ids),
                           templates=assign(ids[:3]+(-1,),mapping) == "missing-Y"))
    print(panel,"issued",sum(all_marks.values()),dict(all_marks))
    assert sum(all_marks.values()) == (186 if panel=="dev" else 6)
    return sample


def compare(title,selected,field):
    rows = [r for r in selected if r[field] in BC]
    d = [r for r in rows if r["shape"] != "B"]
    print(title,len(rows),"days",len({r["day"] for r in rows}),
          "recency",sum(r[field]=="B" for r in rows),"shape",sum(r[field]==r["shape"] for r in rows),
          "disagreements",len(d),"shape-wins",sum(r[field]=="C" for r in d),
          "contrast days",len({r["day"] for r in d}))


def report(sample, mapping, detail):
    orig = [r for r in sample if r["role"] in BC]
    for k in ("old","new"):
        print(k,"scored",len(orig),dict(Counter(r[k] for r in orig)))
    print("all observed",len(sample),"joined",sum(r["complete"] for r in sample),
          "separable",sum(r["templates"] for r in sample),dict(Counter(r["acoustic"] for r in sample)))
    for role in ("A","B","C","outside"):
        print("original",role,dict(Counter(r["acoustic"] for r in sample if r["role"]==role)))
    compare("original",orig,"role")
    compare("separable templates original",[r for r in orig if r["templates"]],"role")
    compare("original scored with acoustic labels",orig,"acoustic")
    compare("all with acoustic labels",sample,"acoustic")
    for day in sorted({r["day"] for r in sample}):
        dayrows = [r for r in sample if r["day"]==day]
        compare(day+" observed="+str(len(dayrows)),dayrows,"acoustic")
    for col in ("p0","p1"):
        byday = defaultdict(list)
        ok = 0
        for r in orig:
            if r["acoustic"] in BC:
                b = r["acoustic"]=="B"
                ok += ((r[col]>=.5)==b)
                byday[r["day"]].append(-log2(r[col] if b else 1-r[col]))
        if byday:
            print("frozen",col,"right",ok,"date bits",round(mean(map(mean,byday.values())),6))
    recs = defaultdict(list)
    for r in sample:
        recs[r["rec"]].append(r)
    moved = []
    for items in recs.values():
        if len(items) < 2:
            continue
        for case,other in zip(items,items[1:]+items[:1]):
            case["shift"] = assign(case["ids"][:3]+other["ids"][3:],mapping)
            moved.append(case)
    print("rotatable",len(moved))
    compare("movable real",moved,"acoustic")
    compare("movable shift",moved,"shift")
    if detail:
        for r in sample:
            calls = r["ids"]
            dest = [mapping.get(i,("-","-")) for i in calls]
            print("match",r["rec"],*calls,r["role"],r["shape"],r["acoustic"],
                  *(a for a,_ in dest),*(b for _,b in dest),r["old"],r["new"])


def robustness(sample,mapping,data):
    source = rows(data/"S19A/retagged.csv",S19A)
    for strict in (False,True):
        alt = {}
        for line,(i,_) in mapping.items():
            values = [D(source[i][f"IPI{k}"] or "0") for k in range(1,6 if strict else 41)]
            good = [p for p in values if p.is_finite() and 1 <= p <= 7]
            if len(good)<3:
                continue
            m = median(good)
            if strict and median(abs(p-m) for p in good)>D(".05"):
                continue
            alt[line] = (i,m)
        for r in sample:
            r["limited"] = assign(r["ids"],alt)
        compare("1-7 ms"+(" first five and MAD" if strict else ""),sample,"limited")
    seen = set()
    distinct = []
    for r in sample:
        if r["acoustic"] in BC and seen.isdisjoint(r["ids"]):
            distinct.append(r)
            seen.update(r["ids"])
    compare("disjoint rows",distinct,"acoustic")
    compare("omit 061",[r for r in sample if r["day"]!="061"],"acoustic")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data",type=Path)
    parser.add_argument("log",type=Path,help="output of trio_replies.py DATA --details")
    parser.add_argument("--details",action="store_true")
    args = parser.parse_args()
    exact,mapping = link(args.data)
    for panel in ("dev","spent"):
        sample = trials(args.log,panel,exact,mapping)
        report(sample,mapping,args.details)
        if panel=="dev":
            robustness(sample,mapping,args.data)


if __name__ == "__main__":
    main()
