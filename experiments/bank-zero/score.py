"""Audit the two paired T-525 decisions with a fixed roll reference."""
import csv
import hashlib
import sys
from fractions import Fraction
from pathlib import Path

import numpy as np
from numpy.lib.stride_tricks import sliding_window_view
from scipy.io import loadmat

ROOT = Path(__file__).resolve().parents[1]
CONTEXT = ROOT / "galapagos-ocean/extensions/dominica/retag_context.csv"
CASES = [("sw14_119a", 3537, 697, 33363), ("sw15_078a", 1335, 2, 35538)]


def verify(path, expected):
    with path.open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != expected:
            raise ValueError(f"Different release of {path.name}")


def locate(pressure, row):
    med = np.median(sliding_window_view(pressure, 5), axis=1)
    depth = med[60:]
    speed = (med[50:-10] - med[:-60]) / 5
    matches = np.flatnonzero((abs(depth - float(row["depth_m"])) <= .000005)
                             & (abs(speed - float(row["vertical_ms"])) <= .000005))
    if len(matches) != 1:
        raise ValueError(f"{len(matches)} pressure matches")
    return int(matches[0]) + 64


def wrap(x):
    return (x + 180) % 360 - 180


def reference(pressure, vectors, f):
    stop = f // 10 - 30
    depth = pressure[:10 * stop].reshape(-1, 10).mean(axis=1)
    calm = np.flatnonzero((depth[1:] < 3) & (abs(np.diff(depth)) < .15)) + 1
    selected = calm[-120:]
    samples = vectors.reshape(-1, 10, 3)[selected]
    per_second = np.median(samples, axis=1)
    if len(selected) < 12:
        raise ValueError("Too few calibration seconds")
    half = len(selected) // 2
    levels = []
    for group in (per_second, per_second[:half], per_second[half:]):
        _, y, z = np.median(group, axis=0)
        if y == z == 0:
            raise ValueError("Undefined surface reference")
        levels.append(np.degrees(np.arctan2(y, z)))
    age = f / 10 - (selected[-1] + 1)
    return len(calm), len(selected), age, levels


def classify(roll, pitch, zero):
    centered = wrap(roll - zero)
    flat = abs(pitch) <= 60
    if not np.all(flat[:21] & (abs(centered[:21]) <= 20)):
        return "out"
    for sign in (-1, 1):
        good = flat[21:] & (sign * centered[21:] >= 35)
        if sliding_window_view(good, 10).all(axis=1).any():
            return "bank"
    return "no"


def bounds(roll, pitch):
    """Exact breakpoints for the binary64 inputs, including isolated ties."""
    if classify(roll, pitch, 0) == "out":
        return "original out"
    values = [Fraction(float(x)) for x in roll]
    lo, hi = max(values[:21]) - 20, min(values[:21]) + 20
    cuts = {lo, hi}
    for r in values[21:]:
        for edge in (-180, -35, 35, 180):
            if lo <= r - edge <= hi:
                cuts.add(r - edge)

    def label(z):
        pos = neg = 0
        for r, p in zip(values[21:], pitch[21:]):
            x = wrap(r - z)
            pos = pos + 1 if abs(p) <= 60 and x >= 35 else 0
            neg = neg + 1 if abs(p) <= 60 and x <= -35 else 0
            if max(pos, neg) >= 10:
                return "bank"
        return "no"

    original = label(0)
    ordered = sorted(cuts)
    changes = [abs(c) for c in cuts if label(c) != original]
    for a, b in zip(ordered, ordered[1:]):
        if label((a + b) / 2) != original:
            changes.append(min(abs(a), abs(b)))
    flip = f"{float(min(changes)):.5f}" if changes else "none"
    possible = "bank,no" if changes else original
    return (f"[{float(lo):.5f},{float(hi):.5f}] labels={possible} "
            f"flip={flip} exit={float(min(-lo, hi)):.5f}")


def angles(vectors):
    norm = np.linalg.norm(vectors, axis=1)
    if np.any(norm == 0):
        raise ValueError("Zero vector")
    return (np.degrees(np.arctan2(vectors[:, 1], vectors[:, 2])),
            np.degrees(np.arcsin(np.clip(vectors[:, 0] / norm, -1, 1))))


def audit(path, row, start, end):
    mat = loadmat(path, variable_names=["fs", "p", "A", "Aw", "pitch", "roll"],
                  squeeze_me=True)
    if mat.pop("fs") != 10 or len(mat["p"]) < 10 * end:
        raise ValueError("Rate or coverage")
    p, a, aw, pitch, roll = (mat[k][10 * start:10 * end].astype(float)
                             for k in ("p", "A", "Aw", "pitch", "roll"))
    f = locate(p, row)
    if f - 300 < 600 or f + 111 >= len(p):
        raise ValueError("Window too short")
    if not all(np.isfinite(x).all() for x in (p, a, aw[:600], pitch, roll)):
        raise ValueError("Missing inputs")
    rotation, _, rank, _ = np.linalg.lstsq(a[:600], aw[:600], rcond=None)
    if rank != 3 or np.linalg.det(rotation) <= 0:
        raise ValueError("Bad conversion")
    v = a @ rotation
    r, t = angles(v)
    n, used, age, levels = reference(p, v, f)
    # Post-score prefix check, with the archived locator held fixed.
    stop = (f // 10 - 30) * 10
    if reference(p[:stop], v[:stop], f) != (n, used, age, levels):
        raise ValueError("Levels depend on later samples")
    c, s = np.cos(np.radians(10)), np.sin(np.radians(10))
    planted = v @ np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
    rp, tp = angles(planted)
    planted_levels = reference(p, planted, f)[-1]
    print(f"{path.name} f={f + 10 * start} pauses={used}/{n} age={age:.1f}s")
    print("zeros", *(f"{x:.5f}" for x in levels),
          f"shift={wrap(levels[2]-levels[1]):.5f}")
    print("planted", *(f"{x:.5f}" for x in planted_levels))
    for delay in (0, -150):
        print(f"shift={delay} prior={wrap(r[f+delay-1]-r[f+delay-20]):.5f}")
        for offset in (10, 11):
            q = f + delay + offset
            w = slice(q - 20, q + 101)
            error = max(abs(wrap(r[w] - np.degrees(roll[w]))).max(),
                        abs(t[w] - np.degrees(pitch[w])).max())
            if not np.isfinite(error) or error > .01:
                raise ValueError("Frame mismatch")
            results = [classify(r[w], t[w], z) for z in [0, *levels]]
            test = [classify(rp[w], tp[w], z) for z in planted_levels]
            print(f"q={q+10*start}", *results, f"plant={test == results[1:]}",
                  f"error={error:.2g}", bounds(r[w], t[w]))


def main(folder):
    verify(CONTEXT, "dbd6385981db117d575a95a392780383fd48b57b8f88bed53fe865ec57a45eda")
    with CONTEXT.open() as stream:
        rows = {int(r["row"]): r for r in csv.DictReader(stream)}
    pins = {name: h for h, name in (line.split() for line in
            (ROOT / "inputs.sha256").read_text().splitlines() if "  S06/" in line)}
    for tag, line, start, end in CASES:
        path = folder / (tag + "prh10.mat")
        verify(path, pins["S06/" + path.name])
        try:
            audit(path, rows[line], start, end)
        except ValueError as exc:
            print(tag, "withhold:", exc)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
