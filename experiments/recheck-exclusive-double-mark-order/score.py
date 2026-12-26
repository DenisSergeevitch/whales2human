"""Reconstruct shared-click assignments and bound arrival order."""
import argparse
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal, InvalidOperation
from hashlib import file_digest
from itertools import product
import json
from math import prod
from pathlib import Path

HASHES = (
    "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
    "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45",
)
DATES = set("""
2014-04-16 2014-04-24 2014-04-29 2015-03-02 2015-03-19 2015-03-26
2015-03-31 2015-04-01 2015-04-07 2015-04-10 2016-04-12 2016-04-24
2016-05-12 2016-05-13
""".split())
WINDOW = Decimal("0.001")
SIGN = {"other": 1, "wearer": -1, "tie": 0, "outside": 0, "unsupported": 0}


@dataclass(frozen=True)
class Row:
    tag: str
    rec: str
    focal: str
    count: int
    clicks: tuple
    date: str | None


def read_rows(path, expected):
    with open(path, "rb") as stream:
        if file_digest(stream, "sha256").hexdigest() != expected:
            raise ValueError(f"Unexpected input digest: {path}")
    with open(path, encoding="utf-8-sig", newline="") as stream:
        yield from csv.DictReader(stream)


def read_calls(retag, date_table):
    dates = {
        row["codaNUM2018"]: datetime.strptime(
            row["Date"].strip().replace("/", "-"), "%d-%m-%Y"
        ).date().isoformat()
        for row in read_rows(date_table, HASHES[1])
    }
    rows, by_tag, excluded = {}, defaultdict(Counter), Counter()
    for line, fields in enumerate(read_rows(retag, HASHES[0]), 2):
        tag = fields["Tag"]
        date = dates.get(fields["codaNUM2018"])
        if date:
            by_tag[tag][date] += 1
        role = fields["Focal"].strip()
        if role not in {"0.0", "1.0"}:
            excluded["unknown role"] += 1
            continue
        try:
            onset = Decimal(fields["TsTo"])
            count = int(fields["nClicks"])
        except (InvalidOperation, ValueError):
            excluded["invalid onset or count"] += 1
            continue
        if not onset.is_finite() or count < 1:
            excluded["invalid onset or count"] += 1
            continue
        clicks = [onset]
        for index in range(1, min(count, 41)):
            try:
                gap = Decimal(fields[f"ICI{index}"])
            except InvalidOperation:
                break
            if not gap.is_finite() or gap <= 0:
                break
            clicks.append(clicks[-1] + gap)
        rows[line] = Row(tag, fields["REC"], role, count, tuple(clicks), date)
    modes = {}
    for tag, frequencies in by_tag.items():
        ranked = frequencies.most_common(2)
        if len(ranked) == 1 or ranked[0][1] > ranked[1][1]:
            modes[tag] = ranked[0][0]
    eligible = {}
    for line, row in rows.items():
        mode = modes.get(row.tag)
        if mode not in DATES or row.date not in {None, mode}:
            excluded["unassigned date"] += 1
        else:
            eligible[line] = row
            if len(row.clicks) < row.count:
                excluded["truncated"] += 1
    return eligible, modes, excluded


def edges(rows):
    by_tag = defaultdict(lambda: ([], []))
    for line, row in rows.items():
        role = int(row.focal == "1.0")
        by_tag[row.tag][role].extend(
            (time, line, index) for index, time in enumerate(row.clicks)
        )
    for other, wearer in by_tag.values():
        wearer.sort()
        times = [mark[0] for mark in wearer]
        for time, line, index in other:
            start = bisect_left(times, time - WINDOW)
            end = bisect_right(times, time + WINDOW)
            for _, w_line, w_index in wearer[start:end]:
                yield (w_line, w_index), (line, index)


