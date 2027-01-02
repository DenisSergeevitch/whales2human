"""T-3326. Compare unmodified paths at Blake. Times in samples within each file."""

import itertools
import math
import sys
from bisect import bisect_left
from collections import Counter, defaultdict
from datetime import UTC, datetime
from pathlib import Path
from typing import NamedTuple

import pyarrow.parquet as pq

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import score

HZ = score.HZ
PILOT = {"20191030", "20191031"}


class Ray(NamedTuple):
    t: int
    b: int  # tenths of a degree
    h: int
    echo: bool


class Trial(NamedTuple):
    day: str
    files: tuple
    # A and B on 384, then A and B on 705. Tuples of previous, centre and next.
    a: tuple
    b: tuple
    c: tuple
    d: tuple
    extra: int  # distinct centre reflections in both views
    kind: str

    def times(self):
        return (self.a, self.b, self.c, self.d)

    def gaps(self):
        return self.b[1] - self.a[1], self.d[1] - self.c[1]

    def centres(self):
        return {(i // 2, t[1]) for i, t in enumerate(self.times())}


def load_rays(folder, serial, names):
    columns = ["recording", "second", "bearing", "height", "echo"]
    table = pq.read_table(folder / f"{serial}.parquet", columns=columns, filters=[("recording", "in", sorted(names))])
    files = defaultdict(dict)
    for name, t, b, h, echo in zip(*(table[c].to_pylist() for c in columns), strict=True):
        if math.isfinite(b) and math.isfinite(h):
            t = round(t * HZ)
            if t in files[name]:
                raise ValueError(f"duplicate arrival in {name}")
            files[name][t] = Ray(t, round(b * 10), round(h * 10), echo)
    return files


def image(direct, late, depth):
    """Check altitude of a flat-surface return, given the direct altitude and delay."""
    if abs(score.angle(direct.b, late.b)) > 60 or late.h - direct.h < 15:
        return False
    alpha = math.radians(direct.h / 10)
    path = (late.t - direct.t) * 1500 / HZ
    den = 4 * depth * math.sin(alpha) + 2 * path
    if den <= 0 or path >= 2 * depth:
        return False
    distance = (4 * depth**2 - path**2) / den
    expected = math.atan2(2 * depth - distance * math.sin(alpha), distance * math.cos(alpha))
    return abs(math.degrees(expected) - late.h / 10) <= 5


def echoes(rays, depth, flagged=True):
    candidates = sorted(v for v in rays.values() if not flagged or v.echo)
    memo = {}

    def arrival(t):
        if t not in memo:
            i = bisect_left(candidates, (t + 128,))
            j = bisect_left(candidates, (t + 20000,))
            hits = [v.t for v in candidates[i:j] if image(rays[t], v, depth)]
            memo[t] = hits[0] if len(hits) == 1 else None
        return memo[t]

    return arrival


def covers(ra, rb, pilot):
    for a, (start, length) in sorted(ra.items()):
        for m in range(int(length // 60)):
            t = start + 60 * m
            day = datetime.fromtimestamp(t, UTC).strftime("%Y%m%d")
            if (day in PILOT) != pilot:
                continue
            targets = [k for k, (u, n) in rb.items() if u <= t and u + n >= t + 60]
            if len(targets) == 1:
                b = targets[0]
                yield day, (a, b), (m * 60 * HZ, (t - rb[b][0]) * HZ)


def trials(folder, pilot=True, flagged=True, depths=(868, 868)):
    score.verify(folder)
    (ra, da), (rb, db) = [score.load(folder, name) for name in score.IDS]
    panel = list(covers(ra, rb, pilot))
    files = [load_rays(folder, serial, {names[k] for _, names, _ in panel}) for k, serial in enumerate(score.IDS)]
    flow = Counter(minutes=len(panel))
    rows = []
    previous = None
    for day, names, (x, y) in panel:
        if names != previous:
            (f, g) = [files[k][name] for k, name in enumerate(names)]
            e = echoes(f, depths[0], flagged)
            h = echoes(g, depths[1], flagged)
            previous = names
        w, _ = score.minute(da[names[0]], x)
        r, _ = score.minute(db[names[1]], y)
        for t in range(0, 60 * HZ, 10 * HZ):
            blocks = []
            for i, j, lag in sorted(score.links(w, r, t)):
                pool = []
                for q in score.triples(i, j, lag, w[i], r[j], t):
                    flow["linked"] += 1
                    mid = [z.t for z in r[j] if q.left.t < z.t < q.right.t]
                    if len(mid) != 1 or abs(mid[0] - q.pred) > 64:
                        continue
                    a = tuple(x + m.t for m in w[i][q.i - 1 : q.i + 2])
                    c = (y + q.left.t, y + mid[0], y + q.right.t)
                    b = tuple(map(e, a))
                    d = tuple(map(h, c))
                    pool.append((a, b, c, d))
                    flow["centres"] += 1
                    flow["384 echo"] += b[1] is not None
                    flow["705 echo"] += d[1] is not None
                    if b[1] is not None and d[1] is not None:
                        rows.append(Trial(day, names, a, b, c, d, 0, "E"))
                blocks.append(pool)
            for s, u in itertools.combinations(blocks, 2):
                for left, right in itertools.product(s, u):
                    (a, b, c, d), (aa, bb, cc, dd) = sorted((left, right), key=lambda v: v[0][1])
                    if not 384 <= aa[1] - a[1] < 20000:
                        continue
                    if min(abs(score.angle(f[a[1]].b, f[aa[1]].b)), abs(score.angle(g[c[1]].b, g[cc[1]].b))) < 200:
                        continue
                    extra = sum(z[1] is not None for z in (b, bb, d, dd))
                    rows.append(Trial(day, names, a, aa, c, cc, extra, "D"))
    return rows, flow


def ratio(a, b, tol=16, k=1.5):
    """Can two positive intervals fit after allowing tol samples per mark?"""
    return max(a, b) - 2 * tol > k * (min(a, b) + 2 * tol)


def surface(row, tol=16, k=1.5):
    x, y = row.gaps()
    return ratio(abs(x), abs(y), tol, k)


def pace(a, b, tol=16, v=15):
    if None in (*a, *b):
        return None
    return any(ratio(a[j] - a[i], b[j] - b[i], tol, (1400 + v) / (1400 - v)) for i, j in ((0, 1), (1, 2), (0, 2)))


# Post hoc stress test. Hold the first train fixed and give the other path any neighbours.
RELAX = ((6, 16, 15), (180, 16, 15), (180, 64, 30))


def alternatives(rays, a, b, rule):
    degrees, tol, v = rule
    anchor = b[1]
    times = sorted(rays)
    ends = []
    for side in (-1, 1):
        gap = abs(a[1 + side] - a[1])
        # Every compatible arrival lies within this radius of a constant-delay copy.
        width = math.ceil((gap + 2 * tol) * (1400 + v) / (1400 - v) - gap + 2 * tol)
        mid = anchor + side * gap
        nearby = times[bisect_left(times, mid - width) : bisect_left(times, mid + width + 1)]
        ends.append(
            [
                t
                for t in nearby
                if t not in a
                and side * (t - anchor) > 0
                and abs(score.angle(rays[t].b, rays[anchor].b)) <= degrees * 10
            ]
        )
    return any(not pace(a, (i, anchor, j), tol, v) for i, j in itertools.product(*ends))


def match(rows, percent, both=False):
    """One-use centre marks, within file pair. Rank by relative gap error then time."""
    buckets = defaultdict(lambda: ([], []))
    for z in rows:
        if both and (None in z.b or None in z.d):
            continue
        buckets[z.files][int(z.kind == "D")].append(z)
    for names in sorted(buckets):
        edges = []
        for e, d in itertools.product(*buckets[names]):
            a, b = sorted((e.gaps()[0], d.gaps()[0]))
            if 100 * b <= (100 + percent) * a and not (e.centres() & d.centres()):
                edges.append((b / a, abs(d.a[1] - e.a[1]), e.a[1], d.a[1], d.b[1], e, d))
        used = set()
        for *_, e, d in sorted(edges):
            marks = e.centres() | d.centres()
            if not used & marks:
                used.update(marks)
                yield e, d


def describe(rows):
    for group in ("E", "D"):
        r = [z for z in rows if z.kind == group]
        print(
            group,
            len(r),
            "files",
            len({z.files for z in r}),
            "days",
            len({z.day for z in r}),
            "extra",
            sorted(Counter(z.extra for z in r).items()),
            "flip",
            sum(z.gaps()[1] < -32 for z in r),
            "surface",
            sum(map(surface, r)),
            "pace",
            Counter(pace(z.a, z.b) for z in r),
            Counter(pace(z.c, z.d) for z in r),
        )


if __name__ == "__main__":
    data, flow = trials(Path(sys.argv[1]))
    print(flow)
    describe(data)
    for all_flanks in (False, True):
        for pct in (10, 20):
            pairs = list(match(data, pct, all_flanks))
            print("matched", pct, all_flanks)
            describe(list(itertools.chain(*pairs)))
