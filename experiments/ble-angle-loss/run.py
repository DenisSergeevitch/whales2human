"""T-3725. Compare the same two paths at two receivers. Run from repository root."""

import csv
import hashlib
import math
import sys
from collections import Counter
from datetime import UTC, datetime
from itertools import combinations, product
from pathlib import Path
from statistics import mean

import numpy as np

HERE = Path(__file__).resolve().parent
BASE = HERE.parent / "ble-missing-middle"
sys.path.insert(0, str(BASE))
sys.path.insert(0, str(HERE))
import check
import continuation
import score as ble
from continuation import angle

HZ = ble.HZ
SPAN = HZ * 60


def verify(folder):
    pins = (BASE / "plan.md").read_text().split("SHA-256\n\n")[1].splitlines()[1:-1]
    if len(pins) != 7:
        raise ValueError("T-3326 pins")
    for line in pins:
        sha, name = line.split()
        if name.endswith("/days.csv"):
            sha = "9a61e5c85bd87e064be5030c5e51b713e939624bb27d5ac643f7237a7854d308"
        path = (folder if name.endswith(".parquet") else HERE.parents[1]) / name
        with path.open("rb") as f:
            if hashlib.file_digest(f, "sha256").hexdigest() != sha:
                raise ValueError(name)


def links(a, b):
    passed = [
        (i, j)
        for i in a
        for j in b
        if min(len(a[i]), len(b[j])) >= 12 and ble.clock(a[i], b[j]) is not None
    ]
    left = Counter(i for i, j in passed)
    right = Counter(j for i, j in passed)
    return [(i, j) for i, j in passed if left[i] == right[j] == 1]


def direction(track):
    z = np.mean(np.exp(1j * np.radians([p.b / 10 for p in track])))
    return float(np.angle(z, deg=True)) if abs(z) >= 0.5 else None


