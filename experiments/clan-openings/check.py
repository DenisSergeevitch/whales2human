"""Recount label decisions with probability products and nested direct averages."""
import argparse
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import combinations
import json
from math import prod
from pathlib import Path
from random import Random
from runpy import run_path
from statistics import mean


def table(pile):
    weighted = Counter()
    for day in pile:
        frequency = Counter(day)
        for feature, count in frequency.items():
            weighted[feature] += 10 * count / (len(pile) * len(day))
    result = {}
    for n in range(5, 11):
        marginal = sum(weighted[n, s] for s in range(27))
        result[n] = (marginal + 1) / 16
        for s in range(27):
            result[n, s] = (weighted[n, s] + 1) / (marginal + 27) * result[n]
    return result


def fit_all(survey, plans, replicate):
    fitted = {}
    for place, year, clan in plans:
        by_day = survey[place, year, clan]
        kept = [d for d in by_day if replicate is None or
                int(sha256(f"09|{replicate}|{d}".encode()).hexdigest(), 16) % 2 == 0]
        batches = [by_day[d] for d in kept]
        if sum(map(len, batches)) >= 10:
            fitted[place, year, clan] = table(batches), set(kept)
    return fitted


def pools(reference, context, pair):
    place, year = context
    blocks = [{(p, y) for p, y, clan in reference if clan == arm and p != place and y < year}
              for arm in pair]
    usable = sorted(blocks[0] & blocks[1])
    tables = []
    for arm in pair:
        archive = [reference[p, y, arm] for p, y in usable]
        if len(set().union(*(days for _, days in archive))) < 2:
            return None
        tables.append({feature: mean(t[feature] for t, _ in archive) for feature in archive[0][0]})
    return tables


def outputs(tables, fixed, truth):
    scores = []
    for feature_list in ([n for n, _ in fixed], fixed):
        ratio = prod(tables[0][f] / tables[1][f] for f in feature_list)
        pick = 0 if ratio > 1 + 1e-12 else 1 if ratio < 1 - 1e-12 else None
        scores.append(0.5 if pick is None else float(pick == truth))
    return scores


def nested(cases):
    stage = cases
    for _ in range(5):
        parent = defaultdict(list)
        for key, values in stage.items():
            parent[key[:-1]].append(values)
        stage = {key: list(map(mean, zip(*values))) for key, values in parent.items()}
    return stage


def day_omissions(full):
    result = {}
    for day in sorted({case[4] for case in full}):
        retained = {case: values for case, values in full.items() if case[4] != day}
        coverage = defaultdict(set)
        for case in retained:
            coverage[case[:3]].add(case[3])
        areas = nested({k: v for k, v in retained.items() if len(coverage[k[:3]]) == 2})
        result[day] = mean(v[1] - v[0] for v in areas.values()) if areas else 0.
    return result


def run(args):
    load = run_path(str(Path(__file__).with_name("score.py")))["load"]
    groups, counts = load(args.csv, args.include_copies)
    survey = defaultdict(lambda: defaultdict(list))
    usable = defaultdict(dict)
    for (day, group), rows in groups.items():
        keys = {(entry[0], entry[1]) for entry in rows}
        if len(keys) != 1:
            continue
        place, clan = next(iter(keys))
        if place in {"", "#N/A", "NA"} or clan in {"", "#N/A", "NA"}:
            continue
        year = int(day[:4])
        features = {line: feature for _, _, line, feature in rows if feature is not None}
        if features:
            survey[place, year, clan][day].extend(features.values())
            usable[place, year, clan][day, group] = features
    pairs = defaultdict(list)
    for place, year, clan in survey:
        pairs[place, year].append(clan)
    plans = sorted(survey)
    whole = fit_all(survey, plans, None)
    candidates = {}
    for (place, year), clans in pairs.items():
        for pair in combinations(sorted(clans), 2):
            left, right = [usable[place, year, clan] for clan in pair]
            collision = {day for day, _ in left} & {day for day, _ in right}
            samples = []
            for arm in (left, right):
                samples.append({
                    (day, group): [features[line] for line in sorted(
                        features, key=lambda line: sha256(str(line).encode()).hexdigest())[:10]]
                    for (day, group), features in arm.items() if day not in collision and len(features) >= 10
                })
            if all(samples) and pools(whole, (place, year), pair):
                candidates[place, year, pair] = samples

    def classify(reference):
        cases = {}
        for (place, year, pair), samples in candidates.items():
            tables = pools(reference, (place, year), pair)
            for truth, arm in enumerate(samples):
                for (day, group), fixed in arm.items():
                    cases[place, year, pair, pair[truth], day, group] = (
                        [*outputs(tables, fixed, truth), 1.] if tables else [0.5, 0.5, 0.]
                    )
        return cases

    full = classify(whole)
    areas = nested(full)
    differences = [v[1] - v[0] for _, v in sorted(areas.items())]
    rng = Random(922)
    draws = sorted(mean(rng.choices(differences, k=len(differences))) for _ in range(2000)) if areas else []
    masks = []
    for replicate in range(64) if areas else []:
        result = nested(classify(fit_all(survey, plans, replicate)))
        count_rate, shape_rate, coverage = map(mean, zip(*result.values()))
        masks.append([coverage, count_rate, shape_rate])
    return {"areas": {key[0]: values for key, values in sorted(areas.items())},
            "accuracy": list(map(mean, zip(*areas.values())))[:2] if areas else None,
            "interval": [draws[49], draws[1949]] if areas else [],
            "omit_area": {key[0]: mean(d for j, d in enumerate(differences) if j != i)
                          for i, key in enumerate(sorted(areas))} if len(areas) > 1 else {},
            "mask": masks, "omit_date": day_omissions(full),
            "cases": [[list(case), values[:2]] for case, values in sorted(full.items())],
            "audit": dict(counts)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--include-copies", action="store_true")
    args = parser.parse_args()
    args.output.write_text(json.dumps(run(args), indent=2) + "\n", encoding="utf-8")
