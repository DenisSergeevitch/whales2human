"""Independent stream recount of opportunity keys and onset-rate bounds."""
import argparse
from array import array
from bisect import bisect_right
from collections import Counter, defaultdict
import hashlib
from math import isfinite, sqrt
from statistics import mean
from pathlib import Path


SHA256 = "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2"


def click_times(path):
    skips = set(Path(__file__).with_name("exposed.txt").read_text(encoding="utf-8").split())
    data = defaultdict(lambda: array("d"))
    sha = hashlib.sha256()
    with path.open("rb") as source:
        header = source.readline()
        if header.split() != [b'"sss"', b'"tag"', b'"z"']:
            raise ValueError("Unexpected S429C header")
        sha.update(header)
        for row in source:
            sha.update(row)
            # The export has an implicit row-name column omitted from its header.
            _, time, tag, depth = row.strip(b"\r\n").rsplit(b" ", 3)
            if time in (b"NA", b"NaN") or depth.strip() in (b"NA", b"NaN"):
                continue
            tag = tag.decode("ascii").strip('"')
            time, depth = float(time), float(depth)
            if tag not in skips and isfinite(time) and isfinite(depth):
                data[tag].append(time)
    if sha.hexdigest() != SHA256:
        raise ValueError("Unexpected S429C digest")
    return data


def chunks(marks, count):
    if not count:
        return
    start = marks[0]
    previous = start
    segment = 1
    for i in range(1, count):
        current = marks[i]
        if current - previous >= 480:
            yield start, previous, segment
            start = current
            segment = 0
        segment += 1
        previous = current
    yield start, previous, segment


def walk(marks, edge, first):
    """Walk forward in absolute time and classify candidates begun by each deadline."""
    count = bisect_right(marks, edge)
    if not count:
        return {}
    segments = list(chunks(marks, count))
    hunts = [(start, end) for start, end, size in segments if size >= 302]
    last_start, last_end, last_size = segments[-1]
    unresolved = last_size < 302 and edge - last_end < 480
    records = {}
    for index, (_, anchor) in enumerate(hunts):
        later_confirmed = index + 1 < len(hunts)
        next_hunt = hunts[index + 1][0] if later_confirmed else float("inf")
        minute = first
        cursor = bisect_right(marks, anchor, hi=count)
        while (now := anchor + minute * 60) <= edge and now < next_hunt:
            while cursor < count and marks[cursor] <= now:
                cursor += 1
            if now - marks[cursor - 1] >= 480:
                horizon = now + 300
                if now < next_hunt <= horizon:
                    outcome = 1
                elif horizon > edge or unresolved and now < last_start <= horizon:
                    outcome = None
                else:
                    outcome = 0
                records[anchor, minute] = outcome, later_confirmed
            minute += 1
    return records


def cut_interval(date_panels):
    # Two-sided 95% Student-t critical values for the observed group counts.
    critical = {28: 2.048407142, 37: 2.026192463, 47: 2.011740514}
    dates = set().union(*(set(panel) for panel in date_panels))

    def contrast(panel, omitted=None):
        kept = [row for date, row in panel.items() if date != omitted]
        ref_yes, ref_n, complete_yes, complete_n = map(sum, zip(*kept))
        return complete_yes / complete_n - ref_yes / ref_n

    point = mean(contrast(panel) for panel in date_panels)
    omissions = [mean(contrast(panel, date) for panel in date_panels) for date in sorted(dates)]
    center = mean(omissions)
    n = len(dates)
    half = critical[n - 1] * sqrt((n - 1) / n * sum((v - center) ** 2 for v in omissions))
    return point, point - half, point + half


