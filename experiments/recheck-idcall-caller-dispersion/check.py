"""Independently reconstruct linked case votes using exact rational arithmetic."""

from argparse import ArgumentParser
from collections import Counter, defaultdict
from csv import DictReader
from fractions import Fraction as Q
from itertools import combinations
import json
from pathlib import Path
from statistics import median

TOLERANCE = Q(1, 10**12)


def lookup(path, locators):
    with path.open(newline="", encoding="utf-8-sig") as source:
        return {n: row for n, row in enumerate(DictReader(source), 2) if n in locators}


def average(values):
    values = list(values)
    return sum(values, Q(0)) / len(values)


def dispersion(raw):
    weights = [tuple(g / sum(row) for g in row) for row in raw]
    distances = []
    for i, reference in enumerate(weights):
        for other in weights[i + 1:]:
            distances.append(sum(map(abs, (x - y for x, y in zip(reference, other)))))
    return median(distances)


def choice(early_first, early_second, later_first, later_second):
    paired = abs(early_first - later_first) + abs(early_second - later_second)
    reversed_pair = abs(early_second - later_first) + abs(early_first - later_second)
    if abs(paired - reversed_pair) <= TOLERANCE:
        return Q(1, 2)
    return Q(paired < reversed_pair)


def parse_links(idcall, s01, links):
    native = lookup(idcall, {n for entry in links for n in entry["links"].values()})
    historical = lookup(s01, {int(n) for entry in links for n in entry["links"]})
    profiles, excluded = {}, []
    for entry in links:
        ordered_codes = sorted(entry["codes"])
        day, panel = entry["day"], entry["unit"]
        annotations = {}
        for n, native_n in entry["links"].items():
            row = native[native_n]
            try:
                gaps = tuple(Q(row["ICI" + str(i)]) for i in range(1, 5))
            except ValueError:
                gaps = ()
            if len(gaps) != 4 or min(gaps) <= 0:
                excluded.append((day, native_n, "invalid gap"))
                continue
            annotations[native_n] = (ordered_codes.index(historical[int(n)]["IDN"].strip()), gaps)
        frequency = Counter(gaps for _, gaps in annotations.values())
        cells = [{}, {}]
        for locator, (side, vector) in annotations.items():
            if frequency[vector] == 1:
                cells[side][locator] = vector
            else:
                excluded.append((day, locator, "exact within-day duplicate"))
        assert len(entry["groups"]) == 1
        profiles[panel, day] = cells
    return profiles, excluded


def reconstruct(profiles):
    expected = {}
    for (left_panel, early), (right_panel, later) in combinations(sorted(profiles), 2):
        if left_panel != right_panel:
            continue
        cells = profiles[left_panel, early] + profiles[right_panel, later]
        counts = [len(cell) for cell in cells]
        raw = [list(cell.values()) for cell in cells]
        scores = dict(two=None, six=None, position=None, technical=None)
        positions = []
        if min(counts) >= 2:
            scores["two"] = choice(*map(dispersion, raw))
            if min(counts) >= 6:
                scores["six"] = scores["two"]
            scores["technical"] = choice(*(average((1000 * k).denominator == 1
                                                    for row in cell for k in row) for cell in raw))
            alternatives = []
            for p in range(4):
                shape = [[row for row in cell if row.index(max(row)) == p] for cell in raw]
                if all(len(arm) >= 2 for arm in shape):
                    alternatives.append(choice(*map(dispersion, shape)))
                    positions.append(p + 1)
            if alternatives:
                scores["position"] = average(alternatives)
        expected[early, later] = (left_panel, counts, list(map(sorted, cells)), positions, scores)
    return expected


def assert_score(expected, actual):
    if expected is None:
        assert actual is None
    else:
        assert actual is not None and abs(expected - Q(actual)) <= TOLERANCE, (expected, actual)


