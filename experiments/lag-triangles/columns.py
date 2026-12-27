"""Verify a post hoc construction attaining the bound with counts alone."""
from itertools import product


def construction(n, k):
    d = [x - y for x, y in zip(n, k)]
    p = sum(d)
    q = max(0, max(n) - p)
    assert q <= min(k)
    start, rows = 0, []
    for count, gap in zip(n, d):
        row = list(range(-q, 0)) + [(start + h) % p for h in range(count - q)]
        assert len(row) == len(set(row)) == count
        rows.append(row)
        start += gap
    assert start == p
    through = set(rows[0])
    for i, count in enumerate(k):
        nxt = rows[(i + 1) % len(n)]
        columns = rows[i][:q] + rows[i][q+d[i]:]
        assert columns == nxt[:count] and len(columns) == count
        through.intersection_update(columns)
    assert through == set(range(-q, 0))


if __name__ == "__main__":
    for length, max_size in [(3, 5), (4, 4), (5, 3), (6, 2)]:
        cases = 0
        for n in product(range(max_size + 1), repeat=length):
            allowed = [range(min(x, y) + 1) for x, y in zip(n, n[1:] + n[:1])]
            for k in product(*allowed):
                construction(n, k)
                cases += 1
        print(length, max_size, cases)
