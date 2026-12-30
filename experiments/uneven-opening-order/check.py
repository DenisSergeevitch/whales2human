"""Independently reconstruct S01 comparisons and check the fixed forecasts."""
import csv
import hashlib
import io
import runpy
import sys
from bisect import bisect_right
from collections import Counter, defaultdict
from fractions import Fraction as Q
from pathlib import Path
from statistics import mean

DIRECTORY = Path(__file__).resolve().parent
SHA = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
PAIR_SHA = "61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b"
VIEWS = ("sw106a", "sw114b", "sw119a", "sw061b", "sw078a", "sw085a", "sw090a")
DAYS = ("2014-04-16", "2014-04-24", "2014-04-29", "2015-03-02",
        "2015-03-19", "2015-03-26", "2015-03-31")
TAGS = dict(zip(VIEWS, DAYS))


def read_rows(path, expected, ledger=False):
    content = path.read_bytes()
    if ledger:
        content = content.replace(b"\r\n", b"\n")
    assert hashlib.sha256(content).hexdigest() == expected
    return list(csv.DictReader(io.StringIO(content.decode("utf-8-sig"))))


def reference(source):
    rows = read_rows(source, SHA)
    pairs = read_rows(DIRECTORY.parents[1] / "tools/coda-pairs.csv", PAIR_SHA, ledger=True)
    traces = defaultdict(list)
    for number, row in enumerate(rows, start=2):
        if row["REC"][:6] in TAGS:
            traces[row["REC"]].append((Q(row["TsTo"]), number))
    contested = set()
    role = {line: int(row["Whale"]) if row["Whale"].isdigit() else 0
            for line, row in enumerate(rows, start=2)}
    for edge in pairs:
        if edge["table"] != "dialogues":
            continue
        nodes = [int(edge[key]) for key in ("line", "other_line")]
        if [role[line] for line in nodes] == [1, 1]:
            contested.update(nodes)

    gaps = {}
    for timeline in traces.values():
        for _, line in timeline:
            row = rows[line - 2]
            if int(row["nClicks"]) >= 3:
                try:
                    first, second = Q(row["ICI1"]), Q(row["ICI2"])
                except (ValueError, ZeroDivisionError):
                    continue
                if first > 0 and second > 0:
                    gaps[line] = first, second

    issued, results = set(), {}
    for rec, timeline in traces.items():
        timeline.sort()
        date = TAGS[rec[:6]]
        times, lines = zip(*timeline)
        counts = Counter(times)
        by_role = defaultdict(list)
        for time, line in timeline:
            by_role[role[line]].append((time, line))
        for index, (ta, a) in enumerate(timeline[2:], start=2):
            (tx, x), (ty, y) = timeline[index - 2:index]
            if role[x] != role[y] or role[x] == role[a] or 0 in (role[x], role[a]):
                continue
            if not (0 < ty - tx <= 10 and 0 < ta - ty <= 10):
                continue
            if any(counts[t] != 1 for t in (tx, ty, ta)) or not {x, y, a} <= gaps.keys():
                continue
            cutoff = ta + sum(gaps[a])
            if tx + sum(gaps[x]) >= ty or ty + sum(gaps[y]) >= ta:
                continue
            if bisect_right(times, cutoff) != index + 1:
                continue
            issued.add((rec, x, y, a))
            next_candidates = by_role[role[y]]
            next_i = bisect_right(next_candidates, (cutoff, len(rows) + 2))
            if next_i == len(next_candidates):
                continue
            tz, z = next_candidates[next_i]
            if tz - cutoff > 5 or counts[tz] != 1 or z not in gaps:
                continue
            locators = (x, y, a, z)
            calibration = [Q(2) * gaps[line][1] / sum(gaps[line]) - 1 for line in locators]
            sx, sy, sa, sz = calibration
            own_total = sx + sy
            own_amplitude = -abs(sa) if own_total < 0 else abs(sa) if own_total > 0 else 0
            estimates = (own_total / 2, (3 * sx + 5 * sy) / 8, (3 * own_total + 2 * sa) / 8,
                         (3 * own_total - 2 * sa) / 8, (3 * own_total + 2 * own_amplitude) / 8)
            eligible = (not {52, 129}.intersection(locators)
                        and (rec not in ("sw061b002", "sw061b003", "sw061b004") or role[y] == 1))
            strict = (not contested.intersection(locators) and tz - cutoff > Q(1, 50)
                      and all(min(gaps[line]) >= Q(3, 200) for line in locators))
            results[(rec, *locators)] = (date, eligible, strict, own_total * sa < 0,
                                         tuple(abs(sz - value) for value in estimates))
    return issued, results


def cutoff_guard(module):
    mark = module["Mark"]
    gather = module["collect"]
    x = mark(Q(0), 2, 1, (Q(1, 10), Q(2, 10)))
    y = mark(Q(1), 3, 1, (Q(2, 10), Q(1, 10)))
    a = mark(Q(2), 4, 2, (Q(1, 10), Q(2, 10)))
    b = mark(Q(3), 5, 1, (Q(1, 10), Q(2, 10)))
    tied = mark(Q(23, 10), 6, 3, (Q(1, 10), Q(2, 10)))
    after = mark(Q(24, 10), 7, 3, ())
    rec = "sw106a_example"
    assert len(gather({rec: [x, y, a, b]})[1]) == 1
    assert len(gather({rec: [x, y, a, tied, b]})[1]) == 0
    assert gather({rec: [x, y, a, b]})[1] == gather({rec: [x, y, a, after, b]})[1]


def verify(source):
    module = runpy.run_path(str(DIRECTORY / "score.py"))
    cutoff_guard(module)
    issued, results = reference(source)
    traces, credits = module["read_input"](source)
    cases, decisions, _ = module["collect"](traces)
    assert issued == {(decision.rec, *decision.lines) for decision in decisions}
    assert results == {(case.rec, *case.lines): (
        case.date, module["primary"](case), module["guarded"](case, credits),
        module["conflict"](case), module["losses"](case)) for case in cases}
    print("Independent exact agreement on", len(issued), "decisions and", len(cases), "returns")
    print("Synthetic cutoff checks passed")

    for name, sample in (
        ("primary", [row for row in results.values() if row[1]]),
        ("conflict", [row for row in results.values() if row[1] and row[3]]),
        ("guard", [row for row in results.values() if row[1] and row[2]]),
        ("guard conflict", [row for row in results.values() if row[1] and row[2] and row[3]]),
    ):
        per_day = defaultdict(list)
        for date, _, _, _, outcomes in sample:
            per_day[date].append(outcomes[4] - outcomes[2])
        if per_day:
            gain = mean(mean(diffs) for diffs in per_day.values())
            print(name, len(sample), "returns on", len(per_day), "dates;",
                  f"order-control minus actual MAE {float(gain):+.8f}")
        else:
            print(name, "no returns")


if __name__ == "__main__":
    verify(Path(sys.argv[1]))
