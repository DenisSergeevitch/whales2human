"""Independently verify the paired spacing audit using exact rational times."""
from collections import Counter, defaultdict
import csv
from dataclasses import replace
from fractions import Fraction as F
import itertools
from pathlib import Path
import runpy
import sys


ROOT = Path(__file__).resolve().parent


def read_input(path, pairs):
    tags = {tag: {} for _, left, right, _ in pairs for tag in (left, right)}
    with path.open(encoding="utf-8-sig", newline="") as handle:
        for index, row in enumerate(csv.DictReader(handle), 2):
            if row["Tag"] not in tags:
                continue
            starts = F(row["TsTo"])
            count = int(row["nClicks"])
            rhythm = tuple(F(row[f"ICI{i}"]) for i in range(1, count)) if 3 <= count <= 41 else ()
            end = starts + sum(rhythm) if rhythm and min(rhythm) > 0 else None
            wearer = (row["Focal"], row["Whale"]) == ("1.0", "1")
            outside = row["Focal"] == "0.0" and row["Whale"] not in {"", "1"}
            tags[row["Tag"]][index] = (starts, end, rhythm, wearer, outside)
    return tags


def index_matches(left, right, offset):
    timing = {}
    self_coda = set()
    by_count = defaultdict(list)
    for j, (_, end, intervals, _, _) in right.items():
        if end is not None:
            by_count[len(intervals)].append(j)
    for i, (start, end, intervals, wearer, _) in left.items():
        if end is None:
            continue
        for j in by_count[len(intervals)]:
            other = right[j]
            discrepancy = max(abs(a - b) for a, b in zip(intervals, other[2]))
            if discrepancy > F(".002000000001"):
                continue
            if wearer and other[3]:
                self_coda.add((i, j))
            delta = max(abs(other[0] - start - offset), abs(other[1] - end - offset))
            if delta <= F(1, 2):
                timing[i, j] = delta
    return timing, self_coda


def reconstruct(left, right, timing, self_coda, limit):
    neighbors = defaultdict(set)
    for (i, j), delta in timing.items():
        if i in left and j in right and delta <= limit:
            neighbors[i].add(j)
            neighbors[j].add(i)
    taken = set(itertools.chain.from_iterable(
        (i, j) for i, j in self_coda if i in left and j in right
    ))
    states = {}
    for wearers, receivers in ((left, right), (right, left)):
        if not any(row[3] for row in wearers.values()) or not any(
            row[3] for row in receivers.values()
        ):
            continue
        preceding = ()
        last_position = 0
        for b in sorted(receivers, key=lambda line: (receivers[line][0], line)):
            if not receivers[b][4] or len(receivers[b][2]) != 4 or len(neighbors[b]) != 1:
                continue
            a, = neighbors[b]
            if not wearers[a][3] or len(neighbors[a]) != 1 or taken.intersection((a, b)):
                continue
            position, label = 1, "initial"
            if preceding:
                old_a, old_b = preceding
                start_a, start_b = wearers[a][0], receivers[b][0]
                interval_a = start_a - wearers[old_a][0]
                interval_b = start_b - receivers[old_b][0]
                if (0 < interval_a <= 10 and 0 < interval_b <= 10
                        and wearers[old_a][1] <= start_a and receivers[old_b][1] <= start_b):
                    position = last_position + 1
                    label = "longer" if interval_a > 5 or interval_b > 5 else "short"
            states[b] = a, preceding, position, label
            preceding, last_position = (a, b), position
    return states


def select(rows, cutoff, start_credit):
    visible = {}
    for line, row in rows.items():
        start, end, _, wearer, _ = row
        if (end is not None and end <= cutoff) or (
            end is None and start_credit and wearer and start <= cutoff
        ):
            visible[line] = row
    return visible


