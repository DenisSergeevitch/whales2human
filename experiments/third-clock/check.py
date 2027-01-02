"""Replay T-3786 and test earlier clock calibration on the third receiver."""
from hashlib import sha256
from pathlib import Path
import sys
from types import SimpleNamespace
from unittest.mock import patch

import numpy as np
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import maximum_bipartite_matching

SOURCE = Path(__file__).resolve().parents[1] / "echo-ears"
HASHES = {
    "arrivals_test.csv": "decc47f0eb4780967cc12567bda6b0e1d31d25c85e1371a1201c32d08812d730",
    "lines_test.csv": "e71b18920d5f7dd76bad0232e6207e507824c7123861f67c4d98ffc2f1dfd6b5",
    "published.csv": "4ae5327b3ab01f4be384bfada1e426ae41dba8f0718387c99954f3e72b3e86c1",
    "count.py": "8533ea327b691e3ee857307262846f494ac0be522453fe5ba6fe6cd3b79c1613",
    "ears.py": "0ed3a45e1fc04e3b5574f217a7ec564d84e713679f02902e1ab32719fc70aae7",
}
GRID = np.arange(-110, 111, 2)
SHIFTS = [s for s in range(-13, 14) if s]
PARENT = {"I": (2183, 19, 11), "H": (1524, 31, 17), "G": (1114, 19, 13)}


def source_code():
    for file, digest in HASHES.items():
        data = (SOURCE / file).read_bytes().replace(b"\r\n", b"\n")
        assert sha256(data).hexdigest() == digest, file
    # Run the original Python bodies. The only Numba use is @njit(cache=True).
    # Scope the identity decorator to these two imports. No compiled cache.
    plain = SimpleNamespace(njit=lambda **options: lambda fn: fn)
    assert "count" not in sys.modules and "ears" not in sys.modules
    with patch.dict(sys.modules, numba=plain):
        sys.path.insert(0, str(SOURCE))
        try:
            import count
            import ears
        finally:
            sys.path.pop(0)
    assert Path(count.__file__).resolve() == (SOURCE / "count.py").resolve()
    assert Path(ears.__file__).resolve() == (SOURCE / "ears.py").resolve()
    return count, ears


def fits():
    count, ears = source_code()
    peaks, xyz, lines = count.load("test")
    water = ears.Water()
    path = count.judge(np.arange(615., 1476., 20.))[0]
    for omitted in "IHG":
        m = "GHI".index(omitted)
        pair = [i for i in range(3) if i != m]
        print("fitting, holding out", omitted, flush=True)
        solution = ears.whales([peaks[i] for i in pair], xyz[pair],
                               [lines[i] for i in pair], water, many=1,
                               side=count.side(xyz[pair], path))[0]["way"]

        def arrivals(t):
            places = ears.at(solution, t)
            return np.array([t + ears.slope(places, xyz, j, water)[0]
                             for j in (m, m+3)])

        raw = solution["made"]
        ordered = np.sort(raw)
        groups = np.split(ordered, np.flatnonzero(np.diff(ordered) > .008) + 1)
        t = np.array([np.median(g) for g in groups])
        yield omitted, peaks[m], arrivals(raw), t, arrivals(t)


def window(peaks, pred):
    low, high = pred - .005, pred + .005
    return np.searchsorted(peaks, low), np.searchsorted(peaks, high, side="right")


