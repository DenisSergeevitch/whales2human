"""Exact lower tail of the excess-match score for persistent copying.

python3 -I experiments/copy-in-groups/exact.py [S19A.csv]
No argument runs the small exhaustive checks only.
"""
from collections import Counter, defaultdict
from fractions import Fraction as F
from importlib.util import module_from_spec, spec_from_file_location
from itertools import permutations, product
from math import comb, factorial, prod
from pathlib import Path
import sys


def buckets(rows, key):
    result = defaultdict(list)
    for row in rows:
        result[key(row)].append(row)
    return list(result.values())


def select(path):
    # Reuse the pinned parent's selection including both of its digest checks.
    parent = Path(__file__).resolve().parents[1] / "heard-type-audit/audit.py"
    spec = spec_from_file_location("audit", parent)
    a = module_from_spec(spec)
    spec.loader.exec_module(a)
    raw = a.T.load(path)
    all_cases = a.opportunities(raw)
    cases = a.corrected(all_cases)
    assert (len(all_cases), len(cases), len({o['grp'] for o in cases})) == (155, 145, 8)
    print("in scope rows", len(raw), "cases", len(all_cases), "kept", len(cases),
          "exclusions", sorted(Counter(w for o in all_cases for w in o['why']).items()))
    prior = {}
    for tag in buckets([r for r in raw if r['wear']], lambda r: r['tag']):
        line = sorted(tag, key=lambda r: r['t0'])
        for p, x in zip(line, line[1:]):
            key = (x['tag'], x['t0'])
            assert key not in prior
            prior[key] = p['t0'], p['typ'], x['date']
    for o in cases:
        o['prev'], typ, o['date'] = prior[o['tag'], o['t']]
        assert typ == o['P']
    return cases


def thin(cases):
    last, keep = {}, []
    targets = {(o['tag'], o['t']) for o in cases}
    print("X reused as P", sum((o['tag'], o['prev']) in targets for o in cases))
    for o in cases:
        if o['prev'] > last.get(o['tag'], -float('inf')):
            keep.append(o)
            last[o['tag']] = o['t']
    return keep


def convolve(a, b):
    c = [0] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            c[i+j] += x*y
    return c


def ways(x, h):
    """Count labelled permutations with exactly j equalities for each j."""
    n = len(x)
    assert n == len(h)
    a, b = Counter(x), Counter(h)
    r = [1]
    for t in sorted(a.keys() & b.keys()):
        r = convolve(r, [comb(a[t], k)*comb(b[t], k)*factorial(k)
                         for k in range(min(a[t], b[t])+1)])
    # r[k]*(n-k)! counts permutations with k matching slots marked.
    w = [0]*(n+1)
    for k, c in enumerate(r):
        for j in range(k+1):
            w[j] += (-1)**(k-j)*comb(k, j)*c*factorial(n-k)
    assert sum(w) == factorial(n) and min(w) >= 0
    return w


def group_stats(group, by_p):
    e = full = F(0)
    w = [1]
    for s in buckets(group, lambda o: (o['tag'], o['P'] if by_p else None)):
        x, h = [o['X'] for o in s], [o['H'] for o in s]
        b = Counter(h)
        e += F(sum(b[v] for v in x), len(h))
        full += len(h) - F(sum(b[v] for v in h), len(h))
        w = convolve(w, ways(x, h))
    assert sum(i*c for i, c in enumerate(w)) == e * sum(w)
    m = sum(o['X'] == o['H'] for o in group)
    return w, e, full, m


