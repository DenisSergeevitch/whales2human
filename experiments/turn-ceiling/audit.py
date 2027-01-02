"""Independent scalar separation and mixture checks for the turn game."""
from collections import Counter
from fractions import Fraction as F
from functools import cache
from hashlib import sha256
from itertools import combinations, permutations
from math import gcd, lcm
from pathlib import Path
import json
import runpy
import sys


READER = 'ba437d222ee2f6cb4e7a15ae01d0c85217cec94b51955f099138a12bb8a509cf'
BUDGETS = (0, 1, 2, 3, 4, 6, 8, 12, 16)
COUNTS = {'sw119': 29, 'sw078': 1, 'sw090': 55, 'sw091': 30, 'sw133': 1}


def maps(left, right):
    """All partial injections from the first alphabet into the second."""
    a, b = sorted(set(left)), sorted(set(right))
    assert min(a+b) > 0
    for k in range(min(len(a), len(b))+1):
        for ids in combinations(a, k):
            for names in permutations(b, k):
                m = dict(zip(ids, names))
                yield tuple(m.get(x, -x) for x in left)


def shape(x, y):
    """Rows of this table are the occurrence counts of one symbol over time."""
    return tuple(sorted(tuple(int(i == t)+int(j == t) for i, j in zip(x, y))
                        for t in set(x) | set(y)))


def build(left, right, windows):
    groups = []
    for h, p in windows:
        if not groups or h > groups[-1][-1]+2:
            groups.append([])
        groups[-1].append(h)
    parts = [(g[0], g[-1]+3, tuple(t-g[0]+2 for t in g)) for g in groups]
    outside = set(range(len(left))) - {h for i, j, _ in parts for h in range(i, j)}
    routes = {}
    for x in maps(left, right):
        key = tuple((shape(x[i:j], right[i:j]), active) for i, j, active in parts)
        cost = sum(x[t] != right[t] for t in outside)
        if key not in routes or cost < routes[key]:
            routes[key] = cost
    compiled = []
    for route, cost in routes.items():
        for t, active in route:
            cost += sum(price for price, _, _ in network(t))
        compiled.append((cost, route))
    base = min(c for c, _ in compiled)
    return base, [(c-base, route) for c, route in compiled]


@cache
def network(table):
    """State (u,v,same) tracks remaining occurrence profiles and identity."""
    n = len(table[0])
    zero = (0,)*n
    states = [(zero, zero, True)]
    layers = []
    for i in range(n):
        profiles = Counter(r[i:] for r in table)
        assert sum(x[0]*k for x, k in profiles.items()) == 2
        base = 2-max(x[0] for x in profiles)
        assert base in (0, 1)
        new, arcs = {}, []
        for source, (u, v, same) in enumerate(states):
            # A name already assigned to either preceding position
            # uses one copy of its suffix profile.
            assert not same or u == v
            remaining = profiles.copy()
            remaining[u] -= 1
            if not same:
                remaining[v] -= 1
            assert all(r == zero[i:] or k >= 0 for r, k in remaining.items())
            # Reuse U or V, introduce a fresh symbol, or choose a
            # different observed name having the indicated profile.
            choices = [(u, same, int(not same))]
            if not same:
                choices.append((v, True, -1))
            choices.append((zero[i:], False, 0))
            choices.extend((r, False, 0) for r, count in remaining.items()
                           if count > 0 and r != zero[i:])
            for r, equal, d in choices:
                dest = new.setdefault((v[1:], r[1:], equal), len(new))
                arcs.append((source, dest, 2-r[0]-base, d))
        states = list(new)
        layers.append((base, len(new), arcs))
    return layers


def read(folder, script):
    if sha256(Path(script).read_bytes()).hexdigest() != READER:
        raise ValueError('Use the pinned #3445 audit.py')
    raw = runpy.run_path(str(script))
    main, blocks, labels, data = raw['inputs'](folder)
    rows = raw['read'](folder/'s19a.csv', raw['S19A'])

    def key(k):
        pair, _ = k
        left, right = blocks[k]
        return (*pair, rows[left[0]]['REC'], rows[left[0]]['Bout'],
                rows[right[0]]['REC'], rows[right[0]]['Bout'])

    for k in sorted(blocks, key=key):
        pair, first = k
        date = pair[0][:-1]
        if pair != main[date]:
            continue
        left, right = [tuple(labels[i] for i in seq) for seq in blocks[k]]
        windows, _ = raw['screen'](blocks[k], data)
        yield date, first, left, right, windows


