"""Independent threshold crossing and CSV recount for the frozen audit."""
from collections import Counter
from decimal import Decimal
from pathlib import Path
import csv
import gzip
from itertools import combinations, groupby
import json
import subprocess
import sys


def pairs(rear, front, low, high):
    """Choose the best pair directly by intersecting the allowed centre intervals."""
    options = [(0, low)]
    strict = False
    for a, score_a in rear.items():
        for b, score_b in front.items():
            first = max(low, a - 2, b - 2)
            last = min(high, a + 2, b + 2)
            if first <= last:
                options.append((min(score_a, score_b), first))
            if min(score_a, score_b) > 3.5 and low <= a <= high and low <= b <= high:
                strict |= abs(a - b) <= 2
    score, centre = min(options, key=lambda pair: (-pair[0], pair[1]))
    return score, centre, strict


def verify_fixtures(result):
    for low, high, label, swapped, score, centre, strict in result["cases"]:
        placements = {
            "low_in": (low, low + 2, 4),
            "low_out": (low - 1, low + 1, 4),
            "high_in": (high - 2, high, 4),
            "high_out": (high - 1, high + 1, 4),
            "bar": (low + 10, low + 10, 3.5),
            "missing": (low + 10, low + 10, 0),
        }
        if label.startswith("interior_"):
            separation = int(label.removeprefix("interior_"))
            a, b, height = low + 10, low + 10 + separation, 4
        else:
            a, b, height = placements[label]
        rear, front = {a: 4}, {b: height}
        if swapped:
            rear, front = front, rear
        assert pairs(rear, front, low, high) == (score, centre, strict), label
    assert len(result["cases"]) == 48
    witness = result["same_summary"]
    got = [pairs({a: 4}, {b: 4}, 60, 228) for a, b in witness["bins"]]
    assert got == [(4, 101, False), (4, 101, True)]
    assert witness["score_centre"] == [4, 101]


def read(rev, table):
    data = subprocess.check_output(
        ["git", "show", f"{rev}:experiments/head-and-direction/{table}.csv.gz"]
    )
    return list(csv.DictReader(gzip.decompress(data).decode("utf-8-sig").splitlines()))


def line_id(row):
    return row["minute"], int(row["line"])


def category(row, closed):
    if closed:
        return "whale" if row["kind"] in {"whale", "whale, mixed"} else "other"
    return "whale" if "Sperm whale" in row["seen"] else "other"


def verify_lines(data, recorded, closed):
    date_counts = {}
    old_passes = set()
    for identity, repetitions in groupby(sorted(data, key=line_id), line_id):
        line = list(repetitions)
        kind = category(line[0], closed)
        assert {category(row, closed) for row in line} == {kind}
        fast_excluded = [
            row for row in line if Decimal(row["gap_s"]) >= Decimal(".2")
        ]
        over = [
            Decimal(row["head_ms"])
            for row in fast_excluded
            if Decimal(row["head_score"]) > Decimal("3.5")
        ]
        old_pass = any(abs(a - b) <= Decimal(".200000001") for a, b in combinations(over, 2))
        if old_pass:
            old_passes.add((kind, identity))
        cannot_pass = [row for row in line if Decimal(row["head_score"]) < Decimal("3.5")]
        boundary = [row for row in line if Decimal(row["head_score"]) == Decimal("3.5")]
        uncovered = len(line) - len(cannot_pass)
        possibly_strict = sum(Decimal(row["head_score"]) >= Decimal("3.5") for row in fast_excluded)
        day = identity[0][:13]
        counter = date_counts.setdefault((kind, day), Counter())
        counter.update(
            lines=1,
            groups=len(line),
            could=int(len(fast_excluded) >= 2),
            slow_groups=len(fast_excluded),
            published=int(old_pass),
            strict_group_fail=len(cannot_pass),
            strict_group_pass=0,
            strictly_unresolved_groups=uncovered,
            strict_boundary_groups=len(boundary),
            unresolved_lines=int(possibly_strict >= 2),
        )
    for name, output in recorded.items():
        observed_days = {day: dict(count) for (kind, day), count in date_counts.items() if kind == name}
        assert observed_days == output["dates"], name
        expected_total = {field: sum(d[field] for d in observed_days.values()) for field in next(iter(observed_days.values()))}
        expected_total.update(
            days=len(observed_days),
            eligible_days=sum(d["could"] > 0 for d in observed_days.values()),
            published_days=sum(d["published"] > 0 for d in observed_days.values()),
            unresolved_days=sum(d["unresolved_lines"] > 0 for d in observed_days.values()),
        )
        assert expected_total == output["total"], (name, closed)
        largest = sorted(observed_days, key=lambda d: (-observed_days[d]["groups"], d))[0]
        assert largest == output["largest_group_date"]
        assert output["omit_largest_group_date"] == {
            column: sum(rollup[column] for date, rollup in observed_days.items() if date != largest)
            for column in observed_days[largest]
        }
    return old_passes


def verify_archive(revision, result):
    groups = read(revision, "groups")
    closed = read(revision, "closed_groups")
    harvest = read(revision, "whale_clicks")
    manifest = read(revision, "minutes")
    unmixed = [row for row in closed if row["mixed_directions"] == "0"]
    published = verify_lines(groups, result["large"], False)
    verify_lines(unmixed, result["closed"], True)
    harvested = {line_id(row) for row in harvest}
    assert harvested == {identity for kind, identity in published if kind == "whale"}
    assert result["harvest"] == dict(clicks=len(harvest), keys=len(harvested), missing=0, extra=0)
    minutes = {
        Path(row["archive_name"]).stem for row in manifest if row["used_before"] == "0"
    }
    group_minutes = {row["minute"] for row in groups}
    assert result["manifest"] == {
        "entries": len(manifest),
        "unused_in_original_practice": len(minutes),
        "with_groups": len(group_minutes & minutes),
        "manifest_without_groups": len(minutes - group_minutes),
        "groups_outside_scored_manifest": len(group_minutes - minutes),
    }
    for field_and_flag, (passed, total) in result["closed_control"].items():
        flag, field = field_and_flag.split("_", 1)
        relevant = [row for row in closed if row["mixed_directions"] == flag and category(row, True) == "whale"]
        assert (passed, total) == (sum(Decimal(row[field]) > Decimal("3.5") for row in relevant), len(relevant))


if __name__ == "__main__":
    revision = sys.argv[1]
    scorer = Path(__file__).resolve().with_name("score.py")
    report = json.loads(subprocess.check_output([sys.executable, "-I", str(scorer), revision]))
    verify_fixtures(report["synthetic"])
    verify_archive(revision, report)
    expected = {
        ("large", "whale"): (1718, 4379, 1969),
        ("large", "other"): (0, 487, 0),
        ("closed", "whale"): (30, 74, 33),
        ("closed", "other"): (0, 7, 0),
    }
    for (run, category_name), headline in expected.items():
        rollup = report[run][category_name]["total"]
        assert (rollup["published"], rollup["could"], rollup["unresolved_lines"]) == headline
    print("Verified 48 synthetic cases, matched-score counterexample, archived line and date counts, controls, minute keys and click harvest.")
