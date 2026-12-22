"""T-1285: held-out stroke forecasts, then retrospective within-run matching."""
import argparse
from collections import Counter
from dataclasses import dataclass
from hashlib import sha256
from itertools import groupby, pairwise, product
from pathlib import Path

import numpy as np
import rdata

HASH = "aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8"
PAIRS = {1: ("241a", "241b"), 3: ("244a", "245a"),
         8: ("255b", "255c"), 9: ("259a", "259b")}
M = 60000  # milliseconds
K = 40


def cue_start(t, phase):
    latest = t - 2*M
    return latest - (latest - phase) % M


@dataclass(frozen=True)
class Minute:
    pos: int
    z: float
    n: float
    buzz: float
    use: bool


@dataclass(frozen=True)
class History:
    a: int
    cue: int
    pre: int
    last: int
    own: tuple
    other: tuple


def load(path):
    if sha256(path.read_bytes()).hexdigest() != HASH:
        raise ValueError("Expected S160W at 0a36e4c7")
    raw = rdata.read_rda(path)
    data = {tag: {} for pair in PAIRS.values() for tag in pair}
    rows = raw["mtab"][["ind", "datetime", "depth_first", "fluken", "BUZZ_pres"]]
    for i, (row, use) in enumerate(zip(rows.itertuples(), raw["fitBool_baseline"], strict=True), 1):
        tag = row.ind.removeprefix("sw19_")
        if tag not in data:
            continue
        t = round(row.datetime * 1000)
        prev = next(reversed(data[tag]), None)
        if t != row.datetime * 1000 or (prev is not None and (
                t != prev + M or i != data[tag][prev].pos + 1)):
            raise ValueError(f"Check clock at {i}")
        z, n, buzz = row.depth_first, row.fluken, row.BUZZ_pres
        if use and not (np.isfinite(z) and np.isfinite(n) and n == int(n) and buzz in (0, 1)):
            raise ValueError(f"Incomplete baseline at {i}")
        data[tag][t] = Minute(i, z, n, buzz, use)
    return data


def features(rows, depth):
    steps = tuple((y.z-x.z)/60 for x, y in pairwise(rows))
    return (depth/200, *steps)


def history(a, b, t, phase):
    s = cue_start(t, phase)
    past = [b.get(t-j*M) for j in range(5, 0, -1)]
    donor = [a.get(s-j*M) for j in (2, 1, 0)]
    target = b[t]
    if not all(x and x.use for x in past) or not np.isfinite(target.z):
        return "B gap"
    if min(x.z for x in past + [target]) < 100:
        return "shallow"
    if not all(x and x.use for x in donor):
        return "A gap"
    cue = donor[-1]
    own = (*features(past[-3:] + [target], target.z),
           *(x.n/5 for x in past[-3:]), *(x.buzz for x in past[-3:]))
    other = (*features(donor, cue.z), *(x.n/5 for x in donor),
             *(x.buzz for x in donor[:-1]), abs(target.z-cue.z)/200)
    return History(cue.pos, int(cue.buzz), int(past[0].n), int(past[-1].n), own, other)


@dataclass(frozen=True)
class Trial:
    tag: str
    b: int
    h: History
    y: int


def trials(data, offset):
    groups = {}
    counts = Counter()
    for g, pair in PAIRS.items():
        groups[g] = []
        for caller, tag in (pair, pair[::-1]):
            a = {t+offset: v for t, v in data[caller].items()}
            b = data[tag]
            phase = min(a) % M
            for t, row in b.items():
                h = history(a, b, t, phase)
                if isinstance(h, str):
                    counts[h] += 1
                elif not row.use:
                    counts[f"lost{h.cue}"] += 1
                else:
                    counts[f"kept{h.cue}"] += 1
                    groups[g].append(Trial(tag, row.pos, h, int(row.n)))
    print("offset_ms", offset, dict(counts))
    return groups


def predict(x, y, test):
    # Integer sums keep forecast gap ties exact. Train sorted by mtab position.
    if len(x) < K:
        raise ValueError("Too few training minutes")
    sums = []
    for row in test:
        dist = np.sum((x-row)**2, axis=1)
        sums.append(y[np.argsort(dist, kind="stable")[:K]].sum())
    return np.array(sums)


def forecasts(groups, g):
    train = sorted((r for k in groups if k != g for r in groups[k]), key=lambda r: r.b)
    held = groups[g]
    y = np.array([r.y for r in train])

    def matrix(rows):
        return np.array([r.h.own + r.h.other for r in rows])

    x, test = matrix(train), matrix(held)
    d = len(train[0].h.own)
    return predict(x, y, test), predict(x[:, :d], y, test[:, :d])


