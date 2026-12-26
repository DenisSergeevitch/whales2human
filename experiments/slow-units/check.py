"""Exact check with invented counts only. No data files or network access."""
from itertools import product


def bounds(clicks, events, starts):
    if not 0 <= starts <= events <= clicks:
        return set()
    free, extra = events - starts, clicks - events
    if free == 0 and extra:
        return set()
    return set(range(int(extra > 3 * free), min(free, extra // 4) + 1))


def enumerate_counts(c, e, s):
    # First s entries must have size one. List all ordered compositions.
    possible = set()
    for sizes in product(range(1, c - e + 2), repeat=e-s):
        if s + sum(sizes) == c:
            possible.add(sum(x >= 5 for x in sizes))
    return possible


if __name__ == "__main__":
    cases = ambiguous = impossible = 0
    for e in range(1, 6):
        for s in range(e + 1):
            for c in range(e, 13):
                calculated = bounds(c, e, s)
                assert calculated == enumerate_counts(c, e, s)
                cases += 1
                ambiguous += int(len(calculated) > 1)
                impossible += int(not calculated)
    print("synthetic budgets checked", cases, "ambiguous", ambiguous, "impossible", impossible)
    for composition in [(1, 4, 4, 4), (1, 1, 5, 6)]:
        c, e = sum(composition), len(composition)
        print("invented allocation", composition, "qualifying", sum(x >= 5 for x in composition),
              "possible", sorted(bounds(c, e, 1)))
