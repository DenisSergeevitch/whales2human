"""Generate onset-only links before reading the existing reconstruction."""

import sys
from itertools import combinations
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from clocks import anchors, cluster

from records import (
    EPS,
    LINK_FILE,
    WEAR,
    calls,
    continuous,
    intervals,
    regular,
    rows,
    support,
    verify,
    verify_links,
    windows,
)

PAIRS = [(a, b) for a, b in combinations(sorted(WEAR), 2) if a[:3] == b[:3]]


def pairings(left, right, pred, radius):
    nearby = abs(pred[:, None] - np.array(list(right.values()))) <= radius + EPS
    i, j = np.nonzero(nearby & (nearby.sum(axis=1)[:, None] == 1) & (nearby.sum(axis=0) == 1))
    return set(zip(np.array(list(left))[i].tolist(), np.array(list(right))[j].tolist()))


def calibrations(tags, unmasked, masked):
    for name, pool in (("plain", unmasked), ("reverse", unmasked), ("masked", masked)):
        a, b = (pool[tag] for tag in tags)
        count, points = anchors(a, b, decoy=name == "reverse")
        n, bins = cluster(points)
        prefix = f"{name} unique/disjoint/cluster/bins {count}/{len(points)}/{n}/{len(bins)}"
        if len(bins) < 2:
            print(prefix, "no fit")
            continue
        (t0, y), (t1, end) = bins[0], bins[-1]
        rate = (end - y) / (t1 - t0)
        print(prefix, f"span_s={t0:.3f}..{t1:.3f} offset_s={y:.6f} ppm={rate * 1e6:.3f}")
        if abs(rate) <= 50e-6:
            yield name, (t0, t1, y, rate)
        if name == "plain":
            yield "constant", (t0, t1, float(np.median(bins[:, 1])), 0.0)


def generate(root):
    # No coda time enters the formation of the unmasked windows.
    streams = dict(regular(root))
    plain = {k: continuous(k, windows(k, t, np.empty(0), 8)) for k, t in streams.items()}
    onsets, marks = {k: {} for k in WEAR}, {k: [] for k in WEAR}
    for line, r in enumerate(rows(root / "retagged.csv"), 2):
        tag = r["Tag"][2:]
        if tag in onsets:
            t = float(r["TsTo"])
            if support(tag, t, t):
                onsets[tag][line] = continuous(tag, t)
            gaps = intervals(r)
            marks[tag].extend(t + np.r_[0.0, gaps[gaps > 0].cumsum()])
    masked = {k: continuous(k, windows(k, t, np.sort(marks[k]), 8)) for k, t in streams.items()}
    clocks, predictions = {}, {}
    for a, b in PAIRS:
        print(a, b, "onsets", len(onsets[a]), len(onsets[b]))
        clocks[a, b] = dict(calibrations((a, b), plain, masked))
        x = np.array(list(onsets[a].values()))
        p = predictions[a, b] = {}
        for name, (t0, t1, y, rate) in clocks[a, b].items():
            pred = x - (y + rate * (x - t0))
            for ms in (10, 100):
                p[name, ms, 0] = pairings(onsets[a], onsets[b], pred, ms / 1000)
            if name == "plain":
                for shift in [-17, -1, 1, 17] + ([-11.23, 11.23] if a == "091a" else []):
                    p[name, 10, shift] = pairings(onsets[a], onsets[b], pred + shift, 0.010)
    return onsets, clocks, predictions


def compare(onsets, clocks, predictions):
    verify_links()
    table = [r for r in rows(LINK_FILE) if r["table"] == "S19A"]
    print("\nAll links / within wear / within plain reference span")
    print(
        "model radius_ms shift_s | predicted agree extra missed_in_wear | bracketed_predicted agree"
    )
    for a, b in PAIRS:
        reference = {
            (int(r["line"]), int(r["other_line"]))
            for r in table
            if r["tag"] == "sw" + a and r["other_tag"] == "sw" + b
        }
        wear = {(i, j) for i, j in reference if i in onsets[a] and j in onsets[b]}
        models = clocks[a, b]
        t0, t1 = models.get("plain", (np.inf, -np.inf))[:2]
        print(
            a,
            b,
            len(reference),
            len(wear),
            sum(t0 - EPS <= onsets[a][i] <= t1 + EPS for i, _ in wear),
        )
        for (name, ms, shift), p in predictions[a, b].items():
            lo, hi, y, r = models[name]
            inside = {(i, j) for i, j in p if lo - EPS <= onsets[a][i] <= hi + EPS}
            print(
                " ",
                name,
                ms,
                shift,
                "|",
                len(p),
                len(p & wear),
                len(p - wear),
                len(wear - p),
                "|",
                len(inside),
                len(inside & wear),
            )
            if (name, ms, shift) == ("plain", 10, 0) and wear - p:
                i, j = min(wear - p)
                residual = onsets[a][i] - onsets[b][j] - y - r * (onsets[a][i] - lo)
                print("   missed S19A", i, j, f"onset residual_s={residual:+.6f}")


def order(data, clocks):
    print("\nEarlier side vs Focal, correct/decided at +/- 0,2,5,10,20,50 ms")
    for tags, events in sorted(data.items()):
        selected = [e for e in events if e.side is not None]
        if "masked" not in clocks[tags]:
            print(*tags, len(selected), "no clock")
            continue
        lo, hi, y, r = clocks[tags]["masked"]
        results = []
        for e in selected:
            x, z = (continuous(k, t) for k, t in zip(tags, e.times))
            t = np.median(x)
            residual = np.median(x - z) - (y + r * (t - lo))
            results.append((lo - EPS <= t <= hi + EPS, residual * (2 * e.side - 1)))
        for inside in (False, True):
            d = np.array([v for ok, v in results if ok or not inside])
            print(
                *tags,
                "inside" if inside else "all",
                len(d),
                *(
                    f"{sum(d > ms / 1000 + EPS)}/{sum(abs(d) > ms / 1000 + EPS)}"
                    for ms in (0, 2, 5, 10, 20, 50)
                ),
            )


def main(root):
    verify(root)
    onsets, clocks, predictions = generate(root)
    compare(onsets, clocks, predictions)
    order(calls(root)[0], clocks)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
