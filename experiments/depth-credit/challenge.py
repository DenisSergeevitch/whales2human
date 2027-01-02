"""Adversarial assignment of step signs, unknown starting depths and tag scales."""

import argparse
import csv
import hashlib
import sys
from datetime import datetime, timedelta
from itertools import islice
from math import fsum, isclose, isfinite, sqrt
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from audit import EX, avg, eligible, fmt, gain, load, stress, weights

CAPS = {
    "6965854a": 14400,
    "7999363d": 19800,
    "3c6b030a": 14040,
    "f64bed83": 32400,
    "da23d6e1": 28080,
}


def pieces(raw, cap):
    segment = []
    prev = None
    for r in islice(raw, cap):
        t = datetime.fromisoformat(r["time"]) if r["time"] else None
        z = float(r["depth"] or "nan")
        valid = t is not None and isfinite(z)
        if segment and (not valid or t - prev != timedelta(seconds=1)):
            yield segment
            segment = []
        if valid:
            segment.append(z)
        prev = t
    if segment:
        yield segment


def windows(chunks):
    count = 0
    change = span = 0.0
    for z in chunks:
        for i in range(len(z) - 119):
            both = z[i : i + 120]
            count += 1
            change = max(change, abs(fsum(both[:60]) - fsum(both[60:])) / 60)
            span = max(span, max(both) - min(both))
    return count, change, span


def japan(folder):
    results = {}
    manifest = EX / "dive-transfer/inputs.sha256"
    for line in manifest.read_text().splitlines():
        digest, name = line.split()
        path = folder / name
        k = name[:8]
        if hashlib.sha256(path.read_bytes()).hexdigest() != digest or k in results:
            raise ValueError(k)
        with path.open(newline="") as instream:
            chunks = list(pieces(csv.DictReader(instream), CAPS[k]))
        n, a, b = windows(chunks)
        print(
            k,
            "finite pieces windows max-mean max-range",
            sum(map(len, chunks)),
            len(chunks),
            n,
            fmt(a, b),
        )
        if not n:
            raise ValueError(k)
        results[k] = (a, b)
    if results.keys() != CAPS.keys():
        raise ValueError("incomplete tag set")
    return [max(v) for v in zip(*results.values())]


def minratio(rows, refuse=False):
    # Minimize a ratio of weighted sums, not a sum of row ratios.
    opts = []
    for r, w in zip(rows, weights(rows), strict=True):
        if refuse and r.x is None:
            a = w * min(0.0, gain(r.H, r.P, r.y))
            opts.append([(a, w * (r.H - r.y) ** 2, r.y)] * 2)
            continue
        opts.append(
            [
                (w * gain(r.H, r.P, z), w * (r.H - z) ** 2, z)
                for z in (r.y, 2 * r.x - r.y)
            ]
        )
    if fsum(min(b, d) for (_, b, _), (_, d, _) in opts) <= 0:
        raise ValueError("undefined ratio for some assignment")

    def margin(q):
        return fsum(min(a - q * b, c - q * d) for (a, b, _), (c, d, _) in opts)

    lo, hi = -1.0, 1.0
    while margin(lo) < 0:
        lo *= 2
    while margin(hi) > 0:
        hi *= 2
    for _ in range(60):
        mid = (lo + hi) / 2
        if margin(mid) > 0:
            lo = mid
        else:
            hi = mid
    q = (lo + hi) / 2
    return q, [x if a - q * b <= c - q * d else y for (a, b, x), (c, d, y) in opts]


def ratio_check(rows):
    q, zs = minratio(rows)
    w = weights(rows)
    h, p = [
        fsum(a * (getattr(r, k) - z) ** 2 for a, r, z in zip(w, rows, zs, strict=True))
        for k in "HP"
    ]
    if not isclose(q, 1 - p / h, abs_tol=1e-10):
        raise ValueError("wrong witness")
    print(
        "min percent, H P MSE, flipped",
        fmt(q * 100, h, p),
        sum(z != r.y for r, z in zip(rows, zs, strict=True)),
    )
    omit = [
        (100 * minratio([r for r in rows if r.block != b])[0], b)
        for b in sorted({r.block for r in rows})
    ]
    for q, b in [min(omit), max(omit)]:
        print("omit", b, fmt(q))


def envelope(ws, coeffs):
    return (
        fsum(w * abs(a) for w, a in zip(ws, coeffs, strict=True)),
        sqrt(fsum(ws) * fsum(w * a * a for w, a in zip(ws, coeffs, strict=True))),
    )


def main(path, folder):
    rows = [r for r, _ in load(path)]
    obs = [r for r in rows if r.y is not None]
    paired = eligible(rows)
    anchored = [r for r in rows if r.x is not None]
    h = avg(obs, lambda r: (r.H - r.y) ** 2)
    g = avg(obs, lambda r: gain(r.H, r.P, r.y))
    if (len(rows), len(obs), len(paired), round(100 * g / h, 2)) != (
        3583,
        2085,
        1898,
        23.65,
    ):
        raise ValueError("wrong cohort")
    ratio_check(paired)
    missing = [
        (w, 2 * (r.P - r.H), r.y)
        for r, w in zip(obs, weights(obs), strict=True)
        if r.x is None
    ]
    w, a, _ = zip(*missing)
    known = avg(obs, lambda r: 0 if r.x is None else 2 * (r.P - r.H) * (r.y - r.x))
    u, v = envelope(w, a)
    print("scored H MSE, gain, known step, known pp", fmt(h, g, known, 100 * known / h))
    print("missing x mass, cap slope, RMS slope", fmt(fsum(w), u, v))
    for label, target in [("five", 0.05 * h), ("all", g)]:
        print(
            label,
            "minimum cap and RMS",
            fmt(max(0, target - known) / u, max(0, target - known) / v),
        )
    print(
        "step pp with missing x in [0,1500]",
        fmt(
            *[
                100
                * (known + fsum(w * fn(a * y, a * (y - 1500)) for w, a, y in missing))
                / h
                for fn in (min, max)
            ]
        ),
    )
    _, center, _, _ = stress(anchored)
    loss = avg(anchored, lambda r: 2 * abs(r.P - r.H) if r.y is None else 0)
    print("anchored center, cap slope", fmt(center, loss))
    caps = {"Blake": max(abs(r.y - r.x) for r in paired)}
    if folder is not None:
        caps["mean"], caps["span"] = japan(folder)
    print("cap, measured exceptions, step min/max pp (2085), min gain m2 (2423)")
    for k, c in caps.items():
        print(
            k,
            fmt(c),
            sum(abs(r.y - r.x) > c for r in paired),
            fmt(
                100 * (known - u * c) / h, 100 * (known + u * c) / h, center - loss * c
            ),
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("issued", type=Path)
    parser.add_argument("japan", type=Path, nargs="?")
    args = parser.parse_args()
    main(args.issued, args.japan)
