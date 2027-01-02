"""Check competing peaks with direct edge matrices and rational bin intervals."""

import json
import math
from fractions import Fraction as Q
from itertools import product
from pathlib import Path
import sys

import numpy as np
from scipy.signal import filtfilt

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import angle
import audit
from check_angle import GEOMETRY, COEFS, contradiction, estimate, usable
from check_audio import block
from study import load

GRID = 1000000


def vectors(trace, strict, layers):
    # Construct all delay candidates independently using a normalized Gram product.
    data = filtfilt(*COEFS, trace, axis=1, padlen=27)
    width = 28 if strict else 30
    items = {}
    for i, j in angle.EDGES:
        u = data[i, 3750:4250]
        u = (u - u.mean()) / np.std(u)
        w = np.lib.stride_tricks.sliding_window_view(data[j], 500)[3750 - width : 3751 + width]
        w = (w - np.mean(w, axis=1)[:, None]) / np.std(w, axis=1)[:, None]
        items[i, j] = np.where(w @ u >= 0.55 * len(u))[0] - width
    candidates = []
    for i, j, k in product(items[0, 1], items[0, 2], items[0, 3]):
        if strict and not all(
            np.any(abs(items[key] - d) <= 2)
            for key, d in (((1, 2), j - i), ((1, 3), k - i), ((2, 3), k - j))
        ):
            continue
        candidates.append((i, j, k))
    xyz = np.linalg.solve(GEOMETRY, np.asarray(candidates).T * (1469.1 / 100000)).T
    err = (0.187 if strict else 0.281) + 0.021 * layers
    return xyz[np.abs(np.linalg.norm(xyz, axis=1) - 1) <= err]


def interval(x, y, strict, layers):
    if not len(x) * len(y) or len(x) * len(y) > 10**6:
        return 0, 2 * GRID
    d = np.linalg.norm(x[:, None, :] - y[None, :, :], axis=2)
    margin = (464000 if strict else 742000) + 42000 * layers
    return max(0, math.floor(float(d.min()) * GRID) - margin), math.ceil(
        float(d.max()) * GRID
    ) + margin


def layer_certificate(row, station, ch):
    scale = Q(30, 29)
    e = [math.ceil(scale * (s + 2001) + Q(1500 * 1001, 1000)) for s in row.motion]
    cells = [
        audit.projections(arr, station, (0, 1, 2, 3), row.positions, e, [0] * 4, scale, 1500, 32)
        for arr in row.times
    ]
    if not all(cells):
        return None
    low, high = [Q(z, GRID) ** 2 for z in ch]

    def bounds(pair):
        a, b, n = pair
        vals = [j * t for j, t in product((a, b), (1 / scale, scale**2))]
        return min(vals), max(vals), n

    sets = [[list(map(bounds, cell[1])) for cell in group] for group in cells]
    for left, right in product(*sets):
        for (a, b, g), (c, d, h) in zip(left, right):
            assert g == h
            if max(0, a - d, c - b) ** 2 > high * g or max(0, a + c, -b - d) ** 2 > (4 - low) * g:
                break
        else:
            return False
    return True


def check(parent, data, audio, expected):
    rows = load(parent, data)
    real = list(audit.reparse(HERE.parents[1], data))
    _, _, checks = angle.angles(rows, audio, parent, data)
    tested = 0
    for gate in ("primary", "relaxed"):
        strict = gate == "primary"
        hits = {tag: set() for tag in ("lag", "both")}
        for i, r in enumerate(rows):
            if not r.parent:
                continue
            group, _, _, _, ts = real[i]
            filename = group[0][3]
            kept = []
            for j, id_ in enumerate("ABCD"):
                cuts = [
                    block(audio, filename, id_, 100000 * int(group[0][4]) + t[j] // 10 + 25)
                    for t in ts
                ]
                if not all(usable(estimate(c), strict) for c in cuts):
                    continue
                kept.append(j)
                for layers in (False, True):
                    possibilities = [vectors(c, strict, layers) for c in cuts]
                    span = interval(*possibilities, strict, layers)
                    bad = layer_certificate(r, j, span) if layers else contradiction(r, j, span)
                    tested += 1
                    if bad:
                        hits["both" if layers else "lag"].add(i)
            assert kept == [j for j, _, _ in checks[gate][i][1]]
        for criterion, group in hits.items():
            tab = expected[gate + "_" + criterion]["all"]
            assert len(group) == tab["n"]
            assert [
                sum(rows[i].day == date for i in group)
                for date in sorted({row.day for row in rows})
            ] == tab["by_date"]
    print("Rival angle decisions", tested, "same contradictory pair counts by date")


if __name__ == "__main__":
    if not __debug__ or len(sys.argv) != 5:
        raise SystemExit("check_rival.py PARENT NAVIGATION AUDIO PREVIOUS_REPORT")
    p, n, w, q = map(Path, sys.argv[1:])
    check(p, n, w, json.loads(q.read_text()))
