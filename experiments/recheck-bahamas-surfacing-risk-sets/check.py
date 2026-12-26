"""Independent direct recount using minute maps and ranked donor windows."""
import argparse
import csv
from collections import Counter
from datetime import datetime, timedelta
from hashlib import sha256
import json
from pathlib import Path


def indexed_time(value):
    date = datetime.strptime(value, "%m/%d/%Y %H:%M")
    return date.toordinal() * 1440 + date.hour * 60 + date.minute


def parse(source, tags):
    data = {tag: {"Dive": set(), "Message": set()} for tag in tags}
    if sha256(source.read_bytes()).hexdigest() != "f91db731fad20c6118d8bfb57067253fad2b2dc7a5182c54ecbc4c087cfc0ef5":
        raise ValueError("Unexpected source bytes")
    with source.open(encoding="utf-8-sig", newline="") as handle:
        rows = csv.reader(handle)
        header = next(rows)
        columns = [header.index(column) for column in ("Ptt", "What", "Start", "End", "DepthMin")]
        for row in rows:
            tag, kind, start, end, depth = (row[column] for column in columns)
            if tag in data and kind in data[tag]:
                value = None if kind == "Message" or depth in ("", "NA") else float(depth)
                data[tag][kind].add((indexed_time(start), indexed_time(end), value))
    return data


def minute_maps(records, low, stop, shift, bridge):
    # Store the coverage block ID, since adjacent minute marks do not prove continuous coverage.
    coverage = {}
    last_end = low - bridge - 1
    interval = 0
    for start, end, _ in sorted(records["Message"]):
        start, end = max(low, start + shift), min(stop - 1, end + shift)
        if start > end:
            continue
        if start > last_end + bridge:
            interval += 1
            first = start
        else:
            first = min(start, last_end + 1)
        coverage.update(dict.fromkeys(range(first, end + 1), interval))
        last_end = max(last_end, end)
    dives = {(start + shift, end + shift, depth) for start, end, depth in records["Dive"]
             if low <= start + shift < stop}
    active = {}
    for dive in dives:
        for tick in range(dive[0], min(stop, dive[1])):
            active.setdefault(tick, []).append(dive)
    history = {}
    covered = [row for row in dives if coverage.get(row[0]) is not None
               and coverage.get(row[0]) == coverage.get(row[1])]
    for dive in dives:
        earlier = [(end, start) for start, end, _ in covered if end < dive[0]]
        if earlier:
            end, start = max(earlier)
            history[dive] = end - start
    single = {tick: value[0] for tick, value in active.items()
              if len(value) == 1 and value[0][0] < tick and coverage.get(tick) is not None
              and coverage.get(tick) == coverage.get(value[0][0])}
    return dives, coverage, single, history, active


def pair_histories(left, right, history):
    x, y = history.get(left), history.get(right)
    if x is None or y is None:
        return 0 if x == y else None
    return abs(x - y)


def end_label(row, issue, records, coverage):
    end = min(row[1], issue + 5)
    if any(issue < dive[0] <= end for dive in records) or coverage.get(end) is None:
        return None
    if coverage[issue] != coverage[end]:
        return None
    if end == row[1] and sum(other[1] == end for other in records) > 1:
        return None
    return int(row[1] == end)