def field(folder, reader):
    blocks = []
    counts = Counter()
    for date, first, left, right, windows in read(folder, reader):
        base, routes = build(left, right, windows)
        opening = tuple(1-p for _, p in windows)
        counts[date] += len(opening)
        blocks.append((date, len(left), opening, base, routes))
    assert len(blocks) == 43 and sum(b[1] for b in blocks) == 447
    assert sum(b[3] for b in blocks) == 63 and dict(counts) == COUNTS
    return blocks


def keep(table, key, value):
    if key not in table or value < table[key]:
        table[key] = value


@cache
def price(table, active, target):
    """Minimum extra cost of an entire specified outcome on this component."""
    fixed = dict(zip(active, target, strict=True))
    costs = {0: 0}
    for i, (_, _, arcs) in enumerate(network(table)):
        out = {}
        for start, end, extra, d in arcs:
            if start in costs and (i not in fixed or d == fixed[i]):
                keep(out, end, costs[start]+extra)
        costs = out
    return min(costs.values(), default=None)


def charge(blocks, d):
    used = paid = 0
    for date, n, opening, base, routes in blocks:
        minimum = None
        for extra, route in routes:
            index = used
            for table, active in route:
                step = index+len(active)
                bill = price(table, active, d[index:step])
                if bill is None:
                    break
                extra += bill
                index = step
            else:
                assert index == used+len(opening)
                if minimum is None or extra < minimum:
                    minimum = extra
        assert minimum is not None
        paid += minimum
        used += len(opening)
    assert used == len(d)
    return paid


@cache
def values(table, active, penalties):
    """Least scalar loss at every extra cost, separately by end state."""
    loss = dict(zip(active, penalties, strict=True))
    prior = [{0: 0}]
    for i, (_, size, arcs) in enumerate(network(table)):
        out = [{} for _ in range(size)]
        penalty = loss.get(i, (0, 0, 0))
        for start, end, extra, d in arcs:
            add = penalty[d+1]
            for k, val in prior[start].items():
                if k+extra <= max(BUDGETS):
                    keep(out[end], k+extra, val+add)
        prior = out
    combined = {}
    for state in prior:
        for k, val in state.items():
            keep(combined, k, val)
    return combined


def combine(a, b, cap):
    total = {}
    for i, x in a.items():
        for j, y in b.items():
            if i+j <= cap:
                keep(total, i+j, x+y)
    return total


