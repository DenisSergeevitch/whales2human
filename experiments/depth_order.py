"""T01. Test gap order against the sorted opening and the wearer's own motion."""
import argparse
import csv
import hashlib
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal
from itertools import accumulate, product
from pathlib import Path

import numpy as np
from scipy.io import loadmat

# One view per date. Suspected release seconds from W02 as in #336.
DATES = {"106a": ("2014-04-16", 30655), "114b": ("2014-04-24", 23390),
         "119a": ("2014-04-29", 33470), "061b": ("2015-03-02", 26830),
         "078a": ("2015-03-19", 35600), "085a": ("2015-03-26", 34260),
         "090a": ("2015-03-31", None), "103a": ("2016-04-12", None)}
TEST = "103a"
S01 = "S01/sperm-whale-dialogues.csv"
S19 = "retagged/dswp-2014-2016-retagged-maor-2025.csv"
MS = 1_000_000  # nanoseconds
TICK = 100 * MS
STAGES = "wearer prefix competing copy agreement history followup spacing kept".split()


def checked(root, name):
    manifest = Path(__file__).with_name("inputs.sha256").read_text().splitlines()
    hashes = {name: h for h, name in map(str.split, manifest)}
    with (root / name).open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != hashes[name]:
            raise ValueError(f"Wrong source version: {name}")
    return root / name


