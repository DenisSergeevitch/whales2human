"""Recovery on a shared trace, isolated pulses, and independent backgrounds."""

import csv
import sys
from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
from math import ceil, sqrt
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
TAGS = {
    "106a": (9925, 30598),
    "061b": (0, 26738),
    "078a": (0, 35538),
    "085a": (0, 34153),
    "090b": (0, 32423),
    "100b": (0, 33917),
}
OFFSETS = np.r_[-39:-9, 10:40, 0]  # unshifted diagnostic last
H = 1 - np.cos(2 * np.pi * (np.arange(50) + 0.5) / 50)
V = np.array([1.0, -1.0, 0.0])
A = 0.012
DRAWS = 10000


def verify(data, expected):
    if sha256(data).hexdigest() != expected:
        raise ValueError(f"Expected sha256 {expected}")
    return data


def background(root, tag, pins):
    name = ("sw14_" if tag == "106a" else "sw15_") + tag + "prh10.mat"
    full = root / name
    data = verify(full.read_bytes(), pins[name]) if full.exists() else None
    parts = {}
    for line in (HERE / "ranges.txt").read_text().splitlines():
        file, suffix, start, size, digest = line.split()
        if file == name:
            lo, n = int(start), int(size)
            raw = (
                data[lo : lo + n] if data else (root / f"{name}.{suffix}").read_bytes()
            )
            parts[suffix] = verify(raw, digest)
    # Pinned little-endian MAT v5 records, inline uint8 fs and two double vectors.
    assert parts["fs"][52] == 10
    raw = parts["angles"]
    length = (len(raw) - 120) // 16
    pitch = np.frombuffer(raw, "<f8", length, 64)
    roll = np.frombuffer(raw, "<f8", length, 120 + 8 * length)
    return np.cos(pitch) * np.cos(roll)


def number(value):
    try:
        return Fraction(value.strip())
    except (ValueError, ZeroDivisionError):
        return Fraction(-1)


def mark(row):
    s, n, f, role, bout = (
        number(row[k]) for k in ("TsTo", "nClicks", "Focal", "Whale", "Bout")
    )
    assert s >= 0
    gaps = []
    if n.denominator == 1 and 2 <= n <= 41:
        gaps = [number(row[f"ICI{k}"]) for k in range(1, int(n))]
    valid = bool(gaps) and min(gaps) > 0
    e = s + (sum(gaps) if valid else max(number(row["Duration"]), 0))
    label = row["guy_coda_type"].strip()
    typed = label.lower() not in ("", "unknown", "na", "nan", "unclassified")
    arm = 0 if label == "1+1+3" else 1 if typed and n == 5 else 2
    reason = None
    if not valid or not typed or n != 5:
        reason = "type"
    elif (
        f != 0 or role < 2 or bout < 0 or role.denominator != 1 or bout.denominator != 1
    ):
        reason = "role"
    return s, e, arm, (bout, role), reason


def schedule(tag, marks, x, total):
    on, off = (10 * t for t in TAGS[tag])
    counts = Counter(rows=len(marks))
    cells = defaultdict(lambda: [[], []])
    retained = {}
    pad = Fraction(1, 100)
    for i, (s, e, arm, key, reason) in enumerate(marks):
        r, b = ceil(10 * e) + 2, ceil(10 * s) - 52
        if reason is None:
            if any(
                j != i and u <= e + pad and w >= s - pad
                for j, (u, w, *_) in enumerate(marks)
            ):
                reason = "overlap"
            elif 2 * b - r < on or r + 49 >= off:
                reason = "attachment"
        if reason:
            counts[reason] += 1
        else:
            cells[key][arm].append(i)
        if r - 391 < on or r + 441 >= min(off, len(x)):
            counts["edge"] += 1
        elif not np.isfinite(x[r - 391 : r + 442]).all():
            counts["gap"] += 1
        else:
            retained[i] = (r, arm)
    bouts = set()
    for (bout, _), (t, c) in cells.items():
        if t and c:
            bouts.add(bout)
            counts.update(cells=1, T=len(t), C=len(c))
            for i in t + c:
                if i not in retained:
                    counts["lost_" + "TC"[marks[i][2]]] += 1
        else:
            counts["unsupported"] += len(t + c)
    counts["bouts"] = len(bouts)
    total.update(counts)
    print(tag, dict(counts))
    return np.array(list(retained.values())).T


