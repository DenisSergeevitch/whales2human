"""Post hoc. Exact 5% caps on possible false positives, pooled and by recorded length."""
import hashlib
from math import gcd
from pathlib import Path
import runpy
import sys
from types import SimpleNamespace


def load():
    p = Path(__file__).with_name('missing_mark_graph.py')
    if (not __debug__ or p.is_symlink() or not p.is_file() or p.stat().st_size > 100_000 or
        hashlib.sha256(p.read_bytes()).hexdigest() !=
        '6c6d012fda4ed3acdacfec236f0859ed3222289b3cc92818d6496ab52cf6d378'):
        raise ValueError('Check graph module and enable assertions')
    return SimpleNamespace(**runpy.run_path(str(p)))


h = load()
FOURS = (1 << 486)-1

# Zero-based rival indices. Fours first, then other fives, each in input order.
ALLOW = (
    10, 12, 18, 21, 31, 37, 39, 59, 60, 62, 65, 66, 76, 245, 272, 314,
    336, 385, 422, 423, 426, 442, 479, 481, 503, 504, 508, 511, 512, 515,
    567, 645, 668, 676, 677, 680, 753, 754, 768, 773, 832, 844, 853, 885,
    913, 991, 1041, 1068, 1096, 1222, 1255, 1317, 1419, 1423, 1432, 1433,
    1439, 1440, 1458, 1465, 1471, 1491, 1494, 1495, 1497, 1498, 1499, 1500,
    1503, 1504, 1505, 1506, 1507, 1509, 1512,
)

POOLED = (
    1, 2, 3, 4, 5, 6, 7, 8, 9, 11, 12, 13, 14, 16, 17, 18, 19, 20, 22, 23, 24,
    25, 26, 27, 28, 29, 30, 31, 32, 33, 34, 36, 39, 40, 42, 43, 47, 48, 49, 50,
    51, 52, 53, 54, 55, 57, 58, 59, 60, 61, 62, 63, 64, 65, 66, 76, 284, 289,
    425, 426, 429, 442, 503, 504, 510, 511, 512, 515, 645, 668, 680, 853, 1491,
    1495, 1496, 1512,
)
FORCED = (30, 6, 23, 55, 5, 1, 7, 29, 57, 13, 32, 26, 53, 8, 504, 33,
          2, 27, 58, 52, 64, 40, 20, 47, 289, 510, 50)


# Preorder. Integers split on a rival, allowed first. Triples give prices
# (reward per H, cost per four, cost per other five) to prove a leaf upper bound.
TREE = (
    274, 35, 385, 508, 34, 270, (1, 9, 1), (2, 14, 1), (2, 14, 1),
    (2, 14, 1), (3, 20, 2), 30, (2, 15, 1), (5, 28, 4), 30, 23, 55,
    (3, 24, 2), (1, 6, 1), (1, 5, 1), 385, 508, 349, (1, 6, 1),
    (1, 5, 1), (2, 9, 1), (2, 8, 1),
)


def lower(graph, allowed, hits, fours, fives):
    mask = sum(1 << j for j in allowed)
    rows = [r for r in graph if not r & ~mask]
    assert len(rows) == hits and h.union(rows) == mask
    assert (mask & FOURS).bit_count() == fours and (mask >> 486).bit_count() == fives


def cover(rows, a, b, c):
    """Identical copies give each rival its price using a common capacity.
    A retained H forces every copy of each neighbor into the cover."""
    u = gcd(b, c)
    n, m = b//u, c//u
    left = sum(1 << (486*i) for i in range(n))
    right = sum(1 << (486*n+1036*i) for i in range(m))
    copies = [(r & FOURS)*left | (r >> 486)*right for r in rows]
    return h.solve(copies, 486*n+1036*m, (a, u)).cost


def upper(graph, allowed, forbidden, x, y, total, prices):
    """Bound hits with x, y and total additional permissions remaining."""
    assert min(x, y, total) >= 0 and not allowed & forbidden
    rows = []
    for r in graph:
        if r & forbidden:
            continue
        r &= ~allowed
        if r.bit_count() <= total and (r & FOURS).bit_count() <= x and (r >> 486).bit_count() <= y:
            rows.append(r)
    a, b, c = prices
    # Charge the cheaper price to all, then the premium only to its own class.
    budget = min(b, c)*total + max(0, b-c)*x + max(0, c-b)*y
    return (a*len(rows) + budget - cover(rows, a, b, c))//a


