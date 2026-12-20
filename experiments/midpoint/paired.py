"""Can both independent four-pulse histories be followed on a second buoy? Offline only."""

import csv
from bisect import bisect_left, bisect_right
from collections import Counter
from math import dist, sqrt

import numpy as np
import predict
import reach
import tetra
from signals import HERE

SHIFTS = [0.0] + [i * sqrt(2) / 2 for i in range(-27, 28) if abs(i) >= 4]


def lookup(path, delta, tracks, times, limit):
    """All four differences must fit one slowly varying travel delay."""
    ref = path.end.time + delta
    t = np.array([p.time - path.end.time for p in path.marks])
    x = t - t.mean()
    candidates = []
    for h in tracks[bisect_left(times, ref - limit) : bisect_right(times, ref + limit)]:
        y = np.array([p.time - ref for p in h.marks]) - t
        if np.max(abs(y)) > limit:
            continue
        slope = (x @ y) / (x @ x)
        intercept = y.mean() - slope * t.mean()
        if abs(slope) <= 0.015 and np.max(abs(y - intercept - slope * t)) <= 0.002:
            candidates.append((h, intercept, slope))
    return candidates


def match(c, delta, tracks, times, other, limit):
    b = lookup(c.b, delta, tracks, times, limit)
    a = lookup(c.a, delta, tracks, times, limit)
    if len(a) != 1 or len(b) != 1:
        return ("ambiguous" if max(len(a), len(b)) > 1 else "incomplete"), None
    (hb, dt, slope), (ha, _, _) = b[0], a[0]
    u, v = hb.end.feature, ha.end.feature
    if (
        dist(u, v) < 0.36
        or dist(hb.second, ha.second) < 0.28
        or sum((i - j) * (other_b - m) for i, j, other_b, m in zip(u, v, hb.second, ha.second)) <= 0
    ):
        return "same_cone", None
    if set(hb.marks).intersection(ha.marks):
        return "overlap", None
    for target in other.marks[hb.index + 1 :]:
        dx = dist(target.feature, u)
        if dx > 0.18:
            continue
        if dx > 0.105 or target.corroboration is None or target in ha.marks:
            return "rival", None
        lag = target.time - c.target.time - delta
        if abs(lag) > limit or abs(lag - dt - slope * c.outcome) > 0.005:
            return "return_mismatch", None
        return "matched", (hb, ha, target)
    return "missing", None


def consistent(left, right, t, s):
    def band(data, tick, width):
        window = data[tick - width - 48 : tick + width + 49]
        return np.convolve(window, tetra.FIR, mode="valid").astype(float)

    pulse = band(left, t, 70)
    section = band(right, s, 150)
    energy = np.convolve(section**2, np.ones(len(pulse)), "valid")
    corr = abs(np.correlate(section, pulse)) / np.sqrt(np.maximum(1e-30, energy * (pulse @ pulse)))
    k = corr.argmax()
    best = corr[k]
    corr[max(0, k - 6) : k + 7] = 0
    return int(best >= 0.60 and best - corr.max() >= 0.08 and 0 < k < len(corr) - 1)


def audit(rec, other, left, right, limit):
    paths = predict.histories(other, predict.BUOY, Counter(), 1e-10)
    times = [p.end.time for p in paths]
    for c in next(predict.evaluate(rec))[1]:
        if c.status != "scored":
            continue
        row = {
            "file": rec.name,
            "b": c.b.end.locator,
            "a": c.a.end.locator,
            "target": c.target.locator,
            "primary_phase": c.phase,
            "lag_ms": 1000 * (c.target.time - c.a.end.time),
        }
        decoys = []
        for shift in SHIFTS:
            status, link = match(c, shift, paths, times, other, limit)
            if shift:
                decoys.append(int(link is not None))
                continue
            row["status"] = status
            if link:
                b, a, t = link
                ticks = b.end.locator, a.end.locator, t.locator
                bits = [consistent(left, right, row[k], j) for k, j in zip(("b", "a", "target"), ticks)]
                row.update(
                    other_b=ticks[0],
                    other_a=ticks[1],
                    other_target=ticks[2],
                    period=c.b.period,
                    other_phase=(a.end.time - b.end.time) / b.period,
                    other_lag_ms=1000 * (t.time - a.end.time),
                    wave_b=bits[0],
                    wave_a=bits[1],
                    wave_target=bits[2],
                )
                delay = max(a.end.time - b.end.time, c.a.end.time - c.b.end.time)
                for e in reach.BUDGETS:
                    row[f"lower_{e}"] = reach.lower_phase(delay, c.b.period, e / 1000)
        row["decoys"] = sum(decoys)
        yield row


def run(root, split, side, output):
    limits = {k: int(v) / 1000 for k, v in map(str.split, (HERE / "limits.txt").read_text().splitlines())}
    folder = root / "S09"
    second = {p.stem[:-2]: p for p, _, _ in tetra.slices(folder, split, True)}
    rows = []
    for p, day, encounter in tetra.slices(folder, split):
        key = p.stem[:-2]
        q = second[key]
        rec = tetra.read(p, day, encounter, side)
        if not any(c.status == "scored" for c in next(predict.evaluate(rec))[1]):
            continue
        other = tetra.read(q, day, encounter, side)
        windows = [np.memmap(f, mode="r", dtype="<f4").reshape(4, -1)[0] for f in (p, q)]
        rows.extend(audit(rec, other, *windows, limits[key]))
    linked = [r for r in rows if r["status"] == "matched"]
    print(split, len(rows), "targets", dict(Counter(r["status"] for r in rows)))
    print("links per shift", sum(r["decoys"] for r in rows) / 48)
    print(
        "reversed beyond 10 ms",
        sum(r["other_lag_ms"] < -10 for r in linked),
        "still eligible phase",
        sum(0.25 <= r["other_phase"] <= 0.75 for r in linked),
        "cross midpoint",
        sum((r["other_phase"] - 0.5) * (r["primary_phase"] - 0.5) < 0 for r in linked),
        "three wave checks",
        sum(all(r["wave_" + k] for k in ("b", "a", "target")) for r in linked),
    )
    if output and rows:
        with (output / f"{split}-paired-{int(100 * side)}.csv").open("w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=dict.fromkeys(k for r in rows for k in r))
            writer.writeheader()
            writer.writerows(rows)
