"""Independently rebuild the catalogue and the paired log losses."""
import csv
import hashlib
import io
import json
import math
import re
import runpy
import sys
from collections import Counter
from datetime import date, timedelta
from fractions import Fraction
from pathlib import Path
from statistics import mean

HERE = Path(__file__).resolve().parent


def unpack(path):
    original = path.read_bytes()
    assert hashlib.sha256(original).hexdigest() == "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45"
    receipt = (HERE.parents[1] / "tools/coda-pairs.csv").read_text(encoding="utf-8").encode("utf-8")
    blob = b"blob %d\0" % len(receipt) + receipt
    assert hashlib.sha1(blob).hexdigest() == "e53c56648399f475e24362a5442157bb6596e90f"
    links = list(csv.reader(io.StringIO(receipt.decode("utf-8"))))
    excluded_lines = set()
    for entry in links[1:]:
        if entry and entry[0] == "DominicaCodas":
            excluded_lines.update((int(entry[2]), int(entry[4])))

    reader = csv.reader(io.StringIO(original.decode("utf-8-sig"), newline=""))
    fields = next(reader)
    numbered = []
    while True:
        physical_line = reader.line_num + 1
        try:
            values = next(reader)
        except StopIteration:
            break
        if values:
            numbered.append((physical_line, dict(zip(fields, values))))

    def to_int(text):
        try:
            return int(text)
        except ValueError:
            return -1

    ids = Counter(to_int(row["codaNUM2018"]) for _, row in numbered)
    tally = Counter()
    observations = set()
    for line, row in numbered:
        key = to_int(row["codaNUM2018"])
        if not 1 <= key <= 4930 or ids[key] != 1:
            tally["key"] += 1
            continue
        if line in excluded_lines:
            tally["linked"] += 1
            continue
        try:
            d, m, y = re.split(r"[/-]", row["Date"].strip())
            if len(d) not in (1, 2) or len(m) not in (1, 2) or len(y) != 4:
                raise ValueError
            day = date(int(y), int(m), int(d))
        except ValueError:
            tally["date"] += 1
            continue
        if not 2005 <= day.year <= 2012:
            tally["date"] += 1
            continue
        tag = row["IDN"].strip()
        if not re.fullmatch("[0123456789]{4}", tag) or tag in ("0000", "9999"):
            tally["id"] += 1
            continue
        group = (row["Clan"].strip(), row["Unit"].strip())
        label = row["CodaType"].strip()
        prohibited = ("", "unknown", "na", "nan", "0")
        if any(s.lower() in prohibited for s in (*group, label)) or "noise" in label.lower():
            tally["labels"] += 1
            continue
        length = to_int(row["nClicks"])
        if length not in range(3, 11):
            tally["count"] += 1
            continue
        try:
            gaps = tuple(float(row["ICI%d" % i]) for i in range(1, length))
            if not all(0.015 <= gap < math.inf for gap in gaps):
                raise ValueError
        except ValueError:
            tally["gaps"] += 1
            continue
        tally["retained"] += 1
        observations.add((day, tag, group, label))
    return observations, tally


def reconstruct(events):
    scores = {}
    funnel = Counter()
    for day, tag in sorted({(day, tag) for day, tag, _, _ in events}):
        past = {(d, who, group, label) for d, who, group, label in events if d < day}
        own = {(d, group, label) for d, who, group, label in past if who == tag}
        own_dates = {d for d, _, _ in own}
        if len(own_dates) < 3:
            funnel["history"] += 1
            continue
        units = {group for _, group, _ in own}
        if len(units) != 1:
            funnel["stability"] += 1
            continue
        targets = {(group, label) for d, who, group, label in events if (d, who) == (day, tag)}
        if {group for group, _ in targets} != units:
            funnel["target_agreement"] += 1
            continue
        rosters = {}
        for peer in sorted({who for _, who, _, _ in past if who != tag}):
            activity = {(d, group, label) for d, who, group, label in past if who == peer}
            peer_dates = {d for d, _, _ in activity}
            if len(peer_dates) >= 3 and {group for _, group, _ in activity} == units:
                rosters[peer] = (activity, peer_dates)
        if len(rosters) < 2:
            funnel["roster"] += 1
            continue
        overlap = [len(own_dates & days) for _, days in rosters.values()]
        if all(shared < 2 for shared in overlap):
            funnel["overlap"] += 1
            continue
        weights = [
            Fraction(1 + shared, 2 + len(days))
            for shared, (_, days) in zip(overlap, rosters.values())
        ]
        if max(weights) == min(weights):
            funnel["equal"] += 1
            continue
        pools = [own] + [activity for activity, _ in rosters.values()]
        vocabulary = {label for pool in pools for _, _, label in pool}
        categories = len(vocabulary) + 1
        m = len(rosters)
        type_costs = []
        unseen = 0
        for _, target in sorted(targets):
            known = target in vocabulary
            unseen += not known
            probabilities = [
                Fraction(1 + sum(label == target for _, _, label in pool) * known,
                         categories + len(pool))
                for pool in pools
            ]
            own_prob, *peer_prob = probabilities
            equal_prob = (own_prob + sum(peer_prob) / m) / 2
            exclusive = [
                (own_prob + sum(
                    weight * peer_prob[(position - shift) % m]
                    for position, weight in enumerate(weights)
                ) / sum(weights)) / 2
                for shift in range(m)
            ]
            type_costs.append((
                -math.log(own_prob), -math.log(equal_prob), -math.log(exclusive[0]),
                mean(-math.log(p) for p in exclusive[1:]),
            ))
        funnel["scored"] += 1
        scores[day, tag] = (
            next(iter(units)), len(targets), unseen, tuple(map(mean, zip(*type_costs))),
        )
    return scores, funnel


