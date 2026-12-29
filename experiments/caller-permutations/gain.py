"""T-4410. A lower bound on gain for fixed type and date quotas."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from pathlib import Path
import sys
import numpy as np
from scipy.optimize import linear_sum_assignment

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bounds
import joint_projection
import sample as s

MICRO = 10**6
NANO = 10**9


def exact_assignment(cost, quotas):
    """Integer primal and dual certificate. Rows are calls, columns names."""
    copies = [j for j, k in enumerate(quotas) for _ in range(k)]
    if not copies:
        return 0
    assert len(copies) == len(cost)
    if len(quotas) == 1:
        return sum(row[0] for row in cost)
    rr, cc = linear_sum_assignment(np.asarray(cost, dtype=np.int64)[:, copies])
    assert list(rr) == list(range(len(cost)))
    who = [copies[j] for j in cc]
    assert Counter(who) == Counter(copies)
    total = sum(v[j] for v, j in zip(cost, who))
    # v[k] - v[j] <= cost[i,k] - cost[i,j] on a row assigned to j.
    n = len(quotas)
    z = [0]*n
    for _ in range(n):
        changed = False
        for row, j in zip(cost, who):
            for k, x in enumerate(row):
                candidate = z[j]+x-row[j]
                if z[k] > candidate:
                    z[k] = candidate
                    changed = True
        if not changed:
            break
    row_prices = [v[j]-z[j] for v, j in zip(cost, who)]
    assert all(p+z[k] <= v[k] for p, v in zip(row_prices, cost) for k in range(n))
    assert total == sum(row_prices)+sum(a*b for a, b in zip(z, quotas))
    return total


def costs(groups, counts, held, beta, separate):
    """One name and one held stratum. Different training rows can optimize
    different affine lower bounds. Quotas in all other groups are relaxed.
    """
    test = groups[held]
    train = [(groups[d], k) for d, k in counts.items() if d != held and k]
    n = sum(k for rows, k in train)
    if n < 2:
        return [0]*len(test), False
    slopes = [0, 2*MICRO] if separate else range(0, 2*MICRO+1, MICRO//8)
    values = []
    for a in slopes:
        lo = hi = 0
        for rows, k in train:
            if separate:
                x = sorted(beta*r.x for r in rows)
                y = sorted(a*r.y for r in rows)
                lo += sum(x[:k])-sum(y[-k:])
                hi += sum(x[-k:])-sum(y[:k])
            else:
                z = sorted(beta*r.x-a*r.y for r in rows)
                lo += sum(z[:k])
                hi += sum(z[-k:])
        values.append((a, lo, hi))
    answer = []
    for r in test:
        first = max(n*(beta*r.x-a*r.y)-hi for a, _, hi in values)
        second = max(lo-n*(beta*r.x-a*r.y) for a, lo, _ in values)
        answer.append(min(first, second)//(n*NANO))
    return answer, True


def lower(rows, brackets, separate=False):
    data = defaultdict(lambda: defaultdict(list))
    quotas = defaultdict(lambda: defaultdict(Counter))
    for r in rows:
        data[r.kind][r.day].append(r)
        quotas[r.kind][r.name][r.day] += 1
    total = F(0)
    n_days = n_rows = 0
    for day, interval in brackets.items():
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
                    v, scored = costs(data[kind], counts, day, beta, separate)
                    per_name.append(v)
                    q.append(counts[day])
                    if scored:
                        n += counts[day]
                loss += exact_assignment(list(zip(*per_name)), q)
            endpoints.append((n, loss))
        assert endpoints[0][0] == endpoints[1][0]
        if n:
            total += F(min(v for _, v in endpoints), n*NANO)
            n_days += 1
            n_rows += n
    return n_days, n_rows, total/n_days


def joint(rows, folds):
    return bounds.all_slopes(rows, folds, projection=joint_projection.direction)


if __name__ == "__main__":
    for key, rows in s.inputs():
        folds = {r.day for r in rows} | {None}
        both = joint(rows, folds)
        print(key, "joint slope range times 10^6", *bounds.outward(both.pop(None)))
        print("training", *bounds.outward((min(v[0] for v in both.values()),
                                           max(v[1] for v in both.values()))))
        for mode in (True, False):
            n, m, v = lower(rows, both, mode)
            print("rectangle" if mode else "supporting lines", n, m,
                  "gain lower times 10^9", v*NANO//1)
