"""Independently recount the finite cases using rational times and union-find."""
import argparse
from collections import Counter, defaultdict
import csv
from fractions import Fraction
from hashlib import sha256
from itertools import product
import json
from math import prod
from pathlib import Path

SPENT = {
    "2014-04-16", "2014-04-24", "2014-04-29", "2015-03-02", "2015-03-19",
    "2015-03-26", "2015-03-31", "2015-04-01", "2015-04-07", "2015-04-10",
    "2016-04-12", "2016-04-24", "2016-05-12", "2016-05-13",
}


def checked(path, digest):
    if sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f"Invalid digest: {path}")
    with path.open(encoding="utf-8-sig", newline="") as stream:
        yield from csv.DictReader(stream)


class Groups:
    def __init__(self):
        self.parent = {}

    def root(self, item):
        self.parent.setdefault(item, item)
        while self.parent[item] != item:
            self.parent[item] = self.parent[self.parent[item]]
            item = self.parent[item]
        return item

    def join(self, a, b):
        self.parent[self.root(a)] = self.root(b)

    def clusters(self):
        partition = defaultdict(list)
        for item in self.parent:
            partition[self.root(item)].append(item)
        return list(partition.values())


def read_data(retag, date_table):
    dates = {}
    for row in checked(date_table, "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45"):
        day, month, year = row["Date"].strip().replace("/", "-").split("-")
        dates[row["codaNUM2018"]] = f"{int(year):04d}-{int(month):02d}-{int(day):02d}"
    rows = list(checked(retag, "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"))
    metadata, times, counts, dates_by_tag = {}, {}, {}, defaultdict(Counter)
    for row in rows:
        day = dates.get(row["codaNUM2018"])
        if day:
            dates_by_tag[row["Tag"]][day] += 1
    for line, row in enumerate(rows, 2):
        tag, rec, role = row["Tag"], row["REC"], row["Focal"].strip()
        if role not in ("1.0", "0.0"):
            continue
        votes = dates_by_tag[tag]
        leaders = [day for day in votes if votes[day] == max(votes.values())]
        if len(leaders) != 1 or leaders[0] not in SPENT:
            continue
        day, = leaders
        if dates.get(row["codaNUM2018"], day) != day:
            continue
        count = int(row["nClicks"])
        timeline = [Fraction(row["TsTo"])]
        for step in range(1, min(count - 1, 40) + 1):
            try:
                gap = Fraction(row[f"ICI{step}"])
            except ValueError:
                break
            if gap <= 0:
                break
            timeline.append(timeline[-1] + gap)
        if count < 1:
            continue
        metadata[line] = (day, tag, rec, role)
        times[line] = timeline
        counts[line] = count
    return metadata, times, counts


def build(metadata, times):
    windows = defaultdict(list)
    for line, (_, tag, rec, focal) in metadata.items():
        if rec:
            windows[tag, rec].extend((time, line, i, focal)
                                     for i, time in enumerate(times[line]))
    tick_groups, row_groups, targets = Groups(), Groups(), set()
    for marks in windows.values():
        marks.sort()
        for index, (time, line, click, role) in enumerate(marks):
            later = index + 1
            while later < len(marks):
                right_time, right_line, right_click, right_role = marks[later]
                if right_time - time > Fraction(1, 1000):
                    break
                later += 1
                if role == right_role:
                    continue
                tick_groups.join((line, click), (right_line, right_click))
                row_groups.join(line, right_line)
                if min(click, right_click) == 0 and min(len(times[line]), len(times[right_line])) >= 2:
                    targets.add((line, right_line) if role == "1.0" else (right_line, line))
    by_root, pairs_by_root = defaultdict(list), defaultdict(list)
    for group in tick_groups.clusters():
        by_root[row_groups.root(group[0][0])].append(group)
    for pair in sorted(targets):
        pairs_by_root[row_groups.root(pair[0])].append(pair)
    return [(by_root[root], pairs) for root, pairs in pairs_by_root.items()]


def classify(pair, active):
    own, other = (sorted(active[line]) for line in pair)
    if min(len(own), len(other)) < 2:
        return "unsupported"
    delta = own[0] - other[0]
    if delta == 0:
        return "tie"
    if abs(delta) > 1:
        return "outside"
    return "other" if delta > 0 else "wearer"


def duplicate_flags(metadata, times, counts):
    all_by_date = defaultdict(list)
    for line, (day, _, _, _) in metadata.items():
        if len(times[line]) == min(counts[line], 41):
            gaps = [b - a for a, b in zip(times[line], times[line][1:])]
            all_by_date[day].append((line, gaps))
    flags = set()
    for panel in all_by_date.values():
        for i, (a, a_gaps) in enumerate(panel):
            for b, b_gaps in panel[:i]:
                if metadata[a][1] == metadata[b][1] or counts[a] != counts[b]:
                    continue
                if "1.0" in (metadata[a][3], metadata[b][3]) and all(
                    abs(x - y) <= Fraction(1, 500) for x, y in zip(a_gaps, b_gaps)
                ):
                    flags.update((a, b))
    return flags