def pairs(views, shift, count, link=links, bearing=direction):
    a, b = [
        {i: np.sort([(m.t + s * HZ) % SPAN for m in v]) for i, v in tracks.items()}
        for (tracks, _), s in zip(views, (0, shift))
    ]
    edges = link(a, b)
    count["links"] += len(edges)
    for x, y in combinations(sorted(edges), 2):
        count["pairs"] += 1
        ids = tuple(zip(x, y))
        rays = [[bearing(tracks[i]) for i in side] for side, (tracks, _) in zip(ids, views)]
        if any(None in r for r in rays):
            count["diffuse"] += 1
            continue
        bins = [set(tracks[i] // (10 * HZ)) for side, tracks in zip(ids, (a, b)) for i in side]
        if len(set.intersection(*bins)) < 3:
            count["sparse"] += 1
            continue
        yield ids, rays


def cones(marks):
    """Integer tenths avoid rounding exactly at the 6 degree boundary."""
    grid = np.arange(-180, 180)
    times = np.array([m.t for m in marks])
    b = np.array([m.b for m in marks])
    seq = np.sort(b)
    seq = np.concatenate((seq - 3600, seq, seq + 3600))
    n = seq.searchsorted(grid * 10 + 60) - seq.searchsorted(grid * 10 - 60, side="right")
    good = set()
    for c in grid[n >= 30]:
        gaps = np.diff(times[abs(ble.angle(b, 10 * c)) < 60])
        if np.count_nonzero((gaps > HZ // 4) & (gaps < 25600)) >= 20:
            good.add(int(c))
    return grid, n, good


def lists(view):
    tracks, marks = view
    if len(marks) < 40:
        return set(), set(), {i: set() for i in tracks}
    grid, n, free = cones(marks)
    kept = set()
    while n.max() >= 30:
        c = int(grid[n.argmax()])
        if c in free:
            kept.add(c)
        n[angle(grid, c) < 13] = 0
    return kept, free, {i: cones(v)[2] & free for i, v in tracks.items()}


def hits(lists_for_view, ids, rays):
    kept, free, strict = lists_for_view

    def paired(left, right):
        return int(
            any(
                i != j and angle(i, rays[0]) < 6 and angle(j, rays[1]) < 6
                for i, j in product(left, right)
            )
        )

    return paired(kept, kept), paired(free, free), paired(*(strict[i] for i in ids))


def panel(folder):
    (ra, da), (rb, db) = [ble.load(folder, name) for name in ble.IDS]
    for a, (start, length) in sorted(ra.items()):
        for m in range(int(length // 60)):
            t = start + m * 60
            ble.flow["full"] += 1
            targets = [k for k, (u, n) in rb.items() if u <= t and u + n >= t + 60]
            if len(targets) != 1:
                continue
            (b,) = targets
            utc = datetime.fromtimestamp(t, UTC)
            ble.flow["midnight"] += utc.date() != datetime.fromtimestamp(t + 69, UTC).date()
            offsets = (60 * m, t - rb[b][0])
            data = (da[a], db[b])
            views = [ble.minute(v, s * HZ) for v, s in zip(data, offsets)]
            covered = offsets[0] + 70 <= length and offsets[1] + 70 <= rb[b][1]
            yield (utc.isoformat()[:19], a, m, b), views, data, offsets, covered


def follow(ids, views, data, offsets, covered):
    if not covered:
        return ["edge", "edge"]
    result = []
    for pair in zip(*ids):
        if any(tracks[i][-1].t < SPAN - 2.5 * HZ for i, (tracks, _) in zip(pair, views)):
            result.append("inactive")
        else:
            counts = [
                sum(w == i and (s + 60) * HZ <= t < (s + 70) * HZ for t, _, _, w in v)
                for i, s, v in zip(pair, offsets, data)
            ]
            result.append("/".join(map(str, counts)))
    return result


def compare(folder, out=None):
    discordant = []
    counts = {s: Counter() for s in (0, 20, -20)}
    days = Counter()
    rows = []
    for loc, views, data, offsets, covered in panel(folder):
        days[loc[0][:10]] += 1
        for s, count in counts.items():
            found = list(pairs(views, s, count))
            check.verify_pairs(views, s, found)
            if not found:
                continue
            count["minutes"] += 1
            if not s:
                tables = [lists(v) for v in views]
                assert tables == [check.lists(v) for v in views], loc
            for ids, rays in found:
                ang = [angle(*r) for r in rays]
                kind = (
                    "contrast"
                    if min(ang) <= 13 and max(ang) >= 21
                    else "wide"
                    if min(ang) >= 21
                    else "other"
                )
                count[kind] += 1
                if s:
                    continue
                scores = [hits(tab, i, r) for tab, i, r in zip(tables, ids, rays)]
                nxt = follow(ids, views, data, offsets, covered) if kind == "contrast" else ["", ""]
                check.verify_case(ids, rays, tables, scores, views)
                if scores[0][0] != scores[1][0]:
                    row = continuation.case(
                        loc, views, data, offsets, covered, ids, rays, tables, scores[0][0]
                    )
                    discordant.append(row)
                    check.verify_followup(row, views, ids, rays, tables, data, offsets, covered)
                rows.append((*loc, *ids[0], *ids[1], *ang, kind, *scores[0], *scores[1], *nxt))
    print("independent recount passed")
    print(
        "pairs, file pairs, dates",
        len(rows),
        len({(r[1], r[3]) for r in rows}),
        len({r[0][:10] for r in rows}),
    )
    print("flow", dict(ble.flow))
    print("minutes", dict(days))
    for s, c in counts.items():
        print("shift", s, dict(c))
    continuation.report(discordant, out)
    print(
        "strict among missed discordant",
        sum(r[13] if not r[11] else r[16] for r in rows if r[11] != r[14]),
    )
    return rows


def report(rows):
    for day in sorted({r[0][:10] for r in rows}):
        dayrows = [r for r in rows if r[0][:10] == day]
        discord = [r for r in dayrows if r[11] != r[14]]
        print(
            day,
            "pairs, discordant, smaller miss",
            len(dayrows),
            len(discord),
            sum((r[8] < r[9] and not r[11]) or (r[8] > r[9] and not r[14]) for r in discord),
        )
    for name in ("contrast", "wide", "other"):
        subset = [r for r in rows if r[10] == name]
        print(
            name,
            "minutes",
            len({r[0] for r in subset}),
            "both,384,705,neither",
            [sum((r[11], r[14]) == k for r in subset) for k in [(1, 1), (1, 0), (0, 1), (0, 0)]],
        )
    for band in range(3):
        views = [
            r[k : k + 3] for r in rows for a, k in zip(r[8:10], (11, 14)) if (a > 13) + (a >= 21) == band
        ]
        print(
            "band",
            band,
            "views, lost, restored, strict restorations",
            len(views),
            sum(not a for a, b, c in views),
            sum(b - a for a, b, c in views),
            sum(c and not a for a, b, c in views),
        )
    cases = [r for r in rows if r[10] == "contrast"]
    if not cases:

        def distance(r):
            x, y = sorted(r[8:10])
            return max(x - 13, 0) + max(21 - y, 0), r[0], r[4:6]

        print("closest", min(rows, key=distance, default=None))
        return
    gain = [
        (r[0][:10], (r[1], r[3]), r[8] <= 13, (r[14] - r[11]) * (1 if r[8] <= 13 else -1)) for r in cases
    ]
    days = sorted({d for d, f, a, g in gain})
    for key in [*days, True, False, "all"]:
        scores = [g for d, f, a, g in gain if key in (d, a, "all")]
        print(
            key,
            len(scores),
            "wide only",
            scores.count(1),
            "close only",
            scores.count(-1),
            "gain",
            mean(scores) if scores else "-",
        )
    files = Counter(f for d, f, a, g in gain)
    top = min(files, key=lambda f: (-files[f], f))
    print(
        "file pairs", len(files), "omit", top, mean([g for d, f, a, g in gain if f != top] or [math.nan])
    )
    loo = [mean(g for d, f, a, g in gain if d != day) for day in days] if len(days) > 1 else []
    print("omit date", loo)
    for row in cases:
        print(row)


if __name__ == "__main__":
    folder = Path(sys.argv[1])
    verify(folder)
    if not __debug__:
        sys.exit("Enable assertions to run the independent recount.")

    rows = compare(folder, Path(sys.argv[3]) if len(sys.argv) > 3 else None)
    report(rows)
    if len(sys.argv) > 2:
        with open(sys.argv[2], "w", newline="") as out:
            writer = csv.writer(out, lineterminator="\n")
            writer.writerow(
                [
                    "utc",
                    "file384",
                    "m",
                    "file705",
                    "x384",
                    "y384",
                    "x705",
                    "y705",
                    "deg384",
                    "deg705",
                    "panel",
                    "list384",
                    "free384",
                    "strict384",
                    "list705",
                    "free705",
                    "strict705",
                    "nextX",
                    "nextY",
                ]
            )
            writer.writerows(r[:8] + tuple(round(a, 4) for a in r[8:10]) + r[10:] for r in rows)
