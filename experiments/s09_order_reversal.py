"""Replay a conditional first-arrival check in one WhaleSonic clip.

See experiments/README.md for the archive recipe. This program reads no cached
detections. Only the fixed-mark checks, not the spatial fit, establish order.
"""

import argparse
import hashlib
from itertools import combinations, product
from pathlib import Path

import numpy as np
from scipy import ndimage, signal
from scipy.spatial import cKDTree

FS = 100_000
BUOYS = "ABCD"
# Each row lists the four observed arrivals in seconds from 17:20:53 UTC.
# Nominated after inspecting the search. Never used to generate candidates.
MARKS = np.array(
    [
        [97.169139, 96.700412, 97.150230, 96.709749],
        [96.955006, 96.798507, 97.246965, 97.231615],
    ]
)
HASHES = {
    "Rec-A_480_600.npy": "2ea1d96c07752d480ed425ef0f507be000ddd880549df225137a623db61bf912",
    "Rec-B_480_600.npy": "b7e8e9c1769999b84690c2cc39f01b6fe49550420516ce95733090dcac957acf",
    "Rec-C_480_600.npy": "1c408968862ada7edd23b6b4d3e6ac22e45541c10d43a4d02e7eb8ca4fb34d28",
    "Rec-D_480_600.npy": "67388a91eed5d156a1fdc839b22cd8021a540ecbde673e5f5b20b8b7e909d024",
    "Rec-A_track_fixed.npz": "684828850e803ad00d4165aea50c1697fecee4284906036643d664e14a4aec0a",
    "Rec-B_track_fixed.npz": "092ccfd43b91cb6fe4081f0adb4fc8eb094b1da03b13500f972f6ac49780ae48",
    "Rec-C_track_fixed.npz": "04125cea011aed1aabb6930e40cd084aabe930c72adc3ee9fc10e0940559352a",
    "Rec-D_track_fixed.npz": "0cf47d7ca28338aad7d30e2a1cdd3027e49e4dc64fdfc7763625036deed39dea",
    "sound_speed.npz": "c5dde7bb78fe51c9be600b7147beee84499e96f146876f1bb6ec333a6290dd8b",
}


def inputs(root):
    for name, expected in HASHES.items():
        if not (root / name).is_file():
            raise SystemExit(f"Missing input {name}")
        with (root / name).open("rb") as f:
            if hashlib.file_digest(f, "sha256").hexdigest() != expected:
                raise SystemExit(f"SHA-256 mismatch for {name}")
    audio, nav = [], []
    for k in BUOYS:
        audio.append(
            np.load(root / f"Rec-{k}_480_600.npy", mmap_mode="r", allow_pickle=False)
        )
        with np.load(root / f"Rec-{k}_track_fixed.npz", allow_pickle=False) as track:
            nav.append(
                np.column_stack([track[key][480:601] for key in ("x", "y", "depth")])
            )
    nav = np.stack(nav)
    nav[:, :, :2] -= nav[0, 0, :2].copy()
    with np.load(root / "sound_speed.npz", allow_pickle=False) as cast:
        speeds = cast["sound_velocity"]
    print("SHA-256 verified for 4 audio files, 4 tracks and 1 cast")
    return audio, nav, speeds


def mixed(delay, guard=0):
    return delay.min() < -guard and delay.max() > guard


def self_test():
    # A direct reply with a nonnegative reaction time cannot arrive first.
    R = np.array([[0, 0, 10], [600, 0, 10], [600, 550, 11], [0, 550, 10]], float)
    p, q = np.array([0, 0, 70]), np.array([550, 250, 70])
    c = 1470.0
    travel = np.linalg.norm(q - p) / c
    first = np.linalg.norm(R - p, axis=1) / c
    second = np.linalg.norm(R - q, axis=1) / c
    if (travel + second - first < -1e-12).any() or (
        travel + first - second < -1e-12
    ).any():
        raise AssertionError("Triangle inequality")
    if not mixed(second - first, 0.020) or mixed(travel + 0.01 + second - first):
        raise AssertionError("Four-receiver order check")
    print("PASS synthetic four-buoy triangle inequality and sign reversal")


def fmt(values, digits=3):
    return " ".join(f"{x:+.{digits}f}" for x in values)


