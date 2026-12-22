"""T-1028. Score marked returns at fixed whole-second counts. See plan.md."""
import argparse
import csv
import hashlib
from bisect import bisect_left
from collections import Counter, defaultdict
from dataclasses import dataclass
from itertools import accumulate, combinations, groupby
from pathlib import Path

import numpy as np

SHA = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
DEV = "sw106a sw114b sw119b sw061b sw078a sw085a sw090b".split()
LATER = "sw091b sw097a sw100b sw115b sw133b sw134a sw103a".split()
S = 10**9
TOL = S // 500
LN2 = np.log(2.0)


@dataclass
class Mark:
    line: int
    tag: str
    b: bool
    time: int
    gaps: tuple
    duration: int


def ns(x):
    return round(float(x) * S)


def read(path, tags):
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA:
        raise ValueError("Expected the pinned S19A CSV")
    records, by_count, by_tag = defaultdict(list), defaultdict(list), defaultdict(list)
    bad, disputed, close = set(), set(), set()
    with path.open(newline="", encoding="utf-8") as file:
        for i, row in enumerate(csv.DictReader(file), 2):
            tag = row["Tag"]
            if tag[:5] not in {t[:5] for t in tags}:
                continue
            n = int(row["nClicks"])
            gaps = tuple(ns(row.get(f"ICI{j}") or 0) for j in range(1, n))
            m = Mark(i, tag, row["Whale"] == "1", ns(row["TsTo"]), gaps, ns(row["Duration"]))
            if m.b:
                by_count[tag[:5], n].append(m)
            by_tag[tag].append(m)
            if tag in tags:
                records[tag, row["REC"]].append(m)
            if min(gaps) <= 0 or not row["Focal"]:
                bad.add(i)

    # All tag views, including those with no forecasts. Screen only, never features.
    for peers in by_count.values():
        for m, r in combinations(peers, 2):
            if m.tag != r.tag and all(abs(x-y) <= TOL for x, y in zip(m.gaps, r.gaps)):
                disputed.update((m.line, r.line))
    for tag in tags:
        starts = sorted((m.time, m.line) for m in by_tag[tag])
        for m in by_tag[tag]:
            # Conservatively mask the full duration of incomplete click trains.
            spans = ([(m.time, m.time + m.duration)] if m.line in bad else
                     [(t, t) for t in accumulate(m.gaps, initial=m.time)])
            for lo, hi in spans:
                j = bisect_left(starts, (lo - TOL,))
                while j < len(starts) and starts[j][0] <= hi + TOL:
                    if starts[j][1] != m.line:
                        close.add(starts[j][1])
                    j += 1
    selected = {m.line for marks in records.values() for m in marks}
    print("screen", len(records), "records", len(selected), "marks",
          sum(len(v) for v in by_tag.values()) - len(selected), "other views' marks",
          len(bad & selected), "incomplete", len(disputed & selected), "disputed",
          len(close & selected), "close (overlap possible)")
    return records, bad | disputed | close


@dataclass
class Trial:
    tag: str
    rec: str
    lines: tuple
    k: int
    half: float
    y: int
    history: tuple


def trials(path, tags):
    records, reject = read(path, tags)
    anchors, ticks = Counter(), Counter()
    result = []
    for (tag, rec), marks in sorted(records.items()):
        marks.sort(key=lambda m: (m.time, m.line))
        focal = [m for m in marks if m.b]
        others = [m for m in marks if not m.b]
        for j, b in enumerate(focal):
            if not j or b.time - focal[j-1].time > 10*S:
                anchors["no_recent_B"] += 1
                continue
            if j+1 == len(focal) or focal[j+1].time - b.time > 10*S:
                anchors["no_return_in_10"] += 1
                continue
            p, _, nxt = focal[j-1:j+2]
            if reject.intersection((p.line, b.line, nxt.line)):
                anchors["screen"] += 1
                continue
            if nxt.time < b.time + S + S//5:
                anchors["already_returned"] += 1
                continue
            anchors["eligible"] += 1
            for k in range(1, 8):
                end = b.time + k*S
                t = end + S//5
                if nxt.time < t:
                    break
                cues = [a for a in others if end-S <= a.time < end]
                if len(cues) != 1:
                    ticks["multiple" if cues else "none"] += 1
                    continue
                a = cues[0]
                if a.line in reject:
                    ticks["screen"] += 1
                    continue
                ticks["scored"] += 1
                clicks = [u for u in accumulate(b.gaps, initial=b.time) if u < t]
                history = (*(int(k == h) for h in range(1, 8)),
                           (b.time-p.time)/S,
                           sum(b.time-10*S <= m.time < b.time for m in focal),
                           len(clicks), (t-clicks[-1])/S,
                           sum(end-6*S <= m.time < end-S for m in others),
                           sum(end <= m.time < t for m in others))
                result.append(Trial(tag, rec, (p.line, b.line, a.line, nxt.line), k,
                                    .5 if a.time >= end-S//2 else -.5,
                                    int(nxt.time < t+S), history))
    print("B", sum(anchors.values()), dict(anchors), "ticks", sum(ticks.values()), dict(ticks))
    return result


def data(rows):
    return np.array([r.history for r in rows], float), np.array([r.y for r in rows])


def expit(z):
    return np.exp(-np.logaddexp(0., -z))