def recount(a, b, low, stop, offset):
    ad, ac, aa, ah, _ = a
    bd, bc, ba, bh, active = b
    cases = 0
    failures = Counter()
    selected = []
    for exposure in ad:
        start, end, depth = exposure
        if not low <= end < stop or depth is None or depth < 200:
            continue
        cases += 1
        t = end + offset
        if not low <= t < stop:
            failures["issue_outside_band"] += 1
            continue
        if offset < 0:
            if aa.get(t) != exposure:
                failures["a_not_ongoing_on_cue_dive"] += 1
                continue
        else:
            if ac.get(start) is None or ac.get(start) != ac.get(t):
                failures["a_issue_coverage"] += 1
                continue
            if (sum(row[1] == end for row in ad) > 1
                    or any(row != exposure and row[0] < end < row[1] for row in ad)):
                failures["a_conflicting_cue"] += 1
                continue
        if t not in ba:
            at_issue = active.get(t, [])
            if t not in bc:
                reason = "b_issue_coverage"
            elif not at_issue:
                reason = "b_no_ongoing_dive"
            elif len(at_issue) > 1:
                reason = "b_conflicting_dives"
            elif at_issue[0][0] == t:
                reason = "b_start_at_issue"
            else:
                reason = "b_dive_start_coverage"
            failures[reason] += 1
            continue
        recipient = ba[t]
        candidates = []
        for c, live_a in aa.items():
            live_b = ba.get(c)
            if live_a == exposure or c - live_a[0] != t - start:
                continue
            if t // 1440 != c // 1440 or abs(t - c) > 360 or live_b in (None, recipient):
                continue
            ds = abs((t - recipient[0]) - (c - live_b[0]))
            da, db = pair_histories(exposure, live_a, ah), pair_histories(recipient, live_b, bh)
            if ds <= 5 and da is not None and db is not None and max(da, db) <= 10:
                candidates.append(((ds, da + db, abs(t - c), c, live_a[0]), live_a, live_b))
        if candidates:
            rank, donor, control = min(candidates, key=lambda value: value[0])
            c = rank[3]
            selected.append((end, t, c, donor[0], recipient[0], control[0],
                             end_label(recipient, t, bd, bc), end_label(control, c, bd, bc)))
        else:
            failures["unmatched"] += 1
    return cases, selected, failures


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("input", type=Path)
    cli.add_argument("--against", type=Path, help="optional private cases produced by score.py")
    args = cli.parse_args()
    groups = (
        ("2012", ("111665", "111666"), "04/28/2012", 5),
        ("2013", ("111671", "111673"), "06/03/2013", 3),
    )
    records = parse(args.input, {tag for _, tags, _, _ in groups for tag in tags})
    archived = json.loads(args.against.read_text(encoding="utf-8")) if args.against else None
    fields = ("cue", "issue", "control", "control_start", "case_b_start", "control_b_start", "case", "match")
    checks = 0
    for setting, shift, gap in (("strict", 0, 0), ("bridge", 0, 2), ("minus_1", -1, 0), ("plus_1", 1, 0)):
        for year, tags, day, duration in groups:
            base = datetime.strptime(day, "%m/%d/%Y")
            low, stop = base.toordinal() * 1440, (base + timedelta(days=duration)).toordinal() * 1440
            a, b = (minute_maps(records[tag], low, stop, index * shift, gap)
                    for index, tag in enumerate(tags))
            for tag, track in zip(tags, (a, b)):
                cover = track[1]
                minutes = len(cover) - len(set(cover.values()))
                print(f"{setting:7s} {year} {tag} Message coverage {minutes}/{stop - low} min "
                      f"({minutes / (stop - low):.1%})")
            for arm, offset in (("post", 2), ("lead", -7)):
                total = 0
                endings = []
                excluded = Counter()
                for tag, case_a, case_b in ((tags[0], a, b), (tags[1], b, a)):
                    candidates, rows, failures = recount(case_a, case_b, low, stop, offset)
                    excluded.update(failures)
                    total += candidates
                    endings.extend(row[-2:] for row in rows)
                    if archived is not None:
                        primary = [row for row in archived if row["setting"] == setting and row["group"] == year
                                   and row["arm"] == arm and row["from"] == tag]
                        scored = [tuple(row[key] for key in fields) for row in primary if "case" in row]
                        scorer_failures = Counter(row["failure"] for row in primary if "failure" in row)
                        if (candidates != len(primary) or Counter(rows) != Counter(scored)
                                or failures != scorer_failures):
                            raise AssertionError(f"Disagreement for {setting} {year} {arm} {tag}")
                        checks += 1
                counts = [endings.count(pair) for pair in ((0, 0), (0, 1), (1, 0), (1, 1))]
                print(f"{setting:7s} {year} {arm:4s} {len(endings):2d}/{total} matched; cells {counts}; "
                      f"missing {len(endings) - sum(counts)}; exclusions {dict(sorted(excluded.items()))}")
    if archived is not None:
        print(f"Matched IDs, endpoint labels and exclusion counts agree in all {checks} directional comparisons.")


if __name__ == "__main__":
    main()