def repick(audio):
    """Two independent measurements conditional on the selected neighborhoods."""
    print("N minus E (ms) by element A B C Top, then pooled first differences")
    for k, x, marks in zip(BUOYS, audio, MARKS.T):
        raw, pooled = [], []
        for t in marks:
            center = round(t * FS)
            raw.append(
                center + np.argmax(abs(x[:, center - 500 : center + 501]), axis=1) - 500
            )
            y = np.diff(x[:, center - 3000 : center + 3001].astype(float), axis=1)
            energy = np.convolve((y * y).mean(0), np.ones(20), "same")
            pooled.append(center - 200 + np.argmax(energy[2800:3201]))
        print(
            k,
            fmt((raw[1] - raw[0]) / 100, 2),
            "|",
            f"{(pooled[1] - pooled[0]) / 100:+.2f}",
        )


def detect(x, c):
    """Rows are center time, sine and norm at 0.50 m, lag error and correlation."""
    pairs = list(combinations(range(4), 2))
    G = np.array([np.eye(4)[j] - np.eye(4)[i] for i, j in pairs])
    pinv = np.linalg.pinv(G)
    sos = signal.butter(4, [4000, 30000], fs=FS, btype="bandpass", output="sos")
    y = signal.sosfilt(sos, x, axis=1).astype("f")
    energy = ndimage.uniform_filter1d(y[0] ** 2, 15)
    peaks = signal.find_peaks(
        energy, height=25 * np.median(energy[::97]), distance=1200
    )[0]
    rows = []
    for k in peaks:
        if k < 150 or k + 150 >= len(energy):
            continue
        u = y[:, k - 95 : k + 95].astype(float)
        u /= np.maximum(1e-12, np.linalg.norm(u, axis=1, keepdims=True))
        corr = np.array([np.correlate(u[j], u[i], "full")[152:227] for i, j in pairs])
        # Quadratic interpolation around each correlation maximum at lag +/-36 samples.
        m = 1 + np.argmax(corr[:, 1:-1], axis=1)
        left, mid, right = (corr[np.arange(6), m + j] for j in [-1, 0, 1])
        lags = m - 37 + 0.5 * (left - right) / (left + right - 2 * mid - 1e-12)
        offsets = pinv @ lags
        error = np.sqrt(np.mean((G @ offsets - lags) ** 2))
        norm = np.linalg.norm(offsets) * np.sqrt(2) * c / (FS * 0.5)
        sine = (offsets[3] - np.mean(offsets[:3])) * c / (FS * 0.5 * np.sqrt(2 / 3))
        rows.append([k / FS - offsets[0] / FS, sine, norm, error, np.median(mid)])
    return np.array(rows).reshape(-1, 5)


def select(peaks, edge):
    a = peaks.copy()
    a[:, 1:3] *= 0.5 / edge
    keep = (
        (abs(a[:, 2] - 1) <= 0.12)
        & (a[:, 3] < 1.25)
        & (a[:, 4] >= 0.50)
        & (a[:, 1] >= -0.08)
    )
    return a[keep, :2]


def at(track, t):
    return np.column_stack([np.interp(t, np.arange(len(x)), x) for x in track.T])


# Candidate row layout. The last three columns identify the input detections.
TIMES, XYZ, EMIT, PRED, ERROR, IDS = slice(0, 3), slice(3, 6), 6, 7, 8, slice(9, 12)


def fit(receivers, t, s, c):
    """Both possible roots for batches of three-receiver fits.

    Let r be range to receiver 0 and d the three range differences. Depth
    relative to receiver 0 is mean(depth_i - depth_0 + sine_i*(r+d_i)).
    The two squared range differences then give horizontal offsets linear
    in r as well. Enforce |v + w*r| = r and test all elevation residuals.
    """
    d = (t - t[:, 0, None]) * c
    M = receivers[:, 1:] - receivers[:, 0, None]
    a = (receivers[:, :, 2] - receivers[:, 0, 2, None] + s * d).mean(1)
    b = s.mean(1)
    rhs = np.stack(
        [
            0.5 * ((M * M).sum(2) - d[:, 1:] ** 2) - M[:, :, 2] * a[:, None],
            -d[:, 1:] - M[:, :, 2] * b[:, None],
        ],
        axis=2,
    )
    vw = np.linalg.solve(M[:, :, :2], rhs)
    v = np.column_stack((vw[:, :, 0], a))
    w = np.column_stack((vw[:, :, 1], b))
    A = (w * w).sum(1) - 1
    B = (v * w).sum(1)
    disc = B**2 - A * (v * v).sum(1)
    for sign in [-1, 1]:
        r = (-B + sign * np.sqrt(np.maximum(disc, 0))) / A
        p = receivers[:, 0] + v + w * r[:, None]
        err = np.max(
            abs((p[:, 2, None] - receivers[:, :, 2]) / (r[:, None] + d) - s), axis=1
        )
        good = (
            (disc >= 0)
            & (r < 5000)
            & ((r[:, None] + d).min(1) > 10)
            & (p[:, 2] > 0)
            & (p[:, 2] < 320)
            & (err < 0.1)
        )
        yield good, p[good], t[good, 0] - r[good] / c, err[good]


