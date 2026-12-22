"""Exact binary transport and Brier gain. No floating point decisions."""

from collections import Counter, defaultdict
from fractions import Fraction as Q
from functools import lru_cache
from itertools import accumulate, combinations, product
from math import lcm

from samples import GOAL, gain, groups, weights


def clip(a, hi=1):
    return min(Q(hi), max(Q(0), a))


def fit_weights(rows, flags=None, by_date=False):
    """One independent shrinkage w in [0,1] per (flag, count), as in #932."""
    if flags is None:
        flags = [r.z for r in rows]
    parts = defaultdict(lambda: [Q(0), Q(0)])
    for r, z, w in zip(rows, flags, weights(rows), strict=True):
        key = (r.day, z, r.n(z)) if by_date else (z, r.n(z))
        d = r.d(z)
        parts[key][0] += w * r.e * d
        parts[key][1] += w * d * d
    coefs = {}
    value = Q(0)
    for k, (a, b) in parts.items():
        t = clip(a / b) if b else Q(0)
        coefs[k] = t
        value += 2 * a * t - b * t * t
    return value, coefs


def step(r, z, coefs=None):
    if coefs is None:
        return r.adjust(z)
    return coefs.get((z, r.n(z)), Q(0)) * r.d(z)


def g(r, z, coefs=None):
    s = step(r, z, coefs)
    return s * (2 * r.e - s)


def prefix(row, block, lead=None, clock="now"):
    """Allowed numbers of 1s in prefixes of a word, from the two supplies."""
    if lead is None:
        return None
    avail = []
    for i in block:
        limit = row[i].q.now + lead
        ready = [row[j].z for j in block if getattr(row[j].q, clock) <= limit]
        avail.append((len(avail) + 1 - ready.count(0), ready.count(1)))
    return avail


def word(xs, k, pref=None, forced=None):
    """Choose k positions in time order. xs are integer utilities of a one.
    pref bounds prefix counts. forced maps local positions to bits.
    """
    forced = forced or {}
    if pref is None and not forced:
        return sum(1 << j for j in sorted(range(len(xs)), key=xs.__getitem__, reverse=True)[:k])
    dp = {0: (0, 0)}
    n = len(xs)
    for pos, val in enumerate(xs):
        next_dp = {}
        a, b = pref[pos] if pref is not None else (0, k)
        for h, (s, mask) in dp.items():
            for z in (forced[pos],) if pos in forced else (0, 1):
                idx = h + z
                if not max(a, k - (n - pos - 1)) <= idx <= min(k, b):
                    continue
                opt = (s + z * val, mask | (z << pos))
                if idx not in next_dp or opt > next_dp[idx]:
                    next_dp[idx] = opt
        dp = next_dp
    return dp[k][1] if k in dp else None


def integer_util(values):
    scale = lcm(*(x.denominator for x in values))
    return [int(x * scale) for x in values], scale


def witness(rows, flags, lead=None, clock="now"):
    """An explicit permutation by chronological type, respecting deadlines."""
    perm = [None] * len(rows)
    for bs in groups(rows):
        for z in (0, 1):
            t = [i for i in bs if flags[i] == z]
            s = sorted((i for i in bs if rows[i].z == z), key=lambda j: getattr(rows[j].q, clock))
            for i, j in zip(t, s, strict=True):
                assert lead is None or getattr(rows[j].q, clock) <= rows[i].q.now + lead
                perm[i] = j
    assert sorted(perm) == list(range(len(rows)))
    return perm


def best_fixed(rows, lead=None, clock="now", coefs=None):
    selected = [None] * len(rows)
    for bs in groups(rows):
        xs, _ = integer_util([g(rows[i], 1, coefs) - g(rows[i], 0, coefs) for i in bs])
        mask = word(xs, sum(rows[i].z for i in bs), prefix(rows, bs, lead, clock))
        for j, i in enumerate(bs):
            selected[i] = (mask >> j) & 1
    witness(rows, selected, lead, clock)
    return gain(rows, [step(r, z, coefs) for r, z in zip(rows, selected, strict=True)]), selected


def family(rows, lead=None, clock="now"):
    """Exact joint optimization of #932 weights and binary assignment.
    For the common split, d0=-m/(15-m)*d1. Use u=w1, v=m/(15-m)*w0.
    Relative gain for flag 1 over 0 is (u+v)*(A_i-(u-v)*B_i).
    Maximize the line envelope by recursively checking its intersections.
    Exceptional cell sizes are handled by fixing their assigned bits.
    """
    gs = groups(rows)
    m = Counter(r.n1 for r in rows).most_common(1)[0][0]
    assert 0 < m <= 7
    exceptions = [i for i, r in enumerate(rows) if r.n1 != m]
    if len(exceptions) > 10:
        raise ValueError("Branch search intended for few tied MADs")
    w = weights(rows)
    ratio = Q(m, 15 - m)
    a = [2 * r.e * r.d(1) * h if r.n1 == m else Q(0) for r, h in zip(rows, w, strict=True)]
    b = [r.d(1) ** 2 * h if r.n1 == m else Q(0) for r, h in zip(rows, w, strict=True)]
    v, _ = integer_util(a + b)
    a, b = v[: len(rows)], v[len(rows) :]
    mats = [(bs, sum(rows[i].z for i in bs), prefix(rows, bs, lead, clock)) for bs in gs]
    best = None
    tested = 0
    for bits in product((0, 1), repeat=len(exceptions)):
        assigned = dict(zip(exceptions, bits, strict=True))
        use = [
            (bs, k, pf, {j: assigned[i] for j, i in enumerate(bs) if i in assigned})
            for bs, k, pf in mats
        ]

        def solve(t, use=use):
            # Maximizing the same linear functional is separable by block.
            s = [0] * len(rows)
            for bs, k, pf, forced in use:
                score = [a[i] * t.denominator - b[i] * t.numerator for i in bs]
                mask = word(score, k, pf, forced)
                if mask is None:
                    return None
                for j, i in enumerate(bs):
                    s[i] = (mask >> j) & 1
            return (
                sum(e for e, z in zip(a, s, strict=True) if z),
                sum(e for e, z in zip(b, s, strict=True) if z),
                tuple(s),
            )

        left = solve(-ratio)
        if left is None:
            continue
        right = solve(Q(1))
        found = {left[:2]: left, right[:2]: right}
        stack = [(left, right)]
        while stack:
            p, q = stack.pop()
            if p[1] == q[1]:
                assert p[0] == q[0]
                continue
            t = Q(p[0] - q[0], p[1] - q[1])
            assert -ratio <= t <= 1
            z = solve(t)
            if z[0] - p[0] > (z[1] - p[1]) * t:
                assert z[:2] not in found
                found[z[:2]] = z
                stack.extend([(p, z), (z, q)])
        for _, _, s in found.values():
            score, ws = fit_weights(rows, s)
            tested += 1
            if best is None or score > best[0]:
                best = score, s, ws
    maximum, s, coefs = best
    witness(rows, s, lead, clock)
    assert maximum == gain(rows, [step(r, z, coefs) for r, z in zip(rows, s, strict=True)])
    return maximum, s, coefs, tested