def traces(length, r, arm, separate, shape):
    if separate:
        return np.eye(3)[arm, None, :] * np.pad(shape, 1)[None, :, None]
    levels = np.zeros((length, 3))
    np.add.at(levels, (r[:, None] + np.arange(50), arm[:, None]), shape)
    return levels[None]


def fit(x, r, arm, separate, template=H, late=None):
    """Return one score contribution per trace for each offset and challenge."""
    levels = traces(len(x), r, arm, separate, template)
    if separate:
        # A disjoint 52-sample block per mark. No joining differences.
        t = r[:, None] + np.arange(-1, 51)
        at = np.arange(1, 52)
    else:
        at = np.unique(r[:, None] + np.arange(51))
    design = levels[:, at] - levels[:, at - 1]
    flat = design.reshape(-1, 3)
    rank = np.linalg.matrix_rank(flat)
    if rank != 3:
        raise ValueError("Inconclusive: deficient rank")
    weights = design @ np.linalg.solve(flat.T @ flat, V)
    pulse = levels @ (A / 2 * V)

    def estimate(y):
        return np.sum(weights * (y[:, at] - y[:, at - 1]), axis=1)

    if late is not None:
        delayed = traces(len(x), r, arm, separate, late) @ (V / 2)
        gain = estimate(delayed).sum()
        delta = delayed[:, at] - delayed[:, at - 1]
        refit = np.linalg.lstsq(flat, delta.ravel(), rcond=None)[0] @ V
        np.testing.assert_allclose(refit, gain, atol=1e-12)

    shift_gain = [estimate(np.roll(pulse, d, axis=1)).sum() for d in (-1, 1)]
    # For isolated traces each endpoint is zero before shifting.
    np.testing.assert_allclose(estimate(pulse).sum(), A, atol=1e-12)
    out = []
    for d in OFFSETS:
        if separate:
            y = x[t + 10 * d]
        else:
            y = np.roll(x, -10 * d)[None]  # fitted samples never wrap
        error = estimate(y)
        if late is not None:
            out.append(error)
            continue
        clipped = []
        for sign in (1, -1):
            planted = y + sign * pulse
            clipped.append(estimate(np.clip(planted, -1, 1)))
            if d == -39:
                delta = planted[:, at] - planted[:, at - 1]
                refit = np.linalg.lstsq(flat, delta.ravel(), rcond=None)[0] @ V
                np.testing.assert_allclose(refit, error.sum() + sign * A, atol=1e-12)
        out.append([error, *clipped])
    out = np.asarray(out)
    assert np.isfinite(out).all()
    if late is not None:
        return out[:-1], gain
    print(
        "isolated" if separate else "shared",
        "rank",
        rank,
        f"white gain {(weights**2).sum():.7f} unshifted {out[-1, 0].sum():+.7f}",
    )
    return out[:-1], shift_gain


def simulate(tag, x, r, arm, rng):
    occupied = np.bincount((r[:, None] + np.arange(50)).ravel())
    order = np.sort(r)
    pairs = (np.searchsorted(order, order + 50) - np.arange(len(r)) - 1).sum()
    print(
        tag,
        "T C N",
        *np.bincount(arm),
        "pairs",
        pairs,
        "samples",
        np.count_nonzero(occupied),
    )
    shared, lag1 = fit(x, r, arm, False)
    parts, lag2 = fit(x, r, arm, True)
    fixed = np.stack((shared[:, :, 0], parts.sum(axis=2)))
    mse = (fixed[:, :, 0] ** 2).mean(axis=1)
    independent = parts[:, 0].var(axis=0).sum() + parts[:, 0].mean(axis=0).sum() ** 2
    print("MSE", *(f"{v:.9f}" for v in [*mse, independent]))
    hits = abs(fixed[:, :, 0]) < A
    print("exact /60", *hits.sum(axis=1))
    if not hits[0].all():
        j = np.flatnonzero(~hits[0])[0]
        print("miss", OFFSETS[j], "s", *fixed[:, j, 0])
    common = rng.integers(60, size=DRAWS)
    shifts = rng.integers(60, size=(DRAWS, len(r)))
    result = np.empty((3, DRAWS, 3))
    result[:2] = fixed[:, common]
    for k in range(3):
        result[2, :, k] = parts[:, k][shifts, np.arange(len(r))].sum(axis=1)
    return result, np.array([lag1, lag2, lag2])


