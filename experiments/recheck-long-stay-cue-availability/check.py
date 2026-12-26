"""Independent interval-sweep recount of the T-2911 nominal comparison."""

import argparse
from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import file_digest
from itertools import groupby, pairwise, permutations
import json
from pathlib import Path


CHECKSUM = "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2"
CLOCKS = """
sw14_106 a0 b12898
sw14_114 a0 b4286
sw14_119 a0 b1870
sw15_061 b0 c3834
sw15_078 a0 b1224 c2467
sw15_090 a0 b1450
sw15_091 a0 b2011
sw15_100 a0 b2751
sw18_140 a0 b2093
sw21_215 a0 b13570
pm10_222 a0 b960
pm10_228 a0 b6600
sw02_254 a40164 b37731 c38055
"""


def parse_clicks(path):
    origins = {}
    for date, *tokens in map(str.split, CLOCKS.strip().splitlines()):
        origins.update({date + tag[0]: int(tag[1:]) for tag in tokens})
    clicks = {tag: [] for tag in origins}
    with path.open("rb") as source:
        if file_digest(source, "sha256").hexdigest() != CHECKSUM:
            raise ValueError("Input checksum mismatch")
    keys = {('"' + name + '"').encode("ascii"): name for name in clicks}
    with path.open("rb") as source:
        next(source)
        for row in source:
            columns = row.split()
            tag = keys.get(columns[2])
            if tag is None or b"NA" in columns:
                continue
            t = Fraction(columns[1].decode("ascii"))
            if tag != "sw15_078c" or t < 16316:
                clicks[tag].append(t)

    def segmented(stamps, shift):
        ordered = sorted(set(stamps))
        cuts = [0] + [i for i, (a, b) in enumerate(pairwise(ordered), 1) if b - a >= 480]
        return [tuple(t + shift for t in ordered[first:last])
                for first, last in pairwise(cuts + [len(ordered)]) if first < last]

    return {tag: segmented(stamps, origins[tag]) for tag, stamps in clicks.items()}, origins


def count_grid(end, boundary, intervals):
    """Union of grid indices with t in (open_left, closed_right]."""
    maximum = int((end - boundary) // 15)
    hits = set()
    for left, right in intervals:
        # A zero-span interval is empty, and a negative-span interval cannot accrue hits.
        if left >= right:
            continue
        lower = max(0, -((right - end) // 15))
        upper = min(maximum, (end - left) // 15)
        if end - 15 * upper == left:
            upper -= 1
        hits.update(range(lower, upper + 1))
    return hits, maximum + 1


def summarize(rows):
    hits = [sum(0 in grids[i] for grids, _ in rows) for i in range(3)]
    expected = [sum(Fraction(len(grids[i]), n) for grids, n in rows) for i in range(3)]
    return dict(rows=len(rows), landmarks=sum(n for _, n in rows), hits=hits,
                expected=[round(float(x), 9) for x in expected])


def reconstruct(runs, origins):
    sightings = defaultdict(dict)
    by_date = defaultdict(list)
    lost = 0
    losses = set()
    for date, animals in groupby(sorted(runs), lambda tag: tag[:-1]):
        for tag in animals:
            usable = [run for run in runs[tag] if len(run) > 301 and
                      (date != "sw02_254" or run[0] >= 55200)]
            if usable:
                sightings[date][tag] = usable
    for date, animals in sightings.items():
        for focal, other in permutations(animals, 2):
            own, companion = animals[focal], animals[other]
            support_start, support_end = companion[0][0], companion[-1][-1]
            if companion[0][0] - origins[other] < 480:
                companion = companion[1:]
            retrospective = [(r[0], r[0] + 600) for r in companion]
            prefix = [(r[301], r[0] + 600) for r in companion]
            shifted = [(r[301], r[301] + 600) for r in companion]
            for last, upcoming in pairwise(own):
                end = upcoming[0]
                start = max(last[-1] + 1200, support_start)
                if end < start or end > support_end:
                    continue
                grids = []
                for intervals in (retrospective, prefix, shifted):
                    exposed, grid_size = count_grid(end, start, intervals)
                    grids.append(exposed)
                if not grids[1] <= grids[0]:
                    raise ValueError("A prefix hit occurs without a retrospective hit")
                lost += len(grids[0] - grids[1])
                if 0 in grids[0] - grids[1]:
                    lead = end - min(r[301] for r in companion if r[0] < end <= r[0] + 600)
                    losses.add((focal, other, end, lead))
                by_date[date].append((grids, grid_size))
    return {
        "nominal": summarize([row for rows in by_date.values() for row in rows]),
        "by_date": {date: summarize(rows) for date, rows in sorted(by_date.items())},
        "prefix_landmark_losses": lost,
    }, losses


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("click_table", type=Path)
    parser.add_argument("--against", type=Path, help="Optional scorer JSON for nominal aggregate comparison")
    parser.add_argument("--private-cases", type=Path, help="Optional scorer case file for exact hit-loss comparison")
    args = parser.parse_args()
    checked, losses = reconstruct(*parse_clicks(args.click_table))
    nominal = checked["nominal"]
    if (nominal["rows"], nominal["hits"][0], round(nominal["expected"][0], 1)) != (69, 16, 10.0):
        raise ValueError(f"Independent replay did not reproduce the published comparator: {nominal}")
    if args.against:
        scored = json.loads(args.against.read_text(encoding="utf-8-sig"))
        if any(scored["nominal"][key] != value for key, value in nominal.items()):
            raise ValueError("Nominal totals disagree")
        if scored["prefix_landmark_losses"] != checked["prefix_landmark_losses"]:
            raise ValueError("Landmark losses disagree")
        if checked["by_date"].keys() != scored["by_date"].keys():
            raise ValueError("Date membership disagrees")
        for date, values in checked["by_date"].items():
            if any(scored["by_date"][date][key] != value for key, value in values.items()):
                raise ValueError(f"Date totals disagree on {date}")
    if args.private_cases:
        cases = json.loads(args.private_cases.read_text(encoding="utf-8"))
        observed = {(case["focal"], case["companion"], Fraction(case["end"]), Fraction(case["lead"]))
                    for case in cases}
        if observed != losses or len(cases) != len(losses):
            raise ValueError("Endpoint losses disagree")
    print(json.dumps(checked, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
