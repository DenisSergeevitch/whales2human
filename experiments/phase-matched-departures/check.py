"""Independent T-2544 manifest scan, exact recount and synthetic checks."""
from collections import Counter, defaultdict
from datetime import datetime, timezone
from fractions import Fraction
from itertools import permutations
from pathlib import Path
import hashlib
import runpy
import subprocess
import sys


def timestamp(value):
    return int(datetime.strptime(value, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc).timestamp())


def read():
    raw = subprocess.check_output([
        "git", "show", "17a427defdd6b1d084c02b253203027dbef7eb91:experiments/up-together/dives.csv",
    ])
    assert hashlib.sha256(raw).hexdigest() == "9a72544b91ca200d9db8b70e3905960f76bc344816eed11281f455d4b26eadc6"
    header, *lines = raw.decode("utf-8").splitlines()
    assert header == "whale,leaves,turns,back,deepest_m" and len(lines) == 2106
    records = defaultdict(list)
    for line in lines:
        tag, departure, turn, returned, depth = line.split(",")
        departure, turn, returned = map(timestamp, (departure, turn, returned))
        assert departure <= turn < returned and 200 <= float(depth) < float("inf")
        records[tag].append((departure, returned))
    result = {}
    for tag, intervals in records.items():
        ordered = sorted(intervals)
        assert len({start for start, _ in ordered}) == len(ordered)
        result[tag] = []
        for index in range(1, len(ordered)):
            left = ordered[index - 1][1]
            right = ordered[index][0]
            assert left <= right
            if left != right:
                result[tag].append((left, right, index + 1))
    return result


def recount(gaps, panel, stagger=True, omit=None, omit_pair=False, shift=None):
    candidates = defaultdict(list)
    screens = Counter()
    panel_tags, lower, upper = panel
    tags = [name for name in panel_tags if name != omit]

    def views(tag):
        delta = shift[1] if shift is not None and tag == shift[0] else 0
        return [(back + delta, leave + delta, row) for back, leave, row in gaps[tag]]

    calendar = {tag: views(tag) for tag in tags}
    for a, b in permutations(tags, 2):
        if omit_pair and sorted((a, b)) == ["4405841", "4405963"]:
            continue
        for a_back, time, a_row in calendar[a]:
            screens["oriented"] += 1
            if time < lower or upper < time + 120:
                screens["outside"] += 1
                continue
            between = [(back, leave, row) for back, leave, row in calendar[b] if back < time < leave]
            if not between:
                screens["b_not_interior"] += 1
                continue
            [(b_back, b_leave, b_row)] = between
            if stagger and abs(b_back - a_back) <= 300:
                screens["not_staggered"] += 1
                continue
            screens["eligible"] += 1
            candidates[(b, b_row)].append((time, a, a_row, a_back, b_back, b_leave))
    screens["deduplicated"] = sum(len(choices) - 1 for choices in candidates.values())

    cases = {}
    for (b, b_row), choices in candidates.items():
        time, a, a_row, a_back, b_back, b_leave = min(choices)
        age = time - b_back
        control_rows = []
        for back, leave, row in calendar[b]:
            moment = back + age
            if row == b_row or not back < moment < leave:
                continue
            if not lower <= moment or moment + 120 > upper:
                continue
            if abs(moment - time) > 24 * 60 * 60:
                continue
            band = lambda instant: datetime.fromtimestamp(instant, tz=timezone.utc).hour // 6
            if band(moment) != band(time):
                continue
            for control_back, control_leave, control_row in calendar[a]:
                if not control_back < moment < control_leave:
                    continue
                if stagger and abs(control_back - back) <= 300:
                    continue
                control_rows.append((
                    row, control_row, int(leave in range(moment + 1, moment + 121)),
                    int(control_leave in range(moment + 1, moment + 121)),
                    int(abs(time - a_back - moment + control_back) <= 120),
                ))
        cases[(b, b_row)] = (
            a, a_row, int(b_leave in range(time + 1, time + 121)), tuple(control_rows),
        )
    return dict(screens), cases


