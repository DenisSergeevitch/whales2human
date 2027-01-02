"""A different-day instrument check, with no interpretation of speaker as whale."""

import json
import sys
import math
from pathlib import Path
from collections import Counter
from fractions import Fraction

import numpy as np
from scipy.signal import butter, correlate, sosfiltfilt

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from calibration_data import digest
from study import load, describe
from layer import bound, veto, Model
from angle import angles, delays, usable, mag2

FILTER = butter(4, [3000, 22000], fs=100000, btype="bandpass", output="sos")
SHORT = (5000, 8000)


def trace(root, stem):
    x = np.fromfile(root / (stem + ".f32"), "<f4")
    assert x.shape == (100000,) and np.isfinite(x).all()
    return x.astype(float)


def peak(x, y, begin, count, left, right):
    if not (0 <= begin + left and left <= right and begin + right + count <= len(y)):
        raise ValueError("Invalid search coverage")
    u = x[begin : begin + count].copy()
    u -= u.mean()
    v = y[begin + left : begin + right + count]

    def roll(a):
        c = np.r_[0.0, np.cumsum(a)]
        return c[count:] - c[:-count]

    corr = correlate(v, u, mode="valid", method="fft")
    norm = np.sqrt((u @ u) * np.maximum(0, roll(v * v) - roll(v) ** 2 / count))
    values = np.divide(abs(corr), norm, out=np.zeros_like(corr), where=norm > 0)
    i = int(np.argmax(values))
    return float(values[i]), left + i


def association(x, other, y, find=peak):
    best, lag = find(x, y, 12000, 20000, 0, 65000)
    decoy, _ = find(other, y, 12000, 20000, 0, 65000)

    def test(center):
        a = max(-min(SHORT), center - 800)
        b = min(len(y) - 2000 - max(SHORT), center + 800)
        assert b - a == 1600
        z = [find(x, y, start, 2000, a, b) for start in SHORT]
        return min(s for s, _ in z), tuple(t for _, t in z)

    score, short = test(lag)
    shift, _ = test(lag + 13700)
    return (
        (best >= 0.15, decoy >= 0.15, score >= 0.15, shift >= 0.15),
        lag,
        short,
        (best, decoy, score, shift),
    )


def metrics(residuals):
    if not residuals:
        return dict(n=0)
    x = np.array(residuals)
    return dict(
        n=len(x),
        mean_m=round(float(x.mean()), 6),
        rms_m=round(float(np.mean(x * x) ** 0.5), 6),
        median_abs_m=round(float(np.median(abs(x))), 6),
        max_abs_m=round(float(np.max(abs(x))), 6),
        above_m={str(t): int(np.count_nonzero(abs(x) > t)) for t in (2, 3.4691, 5)},
    )


def case(positions, observed):
    # The local time origin is the first virtual emission. All tracks are at 1 Hz.
    nominal = []
    motion = []
    for x, t in zip(positions, observed, strict=True):
        mm = []
        for mark in t:
            r = x[1 + round(Fraction(mark + 50000, 1000000))]
            mm.append(
                (
                    round(float(r[0]) * 1000),
                    round(float(r[1]) * 1000),
                    round(abs(float(r[3])) * 1000),
                )
            )
        nominal.append(mm[int(t[1] < t[0])])
        motion.append(math.ceil(math.dist(*mm)))
    return bound(nominal, motion, list(zip(*observed)))


def conformance(root, j, station, short):
    # A long noise signal is not an impulse. Only its lag test transfers.
    raw = np.stack([trace(root, f"p{j}{station}{k}") for k in range(4)])
    vectors = []
    for n, d in zip(SHORT, short):
        middle = n + 1000 + d
        if middle < 4000 or middle + 4000 > 100000:
            return "edge"
        data = raw[:, middle - 4000 : middle + 4000]
        v = usable([5] * 4, delays(data), "primary")
        if v is None:
            return "unusable"
        vectors.append(v)
    diff = [u - v for u, v in zip(*vectors)]
    return "different" if mag2(diff) > Fraction(464, 1000) ** 2 else "compatible"


