"""A bearing-free timing bound using only the first three companion marks of both trains."""

import csv
import sys
from collections import defaultdict
from pathlib import Path
from statistics import median

import numpy as np
import tetra
from bearing import C0, C1, EPS, U, V
from blind import FS, PAD, Find, source
from prior import HERE, SHIFTS, gate, ranges


def periods(a, b):
    return a[-1] - b[-1], median(np.diff(b).tolist())


def floor_table(a, b, qa, qb, h):
    """Last two axes enumerate the 3 x 3 earlier pairs. Times are integer samples."""
    cue, p = periods(a, b)
    assert (C0 - U) * (cue / FS - 2 * EPS) > h
    alpha = (a[-1] - np.asarray(a[:3])) / FS - 2 * EPS
    beta = (b[-1] - np.asarray(b[:3])) / FS + 2 * EPS
    low = ((C0 - U) * alpha - h) / (C0 + V)
    high = ((C0 + U) * beta + h) / (C0 - V)
    top = ((C0 + U) * (p / FS + 2 * EPS) + h) / (C0 - V)
    assert np.all(low > 0) and V >= U
    d = (qa[..., :, None] - qb[..., None, :]) / FS - 2 * EPS
    c = np.where(d >= 0, C0, C1)
    term = (c * d - U * abs(d)) / (c + V)
    tau = term + ((C0 - V) * low[:, None] - h) / (C0 + V) - high
    return np.maximum(tau, 0) / top


def extreme(paths, sign):
    """Keep the componentwise earliest A or latest B routes for minimization."""
    front = []
    for t in sorted(set(paths), reverse=sign < 0):
        if not any(all(sign * (u - v) <= 0 for u, v in zip(old, t)) for old in front):
            front.append(t)
    return np.asarray(front)


def minima(a, b, ar, br, ae, be, h):
    # Route choices are independent. A shared or inconsistent choice can only weaken a bound.
    floors = floor_table(a, b, ar[:, None], br[None, :], h)
    full = floors.max(axis=(-2, -1)).min()
    # For each A omission the worst B omission keeps the second largest of three maxima.
    two = min(np.median(np.delete(floors, k, axis=-2).max(axis=-2), axis=-1).min() for k in range(3))
    one = floor_table(a, b, ae, be, h).min()
    assert full >= two >= one
    return {f"all_{h}": float(full), f"two_{h}": float(two), f"one_{h}": float(one)}


def routes(model, ticks, radius, shift, sign):
    model.clear()
    model.limit = radius
    answer = model.paths(ticks[:3], shift)
    if not answer.strong:
        return answer, None, None
    frontier = extreme([r.times for r in answer.routes], sign)
    worst = min if sign == 1 else max
    endpoints = np.array([worst(model.near(t, shift)[0]) for t in ticks[:3]])
    return answer, frontier, endpoints


def search(model, a, b, widths, shift):
    result = {}
    aa, ar, ae = routes(model, a, widths[0], shift, 1)
    bb, br, be = routes(model, b, widths[1], shift, -1)
    for name, match in (("a", aa), ("b", bb)):
        result[name + "_reason"] = "strong" if match.strong else match.reason
        result[name + "_broad"] = len(match.routes)
        result[name + "_strong"] = sum(r.strong for r in match.routes)
    if aa.strong and bb.strong:
        for h in (50, 0):
            result.update(minima(a, b, ar, br, ae, be, h))
    return result


def histories(path):
    # Use only source locators from the masked list. Recompute the fraction and processing cut.
    found = defaultdict(dict)
    with path.open() as f:
        for r in csv.DictReader(f):
            a, b = (tuple(map(int, r[k].split())) for k in ("a", "b"))
            group = found[r["file"]]
            group[a, b] = r["day"]
    return found


def dataset(root, view, out):
    bands = {}
    for line in (HERE / "prior-spacing.txt").read_text().splitlines():
        name, *pairs = line.split()
        bands[name] = [tuple(map(int, p.split("="))) for p in pairs]
    assert gate(10 * (max(v for row in bands.values() for _, v in row) + 1) + 2 * U) <= FS
    rows = histories(out / f"prior-{view}.csv")
    assert sum(map(len, rows.values())) == {"B": 527, "C": 693}[view]
    companion = {p.name[:-6]: p for p, _, _ in tetra.slices(root, "test", view == "B")}
    for left, day, _ in tetra.slices(root, "test", view == "C"):
        history = rows.pop(left.name, {})
        if not history:
            continue
        stem = left.name[:-6]
        right = companion.get(stem)
        print(left.name, len(history), flush=True)
        for (a, b), date in history.items():
            assert day == date
            cue, p = periods(a, b)
            assert p <= 120000 and p >= 35000 and p <= 4 * cue <= 3 * p
            end = ((4 * b[-1] + 3 * p) // (2 * FS)) * (FS // 2)
            model = None
            for band in ("track", "fixed"):
                widths = (FS, FS)
                if right and band == "track":
                    widths = tuple(max(gate(ranges(bands[stem], t)[1]) for t in seq[:3]) for seq in (a, b))
                for shift in SHIFTS:
                    r = {
                        "day": day,
                        "file": left.name,
                        "a": " ".join(map(str, a)),
                        "b": " ".join(map(str, b)),
                        "early": int(2 * cue < p),
                        "band": band,
                        "shift": shift,
                    }
                    if not right:
                        r["coverage"] = "no companion"
                    elif any(seq[0] + shift - w - 28 < PAD for seq, w in zip((a, b), widths)):
                        r["coverage"] = "start"
                    elif any(seq[2] + max(0, shift + w + 28) >= end - PAD for seq, w in zip((a, b), widths)):
                        r["coverage"] = "cutoff"
                    else:
                        r["coverage"] = "full"
                        if model is None:
                            model = Find(source(left)[:, :end], source(right)[:, :end], set(a[:3] + b[:3]), FS)
                        r.update(search(model, a, b, widths, shift))
                    yield r
            if model is not None:
                model.clear()
    assert not rows


if __name__ == "__main__":
    folder, letter, out = Path(sys.argv[1]) / "S09", sys.argv[2], Path(sys.argv[3])
    results = list(dataset(folder, letter, out))
    assert len(results) == {"B": 527, "C": 693}[letter] * 2 * len(SHIFTS)
    with (out / f"earlier-{letter}.csv").open("x", newline="") as f:
        writer = csv.DictWriter(f, list(dict.fromkeys(k for r in results for k in r)), lineterminator="\n")
        writer.writeheader()
        writer.writerows(results)
