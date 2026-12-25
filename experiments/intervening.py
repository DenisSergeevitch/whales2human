"""T-800. A change in the other voice's rhythm, with or without B in between."""
import argparse
import csv
import hashlib
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from dataclasses import dataclass
from itertools import accumulate, product, takewhile
from pathlib import Path
from statistics import median

import numpy as np
from scipy.io import loadmat

# One sensor view per date. Values are W02 release flags in file seconds.
EARLY = {"14_106a": 30655, "14_114b": 23390, "14_119a": 33470,
         "15_061b": 26830, "15_078a": 35600}
LATER = {"15_085a": 34260, "15_090a": None}
S, MS, TICK = 10**9, 10**6, 10**8


def checked(root, name):
    for file in ("inputs.sha256", "pulse_turn_5s.sha256"):
        for row in Path(__file__).with_name(file).read_text().splitlines():
            sha, key = row.split()
            if key == name:
                with (root / name).open("rb") as stream:
                    if hashlib.file_digest(stream, "sha256").hexdigest() != sha:
                        raise ValueError(f"Unexpected version of {name}")
                return root / name
    raise ValueError(f"No digest for {name}")


@dataclass
class Call:
    row: int
    tag: str
    rec: str
    role: int
    wearer: int
    n: int
    gaps: list
    times: list
    ipi: list

    @property
    def start(self):
        return self.times[0]

    @property
    def shape(self):
        return np.array(self.gaps[:3]) / (self.times[3] - self.start)


def read_calls(root, views):
    dates = {v[3:6] for v in views}
    calls = defaultdict(list)
    with checked(root, "retagged/codas.csv").open(encoding="utf-8-sig", newline="") as stream:
        for i, r in enumerate(csv.DictReader(stream), 2):
            tag = r["Tag"][2:]
            if tag[:3] not in dates:
                continue
            role, who = int(r["Whale"]), int(r["IDN"])
            if float(r["Focal"]) != (role == 1) or (who > 0) != (role == 1):
                raise ValueError(f"Role conflict on line {i}")
            n = int(r["nClicks"])
            gaps = [round(S * float(r[f"ICI{j}"] or 0)) for j in range(1, min(n, 41))]
            # Never bridge a missing interval to reconstruct a later click.
            times = list(accumulate(takewhile(lambda x: x > 0, gaps),
                                    initial=round(S * float(r["TsTo"]))))
            ipi = [float(r[f"IPI{j}"] or 0) for j in range(1, 4)]
            calls[tag].append(Call(i, tag, r["REC"], role, who, n, gaps, times, ipi))
    for rows in calls.values():
        rows.sort(key=lambda c: (c.start, c.row))
    return calls


def disputed(calls, tag):
    """Offline credit veto only. Even a nonunique double credit suffices."""
    others = [r for t in calls if t[:3] == tag[:3] and t != tag
              for r in calls[t] if r.role == 1]
    return {b.row for b in calls[tag] if b.role == 1 and any(
        b.n == r.n and all(abs(x - y) < 2 * MS for x, y in zip(b.gaps, r.gaps))
        for r in others)}


def collision(c, rows, clicks, issue):
    for t in c.times[:4]:
        lo, hi = bisect_left(clicks, (t - 2 * MS,)), bisect_right(clicks, (t + 2 * MS, np.inf))
        if any(i != c.row for _, i in clicks[lo:hi]):
            return "shared"
    for q in rows:
        if q is c or abs(q.start - c.start) > S or len(q.times) < 4 or q.times[3] > issue:
            continue
        if max(abs(x - y) for x, y in zip(q.gaps[:3], c.gaps[:3])) <= 2 * MS:
            return "copy"
    return None


def separated(a, b, c):
    for q in (a, b, c):
        if min(q.ipi) < 1 or max(q.ipi) > 7 or max(q.ipi) - min(q.ipi) > .30 + 1e-9:
            return False
    x, y, z = (median(q.ipi) for q in (a, b, c))
    return abs(x - z) <= .10 + 1e-9 and min(abs(x - y), abs(z - y)) >= .10 - 1e-9

def openings(rows, veto, excluded):
    starts = Counter(r.start for r in rows)
    clicks = sorted((t, r.row) for r in rows for t in r.times)
    last = {}
    for c in rows:
        a, b = last.get((c.rec, c.role)), last.get((c.rec, 1))
        last[c.rec, c.role] = c
        if c.role == 1:
            continue
        if not a or c.start - a.start > 15 * S:
            excluded["no_A"] += 1
        elif not b or c.start - b.start > 30 * S:
            excluded["no_B"] += 1
        elif any(starts[q.start] != 1 for q in (a, b, c)):
            excluded["tie"] += 1
        elif any(len(q.times) < 4 for q in (a, b, c)):
            excluded["short"] += 1
        elif b.row in veto:
            excluded["double"] += 1
        else:
            first, second = sorted([a, b], key=lambda q: q.start)
            if first.times[3] + 200 * MS > second.start or second.times[3] + 200 * MS > c.start:
                excluded["overlap"] += 1
                continue
            tick = (c.times[3] + 20 * MS + TICK - 1) // TICK
            bad = next(filter(None, (collision(q, rows, clicks, tick * TICK)
                                     for q in (a, b, c))), None)
            if bad:
                excluded[bad] += 1
                continue
            recent = [q for q in rows if c.start - 30*S <= q.start < c.start]
            focal = sum(q.role == 1 for q in recent)
            yield a, b, c, tick, (focal, len(recent) - focal)


