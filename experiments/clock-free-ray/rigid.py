"""Independent response to #3437: common local offset within each series.
Run: python3 -I rigid.py DATA_FOLDER [--details]
All times below in ms. Never change source marks or the selected masks.
"""
import csv
import sys
from bisect import bisect_right
from collections import Counter, defaultdict
from decimal import Decimal
from fractions import Fraction as F
from hashlib import sha256
from itertools import accumulate, permutations
from pathlib import Path

import numpy as np
from scipy.optimize import linprog

S19 = '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'
PAIRS = '61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b'


def read(path, digest):
    if sha256(Path(path).read_bytes()).hexdigest() != digest:
        raise ValueError(f'Unexpected version of {path}')
    with open(path, newline='') as f:
        return list(csv.DictReader(f))


def stamp(row):
    times = [F(row['TsTo']) * 1000]
    for k in range(1, int(row['nClicks'])):
        x = Decimal(row.get('ICI'+str(k)) or 'NaN')
        if not x.is_finite() or x <= 0:
            break
        times.append(1000*F(x))
    return list(accumulate(times))


def masks(s19path, pairpath):
    sides = ('sw090a', 'sw090b')
    data = {i: r for i, r in enumerate(read(s19path, S19), 2) if r['Tag'] in sides}
    linked = [(int(r['line']), int(r['other_line'])) for r in read(pairpath, PAIRS)
              if r['table'] == 'S19A' and (r['tag'], r['other_tag']) == sides]
    counts = Counter(i for pair in linked for i in pair)
    clocks = {i: stamp(r) for i, r in data.items()}
    bad = set()
    for side in sides:
        ordered = sorted((t, i, k) for i, seq in clocks.items() if data[i]['Tag'] == side
                         for k, t in enumerate(seq))
        left = 0
        for z, (t, i, k) in enumerate(ordered):
            while ordered[left][0] < t-1:
                left += 1
            for _, j, h in ordered[left:z]:
                if i != j:
                    bad.update([(i, k), (j, h)])
    def pair_id(a, b):
        return tuple((data[i]['REC'], data[i]['Bout']) for i in [a, b])
    for first, second, n in [(2092, 2377, 156), (2173, 2460, 226)]:
        x, y = [], []
        for a, b in linked:
            if counts[a] != 1 or counts[b] != 1 or pair_id(a, b) != pair_id(first, second):
                continue
            candidates = defaultdict(list)
            for k, t in enumerate(clocks[a]):
                for h, u in enumerate(clocks[b]):
                    if abs(t-clocks[a][0]-u+clocks[b][0]) <= 1:
                        candidates[a, k].append(h)
                        candidates[b, h].append(k)
            for k, t in enumerate(clocks[a]):
                if (a, k) in bad or len(candidates[a, k]) != 1:
                    continue
                h, = candidates[a, k]
                if (b, h) not in bad and len(candidates[b, h]) == 1:
                    x.append((t, a, k))
                    y.append((clocks[b][h], b, h))
        for side in [x, y]:
            side.sort()
            if len(side) != n or min(b[0]-a[0] for a, b in zip(side, side[1:])) <= 2:
                raise ValueError('Mask or rank-order condition failed')
        yield x, y


def speed(ratio):
    t = max(1., float(ratio))**.25
    return 1500*(t-1)/(t+1)


def omit(seq, i):
    return seq if i < 0 else seq[:i]+seq[i+1:]


def kappa(v):
    v = F(v)
    return ((1500+v)/(1500-v))**2