def components(graph):
    seen = set()
    for first in sorted(graph):
        if first in seen:
            continue
        group = {first}
        queue = [first]
        while queue:
            for adjacent in graph[queue.pop()] - group:
                group.add(adjacent)
                queue.append(adjacent)
        seen.update(group)
        yield sorted(group)


def add_edge(graph, left, right):
    graph[left].add(right)
    graph[right].add(left)


def make_problems(rows):
    graph, cross_rec, same_pairs, inventory = defaultdict(set), set(), set(), set()
    for wearer, other in edges(rows):
        pair = wearer[0], other[0]
        w_row, o_row = (rows[line] for line in pair)
        target = (wearer[1] == 0 or other[1] == 0) and min(
            len(w_row.clicks), len(o_row.clicks)
        ) >= 2
        same_rec = w_row.rec and w_row.rec == o_row.rec
        if not same_rec:
            if target:
                cross_rec.add(pair)
            continue
        add_edge(graph, wearer, other)
        if target:
            same_pairs.add(pair)
        if wearer[1] == 0 or other[1] == 0:
            inventory.add(pair)

    row_graph = defaultdict(set)
    shared_groups = list(components(graph))
    groups_by_row = defaultdict(list)
    for group in shared_groups:
        first = group[0][0]
        groups_by_row[first].append(group)
        for line, _ in group:
            add_edge(row_graph, first, line)
    for wearer, other in same_pairs:
        add_edge(row_graph, wearer, other)
    pairs_by_wearer = defaultdict(list)
    for pair in sorted(same_pairs):
        pairs_by_wearer[pair[0]].append(pair)
    problems = []
    for cluster in components(row_graph):
        pairs = [pair for line in cluster for pair in pairs_by_wearer[line]]
        if pairs:
            groups = [group for line in cluster for group in groups_by_row[line]]
            problems.append((cluster, groups, pairs))
    return problems, len(cross_rec - same_pairs), len(inventory - same_pairs)


def duplicate_flags(rows, modes):
    panels = defaultdict(list)
    for line, row in rows.items():
        if len(row.clicks) - 1 != min(row.count - 1, 40):
            continue
        gaps = tuple(b - a for a, b in zip(row.clicks, row.clicks[1:]))
        panels[modes[row.tag], row.count, len(gaps)].append((line, row, gaps))
    flagged = set()
    for panel in panels.values():
        for line, row, gaps in panel:
            if row.focal != "1.0":
                continue
            for other_line, other_row, other_gaps in panel:
                if row.tag != other_row.tag and all(
                    abs(a - b) <= Decimal("0.002") for a, b in zip(gaps, other_gaps)
                ):
                    flagged.update((line, other_line))
    return flagged


def order(wearer, other):
    if wearer is None or other is None:
        return "unsupported"
    delta = wearer - other
    if 0 < delta <= 1:
        return "other"
    if -1 <= delta < 0:
        return "wearer"
    return "tie" if delta == 0 else "outside"


