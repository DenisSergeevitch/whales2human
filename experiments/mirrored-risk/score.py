"""A time-reversal calibration of T-865. The later exposure is an offline control."""
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
import csv
from fractions import Fraction
import hashlib
from itertools import combinations
from math import exp, log1p
from pathlib import Path
import sys
from typing import NamedTuple

import numpy as np

HASH = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
S = 10**22


class Row(NamedTuple):
    line: int
    tag: str
    role: str
    start: int
    n: int
    gaps: tuple

    @property
    def complete(self):
        return len(self.gaps) == self.n-1 and self.n <= 40

    @property
    def reach(self):
        return self.start + sum(self.gaps)

    def clicks(self):
        t = self.start
        yield t
        for gap in self.gaps:
            t += gap
            yield t


def units(v):
    t = Fraction(v)*S
    if t.denominator != 1:
        raise ValueError(v)
    return t.numerator


def load(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != HASH:
        raise ValueError("S19A file differs")
    with path.open() as stream:
        for line, row in enumerate(csv.DictReader(stream), 2):
            n = int(row["nClicks"])
            gaps = []
            for j in range(1, min(41, n)):
                v = units(row[f"ICI{j}"] or "0")
                if v <= 0:
                    break
                gaps.append(v)
            yield Row(line, row["Tag"], row["Focal"], units(row["TsTo"]), n, tuple(gaps))


def flags(rows):
    groups = defaultdict(list)
    for r in rows:
        groups[r.tag[:5], r.n, len(r.gaps)].append(r)
    flagged = set()
    for group in groups.values():
        for a, b in combinations(group, 2):
            if a.tag == b.tag or "1.0" not in (a.role, b.role):
                continue
            if all(abs(x-y) <= S//500 for x,y in zip(a.gaps, b.gaps)):
                flagged.update([a.line, b.line])
    return flagged


def intervals(rows, flagged, counts):
    clusters, cluster = [], {}
    for r in rows:
        if not clusters or r.start > clusters[-1] + 30*S:
            clusters.append(r.reach)
        clusters[-1] = max(clusters[-1], r.reach)
        cluster[r.line] = len(clusters)-1
    stops = [r for r in rows if r.line in flagged]
    blocks = [r.reach for r in rows if r.role == "0.0" and not r.complete]
    wearers = [r for r in rows if r.role == "1.0"]
    for a, b in zip(wearers, wearers[1:]+[None]):
        e = a.reach
        c = cluster[a.line]
        if not a.complete:
            counts["unknown"] += 1
        elif any(r.start <= e and r.reach >= e-60*S for r in stops):
            counts["duplicate"] += 1
        elif b and b.start <= e:
            counts["overlap"] += 1
        elif any(s <= e <= s+7*S for s in blocks):
            counts["blocked"] += 1
        else:
            limit = min(e+60*S, clusters[c], *(s for s in blocks if s>e),
                        *(r.start for r in stops if r.start>e))
            event = b and cluster[b.line]==c and b.line not in flagged and b.start<=limit
            if event:
                limit = b.start
            if limit > e:
                counts["retained"] += 1
                yield a, limit, b.line if event else None
            else:
                counts["no follow-up"] += 1


def touching(r, bclicks):
    return any(bisect_left(bclicks, t-S//1000) < bisect_right(bclicks, t+S//1000)
               for t in r.clicks())


def features(rows, flagged, mode, omit=()):
    a = [r for r in rows if r.role == "0.0"]
    b = [r for r in rows if r.role == "1.0"]
    bc = sorted(t for r in b for t in r.clicks())
    starts = [r.start for r in a]
    ends = sorted(r.reach for r in a if r.complete)
    own = sorted(r.reach for r in b if r.complete and r.line not in flagged)
    cues = [r.start for r in a if r.line not in omit and (mode!="clean" or not touching(r, bc))]

    def at(t):
        if mode == "parent":
            past = bisect_right(cues, t) > bisect_right(cues, t-S)
            future = bisect_right(cues, t+S) > bisect_right(cues, t)
        else:
            gap = S//5 if mode == "guard" else 0
            past = bisect_left(cues, t-gap) > bisect_right(cues, t-S)
            future = bisect_left(cues, t+S) > bisect_right(cues, t+gap)
        def count(times, lo, hi):
            return bisect_right(times, t-hi*S) - bisect_right(times, t-lo*S)
        return (past, future, bool(count(ends,2,0)), log1p(count(ends,60,2)),
                log1p(count(starts,60,1)), log1p(count(own,60,0)))
    return at


def risks(rows, flagged, sign, mode, omit=()):
    groups = defaultdict(list)
    for r in rows:
        if r.role:  # Blank roles participate only in duplicate detection.
            groups[r.tag].append(r._replace(start=sign*r.start))
    sets, counts = {}, Counter()
    for tag, seq in sorted(groups.items()):
        seq.sort(key=lambda r: (r.start,r.line))
        origin = (lambda r: r.start) if mode=="start" else (lambda r: r.reach)
        chart = [(origin(a), a.reach, end, j) for a,end,j in intervals(seq, flagged, counts)]
        at = features(seq, flagged, mode, omit)
        for start, _, end, event in chart:
            if event is None:
                continue
            age = end-start
            other = [at(o+age) for o,e,t,j in chart if j!=event and e<o+age<=t]
            sets[event] = tag, np.array([at(end), *other], dtype=float)
    return sets, counts


def fit(sets, weight=1., equal=False):
    """Penalized Breslow Newton updates. Each event is row zero of its set."""
    lengths = np.array([len(r) for r in sets])
    begin = np.cumsum(lengths)-lengths
    x = np.vstack(sets)
    design = x.sum(axis=1, keepdims=True) if equal else x
    penalty = 2. if equal else 1.
    b = np.zeros(design.shape[1])
    def sums(m):
        return np.add.reduceat(m, begin, axis=0)
    for _ in range(100):
        w = np.exp(design @ b)
        w /= np.repeat(sums(w), lengths)
        m = sums(design*w[:,None])
        grad = weight*(design[begin]-m).sum(axis=0)-penalty*b
        h = penalty*np.eye(len(b)) + weight*((design.T*w)@design - m.T@m)
        step = np.linalg.solve(h, grad)
        b += step
        if np.max(abs(step)) < 1e-10:
            return b
    raise RuntimeError("Newton did not converge")


def summary(sets):
    obs = np.sum([r[0,:2] for r in sets], axis=0)
    ref = np.sum([r[:,:2].mean(axis=0) for r in sets], axis=0)
    return f"O={obs[0]:.0f}/{obs[1]:.0f} E={ref[0]:.3f}/{ref[1]:.3f}"


def contrast(sets, weight=1.):
    b = fit(sets, weight)
    return b[0]-b[1]


def gate(rows, flagged):
    forward, counts = risks(rows, flagged, 1, "parent")
    data = [x for tag,x in forward.values()]
    coeff = fit(data)
    ratio = exp(coeff[0]-coeff[1])
    assert counts["retained"]==1002 and len(forward)==959
    assert np.array_equal(np.sum([r[0,:2] for r in data],axis=0), [262,272])
    assert round(ratio,2)==1.57
    print("gate", len(rows), "blank", sum(not r.role for r in rows), "flagged", len(flagged))
    print(dict(counts))
    print(len(forward), summary(data), f"HRs {exp(coeff[0]):.6f} {exp(coeff[1]):.6f} R={ratio:.6f}")


def analyze(rows, flagged, mode, detail=False):
    f, fc = risks(rows, flagged, 1, mode)
    r, rc = risks(rows, flagged, -1, mode)
    common = sorted(f.keys() & r.keys())
    mismatches = sum(not np.array_equal(f[j][1][0,:2], r[j][1][0,1::-1]) for j in common)
    assert all(f[j][0] == r[j][0] for j in common)
    assert mode=="clean" or mismatches==0
    days = sorted({f[j][0][:5] for j in common})
    fw = [f[j][1][:,:2] for j in common]
    rv = [r[j][1][:,:2] for j in common]
    print(mode, "common", len(common), "days", len(days),
          f"paired R={exp(contrast(fw+rv,.5)):.6f}")
    if mode=="clean":
        print("event cue mismatches after orientation-specific filter", mismatches)
    if not detail:
        return
    print("forward", len(f), dict(fc), summary(fw))
    print("reverse", len(r), dict(rc), summary(rv))
    print("all columns", f"R={exp(contrast([d[j][1] for d in (f,r) for j in common],.5)):.6f}")
    full = fw+rv
    b = fit(full, .5, equal=True)[0]
    ref = np.zeros(2)
    for data in full:
        w = np.exp(data.sum(axis=1)*b)
        ref += .5*(w @ data)/w.sum()
    print(f"equal beta={b:.6f} weighted reference={ref[0]:.6f}/{ref[1]:.6f}",
          f"score difference={ref[1]-ref[0]:.6f}")
    swapped = exp(contrast(full+[v[:,::-1] for v in full], .25))
    assert abs(swapped-1)<1e-9
    print(f"antithetic control R={swapped:.9f}")
    print("omit n R forward reverse odd even")
    for omit in [[], *([day] for day in days), ["sw078","sw091"]]:
        ids = [i for i,j in enumerate(common) if f[j][0][:5] not in omit]
        a, z = [fw[i] for i in ids], [rv[i] for i in ids]
        u, v = contrast(a), contrast(z)
        print("+".join(omit) or "none", len(a),
              *(f"{exp(d):.6f}" for d in (contrast(a+z,.5),u,v,(u-v)/2,(u+v)/2)))


def toy(delay):
    seq = []
    for k in range(100):
        for role, starts in [("1.0",[0,300,660,960]), ("0.0",[275,325,635,685])]:
            for i,start in enumerate(starts):
                t = (12000*k + start + (100*delay if i>=2 else 0))*S//100
                seq.append(Row(len(seq)+1,"model",role,t,3,(S//10,S//10)))
        if k in (0,9,99):
            analyze(seq,set(),"toy-delay" if delay else "toy")
        if k==0:
            for sign in (1,-1):
                d,_ = risks(seq, set(), sign, "toy")
                print("toy sets", sign, [d[j][1][:,:2].astype(int).tolist() for j in (2,3)])


if __name__ == "__main__":
    data = list(load(Path(sys.argv[1])))
    duplicate = flags(data)
    gate(data, duplicate)
    for test in ["mirrored","clean","guard","start"]:
        analyze(data, duplicate, test, test=="mirrored")
    toy(0)
    toy(1)
