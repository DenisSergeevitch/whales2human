"""Recount from the same parsed, screened minutes, independently of the listing and clock code."""

from bisect import bisect_left
from itertools import combinations, product
from math import atan2, cos, degrees, dist, isclose, radians, sin
from statistics import median


def matches(a, b, low, high):
    result = []
    pos = 0
    for t in a:
        j = bisect_left(b, t + low, pos)
        if j < len(b) and b[j] <= t + high:
            result.append(b[j] - t)
            pos = j + 1
    return result


def estimate(a, b):
    ds = sorted(y - x for x in a for y in b if abs(y - x) < 32000)
    if len(ds) < 12:
        return None
    peaks = [(bisect_left(ds, d + 480) - i, -d) for i, d in enumerate(ds)]
    count, neg = max(peaks)
    if count < 12 or any(n * 2 > count and abs(z - neg) > 1600 for n, z in peaks):
        return None
    offsets = matches(a, b, -neg, 479 - neg)
    return median(offsets) if len(offsets) >= 12 else None


def ray(marks):
    x = sum(cos(radians(m.b / 10)) for m in marks)
    y = sum(sin(radians(m.b / 10)) for m in marks)
    return degrees(atan2(y, x)) if dist((0, 0), (x, y)) * 2 >= len(marks) else None


def verify_pairs(views, shift, found):
    a, b = [
        {k: sorted((p.t + s * 16000) % 960000 for p in v) for k, v in tracks.items() if len(v) >= 12}
        for (tracks, _), s in zip(views, (0, shift))
    ]
    links = [(i, j) for i, j in product(a, b) if estimate(a[i], b[j]) is not None]
    unique = [(i, j) for i, j in links if sum(i == x or j == y for x, y in links) == 1]
    expected = set()
    for (i, j), (k, l) in combinations(sorted(unique), 2):
        groups = a[i], a[k], b[j], b[l]
        if sum(all(any(t // 160000 == m for t in g) for g in groups) for m in range(6)) < 3:
            continue
        ids = ((i, k), (j, l))
        if all(ray(v[0][q]) is not None for side, v in zip(ids, views) for q in side):
            expected.add(ids)
    assert expected == {ids for ids, _ in found}
    if shift:
        assert not links


def gap(a, b):
    return min((a - b) % 360, (b - a) % 360)


def votes(marks):
    bins = {}
    for p in marks:
        for i in range((p.b - 60) // 10 + 1, (p.b + 59) // 10 + 1):
            bins.setdefault((i + 180) % 360 - 180, []).append(p.t)
    leaders = [i for i in bins if len(bins[i]) >= 30]
    good = {i for i in leaders if sum(4000 < y - x < 25600 for x, y in zip(bins[i], bins[i][1:])) >= 20}
    selected = set()
    for i in sorted(leaders, key=lambda x: (-len(bins[x]), x)):
        if all(gap(i, k) >= 13 for k in selected):
            selected.add(i)
    return selected & good, good


def lists(view):
    tracks, marks = view
    if len(marks) < 40:
        return set(), set(), {i: set() for i in tracks}
    kept, free = votes(marks)
    return kept, free, {i: free & votes(track)[1] for i, track in tracks.items()}


def support(centres, rays, minimum):
    left, right = [{x for x in c if gap(x, r) < 6} for c, r in zip(centres, rays)]
    return any(gap(i, j) >= minimum for i in left for j in right)


def verify_case(ids, rays, tables, scores, views):
    for side, r, (kept, free, own), score, v in zip(ids, rays, tables, scores, views):
        alt = [ray(v[0][k]) for k in side]
        assert all(isclose(gap(i, j), 0, abs_tol=1e-8) for i, j in zip(r, alt))
        assert score == tuple(
            support(c, alt, 1) for c in ((kept, kept), (free, free), [own[k] for k in side])
        )


def verify_followup(row, views, ids, rays, tables, data, offsets, covered):
    missed = int(row["missed"] == 705)
    for i in (0, 1):
        centres = [tables[i][2][q] for q in ids[i]]
        assert row["feasible_miss" if i == missed else "feasible_list"] == support(centres, rays[i], 13)
    assert covered
    active = all(any(p.t >= 920000 for p in v[0][q]) for v, side in zip(views, ids) for q in side)
    if not active:
        assert row["status"] == "inactive"
        return
    for name, pair in zip("xy", zip(*ids)):
        lag = estimate(*([p.t for p in v[0][q]] for v, q in zip(views, pair)))
        later = []
        for values, s, q, device in zip(data, offsets, pair, ("384", "705")):
            start = (s + 60) * 16000
            ticks = [t - start for t, _, _, w in values if q == w]
            later.append(ticks[bisect_left(ticks, 0) : bisect_left(ticks, 160000)])
            assert row[name + device] == len(later[-1])
        for shift in (0, 120, -120):
            center = lag + shift * 16
            assert row[name + str(shift)] == len(matches(*later, center - 480, center + 480))