def close(reference, observed):
    assert len(reference) == len(observed)
    for expected, result in zip(reference, observed):
        assert math.isclose(expected, result, rel_tol=0, abs_tol=1e-12), (expected, result)


def group_losses(scores):
    all_dates = sorted({day for day, _ in scores})
    return {
        day: tuple(map(mean, zip(*(case[3] for key, case in scores.items() if key[0] == day))))
        for day in all_dates
    }


def difference(costs):
    return costs[1] - costs[2], costs[3] - costs[2]


def synthetic(methods):
    priors = [Counter(a=2), Counter(b=2)]
    losses, unseen = methods["forecasts"](Counter(a=1), priors, [Fraction(3), Fraction(1)], {"a", "q"})
    references = [(1 / 2, 1 / 4), (9 / 20, 9 / 40), (1 / 2, 9 / 40), (2 / 5, 9 / 40)]
    close([mean(-math.log(p) for p in expected) for expected in references], losses)
    assert unseen == 1

    first = date(2010, 1, 1)
    days = [first + timedelta(days=k) for k in range(7)]
    schedule = {"0001": (0, 1, 2, 6), "0002": (0, 1, 3), "0003": (2, 4, 5)}
    roster = {
        name: {days[k]: {("clan", "unit", "a" if name == "0001" else name)} for k in indices}
        for name, indices in schedule.items()
    }
    before, _ = methods["cases"](roster)
    roster["0002"][days[6]] = {("clan", "unit", "future")}
    after, _ = methods["cases"](roster)
    focal = [(row[3], row[4], row[5]) for row in before if row[:2] == (days[6], "0001")]
    assert len(focal) == 1
    assert focal == [(row[3], row[4], row[5]) for row in after if row[:2] == (days[6], "0001")]


def check(path):
    methods = runpy.run_path(str(HERE / "score.py"))
    synthetic(methods)
    events, drops = unpack(path)
    scores, funnel = reconstruct(events)
    observed = methods["run"](path)
    for field, expected in (("rows", drops), ("cases", funnel)):
        assert Counter(observed[field]) == expected, (observed[field], expected)

    date_scores = group_losses(scores)
    assert observed["scoring_dates"] == len(date_scores)
    assert observed["years"] == len({day.year for day in date_scores})
    assert observed["units"] == len({case[0] for case in scores.values()})
    assert observed["focal_ids"] == len({name for _, name in scores})
    assert observed["targets"] == sum(case[1] for case in scores.values())
    assert observed["unseen"] == sum(case[2] for case in scores.values())
    if scores:
        averages = tuple(map(mean, zip(*date_scores.values())))
        close(averages, observed["losses"])
        close(difference(averages), observed["gains"])
        for day, costs in date_scores.items():
            record = observed["dates"][day.isoformat()]
            cohort = [case for key, case in scores.items() if key[0] == day]
            assert (record["focal_dates"], record["targets"], record["unseen"]) == (
                len(cohort), sum(case[1] for case in cohort), sum(case[2] for case in cohort),
            )
            close(difference(costs), record["gains"])
            assert record["adverse_or_tied_focal_dates"] == [
                sum(difference(case[3])[g] <= 0 for case in cohort) for g in range(2)
            ]
        for year, gains in observed["without_year"].items():
            remaining = [costs for day, costs in date_scores.items() if day.year != int(year)]
            if remaining:
                close(difference(tuple(map(mean, zip(*remaining)))), gains)
            else:
                assert gains is None
        for unit, gains in observed["without_unit"].items():
            subset = {key: case for key, case in scores.items() if " / ".join(case[0]) != unit}
            remaining = group_losses(subset)
            if remaining:
                close(difference(tuple(map(mean, zip(*remaining.values())))), gains)
            else:
                assert gains is None
    print(f"CHECK PASS | {len(scores)} focal-dates, {len(date_scores)} dates, {observed['verdict']}")
    if "gains" in observed:
        print(json.dumps({"gains": observed["gains"], "targets": observed["targets"]}))


if __name__ == "__main__":
    check(Path(sys.argv[1]))
