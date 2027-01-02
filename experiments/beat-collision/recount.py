"""Independent row enumeration and Newton fits. Post-score comparisons."""
from collections import Counter, defaultdict
from datetime import date
import csv
import gzip
import itertools
from pathlib import Path
import numpy as np
from scipy.special import expit

HERE = Path(__file__).resolve().parent


def inputs():
    groups = defaultdict(lambda: defaultdict(list))
    for f in (HERE.parent/"s09-wideband-rows").glob("sw_clicks*.gz"):
        with gzip.open(f, "rt") as fp:
            for r in csv.DictReader(fp):
                groups[r["date"]][int(r["whale"])].append(
                    [int(r[k]) if k == "c" else float(r[k]) for k in ("c","pk16","tau_1","tau_2","tau_3")])
    return {d: {k: np.array(sorted(z)) for k, z in by.items()} for d, by in groups.items()}


def windows(x):
    delta = np.diff(x[:, 0])
    for i in range(2, len(x)):
        l, r = delta[i-2:i]
        m = (l+r)/2
        if not (25000 <= m <= 150000 and 5*min(l,r) >= 4*m):
            continue
        yield i, [m/1e5, (r-l)/m, x[i,1], x[i,1]-x[i-1,1]], m


def pairs(groups):
    for d, group in sorted(groups.items()):
        z = np.hstack([x[:,0] for x in group.values()])
        for b, a in itertools.permutations(sorted(group), 2):
            B, A = group[b], group[a]
            other = {i: (vec, m) for i, vec, m in windows(A)}
            for j, xb, period in windows(B):
                t = B[j,0]
                i = np.searchsorted(A[:,0], t, side="left")-1
                if i not in other or t+1.5*period > 23990000:
                    continue
                xa, ma = other[i]
                age = t-A[i,0]
                lag = abs(ma-age-period)
                dist = np.linalg.norm(A[i,2:]-B[j,2:])
                if age >= ma or dist < .08 or 3000 < lag < 9000 or lag > 15000:
                    continue
                near = int(lag<=3000)
                count = int(((z > t-200000) & (z <= t)).sum())
                x = xb+[t/24000000,count]+xa+[dist,age/ma,near]
                end = j+1 == len(B)
                late = end or B[j+1,0] > t+period*1.5
                yield d, int(t), b, a, end, int(late), x


def estimate(X, y, w, test):
    center = w @ X / w.sum()
    scale = np.sqrt(w @ (X-center)**2 / w.sum())
    scale[X.max(0)==X.min(0)] = 1
    U = np.c_[np.ones(len(X)), (X-center)/scale]
    V = np.c_[np.ones(len(test)), (test-center)/scale]
    penalty = np.eye(U.shape[1])
    penalty[0,0] = 0
    beta = np.zeros(U.shape[1])
    for _ in range(100):
        p = expit(U@beta)
        grad = U.T @ ((p-y)*w)+penalty@beta
        curvature = (U.T*(p*(1-p)*w))@U+penalty
        step = np.linalg.solve(curvature, grad)
        beta -= step
        if abs(step).max()<1e-11:
            return expit(V@beta)
    raise ArithmeticError("Newton fit")


def score(rows, buffer=0, split=False):
    keys = [r[0] for r in rows]
    day = np.array([date.fromisoformat(d).toordinal() for d in keys])
    X = np.array([r[-1] for r in rows])
    y = np.array([r[-2] for r in rows])
    counts = Counter(day)
    results = []
    for k in sorted(counts):
        fit, test = abs(day-k)>buffer, day==k
        if len(set(X[test,-1])) < 2:
            continue
        weights = np.array([1/counts[d] for d in day[fit]])
        weights *= len(weights)/sum(weights)
        mult = Counter(r[1] for r, keep in zip(rows,test) if keep)
        ow = [1/mult[r[1]] if split else 1 for r, keep in zip(rows,test) if keep]
        pred = [estimate(X[fit,:n], y[fit], weights, X[test,:n]) for n in (0,6,12,13)]
        results.append([np.average((q-y[test])**2, weights=ow) for q in pred])
    return np.array(results)


def main():
    rows = list(pairs(inputs()))
    print("day directed_rows near near_late flank_late")
    for d in sorted({r[0] for r in rows}):
        day = [r for r in rows if r[0] == d]
        near = [r for r in day if r[-1][-1]]
        print(d, len(day), len(near), sum(r[-2] for r in near),
              sum(r[-2] for r in day)-sum(r[-2] for r in near))
    print("equal_date mean_rate context histories with_warning")
    for name, result in (("primary",score(rows)), ("per_B",score(rows, split=True)),
                         ("adjacent_out",score(rows, buffer=1)),
                         ("exclude_track_ends",score([r for r in rows if not r[4]]))):
        print(name, *(f"{v:.8f}" for v in result.mean(0)))
        if name != "exclude_track_ends":
            line, = [l for l in (HERE/"forecast.txt").read_text().splitlines() if l.startswith(name+" ")]
            np.testing.assert_allclose(result.mean(0)[1:], list(map(float, line.split()[1:4])), atol=6e-8, rtol=0)
    gains = score(rows)[:,1]-score(rows)[:,2]
    print("context minus histories by day", *(f"{v:+.6f}" for v in gains))
    print("omit one date", *(f"{np.delete(gains,i).mean():+.6f}" for i in range(len(gains))))


if __name__ == "__main__":
    main()
