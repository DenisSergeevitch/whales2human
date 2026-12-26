"""Reconstruct and bound the T-2862 catalogue contrast. See plan.md."""
import argparse
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
import hashlib
import json
import math
from pathlib import Path


DAYS = (
    ("2014-04-16", ("sw14_106a", "sw14_106b"), (0, 12897)),
    ("2014-04-24", ("sw14_114a", "sw14_114b"), (0, 4288)),
    ("2014-04-29", ("sw14_119a", "sw14_119b"), (0, 1870)),
    ("2015-03-02", ("sw15_061a", "sw15_061b", "sw15_061c"), (-4986, 0, 3834)),
    ("2015-03-19", ("sw15_078a", "sw15_078b", "sw15_078c"), (0, 1224, 2467)),
    ("2015-03-31", ("sw15_090a", "sw15_090b", "sw15_090c"), (0, 1450, 4789)),
    ("2015-04-01", ("sw15_091a", "sw15_091b"), (0, 2011)),
    ("2015-04-10", ("sw15_100a", "sw15_100b"), (0, 2752)),
)
CLICKS = "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2"
BLOBS = ("eb0b932b0789b93059a1333d1bc01ea326f82810", "ae798904cb481f66eba65af4ebf4f6c482e9cdde")
REPEAT = {"sw15_090b": "sw15_078a", "sw15_091a": "sw14_119b", "sw15_100b": "sw14_114a"}


@dataclass(frozen=True)
class Dive:
    day: str
    tag: str
    departure: float
    exposure: str
    raw: float | None
    deleted: float | None
    gaps: tuple[str, ...]
    clock: str

    @property
    def conditional(self):
        return (600 if self.raw is None else self.raw, 600 if self.deleted is None else self.deleted)

    @property
    def conservative(self):
        return (60, 600) if self.gaps else self.conditional


def read(click_path, dive_path, wear_path):
    with click_path.open("rb") as source:
        if hashlib.file_digest(source, "sha256").hexdigest() != CLICKS:
            raise ValueError("Unexpected clall.txt SHA-256")
    for path, expected in zip((dive_path, wear_path), BLOBS):
        content = path.read_bytes()
        digest = hashlib.sha1(f"blob {len(content)}\0".encode() + content).hexdigest()
        if digest != expected:
            raise ValueError(f"Unexpected Git blob for {path.name}")
    clicks = {tag.encode(): set() for _, tags, _ in DAYS for tag in tags}
    with click_path.open("rb") as source:
        next(source)
        for line in source:
            _, time, tag, _ = line.split()
            key = tag[1:-1]
            if key in clicks:
                clicks[key].add(float(time))
    dives = defaultdict(list)
    with dive_path.open(newline="") as source:
        for row in csv.DictReader(source):
            dives[row["tag"]].append(tuple(float(row[field]) for field in ("start_s", "end_s", "max_depth_m")))
    with wear_path.open(newline="") as source:
        wear = {row["tag"]: (float(row["on_whale_s"]), float(row["off_whale_s"]))
                for row in csv.DictReader(source) if row["tag"].encode() in clicks}
    return {tag.decode(): sorted(times) for tag, times in clicks.items()}, dives, wear


def flags(recipient, companion):
    if min(len(recipient), len(companion)) <= 4:
        return set()
    reference = [right - left for left, right in zip(companion, companion[1:])]
    marks = set()
    for i, first in enumerate(recipient[:-3]):
        lo = bisect_left(companion, first - 15)
        hi = min(bisect_left(companion, first + 15), len(companion) - 3)
        observed = [recipient[k + 1] - recipient[k] for k in range(i, i + 3)]
        for j in range(lo, hi):
            if all(abs(reference[j + k] - observed[k]) < .003 for k in range(3)):
                marks.update(range(i, i + 4))
                break
    return marks


def start(head, departure):
    for left, right in zip(head, head[10:]):
        if right - left <= 30:
            return min(600, max(60, left - departure))
    return None


def category(count):
    if count == 0:
        return "zero"
    return "active" if count >= 20 else "intermediate"


def clock_stability(departure, companions, exposure):
    minima, maxima = [], []
    for clicks, on, off in companions:
        first_valid = departure - off
        last_valid = departure - 60 - on
        if max(first_valid, -5) > min(last_valid, 5):
            continue
        if first_valid > -5 or last_valid < 5:
            return "wear ambiguous"
        enter = sorted(departure - 60 - time for time in clicks)
        exit_at = sorted(departure - time for time in clicks)
        breakpoints = {-5, 5}
        breakpoints.update(shift for shift in enter + exit_at if -5 <= shift <= 5)
        edges = sorted(breakpoints)
        probes = edges + [(lo + hi) / 2 for lo, hi in zip(edges, edges[1:])]
        counts = [bisect_right(enter, shift) - bisect_right(exit_at, shift) for shift in probes]
        minima.append(min(counts))
        maxima.append(max(counts))
    if category(max(minima)) == category(max(maxima)) == exposure:
        return "stable"
    return "cue ambiguous"