def match(p, flags):
    edges = []
    for i in range(len(p)):
        for j in range(i+6, min(len(p), i+16)):
            gap = abs(p[i]-p[j])
            if flags[i] != flags[j] and gap <= K:
                edges.append((gap, j-i, i))
    used = set()
    for _, lag, i in sorted(edges):
        j = i+lag
        if i not in used and j not in used:
            used.update((i, j))
            yield (i, j) if flags[i] else (j, i)


def score(rows):
    y, joint, own, pre, last = np.transpose(rows)
    e = y-joint
    return np.array([(e**2).mean(), ((e-1)**2).mean(), ((y-own)**2).mean(),
                     e.mean(), pre.mean(), last.mean(), y.mean()])


def contrasts(held, joint, own, shift=False, details=False):
    # One tag occupies consecutive mtab positions. A missing minute breaks a run.
    def key(i):
        return held[i].tag, held[i].b-i

    for (tag, _), indices in groupby(range(len(held)), key):
        run = list(indices)
        flags = [held[i].h.cue for i in run]
        if shift:
            flags = np.roll(flags, len(run)//3)
        for u, v in match([joint[i] for i in run], flags):
            i, j = run[u], run[v]
            m, z = held[i], held[j]
            row = (m.y-z.y, (joint[i]-joint[j])/K, (own[i]-own[j])/K,
                   m.h.pre-z.h.pre, m.h.last-z.h.last)
            if details:
                print("match", tag, m.b, m.h.a, z.b, z.h.a, *row)
            yield row


def evaluate(groups, label, shift=False, details=False):
    scores, sizes, ranks = [], [], []
    print(label, "group trials marks matches W/T/L joint +1 own residual pre last target")
    for g, held in groups.items():
        joint, own = forecasts(groups, g)
        rows = list(contrasts(held, joint, own, shift, details))
        if not rows:
            raise ValueError(f"No contrasts in {label} group {g}")
        scores.append(score(rows))
        wtl = Counter(int(np.sign(row[0])) for row in rows)
        sizes.append(len(rows))
        ranks.append((wtl[1]+wtl[0]/2)/len(rows))
        print(g, len(held), sum(x.h.cue for x in held), len(rows),
              *(wtl[k] for k in (1, 0, -1)), scores[-1].round(6))
    means = np.mean(scores, axis=0)
    gains = np.subtract(*np.array(scores).T[:2])
    tail = sum(np.dot(gains, s) >= gains.sum()-1e-10
               for s in product([-1, 1], repeat=len(groups)))
    print(label, "equal", means.round(6), "sign tail", tail, "/", 2**len(groups),
          "best nonnegative gain", f"{max(0, means[3])**2:.9g}")
    if label == "primary":
        wins = sum(gains > 0)
        if min(sizes) < 10:
            verdict = "INCONCLUSIVE"
        elif wins < 3 or means[1] > 0.99*means[0] or means[0] == 0:
            verdict = "RETIRE"
        else:
            verdict = "CHECK GUARDS"
        print(f"{verdict}: min matches {min(sizes)}/10 required, wins {wins}/3 required, "
              f"required saving {means[0]*0.01:.6f}, observed {gains.mean():.6f}, "
              f"equal-group rank {np.mean(ranks):.2%}")
    return means


def main(path, details):
    data = load(path)
    groups = trials(data, 0)
    if details:
        print("match tag marked_B marked_A zero_B zero_A target joint own pre last")
    evaluate(groups, "primary", details=details)
    evaluate(groups, "rotate", shift=True)
    for g in groups:
        evaluate({k: v for k, v in groups.items() if k != g}, f"omit{g}")
    for delta in (-15000, 15000):
        shifted = trials(data, delta)
        new = {r.b: r.h for rows in shifted.values() for r in rows}
        old = {r.b: r.h for rows in groups.values() for r in rows}
        common = new.keys() & old.keys()
        print("lost/added/changed A row/changed mark", len(old)-len(common),
              len(new)-len(common), sum(old[b].a != new[b].a for b in common),
              sum(old[b].cue != new[b].cue for b in common))
        evaluate(shifted, f"clock{delta}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", type=Path)
    parser.add_argument("--details", action="store_true")
    args = parser.parse_args()
    main(args.file, args.details)