def separate(graph):
    # Same native cap and 74, 75 or 76 total. One additional permission
    # covers exactly one more H at each of these three budget points.
    lower(graph, set(ALLOW)-{1255}, 398, 24, 50)
    lower(graph, ALLOW, 399, 24, 51)
    lower(graph, ALLOW+(992,), 400, 24, 52)
    nodes = iter(TREE)

    def visit(allowed, forbidden):
        node = next(nodes)
        if isinstance(node, int):
            bit = 1 << node
            assert not (allowed | forbidden) & bit
            visit(allowed | bit, forbidden)
            visit(allowed, forbidden | bit)
        else:
            x = 24-(allowed & FOURS).bit_count()
            for cap, optimum in ((74, 398), (75, 399), (76, 400)):
                k = cap-allowed.bit_count()
                assert upper(graph, allowed, forbidden, x, k, k, node) <= optimum

    visit(0, 0)
    assert next(nodes, None) is None
    # Separate caps imply <=75 total, and spending less forces <=398 hits.
    print('At most 24 fours and 74/75/76 total, best 398/399/400 of 1741')
    print('Separate 5% caps, best 399 of 1741, every optimum uses 24 fours and 51 fives')


def pooled(graph):
    lower(graph, POOLED, 593, 62, 14)
    # Each successive rival is necessary to reach 593 given those before it.
    mask = 0
    for j in FORCED:
        k = 76-mask.bit_count()
        assert not mask & (1 << j)
        assert upper(graph, mask, 1 << j, k, k, k, (1, 6, 6)) < 593
        mask |= 1 << j
    assert (mask & FOURS).bit_count() == 25 and (mask >> 486).bit_count() == 2
    # At most 61 fours leaves 36. At most 13 fives leaves 11.
    assert upper(graph, mask, 0, 36, 49, 49, (1, 12, 8)) < 593
    assert upper(graph, mask, 0, 49, 11, 49, (1000, 11011, 15015)) < 593
    # Only 62 fours and 14 fives remain possible. Exclude 594.
    assert upper(graph, mask, 0, 37, 12, 49, (1, 12, 8)) == 593
    print('Pooled 5% cap, best 593 of 1741, every optimum uses 62 fours and 14 fives')


def one_class(graph):
    """Reuse the two classes in their existing order, fours first."""
    assert h.solve([r & FOURS for r in graph], 486, (1,10)).cost == 1536
    print('24 fours, unlimited other fives, at most', len(graph)+10*24-1536)

    five = [r >> 486 for r in graph]
    sol = h.solve(five, 1036, (1,6))
    assert sol.cost == 831
    # Indices start at zero within the other fives in catalogue order.
    mask = sum(1 << j for j in sol.right + (77,150,190,516,695))
    assert mask.bit_count() == 51
    assert sum(not (r & ~mask) for r in five) == len(five)+6*51-sol.cost == 1216
    print('Known five, 51 other-five errors, best 1216')
    # A common fraction p of other fives enters the four-mark inputs.
    # All native fours remain. Pooled optima charge (62,14).
    from fractions import Fraction
    p = Fraction(20*62-486, 1036-20*14)
    assert p==Fraction(377,378)
    assert (62+p*14)/(486+p*1036)==Fraction(1,20)
    print('Least common erasure weight for 593 hits at 5%',p)


if __name__ == '__main__':
    h.test()
    # One mixed conflict, with two distinct prices and an isolated H.
    assert cover([1 | (1 << 486), 0], 9, 2, 4) == 6
    assert cover([1 | (1 << 486), 0], 3, 2, 4) == 3
    if len(sys.argv) > 1:
        H, rivals = h.read(Path(sys.argv[1]))
        rivals.sort(key=lambda r: len(r.marks))
        assert (len(H), len(rivals), sum(len(r.marks) == 3 for r in rivals)) == (1741, 1522, 486)
        graph = h.conflicts(H, rivals, h.normal, 2*h.RADIUS)
        assert sum(r.bit_count() for r in graph) == 44118
        pooled(graph)
        separate(graph)
        one_class(graph)
