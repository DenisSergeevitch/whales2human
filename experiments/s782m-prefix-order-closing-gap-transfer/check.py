"""Rebuild the archive inventory and forecasts by sorting the full donor pool."""
import argparse
import itertools
import json
import math
from collections import defaultdict
from pathlib import Path
from random import Random
from runpy import run_path

SCORER = run_path(str(Path(__file__).with_name("score.py")))


def bridge(rows, required):
    marks = defaultdict(list)
    for row in rows:
        if all(row[:5]) and row[6] and (required == 1 or row[5] == 4):
            marks[row[:2] + (row[6],)].append(row)
    strata = defaultdict(list)
    for members in marks.values():
        if len(members) == 1:
            day, area, repertoire, file, label, n, _, clean, _ = members[0]
            if required == 1 or clean == "clean":
                strata[day, area, repertoire, label, n].append(file)
    common = defaultdict(int)
    for key, files in strata.items():
        usable = [file for file in sorted(set(files)) if files.count(file) >= required]
        for pair in itertools.combinations(usable, 2):
            common[key[:3], pair] += 1
    return {visit[0] for (visit, _), count in common.items() if count >= 2}


def inventory(rows, prior):
    result, excluded = defaultdict(list), defaultdict(list)
    dual = {r[0] for r in rows if r[1] == "BAL"} & {r[0] for r in rows if r[1] == "HEL"}
    possible = defaultdict(list)
    for day, area, rep, file, _, count, gaps, clean, key in rows:
        conditions = (
            (day in prior, "outside_used_dates"),
            (area in ("BAL", "HEL") and day not in dual, "invalid_or_cross_area"),
            (count == 4, "other_click_count"),
            (rep.strip() and file.strip() and gaps and all(g * 1000 >= 15 for g in gaps),
             "metadata_or_gaps"),
            (clean.strip().casefold() == "clean", "flagged"),
            (key not in SCORER["SECOND"], "known_second_mark"),
        )
        reasons = [label for passes, label in conditions if not passes]
        if reasons:
            excluded[reasons[0]].append(key)
        else:
            possible[area, day, gaps].append((key, rep, file))
    for (area, day, gaps), marks in possible.items():
        first, *copies = sorted(marks)
        excluded["remaining_exact_repeat"].extend(k for k, _, _ in copies)
        result[area].append((day, first, tuple(map(math.log, gaps))))
    return result, {k: sorted(v) for k, v in excluded.items() if v}


def neighborhood(target, training, signed):
    a, b, _ = target
    delta = b - a
    midpoint = (a + b) / 2
    ranked = []
    for date, (key, _, _), (x, z, y) in training:
        d = z - x
        contrast = abs(d - delta) if signed else abs(abs(d) - abs(delta))
        ranked.append((abs((x + z) / 2 - midpoint) + contrast / 2, date, key, y))
    one_per_date = {}
    for item in sorted(ranked):
        one_per_date.setdefault(item[1], item)
        if len(one_per_date) == 6:
            break
    return list(one_per_date.values())


def average(values):
    values = list(values)
    return math.fsum(values) / len(values)


def losses(cases, skip=None, cap=None):
    table = defaultdict(list)
    for day, file, _, y, ordered, baseline in cases:
        if day == skip:
            continue
        errors = []
        for comparison in (ordered, baseline):
            donors = [v for v in comparison if v[1] != skip][:5]
            if cap is not None and donors[4][0] > cap:
                break
            errors.append(abs(sorted(v[-1] for v in donors)[2] - y))
        if len(errors) == 2:
            table[day, file].append(errors)
    daily = defaultdict(list)
    for (day, _), errors in table.items():
        daily[day].append(tuple(average(v) for v in zip(*errors)))
    means = {day: tuple(average(v) for v in zip(*errors)) for day, errors in daily.items()}
    return means, (sum(map(len, table.values())), len(table), len(daily), len({d.year for d in daily}))


def verify_summary(expected, actual):
    daily, counts = actual
    assert tuple(expected[k] for k in ("calls", "files", "days", "years")) == counts
    if daily:
        values = tuple(average(v) for v in zip(*daily.values()))
        target = (expected["ordered"], expected["baseline"], expected["gain"])
        assert all(math.isclose(a, b, abs_tol=1e-12)
                   for a, b in zip((*values, values[1] - values[0]), target))


def verify(path, case_output):
    expected, private = SCORER["run"](path)
    rows = list(SCORER["read"](path))
    prior, nested = bridge(rows, 1), bridge(rows, 2)
    assert (len(prior), len(nested)) == (57, 22) and nested <= prior
    assert sorted(prior) == private["prior_dates"] and sorted(nested) == private["nested_dates"]
    inventory_by_area, exclusions = inventory(rows, prior)
    assert exclusions == dict(private["exclusions"])
    support, fail = [], []
    for source, target in (("BAL", "HEL"), ("HEL", "BAL")):
        direction = f"{source}_to_{target}"
        cases = []
        for day, (key, rep, file), logs in inventory_by_area[target]:
            donors = inventory_by_area[source]
            cases.append((day, (rep, file), key, logs[-1],
                          neighborhood(logs, donors, True), neighborhood(logs, donors, False)))
        cases.sort(key=lambda case: case[2])
        assert cases == private[direction]["cases"], direction
        panel = expected[direction]
        recalculated = losses(cases)
        verify_summary(panel, recalculated)
        verify_summary(panel["close"], losses(cases, cap=math.log(1.25)))
        daily = recalculated[0]
        assert sum(a < b for a, b in daily.values()) == panel["wins"]
        year_groups = [[b - a for day, (a, b) in sorted(daily.items()) if day.year == year]
                       for year in sorted({day.year for day in daily})]
        rng = Random(78253)
        estimates = []
        for _ in range(10_000):
            sampled = [year_groups[rng.randrange(len(year_groups))] for _ in year_groups]
            estimates.append(math.fsum(map(math.fsum, sampled)) / sum(map(len, sampled)))
        estimates.sort()
        low, high = (estimates[i] for i in (249, 9749))
        assert all(math.isclose(a, b, abs_tol=1e-12) for a, b in zip((low, high), panel["interval"]))
        for area, other_cases in inventory_by_area.items():
            entered = [day for day, *_ in other_cases]
            omitted = min(set(entered), key=lambda d: (-entered.count(d), d))
            verify_summary(panel["omissions"][area], losses(cases, skip=omitted))
        support.append(panel["gain"] >= .015 and low > 0 and
                       min(v["gain"] for v in panel["omissions"].values()) > 0)
        fail.append(high < .015)
    decision = ("SUPPORTED_ON_REUSED_DATES" if all(support) else
                "BILATERAL_TARGET_FAILED" if any(fail) else "INCONCLUSIVE")
    assert expected["verdict"] == decision
    if case_output:
        case_output.write_text(json.dumps(private, default=str) + "\n", encoding="utf-8")
    print(json.dumps(expected, indent=2))
    print(f"CHECK_PASS {decision}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("--cases", type=Path, help="private case inventory")
    args = parser.parse_args()
    verify(args.input, args.cases)