def original(peaks, raw, name):
    numbers = [raw.shape[1]]
    for kind, due in zip(("direct", "echo"), raw):
        lo, hi = window(peaks, due[None, :] + GRID[:, None] / 1000)
        hits = (lo < hi).sum(axis=1)
        i = int(hits.argmax())
        count = int(hits[i])
        numbers.append(round(100*count/len(due)))
        controls, raw_controls = [], []
        for s in SHIFTS:
            a, b = window(peaks, due[None, :] + s + GRID[:, None] / 1000)
            rates = (a < b).sum(axis=1)
            controls.append(int(max(rates)))
            raw_controls.append(int(rates[len(GRID)//2]))
        print("original", name, kind, len(due), "grid ms", GRID[i], "hits", count,
              "controls median, max", np.median(controls), max(controls),
              "zero", hits[len(GRID)//2], "controls median, max",
              np.median(raw_controls), max(raw_controls))
    assert tuple(numbers) == PARENT[name], numbers


def one_to_one(left, right):
    # Earliest unused feasible peak for each prediction in sorted order.
    # An optimal matching can always use it by interchanging crossing edges.
    free, n = 0, 0
    for i in np.flatnonzero(left < right):
        candidate = max(free, left[i])
        if candidate < right[i]:
            free, n = candidate+1, n+1
    return n


def graph_check(peaks, pred):
    # Independent exhaustive edge construction and bipartite matching.
    edges = csr_matrix(np.abs(pred[:, None] - peaks[None, :]) <= .005)
    assigned = maximum_bipartite_matching(edges, perm_type="column")
    return int((assigned >= 0).sum())


def best(peaks, pred):
    ordered = np.sort(pred)
    lo, hi = window(peaks, ordered[None, :] + GRID[:, None] / 1000)
    hits = [one_to_one(a, b) for a, b in zip(lo, hi)]
    chosen = int(np.argmax(hits))
    return int(GRID[chosen]), hits[chosen]


def score(peaks, due, offset, verify=False):
    pred = np.sort(due) + offset / 1000
    n = one_to_one(*window(peaks, pred))
    if verify:
        assert n == graph_check(peaks, pred)
    return n


def assess(n, actual, controls):
    med, high = np.median(controls), max(controls)
    return float(med), high, bool(actual > high and (actual-med)*10 >= n)


def analyse(name, peaks, t, due, end=1380):
    train = (t >= 630) & (t < 930)
    test = (t >= 960) & (t < end)
    a, b = due[:, train], due[:, test]
    n = int(test.sum())
    print(name, "clustered", len(t), "training", train.sum(), "scoring", n, "end", end)
    if min(train.sum(), n) < 100:
        print("insufficient support")
        return None
    # Earliest loss at H is in file time. Apply published clock correction.
    start = 600 - (0 if name == "I" else 2.3395)
    stop = {"H": 1396.345-2.3395, "I": 1500, "G": 1500-2.3395}[name]
    pad = 13 + .110 + .005
    left, right = a.min()-pad, b.max()+pad
    print("shifted windows", left, right, "coverage", start, stop)
    assert a.max()+pad < b.min()-pad
    if left < start or right >= stop:
        print("unresolved coverage")
        return None
    offset, fitted = best(peaks, a[0])
    assert fitted == score(peaks, a[0], offset, True)
    print("direct training offset ms", offset, "matched", fitted)
    displaced = [best(peaks, a[0]+s)[0] for s in SHIFTS]
    thirds = np.arange(1, 4)*(end-960)/3 + 960
    masks = [(t[test] >= lo) & (t[test] < hi)
             for lo, hi in zip([960, *thirds[:-1]], thirds)]
    outcome = []
    for kind, probe in zip(("direct", "echo"), b):
        zero = score(peaks, probe, 0, True)
        actual = score(peaks, probe, offset, True)
        first, optimum = best(peaks, probe)
        assert optimum == score(peaks, probe, first, True)
        nulls = {
            "zero": [score(peaks, probe+s, 0) for s in SHIFTS],
            "frozen": [score(peaks, probe+s, offset) for s in SHIFTS],
            "refit": [score(peaks, probe+s, x) for s, x in zip(SHIFTS, displaced)],
            "hindsight": [best(peaks, probe+s)[1] for s in SHIFTS],
        }
        print(name, kind, "hindsight shift ms", first)
        for (label, controls), observed in zip(nulls.items(), (zero, actual, actual, optimum)):
            median, maximum, good = assess(n, observed, controls)
            print(label, "hits", observed, "of", n, "median", median,
                  "max", maximum, "at", SHIFTS[controls.index(maximum)], "pass", good)
        outcome.append(all(assess(n, actual, nulls[k])[2] for k in ("frozen", "refit")))
        print("thirds (frozen, zero, total)", [(score(peaks, probe[m], offset),
              score(peaks, probe[m], 0), int(m.sum())) for m in masks])
        dist = np.min(np.abs(peaks[None, :] - (probe[:, None]+offset/1000)), axis=1)
        miss = np.flatnonzero(dist > .005)
        if len(miss):
            j = miss[0]
            print("first empty calibrated window, emission s", round(t[test][j], 3),
                  "nearest peak ms away", round(dist[j]*1000, 2))
    return outcome


def synthetic():
    for peaks, pred in [([1.], [.997, 1.003]), ([.999, 1.004], [1., 1.008]),
                        ([.006], [0.]), ([0., .01], [.005, .011])]:
        score(np.array(peaks), np.array(pred), 0, True)
    assert score(np.array([1.]), np.array([.997, 1.003]), 0) == 1
    assert best(np.array([1.]), np.array([.970])) == (26, 1)
    assert assess(100, 11, [1]*26)[2]
    assert not assess(100, 11, [0]*25+[11])[2]


def run(source):
    synthetic()
    views = list(source)
    assert [r[0] for r in views] == list("IHG")
    for name, peaks, raw, t, due in views:
        assert np.all(np.diff(peaks) >= 0)
        original(peaks, raw, name)
    results = [analyse(m, p, t, d) for m, p, _, t, d in views]
    print("primary direct criterion", "unresolved" if None in results else
          "pass" if all(r[0] for r in results) else "fail")
    print("Post hoc common window, 6 s shorter, to keep all controls before the H loss")
    for m, p, _, t, d in views:
        analyse(m, p, t, d, end=1374)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions to verify the inputs and matchers")
    run(fits())
