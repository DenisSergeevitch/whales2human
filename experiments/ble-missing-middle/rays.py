"""T-3326. A necessary angle test with unknown array attitude and two mirror branches."""

import csv
import math
import runpy
import sys
from fractions import Fraction
from pathlib import Path

import numpy as np
import soundfile as sf

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import mobile

FS = 256000
V = 15
WIDTH, HEIGHT = 0.513, math.hypot(0.215, 0.3029)
SIDE = math.hypot(WIDTH / 2, HEIGHT)
BASES = np.array([WIDTH, SIDE, SIDE])
TIMES = tuple(map(Fraction, ("37.9202890625", "37.92864453125")))


def norm_range(box):
    lo, hi = box.T
    nearest = np.maximum(0, np.maximum(lo, -hi))
    return np.linalg.norm(nearest), np.linalg.norm(np.maximum(abs(lo), abs(hi)))


def projected(lag, c, r, e):
    """Enclose the in-plane part of the direction to the source from H0."""
    length = c * np.array(lag) / FS
    if abs(length[0] - length[1] + length[2]) > 3 * e:
        return None
    tol = e + V * BASES / (c - V)
    lower = np.maximum(length - tol, -BASES)
    upper = np.minimum(length + tol, BASES)
    if np.any(lower > upper):
        return None
    dots = np.column_stack((-upper, -lower + BASES**2 / (2 * r)))
    x = dots[0] / WIDTH
    y = (dots[1] - dots[0, ::-1] / 2) / HEIGHT
    box = np.array([x, y])
    if norm_range(box)[0] > 1:
        return None
    return np.clip(box, -1, 1)


def required(gap, c, h, r, ms):
    p = max(0, gap - 2 * ms / 1000) * (c - V)
    depth = p * (2 * r + p) / (4 * h)
    if p > 2 * h:
        return p, depth, None, None
    mid = r + p / 2
    sin2 = (p / (2 * h)) ** 2 * (mid**2 - h**2) / (r * (r + p))
    sin2 = max(0, min(1, sin2))
    return p, depth, 2 * math.degrees(math.asin(math.sqrt(sin2))), 2 * math.sqrt(1 - sin2)


def bounds(boxes, drift):
    """Both roots allowed. Then both on the same side of the array."""
    tangent = norm_range(boxes[0] + boxes[1])[0]
    normal = sum(math.sqrt(max(0, 1 - norm_range(x)[1] ** 2)) for x in boxes)
    return tuple(max(0, v - drift) for v in (tangent, math.hypot(tangent, normal)))


def report(name, gap, lags, c=1541, h=5, r=10, ms=1, e=0.02, turn=2):
    p, depth, angle, limit = required(gap, c, h, r, ms)
    print(f"{name:10s} {1000 * gap:7.4f} {p:7.4f} {depth:7.3f}", end=" ")
    if angle is None:
        print("delay alone")
        return
    move = math.asin(V * (gap + 2 * ms / 1000) / (r + p))
    drift = 2 * math.sin((math.radians(turn) + move) / 2)
    print(f"{angle:7.3f} {limit:.4f} {drift:.4f}", end="")
    for values in lags.values():
        boxes = [projected(x, c, r, e) for x in values]
        if any(x is None for x in boxes):
            print("  ---- / ----", end="")
            continue
        x, y = bounds(boxes, drift)
        print(f"  {x:.4f}/{y:.4f}", end="")
    print()


def third_baseline(lags, gap):
    c, r = 1541, 10
    p, _, _, cap = required(gap, c, 5, r, 1)
    move = math.asin(V * (gap + 0.002) / (r + p))
    drift = 2 * math.sin((math.radians(2) + move) / 2)
    print("Using 04 and 14, lower bound on sum, then upper angle in degrees")
    for e in (0.02, 0.05, 0.1):
        for name in ("table", "5k"):
            y = 0.0
            for _, b, d in lags[name]:
                loss = e + V * (SIDE + WIDTH / 2) / (c - V) + WIDTH**2 / (4 * r)
                y += (-(b + d) * c / (2 * FS) - loss) / HEIGHT
            lo = max(0, y - drift)
            print(f"{e:.2f} {name:5s} {lo:.5f} {2 * math.degrees(math.acos(lo / 2)):.3f} above cap {lo > cap}")