def audit(rows, modes, problems, flags):
    output, cases = {}, {}
    for cluster, groups, pairs in problems:
        date = modes[rows[cluster[0]].tag]
        tag = rows[cluster[0]].tag
        shared = {mark for group in groups for mark in group}
        solo = {
            line: [
                time for index, time in enumerate(rows[line].clicks)
                if (line, index) not in shared
            ]
            for line in cluster
        }
        panel = {
            "full": list(range(len(pairs))),
            "complete": [i for i, pair in enumerate(pairs)
                         if all(len(rows[line].clicks) == rows[line].count for line in pair)],
            "unflagged": [i for i, pair in enumerate(pairs)
                          if all(line not in flags for line in pair)],
        }
        listed = [order(rows[w].clicks[0], rows[o].clicks[0]) for w, o in pairs]
        both = [order(*(solo[line][0] if len(solo[line]) >= 2 else None for line in pair))
                for pair in pairs]
        bad_group = False
        for group in groups:
            times = [rows[line].clicks[index] for line, index in group]
            if len({line for line, _ in group}) != len(group) or max(times) - min(times) > WINDOW:
                bad_group = True
        size = prod(map(len, groups))
        reason = "invalid mark group" if bad_group else "assignment cap" if size > 65536 else ""
        possibilities = [set() for _ in pairs]
        extrema = {}
        if not reason:
            for picks in product(*groups):
                count = {line: len(solo[line]) for line in cluster}
                first = {line: solo[line][0] if solo[line] else Decimal("Infinity") for line in cluster}
                for line, index in picks:
                    count[line] += 1
                    first[line] = min(first[line], rows[line].clicks[index])
                types = [order(*(first[line] if count[line] >= 2 else None for line in pair))
                         for pair in pairs]
                for possible, kind in zip(possibilities, types):
                    possible.add(kind)
                for name, indices in panel.items():
                    value = sum(SIGN[types[i]] for i in indices)
                    unsupported = sum(types[i] == "unsupported" for i in indices)
                    lo, hi, observed_lo, observed_hi = extrema.get(
                        name, (value - unsupported, value + unsupported, value, value)
                    )
                    extrema[name] = (
                        min(lo, value - unsupported), max(hi, value + unsupported),
                        min(observed_lo, value), max(observed_hi, value),
                    )
        for i, pair in enumerate(pairs):
            baseline, alternatives = listed[i], possibilities[i]
            cases[pair] = (baseline, both[i], sorted(alternatives), reason)
        for name, indices in panel.items():
            if not indices:
                continue
            for label in (f"{name}:all", f"{name}:date:{date}", f"{name}:tag:{tag}"):
                counts = output.setdefault(label, Counter())
                counts["pairs"] += len(indices)
                counts["problems"] += 1
                counts["resolved problems"] += not reason
                counts["assignments"] += 0 if reason else size
                if reason:
                    counts[reason] += len(indices)
                low, high, known_low, known_high = extrema.get(name, (-len(indices), len(indices), 0, 0))
                counts.update({"low": low, "high": high, "known low": known_low, "known high": known_high})
                for i in indices:
                    baseline, alternatives = listed[i], possibilities[i]
                    counts[f"listed {baseline}"] += 1
                    counts[f"both {both[i]}"] += 1
                    counts[f"{baseline} -> {','.join(sorted(alternatives)) or 'unresolved'}"] += 1
                    if baseline not in {"other", "wearer"} or reason:
                        continue
                    opposite = "wearer" if baseline == "other" else "other"
                    counts["stable"] += alternatives == {baseline}
                    counts["loss"] += bool(alternatives & {"outside", "tie", "unsupported"})
                    counts["reversal"] += opposite in alternatives
    for name in ("full", "complete", "unflagged"):
        kept_dates = [panel for label, panel in output.items()
                      if label.startswith(f"{name}:date:") and not label.endswith("2015-03-02")]
        if kept_dates:
            total = Counter()
            for panel in kept_dates:
                total.update(panel)
            output[f"{name}:without 2015-03-02"] = total
    return output, cases


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("retag")
    parser.add_argument("date_table")
    parser.add_argument("--private-cases", type=Path)
    args = parser.parse_args()
    rows, modes, exclusions = read_calls(args.retag, args.date_table)
    problems, cross, short = make_problems(rows)
    flags = duplicate_flags(rows, modes)
    output, cases = audit(rows, modes, problems, flags)
    result = {"exclusions": exclusions, "cross-REC-only pairs": cross, "short pairs": short,
              "panels": output}
    print(json.dumps(result, indent=2, sort_keys=True))
    if args.private_cases:
        with args.private_cases.open("w", encoding="utf-8", newline="") as stream:
            writer = csv.writer(stream)
            writer.writerow(["wearer_line", "other_line", "listed", "both_deleted", "feasible", "unresolved"])
            for pair, (listed, both, possible, reason) in sorted(cases.items()):
                writer.writerow([*pair, listed, both, ",".join(possible), reason])


if __name__ == "__main__":
    main()
