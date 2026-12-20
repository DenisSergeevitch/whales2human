"""T-95 / #164. How much does an overlapping clock reveal on double deployments?"""
import argparse
import hashlib
import random
from collections import Counter
from pathlib import Path

import numpy as np
import rdata

SHA = "aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8"
SAME = [("248a", "248b"), ("250a", "250b")]
OTHER = [("241a", "241b"), ("244a", "245a"), ("255b", "255c"), ("259a", "259b")]
MINUTE = 60000


def load(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA:
        raise ValueError("Check release")
    raw = rdata.read_rda(path)
    m = raw["mtab"]
    m["row"] = np.arange(1, len(m)+1)
    m["base"] = raw["fitBool_baseline"]
    m["used"] = raw["fitBool_exposures"]
    out = {}
    for pair in SAME+OTHER:
        for k in pair:
            g = m[m.ind == "sw19_"+k].sort_values("datetime")
            t = np.rint(g.datetime.to_numpy()*1000).astype(np.int64)
            assert np.all(np.diff(t) == MINUTE)
            d = g.depth_first.to_numpy()
            y = g.BUZZ_pres.to_numpy()
            valid = np.isfinite(d) & np.isin(y, [0, 1])
            print(k, "all / baseline / exposure analysis / invalid",
                  len(g), g.base.sum(), g.used.sum(), (~valid).sum())
            out[k] = (t, g.row.to_numpy(), valid, y, d, g.base.to_numpy())
    return out


def align(data, a, b, details):
    at, ar, av, ay, ad, _ = data[a]
    bt, br, bv, by, bd, base = data[b]
    counts = Counter()
    rows = []
    for i, t in enumerate(bt):
        if i == 0:
            counts["no_previous_B"] += 1
            continue
        # The nearest start can lie ahead. Ties go to the earlier minute.
        n = (t-at[0]+MINUTE//2-1)//MINUTE
        c = (t-at[0])//MINUTE-1
        g = c-1
        if n < 0 or n >= len(at):
            counts["no_nearest"] += 1
        elif g < 0:
            counts["no_guarded"] += 1
        elif not (bv[i-1:i+1].all() and av[[n, c, g]].all()):
            counts["missing"] += 1
        else:
            assert abs(at[n]-t) <= MINUTE//2
            assert 0 <= t-at[c]-MINUTE < MINUTE <= t-at[g]-MINUTE < 2*MINUTE
            delta = (at[n]-t)/1000
            depth = abs(bd[i]-ad[n])
            rows.append((i, delta, depth, base[i], by[i], by[i-1], ay[n], ay[c], ay[g]))
            if details:
                print("case", a, b, br[i], br[i-1], ar[n], ar[c], ar[g], delta,
                      f"{depth:.6f}", int(base[i]), *map(int, rows[-1][-5:]))
    print(a, b, dict(counts), "included", len(rows))
    return np.array(rows, dtype=float).reshape(-1, 9)


def common_starts(data, a, b):
    at, _, _, ay, _, _ = data[a]
    bt, br, _, by, _, _ = data[b]
    possible, conflicts = 0, []
    for i in np.flatnonzero(by == 1):
        # A bins sharing any time with [t, t + 60 s).
        t = bt[i]
        if t < at[0] or t > at[-1]:
            continue
        overlap = ay[(at < t+MINUTE) & (at+MINUTE > t)]
        if np.isin(overlap, [0, 1]).all():
            possible += 1
            if not overlap.any():
                conflicts.append(br[i])
    print("B positive / covered / contradictions / example",
          int((by == 1).sum()), possible, len(conflicts),
          conflicts[0] if conflicts else "-")


def compare(label, rows):
    if not len(rows):
        print(label, "no cases")
        return
    y = rows[:, 4]
    miss = rows[:, 5:] != y[:, None]
    print(label, "n", len(y), "offset / overlap", rows[0, 1], 60-abs(rows[0, 1]),
          "median depth", round(np.median(rows[:, 2]), 4), "B positives", int(y.sum()),
          "errors", *miss.sum(0), "positive errors", *miss[y == 1].sum(0),
          "rates", *np.round(miss.mean(0), 6))
    return miss.mean(0)


def rotate(rows, rng):
    n = len(rows)
    draws = np.zeros(999)
    movable = 0
    for run in np.split(rows, np.flatnonzero(np.diff(rows[:, 0]) != 1)+1):
        m = len(run)
        if m > 1:
            movable += m
        errors = [np.count_nonzero(np.roll(run[:, 6], j) != run[:, 4]) for j in range(1, m)]
        if errors:
            draws += [rng.choice(errors) for _ in draws]
        else:
            draws += int(run[0, 6] != run[0, 4])
    tail = (1+sum(draws <= np.sum(rows[:, 6] != rows[:, 4])))/1000
    print("movable", movable, "rotation errors", *np.quantile(draws/n, [.025, .5, .975]),
          "tail", tail)


def report(data, pairs, details, rng):
    rates = {}
    for a, b in pairs:
        rows = align(data, a, b, details)
        common_starts(data, a, b)
        v = compare(a+" to "+b, rows)
        compare("B baseline only", rows[rows[:, 3] == 1])
        if v is not None:
            rates[a] = v
            rotate(rows, rng)
    for skip in [None, *rates]:
        retained = [v for k, v in rates.items() if k != skip]
        if retained:
            print("omit", skip, *np.round(np.mean(retained, axis=0), 6))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("--details", action="store_true")
    args = parser.parse_args()
    data = load(args.archive)
    rng = random.Random(164)
    print("order own / nearest / completed / guarded")
    for group in [SAME, OTHER]:
        report(data, group, args.details, rng)
        report(data, [(b, a) for a, b in group], args.details, rng)
