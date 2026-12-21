"""Frozen first-five shape forecast. See partner-shape-plan.md."""
import argparse
import csv
import hashlib
import json
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal as D
from itertools import product
from math import log
from pathlib import Path
from statistics import mean

import numpy as np

SHA = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
TAGS = dict(zip("sw106a sw114b sw119a sw061b sw078a sw085a sw090a".split(),
                ("2014-04-16", "2014-04-24", "2014-04-29", "2015-03-02",
                 "2015-03-19", "2015-03-26", "2015-03-31"), strict=True))
DAYS = {tag[:5]: day for tag, day in TAGS.items()}
EPS = 1e-12


@dataclass(frozen=True)
class Mark:
    row: int
    rec: str
    role: int
    start: D
    gaps: tuple

    @property
    def five(self):
        return self.start + sum(self.gaps[:4])

    @property
    def end(self):
        return self.start + sum(self.gaps)

    @property
    def shape(self):
        a, b, c, d = self.gaps[:4]
        return log((c+d)/(a+b))

    @property
    def span(self):
        return log(sum(self.gaps[:4]))


def read(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA:
        raise ValueError("Check S01 version and line endings")
    rows = []
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for i, d in enumerate(csv.DictReader(stream), 2):
            if d["REC"][:5] not in DAYS:
                continue
            n = int(d["nClicks"])
            start = D(d["TsTo"])
            gaps = tuple(D(d[f"ICI{k}"]) for k in range(1, n))
            if n < 1 or not start.is_finite() or any(not v.is_finite() or v <= 0 for v in gaps):
                raise ValueError(f"Unusable onset or gap at source row {i}")
            rows.append(Mark(i, d["REC"], int(d["Whale"]), start, gaps))
    return rows


def disputed(rows):
    buckets, bad = defaultdict(list), set()
    for a in rows:
        if a.role != 1:
            continue
        key = (DAYS[a.rec[:5]], len(a.gaps))
        for b in buckets[key]:
            if a.rec[:6] != b.rec[:6] and all(abs(x-y) < D(".002")
                                               for x, y in zip(a.gaps, b.gaps)):
                bad.update((a.row, b.row))
        buckets[key].append(a)
    return bad


def features(a0, a, b0, b1, activity):
    # No response arguments. No use of A's eventual length beyond click five.
    h = [b0.shape, b0.span, b0.shape-b1.shape if b1 else 0., int(b1 is not None),
         float(a.start-b0.start), float(a.start-a0.start), activity]
    return h + [a.shape, a.span, a.shape-a0.shape]


def select(marks, bad):
    groups, counts = defaultdict(list), Counter()
    for c in marks:
        if c.rec[:6] in TAGS:
            groups[c.rec].append(c)
    rows = []
    for rec in sorted(groups):
        seq = sorted(groups[rec], key=lambda c: (c.start, c.row))
        times = Counter(c.start for c in seq)
        roles = len({c.role for c in seq})
        used = set()
        for i, a in enumerate(seq):
            if a.role == 1:
                continue
            if len(a.gaps) < 4:
                counts["short A"] += 1
                continue
            b = seq[i+1] if i+1 < len(seq) else None
            if times[a.start] != 1 or (b and b.start <= a.five):
                counts["tied A or another start by A5"] += 1
                continue
            history = [c for c in seq[:i] if a.start-c.start <= 30]
            aa = [c for c in history if c.role == a.role]
            bb = [c for c in history if c.role == 1]

            def usable(c):
                return (c.row not in bad and times[c.start] == 1 and
                        len(c.gaps) >= 4 and c.five <= a.start)

            if not aa or not bb:
                counts["missing A0 or B0"] += 1
                continue
            a0, b0 = aa[-1], bb[-1]
            if not usable(a0) or not usable(b0):
                counts["ambiguous, short, disputed or late history"] += 1
                continue
            b1 = bb[-2] if len(bb) > 1 and usable(bb[-2]) else None
            f = features(a0, a, b0, b1, len(history))
            if b is None or b.start-a.five > 10:
                counts["no next start by ten seconds"] += 1
            elif b.role != 1 or times[b.start] != 1:
                counts["next start other role or tied"] += 1
            elif len(b.gaps) < 4:
                counts["short B"] += 1
            elif b.row in bad:
                counts["disputed B"] += 1
            else:
                counts["scored"] += 1
                ids = [c.row for c in (a0, a, b0, b, b1) if c]
                disjoint = used.isdisjoint(ids)
                if disjoint:
                    used.update(ids)
                rows.append(dict(day=TAGS[rec[:6]], rec=rec, role=a.role,
                                 a0=a0.row, a=a.row, b0=b0.row, b=b.row,
                                 b1=b1.row if b1 else None, two=roles == 2,
                                 lag=b.start-a.five >= D(".1"), disjoint=disjoint,
                                 ended=b.start > a.end and max(a0.end, b0.end) < a.start,
                                 f=f, y=b.shape-b0.shape))
    return rows, counts


def estimate(train, test, cols, rotate=False):
    """Date-balanced ridge. Fit all preprocessing exclusively on train."""
    def matrix(records):
        x = np.array([r["f"] for r in records], dtype=float)
        if rotate:
            x[:, -1] = [r["rotated"] for r in records]
        return x[:, cols]

    x, z = matrix(train), matrix(test)
    y = np.array([r["y"] for r in train])
    freq = Counter(r["day"] for r in train)
    w = np.array([1/(len(freq)*freq[r["day"]]) for r in train])
    mu, bias = w @ x, w @ y
    sd = np.sqrt(w @ (x-mu)**2)
    sd[sd < EPS] = 1.
    x = (x-mu)/sd
    gram = (x.T*w) @ x + .1*np.eye(x.shape[1])
    coef = np.linalg.solve(gram, x.T @ (w*(y-bias)))
    return bias + ((z-mu)/sd) @ coef


def forecast(rows, rotated=False):
    models = dict(H=list(range(7)), C=list(range(9)), F=list(range(10)),
                  HX=[*range(7), 9])
    if rotated:
        models["R"] = models["F"]
    days = sorted({r["day"] for r in rows})
    if len(days) < 2:
        raise ValueError("Need at least two dates for held-out predictions")
    scored = []
    for d in days:
        train = [r for r in rows if r["day"] != d]
        test = [r for r in rows if r["day"] == d]
        preds = {k: estimate(train, test, cols, k == "R") for k, cols in models.items()}
        for i, r in enumerate(test):
            p = dict(repeat=0., **{k: float(v[i]) for k, v in preds.items()})
            err = {k: abs(v-r["y"]) for k, v in p.items()}
            scored.append({**r, "pred": p, "err": err, "gain": err["C"]-err["F"]})
    return scored


def rotate(rows):
    groups = defaultdict(list)
    for r in rows:
        groups[r["rec"], r["role"]].append(r)
    return [{**a, "rotated": b["f"][-1]} for seq in groups.values() if len(seq) > 1
            for a, b in zip(seq, seq[1:] + seq[:1])]


def summarize(scored):
    if not scored:
        return None
    def mae(group):
        return {k: mean(r["err"][k] for r in group) for k in group[0]["err"]}

    by_day = defaultdict(list)
    for r in scored:
        by_day[r["day"]].append(r)
    daily = {d: dict(n=len(g), **mae(g), gain=mean(r["gain"] for r in g))
             for d, g in sorted(by_day.items())}
    avg = {k: mean(g[k] for g in daily.values()) for k in [*scored[0]["err"], "gain"]}
    gains = [v["gain"] for v in daily.values()]
    hits = sum(sum(x*s for x, s in zip(gains, signs)) >= sum(gains)-EPS
               for signs in product([-1, 1], repeat=len(gains)))
    wtl = [sum(r["gain"] > EPS for r in scored), sum(abs(r["gain"]) <= EPS for r in scored),
           sum(r["gain"] < -EPS for r in scored)]
    return dict(n=len(scored), excerpts=len({r["rec"] for r in scored}),
                days=len(daily), daily=daily, dates_mean=avg, pooled=mae(scored),
                relative=avg["gain"]/avg["C"] if avg["C"] else None,
                wins_ties_losses=wtl, tail=[hits, 2**len(gains)],
                omit={d: mean(a["gain"] for k, a in daily.items() if k != d)
                      for d in daily} if len(daily) > 1 else {})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    marks = read(args.source)
    bad = disputed(marks)
    rows, counts = select(marks, bad)
    scores = forecast(rows)
    largest = min(Counter(r["day"] for r in rows).items(), key=lambda a: (-a[1], a[0]))[0]
    reduced = forecast([r for r in rows if r["day"] != largest])
    broken = rotate(rows)
    rotated = forecast(broken, True) if len({r["day"] for r in broken}) > 1 else []
    result = dict(source_marks=len(marks), disputed=len(bad), screening=dict(counts),
                  full=summarize(scores), largest=largest, refit=summarize(reduced),
                  rotation=summarize(rotated))
    for k in ("two", "lag", "ended", "disjoint"):
        result[k] = summarize([r for r in scores if r[k]])
    args.out.mkdir(parents=True, exist_ok=False)
    (args.out/"summary.json").write_text(json.dumps(result, indent=2)+"\n", encoding="utf-8")
    for title, table in [("predictions", scores), ("rotation", rotated), ("refit", reduced)]:
        with (args.out/(title+".json")).open("x", encoding="utf-8") as file:
            json.dump(table, file, indent=2)
    print("S01 exclusions and scores", counts)
    for k in ("full", "refit", "rotation", "two", "lag", "ended", "disjoint"):
        r = result[k]
        print(k, (r["n"], r["days"], r["dates_mean"], r["tail"]) if r else None)


if __name__ == "__main__":
    main()