def check_case(left, right, offset, tag, primary_rows, limit, start_credit):
    timing, self_coda = index_matches(left, right, offset)
    full = reconstruct(left, right, timing, self_coda, limit)
    labels = defaultdict(set)
    for line, state in full.items():
        labels[line in left, state[2]].add(state[3])
    count = Counter()
    for row in primary_rows:
        line = row["line"]
        decision = F(((tag[line][1] + 1) * 10).__floor__(), 10)
        receiver_left = line in left
        a_rows = right if receiver_left else left
        a_clock = decision + (offset if receiver_left else -offset)
        lo, hi = a_clock - F(1, 2), a_clock + F(1, 2)
        times = {lo, a_clock, hi}
        for start, end, _, wearer, _ in a_rows.values():
            when = end if end is not None else start if start_credit and wearer else None
            if when is not None and lo <= when <= hi:
                times.add(when)
        independent = {}
        for cutoff in times:
            x = select(left, decision if receiver_left else cutoff, start_credit)
            y = select(right, cutoff if receiver_left else decision, start_credit)
            independent[cutoff] = reconstruct(x, y, timing, self_coda, limit).get(line)
        actual = {F(cutoff): state for cutoff, state in row["states"].items()}
        reference = full.get(line)
        in_mixed = (reference is not None and
                    labels[receiver_left, reference[2]] == {"short", "longer"})
        if (actual != independent or reference != row["full"]
                or independent[a_clock] != row["nominal"] or in_mixed != row["mixed"]):
            raise ValueError(f"Independent recount disagrees at line {line}")
        states = set(independent.values())
        count.update(opportunities=1, cutoff_states=len(independent), linked=reference is not None,
                     mixed=in_mixed, invariant_match=states == {reference},
                     robust_difference=reference not in states, ambiguous=len(states) > 1)
    return count


def mutate_future(engine, tags, test_rows, limit, start_credit):
    """Rebuild with genuinely later marks altered; verify all visible snapshots."""
    n = 0
    for _, x, y, offset in engine["PAIRS"]:
        offset = engine["D"](offset)
        original = engine["Pair"](tags[x], tags[y], offset)
        for receiver in (x, y):
            rows = [row for row in test_rows if row["tag"] == receiver]
            if not rows:
                continue
            changed = [row for row in rows if len(set(row["states"].values())) != 1
                       or row["nominal"] != row["full"]]
            for row in changed or rows[:1]:
                b = original.marks[row["line"]]
                issue = engine["D"](engine["floor"]((b.end + 1) * 10)) / 10
                cutoffs = [engine["D"](key) for key in row["states"]]
                revised = defaultdict(list)
                altered = 0
                for mark in original.rows:
                    latest = issue if mark.tag == receiver else max(cutoffs)
                    if mark.start > latest:
                        mark = replace(mark, start=mark.start + 17,
                                       gaps=(engine["D"](".04"), engine["D"](".08")),
                                       role="A" if mark.role != "A" else "B")
                        altered += 1
                    revised[mark.tag].append(mark)
                if not altered:
                    continue
                edited = engine["Pair"](revised[x], revised[y], offset)
                for cutoff in cutoffs:
                    before = original.snapshot(original.visibility(b, issue, cutoff, start_credit), limit)
                    after = edited.snapshot(edited.visibility(b, issue, cutoff, start_credit), limit)
                    if before != after:
                        raise ValueError(f"Later marks changed cutoff result at line {b.line}")
                n += 1
    if not n:
        raise ValueError("Future mutation check found no later marks")
    return n


def main():
    engine = runpy.run_path(str(ROOT / "score.py"))
    path = Path(sys.argv[1])
    marks = engine["read_marks"](path)
    rational = read_input(path, engine["PAIRS"])
    for raw_limit, start_credit in ((".5", False), (".1", False), (".5", True)):
        decimal_limit = engine["D"](raw_limit)
        rows, _ = engine["evaluate"](marks, decimal_limit, start_credit)
        totals = Counter()
        for date, x, y, offset in engine["PAIRS"]:
            left, right = rational[x], rational[y]
            by_date = [row for row in rows if row["date"] == date]
            expected_lines = {line for line, (_, end, gaps, _, outside) in (left | right).items()
                              if end is not None and outside and len(gaps) == 4}
            if {row["line"] for row in by_date} != expected_lines:
                raise ValueError(f"Opportunity denominator disagrees on {date}")
            totals.update(check_case(left, right, F(offset), left | right, by_date,
                                     F(raw_limit), start_credit))
        checks = mutate_future(engine, marks, rows, decimal_limit, start_credit)
        print(raw_limit, start_credit, dict(totals), "future-mutated opportunities", checks)


if __name__ == "__main__":
    main()