def correlations(x, t, width):
    # Every integer lag pair has exact closure. Apply the remaining tests in score order.
    grid = np.arange(-100, 101)

    def windows(channel):
        w = x[channel, t + grid[:, None] + np.arange(-width // 2, width // 2)]
        w -= np.mean(w, axis=1, keepdims=True)
        return w / np.linalg.norm(w, axis=1, keepdims=True)

    a = windows(0)[100]
    b, d = windows(1), windows(2)
    return ((b @ a)[:, None] + (d @ a)[None, :] + b @ d.T) / 3


def candidates(x, t, width):
    grid = np.arange(-100, 101)
    score = correlations(x, t, width)
    best = None
    fits = []
    for n in np.argsort(-score.ravel(), kind="stable"):
        v = score.ravel()[n]
        if best is not None and v < best - 0.1:
            break
        j, k = (int(grid[m]) for m in np.unravel_index(n, score.shape))
        box = projected((j, k, k - j), 1541, 10, 0.02)
        if box is None:
            continue
        best = v if best is None else best
        fits.append((v, j, k, box))
    return fits


def competitors(x, cutoff, peaks, gap):
    p, _, _, limit = required(gap, 1541, 5, 10, 1)
    drift = 2 * math.sin((math.radians(2) + math.asin(V * (gap + 0.002) / (10 + p))) / 2)
    print("near peaks: Hz width margin then (best j k score n) twice, lower sum, above cap")
    for width in (512, 256):
        sets = [candidates(x, t, width) for t in peaks]
        for margin in (0.05, 0.10) if width == 512 else (0.05,):
            boxes = []
            text = []
            for fits in sets:
                best, j, k, _ = fits[0]
                keep = np.stack([z[3] for z in fits if z[0] >= best - margin])
                boxes.append(np.column_stack((keep[:, :, 0].min(axis=0), keep[:, :, 1].max(axis=0))))
                text.append(f"{j:3d} {k:3d} {best:.5f} {len(keep):4d}")
            lo = bounds(boxes, drift)[0]
            print(f"{cutoff} {width} {margin:.2f}  {'  '.join(text)}  {lo:.5f} {lo > limit}")


def source(root, filename):
    pins = {}
    for file in ("sparring-raw.sha256", "optical-times/inputs.sha256"):
        for line in (HERE.parent / file).read_text().splitlines():
            sha, name = line.split()
            pins[Path(name).name] = sha
    return mobile.check(root / filename, pins[filename])


def measurements(root):

    with source(root, "localization_optical_dataset.csv").open() as f:
        rows = [z for z in csv.DictReader(f) if int(z["session_id"]) == 81356 and z["T_H0_clust"]]
    records = []
    for t in TIMES:
        (row,) = [z for z in rows if Fraction(z["T_H0_clust"]) == t]
        records.append(row)
    assert [z["final_ID"] for z in records] == ["Ali", "Daren"]
    lags = {"table": np.array([[float(z[f"B{k}_samples"]) for k in ("01", "02", "12")] for z in records])}
    wav = source(root, "20230504_081356UTC_V12.wav")
    with sf.SoundFile(wav) as audio:
        gaps = [float(TIMES[1] - TIMES[0])]
        for onset in (False, True):
            a, b = [mobile.point(audio, t, onset=onset) for t in TIMES]
            gaps.append(b - a)
            if not onset:
                peaks = [round(t * FS) for t in (a, b)]
    audit = runpy.run_path(str(HERE.parent / "optical-times/audit.py"))
    loc = audit["samples"](records, "T_H0_loc")
    for cutoff in (3000, 4000, 5000):
        x = audit["pressure"](wav, cutoff)
        full = audit["delays"](x, loc)[0]
        if cutoff == 3000:
            print(
                "largest absolute 3 kHz replay difference under 1e-6 samples", np.max(abs(full - lags["table"])) < 1e-6
            )
            assert np.allclose(lags["table"], full, rtol=0, atol=1e-6)
        elif cutoff == 4000:
            lags["4k"] = full
        else:
            lags["5k"] = full
            cut = np.zeros_like(full)
            for i, t in enumerate(loc):
                snippet = x[:, t - 500 : t + 1548].copy()
                snippet[:, 1024:] = 0
                cut[i] = audit["delays"](snippet, np.array([500]))[0][0]
            lags["short"] = cut
        competitors(x, cutoff, peaks, gaps[1])
        del x
    return gaps, {k: lags[k] for k in ("table", "5k", "4k", "short")}


def main(root):
    (manual, gap, crossing), lags = measurements(root)
    print("Signed lag samples on 01 04 14, direct candidate then later arrival, and closure in cm")
    for k, values in lags.items():
        for a, b, d in values:
            print(f"{k:5s} {a:9.4f} {b:9.4f} {d:9.4f} {abs(a - b + d) * 154100 / FS:.4f}")
    print("case, gap ms, P m, min z m, min angle deg, sum cap, drift, lower sums (free/same side) in table 5k 4k short")
    for label, kwargs in [
        ("main", {}),
        ("e1cm", {"e": 0.01}),
        ("e5cm", {"e": 0.05}),
        ("e10cm", {"e": 0.10}),
        ("R5m", {"r": 5}),
        ("turn10", {"turn": 10}),
        ("ms1.5", {"ms": 1.5}),
        ("stress", {"h": 6, "c": 1400, "ms": 2}),
    ]:
        report(label, gap, lags, **kwargs)
    report("crossing", crossing, lags)
    report("manual", manual, lags)
    third_baseline(lags, gap)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
