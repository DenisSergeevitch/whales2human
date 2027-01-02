import csv
from collections import Counter, defaultdict
from datetime import date
from decimal import Decimal
from hashlib import sha256
from pathlib import Path

CAT = Path(__file__).resolve().parents[1] / "coda-catalogue"
PIN = {
    "codas-gulf": "d2f5cd43c3e43d2eba0574e1cc7d5ae45539f787be32954cad687e2ee63a686d",
    "codas-pacific": "f864edb935565e52db42521b99765321286f25642205945617fa9213c941c944",
    "left-out-gulf": "525a15b47cc93d01d28c8526abef15eb4c3c30ffb822ba3867dcfde79a816d41",
    "left-out-pacific": "26dba9e1d744f7e61e529a8678dbb6d6b20bfeebd88bed7884091c608fd1fad3",
}


def catalogue(sea, include_left=False):
    rows, days = [], set()
    for name in (["codas", "left-out"] if include_left else ["codas"]):
        key = f"{name}-{sea}"
        raw = (CAT / f"{key}.csv").read_bytes()
        if sha256(raw).hexdigest() != PIN[key]:
            raise ValueError(key)
        for r in csv.DictReader(raw.decode().splitlines()):
            r["date"] = date.fromisoformat(r["recording"][:8])
            r["day"] = date.fromisoformat(r["utc"][:10]) if r["utc"] else r["date"]
            days.update([r["date"], r["day"]])
            r["n"] = int(r["nClicks"])
            r["g"] = tuple(int(Decimal(r[f"ICI{i}"]) * 10000) for i in range(1, r["n"]))
            rows.append(r)
    group, end = {}, {}
    last = None
    for d in sorted(days):
        if last is None or (d - last).days > 1:
            first = d.isoformat()
        group[d] = first
        end[first] = d.isoformat()
        last = d
    good = []
    for r in rows:
        if "s9" in r["recorder"].lower() and sea == "gulf" and r["date"] >= date(2020, 4, 2):
            continue
        if min(r["g"]) > 0:
            r["block"] = group[r["date"]]
            good.append(r)
    print(sea, "input", len(rows), "removed for faults or invalid gaps", len(rows)-len(good))
    print("calendar blocks (start through end)", " ".join(f"{k}/{v}" for k,v in end.items()))
    return good


from itertools import combinations
from math import log

import numpy as np


def triangle(w, links):
    for i in w:
        other = w & links[i]
        for j in other:
            if other & links[j]:
                return True
    return False


def date_first(w, stamp, gaps):
    # Independent scalar distance implementation and search by distinct date.
    def close(i,j):
        terms = [log(x/y)**2 for x,y in zip(gaps[i],gaps[j])]
        return sum(terms) < .06**2 * len(terms)
    groups = defaultdict(list)
    for i in sorted(w):
        groups[stamp[i]].append(i)
    for a,b,c in combinations(groups.values(),3):
        for i in a:
            for j in b:
                if close(i,j) and any(close(i,k) and close(j,k) for k in c):
                    return True
    return False


def test(data, grades):
    candidates = [r for r in data if r["grade"] in grades]
    clear = [r for r in data if r["grade"] == "clear"]
    blocks = sorted({r["block"] for r in candidates + clear})
    scores = {d: [0,0] for d in [None] + blocks}
    example = {}
    for n in range(5,11):
        book = [r for r in clear if r["n"] == n]
        if not book:
            continue
        gaps = [r["g"] for r in book]
        stamps = [r["stamp"] for r in book]
        logs = np.log(np.array(gaps))
        def matches(r):
            delta = logs - np.log(r["g"])
            ix = np.flatnonzero(np.mean(delta**2,axis=1) < .06**2)
            return {int(i) for i in ix if stamps[i] != r["stamp"]}
        edges = [matches(r) for r in book]
        for row in candidates:
            if row["n"] != n:
                continue
            near = matches(row)
            if len({stamps[i] for i in near}) < 3:
                continue
            ok = triangle(near,edges)
            assert ok == date_first(near,stamps,gaps)
            example.setdefault(ok,row["coda"])
            # Omission only changes edges touching the removed vertices.
            changed = {book[i]["block"] for i in near}
            for d,z in scores.items():
                if d == row["block"]:
                    continue
                if d in changed:
                    remain = {i for i in near if book[i]["block"] != d}
                    if len({stamps[i] for i in remain}) < 3:
                        continue
                    z[1] += triangle(remain,edges)
                else:
                    z[1] += ok
                z[0] += 1
    sizes = Counter(r["block"] for r in candidates)
    full = scores.pop(None)
    print("witness pool",len(clear),"candidates",len(candidates),"stars, cliques",
          full,"share", round(full[1]/full[0],6),"examples",example)
    rates = []
    for d,(stars,cliques) in scores.items():
        if stars:
            rates.append((round(cliques/stars,6),d))
        print(d,sizes[d],"omitted: stars and cliques",stars,cliques)
    print("range",min(rates),max(rates),"undefined",len(scores)-len(rates))


rows = catalogue("gulf",True)
keep = [r for r in rows if 5 <= r["n"] <= 10 and r["grade"] in
        ("likely","doubtful","piece of a row","clear")]
print("removed for count or grade",len(rows)-len(keep))
for unit in ("day","block"):
    for row in keep:
        row["stamp"] = row[unit]
    for sample in [("likely","doubtful"), ("piece of a row",)]:
        print(unit,sample)
        test(keep,sample)
