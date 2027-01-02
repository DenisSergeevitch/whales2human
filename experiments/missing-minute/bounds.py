"""Identification intervals for the published resident-minute design. Run with -I."""
from pathlib import Path
from collections import defaultdict
import csv
import hashlib
import itertools
import numpy as np

D = Path(__file__).resolve().parents[1] / "adeon"
H = {"heading-pairs.csv": "3f813fd2ca99ec8a6b8b51ea6d26f0ac3798aaf2a638c1e89e55c101c33c205d",
     "vertical-minutes.csv": "329478cc4f76296885aff414c4cf6d55b6eb172a6563cec455a87f876c177d93",
     "corrected/vertical-minutes.csv": "090db1560d2633a0e1a38e062c1493c2bbeedf49a78494790a2365056adb9fd2"}


def read(name):
    raw = (D / name).read_bytes().replace(b"\r\n", b"\n")
    assert hashlib.sha256(raw).hexdigest() == H[name]
    return csv.DictReader(raw.decode("ascii").splitlines())


def rows(name):
    mates = set()
    for v in read("heading-pairs.csv"):
        for a, b in itertools.permutations((v["whale_a"], v["whale_b"])):
            mates.add((v["recording"], a, b))
    depths = defaultdict(dict)
    details = {}
    for r in read(name):
        k, w, t = r["recording"], r["whale"], int(r["minute"])
        assert w not in depths[k, t]
        depths[k, t][w] = float(r["depth"])
        details[k] = r["station_day"], int(r["minutes"])
    result = {}
    for k, (day, count) in sorted(details.items()):
        seen = set(depths[k, 0])
        for t in range(1, count-1):
            prev, cur, nxt = (depths[k, j] for j in range(t-1, t+2))
            new = cur.keys() - seen
            for w in sorted(prev.keys() & cur.keys()):
                if new and not any((k, w, a) in mates for a in new):
                    continue
                x = [1., cur[w]-prev[w], (cur[w]-400)/200, len(prev)-1, bool(new)]
                result[day, k, t, w] = (x, nxt.get(w, np.nan)-cur[w])
            seen.update(cur)
    return result


def fit(X, y, count=None):
    # Counts represent repeated copies of a whole station-day.
    Z, a = X[:, :-1], X[:, -1]
    c = np.ones_like(a) if count is None else count
    M = Z.T * c
    r = a - Z @ np.linalg.solve(M @ Z, M @ a)
    denom = c @ (r*r)
    if denom < 1e-8:
        raise np.linalg.LinAlgError("no remaining appearance contrast")
    w = c*r/denom
    missing = np.isnan(y)
    center = w[~missing] @ y[~missing]
    return center, w*missing


def critical(center, slope):
    if slope < 1e-12:
        return np.full(2, np.inf) if abs(center) < 10 else np.zeros(2)
    return np.maximum(0, np.array([10-center, 10+center])/slope)


def endpoints(center, slope, cap):
    return center + np.array([-cap, cap])*slope


def f(a):
    return " ".join(f"{v:.5f}" for v in np.atleast_1d(a))


def report(X, y, days, full=False):
    observed = np.isfinite(y)
    c, weights = fit(X, y)
    s = abs(weights).sum()
    complete, none = fit(X[observed], y[observed])
    assert np.all(none == 0)
    a = X[:, -1] == 1
    print("rows, exposed, missing by exposure (yes,no), days", len(X), a.sum(),
          (~observed & a).sum(), (~observed & ~a).sum(), len(np.unique(days)))
    print("complete, midpoint, D to +10 and -10", f([complete, c]), f(critical(c, s)))
    print("D=30", f(endpoints(c, s, 30)))
    if not full:
        return
    print("|observed change| p50,p95", f(np.percentile(abs(y[observed]), [50, 95])))
    for d in (10, 20, 30, 60, 90):
        print("free", d, f(endpoints(c, s, d)))
    variants = {"free": s, "common": abs(weights.sum()),
                "by appearance": abs(weights[a].sum()) + abs(weights[~a].sum()),
                "appearance only": abs(weights[a]).sum(), "other only": abs(weights[~a]).sum()}
    for label, width in variants.items():
        print(label, "slope", f(width), "D=30 and 60", f(endpoints(c, width, 30)),
              f(endpoints(c, width, 60)), "D to +10 and -10", f(critical(c, width)))
    for sign in (-1, 1):
        filled = np.where(observed, y, sign*30*np.sign(weights))
        beta = np.linalg.lstsq(X, filled, rcond=None)[0][-1]
        assert abs(beta - (c + sign*30*s)) < 1e-8
        print("completed D=30", sign, f(beta), "negative/zero/positive",
              *(np.sum(np.sign(filled[~observed]) == j) for j in (-1, 0, 1)))
    labels, groups = np.unique(days, return_inverse=True)
    n = len(labels)
    drops = []
    for i in range(n):
        b, v = fit(X, y, (groups != i).astype(float))
        drops.append((min(critical(b, abs(v).sum())), labels[i]))
    print("drop-day smallest and largest D to either", *[(f(t), d) for t, d in (min(drops), max(drops))])
    rng = np.random.default_rng(1760)
    boots = []
    for _ in range(5000):
        counts = np.bincount(rng.integers(0, n, n), minlength=n)
        try:
            b, v = fit(X, y, counts[groups])
        except np.linalg.LinAlgError:
            continue
        boots.append([b, abs(v).sum()])
    print("invalid", 5000-len(boots))
    bb, vv = np.array(boots).T
    for d in (0, 10, 20, 30, 60, 90):
        print("outer", d, f([np.percentile(bb-d*vv, 2.5), np.percentile(bb+d*vv, 97.5)]))


def test():
    X = np.array([[1,1,0],[1,2,0],[1,1,1],[1,2,1],[1,3,1]], float)
    y = np.array([np.nan, 5, 2, np.nan, np.nan])
    b, v = fit(X, y)
    vals = []
    for signs in itertools.product([-30, 30], repeat=3):
        z = y.copy()
        z[np.isnan(y)] = signs
        vals.append(np.linalg.lstsq(X, z, rcond=None)[0][-1])
    np.testing.assert_allclose([min(vals), max(vals)], endpoints(b, abs(v).sum(), 30))


if __name__ == "__main__":
    test()
    raw = rows("vertical-minutes.csv")
    fixed = rows("corrected/vertical-minutes.csv")
    print("symmetric difference in keys", len(raw.keys() ^ fixed.keys()))
    for label, data in (("published", raw), ("corrected", fixed)):
        X = np.array([x for x, y in data.values()])
        y = np.array([y for x, y in data.values()])
        days = np.array([k[0] for k in data])
        if data is raw:
            assert (len(X), sum(X[:, -1]), sum(np.isnan(y) & (X[:, -1]==1)), sum(np.isnan(y))) == (1711,237,25,223)
        print(label)
        report(X, y, days, data is fixed)
        if data is fixed:
            k = np.char.startswith(days, "ble")
            print("corrected BLE only")
            report(X[k], y[k], days[k])