def polynomial(groups):
    """Coefficient k sums conditional CDFs for all masks with k switches on."""
    observed = sum(m-e for w, e, full, m in groups)
    coeff = [F(0)]*(len(groups)+1)
    for mask in product((0, 1), repeat=len(groups)):
        limit = observed
        counts = [1]
        for on, (w, e, full, m) in zip(mask, groups):
            if on:
                limit -= full
            else:
                counts = convolve(counts, w)
                limit += e
        coeff[sum(mask)] += F(sum(counts[:max(0, int(limit//1)+1)]), sum(counts))
    return coeff


def tail(coeff, q):
    return sum(c*q**k*(1-q)**(len(coeff)-1-k) for k, c in enumerate(coeff))


def upper(c):
    if tail(c, 1) > F(1, 20):
        return "none"
    lo, hi = 0., 1.
    for _ in range(45):
        mid = (lo+hi)/2
        if tail(c, mid) > .05:
            lo = mid
        else:
            hi = mid
    return f"{hi:.6f}"


def exhaustive():
    for n in range(1, 6):
        for a, b in product(range(n+1), repeat=2):
            x, h = 'A'*a+'B'*(n-a), 'A'*b+'C'*(n-b)
            seen = Counter(sum(i == j for i, j in zip(x, p)) for p in permutations(h))
            assert ways(x, h) == [seen[i] for i in range(n+1)]
    # Two groups with different margins. Directly score every permutation and mask.
    toy = [('aabb', 'aaab'), ('abc', 'bca')]
    groups = [group_stats([dict(tag='t', H=y, X=z) for z, y in zip(x, h)], False)
              for x, h in toy]
    def score(x, h):
        return sum(F(i == j) - F(h.count(i), len(h)) for i, j in zip(x, h))
    threshold = sum(score(x, h) for x, h in toy)
    q = F(3, 10)
    check = F(0)
    for mask in product((0, 1), repeat=2):
        values = [[score(p if on else x, p) for p in permutations(h)]
                  for on, (x, h) in zip(mask, toy)]
        share = F(sum(sum(v) <= threshold for v in product(*values)), prod(map(len, values)))
        check += share * q**sum(mask) * (1-q)**(2-sum(mask))
    assert tail(polynomial(groups), q) == check
    print("exhaustive permutations and two-group score OK")


def report(cases, by_p, detail):
    blocks = buckets(cases, lambda o: o['grp'])
    stats = [group_stats(b, by_p) for b in blocks]
    q = F(3, 10)
    print("\nshuffle", "tag+P" if by_p else "tag", "n", len(cases))
    if detail:
        print("group n match miss expected all-copy-score tag/date")
        for i, (block, (_, e, full, m)) in enumerate(zip(blocks, stats)):
            dates = sorted({o['tag']+'/'+o['date'] for o in block})
            print(i+1, len(block), m, len(block)-m, f"{float(e):.4f} {float(full):.4f}", *dates)
    obs = sum(m-e for _, e, full, m in stats)
    print("matches", sum(s[3] for s in stats), "excess", obs, f"{float(obs):.6f}")
    c = polynomial(stats)
    print("Pr(T<=observed | number of copying groups k=0..G)")
    print(*(f"{float(a/comb(len(stats), k)):.8f}" for k, a in enumerate(c)))
    print("drop  no-switch-term(.30)  total(.30)  q-at-.05")
    for skip in range(-1, len(stats) if detail else 0):
        d = c if skip < 0 else polynomial(stats[:skip]+stats[skip+1:])
        print(f"{skip+1:4}  {float(d[0]*(1-q)**(len(d)-1)):.8f}"
              f"            {float(tail(d, q)):.8f}   {upper(d)}")
    perfect = sum(len(b) == s[3] for b, s in zip(blocks, stats))
    g = len(blocks)
    bound = sum(comb(g, j)*q**j*(1-q)**(g-j) for j in range(perfect+1))
    print("perfect groups", perfect, "/", g, "binomial lower tail at .30", float(bound))
    print("all groups have a miss: minimum groups", next(i for i in range(1, 100) if (1-q)**i <= .05))


if __name__ == '__main__':
    exhaustive()
    if len(sys.argv) > 1:
        cases = select(sys.argv[1])
        disjoint = thin(cases)
        for by_p in (True, False):
            report(cases, by_p, True)
            report(disjoint, by_p, False)
