"""T-386 #388. Count each wearer's first incoming opportunity on its own clock."""
import argparse
import csv
import hashlib
from collections import Counter, defaultdict
from dataclasses import dataclass
from itertools import combinations
from math import isfinite, log10
from pathlib import Path
from statistics import median

import numpy as np
from scipy.optimize import minimize
from scipy.special import expit

S01 = "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45"
S19A = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
DEV = {"20140416", "20140424", "20140429", "20150302", "20150319", "20150326", "20150331"}


@dataclass
class Call:
    line: int
    rec: str
    tag: str
    focal: str
    start: float
    end: float
    gaps: tuple
    ipi: tuple
    flag: bool = False

    def voice(self, strict):
        v = self.ipi[:3] if strict else self.ipi
        if strict and (not all(1 <= i <= 7 for i in v) or max(v)-min(v) > .3+1e-9):
            return None
        values = [i for i in v if isfinite(i) and i > 0 and i != 65535]
        return median(values) if len(values) >= 3 else None


def read(path, pin):
    if hashlib.sha256(path.read_bytes()).hexdigest() != pin:
        raise ValueError(f"Check release for {path.name}")
    with path.open(encoding="utf-8-sig", newline="") as stream:
        yield from csv.DictReader(stream)


def load(folder, recover=False):
    dates, votes, records = {}, defaultdict(Counter), defaultdict(list)
    for row in read(folder/"DominicaCodas.csv", S01):
        d, m, y = row["Date"].replace("/", "-").split("-")
        dates[row["codaNUM2018"]] = y+m.zfill(2)+d.zfill(2)
    for i, row in enumerate(read(folder/"dswp-2014-2016-retagged-maor-2025.csv", S19A), 2):
        tag = row["Tag"]
        if row["codaNUM2018"] in dates:
            votes[tag][dates[row["codaNUM2018"]]] += 1
        gaps = tuple(float(row.get(f"ICI{k}") or 0) for k in range(1, int(row["nClicks"])))
        gaps = tuple(g if isfinite(g) else 0. for g in gaps)
        if recover and 0 in gaps:
            tail = [float(row[f"ICI{k}"]) for k in range(1, 41)]
            positive = tuple(v for v in tail if v > 0)[:len(gaps)]
            if len(positive) == len(gaps) and abs(sum(positive)-float(row["Duration"])) < 1e-7:
                print("restored", i, len(gaps), round(sum(positive)-sum(gaps), 8))
                gaps = positive
        ipi = tuple(float(row[f"IPI{k}"] or "nan") for k in range(1, 41))
        t = float(row["TsTo"])
        records[tag, row["REC"]].append(
            Call(i, row["REC"], tag, row["Focal"], t, t+sum(gaps), gaps, ipi))
    days = {k: v.most_common(1)[0][0] for k, v in votes.items()}
    blocks = defaultdict(list)
    for (tag, rec), values in records.items():
        for c in values:
            blocks[days[tag], len(c.gaps)].append(c)
    for block in blocks.values():
        for a, b in combinations(block, 2):
            if a.tag != b.tag and "1.0" in (a.focal, b.focal) and all(
                    abs(i-j) <= .002+1e-9 for i, j in zip(a.gaps, b.gaps)):
                a.flag = b.flag = True
    print("incomplete", [c.line for r in records.values() for c in r if min(c.gaps, default=0) <= 0])
    return days, records


@dataclass
class Trial:
    date: str
    key: tuple
    ids: tuple
    diff: int
    target: int
    x: list


def cases(days, records, mode):
    trials, counts = [], defaultdict(Counter)
    for key, seq in records.items():
        date = days[key[0]]
        count = counts[date in DEV]
        incoming = sorted((c for c in seq if c.focal == "0.0"), key=lambda c: (c.end, c.line))
        wear = [c for c in seq if c.focal == "1.0"]
        if mode not in ("audit", "original-first") and any(min(c.gaps, default=0) <= 0 for c in seq):
            count["incomplete REC"] += len(incoming)
            continue
        seen = set()
        for c in incoming:
            t = c.end
            w = max((q for q in wear if q.end <= t), key=lambda q: (q.end, q.line), default=None)
            if w is None or t-w.end > 30 or c.start < w.end:
                count["wearer history"] += 1
                continue
            if mode != "audit" and w.line in seen:
                count["later"] += 1
                continue
            if mode in ("first", "strict", "original-first"):
                seen.add(w.line)
            if any(c.start <= q.start <= t or (mode not in ("audit", "original-first") and q.start <= t < q.end)
                   for q in wear):
                count["active"] += 1
                continue
            a = max((q for q in incoming if 0 <= w.start-q.end <= 10),
                    key=lambda q: (q.end, q.line), default=None)
            if a is None:
                count["no A"] += 1
                continue
            av, wv, cv = (q.voice(mode == "strict") for q in (a, w, c))
            if None in (av, wv, cv) or min(abs(av-wv), abs(cv-wv)) <= .1+1e-9:
                count["unclear or near"] += 1
                continue
            gap = abs(cv-av)
            if .05+1e-9 < gap <= .1+1e-9:
                count["middle"] += 1
                continue
            if any(q.flag and q.start <= t and q.end >= min(a.start, t-30) for q in seq):
                count["duplicate past"] += 1
                continue
            if mode == "eligible":
                seen.add(w.line)
            if any(q.flag and t < q.start <= t+3 for q in seq):
                count["duplicate future"] += 1
                continue
            target = min((q for q in wear if t < q.start <= t+3),
                         key=lambda q: (q.start, q.line), default=None)
            if target is None and not any(q.start > t+3 for q in seq):
                count["unknown"] += 1
                continue
            x = [log10(t-w.end), log10(max(.001, c.start-w.end)),
                 sum(t-30 <= r.end <= t for r in wear),
                 sum(t-30 <= r.end <= t for r in incoming), log10(1+len(c.gaps))]
            count["known"] += 1
            trials.append(Trial(date, key, (a.line, w.line, c.line), int(gap > .1+1e-9),
                                target.line if target else 0, x))
    for k in (True, False):
        print(mode, "development" if k else "later", dict(counts[k]))
    return trials


