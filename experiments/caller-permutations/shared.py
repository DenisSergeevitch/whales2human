"""T-4410. Gain bound sharing the training means across held assignments."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from itertools import combinations
from pathlib import Path
import sys
import numpy as np
from scipy.optimize import linprog

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bounds
import gain
import sample as s

M = gain.MICRO
N = gain.NANO


def support(train, a, b):
    lo = hi = 0
    for rows, k in train:
        z = sorted(a*r.x+b*r.y for r in rows)
        lo += sum(z[:k])
        hi += sum(z[-k:])
    return lo, hi


def vertices(train, test, n, beta):
    # t = sum y, u = beta * sum x on one training cell.
    l, h = support(train, 0, 1)
    cuts = {F(l), F(h)}
    cuts.update(F(n*v.y) for v in test if l <= n*v.y <= h)
    upper, lower = [], []
    for a in range(-M, 3*M+1, M//8):
        lo, hi = support(train, beta, -a)
        lower.append((a, lo))
        upper.append((a, hi))

    for edge, extreme in ((upper, min), (lower, max)):
        for (a, v), (b, w) in combinations(edge, 2):
            if l*(b-a) <= v-w <= h*(b-a):
                if (b-a)*v+a*(v-w) == extreme((b-a)*z+c*(v-w) for c, z in edge):
                    cuts.add(F(v-w, b-a))
    for t in sorted(cuts):
        m, d = t.numerator, t.denominator
        lo = max(a*m+k*d for a, k in lower)
        hi = min(a*m+k*d for a, k in upper)
        assert lo <= hi
        for u in sorted({lo, hi}):
            yield m, u, d


def profiles(groups, counts, held, beta):
    test = groups[held]
    train = [(groups[d], k) for d, k in counts.items() if d != held and k]
    n = sum(k for rows, k in train)
    if n < 2:
        return np.zeros((1, len(test)), dtype=np.int64), False
    values = set()
    for t, u, d in vertices(train, test, n, beta):
        costs = []
        for r in test:
            dy = M*(d*n*r.y-t)
            dx = d*n*beta*r.x-u
            costs.append((abs(dy)-abs(dy-dx))//(d*n*N))
        values.add(tuple(costs))
    out = np.asarray(sorted(values), dtype=np.int64)
    assert np.abs(out).max() < 100*N
    return out, True


def certify(profiles, quotas, prices):
    """Integer Lagrange bound and one minimizing subset for each name."""
    assert all(abs(int(p)) <= 100*N for p in prices)
    assert len(prices) == sum(quotas) < 10**5
    cuts = []
    total = sum(map(int, prices))
    for j, (rows, k) in enumerate(zip(profiles, quotas, strict=True)):
        reduced = rows-prices
        best = np.partition(reduced, k-1, axis=1)[:, :k].sum(axis=1)
        m = int(best.argmin())
        used = tuple(sorted(np.argsort(reduced[m], kind="stable")[:k].tolist()))
        v = sum(int(rows[m, i]) for i in used)
        total += int(best[m])
        cuts.append((j, used, v))
    return total, cuts


def price(profiles, quotas, limit=32):
    n, m = sum(quotas), len(quotas)
    cost = np.column_stack([v.min(axis=0) for v in profiles]).tolist()
    best = gain.exact_assignment(cost, quotas)
    prices = np.zeros(n, dtype=np.int64)
    seen = set()
    for step in range(limit+1):
        v, cuts = certify(profiles, quotas, prices)
        best = max(v, best)
        if m == 1 or step == limit or all(c in seen for c in cuts):
            break
        seen.update(cuts)
        a = np.zeros((len(seen), n+m))
        rhs = np.zeros(len(seen))
        for r, (j, used, val) in enumerate(sorted(seen)):
            a[r, n+j] = 1.
            a[r, list(used)] = 1.
            rhs[r] = val/N
        fit = linprog(-np.ones(m+n), A_ub=a, b_ub=rhs,
                      bounds=[(-5., 5.)]*n+[(None, None)]*m, method="highs")
        if not fit.success:
            break
        prices = np.rint(fit.x[:n]*N).astype(np.int64)
    return best


def lower(rows, brackets):
    data = defaultdict(lambda: defaultdict(list))
    quotas = defaultdict(lambda: defaultdict(Counter))
    for r in rows:
        data[r.kind][r.day].append(r)
        quotas[r.kind][r.name][r.day] += 1
    total = F(0)
    n_days = n_rows = 0
    for day, interval in sorted(brackets.items()):
        endpoints = []
        for beta in bounds.outward(interval):
            loss = n = 0
            for kind, by_name in quotas.items():
                if day not in data[kind]:
                    continue
                q, per_name = [], []
                for key, counts in by_name.items():
                    if not counts[day]:
                        continue
                    v, scored = profiles(data[kind], counts, day, beta)
                    per_name.append(v)
                    q.append(counts[day])
                    if scored:
                        n += counts[day]
                loss += price(per_name, q)
            endpoints.append((n, loss))
        assert endpoints[0][0] == endpoints[1][0]
        if n:
            total += F(min(v for _, v in endpoints), n*N)
            n_days += 1
            n_rows += n
    return n_days, n_rows, total/n_days


if __name__ == "__main__":
    for key, rows in s.inputs():
        folds = {r.day for r in rows}
        both = gain.joint(rows, folds)
        n, m, v = lower(rows, both)
        print(key, "shared means", n, m, "gain lower times 10^9", v*N//1, flush=True)
