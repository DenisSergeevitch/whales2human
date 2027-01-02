"""Independent local reconstruction with Cartesian edges and unit-vector distances."""

from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations, product
import math
from pathlib import Path
import sys

import numpy as np
from scipy.signal import butter, filtfilt

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import angle
from audit import reparse
from check_audio import block
from study import load, ALL

GEOMETRY = 0.385 * np.array([[0, 1, 1], [1, 0, 1], [1, 1, 0]]) / np.sqrt(2)
COEFS = butter(4, (0.04, 0.40), btype="band")


def estimate(data):
    filtered = filtfilt(*COEFS, data, padlen=27, axis=1)
    lags = np.zeros((4, 4), dtype=int)
    corr = np.ones((4, 4))
    block_rms = np.linalg.norm(filtered.reshape(4, 160, 50), axis=2) / math.sqrt(50)
    level = block_rms[:, 77:83].max(1) / np.median(
        block_rms[:, list(range(70)) + list(range(90, 160))], axis=1
    )
    for i, j in combinations(range(4), 2):
        u = filtered[i, 3750:4250].copy()
        u -= u.mean()
        v = np.stack([filtered[j, m : m + 500] for m in range(3705, 3796)])
        v -= np.mean(v, axis=1)[:, None]
        r = np.einsum("ij,j->i", v, u) / (np.linalg.norm(v, axis=1) * np.linalg.norm(u))
        k = int(np.argmax(r))
        lags[i, j] = k - 45
        lags[j, i] = 45 - k
        corr[i, j] = corr[j, i] = r[k]
    ray = np.linalg.solve(GEOMETRY, 1469.1 * lags[0, 1:] / 100000)
    return level, lags, corr, ray


def usable(obs, severe):
    levels, lags, rhos, vector = obs
    if min(levels) < 3:
        return False
    if severe:
        if np.min(rhos) < 0.55 or np.max(abs(lags)) > 28:
            return False
        for i, j in combinations((1, 2, 3), 2):
            if abs(lags[0, i] + lags[i, j] + lags[j, 0]) > 2:
                return False
    else:
        if np.min(rhos[0]) < 0.55 or np.max(abs(lags[0])) > 30:
            return False
    return abs(1 - np.linalg.norm(vector)) <= (0.187 if severe else 0.281)


def direct_bins(r, j):
    from directions import SETTINGS
    from independent import measurements, combinations_of, support

    rest = [a for a in ALL if a != j]
    spans, forms = combinations_of(r.positions, j, rest, True)
    interval = measurements(r.positions, r.motion, SETTINGS["direct"])
    sets = [support(j, rest, t, interval, spans, forms) for t in r.times]
    return forms, sets


def contradiction(r, j, chord):
    forms, sets = direct_bins(r, j)
    if not all(sets):
        return None
    for (_, qa, x), (_, qb, y) in product(*sets):
        extras = 2 * (2001 + r.motion[j]) * (qa + qb)
        lower = max(F(0), F(chord[0], 10**6) - extras)
        upper = F(chord[1], 10**6) + extras
        for (a, b), (c, d), (_, norm) in zip(x, y, forms):
            # Upper and lower limits on the cosine by parallelogram identities.
            high_cos = 1 - max(0, a - d, c - b) ** 2 / F(2 * norm)
            low_cos = max(0, a + c, -b - d) ** 2 / F(2 * norm) - 1
            if 2 * (1 - high_cos) > upper * upper or 2 * (1 - low_cos) < lower * lower:
                break
        else:
            return False
    return True


def check(parent, nav, audio):
    pin = sha256((parent / "independent.py").read_bytes().replace(b"\r\n", b"\n")).hexdigest()
    assert pin == "fd5c2187944fbc992e94f323f163bc96959ae25766c421fe30c4917cbddb8d1e"
    rows = load(parent, nav)
    chosen, selected, original = angle.angles(rows, audio, parent, nav)
    source = list(reparse(HERE.parents[1], nav))
    positions = dict(angle.proposals(parent, nav, rows))
    marks = matched = tested = 0
    for i in sorted(selected):
        group, keys, pos, _, time = source[i]
        assert rows[i].keys == keys
        readings = []
        for j, id_ in enumerate("ABCD"):
            traces = [
                block(audio, group[0][3], id_, 100000 * int(group[0][4]) + t[j] // 10 + 25)
                for t in time
            ]
            observed = [estimate(t) for t in traces]
            for x, case in zip(traces, observed):
                main = angle.delays(x)
                for ab in main:
                    assert main[ab][1] == case[1][ab] and abs(main[ab][0] - case[2][ab]) < 1e-8
                    matched += 1
                marks += 1
            readings.append(observed)
        for key in angle.TOLERANCES:
            strict = key == "primary"
            keep = []
            n = 0
            for j, signals in enumerate(readings):
                good = [usable(v, strict) for v in signals]
                n += sum(good)
                if not all(good):
                    continue
                a, b = signals
                c = np.linalg.norm(a[3] - b[3])
                span = 464000 if strict else 742000
                lower = max(0, math.floor(c * 10**6) - span)
                upper = math.ceil(c * 10**6) + span
                x, y = map(np.array, positions[i][j])
                reconstructed = np.linalg.norm(x / np.linalg.norm(x) - y / np.linalg.norm(y))
                fail = not lower <= reconstructed * 10**6 <= upper
                impossible = contradiction(rows[i], j, (lower, upper))
                keep.append((j, fail, impossible))
                tested += 1
            assert (n, keep) == original[key][i]
    assert (marks, matched) == (376, 2256)
    print("Repeated marks, signed lags, usable buoy comparisons", marks, matched, tested)
    print(
        "Primary on full detections", angle.summary(rows, chosen, original["primary"])["supported"]
    )


if __name__ == "__main__":
    if not __debug__ or len(sys.argv) != 4:
        raise SystemExit("check_angle.py PARENT NAVIGATION AUDIO")
    check(*map(Path, sys.argv[1:]))
