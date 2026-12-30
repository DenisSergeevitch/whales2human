"""Two openings at two receivers. Conditional interior timing and its limits."""

import itertools
import sys
from fractions import Fraction as F
from math import log, log10
from pathlib import Path

import numpy as np
import soundfile as sf

sys.path.insert(0, str(Path(__file__).resolve().parent))
import maydistance as md
from common import pinned, table
from mayenergy import eligible

RATE = md.RATE
SLOTS = list(itertools.product((0, 1), (2, 6)))
ERRORS = tuple(F(v) for v in (".5", "0", ".25", "1", "1.5", "2", "3"))
RADII = (21, 10, 42, 90)


def pulse(folder, tag, t1, t3, r):
    """No middle time or middle snippet in the inputs."""
    a = int(t1 * RATE) + 1200
    b = int(t3 * RATE) - 1200
    assert a < b
    n = 2 * r + 1
    with sf.SoundFile(pinned(folder, md.STEMS[tag] + ".flac")) as s:
        assert 0 <= a - r < b + r + 1 <= len(s)
        s.seek(a - r)
        x = s.read(b - a + n, dtype="int16").astype("int64")
    assert len(x) == b - a + n
    if np.max(abs(x)) >= 32767:
        raise ValueError("Rail invalidates comparison")

    def sums(v):
        z = np.cumsum(np.r_[0, v], dtype="int64")
        return z[n:] - z[:-n]

    p = n * sums(x * x) - sums(x) ** 2
    assert len(p) == b - a + 1 and min(p) >= 0
    j = int(np.argmax(p))
    alt = p[np.abs(np.arange(len(p)) - j) >= 300]
    assert alt.size and alt.max() > 0
    return F(a + j, RATE), 10 * log10(p[j] / alt.max()), int(np.count_nonzero(p == p[j]))


def triple(source, slot):
    return [source[slot + (i,)] for i in (1, 2, 3)]


def u(t):
    x, y, z = t
    assert x < y < z
    return (y - x) / (z - x)


def level(x):
    return "+" if x >= 0.1 else "-" if x <= -0.1 else "0"


def transfer(folder, marks, peaks):
    queries = []
    primary = None
    for r in RADII:
        centers = peaks.copy()
        diagnostics = {}
        for slot in SLOTS:
            m = triple(marks, slot)
            assert all(0.02 < y - x < 1 for x, y in itertools.pairwise(m))
            first, _, third = triple(peaks, slot)
            winner, margin, ties = pulse(folder, slot[0], first, third, r)
            centers[slot + (2,)] = winner
            diagnostics[slot] = margin, ties
        if r == 21:
            primary = centers.copy()
        for k, line in SLOTS:
            slot = k, line
            a, y, c = triple(centers, slot)
            prop = u((a, y, c))
            x = log((1 - prop) / prop)
            other = u(triple(centers, (1 - k, line)))
            swapped = u(triple(centers, (1 - k, 8 - line)))
            estimates = [a + t * (c - a) for t in (other, swapped, 1 - other)]
            direct = [abs((j - y) * 1000) for j in estimates]
            scored = [abs((j - peaks[k, line, 2]) * 1000) for j in estimates]
            margin, ties = diagnostics[slot]
            delta = (y - peaks[k, line, 2]) * RATE
            assert delta.denominator == 1
            q = {
                "radius": r,
                "target": "RS"[k],
                "opening": 1 if line == 2 else 2,
                "total_ms": round(float((c - a) * 1000), 6),
                "u": round(float(prop), 9),
                "X": round(x, 9),
                "code": level(x),
                "minus_marked_peak_ticks": int(delta),
                "other_margin_dB": round(margin, 6),
                "ties": ties,
                "better": int(direct[0] < min(direct[1:])),
                "within_1ms": int(direct[0] <= 1),
            }
            for j, name in enumerate(("true", "other", "reverse")):
                q[name + "_ms"] = round(float(direct[j]), 8)
                q[name + "_to_marked_peak_ms"] = round(float(scored[j]), 8)
            queries.append(q)
            if r == 21:
                print("primary", *q.values())
    return primary, queries


def fixed(source):
    return {s: [(v, v) for v in triple(source, s)] for s in SLOTS}


def detectable(folder, marks, peaks, extended):
    allsets = {}
    for slot in SLOTS:
        options = []
        for i in (1, 2, 3):
            p = peaks[slot + (i,)]
            d = [
                p + F(j, RATE)
                for j, g2 in eligible(folder, marks, peaks, *slot, i, 21)
                if (extended or j <= 0) and g2 >= F(1, 100)
            ]
            if not d:
                raise ValueError("An empty set is not evidence")
            options.append((min(d), max(d)))
        allsets[slot] = options
    return allsets