@dataclass(frozen=True)
class Call:
    row: int
    start: int
    gaps: tuple
    role: int

    @property
    def issue(self):
        return -(-self.start // TICK) + 15


def annotations(path, days):
    def ns(x):
        return round(Decimal(x) * 1_000_000_000)

    records = defaultdict(list)
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for i, r in enumerate(csv.DictReader(stream), 2):
            tag = r["REC"][2:6]
            if tag[:3] not in days:
                continue
            role = int(r["Whale"])
            if "Focal" in r and tag in DATES:
                if (r["Focal"], r["IDN"] == "0") != (("1.0", False) if role == 1 else ("0.0", True)):
                    raise ValueError(f"Role disagreement at S19A row {i}")
            gaps = tuple(ns(r[f"ICI{k}"]) for k in range(1, int(r["nClicks"]))
                         if f"ICI{k}" in r)
            records[tag].append(Call(i, ns(r["TsTo"]), gaps, role))
    return records


def marks(calls):
    return sorted((t, c.row) for c in calls for t in accumulate(c.gaps, initial=c.start))


def busy(index, c, row):
    a = bisect_left(index, (c.start - TICK,))
    b = bisect_right(index, (c.issue * TICK, float("inf")))
    return any(i != row for _, i in index[a:b])


def similar(c, a, tol):
    return len(a.gaps) >= 4 and all(abs(x-y) <= tol for x, y in zip(c.gaps[:4], a.gaps))


def problem(c, calls, index, old, old_index):
    if c.role == 1:
        return "wearer"
    g = c.gaps[:4]
    if len(g) < 4 or min(g) < 20*MS or max(g) > 600*MS or sum(g) > 15*TICK:
        return "prefix"
    if busy(index, c, c.row):
        return "competing"
    if any(0 < c.start-a.start <= 10*TICK and similar(c, a, 2*MS)
           and a.start + sum(a.gaps[:4]) <= c.issue*TICK for a in calls):
        return "copy"
    if old is not None:
        match = [a for a in old if abs(a.start-c.start) <= MS and similar(c, a, MS)]
        if len(match) != 1 or match[0].role != c.role or busy(old_index, c, match[0].row):
            return "agreement"
    return None


def observation(trace, calls, c, tick):
    # Time in command-line output is indexed in 100 ms ticks from file start.
    def state(k):
        return np.median(trace[k-9:k+1], axis=0)

    d, p = state(tick)
    d5, p5 = state(tick-50)
    past = [a for a in calls if a.row != c.row and (tick-150)*TICK < a.start <= tick*TICK]
    own = sum(a.role == 1 for a in past)
    x = (d, d-state(tick-10)[0], d-d5, d-state(tick-100)[0], p, p-p5, own, len(past)-own)
    return x, state(tick+50)[0]-d


@dataclass
class Event:
    tag: str
    call: Call
    unique: bool
    now: tuple
    before: tuple


def select(root, transfer):
    tags = [t for t in DATES if transfer or t != TEST]
    records = annotations(checked(root, S19), {t[:3] for t in tags})
    original = annotations(checked(root, S01), {t[:3] for t in tags if t != TEST})
    events = []
    print("date tag starts available_marks", *STAGES)
    for tag in tags:
        date, release = DATES[tag]
        path = checked(root, f"S06/sw{date[2:4]}_{tag}prh10.mat")
        mat = loadmat(path, variable_names=["fs", "p", "pitch"], squeeze_me=True)
        if mat["fs"] != 10 or mat["p"].ndim != 1 or mat["pitch"].shape != mat["p"].shape:
            raise ValueError(f"Unexpected sensor layout: {tag}")
        trace = np.column_stack((mat["p"], np.degrees(mat["pitch"])))[:-600]
        if release:
            trace = trace[:(release-30)*10]
        calls = records[tag]
        old = None if tag == TEST else original[tag]
        index, old_index = marks(calls), marks(old or [])
        other = [a for t in records if t[:3] == tag[:3] and t != tag for a in records[t]]
        counts = Counter()
        last = -60
        for c in sorted(calls, key=lambda a: (a.issue, a.row)):
            t = c.issue
            reason = problem(c, calls, index, old, old_index)
            if reason:
                counts[reason] += 1
            elif t < 300 or t >= len(trace) or not np.isfinite(trace[t-300:t+1]).all():
                counts["history"] += 1
            elif t+50 >= len(trace) or not np.isfinite(trace[t+1:t+51]).all():
                counts["followup"] += 1
            elif t-last < 60:
                counts["spacing"] += 1
            else:
                last = t
                counts["kept"] += 1
                unique = not any(similar(c, a, 2*MS) for a in other)
                # The placebo ends at ceil(onset * 10) - 1, just before onset.
                events.append(Event(tag, c, unique, observation(trace, calls, c, t),
                                    observation(trace, calls, c, t-66)))
        print(date, tag, len(calls), len(index), *(counts[k] for k in STAGES))
    return events


def ridge(x, y, test):
    center, sd = x.mean(axis=0), x.std(axis=0)
    sd[sd == 0] = 1
    z = (x-center)/sd
    b = np.linalg.solve(z.T @ z + 10*np.eye(x.shape[1]), z.T @ (y-y.mean()))
    return y.mean() + ((test-center)/sd) @ b, b[-1]


def group(tags):
    return np.where(tags == "085a", "078a", tags)


def forecast(x, y, tags):
    out = np.empty_like(y)
    groups = group(tags)
    for k in np.unique(groups):
        test = groups == k
        train = (groups != k) & (tags != TEST)
        out[test], _ = ridge(x[train], y[train], x[test])
    train = tags != TEST
    return out, ridge(x[train], y[train], x[:0])[1]


def weights(tags):
    _, i, counts = np.unique(tags, return_inverse=True, return_counts=True)
    return 1/(counts[i]*len(counts))


def summary(label, tags, y, repeat, history, order):
    if not len(tags):
        print(label, "no cases")
        return
    w = weights(tags)
    p, h, a = [w @ (y-f)**2 for f in (repeat, history, order)]
    delta = order-history
    norm = w @ delta**2
    scale = max(0., w @ ((y-history)*delta)/norm) if norm else 0.
    gain = (y-history)**2 - (y-order)**2
    print(f"{label:16} {len(y):4d} {p:.8f} {h:.8f} {a:.8f} {100*(1-a/h):+.4f} "
          f"{sum(gain > 0)}/{sum(gain < 0)} {scale:.5f} {100*scale**2*norm/h:.4f}")


def contrast(g):
    return (g[:, 0]+g[:, 1]-g[:, 2]-g[:, 3])/g.sum(axis=1)


def challenge(events, tags, x, y, history, order, gaps):
    """Only development data enter the refits and the two null comparisons."""
    groups = group(tags)
    q = contrast(gaps)
    w = weights(tags)
    saving = w*((y-history)**2-(y-order)**2)
    units = [saving[groups == g].sum() for g in np.unique(groups)]
    flips = [np.dot(s, units) for s in product((-1, 1), repeat=len(units))]
    print("wearer group, n, q SD", [(str(k), int(sum(groups == k)), round(float(q[groups == k].std()), 5))
                                    for k in np.unique(groups)])
    print("sign tail", sum(f >= sum(units)-1e-12 for f in flips), "/", len(flips))
    for k in np.unique(tags):
        keep = tags != k
        h, _ = forecast(x[keep], y[keep], tags[keep])
        a, _ = forecast(np.column_stack([x, q])[keep], y[keep], tags[keep])
        summary("omit "+k, tags[keep], y[keep], x[keep, 2], h, a)

    rng = np.random.default_rng(20261222)
    blocks = defaultdict(list)
    for i, e in enumerate(events):
        blocks[e.tag, e.call.issue//3000].append(i)
    movable = [b for b in blocks.values() if len(b) > 1]
    ranks = np.argsort(np.argsort(gaps, axis=1, kind="stable"), axis=1)
    sorted_gaps = np.sort(gaps, axis=1)
    null = []
    for _ in range(999):
        src = np.arange(len(events))
        for b in movable:
            src[b] = np.roll(b, rng.integers(len(b)))
        rotated = contrast(np.take_along_axis(sorted_gaps, ranks[src], axis=1))
        pred, _ = forecast(np.column_stack([x, rotated]), y, tags)
        null.append(w @ ((y-history)**2-(y-pred)**2))
    hits = sum(v >= saving.sum()-1e-12 for v in null)
    print("rows in non-singleton blocks", sum(map(len, movable)), "rotation tail",
          hits, "/ 999 plus-one", (hits+1)/1000, "null mean gain %", 100*np.mean(null)/(w @ (y-history)**2))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path, help="directory with the pinned S01, S06 and retagged inputs")
    parser.add_argument("--transfer", action="store_true", help="also evaluate 12 April 2016")
    parser.add_argument("--events", action="store_true", help="print all individual forecasts")
    args = parser.parse_args()
    events = select(args.root, args.transfer)
    tags = np.array([e.tag for e in events])
    gaps = np.array([e.call.gaps[:4] for e in events])
    q = contrast(gaps)
    dev = tags != TEST
    print("panel n repeat_MSE history_MSE order_MSE gain_% helped/hurt oracle_scale oracle_gain_%")
    for when in ("now", "before"):
        inputs, target = zip(*(getattr(e, when) for e in events))
        x = np.column_stack([inputs, np.sort(gaps, axis=1)/1e9])
        y = np.array(target)
        history, _ = forecast(x, y, tags)
        order, beta = forecast(np.column_stack([x, q]), y, tags)
        print(when, "full training coefficient (m per SD)", f"{beta:.8f}")
        panels = [("development", dev)]
        if args.transfer:
            panels.append(("transfer", ~dev))
        for name, mask in panels:
            def report(label, rows):
                summary(label, tags[rows], y[rows], x[rows, 2], history[rows], order[rows])

            report(name, mask)
            if when == "now":
                print(name, "q SD", f"{q[mask].std():.5f}")
                for k in DATES:
                    if any(mask & (tags == k)):
                        report(k, mask & (tags == k))
                report("settled", mask & (x[:, 2] <= .5) & (x[:, 4] >= -5))
                report("no lookalike", mask & np.array([e.unique for e in events]))
        if when == "now":
            challenge([e for e in events if e.tag != TEST], tags[dev], x[dev], y[dev],
                      history[dev], order[dev], gaps[dev])
            if args.events:
                print("tag,S19A_row,tick,q,observed,repeat,history,order,history_SE,order_SE,result")
                for i, e in enumerate(events):
                    h, a = (y[i]-history[i])**2, (y[i]-order[i])**2
                    result = "help" if h > a else "hurt" if h < a else "tie"
                    values = (q[i], y[i], x[i, 2], history[i], order[i], h, a)
                    print(e.tag, e.call.row, e.call.issue, *(f"{v:.10f}" for v in values), result, sep=",")


if __name__ == "__main__":
    main()
