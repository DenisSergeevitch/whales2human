"""Independent partition and gap tests. Includes exact small examples."""
from fractions import Fraction as Q
from itertools import combinations, combinations_with_replacement, pairwise, product
from bridges import Range, bridges


def possible(x, y, boxes, step):
    # At any cut s, push every possible mark left of or onto the cut.
    # Place the rest at their latest possible times.
    holes = [x] + [a for a, _ in boxes if x < a < y]
    stays = any(min([y]+[b for a, b in boxes if a > s])-s > step for s in holes)
    # No pair of feasible endpoint ranges may require more time
    # than all intervening allowed steps together.
    clipped = [(x, x)] + [(max(a, x), min(b, y)) for a, b in boxes] + [(y, y)]
    joins = all(lo-hi <= (j-i)*step for j, (lo, _) in enumerate(clipped)
                for i, (_, hi) in enumerate(clipped[:j]))
    assert stays or joins
    return ({0} if stays else set()) | ({1} if joins else set())


def envelope(masks):
    always = ever = next(iter(masks))
    for mask in masks:
        always &= mask
        ever |= mask
    counts = [mask.bit_count() for mask in masks]
    return Range(min(counts), max(counts), always, ever)


def independent(times, boxes, movable, step=10):
    # Enumerate assignments to all nonempty raw gaps.
    choices = [[i for i, (x, y) in enumerate(pairwise(times)) if x < y and a < y and b > x]
               for a, b in boxes]
    masks = set()
    for assign in product(*choices):
        if any(i > j for i, j in pairwise(assign)):
            continue
        options = {0}
        for i in movable:
            subset = [b for b, g in zip(boxes, assign) if g == i]
            bits = possible(times[i], times[i+1], subset, step)
            options = {mask | (bit << i) for bit in bits for mask in options}
        masks.update(options)
    return envelope(masks)


def lattice(times, boxes, movable, step):
    # Allow coincidences with a listed start but no repeated B time.
    masks = set()
    points = [[Q(z, 3) for z in range(3*a, 3*b+1)] for a, b in boxes]
    for marks in product(*points):
        if len(set(marks)) != len(marks):
            continue
        mask = 0
        for i in movable:
            x, y = times[i:i+2]
            chain = sorted({x, y} | {t for t in marks if x < t < y})
            if max(b-a for a, b in pairwise(chain)) <= step:
                mask |= 1 << i
        masks.add(mask)
    return envelope(masks)


def examples():
    # One extra mark, two individually bridgeable breaks, at most one join.
    assert bridges([0, 11, 22], [(1, 21)], {0, 1}) == Range(0, 1, 0, 3)
    assert bridges([0, 3, 3, 5, 17], [(2, 4), (8, 11)], {3}) == Range(1, 1, 8, 8)
    # A bridge on the exact threshold and one unreachable edge.
    assert bridges([0, 20], [(9, 11)], {0}) == Range(0, 1, 0, 1)
    assert bridges([0, 20], [(9, 10), (10, 11)], {0}) == Range(1, 1, 1, 1)
    almost = Q(1, 1000000)
    assert bridges([0, 20+almost], [(9, 11)], {0}) == Range(0, 0, 0, 0)
    # A tight cluster, isolated from both retained blocks.
    assert bridges([0, 40], [(18, 19), (19, 20), (20, 21)], {0}) == Range(0, 0, 0, 0)
    n = 0
    for times in ([0, 5], [0, 3, 6], [0, 4, 7]):
        choices = list(combinations(range(1, times[-1]), 2))
        movable = set(range(len(times)-1))
        for k in range(3):
            for boxes in combinations_with_replacement(choices, k):
                if any(b > d for (_, b), (_, d) in pairwise(boxes)):
                    continue
                truth = lattice(times, boxes, movable, 2)
                assert bridges(times, boxes, movable, 2) == truth
                assert independent(times, boxes, movable, 2) == truth
                n += 1
    print('Artificial bridge cases checked on a finer grid', n)


if __name__ == '__main__':
    examples()