def aggregate(expected, metric, omit_day=None, omit_panel=None, column=None):
    per_panel = defaultdict(list)
    for dates, (panel, _, _, _, scores) in expected.items():
        if panel != omit_panel and omit_day not in dates and scores[metric] is not None:
            per_panel[panel].append(scores[column or metric])
    return average(map(average, per_panel.values())) if per_panel else None


def check_calibration(cases, summary, expected):
    for metric, result in summary["matched_calibration"].items():
        trials = defaultdict(list)
        for row in cases:
            if row["minimum"] == metric:
                trials[row["trial"]].append(row)
        assert len(trials) == result["scored_draws"]
        assert 200 - len(trials) == result["omitted_draws"]
        for key in ("null", "planted"):
            counts = Counter(r[key] for part in trials.values() for r in part)
            assert result[f"{key}_votes"] == [counts[x] for x in (1, 0.5, 0)]
            per_trial = []
            for part in trials.values():
                values = defaultdict(list)
                for row in part:
                    panel, _, _, _, scores = expected[tuple(row["days"])]
                    assert scores[metric] is not None
                    values[panel].append(Q(row[key]))
                per_trial.append(average(map(average, values.values())))
            assert_score(average(per_trial) if per_trial else None, result[f"{key}_draw_mean"])
            assert sum(v >= Q(3, 5) for v in per_trial) == result[f"{key}_draws_at_60pct"]


def main():
    parser = ArgumentParser(description=__doc__)
    for label in ("idcall", "s01", "links", "cases"):
        parser.add_argument(label, type=Path)
    args = parser.parse_args()
    links = json.loads(args.links.read_text(encoding="utf-8"))
    cases = json.loads(args.cases.read_text(encoding="utf-8"))
    profiles, excluded = parse_links(args.idcall, args.s01, links)
    expected = reconstruct(profiles)
    reported = cases["summary"]
    assert len(expected) == reported["possible_pairs"] == len(cases["observed"])
    assert sum(len(cell) for pair in profiles.values() for cell in pair) == reported["linked_calls"]
    assert reported["repertoire_pairs"] == 0
    assert sorted(excluded) == sorted((r["day"], r["idcall"], r["reason"]) for r in cases["excluded"])
    for row in cases["observed"]:
        panel, counts, locators, positions, scores = expected[tuple(row["days"])]
        assert row["panel"] == panel and row["sizes"] == counts
        assert list(map(sorted, row["locators"])) == locators and row["position_support"] == positions
        for metric, predicted in scores.items():
            assert_score(predicted, row[metric])
    for metric in ("two", "six", "position"):
        eligible = {days: fields for days, fields in expected.items() if fields[-1][metric] is not None}
        info = reported[metric]
        day_counts = Counter(day for dates in eligible for day in dates)
        panels = {row[0] for row in eligible.values()}
        assert len(eligible) == info["pairs"] and len(day_counts) == info["dates"]
        assert len(panels) == info["panels"]
        counts = Counter(fields[-1][metric] for fields in eligible.values())
        assert [counts[k] for k in (1, Q(1, 2), 0)] == info["wins_ties_losses"]
        assert_score(aggregate(expected, metric), info["score"])
        assert_score(aggregate(expected, metric, column="technical"), info["technical"])
        if day_counts:
            leading = min(day_counts, key=lambda day: (-day_counts[day], day))
            assert_score(aggregate(expected, metric, omit_day=leading), info["omit_top_day"])
        for label, removals in (("omit_date_range", [aggregate(expected, metric, omit_day=d)
                                                     for d in day_counts]),
                                ("omit_panel_range", [aggregate(expected, metric, omit_panel=p)
                                                      for p in panels])):
            values = [v for v in removals if v is not None]
            if values:
                assert_score(min(values), info[label][0])
                assert_score(max(values), info[label][1])
            else:
                assert info[label] is None
    check_calibration(cases["calibration"], reported, expected)
    print(f"Independently verified {len(expected)} date pairs, all observed votes, and matched calibration tallies.")


if __name__ == "__main__":
    main()