def sensors(root, view, flag):
    mat = loadmat(checked(root, f"S06/sw{view}prh10.mat"), squeeze_me=True,
                  variable_names=["fs", "p", "pitch", "head"])
    if mat["fs"] != 10:
        raise ValueError("Expected a 10 Hz record")
    x = np.column_stack([mat[k] for k in ("p", "pitch", "head")])
    return x[:10 * (flag - 30)] if flag else x


def movement(x, i, pre):
    def turn(j, k):
        p, h = x[j, 1:]
        q, g = x[k, 1:]
        dot = np.sin(p)*np.sin(q) + np.cos(p)*np.cos(q)*np.cos(h-g)
        return np.log1p(np.degrees(np.arccos(np.clip(dot, -1, 1))))

    history = [turn(i-10, i), turn(i-50, i), turn(pre-50, pre), turn(pre-100, pre-50),
               turn(pre, i), x[i, 0], x[i, 1], (x[i, 0] - x[i-50, 0]) / 5]
    return history, turn(i, i+50)


@dataclass
class Trial:
    tag: str
    a: Call
    b: Call
    c: Call
    tick: int
    order: int
    change: float
    context: list
    post: tuple
    prior: tuple
    thin: bool
    pulse: bool


def trials(root, calls, view, flag):
    tag = view[3:]
    rows, veto = calls[tag], disputed(calls, tag)
    x, excluded, kept = sensors(root, view, flag), Counter(), []
    next_free = 0
    for a, b, c, i, counts in openings(rows, veto, excluded):
        pre = (c.start - 1) // TICK
        back = pre - 50
        earlier = back - (i - pre)
        if earlier < 100 or i + 50 >= len(x) or not np.isfinite(x[earlier-100:i+51]).all():
            excluded["sensor"] += 1
            continue
        order = 1 if a.start < b.start else -1
        d = np.abs(a.shape - c.shape).sum() / 2
        context = [*counts, (c.start-a.start)/S, (c.start-b.start)/S,
                   *((q.times[3]-q.start)/S for q in (a, b, c)), *a.shape, *b.shape, *c.shape,
                   order, d, np.abs(b.shape - c.shape).sum() / 2]
        kept.append(Trial(tag, a, b, c, i, order, d, context, movement(x, i, pre),
                          movement(x, back, earlier), i > next_free, separated(a, b, c)))
        if i > next_free:
            next_free = i + 50

    n = sum(q.role != 1 for q in rows)
    if n != len(kept) + excluded.total():
        raise ValueError("Incomplete exclusion accounting")
    print(tag, "rows/declared clicks/reconstructed/REC/incoming/disputed B",
          len(rows), sum(q.n for q in rows), sum(len(q.times) for q in rows),
          len({q.rec for q in rows}), n, len(veto), "excluded", dict(excluded))
    print(tag, "kept/ABA/BAA/REC/unique rows/unique B/thin/pulse", len(kept),
          *[sum(t.order == o for t in kept) for o in (1, -1)], len({t.c.rec for t in kept}),
          len({q.row for t in kept for q in (t.a, t.b, t.c)}), len({t.b.row for t in kept}),
          sum(t.thin for t in kept), sum(t.pulse for t in kept))
    return kept

def ridge(x, y, train, weights):
    """Weighted training moments only. A feature constant in training gets zero slope."""
    mean = weights @ x[train]
    sd = np.sqrt(weights @ (x[train] - mean)**2)
    z = (x - mean) / np.where(sd > 1e-10, sd, np.inf)
    center = weights @ y[train]
    lhs = z[train].T * weights
    beta = np.linalg.solve(lhs @ z[train] + .1 * np.eye(x.shape[1]),
                           lhs @ (y[train] - center))
    return center + z @ beta, beta[-1]


def fit(rows, targets, mode="post", shift=None):
    tag = np.array([t.tag for t in rows])
    order = np.array([t.order for t in rows])
    d = np.array([t.change for t in rows])
    base = np.array([t.context + getattr(t, mode)[0] for t in rows])
    y = np.array([getattr(t, mode)[1] for t in rows])
    result = {}
    for day in targets:
        test = np.flatnonzero(tag == day)
        if not len(test):
            print(day, "no eligible trials")
            continue
        wearer = rows[test[0]].b.wearer
        train = np.array([i for i, t in enumerate(rows)
                          if t.tag != day and t.tag in EARLY_TAGS and t.b.wearer != wearer])
        sizes = Counter(tag[train])
        w = np.array([1 / (len(sizes) * sizes[tag[i]]) for i in train])
        cue = order * ((d if shift is None else d[shift]) - w @ d[train])
        history, _ = ridge(base, y, train, w)
        full, slope = ridge(np.column_stack([base, cue]), y, train, w)
        errors = np.column_stack([history[test] - y[test], full[test] - y[test]])
        result[day] = test, y[test], errors, slope, len(train)
    return result