def adj_passes(x, y, R):
    """Exact prefilter of n^2 possible one-omission alignments given R.

    At retained edge i->i+1, the deleted rank is either before both
    (or i), between them (i+1), or after both. Only 3x3 edge states.
    Compare ratio ranks, never rounded ratios.
    """
    n = len(x)
    def options(L, i):
        def edge(j, k):
            t, a, _ = L[j]
            s, b, _ = L[k]
            return s-t, 2*(a != b)
        return edge(i+1, i+2), edge(i, i+2), edge(i, i+1)
    p, q = [], []
    for i in range(n-2):
        for dx, r in options(x, i):
            for dy, s in options(y, i):
                p.append((dx-r)/(dy+s))
                q.append((dy-s)/(dx+r))
    P = sorted(set(p))
    Q = sorted(set(q))
    def index(A, L):
        ranks = {x:i for i, x in enumerate(A)}
        return np.array([ranks[x] for x in L]).reshape(n-2, 3, 3)
    i = np.arange(n-2)
    d = np.arange(n)[:, None]
    state = (d > i).astype(int)+(d > i+1)
    def maxima(M):
        return np.stack([M[i, a, state].max(axis=1) for a in state])
    pi = maxima(index(P, p))
    qi = maxima(index(Q, q))
    limit = np.array([bisect_right(Q, R/a) for a in P])
    return [tuple(map(int, ij)) for ij in np.argwhere(qi < limit[pi])]


def rigid_floor(x, y):
    """Exact necessary bounds on P=Kq and R=K^2=P Q."""
    def edges(seq):
        return [(b-a, i, j) for (a, i, _), (b, j, _) in zip(seq, seq[1:])]
    groups = defaultdict(list)
    p = q = F(0)
    for (d, i, j), (e, k, h) in zip(edges(x), edges(y)):
        r, s = 2*(i != j), 2*(k != h)
        p = max(p, (d-r)/(e+s))
        q = max(q, (e-s)/(d+r))
        if r or s:
            groups[i, j, k, h].append((d+r, e))
    # When two edges use the same ordered row pair on each side,
    # the unknown difference on side B cancels between opposite
    # inequalities. Side A contributes at most r to each increment.
    # All lower and upper bounds on P in the form a+b*R.
    lower, upper = [(p, 0)], [(0, 1/q)]
    R = F(1)
    for same in groups.values():
        for (xi, yi), (xj, yj) in permutations(same, 2):
            t = yi-yj
            if t == 0:
                R = max(R, xj/xi)
            elif t > 0:
                upper.append((-xj/t, xi/t))
            else:
                lower.append((-xj/t, xi/t))
    for a, b in lower:
        for c, d in upper:
            R = max(R, (a-c)/(d-b))
    P = max(a+b*R for a, b in lower)
    return P, R/P


def snap(sol, rows, rhs):
    """Recover active equalities over rationals, then check the entire box."""
    base = {}
    for row, b in zip(rows, rhs, strict=True):
        if abs(np.dot(np.array(row, float), sol)-float(b)) > 1e-8:
            continue
        vals = {i:F(a) for i, a in enumerate(row) if a}
        c = F(b)
        while vals:
            k = min(vals)
            a = vals.pop(k)
            if k not in base:
                base[k] = c/a, {i:t/a for i, t in vals.items()}
                break
            const, coeff = base[k]
            c -= a*const
            for j, t in coeff.items():
                v = vals.get(j, 0)-a*t
                if v:
                    vals[j] = v
                else:
                    vals.pop(j, None)
    out = [F(str(float(v))) for v in sol]
    for k in reversed(sorted(base)):
        c, a = base[k]
        out[k] = c-sum(t*out[i] for i, t in a.items())
    if any(sum(a*v for a, v in zip(row, out) if a) > b for row, b in zip(rows, rhs)):
        raise ValueError('no valid rational certificate')
    return out


