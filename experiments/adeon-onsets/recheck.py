"""Retrospective waveform audit only. No changes to decisions or denominators.

python recheck.py AUDIO_DIR examples.csv > review.csv
python recheck.py --selftest
CSV or TSV header: file,event,role,track,order,t. One 10-peak sequence per
(file,event,role,track), order 0..9, t in channel-1 seconds from FLAC start.
Each output row summarizes one sequence. Positions in masks start at 0. A
reconfirmed pattern is purely local and does not check the refractory period.
Median directions can refer to different times. A lag match and an extra
peak are ambiguity warnings. Neither establishes the origin of a sound.
"""

import csv
import itertools
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.signal import find_peaks, resample_poly

FS = 16000
I, J = np.array(list(itertools.combinations(range(4), 2))).T
G = np.eye(4)[J] - np.eye(4)[I]  # pair lag = t[j] - t[i]
FIT = np.linalg.pinv(G)
AXES = np.eye(4)[2] - np.eye(4)[[1, 3, 0]]  # Ch3 corner, x/y/z


def angle(x):
    return np.degrees(np.arccos(np.clip(x, -1.0, 1.0)))


def measure(x, peaks):
    """Signed ordinary correlations of first differences. No fitted array parameters."""
    # 6 ms around the target, gently taper both ends to reduce edge artifacts.
    windows = x[peaks[:, None] + np.arange(-48, 48)]
    windows *= np.minimum(1.0, np.hanning(96) * 4)[None, :, None]
    windows /= np.maximum(1.0e-15, np.linalg.norm(windows, axis=1, keepdims=True))
    curves = np.array(
        [[np.correlate(w[:, j], w[:, i], "full")[71:120] for i, j in zip(I, J)] for w in windows]
    )
    # Recover sub-sample delays on the correlation curve, then check all six pairs.
    scores = resample_poly(curves, 8, 1, axis=-1)[:, :, 120:265]
    lag = (scores.argmax(axis=2) - 72) / 8
    arrivals = lag @ FIT.T
    residual = abs(lag - arrivals @ G.T).max(axis=1)
    q = scores.max(axis=2).min(axis=1)
    ray = arrivals @ AXES.T
    radius = np.linalg.norm(ray, axis=1)
    good = (q >= 0.42) & (residual <= 0.50) & (radius >= 4.4) & (radius <= 6.2)
    return good, ray / np.maximum(radius[:, None], 1.0e-15), q, residual, ray


def mirror(t, times, rays, u):
    """Most repeats of a distinct direction at similar lag. A warning, not proof."""
    ix, k = np.where(
        (np.abs(times[:, None] - t) <= 0.55) & ((rays @ u)[:, None] < np.cos(np.deg2rad(12)))
    )
    delays = times[ix] - t[k]
    best = 0, 0.0
    for i, d in zip(ix, delays):
        match = (abs(delays - d) <= 0.012) & (rays[ix] @ rays[i] >= np.cos(np.deg2rad(8)))
        # Require distinct reference and secondary peaks.
        n = min(len(set(k[match])), len(set(ix[match])))
        if n > best[0]:
            best = n, d
    return best[0], round(1000 * best[1], 2) if best[0] >= 3 else ""


def pattern(t):
    """Check the nine intervals after independently centering each peak."""
    gaps = np.diff(t)
    b, r = gaps[:6], gaps[6:]
    lo, m, hi = np.quantile(b, [0.25, 0.5, 0.75])
    return int(
        0.4 <= m <= 1.5
        and hi - lo <= 0.35 * m
        and b.min() >= 0.55 * m
        and b.max() <= 1.65 * m
        and r.min() >= 0.06
        and r.max() <= 0.85 * m
        and r.mean() <= 0.72 * m
    )


