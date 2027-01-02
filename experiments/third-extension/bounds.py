"""Check every optimum by integer pricing, then score the guaranteed additions."""
from bisect import bisect_left, insort
from itertools import product
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from marks import U, WIDTHS, COUNTS, cases, check, checked, compatible, omissions, stored
from controls import score

PRICES = '1b360b67d422731f641e6558b4d26ea0fcfdaa3e6c0c06b96dcc14291db88be1'
GAP = 2000*U
EXPECTED = {'2092_full': [1]*5, '2092_isolated': [0, 0, 0, 0, 2],
            '2173_full': [2, 2, 3, 3, 3], '2173_isolated': [0, 1, 1, 1, 2]}


def chain_count(points):
    """Cover positive weights by chains. Points must be sorted in u."""
    ends = []
    starts = cursor = 0
    for u, w, need, _, _ in points:
        while points[cursor][0]+GAP < u:
            insort(ends, points[cursor][1:3])  # w, remaining copies
            cursor += 1
        while need:
            pos = bisect_left(ends, (w-GAP,))
            if not pos:
                starts += need
                break
            terminal, copies = ends.pop(pos-1)
            overlap = min(copies, need)
            if copies > overlap:
                insort(ends, (terminal, copies-overlap))
            need -= overlap
    return starts


def price(a, b, cells, f, proof, fixed=None):
    """Return the required residual weight for f pairs and each cell's contribution."""
    scale, left, right, adjustments = proof
    assert type(scale) is int and scale > 0
    assert (len(left), len(right)) == (len(a), len(b))
    assert all(type(x) is int and x >= 0 for x in left+right)
    charge = sum(left)+sum(right)
    correction = {}
    for i, j, d in adjustments:
        assert type(i) is type(j) is type(d) is int and (i, j) not in correction
        correction[i, j] = d
        charge -= d*(fixed or {}).get((i, j), int(d < 0))
    points = []
    for i, j in cells:
        t, y = 3*(b[j]+a[i]), 1000*(b[j]-a[i])
        amount = scale-left[i]-right[j]+correction.get((i, j), 0)
        points.append((y-t, y+t, amount, i, j))
    return f*scale-charge, sorted(points)


def screen(a, b, cells, f, proof, disjoint):
    """If a cell belongs to an optimum, its own path stays compatible with it."""
    target, points = price(a, b, cells, f, proof)
    positive = [p for p in points if p[2] > 0]
    other = chain_count(positive)
    keep = []

    def visit(group, eligible):
        if len(group) == 1:
            u, w, amount, i, j = group[0]
            near = [p for p in eligible
                    if (p[0] >= u-GAP or p[1] >= w-GAP)
                    and (p[0] <= u+GAP or p[1] <= w+GAP)]
            if disjoint:
                def without_endpoints(pool):
                    return chain_count([p for p in pool if p[3] != i and p[4] != j])
                total = amount+without_endpoints(near)+without_endpoints(positive)
            else:
                total = min(0, amount)+chain_count(near)+other
            if total >= target:
                keep.append((i, j))
            return
        # Exclude only cells incompatible with every member of this box.
        lo, hi = group[0][0]-GAP, group[-1][0]+GAP
        low = min(p[1] for p in group)-GAP
        high = max(p[1] for p in group)+GAP
        near = [p for p in eligible if (p[0] >= lo or p[1] >= low)
                and (p[0] <= hi or p[1] <= high)]
        if chain_count(near)+other >= target:
            mid = len(group)//2
            visit(group[:mid], near)
            visit(group[mid:], near)

    if points:
        visit(points, positive)
    return keep


def envelope(a, b, old, f, certificate):
    """Exclude every old solution missing a required mark or using a forbidden cell."""
    (ea, eb), excluded, tree = certificate
    assert all(type(i) is int and 0 <= i < len(a) for i in ea)
    assert all(type(j) is int and 0 <= j < len(b) for j in eb)
    assert len(ea) == len(set(ea)) and len(eb) == len(set(eb))
    bad = set(map(tuple, excluded))
    assert bad.issubset(old)
    ra, rb = set(range(len(a)))-set(ea), set(range(len(b)))-set(eb)
    leaves = 0

    def verify(node, fixed):
        nonlocal leaves
        if len(node) == 3:
            cell, zero, one = node
            key = tuple(cell)
            assert key in old and key not in fixed
            for bit, sub in enumerate((zero, one)):
                verify(sub, {**fixed, key: bit})
            return
        scale, tax, penalty, adjustments = node
        assert type(penalty) is int and penalty >= 0
        target, pts = price(a, b, old, f, [scale, tax[:len(a)], tax[len(a):], adjustments], fixed)
        # In a violation, required marks occupied minus bad cells used is at
        # most the number of required marks minus one. Apply its multiplier.
        target -= penalty*(len(ra)+len(rb)-1)
        reduced = []
        for u, w, d, i, j in pts:
            d -= penalty*((i in ra)+(j in rb)-((i, j) in bad))
            if d > 0:
                reduced.append((u, w, d, i, j))
        assert 2*chain_count(sorted(reduced)) < target
        leaves += 1

    verify(tree, {})
    return ea, eb, set(old)-bad, leaves


def guarantee(a, b, c, old, groups, width):
    """A free endpoint in each group, and all cross-choices are feasible."""
    for left, right in groups:
        assert len({j for i, j in old if i in left}) < len(left)
        assert len({i for i, j in old if j in right}) < len(right)
    for path in product(*(tuple(product(left, right)) for left, right in groups)):
        check(a, b, [path], 1, len(groups))
        assert width is None or all(abs(b[j]-a[i]-c) <= width*U for i, j in path)
    return len(groups)