def bounds(seq, e, speed):
    (a, b), (c, d), (f, g) = seq
    e = e / 1000
    assert b + e < c - e and d + e < f - e
    small = (f - d - 2 * e) / (d - a + 2 * e)
    big = (g - c + 2 * e) / (c - b - 2 * e)
    assert 0 < small <= big
    if speed is not None:
        rho = F(20, 10**6)
        mult = (F(1450 + speed, 1450 - speed) ** 2) * (1 + rho) / (1 - rho)
        small /= mult
        big *= mult
    return small, big


def compare(ranges):
    (l1, h1), (l2, h2) = ranges
    if l1 > h1 or l2 > h2:
        return "incompatible"
    if l1 > h2:
        return "first higher"
    if h1 < l2:
        return "second higher"
    return "overlap"


def states(data, e, speed):
    pair = {(k, l): bounds(data[k, l], e, speed) for k, l in SLOTS}
    joint = [
        (max(pair[k, l][0] for k in (0, 1)), min(pair[k, l][1] for k in (0, 1))) for l in (2, 6)
    ]
    return {"R": [pair[0, 2], pair[0, 6]], "S": [pair[1, 2], pair[1, 6]], "common": joint}


def overlap_boundary(state):
    if state(0) == "incompatible":
        return "incompatible at zero"
    if state(0) == "overlap":
        return "overlap at zero"
    if state(10) != "overlap":
        return "above 10"
    a, b = F(0), F(10)
    for _ in range(50):
        m = (a + b) / 2
        if state(m) == "overlap":
            b = m
        else:
            assert state(m) == state(0)
            a = m
    assert state(a) == state(0) and state(b) == "overlap"
    return round(float(b), 9)


def relative_summary(out, cases):
    """Keep local differences and the relative limits. No original file positions."""
    header = []

    def ticks(t):
        x = t * RATE
        assert x.denominator == 1
        return int(x)

    for k, line in SLOTS:
        key = k, line
        ref = [t[0] for t in cases["peak"][key]]
        mid = cases["interior"][key][1][0]
        row = {
            "site": "RS"[k],
            "opening": 1 if line == 2 else 2,
            "elapsed_first": ticks(ref[0] - cases["peak"][k, 2][0][0]),
            "first_gap": ticks(ref[1] - ref[0]),
            "second_gap": ticks(ref[2] - ref[1]),
            "mid_correction": ticks(mid - ref[1]),
        }
        for i, p in enumerate(ref):
            lo, hi = cases["extended"][key][i]
            assert cases["through_peak"][key][i] == (lo, p)
            row["early" + str(i + 1)] = ticks(lo - p)
            row["late" + str(i + 1)] = ticks(hi - p)
        header.append(row)
    table(out, "may-statistics.tsv", header)
    assert (out / "may-statistics.tsv").read_bytes() == Path(__file__).with_name(
        "may-bend-input.tsv"
    ).read_bytes()


def main(folder, out):
    _, marks, ap = md.read(folder)
    peaks = ap[90]
    primary, queries = transfer(folder, marks, peaks)
    table(out, "may-rhythm.tsv", queries)
    grid = []
    cases = {
        "rounded": fixed(marks),
        "peak": fixed(peaks),
        "interior": fixed(primary),
        "through_peak": detectable(folder, marks, peaks, False),
        "extended": detectable(folder, marks, peaks, True),
    }
    for name, data in cases.items():
        for e, v in itertools.product(ERRORS, [None, 0, 1, F(5, 2), 5]):
            for side, ranges in states(data, e, v).items():
                row = {
                    "method": name,
                    "error_ms": float(e),
                    "speed_ms": "affine" if v is None else float(v),
                    "receiver": side,
                    "decision": compare(ranges),
                }
                for i, (l, h) in enumerate(ranges, 1):
                    for tag, x in zip(("min", "max"), (l, h)):
                        row[f"X{i}_{tag}"] = round(log(x), 9)
                    row[f"compatible{i}"] = int(l <= h)
                grid.append(row)
                if e == ERRORS[0] and v in (None, 5) and side == "common":
                    print("intersection", *row.values())
        if name == "interior":
            for key in ("R", "S", "common"):
                cutoff = overlap_boundary(
                    lambda x, data=data, key=key: compare(states(data, F(x), None)[key])
                )
                print("error cutoff (ms)", key, cutoff)
            print(
                "speed cutoff (m/s) at 0.5 ms",
                overlap_boundary(
                    lambda x, data=data: compare(states(data, ERRORS[0], F(x))["common"])
                ),
            )
    assert len(grid) == 525 and len(queries) == 16
    table(out, "may-rhythm-bounds.tsv", grid)
    relative_summary(out, cases)
    print("Only two previously selected openings. No independent inference or response analysis.")


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