def predict(train, test):
    x = np.array([v.x for v in train])
    mu, sd = x.mean(0), x.std(0)
    sd[sd == 0] = 1
    def transform(a):
        return np.c_[np.ones(len(a)), (a-mu)/sd]
    z = transform(x)
    y = np.array([int(v.target > 0) for v in train])
    def loss(b):
        u = z@b
        return (np.sum(np.logaddexp(0., u)-u*y)+.5*b[1:]@b[1:],
                z.T@(expit(u)-y)+np.r_[0, b[1:]])
    fit = minimize(loss, np.zeros(6), jac=True, method="BFGS", tol=1e-9)
    assert max(abs(fit.jac)) < 1e-5
    return expit(transform(np.array([v.x for v in test]))@fit.x)


def score(rows, label, later=False, equal=False, detail=False):
    learn = [v for v in rows if v.date in DEV]
    test = [v for v in rows if (v.date in DEV) != later]
    if not test:
        print(label, "no cases")
        return
    p, day = np.zeros(len(test)), np.array([v.date for v in test])
    y = np.array([int(v.target > 0) for v in test])
    change = np.array([v.diff for v in test])
    counts = Counter(v.ids[1] for v in test)
    wt = np.array([1./counts[v.ids[1]] if equal else 1. for v in test])
    num, den = 0., 0.
    for d in sorted(set(day)):
        ix = np.where(day == d)[0]
        wt[ix] /= wt[ix].sum()
        p[ix] = predict([v for v in learn if v.date != d], [test[i] for i in ix])
        one = y[ix][change[ix] == 1]
        zero = y[ix][change[ix] == 0]
        num += (one.sum()*len(zero)-zero.sum()*len(one))/len(ix)
        den += len(one)*len(zero)/len(ix)
        if detail:
            print("date", d, "similar", zero.sum(), len(zero), "different", one.sum(), len(one))
    wt /= wt.sum()
    def errors(delta):
        return (y-np.clip(p+delta, 0, 1))**2
    cue = .1*(2*change-1)
    gain = errors(0)-errors(cue)
    print(label, len(test), "W", len(counts), "unique returns", len({v.target for v in test if v.target}),
          "similar", y[change == 0].sum(), (change == 0).sum(), "different", y[change == 1].sum(),
          change.sum(), "raw MH", round(num/den, 6) if den else None,
          "error", np.round([errors(a)@wt for a in (0, cue, -cue)], 7), "gain", round(gain@wt, 7))
    if detail:
        for i, v in enumerate(test):
            print("trial", v.date, *v.ids, v.diff, v.target, round(p[i], 9))
        for d in sorted(set(day)):
            m = day == d
            print(d, "gain / omit", round(np.average(gain[m], weights=wt[m]), 6),
                  round(np.average(gain[~m], weights=wt[~m]), 6) if not m.all() else None)
        rng = np.random.default_rng(386)
        perm = np.tile(cue, (9999, 1))
        blocks = defaultdict(list)
        for i, v in enumerate(test):
            blocks[v.key].append(i)
        for ix in blocks.values():
            perm[:, ix] = rng.permuted(perm[:, ix], axis=1)
        null = (errors(0)-errors(perm))@wt
        print("shuffled mean / upper tail", round(null.mean(), 7),
              (1+(null >= gain@wt-1e-12).sum())/10000)


def clock_check(folder):
    # Post-review audit only. These records never enter the primary score.
    duration = {i: float(r["Duration"]) for i, r in enumerate(
        read(folder/"dswp-2014-2016-retagged-maor-2025.csv", S19A), 2)}
    for rows in ({465}, {3368}, {465, 3368}, None):
        days, records = load(folder)
        for calls in records.values():
            for c in calls:
                if min(c.gaps, default=0) <= 0 and (rows is None or c.line in rows):
                    c.end = c.start+duration[c.line]
        print("Duration substitution", sorted(rows) if rows else "all incomplete")
        audit = cases(days, records, "audit")
        first = cases(days, records, "original-first")
        score(audit, "original")
        score(first, "original first")
        score(audit, "original equal W", equal=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("folder", type=Path)
    ap.add_argument("--later", action="store_true")
    ap.add_argument("--audit-clocks", action="store_true")
    ap.add_argument("--recover", action="store_true")
    args = ap.parse_args()
    if args.audit_clocks:
        clock_check(args.folder)
        raise SystemExit
    data = load(args.folder, args.recover)
    for name in ("audit", "first", "strict", "eligible"):
        sample = cases(*data, name)
        score(sample, name, args.later, detail=name == "first")
        if name == "audit":
            score(sample, "equal W", args.later, equal=True)
        if not args.later:
            score([v for v in sample if v.date != "20150302"], "no March 2")
