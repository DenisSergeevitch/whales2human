"""Co-onsets under independent role shifts, with an integer upper bound.

One preselected half at a time. Shift each role by a uniform offset on
[-10,-2] union [2,10] seconds, wrap, then test ordinary linear distance.
The upper bound allows up to k labels. Greedy witnesses are feasible
assignments. They need not be optimal or identify real animals.
"""
from functools import lru_cache
from fractions import Fraction
from itertools import combinations, product
from random import Random
import sys

SEC = 1_000_000
DEN = 2 * (16 * SEC) ** 2   # Twice-area units per pair.


def _arcs(t, length):
    """Shift support in [0,length). The caller guarantees length >= 20 s."""
    for offset in (-10, 2):
        a = (t + offset * SEC) % length
        b = a + 8 * SEC
        yield a, min(b, length)
        if b > length:
            yield 0, b - length


def _area(a, b, c, d, w):
    """Twice the area inside |x-y| <= w on [a,b] x [c,d]."""
    def below(z):
        return (max(z+d-a, 0)**2 - max(z+d-b, 0)**2
                - max(z+c-a, 0)**2 + max(z+c-b, 0)**2)
    return below(w) - below(-w)


@lru_cache(maxsize=16384)
def _dot(k, common, left, right):
    """Least label dot product on two cells, ignoring all other cells."""
    # For any allocation of the common indices, one-sided allocations
    # minimize a bilinear expression. Each side can use one label alone.
    # Those two labels either coincide or differ.
    def cost(other):
        costs = [1] * k
        costs[0] += left
        costs[other] += right
        total = left * right if other == 0 else 0
        # Allocating j shared indices to a label costs j^2 + slope*j.
        # Its successive increments grow by two.
        for _ in range(common):
            i = costs.index(min(costs))
            total += costs[i]
            costs[i] += 2
        return total
    return min(cost(0), cost(1))


def _upper(arcs, k, w):
    # A bit per start. Adjacent arcs at the same endpoint cancel.
    changes = {}
    for i, parts in enumerate(arcs):
        for a, b in parts:
            for t in (a, b):
                changes[t] = changes.get(t, 0) ^ (1 << i)
    mask = last = 0
    cells = []
    for t, delta in sorted(changes.items()):
        if mask and t > last:
            cells.append((last, t, mask, mask.bit_count()))
        mask ^= delta
        last = t
    total = 0
    for i, (a, b, left, x) in enumerate(cells):
        for j in range(i, len(cells)):
            c, d, right, y = cells[j]
            if c >= b + w:
                break
            m = (left & right).bit_count()
            cross = x*y - _dot(k, m, x-m, y-m)
            total += (1 if i == j else 2) * cross * _area(a, b, c, d, w)
    return Fraction(total, 2 * DEN)   # Each unordered pair entered twice.


def _exact(edges, n, k):
    """Max E with no same-label overlaps, by partitioning a small half."""
    whole = sum(p for _, _, _, p, _ in edges)
    weights = [[0] * n for _ in range(n)]
    conflicts = [0] * n
    for i, j, _, p, clash in edges:
        weights[i][j] = weights[j][i] = p
        if clash:
            conflicts[i] |= 1 << j
            conflicts[j] |= 1 << i

    @lru_cache(None)
    def cost(mask):
        if not mask:
            return 0
        first = mask & -mask
        rest = mask ^ first
        i = first.bit_length() - 1
        if conflicts[i] & rest:
            return whole + 1
        return cost(rest) + sum(p for j, p in enumerate(weights[i]) if rest & (1 << j))

    @lru_cache(None)
    def minimum(mask, labels):
        if labels >= mask.bit_count():
            return 0
        if labels == 1:
            return cost(mask)
        first = mask & -mask
        rest = mask ^ first
        best = minimum(rest, labels - 1)
        available = rest & ~conflicts[first.bit_length() - 1]
        group = available
        while group and best:
            same = cost(first | group)
            if same < best:
                best = min(best, same + minimum(rest ^ group, labels - 1))
            group = (group - 1) & available
        return best

    loss = minimum((1 << n) - 1, k)
    assert 0 <= loss <= whole
    return Fraction(whole - loss, DEN)


def _score(labels, edges):
    count = weight = overlaps = 0
    for i, j, near, p, conflict in edges:
        if labels[i] != labels[j]:
            count += near
            weight += p
        else:
            overlaps += conflict
    return count, Fraction(weight, DEN), overlaps