def calibration(root, find=peak):
    n, sha = digest(root)
    signals = [sosfiltfilt(FILTER, trace(root, f"u{i}")) for i in range(129, 180)]
    count = Counter()
    errors = []
    first16 = []
    by_file = []
    tests = Counter()
    fail = []
    angles_seen = Counter()
    for block in range(3):
        counts = Counter()
        for idx in range(17):
            j = 129 + block * 17 + idx
            truth = signals[j - 129]
            other = signals[block * 17 + ((idx + 1) % 17)]
            positions = []
            observed = []
            bad = []
            shams = []
            for k in "ABCD":
                data = sosfiltfilt(FILTER, trace(root, f"p{j}{k}0"))
                flags, lag, short, _ = association(truth, other, data, find)
                ok, decoy, passed, shift = flags
                x = np.fromfile(root / f"x{j}{k}.f64", dtype="<f8").reshape(3, 4)
                positions.append(x)
                counts["tested"] += 1
                if ok:
                    counts["long"] += 1
                if decoy:
                    counts["decoy"] += 1
                if ok and not decoy:
                    counts["assigned"] += 1
                    errs = 1469.1 * (lag / 100000 - 0.000950) - math.dist(x[0, :3], x[1, :3])
                    errors.append(errs)
                    if idx < 16:
                        first16.append(errs)
                    if passed:
                        counts["two_short"] += 1
                        angles_seen[conformance(root, j, k, short)] += 1
                    if shift:
                        counts["shifted"] += 1
                if not ok or decoy or not passed:
                    bad.append(k + ("-weak" if not ok else "-decoy" if decoy else "-short"))
                shams.append(ok and not decoy and shift)
                observed.append([10 * t for t in (short[0], short[1] + 3000)])
            if all(shams):
                counts["shifted_sets"] += 1
            if bad:
                fail.append((block + 1, idx + 1, bad))
                continue
            counts["complete"] += 1
            status = case(positions, observed)
            tests[status[0]] += 1
            if status[0] != "open":
                fail.append((block + 1, idx + 1, [status[0]]))
        by_file.append(dict(counts))
        count.update(counts)
    assert count["tested"] == 204
    return dict(
        input_count=n,
        digest=sha,
        totals=dict(count),
        by_file=by_file,
        errors=metrics(errors),
        first16=metrics(first16),
        failed=fail,
        largest=math.ceil(max(map(abs, errors))) if errors else None,
        directions=dict(angles_seen),
        control=dict(tests),
        complete_gate=count["complete"] >= 24,
        passed=count["complete"] >= 24
        and count["shifted_sets"] == 0
        and not any(i != "open" for i in tests),
    )


def stress(report, rows, parent, nav, audio):
    if report["largest"] is None:
        return None
    p, s, c = angles(rows, audio, parent, nav)
    v = {
        i
        for i in p
        if len(c["primary"][i][1]) >= 2
        and all(y is False and not z for _, y, z in c["primary"][i][1])
    }
    assert len(v) == 5
    model = Model(position=1000 * max(2, report["largest"]))
    successes = {i for i in s if veto(rows[i].score(model))}
    return dict(
        metres=model.position // 1000,
        original=describe(rows, successes),
        seven=describe(rows, successes & p),
        five=describe(rows, successes & v),
    )


if __name__ == "__main__":
    if not __debug__ or len(sys.argv) != 6:
        raise SystemExit("calibration.py PARENT NAVIGATION AUDIO CALIBRATION EXTERNAL_JSON")
    parent, nav, audio, folder, out = map(Path, sys.argv[1:])
    if out.resolve().is_relative_to(HERE.parents[1]):
        raise SystemExit("Use output outside the checkout")
    report = calibration(folder)
    report["stress"] = stress(report, load(parent, nav), parent, nav, audio)
    with out.open("x") as f:
        f.write(json.dumps(report, sort_keys=True, indent=2) + "\n")
    print(report["totals"], report["control"], report["errors"], report["directions"])
