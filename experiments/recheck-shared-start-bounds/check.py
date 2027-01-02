"""Independent T-2862 recount using weighted exposed/baseline group contrasts."""
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
import csv
from hashlib import file_digest, sha1
import json
import math
from pathlib import Path
import sys


OFFSETS = [
    {"sw14_106a": 0, "sw14_106b": 12897},
    {"sw14_114a": 0, "sw14_114b": 4288},
    {"sw14_119a": 0, "sw14_119b": 1870},
    {"sw15_061a": -4986, "sw15_061b": 0, "sw15_061c": 3834},
    {"sw15_078a": 0, "sw15_078b": 1224, "sw15_078c": 2467},
    {"sw15_090a": 0, "sw15_090b": 1450, "sw15_090c": 4789},
    {"sw15_091a": 0, "sw15_091b": 2011},
    {"sw15_100a": 0, "sw15_100b": 2752},
]
DIGESTS = (
    "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2",
    "eb0b932b0789b93059a1333d1bc01ea326f82810",
    "ae798904cb481f66eba65af4ebf4f6c482e9cdde",
)


def load_inputs(clall, dives, deployments):
    with open(clall, "rb") as handle:
        assert file_digest(handle, "sha256").hexdigest() == DIGESTS[0]
    for name, expected in zip((dives, deployments), DIGESTS[1:]):
        data = Path(name).read_bytes()
        assert sha1(b"blob %d\x00" % len(data) + data).hexdigest() == expected, name
    selected = {tag for group in OFFSETS for tag in group}
    by_tag = defaultdict(set)
    with open(clall, encoding="ascii") as handle:
        next(handle)
        for line in handle:
            _, time, label, _ = line.split()
            key = label.strip('"')
            if key in selected:
                by_tag[key].add(float(time))
    with open(dives, newline="") as handle:
        dive_rows = [row for row in csv.DictReader(handle) if row["tag"] in selected]
    with open(deployments, newline="") as handle:
        wear = {row["tag"]: (float(row["on_whale_s"]), float(row["off_whale_s"]))
                for row in csv.DictReader(handle) if row["tag"] in selected}
    return {key: sorted(values) for key, values in by_tag.items()}, dive_rows, wear


def subtract(own, partner):
    if len(own) <= 4 or len(partner) <= 4:
        return own
    rejected = set()
    own_lefts = own[:-3]
    own_gaps = [b - a for a, b in zip(own, own[1:])]
    for j, other_anchor in enumerate(partner[:-3]):
        lo = bisect_right(own_lefts, other_anchor - 15)
        hi = bisect_right(own_lefts, other_anchor + 15)
        other_gaps = [partner[k + 1] - partner[k] for k in range(j, j + 3)]
        for i in range(lo, hi):
            if (own[i] - 15 <= other_anchor < own[i] + 15
                    and all(abs(other_gaps[k] - own_gaps[i + k]) < .003 for k in range(3))):
                rejected.update(own[i:i + 4])
    return [point for point in own if point not in rejected]


def latency(points, a):
    for i in range(len(points) - 10):
        if points[i + 10] <= points[i] + 30:
            return max(60, min(600, points[i] - a))
    return None


def cases(click_lists, dive_rows, wear):
    cohorts = {tag: offsets for offsets in OFFSETS for tag in offsets}
    result = []
    for dive in dive_rows:
        tag = dive["tag"]
        a, b = float(dive["start_s"]), float(dive["end_s"])
        if float(dive["max_depth_m"]) < 200:
            continue
        raw_dive = [t for t in click_lists[tag] if a <= t <= b]
        if len(raw_dive) < 100:
            continue
        offsets = cohorts[tag]
        on = []
        for other, offset in offsets.items():
            delta = offset - offsets[tag]
            if other != tag and wear[other][0] + delta <= a - 60 and wear[other][1] + delta >= a:
                on.append((other, delta))
        if not on:
            continue
        raw = [t for t in raw_dive if t <= a + 1200]
        filtered = raw
        max_count = 0
        for other, delta in on:
            all_times = [t + delta for t in click_lists[other]]
            max_count = max(max_count, sum(a - 60 <= t < a for t in all_times))
            filtered = subtract(filtered, [t for t in all_times if a - 30 < t < a + 1230])
        exposure = "active" if max_count >= 20 else "intermediate" if max_count else "zero"
        earliest, latest = latency(raw, a), latency(filtered, a)
        complete = earliest is not None and latest is not None
        supported = complete and b >= a + 630 and wear[tag][0] <= a and wear[tag][1] >= a + 630
        supported = supported and all(wear[other][1] + delta >= a + 630 for other, delta in on)
        earliest = 600 if earliest is None else earliest
        latest = 600 if latest is None else latest
        if earliest > latest:
            raise ValueError("Deletion produced an earlier start")
        bound = (earliest, latest) if supported else (60, 600)
        result.append((tag, exposure, earliest, latest, complete, *bound, supported))
    return result


def contrasts(rows):
    tagged = defaultdict(lambda: defaultdict(list))
    for tag, exposure, raw, deleted, _, lower, upper, _ in rows:
        tagged[tag][exposure].append((raw, deleted, lower, upper))
    coefficients = []
    for groups in tagged.values():
        active, zero = groups["active"], groups["zero"]
        if not active or not zero:
            continue
        weight = len(active) * len(zero) / (len(active) + len(zero))
        a = [math.fsum(map(math.log, values)) / len(active) for values in zip(*active)]
        z = [math.fsum(map(math.log, values)) / len(zero) for values in zip(*zero)]
        delta = (a[0] - z[0], a[1] - z[1], a[0] - z[1], a[1] - z[0], a[2] - z[3], a[3] - z[2])
        coefficients.append((weight, delta))
    normalization = math.fsum(weight for weight, _ in coefficients)
    if not normalization:
        raise ValueError("No tag has both exposure categories")
    return [round(100 * math.expm1(math.fsum(weight * values[i] / normalization
                                            for weight, values in coefficients)), 6)
            for i in range(6)]


def main():
    if len(sys.argv) != 4:
        raise SystemExit("usage: python -I check.py clall.txt dives.csv deployments.csv")
    rows = cases(*load_inputs(*sys.argv[1:]))
    complete = [row for row in rows if row[4]]
    result = {
        "enrolled": dict(Counter(row[1] for row in rows)),
        "complete": dict(Counter(row[1] for row in complete)),
        "changed_complete": dict(Counter(row[1] for row in complete if row[2] != row[3])),
        "coverage_widened_by_class": dict(Counter(row[1] for row in rows if not row[-1])),
        "complete_case_percent": contrasts(complete),
        "enrolled_percent": contrasts(rows),
    }
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
