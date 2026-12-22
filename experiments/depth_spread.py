"""T-318. Score an upper bound on B's absolute depth projection error."""
from bisect import bisect_right
from collections import Counter
from hashlib import sha256
from math import ceil, isfinite
from pathlib import Path
import sys
from typing import NamedTuple

import numpy as np
import rdata

SHA = "aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8"
PAIRS = {1: ("241a", "241b"), 3: ("244a", "245a"),
         8: ("255b", "255c"), 9: ("259a", "259b")}
SCALE = np.array([200, 50, 50, 50, 5, 5, 1, 1, 200, 50, 5, 1, 60])


class Minute(NamedTuple):
    row: int
    base: bool
    z: float
    strokes: float
    flag: float

    def valid(self):
        return (self.base and isfinite(self.z) and self.flag in (0, 1)
                and isfinite(self.strokes) and self.strokes >= 0)


class Trial(NamedTuple):
    exp: int
    tag: str
    b: int
    a: int
    flag: int
    prior: float
    error: float
    features: tuple


def read(path):
    if sha256(path.read_bytes()).hexdigest() != SHA:
        raise ValueError("Expected pinned Supplementary_data.Rdata")
    data = rdata.read_rda(path)
    tags = {k: {} for pair in PAIRS.values() for k in pair}
    for i, r in enumerate(data["mtab"].itertuples(), 1):
        tag = r.ind.removeprefix("sw19_")
        if tag in tags:
            t = round(r.datetime*10)
            if t in tags[tag] or abs(r.datetime*10-t) > .001:
                raise ValueError("Ambiguous timestamp")
            tags[tag][t] = Minute(i, data["fitBool_baseline"][i-1],
                                  r.depth_first, r.fluken, r.BUZZ_pres)
    print("table", len(data["mtab"]), "selected tags", sum(map(len, tags.values())))
    return tags


def select(exp, tag, b, a):
    counts = Counter()
    times = sorted(a)
    for t, now in sorted(b.items()):
        if not now.base or not isfinite(now.z) or now.z < 50:
            counts["current"] += 1
            continue
        past = [b.get(t-600*k) for k in (1, 2, 3)]
        if not all(p and p.valid() for p in past):
            counts["history"] += 1
            continue
        i = bisect_right(times, t-900)-1
        if i < 0 or times[i] <= t-1500:
            counts["no pair"] += 1
            continue
        s = times[i]
        cue, prev = a[s], a.get(s-600)
        if not (prev and prev.valid() and cue.valid()):
            counts["donor"] += 1
            continue
        nxt = b.get(t+600)
        if not (nxt and nxt.base and isfinite(nxt.z)):
            counts["followup"] += 1
            continue
        p, q, r = past
        prior = abs(now.z-max(0, 2*p.z-q.z))
        error = abs(nxt.z-max(0, 2*now.z-p.z))
        x = (now.z, now.z-p.z, p.z-q.z, q.z-r.z, p.strokes, q.strokes,
             p.flag, q.flag, cue.z, cue.z-prev.z, cue.strokes, prev.flag, (t-s-600)/10)
        counts["used"] += 1
        yield Trial(exp, tag, now.row, cue.row, int(cue.flag), prior, error, x)
    print("selection", tag, len(b), dict(counts))


def predict(rows, details):
    x = np.array([r.features for r in rows])
    ids = np.array([r.b for r in rows])
    exp = np.array([r.exp for r in rows])
    errors = np.array([r.error for r in rows])
    for i, r in enumerate(rows):
        pool = np.flatnonzero(exp != r.exp)
        assert len(pool) >= 100
        d = (((x[pool]-x[i])/SCALE)**2).sum(axis=1)
        peers = pool[np.lexsort((ids[pool], d))[:100]]
        bound = np.sort(errors[peers])[79]
        if details:
            print("trial", r.exp, r.tag, r.b, r.a, r.features[-1],
                  r.flag, r.prior, r.error, bound)
        yield r, bound


def score(rows, label):
    flags = np.array([r.flag for r, _ in rows])
    residual = np.array([r.error-w for r, w in rows])
    losses = [np.maximum(.8*(residual-k), -.2*(residual-k)) for k in (0, 5)]
    base, wide = losses
    change = wide-base
    actual = change @ flags
    shifts = []
    for tag in sorted({r.tag for r, _ in rows}):
        mask = np.array([r.tag == tag for r, _ in rows])
        f = flags[mask]
        assert len(f) > 1
        shifts.append(np.array([change[mask] @ np.roll(f, k) for k in range(1, len(f))]))
    left, right = shifts
    # All pairs of nonzero rotations, with ties to 1e-9 m in total loss.
    hits = np.searchsorted(np.sort(right), actual+1e-9-left, side="right").sum()
    n = len(rows)
    result = np.array([base.mean(), base.mean()+actual/n, wide.mean(),
                       base.mean()+(left.mean()+right.mean())/n])
    marked = residual[flags == 1]
    print(label, n, len(marked), sum(marked > 0), sum(marked > 5),
          sum(residual[flags == 0] > 0), *result.round(7),
          hits, len(left)*len(right), round(.2-np.mean(marked > 0), 7))
    return result, (left/n, right/n)


def calibration(forecasts):
    for e, pair in PAIRS.items():
        raw, scaled = [], []
        for tag in pair:
            seq = [(r, w) for r, w in forecasts if r.tag == tag]
            assert all(w > 0 for r, w in seq)
            n = len(seq)//2
            factor = sorted(r.error/w for r, w in seq[:n])[ceil(.8*n)-1]
            print("prefix", tag, n, round(factor, 6))
            raw.extend(seq[n+1:])
            scaled.extend((r, factor*w) for r, w in seq[n+1:])
        score(raw, "later"+str(e))
        score(scaled, "scaled"+str(e))


def main(path, details):
    tags = read(path)
    trials = [row for e, pair in PAIRS.items() for k in (0, 1)
              for row in select(e, pair[k], tags[pair[k]], tags[pair[1-k]])]
    print("distinct donors", len({r.a for r in trials}))
    forecasts = list(predict(trials, details))
    for guard in (False, True):
        scores = []
        rng = np.random.default_rng(318)
        shifted = np.zeros(100000)
        for e in PAIRS:
            rows = [(r, w) for r, w in forecasts if r.exp == e and (not guard or r.prior <= 5)]
            result, changes = score(rows, ("guard" if guard else "all")+str(e))
            scores.append(result)
            for choices in changes:
                shifted += rng.choice(choices, size=len(shifted))
        actual = sum(s[1]-s[0] for s in scores)
        print("joint rotations", guard, sum(shifted <= actual+1e-9), len(shifted))
        print("equal", guard, np.mean(scores, axis=0).round(7))
        print("drop", guard, [round(float(np.mean(np.delete(
            np.array(scores)[:, 0]-np.array(scores)[:, 1], i))), 7) for i in range(4)])
    calibration(forecasts)


if __name__ == "__main__":
    main(Path(sys.argv[1]), "--rows" in sys.argv)
