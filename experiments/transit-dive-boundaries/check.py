"""Independent, standard-library recount of both Norwegian cohorts from source."""

import gzip
import hashlib
import itertools
import math
import struct
import sys
from bisect import bisect_left
from collections import Counter, defaultdict
from statistics import fmean, median, quantiles


def source_tables(path):
    with open(path, "rb") as f:
        assert hashlib.file_digest(f, "sha256").hexdigest() == (
            "22da2fa0fb7addd25370766265a278a475922f5265cd5bf8181d16ace4602bd9"
        )
    with gzip.open(path) as f:
        m = f.read(179576233)
        f.seek(684560637)
        d = f.read(150000)

    def column(data, i, n):
        assert struct.unpack_from(">I", data, i + 4)[0] == n
        if data[i + 3] == 14:
            return struct.unpack_from(f">{n}d", data, i + 8)
        return [s.decode() for (s,) in struct.iter_unpack(">8x9s", data[i + 8 : i + 8 + 17 * n])]

    minutes, dives = defaultdict(list), defaultdict(list)
    for k, s, z, utc in zip(
        *(column(m, p, 37301) for p in (177450028, 178084153, 179277817, 177151536)), strict=True
    ):
        minutes[k].append((s, z, utc))
    for k, a, b, x, y in zip(
        *(column(d, p, 1099) for p in (28, 27519, 36319, 129975, 138851)), strict=True
    ):
        dives[k].append((a, b, x, y))
    return minutes, dives


def eligible(points, minutes, dives):
    origin = median(utc - s for s, z, utc in minutes)
    if any(
        abs(x - a - origin) > 0.1 or abs(y - b - origin) > 0.1 or a >= b for a, b, x, y in dives
    ):
        return False
    if any(u[1] > v[0] for u, v in itertools.pairwise(dives)):
        return False
    errors = []
    times = [p[0] for p in points]
    for s, z, _ in minutes:
        j = bisect_left(times, s)
        a, b = min(points[max(j - 1, 0) : j + 1], key=lambda p: abs(p[0] - s))
        if abs(a - s) <= 1 and math.isfinite(z):
            errors.append(abs(b - z))
    return (
        len(errors) >= 100
        and median(errors) <= 1
        and quantiles(errors, n=10, method="inclusive")[8] <= 3
    )


def fractions(block, by_time, shallow_times, counts):
    if not block:
        return None
    peak = max(range(len(block)), key=lambda i: block[i][1])
    maximum = block[peak][1]
    if maximum < 200:
        return None
    values, crossed, retained = [], [], 0.0
    flagged = 0
    for side, leg in enumerate((block[: peak + 1], block[peak:])):
        if sum(z <= 0.75 * maximum for t, z, d in leg) < 20:
            return None
        span, long = 0.0, 0.0
        for (t, z, d), (u, w, e) in itertools.pairwise(leg):
            if max(z, w) > 0.75 * maximum:
                continue
            span += u - t
            if u - t > 2.5:
                long += u - t
                if d != e and None not in (d, e):
                    crossed.append((side, t, u))
                if side and by_time is None:
                    reach = 4 * (u - t)
                    if (
                        z > 20
                        and w > 20
                        and (z - 20) + (w - 20) > reach
                        and abs(w - z) <= reach
                        and not any(t < s < u for s in shallow_times)
                    ):
                        retained += u - t
                    else:
                        flagged += 1
        if span < 60:
            return None
        values.append(long / span)
    if by_time is not None:
        for side, t, u in crossed:
            by_time(side, t, u)
    else:
        counts["flagged"] += flagged
        values.append(retained / span)
    return values


def recount(click_file, archive_file):
    minutes, dives = source_tables(archive_file)
    raw = {k: [] for k in minutes.keys() & dives.keys() if k != "sw19_243a"}
    digest = hashlib.sha256()
    with open(click_file, "rb") as f:
        digest.update(next(f))
        for line in f:
            digest.update(line)
            _, t, name, z = line.split()
            tag = name.decode().strip('"')
            if (
                tag in raw
                and b"NA" not in (t, z)
                and math.isfinite(float(t))
                and math.isfinite(float(z))
            ):
                raw[tag].append((float(t), float(z)))
    assert digest.hexdigest() == "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2"

    totals = [[], []]
    counts = Counter()
    for tag in sorted(raw):
        points = sorted(raw[tag], key=lambda x: x[0])
        runs = sorted(dives[tag])
        m = minutes[tag]
        if not points or not eligible(points, m, runs):
            continue
        chunks, actual = [], [[] for _ in runs]
        j = 0
        for t, z in points:
            while j < len(runs) and t >= runs[j][1]:
                j += 1
            index = j if j < len(runs) and t >= runs[j][0] else None
            if not chunks or t - chunks[-1][-1][0] > 600:
                chunks.append([])
            item = (t, z, index)
            chunks[-1].append(item)
            if index is not None:
                actual[index].append(item)

        def tally(side, t, u, marks=m):
            counts["crossed", side] += 1
            if any(t < s < u and math.isfinite(z) and z < 20 for s, z, _ in marks):
                counts["shallow", side] += 1

        shallow_times = [s for s, z, _ in m if math.isfinite(z) and z < 20]
        for method, blocks in enumerate((chunks, actual)):
            rows = [
                r
                for block in blocks
                if (r := fractions(block, None if method else tally, shallow_times, counts))
            ]
            assert rows, tag
            counts["units", method] += len(rows)
            totals[method].append(tuple(map(fmean, zip(*rows, strict=True))))
    print("Counts", dict(counts))
    for method, group in enumerate(totals):
        down, up, *stress = map(fmean, zip(*group, strict=True))
        print("Method, tags, descent, ascent, contrast", method, len(group), down, up, up - down)
        if stress:
            print("Stress contrast", stress[0] - down)


if __name__ == "__main__":
    recount(*sys.argv[1:])