def search(abc, nav, c):
    """Enumerate ABC time triples before using any D audio."""
    radius = np.linalg.norm(nav[:3] - nav[0], axis=2).max(1) / c + 0.005
    indices = []
    for i, t in enumerate(abc[0][:, 0]):
        b_ids, c_ids = [
            range(*np.searchsorted(x[:, 0], [t - r, t + r]))
            for x, r in zip(abc[1:], radius[1:])
        ]
        indices.extend(product([i], b_ids, c_ids))
    if not indices:
        return 0, np.empty((0, 12))
    idx = np.array(indices)
    t, s = np.stack([x[j] for x, j in zip(abc, idx.T)], axis=1).transpose(2, 0, 1)
    R = np.stack([at(track, ts) for track, ts in zip(nav, t.T)], axis=1)
    rows = []
    for good, p, emit, err in fit(R, t, s, c):
        pred = t[good, 0]
        for _ in range(3):
            pred = emit + np.linalg.norm(p - at(nav[3], pred), axis=1) / c
        rows.append(np.column_stack((t[good], p, emit, pred, err, idx[good])))
    return len(idx), np.concatenate(rows)


def recurring(x):
    # Bound the search by the maximal 17 ms drift over four seconds.
    feat = np.column_stack(
        [x[:, 0] / 4, (x[:, 1:3] - x[:, 0, None]) / 0.017, x[:, XYZ] / [75, 75, 65]]
    )
    tree = cKDTree(feat)
    support = []
    for row, pt in zip(x, feat):
        diff = x[tree.query_ball_point(pt, 1, p=np.inf)] - row
        dt = abs(diff[:, 0])
        compatible = (dt > 0.15) & (
            abs(diff[:, 1:3] - diff[:, 0, None]).max(1) < 0.005 + 0.003 * dt
        )
        support.append(min(len(np.unique(col)) for col in diff[compatible, IDS].T))
    support = np.array(support)
    used = set()
    keep = []
    for i in np.lexsort((x[:, ERROR], -support)):
        if support[i] < 3:
            break
        key = set(enumerate(x[i, IDS]))
        if not used.intersection(key):
            keep.append(i)
            used.update(key)
    return support, x[sorted(keep, key=lambda i: x[i, EMIT])]


def controls(rows, d, nav, c):
    """Compare the historical nearest rule, unique D events, and singletons only."""
    pred = rows[:, PRED]
    sine = (rows[:, 5] - at(nav[3], pred)[:, 2]) / ((pred - rows[:, EMIT]) * c)
    scores = []
    for shift in range(200):
        target = (pred + shift * 0.6) % 120
        delta = abs(target[:, None] - d[:, 0])
        idx = delta.argmin(axis=1)
        count = (delta <= 0.010).sum(axis=1)
        ok = (count > 0) & (abs(d[idx, 1] - sine) <= 0.10)
        scores.append([ok.sum(), len(set(idx[ok])), len(set(idx[ok & (count == 1)]))])
        if shift == 0:
            err = abs(d[idx, 0] - pred) * 1000
            print(
                f"D in coverage {len(rows)}, within 10 ms {(count > 0).sum()}, joint misses {(~ok).sum()}"
            )
            print(
                f"Median absolute D error (ms) all {np.median(err):.3f}, hits {np.median(err[ok]):.3f}"
            )
            observed = idx, count, ok
    for label, v in zip(
        ["joint", "unique", "single-window unique"], np.array(scores).T
    ):
        print(
            f"D {label} {v[0]}, 199 shifts mean {v[1:].mean():.2f}, max {v[1:].max()}"
        )
    return observed


def echo(x, t, depth, row, c):
    """Most negative normalized template correlation and ideal surface delay."""
    center = round(t * FS)
    y = np.diff(x[:, center - 50 : center + 1951].astype(float), axis=1)
    corr = []
    for u in y:
        dot = np.correlate(u, u[:100], "valid")
        denom = np.sqrt(
            np.maximum(1e-30, dot[0] * np.convolve(u * u, np.ones(100), "valid"))
        )
        corr.append(dot / denom)
    lag = (np.argmin(np.mean(corr, axis=0)[100:1800]) + 100) / 100
    dist = (t - row[EMIT]) * c
    expected = (np.hypot(dist, 2 * np.sqrt(depth * row[5])) - dist) / c * 1000
    return expected, lag