def _greedy(edges, original, k, budget, sign, keep_three=False):
    # Adding (near - p) to the within-label sum reduces C-E by that amount.
    # With a positive overlap budget, start from the supplied feasible coloring.
    n = len(original)
    adj = [[] for _ in range(n)]
    for i, j, near, p, conflict in edges:
        value = sign * (near * DEN - p)
        adj[i].append((j, value, conflict))
        adj[j].append((i, value, conflict))
    labels = original.copy() if budget or keep_three else []
    used_budget = budget
    for _ in range(12):
        changed = False
        for i in range(n):
            values = [0] * k
            bad = [0] * k
            for j, weight, conflict in adj[i]:
                if j < len(labels):
                    values[labels[j]] += weight
                    bad[labels[j]] += conflict
            old = labels[i] if i < len(labels) else None
            if keep_three and labels.count(old) == 3:
                continue
            if old is not None:
                used_budget -= bad[old]
            legal = (j for j in range(k) if used_budget + bad[j] <= budget)
            best = max(legal, key=values.__getitem__)  # first maximum
            if old is None:
                labels.append(best)
                changed = True
            elif values[best] > values[old]:
                labels[i] = best
                changed = True
            used_budget += bad[labels[i]]
        if not changed:
            break
    c, e, overlaps = _score(labels, edges)
    assert overlaps == used_budget <= budget
    minimum = min(labels.count(i) for i in range(k))
    return dict(C=c, E=e, minimum=minimum, used=len(set(labels)),
                all_k=minimum > 0, min3=minimum >= 3, labels=labels, overlaps=overlaps)


def _swaps(edges, original, k, direction):
    """Change E by pair swaps. Keep all label frequencies and every near pair."""
    labels = original.copy()
    for _ in range(500):
        costs = [[0] * k for _ in labels]
        bad = [[0] * k for _ in labels]
        for i, j, near, p, clash in edges:
            for a, b in ((i, j), (j, i)):
                costs[a][labels[b]] += p
                bad[a][labels[b]] += near or clash
        best = 0
        for i, j, near, p, clash in edges:
            x, y = labels[i], labels[j]
            if x == y or bad[i][y] + bad[j][x] != 2 * (near or clash):
                continue
            # Increase in E is the decrease in within-label probability.
            # The swapped pair itself remains cross-label.
            gain = direction * (costs[i][x] + costs[j][y] + 2*p
                                - costs[i][y] - costs[j][x])
            if gain > best:
                best = gain
                pair = i, j
        if not best:
            break
        i, j = pair
        labels[i], labels[j] = labels[j], labels[i]
    c, e, overlap = _score(labels, edges)
    assert sorted(labels) == sorted(original) and not overlap
    assert c == sum(row[2] for row in edges)
    return dict(C=c, E=e, changes=sum(a != b for a, b in zip(original, labels)))


def _restarts(n, k, edges):
    """Post hoc search for an exception at higher label caps."""
    adj = [[] for _ in range(n)]
    for i, j, near, p, clash in edges:
        if p or near or clash:
            loss = p - near*DEN
            adj[i].append((j, loss, clash))
            adj[j].append((i, loss, clash))
    rng = Random(479)
    best = None
    for attempt in range(128):
        order = list(range(n))
        if attempt == 1:
            order.reverse()
        elif attempt > 1:
            rng.shuffle(order)
        labels = [None] * n
        for rep in range(12):
            if rep and attempt > 1:
                rng.shuffle(order)
            changed = False
            for i in order:
                values = [0] * k
                for j, loss, clash in adj[i]:
                    z = labels[j]
                    if z is None:
                        continue
                    if clash:
                        values[z] = None
                    elif values[z] is not None:
                        values[z] += loss
                choices = [(v, z) for z, v in enumerate(values) if v is not None]
                if not choices:
                    break
                level, chosen = min(choices)
                if labels[i] is None or level < values[labels[i]]:
                    labels[i] = chosen
                    changed = True
            if not changed or None in labels:
                break
        if None in labels:
            continue
        c, e, overlap = _score(labels, edges)
        assert not overlap
        item = (c-e, c, e, labels)
        if best is None or item < best:
            best = item
    _, c, e, labels = best
    return dict(C=c, E=e, labels=labels, used=len(set(labels)),
                minimum=min(labels.count(a) for a in set(labels)))


