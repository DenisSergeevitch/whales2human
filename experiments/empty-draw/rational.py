"""Post hoc exact-rational check of #979's exchange masks, sw091a/b only.

Check the #3776 replay, conditioned on the original single clock and
eligibility of the pair. No imports from either implementation. Authored
after inspecting the published algorithm and the first reconstruction.
"""
import csv
import hashlib
import sys
from collections import Counter, namedtuple
from fractions import Fraction as F
from pathlib import Path
from statistics import median

Mark = namedtuple("Mark", "i t focal rec gaps on")
A, B = "sw091a", "sw091b"


def read(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != (
            "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"):
        raise ValueError("S19A hash mismatch")
    marks = {A: [], B: []}
    with path.open(encoding="utf-8-sig", newline="") as f:
        for i, r in enumerate(csv.DictReader(f)):
            if r["Tag"] in marks:
                h, m, s = map(int, r["TagOnTime"].split(":"))
                gaps = tuple(F(r[f"ICI{k}"]) for k in range(1, int(r["nClicks"])))
                assert 3 <= len(gaps) <= 40 and all(x > 0 for x in gaps)
                marks[r["Tag"]].append(Mark(i, F(r["TsTo"]), F(r["Focal"]) == 1,
                                           r["REC"], gaps, 3600*h+60*m+s))
    return marks


def clock(marks):
    pool = [(b.t-a.t, a, b) for a in marks[A] for b in marks[B]
            if len(a.gaps) == len(b.gaps) and abs(b.t-a.t-a.on+b.on) <= 60
            and all(abs(x-y)*1000 <= 1 for x, y in zip(a.gaps, b.gaps))]
    win = max(([p for p in pool if d <= p[0] <= d+3] for d, *_ in sorted(pool)),
              key=len)
    counts = Counter(x.i for _, a, b in win for x in (a, b))
    links = [(a, b) for _, a, b in win if counts[a.i] == counts[b.i] == 1]
    roles = [[(a.t, b.t-a.t) for a, b in links if a.focal == role and b.focal != role]
             for role in (True, False)]
    anchors = set()
    for left, right in (roles, roles[::-1]):
        for x, d in left:
            y, e = min(right, key=lambda v: (abs(x-v[0]), v[0]))
            if abs(x-y) <= 10:
                anchors.add(((x+y)/2, (d+e)/2))
    slope = median((e-d)/(y-x) for x, d in anchors for y, e in anchors if y > x)
    offset = median(d-slope*x for x, d in anchors)
    fixes = [(x, (d-offset-slope*x)*sign) for sign, group in zip((1, -1), roles)
             for x, d in group]
    assert (len(links), len(anchors), len(fixes)) == (57, 23, 49)
    return links, offset, slope, fixes


def travel(x, fixes):
    near = sorted((t, d) for t, d in fixes if abs(t-x) <= 120)
    if not near:
        return None
    for (a, p), (b, q) in zip(near, near[1:]):
        if a <= x <= b and 0 < b-a <= 120:
            return ((b-x)*p + (x-a)*q)/(b-a)
    return min(near, key=lambda v: (abs(v[0]-x), v[0]))[1]


def window(y, recs, starts, comp):
    bounds = sorted((min(x.t for x in group), max(x.t+sum(x.gaps) for x in group))
                    for group in recs)
    span = next(((lo, hi) for lo, hi in bounds if lo <= y <= hi-5), None)
    if not span:
        return None
    # Sentinel 100 matches only another idle clock (all active ages are <=30).
    def age(t):
        return min((t-x for x in starts if 0 <= t-x <= 30), default=100)
    elapsed = age(y)
    candidates = range(8, 21) if comp == 1 else [F(i, 4) for i in range(20, 121)]
    shifts = [y+sgn*d for d in candidates for sgn in (1, -1)
              if span[0] <= y+sgn*d <= span[1]-5
              and (comp == 1 or 2*abs(age(y+sgn*d)-elapsed) <= 1)]
    if len(shifts) < (8 if comp == 1 else 5):
        return None
    hits = [x-u for u in shifts for x in starts if u <= x <= u+5]
    return (any(4*d <= 1 for d in hits), any(1 < 4*d <= 8 for d in hits),
            any(d > 2 for d in hits))


def solve(marks):
    links, base, slope, fixes = clock(marks)
    bad = {v.i for a, b in links if a.focal and b.focal for v in (a, b)}
    for review in (False, True):
        for own in (True, False):
            for comp in (2, 1):
                calls = []
                selected = {t: [v for v in marks[t] if v.focal and
                                not (review and v.i in bad)] for t in (A, B)}
                for src, dst in ((A, B), (B, A)):
                    signals = []
                    if own:
                        for v in selected[src]:
                            x = v.t if src == A else (v.t-base)/(1+slope)
                            delay = travel(x, fixes)
                            if delay is not None:
                                y = x+base+slope*x if dst == B else x
                                signals.append((x, y+delay))
                    else:
                        for a, b in links:
                            q, w = (a, b) if src == A else (b, a)
                            if q.focal and not w.focal:
                                x = a.t if src == A else (b.t-base)/(1+slope)
                                signals.append((x, w.t))
                    recs = [[v for v in marks[dst] if v.rec == name]
                            for name in set(z.rec for z in marks[dst])]
                    for x, y in signals:
                        reply = window(y, recs, [v.t for v in selected[dst]], comp)
                        if reply is not None:
                            ov = any(z.t <= y <= z.t+sum(z.gaps) for z in selected[dst])
                            calls.append((x, reply + (ov, not ov)))
                blocks = []
                for x, hits in sorted(calls):
                    if not blocks or x-last > 60:
                        blocks.append([False]*5)
                    blocks[-1] = [a or b for a, b in zip(blocks[-1], hits)]
                    last = x
                def masks(part):
                    return "/".join("".join(str(int(x)) for x in block[part])
                                    for block in blocks)
                print("review" if review else "original", "own" if own else "single",
                      comp, len(calls), masks(slice(None,3)),
                      masks(slice(3,None)) if own and comp == 2 else "")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("run without -O")
    solve(read(Path(sys.argv[1]) / "S19A/dswp-2014-2016-retagged-maor-2025.csv"))
