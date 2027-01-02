"""Recount planted matches by nearest peak and refit with Newton steps.
Shares the checked input parser, IPI estimator, pause construction and plants.
"""

import math
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np
from scipy.signal import find_peaks

sys.path.insert(0, str(Path(__file__).resolve().parent))
import run


def verify(y, hz):
    peaks = find_peaks(abs(y), distance=round(0.03 * hz), height=6 * np.median(abs(y)))[
        0
    ]
    return peaks, y, hz


def nearest(candidate, target, m, hz):
    peaks, y, _ = candidate
    if not len(peaks):
        return (0, 0), (0, 0)
    idx = np.argmin(abs(peaks[:, None] - target), axis=0)
    pick = peaks[idx]
    if (
        np.max(abs(pick - target)) > hz / 200
        or pick[-1] - pick[0] > hz
        or np.max(np.diff(pick)) > hz * 0.7
    ):
        return (0, 0), (0, 0)
    ipi, agree, _ = run.rs.coda_ipi(y, hz, pick / hz)
    hit = 1, int(agree >= 0.6 and ipi is not None and abs(ipi - m) <= 0.05)

    return (hit if np.all(np.diff(idx) == 1) else (0, 0)), hit


def gap_recount(raw):
    # Compare W04's strict test on this subset with integer picosecond distances.
    strict = defaultdict(list)
    all_gaps = defaultdict(list)
    strict_drop = 0
    exact_drop = set()
    for rows in raw.values():
        for c in sorted(rows, key=lambda x: x["row"]):
            g = np.diff([int(t * 10**12) for t in c["times"]])
            h = [round(float(t) / 1e12, 6) for t in g]
            n = len(g)
            if any(
                max(abs(x - y) for x, y in zip(prev, h)) < 0.002 for prev in strict[n]
            ):
                strict_drop += 1
            else:
                strict[n].append(h)
            if (
                all_gaps[n]
                and (
                    np.abs(np.array(all_gaps[n]) - g).max(axis=1) <= 2_000_000_000
                ).any()
            ):
                exact_drop.add(c["line"])
            all_gaps[n].append(g)
    clean = run.dedup(raw)
    assert exact_drop == {
        c["line"] for f, rows in raw.items() for c in rows if c not in clean[f]
    }
    print("strict, inclusive removals", strict_drop, len(exact_drop))
    return clean


def newton(train, offset):
    w = np.array([offset or 0.0, 0.0, 0.0])
    start = int(offset is not None)
    for _ in range(50):
        grad = -w[start:]
        hess = np.eye(len(grad))
        for _, _, x, j, _ in train:
            p = np.exp(x @ w)
            p /= p.sum()
            z = x[:, start:]
            grad += z[j] - p @ z
            hess += z.T @ (np.diag(p) - np.outer(p, p)) @ z
        step = np.linalg.solve(hess, grad)
        w[start:] += step
        if max(abs(step)) < 1e-10:
            return w
    raise ArithmeticError


def check(events, tests):
    result = np.zeros(3)
    print("test block, training control and exposed hits")
    for block in sorted({r[0] for r in events}):
        hits = [
            sum(r[-1] for r in tests if r[0] != block and r[2] == "unit" and r[3] == z)
            for z in [0, 1]
        ]
        print(block, *hits)
        train = [e for e in events if e[0] != block]
        for k, beta in enumerate(
            (0, None, math.log((2 * hits[1] + 1) / (2 * hits[0] + 1)))
        ):
            if k == 2 and hits[0] == 0:
                result[k] = np.nan
                continue
            w = newton(train, beta)
            assert np.allclose(w, run.fit(train, beta), rtol=0, atol=1e-5)
            for b, _, x, j, _ in events:
                if b == block:
                    result[k] -= math.log(sum(math.exp((alt - x[j]) @ w) for alt in x))
    print("free, unit gains", (result[1:] - result[0]) / len(events))
    for z in (0, 1):
        chosen = [r for r in tests if r[2] == "unit" and r[3] == z]
        print("pairs, matches", z, len(chosen), sum(r[-1] for r in chosen))


if __name__ == "__main__":
    data = Path(sys.argv[1])
    clean = gap_recount(run.inputs(data))
    run.search = verify
    run.match = nearest
    events, series = run.audit(data, clean)
    for tests in series:
        check(events, tests)