def omissions(t, s, R, c):
    # All four associations are already fixed. No new pulse may be substituted.
    residuals = []
    for i in range(4):
        train = np.arange(4) != i
        errors = []
        for _, p, emit, _ in fit(R[None, train], t[None, train], s[None, train], c):
            for point, start in zip(p, emit):
                dist = np.linalg.norm(point - R[i])
                errors.append(
                    [
                        1000 * (t[i] - start - dist / c),
                        s[i] - (point[2] - R[i, 2]) / dist,
                    ]
                )
        if len(errors) != 1:
            raise ValueError(f"Omit {BUOYS[i]} leaves {len(errors)} viable fits")
        residuals.append(errors[0])
    return np.array(residuals).T


def check_mark(label, row, t, det, peaks, audio, nav, c):
    R = np.stack([at(track, ti)[0] for track, ti in zip(nav, t)])
    s = np.array([d[np.argmin(abs(d[:, 0] - ti)), 1] for d, ti in zip(det, t)])
    time_error, sine_error = omissions(t, s, R, c)
    print(
        label,
        "omit A B C D, observed minus predicted (ms)",
        fmt(time_error),
        "sine",
        fmt(sine_error, 4),
    )
    alternatives = []
    echoes = []
    for k, ti, a, x, depth in zip(BUOYS, t, peaks, audio, R[:, 2]):
        dt = a[:, 0] - ti
        others = dt[(abs(dt) > 0.001) & (abs(dt) < 0.030)]
        if len(others):
            alternatives.append(k + " " + fmt(1000 * others, 2))
        echoes.append(echo(x, ti, depth, row, c))
    print(label, "other peaks within 30 ms (ms)", ", ".join(alternatives))
    expected, lag = np.array(echoes).T
    print(
        label,
        "surface predicted / negative peak (ms)",
        fmt(expected),
        "/",
        fmt(lag, 2),
        f"within 0.5 ms {sum(abs(expected - lag) < 0.5)}/4",
    )


def history(a, b, limited=False):
    """Count opportunities before any outcome scoring. Gaps can hide missed pulses."""
    totals = np.zeros(3, int)
    for i in range(3, len(a)):
        gaps = np.diff(a[i - 3 : i + 1])
        base = gaps[:2].mean()
        if limited and (min(gaps) < 0.25 or max(gaps) > 1.5):
            continue
        if max(abs(gaps[:2] / base - 1)) > 0.1:
            continue
        if gaps[-1] < 0.8 * base:
            totals[0] += 1
        elif 0.9 <= gaps[-1] / base <= 1.1:
            totals[1] += 1
        else:
            continue
        j = np.searchsorted(b, a[i])
        if j < 3 or j >= len(b):
            continue
        prior = np.diff(b[j - 3 : j])
        if limited and (min(prior) < 0.25 or max(prior) > 1.5):
            continue
        if (
            max(abs(prior / prior.mean() - 1)) <= 0.1
            and a[i] - b[j - 1] <= prior.mean()
        ):
            totals[2] += 1
    return totals.tolist()


def pairs(rows, times, ok, c):
    # These regions were chosen AFTER seeing D. Coordinates relative to A at clip start.
    groups = []
    for label, low, high in [
        ("E", [1300, -300, 30], [1700, -150, 210]),
        ("N", [450, 200, 140], [580, 320, 230]),
    ]:
        inside = ((rows[:, XYZ] > low) & (rows[:, XYZ] < high)).all(axis=1)
        ids = np.flatnonzero(inside & ok)
        groups.append(ids)
        print(f"{label} {len(ids)}/{inside.sum()} joint matches")
    e, n = groups
    for name, a, b in [("E to N", e, n), ("N to E", n, e)]:
        x, y = rows[a, EMIT], rows[b, EMIT]
        print(
            name,
            "[fast, ordinary, eligible history]",
            history(x, y),
            "limited gaps",
            history(x, y, True),
        )
    close = early = reversed_count = 0
    previous = None
    for i, j in product(e, n):
        dt = abs(rows[i, EMIT] - rows[j, EMIT])
        if dt > 1:
            continue
        close += 1
        early += int(dt <= np.linalg.norm(rows[i, XYZ] - rows[j, XYZ]) / c)
        delta = times[j] - times[i]
        if mixed(delta, 0.020):
            reversed_count += 1
            if previous is not None:
                print(
                    "Previous N minus current E (ms)",
                    fmt((times[previous] - times[i]) * 1000),
                )
            previous = j
            print(
                f"Mixed order E {rows[i, EMIT]:.6f} N {rows[j, EMIT]:.6f} s, N minus E (ms)",
                fmt(delta * 1000),
            )
    print(
        f"Within 1 s {close}, model too early {early}, mixed order beyond 20 ms {reversed_count}"
    )