def review(path, t):
    lo = max(0, round((t[0] - 0.56) * FS))
    raw, rate = sf.read(path, start=lo, stop=round((t[-1] + 0.56) * FS))
    if rate != FS or raw.shape[1] != 4:
        raise ValueError(path)
    idx = np.rint(t * FS).astype(int) - lo
    x = np.diff(raw, axis=0)
    if idx[0] < 72 or idx[-1] + 72 > len(x):
        raise ValueError("Target too close to file edge")
    a = abs(x[:, 0])
    peak = idx + a[idx[:, None] + np.arange(-24, 25)].argmax(axis=1) - 24
    fresh = (peak + lo + 0.5) / FS
    good, rays, q, err, lag = measure(x, peak)
    out = {
        "max_shift_ms": round(float(abs(fresh - t).max() * 1000), 3),
        "pattern": pattern(fresh),
        "physical": int(good.sum()),
        "weak_or_inconsistent": " ".join(map(str, np.flatnonzero(~good))),
        "min_r": round(float(q.min()), 3),
        "max_fit_samples": round(float(err.max()), 3),
        "clipped": int(np.any(abs(raw) >= 0.999)),
    }
    if good.sum() < 3:
        return out, None
    u = np.median(rays[good], axis=0)
    u /= np.linalg.norm(u)
    apart = angle(rays @ u)
    stable = good & (apart <= 8.0)
    out.update(
        stable=int(stable.sum()),
        off_axis=" ".join(map(str, np.flatnonzero(good & ~stable))),
        max_deg=round(float(apart[good].max()), 2),
        xyz_samples=" ".join(f"{v:.3f}" for v in np.median(lag[good], axis=0)),
    )
    # Independent sweep for prominent extra arrivals. Nearby pulses can be
    # internal reflections of one click. Search outside 20 ms of every mark.
    p = find_peaks(a, height=6 * np.median(a) / 0.67449, distance=round(0.012 * FS))[0]
    p = p[(p >= 48) & (p + 48 <= len(x)) & (abs(p[:, None] - idx).min(axis=1) > 0.020 * FS)]
    if len(p):
        ok, extra, *_ = measure(x, p)
        times = (p[ok] + lo) / FS
        dirs = extra[ok]
        miss = times[(times > t[0]) & (times < t[-1]) & (angle(dirs @ u) <= 8.0)]
        repeat, ms = mirror(t, times, dirs, u)
    else:
        miss, repeat, ms = [], 0, ""
    out.update(
        extra_same=len(miss),
        first_extra_s=round(float(miss[0]), 5) if len(miss) else "",
        repeats=repeat,
        signed_lag_ms=ms,
    )
    return out, u


def main(root, path):
    batches = defaultdict(dict)
    keys = ["file", "event", "role", "track"]
    with path.open(newline="") as f:
        delim = "\t" if "\t" in f.readline() else ","
        f.seek(0)
        for row in csv.DictReader(f, delimiter=delim):
            group = batches[tuple(row[k] for k in keys)]
            i = int(row["order"])
            if i in group:
                raise ValueError("Duplicate order")
            group[i] = float(row["t"])
    writer = csv.DictWriter(
        sys.stdout,
        fieldnames=keys
        + [
            "max_shift_ms",
            "pattern",
            "physical",
            "weak_or_inconsistent",
            "min_r",
            "max_fit_samples",
            "clipped",
            "stable",
            "off_axis",
            "max_deg",
            "xyz_samples",
            "extra_same",
            "first_extra_s",
            "repeats",
            "signed_lag_ms",
            "pair_deg",
        ],
        lineterminator="\n",
    )
    writer.writeheader()
    results = {}
    for key, marks in batches.items():
        t = np.array([marks[i] for i in range(10)])
        if len(marks) != 10 or not np.all(np.diff(t) > 0):
            raise ValueError(key)
        results[key] = review(root / Path(key[0]).name, t)
    for key, (out, u) in results.items():
        angles = [
            angle(u @ v)
            for other, (_, v) in results.items()
            if key[:2] == other[:2] and key[2] != other[2] and u is not None and v is not None
        ]
        if angles:
            out["pair_deg"] = round(float(min(angles)), 2)
        writer.writerow(dict(zip(keys, key), **out))


def selftest():
    """Two orthogonal rays with a 223 ms copy. Omit one peak from the marks."""
    from tempfile import TemporaryDirectory

    t = np.r_[1 + 0.6 * np.arange(7), 4.91, 5.22, 5.53]
    rng = np.random.default_rng(34)
    x = rng.normal(0.0, 0.001, (8 * FS, 4))
    for stamp in [*t, 1.30]:
        pulse = 0.12 * rng.normal(size=40) * np.hanning(40)
        for delay, offsets in [(0.0, [0, -5, 0, 0]), (0.223, [0, 0, 0, -5])]:
            if delay and stamp == 1.30:
                continue
            for channel, offset in enumerate(offsets):
                k = round((stamp + delay) * FS) + offset - 20
                x[k : k + 40, channel] += pulse
    with TemporaryDirectory() as root:
        path = Path(root) / "copy.flac"
        sf.write(path, x, FS, subtype="PCM_24")
        a, u = review(path, t)
        b, v = review(path, t + 0.223)
    assert a["stable"] == b["stable"] == a["repeats"] == b["repeats"] == 10
    assert abs(a["signed_lag_ms"] - 223.0) < 2 and abs(b["signed_lag_ms"] + 223.0) < 2
    assert a["extra_same"] == 1 and b["extra_same"] == 0 and abs(angle(u @ v) - 90.0) < 1.0
    assert a["pattern"] and b["pattern"] and not pattern(np.arange(10) * 0.6)
    print("PASS: two 10-peak rays, 90 degrees, +/-223 ms copy, one omitted peak")


if __name__ == "__main__":
    if sys.argv[1:] == ["--selftest"]:
        selftest()
    else:
        main(Path(sys.argv[1]), Path(sys.argv[2]))
