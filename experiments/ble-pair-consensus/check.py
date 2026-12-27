"""Maximum simultaneous support by complete files in two dimensions."""
from collections import Counter
from datetime import datetime, timedelta
from pathlib import Path
import csv
import hashlib

import numpy as np

SOURCE = Path("experiments/two-track-minutes/audit/windows.csv")
DIGEST = "4a0d351c60d878d5cbab48e49138775f3eb6fe21816f0b52f0b7792c1fb20d49"
LENGTHS = (24.935, 89.037, 250., 280.)


def load():
    if hashlib.sha256(SOURCE.read_bytes()).hexdigest() != DIGEST:
        raise ValueError("T-3063 version mismatch")
    with SOURCE.open(encoding="utf8", newline="") as f:
        rows = [r for r in csv.DictReader(f) if r["d_ms"]]
    rows.sort(key=lambda r: (r["A"], r["B"], int(r["minute"])))
    for r in rows:
        utc = datetime.strptime(r["A"], "%Y%m%dT%H%M%SZ")
        utc += timedelta(seconds=60*int(r["minute"]) - 51)
        assert utc.strftime("%Y%m%d") == r["day"]
    pairs = [(r["A"], r["B"]) for r in rows]
    starts = np.cumsum([0, *list(Counter(pairs).values())[:-1]])
    days = np.array([r["day"] for r in rows])
    assert np.array_equal(np.repeat(days[starts], np.diff(np.r_[starts, len(rows)])), days)
    x = np.array([[float(r[k]) for k in ("local_x", "local_y")] for r in rows])
    d = np.array([float(r["d_ms"])/1000 for r in rows])
    return x, d, starts, days


def candidates(x, lo, hi, eps, radius=None):
    # Project the origin onto each boundary. A zero row is constant.
    a, b = np.vstack([x, x]).T
    s = np.r_[lo, hi]
    nonzero = a*a + b*b > 0
    a, b, s = a[nonzero], b[nonzero], s[nonzero]
    norm2 = a*a + b*b
    feet = np.column_stack([a, b]) * (s/norm2)[:, None]
    if radius is not None:
        delta = radius**2 - (feet**2).sum(axis=1)
        ok = delta >= -1e-9
        along = np.column_stack([-b, a]) * np.sqrt(np.maximum(0, delta)/norm2)[:, None]
        return np.vstack([[radius, 0.], (feet+along)[ok], (feet-along)[ok]])
    i, j = np.triu_indices(len(a), 1)
    det = a[i]*b[j] - a[j]*b[i]
    ok = np.abs(det) > eps
    i, j, det = i[ok], j[ok], det[ok]
    corners = np.column_stack([(s[i]*b[j] - s[j]*b[i])/det, (a[i]*s[j] - a[j]*s[i])/det])
    return np.vstack([[0., 0.], feet, corners])


def passes(v, x, lo, hi, starts, tol):
    z = v @ x.T
    minute = (lo-tol <= z) & (z <= hi+tol)
    return np.logical_and.reduceat(minute, starts, axis=1), minute


def summary(hit, length, x, groups):
    votes = hit.sum(axis=1)
    best = votes.max()
    yes = votes == best
    near = length[yes].min()
    far = length[yes].max()
    sets = np.unique(hit[yes], axis=0)
    for keep in sets:
        if not keep.any() or np.linalg.matrix_rank(x[keep[groups]]) < 2:
            far = np.inf
            break
    disk = votes[length <= 89.037 + 1e-8].max()
    return (int(best), int(disk), near, far, len(sets), ~sets.any(axis=0))


def analyze(x, lo, hi, starts, days, tol, eps, primary):
    vectors = candidates(x, lo, hi, eps)
    length = np.linalg.norm(vectors, axis=1)
    hit, minute = passes(vectors, x, lo, hi, starts, tol)
    circles = [passes(candidates(x, lo, hi, eps, r), x, lo, hi, starts, tol)[0]
               for r in LENGTHS]
    out = []
    pair_days = days[starts]
    for day in ["all", *sorted(set(days))]:
        keep = pair_days != day
        ix = days != day
        groups = np.repeat(np.arange(len(starts)), np.diff(np.r_[starts, len(days)]))
        _, group = np.unique(groups[ix], return_inverse=True)
        best, disk, low, high, distinct, never = summary(hit[:, keep], length, x[ix], group)
        fixed = [int(c[:, keep].sum(axis=1).max()) for c in circles]
        assert disk >= max(fixed[:2]) and best >= max(fixed)
        out.append(f"{day} {keep.sum()} {best} {keep.sum()-best} {disk} {best-disk} "
                   + " ".join(map(str, fixed))
                   + f" {low:.3f} {high:.3f} {distinct} {never.sum()}")
        if day == "all":
            tally = Counter(pair_days[never])
            out.append("never by date " + " ".join(f"{d}={tally[d]}" for d in sorted(set(days))))
    if primary:
        best, disk, low, high, distinct, never = summary(minute, length, x, np.arange(len(x)))
        out.append(f"minutes {len(x)} best {best} disk {disk} lengths_m {low:.3f} {high:.3f}"
                   + f" subsets {distinct} never {never.sum()}")
    return out


def tests():
    # Two mutually exclusive strips in x, plus a common y bound.
    x = np.array([[1., 0.], [1., 0.], [0., 1.]])
    lo, hi = np.array([-3., 1., -1.]), np.array([-1., 3., 1.])
    for n in (3, 2):
        v = candidates(x[:n], lo[:n], hi[:n], 1e-12)
        hits, _ = passes(v, x[:n], lo[:n], hi[:n], np.arange(n), 1e-7)
        k, _, a, b, count, _ = summary(hits, np.linalg.norm(v, axis=1), x[:n], np.arange(n))
        assert k == n-1 and count == 2 and a == 1
        assert np.isclose(b, np.sqrt(10) if n == 3 else np.inf)
    circle = candidates(x, lo, hi, 1e-12, 1.)
    assert np.allclose(np.linalg.norm(circle, axis=1), 1.)
    assert passes(circle, x, lo, hi, np.array([0, 2]), 1e-7)[0].sum(axis=1).max() == 1


if __name__ == "__main__":
    tests()
    x, d, starts, days = load()
    print("minutes pairs days", len(x), len(starts), len(set(days)))
    for speeds, h in [((1500,), 14), ((1450, 1550), 14), ((1450, 1550), 32)]:
        lo = np.minimum.reduce([c*(d-.010) for c in speeds]) - 2*h
        hi = np.maximum.reduce([c*(d+.010) for c in speeds]) + 2*h
        print(f"\nc {speeds} H {h}")
        print("omit pairs best fail disk gap at24.935 at89.037 at250 at280 min_m max_m subsets never")
        args = (x, lo, hi, starts, days)
        lines = analyze(*args, 1e-7, 1e-12, len(speeds) == 1)
        if lines != analyze(*args, 1e-8, 1e-14, len(speeds) == 1):
            raise ValueError("abstain on numerical disagreement")
        print(*lines, sep="\n")