def reconstruct(clicks, dives, wear):
    excluded = Counter()
    records = []
    for day, tags, offsets in DAYS:
        clock = dict(zip(tags, offsets))
        for tag in tags:
            others = {}
            for other in tags:
                if other != tag:
                    offset = clock[other] - clock[tag]
                    times = [time + offset for time in clicks[other]]
                    others[other] = (times, wear[other][0] + offset, wear[other][1] + offset)
            for a, b, depth in dives[tag]:
                if depth < 200:
                    excluded["depth < 200 m"] += 1
                    continue
                observed = clicks[tag][bisect_left(clicks[tag], a):bisect_right(clicks[tag], b)]
                if len(observed) < 100:
                    excluded["fewer than 100 raw marks"] += 1
                    continue
                on = [(times, lower, upper) for times, lower, upper in others.values()
                      if lower <= a - 60 and a <= upper]
                if not on:
                    excluded["no companion wear through cue"] += 1
                    continue
                exposure = category(max(bisect_left(times, a) - bisect_left(times, a - 60)
                                        for times, _, _ in on))
                head = observed[:bisect_right(observed, a + 1200)]
                remaining = head
                for times, _, _ in on:
                    window = times[bisect_right(times, a - 30):bisect_left(times, a + 1230)]
                    remove = flags(remaining, window)
                    remaining = [value for i, value in enumerate(remaining) if i not in remove]
                raw, deleted = start(head, a), start(remaining, a)
                gaps = []
                if raw is None:
                    gaps.append("raw start missing")
                if deleted is None:
                    gaps.append("deletion start missing")
                if b < a + 630:
                    gaps.append("dive ends before 630 s")
                if wear[tag][0] > a or wear[tag][1] < a + 630:
                    gaps.append("recipient wear gap")
                if any(upper < a + 630 for _, _, upper in on):
                    gaps.append("companion wear gap")
                records.append(Dive(day, tag, a, exposure, raw, deleted, tuple(gaps),
                                    clock_stability(a, others.values(), exposure)))
    if any(row.conditional[0] > row.conditional[1] for row in records):
        raise ValueError("Deletion produced an earlier start")
    return records, dict(sorted(excluded.items()))


def compare(records, aliases=None, day_contributions=False):
    aliases = aliases or {}
    rows = [row for row in records if row.exposure != "intermediate"]
    groups = defaultdict(list)
    for row in rows:
        groups[aliases.get(row.tag, row.tag)].append(row)
    weights = []
    mixed = 0
    for group in groups.values():
        mean = sum(row.exposure == "active" for row in group) / len(group)
        mixed += 0 < mean < 1
        weights.extend((row, (row.exposure == "active") - mean) for row in group)
    denominator = math.fsum(weight ** 2 for _, weight in weights)
    result = {"rows": len(rows), "tags_or_animals": len(groups), "mixed": mixed,
              "dates": len({row.day for row in rows})}
    if not denominator:
        return result

    def percent(value):
        return round(100 * math.expm1(value), 6)

    def terms(row, weight):
        raw, deleted = row.conditional
        low, high = row.conservative
        ends = (raw, deleted, raw, deleted, low, high) if weight > 0 else (raw, deleted, deleted, raw, high, low)
        return [weight * math.log(value) / denominator for value in ends]

    by_day = defaultdict(list)
    for row, weight in weights:
        by_day[row.day].append(terms(row, weight))
    result["percent"] = [percent(math.fsum(column)) for column in zip(*(item for group in by_day.values() for item in group))]
    if day_contributions:
        result["day_log_contributions"] = {day: [round(math.fsum(column), 9) for column in zip(*items)]
                                           for day, items in sorted(by_day.items())}
    return result


def summary(rows, exclusions):
    def counts(items):
        return dict(sorted(Counter(items).items()))

    complete = [row for row in rows if row.raw is not None and row.deleted is not None]
    stable = [row for row in rows if row.clock == "stable"]
    return {
        "excluded_before_enrollment": exclusions,
        "enrolled": counts(row.exposure for row in rows),
        "complete": counts(row.exposure for row in complete),
        "changed_complete": counts(row.exposure for row in complete if row.raw != row.deleted),
        "coverage_reasons_by_class": counts(f"{row.exposure}: {reason}" for row in rows for reason in row.gaps),
        "coverage_widened_by_class": counts(row.exposure for row in rows if row.gaps),
        "clock_by_class": counts(f"{row.exposure}: {row.clock}" for row in rows),
        "day_enrolled": counts(f"{row.day}: {row.exposure}" for row in rows),
        "percent_order": ["uniform raw", "uniform deletion", "conditional low", "conditional high",
                          "conservative low", "conservative high"],
        "complete_case": compare(complete),
        "enrolled_comparison": compare(rows, day_contributions=True),
        "leave_one_date_out": {day: compare([row for row in rows if row.day != day]) for day, _, _ in DAYS},
        "clock_stable": compare(stable),
        "repeat_tags_pooled": compare(rows, REPEAT),
        "likely_repeat_pooled": compare(rows, REPEAT | {"sw15_061a": "sw14_106b"}),
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("clall", "dives", "deployments"):
        parser.add_argument(name, type=Path)
    parser.add_argument("--cases", type=Path, help="write individual audit rows to a private path")
    args = parser.parse_args()
    rows, exclusions = reconstruct(*read(args.clall, args.dives, args.deployments))
    if args.cases:
        from dataclasses import asdict
        args.cases.write_text(json.dumps([asdict(row) for row in rows], indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary(rows, exclusions), indent=2))
