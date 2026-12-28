"""T-3326. At every supported H0 time, allow all competitive intersensor alignments."""

import math
import sys
from functools import lru_cache
from pathlib import Path

import numpy as np
import soundfile as sf

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from mirror import PRIMARY, C, filtered, read
from rays import FS, HEIGHT, SIDE, TIMES, WIDTH, V, correlations, projected

R = 10
MARGINS = (0.05, 0.10)


def levels(audio, peaks):
    start = peaks[0] - 4000
    x = sf.read(audio, start=start, frames=int(peaks[1] - start + 4000), always_2d=True)[0][:, 0]
    en = np.convolve(np.diff(x) ** 2, np.ones(128), mode="same")
    offsets = np.arange(-800, 801)
    signal = []
    wide = []
    for t, p in zip(TIMES, peaks):
        m = round(t * FS) - start - 1
        bg = np.median(np.r_[en[m - 1792 : m - 768], en[m + 768 : m + 1792]])
        signal.append(en[p - start - 1 + offsets] / bg)
        wide.append(start + 1 + m - 768 + np.argmax(en[m - 768 : m + 769]))
    print("Wide +/-3 ms peaks", *wide, "gap ms", 1000 * (wide[1] - wide[0]) / FS)
    return peaks[:, None] + offsets, np.array(signal), np.array(wide)


@lru_cache(None)
def projections(e):
    # Precompute the signal-independent grid, keeping closure and both possible signs.
    idx, edges = [], []
    angles = np.deg2rad(np.arange(0, 181, 5))
    cos, sin = np.cos(angles), np.sin(angles)
    cos[18] = 0
    sin[[0, 36]] = 0
    loss = e + V * (SIDE + WIDTH / 2) / (C - V) + WIDTH**2 / (4 * R)
    for j in range(-100, 101):
        for k in range(-100, 101):
            box = projected((j, k, k - j), C, R, e)
            if box is None:
                continue
            y = (-(k - j / 2) * C / FS - loss) / HEIGHT
            idx.append((j + 100) * 201 + k + 100)
            edges.append(np.where(cos >= 0, box[0, 0], box[0, 1]) * cos + max(y, box[1, 0]) * sin)
    return np.array(idx), np.array(edges)


def screen(label, a, b, lookup):
    gap = b - a
    excess = (gap - 1) * (C - V) / FS
    squares = (excess / 10) ** 2 * (1 + (excess**2 - 100) / (4 * R * (R + excess)))
    allowed = 2 * np.sqrt(1 - np.clip(squares, 0, 1))
    drift = 2 * np.sin((math.radians(2) + np.arcsin(V * (gap + 1) / (FS * (R + excess)))) / 2)
    p, q = [np.stack([lookup[t] for t in s]) for s in (a, b)]
    y1, y2 = p[:, 18], q[:, 18]
    margin = y1 + y2 - drift - allowed
    j = np.argmin(margin)
    y = np.clip(y2, -0.3029 / HEIGHT, 1)
    up = (-0.3029 * y + 0.215 * np.sqrt(1 - y * y)) / HEIGHT
    tilt = np.maximum(0, np.arccos(np.clip(up, -1, 1)) - np.arccos(excess / 10))
    full = np.max(p + q, axis=1) - drift - allowed
    assert np.all(full >= margin - 1e-12)
    print(
        label,
        len(a),
        np.sum(margin <= 0),
        f"{margin[j]:+.5f}",
        int(a[j]),
        int(b[j]),
        f"{np.degrees(min(tilt)):.2f}",
        np.sum(full <= 0),
        f"{min(full):+.5f}",
        int(a[np.argmin(full)]),
        int(b[np.argmin(full)]),
    )
    return list(zip(a[full <= 0], b[full <= 0], (allowed + drift)[full <= 0]))