def additions(name, a, b, c, old):
    def guaranteed(w, *groups):
        return guarantee(a, b, c, old, groups, w)
    if name == '2092_full':
        return [guaranteed(10, ([87, 88], [88]))]*5
    if name == '2092_isolated':
        return [0]*4+[guaranteed(None, ([77], [84]), ([78], [85]))]
    if name == '2173_full':
        first = [([51, 52], [50]), ([136], [135, 136])]
        return [guaranteed(10, *first)]*2 + [guaranteed(100, *first, ([212, 213], [213]))]*3
    assert name == '2173_isolated'
    return ([0]+[guaranteed(25, ([45, 46], [45]))]*3
            + [guaranteed(None, ([14], [197]), ([110], [227]))])


def inspect_triples(a, b, ar, br, c, old, witness):
    """Post-score audit of exactly which triples can give the full gain."""
    from itertools import combinations
    blocks = (((14,), (45, 46), (51, 52), (136,), (212, 213), (257, 258, 259)),
              ((45,), (50,), (100, 101), (135, 136), (213,), (245,)))
    # Each block has fewer partners than marks. Six disjoint blocks per
    # tag and exactly six omissions force one omission per block.
    for side, partition in enumerate(blocks):
        assert len({x for group in partition for x in group}) == sum(map(len, partition))
        assert len(partition) == len((a, b)[side])-305 == 6
        for group in partition:
            partners = {p[1-side] for p in old if p[side] in group}
            assert len(partners) < len(group)

    initial = omissions(a, b, witness)
    choices = [list(product(*partition)) for partition in blocks]
    possible = set()
    for left, right in product(*choices):
        # Existence for this mask only. Construct its two paths BEFORE
        # freezing them. No old cell changes in the extension test.
        remap = [dict(zip(x, y)) | dict(zip(y, x))
                 for x, y in zip(initial, (left, right))]
        cells = [(remap[0].get(i, i), remap[1].get(j, j))
                 for group in witness for i, j in group]
        paths = [[], []]
        for pair in sorted(cells, key=lambda z: b[z[1]]-a[z[0]]):
            color = int(any(not compatible(a, b, pair, q) for q in paths[0]))
            paths[color].append(pair)
        check(a, b, paths, 2, 305)
        assert omissions(a, b, paths) == (left, right)
        assert set(cells).issubset(old)

        triples = [tri for tri in combinations(product(left, right), 3)
                   if all(compatible(a, b, x, y) for x, y in combinations(tri, 2))]
        assert len(triples) == 2
        possible.update(triples)

    assert len(possible) == 16
    for triple in possible:
        assert triple[0] in {(45, 45), (46, 45), (51, 50), (52, 50)}
        assert all(abs(b[j]-a[i]-c) <= 100*U for i, j in triple)
        assert any(i == 136 and j in (135, 136) for i, j in triple)
        assert any(i in (212, 213) and j == 213 for i, j in triple)
        assert len({ar[i] for i, _ in triple}) == len({br[j] for _, j in triple}) == 3
    for index in range(3):
        offsets = [b[t[index][1]]-a[t[index][0]]-c for t in possible]
        print('triple rank', index+1, 'offset range ms', min(offsets)/U, max(offsets)/U)
    assert br[135] != br[136] and ar[212] != ar[213]
    print('omission patterns', len(choices[0])*len(choices[1]), 'triples per pattern 2',
          'distinct triples', len(possible), 'B gap and A gap in microseconds',
          (b[136]-b[135])*1000/U, (a[213]-a[212])*1000/U)


def main(csv, previous):
    prices = json.loads(checked(Path(previous)/'prices.json', PRICES))
    certificates = json.loads(Path(__file__).with_name('certificate.json').read_text())
    for name, a, b, ar, br, c in cases(csv):
        _, f, m3 = COUNTS[name]
        witnesses = list(stored(previous, name, a, b, c))
        print(name, 'rows', len(set(ar)), len(set(br)), 'marks', len(a), len(b),
              'witness sources', *(s for s, _, _ in witnesses))
        if len(witnesses) == 1:
            assert name == '2092_isolated'
            _, paths, original = witnesses[0]
            alt = [[(i, 13 if j == 14 else j) for i, j in path] for path in paths]
            check(a, b, alt, 2, f)
            assert omissions(a, b, alt) != original
            print(name, 'additional optimum by replacing B14 with B13')

        old = list(product(range(len(a)), range(len(b))))
        sizes = [len(old)]
        for step in range(5):
            old = screen(a, b, old, f, prices[name][0], step > 0)
            sizes.append(len(old))
            if sizes[-1] == sizes[-2]:
                break
        ceiling = [m3-f]*len(WIDTHS)
        leaves = 0
        if name != '2092_full':
            ea, eb, old, leaves = envelope(a, b, old, f, certificates[name])
            caps = score([a[i] for i in ea], [b[j] for j in eb],
                         [ar[i] for i in ea], [br[j] for j in eb], c)
            ceiling = [min(x, row[0]) for x, row in zip(ceiling, caps)]
            if name == '2173_full':
                inspect_triples(a, b, ar, br, c, old, witnesses[0][1])
        lower = additions(name, a, b, c, old)
        assert lower == ceiling == EXPECTED[name]
        for source, paths, (ia, ib) in witnesses:
            assert all((i, j) in old for group in paths for i, j in group)
            obs = score([a[i] for i in ia], [b[j] for j in ib],
                        [ar[i] for i in ia], [br[j] for j in ib], c)
            assert [x[0] for x in obs] == lower
        print(name, 'cells', *sizes, 'leaves', leaves, 'witnesses', len(witnesses),
              'L=H', *lower, 'D', m3-f)


if __name__ == '__main__':
    main(*sys.argv[1:])