def losses(results):
    return np.array([(error**2).mean(axis=0) for _, _, error, _, _ in results.values()])


def gain(error):
    base, full = error.mean(axis=0)
    return 100 * (base - full) / base


def summary(name, rows, targets, mode="post", details=False):
    results = fit(rows, targets, mode)
    for tag, (indices, y, error, slope, n) in results.items():
        a, b = (error**2).mean(axis=0)
        aba = sum(rows[i].order == 1 for i in indices)
        better = (abs(error[:, 1]) < abs(error[:, 0])).sum()
        print(f"{name} {tag} train={n} ABA/BAA={aba}/{len(y)-aba} "
              f"MSE={a:.7f}/{b:.7f} gain={100*(a-b)/a:+.3f}% "
              f"beta={slope:+.6f} improved={better}/{len(y)}")
        if details:
            for i, actual, e in zip(indices, y, error):
                t = rows[i]
                print("trial", tag, t.c.rec, t.a.row, t.b.row, t.c.row, t.c.role,
                      "ABA" if t.order == 1 else "BAA", t.tick, int(t.pulse), int(t.thin),
                      *(f"{x:.10f}" for x in [t.change, np.expm1(actual),
                                              actual, *(actual+e), *e**2]))
    mse = losses(results)
    diff = mse[:, 0] - mse[:, 1]
    flips = [np.dot(diff, signs) for signs in product((-1, 1), repeat=len(diff))]
    extreme = sum(abs(s) >= abs(diff.sum()) - 1e-12 for s in flips)
    drop = [gain(np.delete(mse, i, axis=0)) for i in range(len(mse))] if len(mse) > 1 else [np.nan]
    print(f"{name} date MSE={mse[:,0].mean():.7f}/{mse[:,1].mean():.7f} "
          f"gain={gain(mse):+.3f}% delete=[{min(drop):+.3f},{max(drop):+.3f}]% "
          f"two-sided flips={extreme}/{len(flips)}")
    return gain(mse)


def input_checks(rows, targets, calls):
    # Post hoc. Preserve the frozen forecasts and refit each subset separately.
    def intact(t):
        return all(min(q.gaps[:3]) > 2 * MS for q in (t.a, t.b, t.c))

    def complete(t):
        return all(q.n == len(q.times) for q in (t.a, t.b, t.c))

    def adjacent(t):
        start = min(t.a.start, t.b.start)
        return sum(start <= q.start <= t.c.start for q in calls[t.tag]) == 3

    selected = [t for t in rows if t.tag in targets]
    print("within-row <=2ms / incomplete series, endpoint lines",
          [t.c.row for t in selected if not intact(t)],
          [t.c.row for t in selected if not complete(t)])
    summary("spacing", [t for t in rows if intact(t)], targets)
    summary("complete", [t for t in rows if intact(t) and complete(t)], targets)
    summary("adjacent", [t for t in rows if adjacent(t)], targets)


def rotations(rows, targets, observed):
    groups = defaultdict(list)
    for i, t in enumerate(rows):
        groups[t.tag, t.c.rec, t.c.role, t.order].append(i)
    blocks = [np.array(g) for g in groups.values() if len(g) > 1]
    movable = Counter(rows[i].tag for block in blocks for i in block)
    rng = np.random.default_rng(831)
    scores = []
    for _ in range(999):
        shift = np.arange(len(rows))
        for block in blocks:
            shift[block] = np.roll(block, rng.integers(len(block)))
        scores.append(gain(losses(fit(rows, targets, shift=shift))))
    print("movable", dict(movable), "shift 5/50/95 %", np.round(np.percentile(scores, [5, 50, 95]), 4),
          ">= observed", sum(s >= observed - 1e-10 for s in scores), "/999")


EARLY_TAGS = [v[3:] for v in EARLY]


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("root", type=Path)
    ap.add_argument("--panel", choices=["early", "later"], required=True)
    ap.add_argument("--details", action="store_true")
    args = ap.parse_args()
    views = EARLY if args.panel == "early" else EARLY | LATER
    targets = EARLY_TAGS if args.panel == "early" else [v[3:] for v in LATER]
    calls = read_calls(args.root, views)
    rows = [r for v, flag in views.items() for r in trials(args.root, calls, v, flag)]
    if args.details:
        print("trial tag REC prior_A B current_A role order tick pulse thin D degrees "
              "log1p_actual baseline full baseline_sqerr full_sqerr")
    observed = summary("post", rows, targets, details=args.details)
    summary("back", rows, targets, "prior")
    for flag in ("thin", "pulse"):
        summary(flag, [t for t in rows if getattr(t, flag)], targets)
    rotations(rows, targets, observed)
    input_checks(rows, targets, calls)


if __name__ == "__main__":
    main()