def witness(x, y, P, Q, other=F(1)):
    """Rational certificate in local ms, with a single offset per S19A row."""
    keys = sorted({a for _, a, _ in x+y})
    I = {a: i for i, a in enumerate(keys)}
    rows, rhs = [], []
    for line in keys:
        for side in (-1, 1):
            row = [0]*len(keys)
            row[I[line]] = side
            rows.append(row)
            rhs.append(F(1) if line in (2180, 2181, 2467, 2468) else other)
    for L, A, B in [(P, x, y), (Q, y, x)]:
        for i in range(1, len(x)):
            row = [0]*len(keys)
            row[I[A[i][1]]] += 1
            row[I[A[i-1][1]]] -= 1
            row[I[B[i][1]]] -= L
            row[I[B[i-1][1]]] += L
            rows.append(row)
            rhs.append(L*(B[i][0]-B[i-1][0])-(A[i][0]-A[i-1][0]))
    fit = linprog([0]*len(keys), np.array(rows, float), np.array(rhs, float),
                  bounds=(None, None), method='highs-ds')
    if not fit.success:
        raise ValueError(fit.message)
    shifts = dict(zip(keys, snap(fit.x, rows, rhs), strict=True))
    # Recheck every corrected increment directly, separately from the LP.
    def corrected(seq):
        times = [t+shifts[a] for t, a, _ in seq]
        return [u-t for t, u in zip(times, times[1:])]
    for a, b in zip(corrected(x), corrected(y), strict=True):
        if not (a > 0 and b > 0 and a <= P*b and b <= Q*a):
            raise ValueError('invalid corrected interval')
    return shifts


def restricted(x, y, details):
    """Second exchange only. Post hoc changes to the allowance on other rows."""
    target = {2180, 2181, 2467, 2468}
    def ratio(i):
        if target.intersection([x[i][1], x[i+1][1], y[i][1], y[i+1][1]]):
            raise ValueError('expected unaffected ranks')
        return (x[i+1][0]-x[i][0])/(y[i+1][0]-y[i][0])
    p = ratio(35)
    q = 1/ratio(31)
    if p*q <= kappa(F(10))**2:
        raise ValueError('expected obstruction absent')
    print('others fixed, no drops: P >=', p, 'Q >=', q, 'lower bound m/s', f'{speed(p*q):.6f}')
    K = kappa(10)
    q = F("0.9968230153530987")  # rationalized from an initial free-rate LP
    certificate = witness(x, y, K*q, K/q, F(1, 2))
    print('others at +/-0.5 ms, no drops: 10 m/s accepted')
    if details:
        print('  restricted q and shifts', q, certificate)


def show(x, y, P, Q, details):
    shifts = witness(x, y, P, Q)
    print('  P', P, 'Q', Q, 'K^2', P*Q, 'speed', f'{speed(P*Q):.6f}', 'm/s')
    selected = [2180, 2467, 2181, 2468]
    if all(i in shifts for i in selected):
        print('  shifts 2180/2467, 2181/2468', [int(shifts[i]) for i in selected])
        if [shifts[i] for i in selected] != [1, -1, -1, 1]:
            raise ValueError('unexpected extremal shifts')
    if details:
        print('  local shifts in ms', shifts)


def main(folder, details):
    samples = masks(folder/'s19a.csv', folder/'pairs.csv')
    for (x, y), seed in zip(samples, [28, 117], strict=True):
        print(len(x), 'marks per tag, no omission')
        p, q = rigid_floor(x, y)
        show(x, y, p, q, details)
        # Start with one proposed deletion. A feasible witness gives an upper
        # bound. Any solution at least as good must pass the necessary screen.
        a, b = omit(x, seed), omit(y, seed)
        P, Q = rigid_floor(a, b)
        print('one omission, proposed ranks', seed, seed)
        show(a, b, P, Q, details)
        R = P*Q
        if p*q <= R:
            raise ValueError('uncut alignment did at least as well')
        possible = adj_passes(x, y, R)
        if (seed, seed) not in possible:
            raise ValueError('screen lost a feasible proposal')
        print(len(x)**2, 'omission pairs tested, survivors', possible)
        for i, j in possible:
            u, v = omit(x, i), omit(y, j)
            r, s = rigid_floor(u, v)
            if r*s < R:
                raise ValueError('unresolved lower bound')
            print('  ranks', i, j, 'marks', x[i][1:], y[j][1:], 'floor K^2', r*s)
            if r*s == R and (i, j) != (seed, seed):
                show(u, v, r, s, details)
    restricted(x, y, details)


if __name__ == '__main__':
    if len(sys.argv) not in (2, 3) or len(sys.argv) == 3 and sys.argv[2] != '--details':
        raise SystemExit('usage: python3 -I rigid.py DATA_FOLDER [--details]')
    main(Path(sys.argv[1]), len(sys.argv) == 3)