def check(path, all_unexposed):
    cohort = 0
    score_counts = Counter()
    cut_counts = defaultdict(Counter)
    added_counts = Counter()
    added_rests = set()
    terminal_rests = set()
    cut_dates = defaultdict(lambda: defaultdict(lambda: [0, 0, 0, 0]))
    for tag, marks_array in click_times(path).items():
        marks = sorted(set(marks_array))
        original = walk(marks, marks[-1], 8)
        original_tag = any(complete for _, complete in original.values())
        if not original_tag and not all_unexposed:
            continue
        cohort += 1
        late = {key: item for key, item in original.items() if key[1] >= 25}
        score_counts.update((complete, label) for label, complete in late.values())
        terminal_rests.update((tag, anchor) for (anchor, _), (_, complete) in late.items() if not complete)
        if not original_tag:
            added_counts.update(label for label, _ in late.values())
            added_rests.update((tag, anchor) for anchor, _ in late)
        for cut_percent in (50, 65, 80):
            edge = marks[0] + (cut_percent / 100) * (marks[-1] - marks[0])
            prefix = walk(marks, edge, 25)
            counts = cut_counts[cut_percent]
            for key, (label, complete) in prefix.items():
                if key not in late:
                    counts["unmatched"] += 1
                    continue
                reference, _ = late[key]
                if reference is None:
                    counts["reference unknown"] += 1
                    continue
                if label is not None and label != reference:
                    raise ValueError(f"Inconsistent prefix label at cut {cut_percent}")
                if complete and label is None:
                    raise ValueError(f"Incomplete label in complete rest at cut {cut_percent}")
                counts[complete, reference] += 1
                counts[label] += 1
                date = cut_dates[cut_percent][tag[:8]]
                date[0] += reference
                date[1] += 1
                date[2] += reference * complete
                date[3] += complete

    complete_positive = score_counts[True, 1]
    complete_n = complete_positive + score_counts[True, 0]
    total = sum(score_counts.values())
    positives = complete_positive + score_counts[False, 1]
    unknown = score_counts[False, None] + score_counts[True, None]
    rate = complete_positive / complete_n
    low, high = positives / total, (positives + unknown) / total
    observed = (cohort, complete_positive, complete_n, positives, total, unknown)
    expected = (104, 445, 5914, 445, 6298, 10)
    if all_unexposed:
        expected = (118, 445, 5914, 445, 6527, 15)
        if added_counts != {0: 224, None: 5} or len(added_rests) != 1:
            raise ValueError("Unexpected outcome counts among tags excluded by the frozen cohort")
        if len(terminal_rests) != 3 or score_counts[False, 0] != 598 or score_counts[False, 1]:
            raise ValueError("Unexpected total terminal interval or label counts")
        print("Post hoc cohort adds 229 minutes in one rest: 224 negatives, 5 unknown")
    if observed != expected:
        raise ValueError(f"Independent observed counts {observed} differ from score.py {expected}")
    print(f"{cohort} tags, complete {complete_positive}/{complete_n} = {rate:.6f}")
    print(f"Edge-aware [{positives},{positives + unknown}]/{total} = [{low:.6f},{high:.6f}]")
    print(f"Actual inflation [{rate - high:.6f},{rate - low:.6f}]")

    expected_cuts = {
        50: (152, 1189, 157, 2169, 152, 1947, 70),
        65: (242, 2583, 247, 3477, 242, 3163, 72),
        80: (316, 3346, 335, 5028, 316, 4612, 100),
    }
    if all_unexposed:
        expected_cuts = {
            50: (152, 1189, 157, 2260, 152, 2033, 75),
            65: (242, 2583, 247, 3605, 242, 3286, 77),
            80: (316, 3346, 335, 5202, 316, 4781, 105),
        }
    differences = []
    for percent, expected in expected_cuts.items():
        counts = cut_counts[percent]
        selected_positive = counts[True, 1]
        selected_n = selected_positive + counts[True, 0]
        full_positive = selected_positive + counts[False, 1]
        full_n = full_positive + counts[True, 0] + counts[False, 0]
        actual = (selected_positive, selected_n, full_positive, full_n, counts[1], counts[0], counts[None])
        if actual != expected or counts["unmatched"] or counts["reference unknown"]:
            raise ValueError(f"Cut {percent} independent counts {actual}, expected {expected}")
        difference = selected_positive / selected_n - full_positive / full_n
        differences.append(difference)
        print(f"Cut {percent}% {selected_positive}/{selected_n} vs {full_positive}/{full_n}"
              f" = {difference:+.6f}; unknown {counts[None]}")
    print(f"Mean cut difference {sum(differences) / len(differences):+.6f}")
    if all_unexposed:
        checks = [
            ([cut_dates[50]], ("+0.058369", "+0.016020", "+0.100719")),
            ([cut_dates[65]], ("+0.025174", "+0.002686", "+0.047662")),
            ([cut_dates[80]], ("+0.030043", "+0.008234", "+0.051852")),
            (list(cut_dates.values()), ("+0.037862", "+0.017495", "+0.058229")),
        ]
        for (panels, expected), title in zip(checks, ("50%", "65%", "80%", "pooled")):
            actual = tuple(f"{value:+.6f}" for value in cut_interval(panels))
            if actual != expected:
                raise ValueError(f"{title} independent interval {actual}, expected {expected}")
            print(f"{title} independent cut estimate and interval", *actual)
    print("Independent counts and rate bounds agree")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("--all-unexposed", action="store_true", help="post hoc 118-tag cohort")
    args = parser.parse_args()
    check(args.source, args.all_unexposed)
