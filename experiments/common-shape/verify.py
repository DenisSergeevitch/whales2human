"""Check using explicit omission choices, forward propagation and dynamic programming."""

from fractions import Fraction as F
from itertools import combinations, combinations_with_replacement, product

D = F(".005")


def locations(row, length, width):
    """A blank coordinate may be anywhere. Every other one has a box."""
    standard = [(F(0), F(0))]
    standard.extend((y - width, y + width) for y in row[1:-1])
    standard.append((F(1), F(1)))
    if len(row) == length:
        yield standard
    else:
        for hole in range(1, length - 1):
            yield standard[:hole] + [(F(0), F(1))] + standard[hole:]


def extend(box, candidate):
    here = -D
    result = []
    for (a, b), (c, d) in zip(box, candidate):
        here = max(here + D, a, c)
        limit = min(b, d)
        if here > limit:
            return None
        result.append((here, limit))
    # Equally feasible boxes with redundant upper bounds should coalesce.
    for i in range(len(result) - 2, -1, -1):
        low, high = result[i]
        result[i] = (low, min(high, result[i + 1][1] - D))
    return tuple(result)


def fixed(rows, length, width, raw=False):
    choices = [list(locations(r, length, width)) for r in rows]
    blank = [(F(0), F(1))] * length
    if raw:
        for trial in product(*choices):
            x = -D
            for column in zip(*trial):
                x = max(x + D, max(lo for lo, _ in column))
                if x > min(hi for _, hi in column):
                    break
            else:
                return True
        return False
    choices.sort(key=len)

    def search(j, box):
        if j == len(rows):
            return True
        for option in choices[j]:
            new = extend(box, option)
            if new is not None and search(j + 1, new):
                return True
        return False

    return search(0, blank)


def cases(rows, width, raw=False):
    counts = set(map(len, rows))
    if len(counts) == 1:
        length = counts.pop()
        plain = fixed(rows, length, width, raw)
        missing = fixed(rows, length + 1, width, raw)
        return plain or missing, plain, missing
    if max(counts) == min(counts) + 1:
        return fixed(rows, max(counts), width, raw), False, False
    return False, False, False


def last_edge(longer, shorter, width):
    """Independently project feasible lower and upper envelopes onto span."""
    lo, hi = zip(*next(locations(longer, len(longer), width)))
    lo, hi = list(lo), list(hi)
    for j in range(1, len(lo)):
        lo[j] = max(lo[j], lo[j - 1] + D)
    for j in range(len(hi) - 2, -1, -1):
        hi[j] = min(hi[j], hi[j + 1] - D)
    boxes = next(locations(shorter, len(shorter), width))
    minimum, maximum = F(0), F(1)
    for j, (low, high) in enumerate(boxes[1:], 1):
        minimum = max(minimum, lo[j] / high)
        if low > 0:
            maximum = min(maximum, hi[j] / low)
        for i in range(j):
            minimum = max(minimum, (j - i) * D / (high - boxes[i][0]))
    return None if maximum < minimum else (minimum, maximum)


def independent(rows, width):
    """Minimum over all previous possible cuts. Costs in order J,N,E,P."""
    from_cost = [[0, 0, 0, 0]]
    result = dict(B=0, jumps=0, interior_fail=0, all_fail=0)
    options = [{n: list(locations(row, n, width)) for n in (len(row), len(row) + 1)}
               for row in rows]
    cache = {}

    def pair(i, j):
        if (i, j) not in cache:
            cache[i, j] = any(extend(a, b) is not None
                              for n in options[i].keys() & options[j].keys()
                              for a in options[i][n] for b in options[j][n])
        return cache[i, j]

    for end in range(1, len(rows) + 1):
        best = [v + 1 for v in from_cost[-1]]
        possible = options[end - 1]
        n = len(rows[end - 1])
        same_length = True
        for start in range(end - 2, -1, -1):
            if not all(pair(start, j) for j in range(start + 1, end)):
                break
            combined = {}
            for length in possible.keys() & options[start].keys():
                states = {box for old in possible[length] for new in options[start][length]
                          if (box := extend(old, new)) is not None}
                if states:
                    combined[length] = states
            possible = combined
            same_length &= len(rows[start]) == n
            flags = (bool(possible), same_length and n in possible,
                     same_length and n + 1 in possible, True)
            for m, fits in enumerate(flags):
                if fits:
                    best[m] = min(best[m], from_cost[start][m] + 1)
        from_cost.append(best)
        if end > 1:
            fails = not pair(end - 2, end - 1)
            result["B"] += fails
            short, long = sorted(rows[end - 2:end], key=len)
            if len(long) - len(short) == 1:
                result["jumps"] += 1
                result["interior_fail"] += fails
                if fails:
                    rev = [tuple(1 - p for p in r[::-1]) for r in (long, short)]
                    result["all_fail"] += (last_edge(long, short, width) is None and
                                           last_edge(*rev, width) is None)
    result.update(zip("JNEP", (num - 1 for num in from_cost[-1])))
    return result


def synthetic(model):
    ticks = list(map(F, [".10", ".14", ".25", ".50", ".75"]))
    alphabet = [(F(0), *choice, F(1)) for n in (1, 2, 3)
                for choice in combinations(ticks, n)]
    counter = edges = 0
    for width in model.WIDTHS:
        for a in alphabet:
            for b in alphabet:
                if len(a) == len(b) + 1:
                    assert last_edge(a, b, width) == model.edge(a, b, width)
                    edges += 1
        # Every multiset of three rows in a reduced alphabet, including ties.
        for rows in combinations_with_replacement(alphabet, 3):
            expected = cases(rows, width, raw=True)
            found = tuple(model.witness(rows, width, m) is not None for m in "JNE")
            assert found == expected == cases(rows, width)
            counter += 1
    trio = [(F(0), v, F(1)) for v in ticks[-3:]]
    observed = model.count(trio, F(".02"))
    assert observed == independent(trio, F(".02"))
    assert (observed["B"], observed["P"], observed["J"]) == (0, 0, 1)
    print(f"Self-check passed on {counter} triples and {edges} edge spans.")