def speed_check(rows, focal, det, nav, speeds):
    """Refit fixed ABC assignments at cast extremes, using closest feasible root."""
    t = rows[:, TIMES]
    R = np.stack([at(track, ts) for track, ts in zip(nav, t.T)], axis=1)
    s = np.column_stack([d[j.astype(int), 1] for d, j in zip(det, rows[:, IDS].T)])
    i, j = (np.flatnonzero(rows[:, EMIT] == x[EMIT]).item() for x in focal)
    for c in (speeds.min(), speeds.max()):
        change = np.full(len(t), np.inf)
        pos = np.empty_like(R[:, 0])
        times = np.empty(len(t))
        for good, p, start, _ in fit(R, t, s * c / np.median(speeds), c):
            shifts = np.linalg.norm(p - rows[good, XYZ], axis=1)
            closer = shifts < change[good]
            ids = np.flatnonzero(good)[closer]
            pos[ids], times[ids], change[ids] = p[closer], start[closer], shifts[closer]
        if not np.isfinite(change).all():
            raise ValueError("Missing fixed-assignment sensitivity fit")
        shortfall = np.linalg.norm(pos[j] - pos[i]) / c - (times[j] - times[i])
        print(
            f"At {c:.3f} m/s, shortfall {1000 * shortfall:.2f} ms, largest shift {change.max():.1f} m"
        )


def replay(root):
    audio, nav, speeds = inputs(root)
    c = np.median(speeds)
    repick(audio)
    peaks = [detect(x, c) for x in audio]
    print("Peaks A B C D", *[len(x) for x in peaks])
    implied = [
        np.median(a[(a[:, 3] < 0.25) & (a[:, 4] > 0.70), 2]) * 0.50 for a in peaks
    ]
    print("Implied sides from coherent peaks (m)", fmt(implied))
    for edge in [0.50, 0.40]:
        det = [select(a, edge) for a in peaks]
        count, all_rows = search(det[:3], nav, c)
        print(
            f"Side {edge:.2f} m retained",
            *[len(x) for x in det],
            f"ABC triples {count}, solutions {len(all_rows)}",
        )
    # Only the exploratory fit reached this stage in the original analysis.
    support, selected = recurring(all_rows)
    print(
        f"Recurring {(support >= 3).sum()}, distinct ABC combinations {len(selected)}"
    )
    rows = selected[(selected[:, PRED] > 0.010) & (selected[:, PRED] < 119.990)]
    d = det[3]
    idx, count, ok = controls(rows, d, nav, c)
    times = np.column_stack((rows[:, TIMES], d[idx, 0]))
    pairs(rows, times, ok, c)
    focal = []
    rivals = np.zeros(len(all_rows), bool)
    for label, marks in zip("EN", MARKS):
        # Reproduce the existing associations to rounding precision. No nearest rescue.
        matches = np.flatnonzero((abs(times - marks) < 0.00000051).all(axis=1))
        if len(matches) != 1:
            raise ValueError(f"Expected one exact {label} association")
        i = matches[0]
        if not ok[i] or count[i] != 1 or (idx == idx[i]).sum() != 1:
            raise ValueError(f"Ambiguous or missing D association for {label}")
        row = rows[i]
        focal.append(row)
        print(label, "arrivals (s)", fmt(times[i], 6), "D singleton used once")
        check_mark(label, row, times[i], det, peaks, audio, nav, c)
        shared = (all_rows[:, IDS] == row[IDS]).sum(axis=1)
        rivals |= (shared > 0) & (shared < 3) & (support >= 3)
    for alt in all_rows[rivals]:
        miss = np.min(abs(d[:, 0] - alt[PRED]))
        print("Rival ABC (s)", fmt(alt[TIMES], 6), f"D miss {miss * 1000:.1f} ms")
    speed_check(rows[ok], focal, det, nav, speeds)
    e, n = focal
    distance = np.linalg.norm(e[XYZ] - n[XYZ])
    elapsed = n[EMIT] - e[EMIT]
    print(
        f"Illustrative model {distance:.2f} m, elapsed {elapsed * 1000:.2f} ms, travel {distance / c * 1000:.2f} ms"
    )
    print(
        "Conditional on correct first arrivals. Identities and direct paths unresolved."
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--inputs-dir", type=Path, default=Path.home() / "whales2human-inputs" / "S09"
    )
    parser.add_argument(
        "--self-test",
        action="store_true",
        help="Run synthetic checks without external data",
    )
    args = parser.parse_args()
    if args.self_test:
        self_test()
    else:
        replay(args.inputs_dir)
