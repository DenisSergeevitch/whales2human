"""Independent template lags, rounded residuals, and rational feasibility comparison."""

from pathlib import Path
from collections import Counter
import math
import sys
import json

import numpy as np
from scipy.signal import butter, filtfilt

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from audit import audit
from layer import Model

NUM, DEN = butter(4, [0.06, 0.44], btype="bandpass")


def signal(folder, stem):
    from_disk = np.fromfile(folder / (stem + ".f32"), dtype="<f4").astype(float)
    return filtfilt(NUM, DEN, from_disk, padlen=27)


def lag(template, p, begin, n, center=None):
    # Linear convolution with time-reversed template, explicit separate second moments.
    lo, hi = (0, 65000) if center is None else (center - 800, center + 800)
    u = template[begin : begin + n]
    v = p[begin + lo : begin + hi + n]
    assert len(v) == hi - lo + n
    t = u - np.mean(u)
    size = 1 << (len(v) + n - 2).bit_length()
    product = np.fft.rfft(t[::-1], size) * np.fft.rfft(v, size)
    proj = np.fft.irfft(product, size)[n - 1 : len(v)]
    # Use forward and reverse partial sums to form sums over all windows.
    center_v = v - v.mean()

    def sums(a):
        right = np.cumsum(a, dtype=np.float64)
        return right[n - 1 :] - np.concatenate(([0.0], right[:-n]))

    power = (sums(center_v**2) - sums(center_v) ** 2 / n) * np.sum(t * t)
    score = np.divide(
        abs(proj), np.sqrt(np.maximum(0, power)), out=np.zeros(len(proj)), where=power > 0
    )
    winner = int(np.argmax(score))
    return float(score[winner]), lo + winner


def get_points(x, times):
    def r(t):
        m = t + 50000
        return 1 + int(m > 500000)

    values = [
        [
            tuple(round(float(a) * 1000) for a in (p[r(t), 0], p[r(t), 1], abs(p[r(t), 3])))
            for t in stamps
        ]
        for p, stamps in zip(x, times)
    ]
    assert not any(450000 in pair for pair in times)
    nominal = [a[0] if t[0] <= t[1] else a[1] for a, t in zip(values, times)]

    def distance(d):
        n = sum((i - j) ** 2 for i, j in zip(*d))
        return math.isqrt(n - 1) + 1 if n else 0

    return nominal, list(map(distance, values))


def check(folder, report):
    import calibration as primary
    from scipy.signal import sosfiltfilt

    count = 0
    max_error = 0
    residual = []
    direct = Counter()
    trials = 0
    for j in range(129, 180):
        next_id = j + 1 if (j - 129) % 17 != 16 else j - 16
        x = signal(folder, "u" + str(j))
        y = signal(folder, "u" + str(next_id))
        convert = lambda stem: sosfiltfilt(primary.FILTER, primary.trace(folder, stem))
        vx, vy = convert("u" + str(j)), convert("u" + str(next_id))
        positions = []
        estimates = []
        for s in "ABCD":
            key = f"p{j}{s}0"
            target = signal(folder, key)
            a, d = lag(x, target, 12000, 20000)
            b, _ = lag(y, target, 12000, 20000)
            candidates = [lag(x, target, k, 2000, c) for c in (d, d + 13700) for k in (5000, 8000)]
            scores = [a, b, min(m[0] for m in candidates[:2]), min(m[0] for m in candidates[2:])]
            truth, d2, t2, reference = primary.association(vx, vy, convert(key))
            assert d == d2 and t2 == tuple(e for _, e in candidates[:2])
            assert truth == tuple(m >= 0.15 for m in scores)
            max_error = max(max_error, *[abs(k - h) for k, h in zip(reference, scores)])
            count += 1
            loc = np.fromfile(folder / f"x{j}{s}.f64", dtype="<f8").reshape(3, 4)
            if a >= 0.15 and b < 0.15:
                residual.append((d - 95) * 0.014691 - np.linalg.norm(loc[0, :3] - loc[1, :3]))
                if scores[2] >= 0.15:
                    estimates.append([10 * candidates[0][1], 30000 + 10 * candidates[1][1]])
                    positions.append(loc)
        if len(positions) != 4:
            continue
        trials += 1
        p, m = get_points(positions, estimates)
        outcome = audit(p, m, list(zip(*estimates)), Model())
        assert primary.case(positions, estimates) == outcome
        direct[outcome[0]] += 1
    assert trials == report["totals"].get("complete", 0) and direct == report["control"]
    assert not residual or math.isclose(
        max(map(abs, residual)), report["errors"]["max_abs_m"], abs_tol=0.000001
    )
    assert count == 204 and max_error < 1.0e-6
    print(
        "Speaker opportunities",
        count,
        "four-receiver sets",
        trials,
        dict(direct),
        "maximum NCC discrepancy",
        max_error,
    )


if __name__ == "__main__":
    if not __debug__ or len(sys.argv) != 3:
        raise SystemExit("check_calibration.py CALIBRATION REPORT")
    check(Path(sys.argv[1]), json.loads(Path(sys.argv[2]).read_text()))
