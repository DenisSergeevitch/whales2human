"""Replay the frozen photo-order comparison using the workbook's raw sheet XML."""

import argparse
from collections import Counter, defaultdict
import csv
from datetime import date, timedelta
import hashlib
from itertools import combinations, groupby
import json
from math import sqrt
from pathlib import Path
import re
from statistics import mean, stdev
import xml.etree.ElementTree as ET
import zipfile

SHA256 = "10b03068bc973250912de0b312e4845053d4be6cf3f2c62ac65d247fe7d1a30f"
NS = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
EPOCH = date(1899, 12, 30)
ADULT = {"A", "AA", "AC", "CA"}
TAIL_CODE = re.compile(r"NNF|ESCF|ESF|NN\dF|SLOWF")
TAIL_PLAIN = {
    "F", "FF", "FFF", "EF", "RDF", "LDF", "DORSAL F", "DORSAL FLUKE",
    "F - DORSAL SIDE", "F- LOB", "F - LOB", "F - NOPIC",
}
KNIFE = "5562"


def normalized(token):
    if re.fullmatch(r"[0-9]+(?:\.0+)?", token):
        return str(int(token.split(".")[0]))
    return token


def load(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA256:
        raise ValueError("unexpected workbook digest")
    with zipfile.ZipFile(path) as workbook:
        shared = [
            "".join(node.text or "" for node in entry.iter(NS + "t"))
            for entry in ET.fromstring(workbook.read("xl/sharedStrings.xml"))
        ]
        sheet = ET.fromstring(workbook.read("xl/worksheets/sheet1.xml"))
        rows = []
        for index, row in enumerate(sheet.iter(NS + "row")):
            values = {}
            for cell in row:
                value = cell.findtext(NS + "v") or ""
                if cell.get("t") == "s" and value:
                    value = shared[int(value)]
                values[re.match(r"[A-Z]+", cell.get("r")).group()] = value.strip()
            if index == 0:
                columns = {name: column for column, name in values.items()}
                continue
            second = round(float(values[columns["DateTime"]]) * 86400)
            cluster = normalized(values.get(columns["Cluster"], ""))
            whale = normalized(values.get(columns["IDN"], ""))
            part = values.get(columns["Part"], "").upper()
            animal_class = values.get(columns["Class"], "").upper()
            rows.append((second, cluster, whale, part, animal_class))
    return sorted(rows, key=lambda row: row[0])


def allowed_day(day):
    observed = EPOCH + timedelta(days=day)
    return (
        (observed.year, observed.month) not in {(2015, 2), (2015, 3)}
        and not date(2010, 2, 3) <= observed <= date(2010, 2, 11)
        and observed != date(2009, 3, 18)
    )


def named(whale):
    return whale.isascii() and whale.isdecimal() and whale != "0"


def adult_fluke(part, animal_class):
    return animal_class in ADULT and (part in TAIL_PLAIN or TAIL_CODE.search(part))


def extract(rows, overlap=False):
    lifetime = defaultdict(Counter)
    day_classes = defaultdict(Counter)
    exact_male = set()
    for second, _, whale, _, animal_class in rows:
        lifetime[whale][animal_class[:1]] += 1
        day_classes[second // 86400, whale][animal_class[:1]] += 1
        if animal_class == "M":
            exact_male.add(whale)

    first_flukes = defaultdict(dict)
    previous = {}
    for second, cluster, whale, part, animal_class in rows:
        if overlap:
            if whale in ("", "0") or not part.startswith("F"):
                continue
            ever_male = whale in exact_male
        else:
            if not named(whale) or not adult_fluke(part, animal_class):
                continue
            seen = lifetime[whale]
            ever_male = seen["M"] > seen["A"] + seen["C"]
        day = second // 86400
        visit = day, whale
        then = previous.get(visit)
        previous[visit] = second
        if then is not None and second - then < 120:
            continue
        classes = day_classes[visit]
        if cluster and not ever_male and classes["C"] <= classes["A"]:
            first_flukes[day, cluster].setdefault(whale, second)

    cohort = {}
    for (day, cluster), visits in first_flukes.items():
        if not overlap and not allowed_day(day):
            continue
        candidates = visits if overlap else set(visits) - {KNIFE}
        for first, second in combinations(sorted(candidates), 2):
            times = visits[first], visits[second]
            if 1 <= abs(times[0] - times[1]) <= 300:
                cohort[day, cluster, first, second] = times
    return cohort, first_flukes


def opportunities(rows):
    dorsal = defaultdict(list)
    raw_fluke = {}
    for second, cluster, whale, part, animal_class in rows:
        day = second // 86400
        if not cluster or not named(whale) or whale == KNIFE or not allowed_day(day):
            continue
        if adult_fluke(part, animal_class):
            raw_fluke.setdefault((day, cluster, whale), second)
        if part in {"LD", "RD"} and animal_class in ADULT:
            dorsal[day, cluster].append((second, whale))

    for (day, cluster), marks in dorsal.items():
        batches = iter(groupby(marks, key=lambda mark: mark[0]))
        opening, first_batch = next(batches)
        first_ids = {whale for _, whale in first_batch}
        if len(first_ids) != 1:
            yield "opening_tie", None
            continue
        first_id = next(iter(first_ids))
        for freeze, marks_at_freeze in batches:
            if freeze - opening > 300:
                break
            newcomers = {whale for _, whale in marks_at_freeze} - {first_id}
            if len(newcomers) > 1:
                yield "freeze_tie", None
                break
            if newcomers:
                second_id = next(iter(newcomers))
                pair = tuple(sorted((first_id, second_id)))
                earliest_fluke = min(raw_fluke.get((day, cluster, whale), float("inf")) for whale in pair)
                status = "pre_fluke" if earliest_fluke <= freeze else "frozen"
                yield status, ((day, cluster, *pair), freeze, first_id)
                break
        else:
            yield "no_second_in_window", None
            continue
        if freeze - opening > 300:
            yield "no_second_in_window", None


def earlier_votes(cohort):
    daily = defaultdict(Counter)
    for (day, _, first, second), (ta, tb) in cohort.items():
        daily[first, second][day] += 1 if ta < tb else -1
    return {
        pair: [(day, (votes > 0) - (votes < 0)) for day, votes in sorted(days.items())]
        for pair, days in daily.items()
    }


def daily_means(cases):
    daily = defaultdict(list)
    for day, _, _, _, _, dorsal_hit, history_hit in cases:
        daily[day].append((dorsal_hit, history_hit))
    return [(mean(a), mean(b)) for a, b in map(zip_hits, daily.values())]


def zip_hits(hits):
    return zip(*hits)


def deletion(cases, dimension):
    if dimension == "date":
        groups = {case[0] for case in cases}
        get_group = lambda case: case[0]
    else:
        groups = {case[2] for case in cases}
        get_group = lambda case: case[2]
    trials = []
    for group in groups:
        retained = [case for case in cases if get_group(case) != group]
        daily = daily_means(retained)
        if daily:
            trials.append((mean(a - b for a, b in daily), len(retained), len(daily)))
    if not trials:
        return None
    return {
        "difference": [min(row[0] for row in trials), max(row[0] for row in trials)],
        "cases": [min(row[1] for row in trials), max(row[1] for row in trials)],
        "dates": [min(row[2] for row in trials), max(row[2] for row in trials)],
    }


def compare(rows):
    cohort, first_flukes = extract(rows)
    overlap, _ = extract(rows, overlap=True)
    baseline = earlier_votes(cohort)
    cascade = Counter()
    cases = []
    private = []
    outcome_coverage = set()
    for status, trigger in opportunities(rows):
        cascade["clusters_with_dorsal"] += 1
        cascade[status] += 1
        if status != "frozen":
            continue
        key, freeze, dorsal_id = trigger
        day, cluster, first, second = key
        pair = first, second
        vote = sum(sign for old_day, sign in baseline.get(pair, ()) if old_day < day)
        if vote:
            cascade["frozen_with_history"] += 1
        if key not in cohort:
            observed = first_flukes.get((day, cluster), {})
            cascade["no_joint_order" if all(w in observed for w in pair) else "missing_eligible_fluke"] += 1
            continue
        outcome_coverage.add(key)
        ta, tb = cohort[key]
        if not (freeze < min(ta, tb) and max(ta, tb) - freeze <= 300):
            cascade["cohort_outside_horizon"] += 1
            continue
        cascade["cohort_in_horizon"] += 1
        if not vote:
            cascade["in_horizon_history_abstention"] += 1
            continue
        history_id = first if vote > 0 else second
        winner = first if ta < tb else second
        hits = int(dorsal_id == winner), int(history_id == winner)
        cases.append((day, cluster, pair, dorsal_id, key in overlap, *hits))
        private.append((day, cluster, first, second, freeze, ta, tb, dorsal_id, history_id, winner, *hits))

    daily = daily_means(cases)
    differences = [a - b for a, b in daily]
    difference = mean(differences) if daily else None
    half_width = 2.262 * stdev(differences) / sqrt(len(daily)) if len(daily) >= 10 else None
    disagreement = [case for case in cases if case[-2] != case[-1]]
    dorsal_dates = defaultdict(lambda: defaultdict(set))
    for day, _, pair, dorsal_id, _, _, _ in cases:
        dorsal_dates[pair][dorsal_id].add(day)
    switched = {
        pair for pair, days in dorsal_dates.items()
        if len(days) == 2 and len(set.union(*days.values())) > 1
    }
    switched_conflicts = [case for case in disagreement if case[2] in switched]
    return {
        "cohort_cases": len(cohort),
        "cohort_dates": len({key[0] for key in cohort}),
        "cohort_clusters": len({key[:2] for key in cohort}),
        "cohort_pairs": len({key[2:] for key in cohort}),
        "cohort_overlap": sum(key in overlap for key in cohort),
        "cohort_without_frozen_dorsal": len(cohort) - len(outcome_coverage),
        "cascade": dict(cascade),
        "scored": len(cases),
        "scored_dates": len(daily),
        "scored_clusters": len({case[:2] for case in cases}),
        "scored_pairs": len(dorsal_dates),
        "scored_overlap": sum(case[4] for case in cases),
        "raw_hits": [sum(case[i] for case in cases) for i in (-2, -1)],
        "date_weighted_hits": [mean(x) for x in zip(*daily)] if daily else None,
        "date_weighted_difference": difference,
        "interval": [difference - half_width, difference + half_width] if half_width is not None else None,
        "disagreements": len(disagreement),
        "disagreement_dates": len({case[0] for case in disagreement}),
        "disagreement_pairs": len({case[2] for case in disagreement}),
        "disagreement_wins": [sum(case[i] for case in disagreement) for i in (-2, -1)],
        "switched_pairs": len(switched),
        "switched_conflicts": len(switched_conflicts),
        "switched_conflict_wins": [sum(case[i] for case in switched_conflicts) for i in (-2, -1)],
        "delete_date": deletion(cases, "date"),
        "delete_pair": deletion(cases, "pair"),
    }, private


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("photos", type=Path)
    parser.add_argument("--private-cases", type=Path)
    args = parser.parse_args()
    results, cases = compare(load(args.photos))
    if args.private_cases:
        with args.private_cases.open("w", encoding="utf-8", newline="") as handle:
            writer = csv.writer(handle)
            writer.writerow([
                "day", "cluster", "lower_id", "higher_id", "freeze_s", "lower_fluke_s",
                "higher_fluke_s", "dorsal_id", "history_id", "first_fluke_id", "dorsal_hit", "history_hit",
            ])
            writer.writerows(cases)
    print(json.dumps(results, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