def worst(blocks, penalties, cap):
    """Choose a single map per block and share the global budget."""
    totals = {0: 0}
    used = 0
    for date, n, opening, base, routes in blocks:
        local = {}
        for overhead, route in routes:
            if overhead > cap:
                continue
            index = used
            running = {overhead: 0}
            for table, active in route:
                step = index+len(active)
                terms = penalties[index:step]
                unit = gcd(*(v for triple in terms for v in triple)) or 1
                reduced = tuple(tuple(v//unit for v in triple) for triple in terms)
                component = values(table, active, reduced)
                running = combine(running, {k: v*unit for k, v in component.items()}, cap)
                index = step
            assert index == used+len(opening)
            for k, val in running.items():
                keep(local, k, val)
        totals = combine(totals, local, cap)
        used += len(opening)
    assert used == len(penalties)
    return min(totals.values())


def weights(blocks, pooled):
    counts = Counter()
    for date, n, opening, base, routes in blocks:
        counts[date] += len(opening)
    scale = lcm(*counts.values())
    return tuple(1 if pooled else scale//counts[d] for d, _, seq, _, _ in blocks for _ in seq)


def evaluate(blocks, w, cap, item):
    n = len(w)
    q, *p = item['policy']
    assert type(q) is int and q > 0 and len(p) == n
    assert all(type(t) is int and 0 <= t <= q for t in p)

    def policy(nums, denom=1):
        result = []
        for c in (0, 1):
            a = [x*(t-c*denom) for x, t in zip(w, nums, strict=True)]
            result.append(F(worst(blocks, [(-v, 0, v) for v in a], cap), denom*sum(w)))
        return result

    endpoints = [[0, 0] for _ in w]
    mass, prices, response = 0, [], []
    for m, c, text in item['mixture']:
        assert type(m) is int and m >= 0 and type(c) is int and c in (0, 1)
        assert isinstance(text, str) and len(text) == n and set(text) <= set('-0+')
        d = tuple('-0+'.index(t)-1 for t in text)
        prices.append(charge(blocks, d))
        mass += m
        if m:
            response.append(sum(v*x*(t-c*q) for v, x, t in zip(w, d, p)))
        for v, x, pair in zip(w, d, endpoints):
            pair[0] += m*v*x*(0-c)
            pair[1] += m*v*x*(1-c)
    assert mass > 0 and 0 <= min(prices) <= max(prices) <= cap
    upper = F(sum(map(max, endpoints)), mass*sum(w))
    rivals = policy(p, q)
    lower = min(rivals)
    assert lower == F(item['lower']) and upper == F(item['upper']) and lower <= upper
    if lower == upper:
        # At a saddle point each positive-mass row is tight and each
        # action used by the policy maximizes its own mixture payoff.
        assert all(F(z, q*sum(w)) == lower for z in response)
        for t, (a, b) in zip(p, endpoints):
            assert (t == 0 or b >= a) and (t == q or a >= b)
    informed = min(F(worst(blocks, [(x, 0, 0) for x in w], cap), sum(w)),
                   F(worst(blocks, [(0, 0, x) for x in w], cap), sum(w)))
    opening = [t for d, r, seq, b, routes in blocks for t in seq]
    rounded = [int(2*t >= q) for t in p]
    fixed = [min(policy(s)) for s in (rounded, [1]*n, [0]*n, opening, [1-t for t in opening])]
    assert lower <= informed and max(fixed) <= upper
    return lower, upper, informed, fixed, rivals, prices


def singleton(blocks, book):
    """Post-score check. Change only the last sign in each adversary row."""
    dates = [d for d, _, seq, _, _ in blocks for t in seq]
    assert dates[-1] == 'sw133' and dates.count('sw133') == 1
    for k in (0, 1):
        before = book['equal-'+str(k)]
        after = book['equal-'+str(k+2)]
        if before['lower'] != before['upper'] or after['lower'] != after['upper']:
            continue
        rows = before['mixture']
        assert all(text[-1] == '0' for m, c, text in rows)
        assert sum(m*(2*c-1) for m, c, text in rows) == 0
        changed = [[m, c, text[:-1]+('+' if c else '-')] for m, c, text in rows]
        result = evaluate(blocks, weights(blocks, False), k+2, dict(after, mixture=changed))
        assert result[1] == F(before['upper'])-F(1, 10)
        print('sw133 only', k, 'to', k+2, 'upper', result[1], 'costs', *result[-1])


def run(folder, reader, source):
    book = json.loads(Path(source).read_text())
    blocks = field(Path(folder), reader)
    panels = {'equal': set(), 'pooled': set(), 'three': {'sw078', 'sw133'}}
    panels.update({'drop_'+d: {d} for d in sorted(COUNTS)})
    checked = set()
    exact = components = 0
    print('panel E base n lower upper informed rounded best_simple alwaysU alwaysV opening reverse',
          'vsV vsU terms min_extra max_extra')
    for name, omit in panels.items():
        chosen = [b for b in blocks if b[0] not in omit]
        w = weights(chosen, name == 'pooled')
        base = sum(b[3] for b in chosen)
        last_upper = last_info = F(1)
        for cap in ((0, 4) if len(omit) == 1 else BUDGETS):
            tag = name+'-'+str(cap)
            lower, upper, known, fixed, rivals, prices = evaluate(chosen, w, cap, book[tag])
            assert lower <= last_upper and known <= last_info
            last_upper, last_info = upper, known
            assert upper-lower < F(1, 10**6)
            if not cap and not omit:
                assert fixed[3] == (F(-8, 29) if name == 'pooled' else F(-2499, 15950))
            exact += int(lower == upper)
            components += len(prices)
            checked.add(tag)
            print(name, cap, base, len(w), lower, upper, known, fixed[0], max(fixed[1:]),
                  *fixed[1:], *rivals, len(prices), min(prices), max(prices), flush=True)
    assert checked == set(book) and len(checked) == 37
    print('certificates', len(checked), 'exact', exact, 'mixture terms', components)
    singleton(blocks, book)


if __name__ == '__main__':
    run(*sys.argv[1:])
