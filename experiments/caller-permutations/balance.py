"""T-4410. Add exact balance of training sums to the shared means bound."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from pathlib import Path
import sys
import numpy as np
from scipy.optimize import linprog

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bounds
import coupled
import joint_projection
import gain
import sample as s
import shared

M, N = shared.M, shared.N


def candidates(train, test, beta, scored):
    """One finite menu of feasible-region vertices for the relaxed problem."""
    n = sum(k for rows, k in train)
    if not n:
        assert not scored
        return np.zeros((1, len(test)), dtype=np.int64), [(F(0), F(0))]
    assert beta > 0
    sums, matrix = [], []
    for t, u, d in shared.vertices(train, test if scored else [], n, beta):
        sums.append((F(u, d*beta*s.UNIT), F(t, d*s.UNIT)))
        row = []
        for r in test:
            dy = M*(d*n*r.y-t)
            dx = d*n*beta*r.x-u
            row.append((abs(dy)-abs(dy-dx))//(d*n*N) if scored else 0)
        matrix.append(row)
    assert all(abs(v) < 100*N for row in matrix for v in row)
    return np.array(matrix, dtype=np.int64), sums


def certify(profiles, target, prices):
    """Dual bound for any integer prices. No LP result is trusted."""
    n = len(prices)-2
    assert all(abs(int(p)) <= 100*N for p in prices)
    assert n == sum(k for k, _, _ in profiles) < 10**5
    def charge(xy):
        return int(prices[n])*xy[0]+int(prices[n+1])*xy[1]
    total = sum(map(int, prices[:n]))+charge(target)
    cuts = []
    for j, (k, rows, sums) in enumerate(profiles):
        if k:
            reduced = rows-prices[None, :n]
            best = np.partition(reduced, k-1, axis=1)[:, :k].sum(axis=1)
        else:
            best = [0]*len(sums)
        val, m = min((int(q)-charge(xy), i) for i, (q, xy) in enumerate(zip(best, sums)))
        used = ()
        if k:
            used = tuple(sorted(np.argsort(reduced[m], kind="stable")[:k].tolist()))
        v = sum(int(rows[m, i]) for i in used)
        total += val
        cuts.append((j, m, used, v))
    return total//1, cuts


def price(profiles, target, limit=60):
    n, m = sum(k for k, _, _ in profiles), len(profiles)
    prices = np.zeros(n+2, dtype=np.int64)
    cost = np.column_stack([v.min(axis=0) for k, v, _ in profiles if k]).tolist()
    best = gain.exact_assignment(cost, [k for k, _, _ in profiles if k])
    seen = set()
    for step in range(limit+1):
        v, cuts = certify(profiles, target, prices)
        best = max(v, best)
        if step == limit or all(c in seen for c in cuts):
            break
        seen.update(cuts)
        a = np.zeros((len(seen), n+2+m))
        rhs = np.zeros(len(seen))
        for r, (j, t, used, val) in enumerate(sorted(seen)):
            a[r, n+2+j] = 1.
            a[r, n:n+2] = profiles[j][2][t]
            a[r, list(used)] = 1.
            rhs[r] = val/N
        c = np.ones(n+2+m)
        c[n:n+2] = target
        fit = linprog(-c, A_ub=a, b_ub=rhs, bounds=[(-5., 5.)]*(n+2)+[(None, None)]*m,
                      method="highs")
        if not fit.success:
            break
        prices = np.rint(fit.x[:n+2]*N).astype(np.int64)
    return best


def stratum(data, quotas, held, beta):
    test = data[held]
    available = {d: len(v) for d, v in data.items() if d != held}
    target = tuple(F(sum(getattr(r, key) for d in available for r in data[d]), s.UNIT)
                   for key in ("x", "y"))
    menu = []
    total = 0
    for counts in quotas.values():
        k = counts[held]
        if not k or sum(counts.values())-k < 2:
            continue
        train = [(data[d], size) for d, size in counts.items() if d != held and size]
        for d in available:
            available[d] -= counts[d]
        total += k
        menu.append((k, *candidates(train, test, beta, True)))
    if not total:
        return 0, 0
    # All other names combined must absorb these training and held rows.
    train = [(data[d], k) for d, k in available.items() if k]
    if train or total < len(test):
        menu.append((len(test)-total, *candidates(train, test, beta, False)))
    if len(menu) == 1 or all(len(sums) == 1 for k, rows, sums in menu):
        return price(menu, target, 0), total
    return price(menu, target), total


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
                if day in data[kind]:
                    v, k = stratum(data[kind], by_name, day, beta)
                    loss += v
                    n += k
            endpoints.append((n, loss))
        assert endpoints[0][0] == endpoints[1][0]
        if n:
            total += F(min(v for _, v in endpoints), n*N)
            n_days += 1
            n_rows += n
    return n_days, n_rows, total/n_days


if __name__ == "__main__":
    for key, rows in reversed(list(s.inputs())):
        folds = {r.day for r in rows}
        both = coupled.all_slopes(rows, joint_projection.direction)
        print(key, 'coupled', *bounds.outward(both.pop(None)))
        n, m, v = lower(rows, both)
        print(key, "balanced", n, m, "gain lower times 10^9", v*N//1, flush=True)