def compare(label, hit):
    z = 1.96
    n = hit.shape[1]
    p = hit.mean(axis=1)
    mid = (p + z * z / (2 * n)) / (1 + z * z / n)
    half = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    diff = hit[0].astype(int) - hit[2]
    width = z * diff.std(ddof=1) / sqrt(n)
    print(
        label,
        *(
            f"{count} [{l:.4f},{h:.4f}]"
            for count, l, h in zip(hit.sum(axis=1), mid - half, mid + half)
        ),
        f"difference {diff.mean():+.4f} ±{width:.4f}",
    )
    return p[0], diff.mean(), diff.mean() - width


def shape_check(panels):
    late = np.r_[np.zeros(25), 2 * (1 - np.cos(2 * np.pi * (np.arange(25) + 0.5) / 25))]
    np.testing.assert_allclose(late.mean(), 1)
    for name, template in [("original", H), ("matched", late)]:
        rng = np.random.Generator(np.random.PCG64(4034))
        gains, errors = [], []
        for tag, (x, r, arm) in panels.items():
            shared, g = fit(x, r, arm, False, template, late)
            parts, u = fit(x, r, arm, True, template, late)
            common = rng.integers(60, size=DRAWS)
            individual = rng.integers(60, size=(DRAWS, len(r)))
            independent = parts[individual, np.arange(len(r))].sum(axis=1)
            errors.append([shared[common, 0], parts.sum(axis=1)[common], independent])
            gains.append([g, u, u])
            print(
                tag,
                name,
                f"gain shared {g:+.7f} isolated {u:+.7f}",
                "shared /60",
                (abs(shared) < A * g).sum(),
            )
        # A negative transfer reverses the order on every background.
        threshold = A * np.mean(gains, axis=0)[:, None]
        compare(name, abs(np.mean(errors, axis=0)) < threshold)


def main(root):
    pins = {
        Path(p).name: h
        for h, p in (
            line.split()
            for line in (HERE.parent / "same-call/inputs.sha256")
            .read_text()
            .splitlines()
            if line and not line.startswith("#")
        )
    }
    raw = root / "retag.csv"
    verify(raw.read_bytes(), pins["dswp-2014-2016-retagged-maor-2025.csv"])
    marks = defaultdict(list)
    with raw.open(encoding="utf-8-sig", newline="") as file:
        for row in csv.DictReader(file):
            tag = row["Tag"].removeprefix("sw")
            if tag in TAGS:
                marks[tag].append(mark(row))
    total = Counter()
    panels = {}
    for tag in TAGS:
        x = background(root, tag, pins)
        panels[tag] = x, *schedule(tag, marks[tag], x, total)
    print("total", dict(total))
    assert [total[k] for k in ("rows", "T", "C", "cells", "bouts")] == [
        2452,
        84,
        34,
        20,
        17,
    ]
    if sys.argv[2:] == ["--late"]:
        return shape_check(panels)
    rng = np.random.Generator(np.random.PCG64(4034))
    scores, lags = zip(*(simulate(tag, *panel, rng) for tag, panel in panels.items()))
    errors = np.array(scores)[:, :, :, 0]
    pooled, pos, neg = np.mean(scores, axis=0).transpose(2, 0, 1)
    print("counts /10000 and Wilson intervals: shared, isolated same, independent")
    p, _, lower = compare("primary", abs(pooled) < A)
    compare("false alarms", abs(pooled) >= A)
    for a in (0.006, 0.024):
        compare(str(a), abs(pooled) < a)
    checks = [compare("clipped", (pos > 0) & (neg < 0))[1]]
    for name, gain in zip(("early", "late"), np.mean(lags, axis=0).T):
        checks.append(compare(name, abs(pooled) < gain[:, None])[1])
    wins = 0
    for i, tag in enumerate(TAGS):
        wins += compare(tag, abs(errors[i]) < A)[1] > 0
        remaining = np.delete(errors, i, axis=0)
        checks.append(compare("omit " + tag, abs(remaining.mean(axis=0)) < A)[1])
    for name, keep in [("no FORK", [0, 1, 5]), ("no suspect", [0, 2, 3, 5])]:
        checks.append(compare(name, abs(errors[keep].mean(axis=0)) < A)[1])
    print("advantage", p >= 0.8 and lower > 0 and wins >= 4 and min(checks) > 0)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
