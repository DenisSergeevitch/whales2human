"""Separate a caller cue from possible address and contact functions."""
import csv
import hashlib
from collections import defaultdict
from datetime import datetime
from itertools import combinations, product, accumulate
from pathlib import Path
from statistics import mean
import sys
from types import SimpleNamespace

import numpy as np
import pandas as pd
from scipy.io import loadmat

TYPES = ("5R1", "1+1+3")
TIMES = "dswp-2014-2016-retagged-maor-2025.csv"
S = 10**9
TOL = 2*10**6
FLAGS = {"061b": 26830, "078a": 35600, "085a": 34260, "090b": 32485,
         "106a": 30655, "106b": 32175, "114b": 23390, "119a": 33470, "119b": 31620}


def read(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def gaps(r):
    return tuple(round(float(r[f"ICI{k}"])*S) for k in range(1, min(int(r["nClicks"]), 41)))


def known(hist):
    pool, names = [], defaultdict(set)
    for r in read(hist)[:4930]:
        assert 2005 <= int(r["Date"][-4:]) <= 2012
        g = gaps(r)
        ident = r["IDN"]
        if not (r["Unit"] and ident.isdigit() and len(ident) == 4 and len(g) == 4 and min(g) > 0):
            continue
        key = (r["Date"], g)
        names[key].add(ident)
        pool.append((r, key))
    out = defaultdict(list)
    for r, key in pool:
        if len(names[key]) == 1 and r["CodaType"] in TYPES:
            out[r["CodaType"], r["Unit"], r["IDN"]].append(
                (r["Date"], int(r["codaNUM2018"]), key[1]))
    return out


def features(g):
    v = np.log(np.array(g)/S)
    total = np.log(sum(g)/S)
    return (v, np.array([total]), v-total)


def vote(d):
    return (np.sign(d)+1)/2


def classify(library, out):
    cases = []
    for kind, unit in sorted({k[:2] for k in library}):
        animals = {i: x for (t, u, i), x in library.items() if (t, u) == (kind, unit)}
        for a, b in combinations(sorted(animals), 2):
            days = sorted({d for i in [a, b] for d, _, _ in animals[i]})
            for day in days:
                train = {i: [features(g) for d, _, g in animals[i] if d != day] for i in [a, b]}
                if min(map(len, train.values())) < 3:
                    continue
                present = all(any(d == day for d, _, _ in animals[i]) for i in [a, b])
                centers = {i: [np.mean(z, axis=0) for z in zip(*train[i])] for i in [a, b]}
                for i, j in [(a, b), (b, a)]:
                    for date, code, g in animals[i]:
                        if date != day:
                            continue
                        delta = [np.linalg.norm(z-y)-np.linalg.norm(z-x)
                                 for z, x, y in zip(features(g), centers[i], centers[j])]
                        cases.append(dict(kind=kind, unit=unit, day=day, pair=a+"-"+b, caller=i,
                                          rival=j, code=code, both=int(present),
                                          full=vote(delta[0]), duration=vote(delta[1]),
                                          shape=vote(delta[2])))
    table = pd.DataFrame(cases)
    table.to_csv(out/"identity.csv", index=False)
    for strict in (True, False):
        group = table[table.both == 1] if strict else table
        for kind, sub in group.groupby("kind"):
            vals = ["full", "duration", "shape"]
            pairs = sub.groupby(["day", "unit", "pair", "caller"])[vals].mean().groupby(
                level=[0, 1, 2]).mean()
            daily = pairs.groupby(level=0).mean()
            print("identity", strict, kind, "dates, pairs, unique", len(daily), len(pairs),
                  sub.code.nunique(), "equal date", daily.mean().round(4).to_dict())
            if not strict:
                continue
            print(pairs.to_string())
            a = daily.full.to_numpy()-.5
            if len(a) <= 16:
                null = np.array(list(product([-1, 1], repeat=len(a)))) @ a
            else:
                null = np.random.default_rng(5151).choice([-1, 1], (100000, len(a))) @ a
            print("sign tail", np.mean(null >= a.sum()-1e-10))
            for level in [0, 1]:
                v = [pairs[pairs.index.get_level_values(level) != x].groupby(level=0).full.mean()
                     .mean() for x in pairs.index.get_level_values(level).unique()]
                print("omit date/unit", level, min(v), max(v))


def streams(source):
    tags, focal = defaultdict(list), defaultdict(list)
    for r in read(source):
        tag = r["Tag"][2:]
        day = datetime.strptime(r["Date"][-4:]+tag[:3], "%Y%j").date().isoformat()
        g = gaps(r)
        t = round(float(r["TsTo"])*S)
        role = int(r["Whale"])
        f = r["Focal"] == "1.0"
        n = int(r["nClicks"])
        valid = (2 <= n <= 41 and min(g) > 0 and r["Focal"] in ("1.0", "0.0") and (role == 1) == f)
        a = SimpleNamespace(code=int(r["codaNUM2018"]), t=t, end=t+sum(g), role=role, wear=f,
                            tag=tag, valid=valid, kind=r["guy_coda_type"], n=n, g=g, day=day,
                            unit=r["Unit"], ident=r["IDN"], name=r["Name"], rec=r["REC"])
        if f and 4 <= n <= 41:
            focal[day, n].append(a)
        tags[tag].append(a)
    for tag, rows in tags.items():
        rows.sort(key=lambda c: (c.t, c.code))
        marks = sorted((t, c.code) for c in rows for t in accumulate(c.g, initial=c.t))
        bad = set()
        for (t, i), (u, j) in zip(marks, marks[1:]):
            if u-t <= TOL and i != j:
                bad.update((i, j))
        for a in rows:
            disputed = a.wear and any(b.tag != tag and max(abs(x-y) for x, y in zip(a.g,b.g)) <= TOL
                                      for b in focal[a.day, a.n])
            a.ok = (a.valid and not disputed and a.code not in bad and
                    a.end < S*(FLAGS.get(tag, float("inf"))-30))
    return tags


def addresses(tags, library, out):
    detail = []
    for tag, block in tags.items():
        who = next((p for p in block if p.wear), None)
        if who is None:
            continue
        for i, a in enumerate(block[:-1]):
            if a.wear or not a.ok or a.kind not in TYPES or a.n != 5:
                continue
            b = block[i+1]
            if (not b.ok or b.rec != a.rec or not 400000000 < b.t-a.end <= 6400000000
                    or any(p.end >= a.t for p in block[:i])):
                continue
            prior = [p for p in block[:i] if p.ok and p.n == 5 and p.kind == a.kind
                     and p.end <= a.t-30*S]
            def score(v):
                if len(v) < 3:
                    return np.nan
                return float(np.linalg.norm(np.log(a.g)-np.log(v).mean(axis=0)))
            ages = [(a.t-p.t)/S for p in block[:i] if p.rec == a.rec and p.wear and p.ok]
            detail.append(dict(day=a.day, tag=tag, name=a.name, kind=a.kind, start=a.code,
                               next=b.code, switch=int(b.wear), age=min([30]+ages),
                               self_dist=score([p.g for p in prior if p.wear]),
                               other_dist=score([p.g for p in prior if not p.wear and p.role==a.role]),
                               old_dist=score([g for _, _, g in library.get((a.kind, who.unit, who.ident), [])])))
    table = pd.DataFrame(detail)
    table.to_csv(out/"addresses.csv", index=False)
    for kind, t in table.groupby("kind"):
        for distance in ["self_dist", "old_dist", "other_dist", "stratified"]:
            col = "old_dist" if distance == "old_dist" else "self_dist"
            selected = t.dropna(subset=[col] + (["other_dist"] if distance == "other_dist" else []))
            result = []
            for (day, tag), v in selected.groupby(["day", "tag"]):
                pairs = [(yes, no) for yes in v[v.switch == 1].itertuples()
                         for no in v[v.switch == 0].itertuples()
                         if distance != "stratified" or (yes.age <= 10) == (no.age <= 10)]
                if not pairs:
                    continue
                def auc(c):
                    return mean(vote(getattr(b,c)-getattr(a,c)) for a,b in pairs)
                result.append(dict(day=day, tag=tag, n=len({r.start for ab in pairs for r in ab}),
                                   name=v.name.iloc[0], wins=int(v.switch.sum()), pairs=len(pairs),
                                   auc=auc(col), recency=auc("age"),
                                   control=auc("other_dist") if distance=="other_dist" else np.nan))
            print("copy", kind, distance, len(t), len(selected))
            if result:
                data = pd.DataFrame(result)
                by = data.groupby("day")[["auc","recency","control"]].mean()
                print(data.to_string(index=False), len(by), "dates", data.n.sum(), "calls",
                      "mean", by.mean().round(4).to_dict(), "omit",
                      [round(by.auc.drop(k).mean(),3) for k in by.index])


def greetings(tags, out):
    cases = []
    for tag, block in tags.items():
        w = [p for p in block if p.wear]
        used = set()
        for before, opening, after in zip(w, w[1:], w[2:]):
            if (not all(p.ok and p.rec == opening.rec for p in (before,opening,after))
                    or not 10*S <= opening.t-before.end <= 60*S
                    or not 0 < after.t-opening.end <= 10*S
                    or used.intersection((opening.code,after.code))):
                continue
            used.update([opening.code,after.code])
            calls = [p for p in block if before.end < p.t < opening.t and not p.wear
                     and p.rec == opening.rec]
            cases.append(dict(day=opening.day, tag=tag, name=opening.name, prior=before.code,
                              first=opening.code, second=after.code, others=len(calls),
                              clear=sum(p.ok for p in calls), gap=(opening.t-before.end)/S,
                              first_kind=opening.kind, next_kind=after.kind))
    t = pd.DataFrame(cases)
    t.to_csv(out/"returns.csv",index=False)
    for name,v in [("active",t[t.others>=2]),("all",t),("no marks",t[t.others==0]),
                   ("clear",t[t.clear>=2])]:
        print("return", name, len(v), v.day.nunique())
        for kind in TYPES:
            a = (v.first_kind == kind).astype(int)
            b = (v.next_kind == kind).astype(int)
            print(kind, sum(a), sum(b), "wins losses ties", sum(a>b), sum(a<b), sum(a==b),
                  (a-b).groupby(v.day).sum().to_dict())


def surface(tags, files, out):
    cases = []
    for path in files:
        tag = path.name[5:9]
        d = loadmat(path, variable_names=["p","fs"], squeeze_me=True)
        p, fs = d["p"], float(d["fs"])
        stop = min(len(p)/fs, FLAGS.get(tag, float("inf"))-30)
        s, e = np.where(np.diff(np.r_[False, p>10, False]))[0].reshape(-1,2).T
        for a,b in zip(s,e):
            if (a == 0 or (b-a)/fs < 1200 or b/fs+60 > stop or not np.isfinite(p[a-1])
                    or not np.isfinite(p[b:b+int(60*fs)]).all()):
                continue
            events = [c for c in tags[tag] if c.ok and c.wear and b/fs <= c.t/S < b/fs+60]
            cases.append(dict(tag=tag, day=tags[tag][0].day, return_s=b/fs, marks=len(events),
                              first=events[0].code if events else "", kind=events[0].kind if events else ""))
    t = pd.DataFrame(cases)
    t.to_csv(out/"surface.csv",index=False)
    print("depth returns",len(t), "eligible wearer starts",t.marks.sum())
    print(t[t.marks>0].to_string(index=False))


if __name__ == "__main__":
    root, hist, out = map(Path, sys.argv[1:])
    out.mkdir(exist_ok=True, parents=True)
    files = []
    for line in Path(__file__).with_name("contact.sha256").read_text().splitlines():
        sha,name = line.split()
        path = hist if name=="DominicaCodas.csv" else root/name
        with path.open("rb") as f:
            if hashlib.file_digest(f,"sha256").hexdigest() != sha:
                raise ValueError(name)
        if name.startswith("S06/"):
            files.append(path)
    library = known(hist)
    classify(library, out)
    tags = streams(root/TIMES)
    greetings(tags, out)
    addresses(tags, library, out)
    surface(tags, files, out)