def forecast(train, test, own=False):
    x, y = data(train)
    u, _ = data(test)
    if own:
        x, u = x[:, :-2], u[:, :-2]
    mu, sd = x.mean(axis=0), x.std(axis=0)
    sd[sd == 0] = 1
    x = np.column_stack((np.ones(len(x)), (x-mu)/sd))
    w = np.zeros(x.shape[1])
    ridge = np.diag([0.] + [10.] * (len(w)-1))
    for _ in range(60):
        prob = expit(x @ w)
        gradient = x.T @ (prob-y) + ridge @ w
        if max(abs(gradient)) < 1e-8:
            return w[0] + ((u-mu)/sd) @ w[1:]
        w -= np.linalg.solve((x.T * (prob*(1-prob))) @ x + ridge, gradient)
    raise ArithmeticError("Ridge fit did not converge")


def predict(train, rows, own=False):
    z = np.zeros(len(rows))
    dates = np.array([r.tag for r in rows])
    for tag in sorted(set(dates)):
        z[dates == tag] = forecast([r for r in train if r.tag != tag],
                                    [r for r in rows if r.tag == tag], own)
    return z


def loss(z, y):
    return np.logaddexp(0., (1-2*y)*z) / LN2


def weights(rows):
    counts = Counter(r.tag for r in rows)
    return np.array([1/(len(counts)*counts[r.tag]) for r in rows])


def check_controls(rows, z, y, h, gain):
    w = weights(rows)
    base = loss(z, y)

    def slope(a):
        return w @ (h * (y - expit(z + a*h))) / LN2

    # Concavity gives a global upper bound for adding any nonnegative multiple of h.
    lo, hi = 0., 1.
    while slope(hi) > 0 and hi < 1024:
        hi *= 2
    if slope(hi) > 0:
        raise ArithmeticError("No finite maximum found")
    for _ in range(60):
        mid = (lo + hi) / 2
        if slope(mid) > 0:
            lo = mid
        else:
            hi = mid
    print("reverse gain %.8f slope(0) %.8f best weight %.8f max gain %.8f" %
          (w @ (base-loss(z-LN2*h, y)), slope(0), lo, w @ (base-loss(z+lo*h, y))))
    groups = [len(list(g)) for _, g in groupby(rows, key=lambda r: (r.tag, r.rec))]
    rng = np.random.default_rng(1028)
    rotations = []
    for _ in range(999):
        j, control = 0, np.empty_like(h)
        for size in groups:
            control[j:j+size] = np.roll(h[j:j+size], rng.integers(size))
            j += size
        rotations.append(w @ (base - loss(z+LN2*control, y)))
    print("strict wins", sum(gain > r+1e-12 for r in rotations), "/999, rotation mean, p95",
          np.mean(rotations), np.quantile(rotations, .95))


def report(train, rows, tags, details):
    _, y = data(rows)
    z, own = predict(train, rows), predict(train, rows, own=True)
    h = np.array([r.half for r in rows])
    new = z + LN2*h
    d = loss(z, y)-loss(new, y)
    print("date rec anchors early/y late/y own context update gain deletion_refit_gain")
    gains, both = [], 0
    for tag in tags:
        mask = np.array([r.tag == tag for r in rows])
        if not mask.any():
            print(tag, "no opportunities")
            continue
        early, late = mask & (h < 0), mask & (h > 0)
        both += int(early.any() and late.any())
        gains.append(d[mask].mean())
        kept = [r for r in rows if r.tag != tag]
        refit = predict([r for r in train if r.tag != tag], kept)
        deleted = weights(kept) @ (loss(refit, y[~mask])-loss(refit+LN2*h[~mask], y[~mask]))
        print(tag, len({r.rec for r in rows if r.tag == tag}),
              len({r.lines[1] for r in rows if r.tag == tag}),
              f"{early.sum()}/{y[early].sum()}", f"{late.sum()}/{y[late].sum()}",
              *(f"{loss(p,y)[mask].mean():.6f}" for p in (own, z, new)),
              f"{gains[-1]:+.6f}", f"{deleted:+.6f}")
    w = weights(rows)
    print(len(rows), "ticks", y.sum(), "starts", both, "dates with both halves",
          sum(g > 0 for g in gains), "/", len(gains), "date wins")
    print("loss own context update, gain", *(f"{w @ loss(p,y):.8f}" for p in (own, z, new)),
          f"{w @ d:+.8f}")
    guard = [r for r in rows if r.k >= 2 and r.history[-1] == 0]
    idx = [r.k >= 2 and r.history[-1] == 0 for r in rows]
    print("guard", len(guard), y[idx].sum(), len({r.tag for r in guard}), "dates",
          weights(guard) @ d[idx] if guard else "no data")
    samples = np.random.default_rng(1029).choice(gains, (20000, len(gains)))
    print("date bootstrap 2.5/97.5%", np.quantile(samples.mean(axis=1), [.025, .975]))
    check_controls(rows, z, y, h, w @ d)
    if details:
        print("trial tag rec previous anchor cue return k late y guard pB pContext pNew gain_bits")
        for i, r in enumerate(rows):
            print("trial", r.tag, r.rec, *r.lines, r.k, int(h[i] > 0), y[i], int(idx[i]),
                  *(f"{expit(p[i]):.12f}" for p in (own, z, new)), f"{d[i]:+.12f}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path)
    parser.add_argument("--dev", action="store_true")
    parser.add_argument("--details", action="store_true")
    args = parser.parse_args()
    dev = trials(args.csv, DEV)
    if args.dev:
        report(dev, dev, DEV, args.details)
    else:
        report(dev, trials(args.csv, LATER), LATER, args.details)
