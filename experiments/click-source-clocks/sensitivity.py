"""Mask-preserving stresses on the three fitted arrival-difference lines."""

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from clocks import anchors, winning

from records import EPS, calls, continuous, regular, verify, windows


def residual(points, bins, t, d):
    if len(set(bins)) < 2:
        return None
    t0, y0 = np.median(points[bins == min(bins)], axis=0)
    t1, y1 = np.median(points[bins == max(bins)], axis=0)
    rate = (y1 - y0) / (t1 - t0)
    if abs(rate) > 50e-6:
        return None
    return d - y0 - (t - t0) * rate


def phases(times):
    # Crossing an anchor's remainder moves it one bin to the left.
    base = times // 300
    yield base
    seen = {tuple(np.diff(base))}
    for v in np.unique(times % 300):
        b = base - (times % 300 <= v)
        key = tuple(np.diff(b))
        if key not in seen:
            seen.add(key)
            yield b


def offsets(r):
    """All additions to predicted delay leaving every residual within 10 ms."""
    lo, hi = r.max() - 0.01, r.min() + 0.01
    if lo > hi:
        return None
    return lo, hi, (r < lo - EPS) | (r > hi + EPS)


def report(name, results, credits):
    valid = [r for r in results if r is not None]
    print(" ", name, f"{len(valid)}/{len(results)} fits")
    if not valid:
        return
    r = np.stack(valid)
    for label, q in (("median", np.median(abs(r), axis=1)), ("worst", np.max(abs(r), axis=1))):
        print(f"    {label}_ms {q.min() * 1000:.3f}..{q.max() * 1000:.3f}")
    print(
        "    within every valid 10/100ms",
        *(np.all(abs(r) <= q + EPS, axis=0).sum() for q in (0.01, 0.1)),
    )
    score = []
    for q in (0.0, 0.002, 0.005):
        first = np.all(r < -q - EPS, axis=0)
        second = np.all(r > q + EPS, axis=0)
        ok = (first & (credits == 0)) | (second & (credits == 1))
        n = ((first | second) & (credits >= 0)).sum()
        score.append(f"{ok.sum()}/{n}")
    print("    same earlier wins/decisions 0/2/5ms", *score)


def main(root):
    verify(root)
    data, marks = calls(root)
    w = {k: continuous(k, windows(k, t, marks[k], 8)) for k, t in regular(root) if k[:3] != "078"}
    for (a, b), calls_here in sorted(data.items()):
        if a not in w:
            continue
        p = winning(anchors(w[a], w[b])[1])
        bins = p[:, 0] // 300
        t = np.array([np.median(continuous(a, e.times[0])) for e in calls_here])
        d = np.array(
            [np.median(continuous(a, e.times[0]) - continuous(b, e.times[1])) for e in calls_here]
        )
        side = np.array([-1 if e.side is None else e.side for e in calls_here])
        print(a, b, len(t), "clock", sum(side >= 0), "credited")
        episode = np.r_[0, np.cumsum(np.diff(p[:, 0]) > 60 + EPS)]
        drops = []
        for i in np.unique(episode):
            chosen = p[episode == i, 0]
            print(
                f"  episode {i + 1} n={len(chosen)} first/last_s={chosen[0]:.3f}/{chosen[-1]:.3f}"
            )
            keep = episode != i
            drops.append(residual(p[keep], bins[keep], t, d))
        report("origins", [residual(p, g, t, d) for g in phases(p[:, 0])], side)
        report("drop episode", drops, side)
        r = residual(p, bins, t, d)
        allowed = offsets(r)
        if allowed is not None:
            lo, hi, fixed = allowed
            forced = fixed & (side >= 0)
            print(
                f"  equivalent offsets ms [{lo * 1000:+.4f},{hi * 1000:+.4f}] forced {forced.sum()}/{sum(side >= 0)}"
            )
        else:
            print("  no constant addition")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
