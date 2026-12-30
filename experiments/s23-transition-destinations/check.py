"""Reconstruct S23 windows from ordered rows and verify the private scorer ledger."""
import argparse
from collections import Counter, defaultdict
import csv
from hashlib import sha256
import json
import math
from pathlib import Path
from statistics import mean


ACTIVE = ("SON 05", "MFAS", "LFAS", "LFAS-DS")
CUT = (*ACTIVE, "Control approach", "Killer whale sound PB", "Noise control PB")
YEARS = ("2005", "2008", "2009", "2010")
WANTED = "a799d02b8ef790b66005969f33911f926817a714216d50e3bd691a710e8e6797"


def read(path):
    if sha256(path.read_bytes()).hexdigest() != WANTED:
        raise ValueError("S23 digest mismatch")
    material = defaultdict(list)
    with path.open(encoding="utf-8-sig", newline="") as source:
        for row in csv.DictReader(source):
            try:
                depth = float(row["depth"])
            except ValueError:
                depth = math.nan
            try:
                state = float(row["state"])
            except ValueError:
                state = math.nan
            raw_time = float(row["sfromtot"])
            minute = round(raw_time / 60)
            if abs(raw_time - 60 * minute) > 0.01:
                raise ValueError("Invalid grid")
            material[row["tagid"].strip()].append(
                (minute, row["experiment"].strip(), state, depth)
            )
    tags = """sw05_196a sw05_199a sw05_199b sw05_199c sw08_152a sw09_141a
              sw09_142a sw09_153a sw09_160a sw10_147a sw10_149a sw10_150a""".split()
    if set(material) != set(tags):
        raise ValueError("Unexpected tag coverage")
    for rows in material.values():
        rows.sort()
        if len(rows) != len({row[0] for row in rows}):
            raise ValueError("Duplicate tag minute")
    return material


def windows(material, successor_rows):
    eligible = {}
    exclusions = Counter()
    for tag, rows in material.items():
        first = next((row[0] for row in rows if row[1] in CUT), math.inf)
        for index, (minute, regime, origin, _) in enumerate(rows):
            if regime not in (*ACTIVE, "Baseline"):
                continue
            left, right = index - 4, index + 1 + successor_rows
            run = rows[left:right] if left >= 0 else []
            end = minute + successor_rows
            if (len(run) != 5 + successor_rows or run[-1][0] - run[0][0] != 4 + successor_rows
                    or {row[1] for row in run} != {regime}):
                exclusions["coverage_or_label"] += 1
                continue
            if regime == "Baseline" and end >= first:
                exclusions["baseline_at_or_after_intervention"] += 1
                continue
            if not {row[2] for row in run} <= {1, 2, 3, 4, 5, 6}:
                exclusions["invalid_state"] += 1
                continue
            pre_depths = [row[3] for row in run[:5]]
            if not all(math.isfinite(depth) and depth >= 0 for depth in pre_depths):
                exclusions["invalid_depth"] += 1
                continue
            destination = run[5][2]
            if destination == origin:
                exclusions["unchanged"] += 1
                continue
            if successor_rows == 2 and run[-1][2] != destination:
                exclusions["destination_not_repeated"] += 1
                continue
            midpoint = sorted(pre_depths)[2]
            pace = pre_depths[4] - pre_depths[0]
            cell = (int(origin), 0 if midpoint < 100 else 1 if midpoint < 500 else 2,
                    (pace > 40) - (pace < -40))
            eligible[tag, minute] = (regime, cell, int(destination))
    return eligible, exclusions


def check_value(expected, observed):
    if expected is None or observed is None:
        assert expected is observed, (expected, observed)
    else:
        assert math.isclose(expected, observed, rel_tol=1e-12, abs_tol=1e-12), (expected, observed)


def verify(panel, eligible, exclusions):
    assert panel["exclusions"] == exclusions
    assert set(panel["cases"]) == {f"{tag}/{minute}" for tag, minute in eligible}
    year_scores = {}
    for year in YEARS:
        rows = {key: row for key, row in eligible.items() if key[0][2:4] == year[2:]}
        train = [row[1:] for key, row in eligible.items() if key not in rows and row[0] == "Baseline"]
        counts = Counter(train)
        totals = Counter(cell for cell, _ in train)
        reference = defaultdict(list)
        targets = defaultdict(list)
        for key, (regime, cell, dest) in rows.items():
            surprise = math.log2(totals[cell] + 5) - math.log2(counts[cell, dest] + 1)
            arm = reference if regime == "Baseline" else targets
            arm[key[0], cell].append(surprise)
            actual = panel["cases"][f"{key[0]}/{key[1]}"]
            assert actual[:3] == [regime, list(cell), dest]
            check_value(surprise, actual[3])

        matched = reference.keys() & targets.keys()
        active_by_tag = defaultdict(list)
        reference_by_tag = defaultdict(list)
        for tag, cell in matched:
            active_by_tag[tag].extend(targets[tag, cell])
            reference_by_tag[tag].extend([mean(reference[tag, cell])] * len(targets[tag, cell]))
        trace = panel["campaign"][year]
        assert trace["eligible"] == Counter(row[0] for row in rows.values())
        assert trace["supported_active"] == sum(len(targets[key]) for key in matched)
        assert trace["supported_baseline"] == sum(len(reference[key]) for key in matched)
        assert trace["supported_tags"] == len(active_by_tag)
        assert trace["active_empty_training"] == sum(
            totals[cell] == 0 for regime, cell, _ in rows.values() if regime != "Baseline")
        assert trace["baseline_empty_training"] == sum(
            totals[cell] == 0 for regime, cell, _ in rows.values() if regime == "Baseline")
        for (tag, minute), (regime, cell, _) in rows.items():
            key = (tag, cell)
            actual = panel["cases"][f"{tag}/{minute}"]
            assert actual[4] == (0 if regime == "Baseline" else len(reference.get(key, [])))
            check_value(mean(reference[key]) if key in matched else None, actual[5])
        if matched:
            target_average = mean(map(mean, active_by_tag.values()))
            reference_average = mean(map(mean, reference_by_tag.values()))
            check_value(target_average, trace["active_surprise"])
            check_value(reference_average, trace["baseline_surprise"])
            year_scores[year] = target_average - reference_average
        else:
            check_value(None, trace["active_surprise"])
            check_value(None, trace["baseline_surprise"])
        check_value(year_scores.get(year), trace["contrast"])
    check_value(mean(year_scores.values()) if year_scores else None, panel["contrast"])
    expected_omissions = set(year_scores) if len(year_scores) >= 2 else set()
    assert set(panel["leave_one_out"]) == expected_omissions
    for year in expected_omissions:
        check_value(mean(value for other, value in year_scores.items() if other != year),
                    panel["leave_one_out"][year])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path)
    parser.add_argument("private_json", type=Path)
    args = parser.parse_args()
    material = read(args.csv)
    ledger = json.loads(args.private_json.read_text(encoding="utf-8"))
    for panel, length in (("primary", 1), ("persistent", 2)):
        eligible, exclusions = windows(material, length)
        verify(ledger[panel], eligible, exclusions)
    print("CHECK PASS: both transition ledgers and campaign contrasts agree")


if __name__ == "__main__":
    main()