def lead_threshold(rows, free=False, clock="now"):
    gs = groups(rows)
    choices = sorted(
        {0}
        | {
            max(0, getattr(rows[j].q, clock) - rows[i].q.now)
            for bs in gs
            for i, j in combinations(bs, 2)
        }
    )

    @lru_cache(None)
    def query(h):
        return (family if free else best_fixed)(rows, h, clock)[0]

    lo, hi = -1, len(choices)
    while lo + 1 < hi:
        mid = (lo + hi) // 2
        if query(choices[mid]) >= GOAL:
            hi = mid
        else:
            lo = mid
    if hi == len(choices):
        assert query(choices[-1]) < GOAL
        return None, query(choices[-1]), None, []
    h = choices[hi]
    assert (not h or query(h - 1) < GOAL) and query(h) >= GOAL
    new = [
        (i, j)
        for bs in gs
        for i, j in combinations(bs, 2)
        if getattr(rows[j].q, clock) - rows[i].q.now == h
    ]
    return h, query(h - 1) if h else None, query(h), new


def cost_counts(rows, flags):
    exchanges = 0
    futures = 0
    for bs in groups(rows):
        d = list(accumulate((flags[i] - rows[i].z for i in bs), initial=0))
        assert d[-1] == 0
        exchanges += sum(flags[i] > rows[i].z for i in bs)
        futures += max(d) - min(d)
    return exchanges, futures


def budget(rows, mode="future", coefs=None):
    """All caps for the fixed score. Exact upper bound attained with one word."""
    if mode not in ("future", "swaps"):
        raise ValueError(mode)
    gs = groups(rows)
    baseline = gain(rows, [step(r, r.z, coefs) for r in rows])
    if best_fixed(rows, coefs=coefs)[0] < GOAL:
        return None
    values, den = integer_util(
        [w * (g(r, 1, coefs) - g(r, 0, coefs)) for r, w in zip(rows, weights(rows), strict=True)]
    )
    choices = []
    for bs in gs:
        k = sum(rows[i].z for i in bs)
        pref = list(accumulate(rows[i].z for i in bs))
        utilities = [values[i] for i in bs]
        base = sum(v * rows[i].z for v, i in zip(utilities, bs, strict=True))
        front = []
        for cap in range(min(k, len(bs) - k) + 1):
            if mode == "future":
                options = []
                for d in range(cap + 1):
                    mask = word(utilities, k, [(h - d, h - d + cap) for h in pref])
                    options.append(
                        (sum(v for l, v in enumerate(utilities) if (mask >> l) & 1), mask)
                    )
                score, mask = max(options)
            else:
                p = [rows[i].z for i in bs]
                on = sorted((i for i, z in enumerate(p) if z), key=utilities.__getitem__)
                off = sorted(
                    (i for i, z in enumerate(p) if not z), key=utilities.__getitem__, reverse=True
                )
                for i, j in zip(on[:cap], off[:cap], strict=True):
                    if utilities[i] < utilities[j]:
                        p[i], p[j] = 0, 1
                mask = sum(z << i for i, z in enumerate(p))
                score = sum(z * u for z, u in zip(p, utilities, strict=True))
            if not front or score - base > front[-1][1]:
                front.append((cap, score - base, mask))
        choices.append(front)
    dp = {0: (0, [])}
    for options in choices:
        nxt = {}
        for used, (s, ls) in dp.items():
            for k, v, mask in options:
                if used + k not in nxt or nxt[used + k][0] < s + v:
                    nxt[used + k] = (s + v, ls + [mask])
        dp = nxt
    h = min(j for j, (g0, _) in dp.items() if baseline + Q(g0, den) >= GOAL)
    before = baseline + Q(max([s for j, (s, _) in dp.items() if j < h], default=0), den)
    win = baseline + Q(dp[h][0], den)
    flags = [0] * len(rows)
    for bs, mask in zip(gs, dp[h][1], strict=True):
        for j, i in enumerate(bs):
            flags[i] = (mask >> j) & 1
    assert gain(rows, [step(r, z, coefs) for r, z in zip(rows, flags, strict=True)]) == win
    assert cost_counts(rows, flags)[int(mode == "future")] == h
    return h, before, win, flags
