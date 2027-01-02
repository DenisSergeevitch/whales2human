"""Independent scalar T-1767 recount, with no imports from the scoring program."""
import hashlib
from itertools import groupby
from math import isfinite, sqrt
from pathlib import Path
from statistics import mean
import sys


def rows(path, expected_hash):
    with Path(path).open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != expected_hash:
            raise ValueError("input digest disagrees")
        stream.seek(0)
        next(stream)
        yield from (line.split() for line in stream)


def clicks_on_tag(records):
    data = []
    for _, raw_time, _, raw_depth in records:
        t = float(raw_time)
        if isfinite(t):
            data.append((t, float(raw_depth) if raw_depth != b"NA" else float("nan")))
    data.sort(key=lambda record: record[0])
    time, depth = [], []
    for t, tied in groupby(data, key=lambda record: record[0]):
        z = next(tied)[1]
        time.append(t)
        depth.append(z if all(other == z for _, other in tied) else float("nan"))
    return time, depth


def stable(intervals):
    return intervals[-1] / intervals[0] <= 1.10


def regular(interval):
    return 0.20 <= interval <= 2.50


def two_flank_mismatch(interval, m1, m2):
    if interval <= 2.50:
        return True
    for m in (m1, m2):
        ratio = interval / m
        if not 2.5 <= ratio <= 6.5 or abs(ratio - round(ratio)) < 0.20:
            return False
    return True


def count_tag(tag, time, depth):
    tally = [[0] * 6 for _ in range(2)]
    gaps = [after - before for before, after in zip(time, time[1:])]
    for i in range(6, len(gaps) - 6):
        p, center, f = gaps[i - 1:i + 2]
        if not regular(center) or not (regular(p) or p >= 3.00) or not (regular(f) or f >= 3.00):
            continue
        if not (depth[i] >= 100 and depth[i + 1] >= 100 and isfinite(depth[i]) and isfinite(depth[i + 1])):
            continue
        if tag == b'"sw15_091a"' and time[i + 7] >= 6420:
            continue
        if tag == b'"sw15_078c"' and time[i - 6] <= 16600 and time[i + 7] >= 16100:
            continue
        left = sorted(gaps[i - 6:i - 1])
        right = sorted(gaps[i + 2:i + 7])
        if not (regular(left[0]) and regular(left[-1]) and regular(right[0]) and regular(right[-1])):
            continue
        a, b = left[2], right[2]
        if max(a, b) / min(a, b) > 1.10:
            continue
        ratio = center / sqrt(a * b)
        late = 1.05 <= ratio <= 1.40
        if not late and not 0.98 <= ratio <= 1.02:
            continue
        past, future = p >= 3.00, f >= 3.00
        offset = 3 * late
        tally[0][offset] += 1
        tally[0][offset + 1] += past
        tally[0][offset + 2] += future
        if stable(left) and stable(right) and two_flank_mismatch(p, a, b) and two_flank_mismatch(f, a, b):
            tally[1][offset] += 1
            tally[1][offset + 1] += past
            tally[1][offset + 2] += future
    return tally


def report(table):
    supported = [v for v in table.values() if min(v[0], v[3]) >= 20 and v[1] + v[2] + v[4] + v[5]]
    print(f"dates {len(supported)}/{len(table)}")
    print(f"  all integer counts {list(map(sum, zip(*table.values())))}")
    print(f"  retained integer counts {list(map(sum, zip(*supported)))}")
    if supported:
        effects = [(f_l - p_l) / n_l - (f_o - p_o) / n_o for n_o, p_o, f_o, n_l, p_l, f_l in supported]
        print(f"  equal-date direction (pp) {100 * mean(effects):+.6f}")
    print("  date counts digest", hashlib.sha256(repr(sorted(table.items())).encode()).hexdigest())


def main(click_path, tag_path):
    date_tags = {}
    for row in rows(tag_path, "4756564011fa6dbadb4ede563cff1a285bfb3eccf4001f0fda25c4308ad58eb6"):
        name, year = row[1], row[3]
        date_tags[name] = (int(year), int(name.split(b"_")[1][:3]))
    tables = {panel: {} for panel in ("main", "one_tag", "phase")}
    seen, first = set(), {}
    for tag in sorted(date_tags):
        first.setdefault(date_tags[tag], tag)
    source = rows(click_path, "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2")
    for tag, records in groupby(source, key=lambda record: record[2]):
        if tag not in date_tags:
            continue
        if tag in seen:
            raise ValueError("allowlisted tag occurs in disjoint source blocks")
        seen.add(tag)
        time, depth = clicks_on_tag(records)
        ordinary_counts, phase_counts = count_tag(tag, time, depth)
        date = date_tags[tag]
        for panel, values in (("main", ordinary_counts), ("one_tag", ordinary_counts), ("phase", phase_counts)):
            if panel != "one_tag" or tag == first[date]:
                total = tables[panel].setdefault(date, [0] * 6)
                total[:] = [x + y for x, y in zip(total, values)]
    if seen != date_tags.keys():
        raise ValueError("loaded tag set does not match source roster")
    for panel, table in tables.items():
        print(panel)
        report(table)


if __name__ == "__main__":
    main(*sys.argv[1:])