def summarize(metadata, times, counts, problems, flagged):
    verdicts = {}
    totals = defaultdict(Counter)
    for groups, pairs in problems:
        date, tag, _, _ = metadata[pairs[0][0]]
        affected_rows = {line for group in groups for line, _ in group}
        all_ticks = {(line, i) for line in affected_rows for i in range(len(times[line]))}
        doubled = {mark for group in groups for mark in group}
        untouched = all_ticks - doubled
        baseline = [classify(pair, times) for pair in pairs]

        def tally(active_ticks):
            active = defaultdict(list)
            for line, i in active_ticks:
                active[line].append(times[line][i])
            return tuple(classify(pair, active) for pair in pairs)

        dropped = tally(untouched)
        scenarios = set()
        reason = ""
        for group in groups:
            ticks = sorted(times[line][i] for line, i in group)
            if len({line for line, _ in group}) < len(group) or ticks[-1] - ticks[0] > Fraction(1, 1000):
                reason = "invalid mark group"
                break
        size = prod(len(group) for group in groups)
        if not reason and size > 65536:
            reason = "assignment cap"
        if not reason:
            for keep in product(*groups):
                scenarios.add(tally(untouched.union(keep)))
        variants = [{scenario[i] for scenario in scenarios} for i in range(len(pairs))]
        for i, pair in enumerate(pairs):
            verdicts[pair] = (baseline[i], dropped[i], ",".join(sorted(variants[i])), reason)
        panels = {
            "full": list(range(len(pairs))),
            "complete": [i for i, pair in enumerate(pairs)
                         if all(len(times[line]) == counts[line] for line in pair)],
            "unflagged": [i for i, pair in enumerate(pairs)
                          if not any(line in flagged for line in pair)],
        }
        for view, selected in panels.items():
            if not selected:
                continue
            local = Counter(pairs=len(selected), problems=1)
            if reason:
                local.update({reason: len(selected), "low": -len(selected), "high": len(selected)})
            else:
                bounds = []
                for scenario in scenarios:
                    chosen = Counter(scenario[i] for i in selected)
                    difference = chosen["other"] - chosen["wearer"]
                    bounds.append((difference - chosen["unsupported"],
                                   difference + chosen["unsupported"], difference))
                local.update({"resolved problems": 1, "assignments": size,
                              "low": min(b[0] for b in bounds), "high": max(b[1] for b in bounds),
                              "known low": min(b[2] for b in bounds), "known high": max(b[2] for b in bounds)})
            for i in selected:
                previous, after, possible, _ = verdicts[pairs[i]]
                local[f"listed {previous}"] += 1
                local[f"both {after}"] += 1
                local[f"{previous} -> {possible or 'unresolved'}"] += 1
                if reason or previous not in ("other", "wearer"):
                    continue
                local["stable"] += variants[i] == {previous}
                local["loss"] += bool(variants[i].intersection(("outside", "tie", "unsupported")))
                local["reversal"] += ("wearer" if previous == "other" else "other") in variants[i]
            labels = [f"{view}:all", f"{view}:date:{date}", f"{view}:tag:{tag}"]
            if date != "2015-03-02":
                labels.append(f"{view}:without 2015-03-02")
            for label in labels:
                totals[label].update(local)
    return totals, verdicts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("retag", type=Path)
    parser.add_argument("date_table", type=Path)
    parser.add_argument("--compare", type=Path)
    parser.add_argument("--compare-private-cases", type=Path)
    args = parser.parse_args()
    metadata, times, counts = read_data(args.retag, args.date_table)
    problems = build(metadata, times)
    panels, verdicts = summarize(metadata, times, counts, problems, duplicate_flags(metadata, times, counts))
    if args.compare:
        expected = json.loads(args.compare.read_text(encoding="utf-8-sig"))["panels"]
        expected = {key: Counter(values) for key, values in expected.items()}
        if expected.keys() != panels.keys():
            raise ValueError("Panel keys differ")
        for label in expected:
            if expected[label] != panels[label]:
                difference = Counter(panels[label])
                difference.subtract(expected[label])
                raise ValueError(f"{label} mismatch: {dict(+difference)} / {dict(-difference)}")
        print(f"All {len(panels)} score panels match.")
    if args.compare_private_cases:
        with args.compare_private_cases.open(encoding="utf-8", newline="") as stream:
            reader = csv.reader(stream)
            next(reader)
            expected = {(int(wearer), int(other)): tuple(fields) for wearer, other, *fields in reader}
        if expected != verdicts:
            raise ValueError("Private case classifications differ")
        print(f"All {len(verdicts)} private case classifications match.")
    print(json.dumps(panels["full:all"], indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
