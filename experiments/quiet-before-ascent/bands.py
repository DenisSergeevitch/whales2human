"""Rebuild the short certificate by direct interval tests, with independent pressure and masks."""

from pathlib import Path
import sys
import csv
from collections import Counter, defaultdict
from copy import copy
from bisect import bisect_left, bisect_right
from itertools import pairwise

sys.path.insert(0, str(Path(__file__).resolve().parent))
from audit_raw import read, eight, common, M

CUTS = [3, 7, 9, 11, 12, 13, 15, 17, 22, 91, 127, 279, 480]


def cover(edges):
    G = defaultdict(set)
    for i, j in edges:
        G[i].add(j)
    m = {}

    def augment(i, seen):
        for j in G[i] - seen:
            if j in seen:
                continue
            seen.add(j)
            if j not in m or augment(m[j], seen):
                m[j] = i
                return True
        return False

    for i in G:
        augment(i, set())
    # Alternating forest, to construct a cover. Edges always go to the right,
    # matched edges can also go to the left.
    assert len(set(m.values())) == len(m)
    assert all(j in G[i] for j, i in m.items())
    left = G.keys() - set(m.values())
    right = set()
    while True:
        before = len(left)
        for i in left:
            right.update(G[i])
        left.update(m[j] for j in right)
        if len(left) == before:
            break
    lc = G.keys() - left
    assert all(i in lc or targets <= right for i, targets in G.items())
    assert len(lc) + len(right) == len(m)
    return len(m)


def possible_copy(a, b, k):
    x = a.x[k]
    y = x + a.offset - b.offset
    left = a.x[bisect_left(a.x, x - 60 * M) : k + 1]
    right = b.x[bisect_left(b.x, y - 65 * M) : bisect_right(b.x, y + 5 * M)]
    count = sum(y - 55 * M <= z <= y - 5 * M for z in right)
    n = max(4, (min(len(left), count) + 4) // 5)
    offsets = sorted(
        (u - x) - (v - y) for u in left for v in right if abs((u - x) - (v - y)) <= 8 * M
    )
    return any(h - lower <= 4000 for h, lower in zip(offsets[n - 1 :], offsets))


def times(a, b):
    off = a.offset - b.offset
    for k, t in enumerate(a.x):
        if t < (a.on + 60) * M or t >= (a.off - 480) * M or t // M not in a.able:
            continue
        gap = a.x[k + 1] - t if k + 1 < len(a.x) else 481 * M
        if gap <= 3 * M or not eight(a, k):
            continue
        x = t + off
        available = [q for q in range(x // M - 5, x // M + 6) if q in b.still and b.follow(q, 680)]
        if not available:
            continue
        yield x, gap, len(available) == 11 and not possible_copy(a, b, k), available


def hits(x, d, slots, target, u, v):
    for b in target:
        difference = b * M - x
        if difference > (v + 135) * M:
            break
        if difference < (u + 15) * M:
            continue
        # A hit requires an allowed shift s and a common wait w. Ignore
        # dependence across alerts and include even the upper second boundary.
        # The feasible range of s for any w in [u,v] with w<d follows by projection.
        for t in slots:
            shift_min = max(-5 * M, t * M - x)
            shift_max = min(5 * M, (t + 1) * M - x)
            earliest = max(u * M, difference - 130 * M - shift_max)
            latest = min(v * M, difference - 20 * M - shift_min)
            if earliest <= latest and earliest < d:
                return True
    return False


def upper(a, b):
    rows = list(times(a, b))
    data = []
    for lo, hi in pairwise(CUTS):
        forced = {j for j, (_, d, z, slots) in enumerate(rows) if d > hi * M and z}
        all_hits = {
            j for j, (x, d, z, slots) in enumerate(rows) if hits(x, d, slots, b.ons, lo, hi)
        }
        data.append((len(forced), len(all_hits), len(forced & all_hits)))
    return data


def direct(a, b, wait=200):
    """One real assignment, at +5s except -5s for the later clock on April 29."""
    off = a.offset - b.offset

    def ok(t):
        return (
            t // M in a.able
            and (t + off) // M in b.still
            and b.follow((t + off) // M, 680)
            and (a.on + 60) * M <= t < (a.off - 480) * M
        )

    target = [s * M for s in b.ons if any(ok(u * M - off) for u in range(s - 610, s - 22))]
    count = 0
    links = []
    for i, t in enumerate(a.x):
        if i + 1 < len(a.x) and a.x[i + 1] <= t + wait * M:
            continue
        if not ok(t) or not eight(a, i) or common(a, b, i):
            continue
        count += 1
        z = t + off + (wait + 10) * M
        links.extend((i, k) for k in target if 10 * M <= k - z <= 120 * M)
    return count, cover(links), len(target)


def main(repo, folder, out):
    total = Counter()
    attained = []
    main_policy = []
    for tags in read(Path(repo), Path(folder)):
        a, b = tags[:2]
        if a.name.startswith("sw15_091"):
            continue
        for x, y in [(a, b), (b, a)]:
            terms = upper(x, y)
            total.update({(u, v): n for u, r in enumerate(terms) for v, n in enumerate(r)})
        main_policy.extend([direct(a, b, 30), direct(b, a, 30)])
        shift = -5 if b.name == "sw14_119b" else 5
        b = copy(b)
        b.offset += shift * M
        common.cache_clear()
        ans = [direct(a, b), direct(b, a)]
        attained.append([a.name[:-1], shift, *[sum(s) for s in zip(*ans)]])
    assert [sum(col) for col in zip(*main_policy)] == [14, 4, 229]
    cols = [list(z) for z in zip(*attained)]
    assert sum(cols[2]) == 11 and sum(cols[3]) == 5
    print("200 s witness", sum(cols[3]), sum(cols[2]), "targets", sum(cols[4]))
    with (Path(out) / "witness.csv").open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["deployment_group", "second_offset_s", "alarms", "hits", "targets"])
        w.writerows(attained)
    with (Path(out) / "twelve.csv").open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(
            ["lo_s", "hi_s", "forced", "possible_hits", "forced_possible", "forced_misses", "slack"]
        )
        for j, (lo, hi) in enumerate(pairwise(CUTS)):
            forced, m, k = [total[j, t] for t in (0, 1, 2)]
            assert 6 * m + 5 * k <= 5 * forced and k <= min(forced, m)
            w.writerow([lo, hi, forced, m, k, forced - k, 5 * forced - 6 * m - 5 * k])
            print(lo, hi, forced, m, k, forced - k)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError()
    main(*sys.argv[1:])
