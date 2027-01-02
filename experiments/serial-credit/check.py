"""Recount directly from CSV rows and check analytic vote expectations."""
import csv
import gzip
import math
import sys
from collections import Counter, defaultdict
from decimal import Decimal
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import score


def recount():
    streams = defaultdict(list)
    with gzip.open(score.SOURCE, "rt") as src:
        for i, (k, setting, animal, s, t, _) in enumerate(csv.reader(src), 1):
            if i > 1:
                streams[int(k), setting].append((i, animal, Decimal(s), Decimal(t)))
    result = []
    for (k, _), events in streams.items():
        low = min(r[2] for r in events) + 10
        high = max(r[2] for r in events) - 2
        for b in ("1", "2"):
            track = [r for r in events if r[1] == b]
            other = sorted(r[2] for r in events if r[1] != b)
            own = sorted(r[2] for r in track)
            groups = defaultdict(list)
            guard = Decimal("-Infinity")
            for i, _, start, t in sorted(track, key=lambda row: row[3]):
                if t < low or t > high or start <= guard:
                    continue
                if any(s <= t < e for _, _, s, e in track):
                    continue
                guard = t + 2
                past = {a for j, a, s, _ in events if j != i and t-10 < s <= t}
                key = b in past, bool(past - {b})
                assert key == score.history(t, start, [s for s in own if s <= t],
                                            [s for s in other if s <= t])
                m = sum(t < s <= guard for _, _, s, _ in track)
                groups[key].append((i, m))
            for (busy, _), members in groups.items():
                for (j, n), (i, m) in zip(members[::2], members[1::2]):
                    result.append((k, .05 if busy else .10, n, m, j, i))
    return sorted(result)


def margins(p, m, cell):
    """E[X], E[Y], E[XY] without enumerating the latent flips."""
    mode, delay, oracle = cell
    if m and oracle:
        p *= .5
    x = p if mode in ("clean", "checkX") else p + .04*(1-p)
    if not m:
        return x, 0, 0
    retained = {"clean": 1, "checkY": 1, "iid": 1-.04**m}.get(mode, .96)
    y = retained * (1-p*delay)
    # When the B outcome survives a common flip, the anchor is also correct.
    xy = retained*p*(1-delay)
    if mode in ("iid", "break", "checkY"):
        xy += .04*(1-p)*retained
    return x, y, xy


def expectation(p, n, m, cell):
    x, y, z = margins(p, n, cell)
    u, v, w = margins(p, m, cell)
    forward = (x-z)*(v-w) + (u-w)*(y-z)
    # F-R = -(X1-X2)(Y1-Y2) on every match, including nonvotes.
    return forward, forward + z + w - x*v - u*y


def boundaries():
    assert score.history(10, 10, [0, 10, 11], [0, 10]) == (False, True)
    assert score.count([10, 12, 13], 10, 12) == 1
    sample = {(1, "test", 1): [(0, 1, 0), (10, 2, 9), (12, 3, 12),
                               (15, 4, 14), (16, 5, 15), (30, 6, 30)]}
    funnel, _ = score.matches(sample)
    assert (funnel["edge"], funnel["active"], funnel["guard"], funnel["retained"]) == (2, 1, 1, 2)
    for n in range(151):
        expected = next((f for f in range(n+1) if
                         sum(math.comb(n, r) for r in range(f, n+1))*20 <= 1 << n), n+1)
        assert score.threshold(n) == expected


def main():
    boundaries()
    rows = recount()
    assert rows == sorted(score.matches(score.read())[1])
    print(len(rows), "matched keys, histories and outcomes agree")
    groups = Counter(row[1:4] for row in rows)
    for cell in score.CELLS:
        f = r = 0.
        for key, size in groups.items():
            a, b = expectation(*key, cell)
            c, d = score.votes(*key, cell)
            assert max(abs(a-c), abs(b-d)) < 1e-12
            f += a*size
            r += b*size
        print(*cell, f"{f:.5f} {r:.5f}")


if __name__ == "__main__":
    main()