def solve(starts, ends, roles, width, extra=0, refine=False, search=False):
    """Use ordered absolute times and a window in integer microseconds.

    Resolve onset ties by source order. Round a fractional end upward once
    after summing exact gaps, preserving strict overlap with integer starts.
    The input roster stays fixed. The same-role overlap budget is observed
    over every pair, including pairs outside the co-onset window.
    E, whole and strong are exact Fractions. The low and high assignments
    seek smaller and larger C-E, respectively, and may use fewer labels.
    Their minimum includes any unused label as a zero.
    """
    n = len(starts)
    if n != len(ends) or n != len(roles) or n < 2:
        raise ValueError("Need parallel nontrivial lists")
    if any(type(x) is not int for x in [*starts, *ends, width]) or width < 0:
        raise ValueError("Use integer times and a nonnegative width")
    if any(t > u for t, u in zip(starts, starts[1:])) or any(t > e for t, e in zip(starts, ends)):
        raise ValueError("Check time order and call durations")
    length = starts[-1] - starts[0]
    codes = {role: i for i, role in enumerate(sorted(set(roles)))}
    k = len(codes)
    if length < 20 * SEC or k < 2:
        raise ValueError("Need a 20 s span and at least two labels")
    original = [codes[r] for r in roles]
    if type(extra) is not int or extra < 0:
        raise ValueError("Extra labels must be a nonnegative integer")
    k += extra
    arcs = [list(_arcs(t - starts[0], length)) for t in starts]
    edges = []
    for i, j in combinations(range(n), 2):
        p = sum(_area(a, b, c, d, width) for a, b in arcs[i] for c, d in arcs[j])
        edges.append((i, j, starts[j]-starts[i] <= width, p, ends[i] > starts[j]))
    c, e, budget = _score(original, edges)
    forced = max(0, sum(near and conflict for _, _, near, _, conflict in edges) - budget)
    whole = Fraction(sum(row[3] for row in edges), DEN)
    strong = _upper(arcs, k, width)
    low = _greedy(edges, original, k, budget, 1)
    high = _greedy(edges, original, k, budget, -1)
    assert strong <= whole
    for count, expected in ((c, e), (low['C'], low['E']), (high['C'], high['E'])):
        assert count >= forced and expected <= strong
    result = dict(n=n, k=k, C=c, E=e, forced=forced, budget=budget,
                  whole=whole, strong=strong, low=low, high=high)
    result["cap"] = strong
    if n <= 11 and not budget:
        cap = _exact(edges, n, k)
        assert max(e, low["E"], high["E"]) <= cap <= strong
        result["cap"] = cap
    if search:
        assert not budget
        witness = _restarts(n, k, edges)
        assert witness["C"] >= forced and witness["E"] <= result["cap"]
        result["search"] = witness
        if extra == 5:
            from pathlib import Path
            import runpy
            tighten = runpy.run_path(str(Path(__file__).with_name("co_onset_price.py")))["tighten"]
            loss = tighten(starts, ends, k, edges, labels=witness["labels"])
            result["refined"] = min(result["cap"], whole - Fraction(loss, DEN))
            assert witness["E"] <= result["refined"]
    if refine:
        assert not extra and not budget and low['min3']
        for name, direction in (("plus", 1), ("minus", -1)):
            swap = _swaps(edges, original, k, direction)
            assert swap["C"] == c and swap["E"] <= result["cap"]
            result[name] = swap
        for field, initial in [('from_original', original), ('from_low', low['labels'])]:
            assert all(initial.count(i) >= 3 for i in range(k))
            more = _greedy(edges, initial, k, 0, -1, keep_three=True)
            assert more['min3'] and more['C'] >= forced and more['E'] <= result['cap']
            result[field] = more
    return result


def _check_integral(s, t, length, w):
    """Independent check using tiled offsets and trapezoids of vertical slices."""
    def pieces(origin):
        for shift in (-10, 2):
            for turn in (-1, 0, 1):
                u = origin + shift * SEC + turn * length
                a, b = max(0, u), min(length, u + 8 * SEC)
                if a < b:
                    yield a, b
    total = 0
    for (a, b), (c, d) in product(pieces(s), pieces(t)):
        cuts = sorted({a, b} | {x for x in (c-w, c+w, d-w, d+w) if a < x < b})
        heights = [max(0, min(d, x+w)-max(c, x-w)) for x in cuts]
        total += sum((y-x)*(p+q) for x, y, p, q in zip(cuts, cuts[1:], heights, heights[1:]))
    return Fraction(total, DEN)


def test():
    if not __debug__:
        raise RuntimeError("Enable assertions for the test")
    # Enumerate assignments to the union of two cells.
    for k in (2, 3):
        for m, l, r in product(range(4), repeat=3):
            if m+l+r > 7:
                continue
            def dot(seq):
                x, y = seq[:m+l], seq[:m]+seq[m+l:]
                return sum(x.count(j)*y.count(j) for j in range(k))
            assert _dot(k, m, l, r) == min(map(dot, product(range(k), repeat=m+l+r)))
    # Enumerate every complete assignment, including ties and budget violations.
    for ticks in ((0,3,4,10,20,200), (0,0,50,53,98,250), (0,2,4,111,189,201)):
        starts = [s * 100_000 for s in ticks]
        ends = [s + SEC//2 for s in starts]
        for k, w in product((2,3), (0,SEC//4,SEC//2,SEC)):
            roles = [str(i % k) for i in range(len(starts))]
            result = solve(starts, ends, roles, w)
            edges = []
            for i, j in combinations(range(len(starts)), 2):
                p = _check_integral(starts[i], starts[j], starts[-1], w)
                edges.append((i, j, starts[j]-starts[i] <= w, p, ends[i] > starts[j]))
            assert sum(row[3] for row in edges) == result['whole']
            best = None
            for labels in product(range(k), repeat=len(starts)):
                c = e = bad = 0
                for i, j, near, p, clash in edges:
                    if labels[i] == labels[j]:
                        bad += clash
                    else:
                        c += near
                        e += p
                assert e <= result['strong']
                if bad <= result['budget']:
                    assert c >= result['forced'] and e <= result['cap']
                    best = e if best is None else max(best, e)
                for z in (result['low'], result['high']):
                    if list(labels) == z['labels']:
                        assert (c,e,bad) == (z['C'],z['E'],z['overlaps'])
            if not result["budget"]:
                assert best == result["cap"]
    print("Cell allocations, complete assignments and independent integrals verified.")


if __name__ == '__main__':
    if sys.argv[1:] != ['--test']:
        raise SystemExit('Use --test or import solve')
    test()