def totals(rows):
    tallies = defaultdict(list)
    reuse = Counter()
    unmatched_hits = 0
    for (tag, _), (_, _, outcome, controls) in rows.items():
        if not controls:
            unmatched_hits += outcome
            continue
        hits = Fraction(sum(control[2] for control in controls), len(controls))
        crossover = Fraction(sum(control[3] for control in controls), len(controls))
        tallies[tag].append((outcome, hits, crossover))
        reuse.update((tag, control[0]) for control in controls)
    by_tag = {
        tag: [len(group), sum(item[0] for item in group), str(sum(item[1] for item in group))]
        for tag, group in tallies.items()
    }
    n = sum(map(len, tallies.values()))
    seen = sum(group[1] for group in by_tag.values())
    expected = sum(map(lambda group: Fraction(group[2]), by_tag.values()))
    any_crossover = sum(item[2] for rows in tallies.values() for item in rows)
    return {
        "actual": len(rows), "matched": n, "unmatched_hits": unmatched_hits,
        "observed": seen, "expected": str(expected),
        "difference_pp": float(Fraction(100, n) * (seen - expected)) if n else None,
        "crossovers_pct": float(Fraction(100, n) * any_crossover) if n else None,
        "unique_control_gaps": len(reuse),
        "control_gaps_also_actual": sum(row in rows for row in reuse),
        "control_gaps_reused": sum(count > 1 for count in reuse.values()),
        "by_b": by_tag,
    }


def synthetic(select):
    panel = ("1", "2"), 0, 23000
    base = {
        "1": [(100, 500, 2), (1099, 1520, 3), (21400, 22400, 4)],
        "2": [(401, 620, 2), (1400, 1620, 3), (21701, 22200, 4)],
    }
    key = ("2", 2)

    def check(data):
        first = select(data, panel)
        second = recount(data, panel)
        assert first == second
        return first[1]

    before = check(base)
    assert before[key] == ("1", 2, 1, ((3, 3, 0, 1, 1),))
    changed = {**base, "2": [(401, 621, 2), (1400, 1619, 3), (21701, 22200, 4)]}
    after = check(changed)
    assert set(before) == set(after)
    assert after[key] == ("1", 2, 0, ((3, 3, 1, 1, 1),))
    at_return = {**base, "2": [(500, 620, 2), *base["2"][1:]]}
    at_departure = {**base, "2": [(401, 500, 2), *base["2"][1:]]}
    at_gap = {**base, "2": [(400, 620, 2), *base["2"][1:]]}
    assert all(key not in check(row) for row in (at_return, at_departure, at_gap))
    print("SYNTHETIC PASS")


def main():
    scorer = runpy.run_path(str(Path(__file__).with_name("score.py")))
    synthetic(scorer["select"])
    if sys.argv[1:] == ["--synthetic"]:
        return
    assert not sys.argv[1:]
    gaps = read()
    assert gaps == scorer["load"]()
    reports, outcomes = scorer["run"](gaps)
    checked = 0
    for name, panel in scorer["PANELS"].items():
        for label, args in scorer["variants"](panel):
            screens, cases = recount(gaps, panel, **args)
            assert outcomes[name][label] == cases
            summary = reports[name][label]
            expected = {"screens": screens, **totals(cases)}
            if label == "primary":
                tight = {
                    k: (*row[:3], tuple(item for item in row[3] if item[4]))
                    for k, row in cases.items()
                }
                expected["tight_a_age"] = totals(tight)
                expected["primary_on_tight_subset"] = totals({
                    key: cases[key] for key, row in tight.items() if row[3]
                })
            assert summary == expected
            checked += 1
        primary = reports[name]["primary"]
        tight = primary["tight_a_age"]
        print(f"{name}: matched={primary['matched']} observed={primary['observed']} "
              f"expected={primary['expected']} tight_matched={tight['matched']}")
    print(f"CHECK PASS ({checked} complete variant rosters and summaries)")
    print("VERDICT:", scorer["verdict"](reports))


if __name__ == "__main__":
    main()