def local_grid(start, waves, pair):
    """Apply the nested-window test without fixing the range or requiring an exact fit."""
    a, b = pair
    idx, edges = projections(0.02)
    rules = {}

    def deficit(t, width):
        cc = np.stack([correlations(x, t - start, width).ravel()[idx] for x in waves.values()])
        return cc.max(axis=1, keepdims=True) - cc

    for t in sorted(set(a) | set(b)):
        short = deficit(t, 128)
        all_widths = np.stack((short, deficit(t, 256), deficit(t, 512)))
        # Require the same pair of time lags. Either hold the cutoff across widths or release it.
        for rule, loss in (
            ("128", short.min(axis=0)),
            ("same", all_widths.max(axis=0).min(axis=0)),
            ("mix", all_widths.min(axis=1).max(axis=0)),
        ):
            for slack in MARGINS:
                table = rules.setdefault(f"{rule} {slack:.2f}", {})
                allowed = loss <= slack
                if allowed.any():
                    table[t] = edges[allowed].min(axis=0)
    print("Wide peaks, local grid. Rule, unsupported. Following rows use the earlier angle columns.")
    for name, table in rules.items():
        valid = np.isin(a, list(table)) & np.isin(b, list(table))
        print(name, np.sum(~valid))
        if valid.any():
            screen(name, a[valid], b[valid], table)


def run(audio, peaks):
    t, power, wide = levels(audio, peaks)

    def times(half, minimum, centres=peaks):
        a, b = [times[(abs(times - peak) <= half) & (en >= minimum)] for peak, times, en in zip(centres, t, power)]
        gap = b[None, :] - a[:, None]
        i, j = np.where((gap > 0) & ((gap - 1) * (C - V) <= 10 * FS))
        return a[i], b[j]

    standard = times(256, 16)
    panels = [
        ("main", standard, 512, 0.05, 0.02),
        ("near10", standard, 512, 0.10, 0.02),
        ("short", standard, 256, 0.05, 0.02),
        ("quiet", times(256, 4), 512, 0.05, 0.02),
        ("wide", times(384, 16), 512, 0.05, 0.02),
        ("e5cm", standard, 512, 0.05, 0.05),
    ]
    extra = [
        ("both", standard, 0, 0.05, 0.02),
        ("both10", standard, 0, 0.10, 0.02),
        ("stress", times(384, 4), 0, 0.10, 0.05),
        ("all", times(256, 0), 512, 0.05, 0.02),
        ("new", times(256, 16, wide), 512, 0.05, 0.02),
    ]
    for name, pair, _, _, _ in panels + extra:
        a, b = pair
        assert len(a) > 0
        print(
            name,
            "exact times",
            (sum((b - a) * (C - V) <= 10 * FS)),
            "with rounding",
            len(a),
            "distinct",
            len(set(a)),
            len(set(b)),
            "min gap",
            min(b - a),
        )
    print("Hz rule pairs y-nonpositive min-margin A B min-tilt-degrees then 37-axis nonpositive min-margin A B")
    union = {}
    remaining = []
    start = peaks[0] - 4000
    waves = {}
    for cut in (3000, 4000, 5000):
        x = filtered(audio, PRIMARY, cut)[:, start : peaks[1] + 4000].copy()
        waves[cut] = x

        @lru_cache(None)
        def values(time, width, signal=x):
            score = correlations(signal, time - start, width).ravel()
            if not np.all(np.isfinite(score)):
                raise ValueError("invalid candidate score")
            minima = {}
            for e in (0.02, 0.05):
                idx, y = projections(e)
                quality = score[idx]
                top = quality.max()
                for margin in MARGINS:
                    minima[e, margin] = y[quality >= top - margin].min(axis=0)
            return minima

        for label, (a, b), width, slack, e in panels + extra:
            combined = union.setdefault(label, {})
            lookup = {}
            for k in set(a) | set(b):
                lookup[k] = np.minimum.reduce([values(k, w)[e, slack] for w in ([width] if width else [256, 512])])
                combined[k] = np.minimum(combined.get(k, np.inf), lookup[k])
            if any(label == row[0] for row in panels):
                screen(f"{cut} {label:6s}", a, b, lookup)
        values.cache_clear()
        del x
    for label, (a, b), *rest in panels + extra:
        opened = screen(f"any  {label:6s}", a, b, union[label])
        if label == "both10":
            remaining = opened
    from alternate import check

    check(audio, start, waves, wide, remaining, projections(0.02))
    local_grid(start, waves, times(256, 16, wide))


if __name__ == "__main__":
    _, _, audio, peaks = read(Path(sys.argv[1]))
    run(audio, peaks)
