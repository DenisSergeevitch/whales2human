"""Independent center-coda recount and replay."""
import argparse
import csv
import importlib.util
import math
import sys
from collections import Counter
from dataclasses import replace
from decimal import Decimal
from pathlib import Path

sys.dont_write_bytecode = True
spec = importlib.util.spec_from_file_location("score", Path(__file__).with_name("score.py"))
score = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = score
spec.loader.exec_module(score)


def recount(source, margin):
    """Find pairs by enumerating around each possible middle coda."""
    path = score.HERE.parents[1] / "tools" / "coda-pairs.csv"
    fault_line = next(line for line in (score.HERE / "plan.md").read_text(
        encoding="utf-8").splitlines() if line.startswith("Locators: "))
    bad = set(map(int, fault_line[10:-1].split(", ")))
    with source.open(encoding="utf-8-sig", newline="") as stream:
        evidence = dict(enumerate(csv.DictReader(stream), start=2))
    with path.open(encoding="utf-8-sig", newline="") as stream:
        links = list(csv.DictReader(stream))
    result, row_counts = {}, {}
    for stem in score.DATES:
        tags = stem + "a", stem + "b"
        pairs = [item for item in links if item["table"] == "S19A"
                 and {item["tag"], item["other_tag"]} == set(tags)]
        edges = [tuple(int(item[key]) for key in ("line", "other_line")) for item in pairs]
        degree = Counter(line for edge in edges for line in edge)
        canonical = {
            tuple(sorted(edge, key=lambda line: evidence[line]["Tag"]))
            for item, edge in zip(pairs, edges)
            if item["part"] == "0" and not item["click_twice"].strip()
            and all(degree[line] == 1 for line in edge)
        }
        tapes = [[line for line, item in evidence.items() if item["Tag"] == tag] for tag in tags]
        times = {line: Decimal(evidence[line]["TsTo"]) for tape in tapes for line in tape}
        locations = {}
        for tape in tapes:
            tape.sort(key=lambda line: (times[line], line))
            locations.update({line: index for index, line in enumerate(tape)})
        start_frequencies = [Counter(times[line] for line in tape) for tape in tapes]
        records = {line: evidence[line]["REC"].strip() for line in times}
        intervals, final, focal, valid = {}, {}, {}, {}
        for tape, counts in zip(tapes, start_frequencies):
            for line in tape:
                item = evidence[line]
                count = int(Decimal(item["nClicks"]))
                found = []
                for j in range(1, min(count, 41)):
                    gap = score.number(item[f"ICI{j}"])
                    if gap is None or gap <= 0:
                        break
                    found.append(gap)
                intervals[line] = found
                final[line] = times[line] + sum(found)
                focal[line] = score.number(item["Focal"])
                start, stop = score.WEAR[item["Tag"]]
                valid[line] = (line not in bad and 2 <= len(found) == count - 1
                               and all(value >= Decimal(".015") for value in found)
                               and focal[line] in (0, 1)
                               and start <= times[line] and final[line] < stop
                               and counts[times[line]] == 1)

        def in_skip(tag, start, end):
            return tag == "sw091a" and max(Decimal(6420), start) <= min(Decimal(6450), end)

        def pace(line):
            left, right = intervals[line][:2]
            return float(((left + right) / 2).ln())

        totals = row_counts[stem] = Counter()
        for x, y in sorted(canonical):
            slots = locations[x], locations[y]
            if 0 in slots:
                continue
            previous = tuple(tape[index - 1] for tape, index in zip(tapes, slots))
            if previous not in canonical:
                continue
            totals["paired prefixes"] += 1
            now = x, y
            issue = tuple(final[cue] + margin for cue in now)
            admissible = []
            for tag, tape, index, prior, cue, time in zip(tags, tapes, slots, previous, now, issue):
                admissible.append(
                    valid[prior] and valid[cue] and records[prior] == records[cue] != ""
                    and final[prior] + margin <= times[cue] and time < score.WEAR[tag][1]
                    and not in_skip(tag, times[prior], time)
                    and all(final[line] + margin < times[prior] for line in tape[:index - 1])
                )
            if not all(admissible):
                totals["prefix screen"] += 1
                continue
            if sum(focal[line] for line in previous) != 1:
                totals["prior credit"] += 1
                continue
            totals["issued"] += 1
            wearer = 0 if focal[previous[0]] == 1 else 1
            other = 1 - wearer
            vote1, vote2 = focal[now[wearer]] == 0, focal[now[other]] == 1
            totals["issued credit disagreement"] += vote1 != vote2
            if any(index + 1 == len(tape) for index, tape in zip(slots, tapes)):
                totals["no paired successor"] += 1
                continue
            after = tuple(tape[index + 1] for tape, index in zip(tapes, slots))
            if after not in canonical:
                totals["no paired successor"] += 1
                continue
            if any(not valid[end] or records[end] != records[cue] or
                   not time <= times[end] <= time + 8 or in_skip(tag, times[prior], final[end])
                   for tag, prior, cue, end, time in zip(tags, previous, now, after, issue)):
                totals["successor screen"] += 1
                continue
            if [focal[line] for line in after] != [focal[line] for line in previous]:
                totals["successor credit"] += 1
                continue
            totals["scored"] += 1
            base = sum(pace(line) for line in previous) / 2
            plus_wearer, plus_other = [(base + pace(now[index])) / 2 for index in (wearer, other)]
            values = (base, plus_wearer if vote1 else base, plus_other if vote1 else base,
                      plus_wearer if vote2 else base, plus_other if vote2 else base,
                      plus_wearer, plus_other)
            key = stem, tuple(line for sequence in zip(previous, now, after) for line in sequence)
            result[key] = values, (vote1, vote2), (pace(after[wearer]), pace(after[other]))
    return result, row_counts


def verify(source):
    rows, peers = score.load(source)
    for margin in map(Decimal, (".005", ".010")):
        main, counts = score.opportunities(rows, peers, margin)
        reference, checked_counts = recount(source, margin)
        if counts != checked_counts or main.keys() != reference.keys():
            raise AssertionError("Independent opportunities or exclusion counts differ")
        for key, (values, votes, targets) in main.items():
            expected, credit, next_pace = reference[key]
            if votes != credit or any(not math.isclose(old, new, rel_tol=0, abs_tol=1e-12)
                                      for old, new in zip(values + targets, expected + next_pace)):
                raise AssertionError("Independent forecasts or outcomes differ")

        if margin == Decimal(".005"):
            for (stem, lines), (values, votes, _) in main.items():
                first, second = stem + "a", stem + "b"
                masked = dict(rows)
                for tag, target_line in zip((first, second), (lines[2], lines[5])):
                    masked[tag] = [replace(row, role=None, pace=None, valid=False, end=row.start)
                                   if row.line == target_line else row for row in rows[tag]]
                trace = {}
                score.opportunities(masked, peers, margin, trace)
                if trace.get((stem, lines[0], lines[1], lines[3], lines[4])) != (values, votes):
                    raise AssertionError("Masked outcome changed the issued prediction")
        print(f"CHECK PASS: {len(main)} matched cases at {margin * 1000:.0f} ms")
        score.summarize(main, counts, "both", f"{margin * 1000:.0f}ms")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    verify(parser.parse_args().source)
