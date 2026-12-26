"""Recount S02 cases and losses from the plan without importing the scorer."""
import argparse
import csv
import hashlib
import json
import random
from collections import Counter, defaultdict
from datetime import datetime
from itertools import product
from math import exp, isfinite, log
from statistics import mean, median

EXPECTED = "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"
NAMES = set("FP PALI PO REG RI SH SI".split())
NULL = {"", "#N/A"}
COUNTS = (4, 5, 7, 8, 9, 10)


def components(graph):
    pending = set(graph)
    while pending:
        component = set()
        todo = [pending.pop()]
        while todo:
            node = todo.pop()
            if node in component:
                continue
            component.add(node)
            todo.extend(graph[node] - component)
        pending.difference_update(component)
        yield component


def catalogue(source):
    with open(source, "rb") as file:
        if hashlib.sha256(file.read()).hexdigest() != EXPECTED:
            raise SystemExit("unexpected S02 release")
    network = defaultdict(set)
    samples, bad = [], set()
    with open(source, newline="", encoding="utf-8-sig") as file:
        reader = csv.DictReader(file)
        for raw in reader:
            row = defaultdict(str, {k: v.strip() for k, v in raw.items()})
            day, group = row["date"], row["grpvar"]
            if group in NULL:
                continue
            try:
                day_obj = datetime.strptime(day, "%Y-%m-%d").date()
                if day_obj.isoformat() != day or int(row["year"]) != day_obj.year:
                    raise ValueError
            except ValueError:
                bad.add(group)
                continue
            r = ("R", group)
            d = ("D", day)
            network[r].add(d)
            network[d].add(r)
            samples.append(row)
    allowed = {}
    year_graph = defaultdict(set)
    for component in components(network):
        dates = {value for tag, value in component if tag == "D"}
        years = {int(day[:4]) for day in dates}
        for year in years:
            year_graph[year].update(years)
        if not (bad & {value for tag, value in component if tag == "R"}):
            for day in dates:
                allowed[day] = min(years), max(years)
    blocks = {year: min(cluster) for cluster in components(year_graph) for year in cluster}
    return samples, allowed, blocks


def panels(source, tied):
    samples, allowed, blocks = source
    panels = defaultdict(lambda: defaultdict(list))
    clans = defaultdict(set)
    identifiers, fingerprint = set(), set()
    for row in samples:
        day, place, repertoire, number = [row[f] for f in ("date", "loc", "grpvar", "coda_number")]
        if day not in allowed or {place, number} & NULL:
            continue
        n = int(row["nclicks"])
        if n not in COUNTS:
            continue
        try:
            gaps = tuple(float(row["ICI" + str(i)]) for i in range(1, n))
        except ValueError:
            continue
        if not all(g > 0 and isfinite(g) for g in gaps):
            continue
        mark = day, repertoire, number
        if mark in identifiers:
            continue
        identifiers.add(mark)
        intervals = day, gaps
        if not tied and intervals in fingerprint:
            continue
        fingerprint.add(intervals)
        key = day, place, repertoire
        panels[key][n].append(gaps)
        if row["clan_name"] not in NULL:
            clans[key].add(row["clan_name"])
    cases = {}
    strata = defaultdict(list)
    for key, records in panels.items():
        day, place, repertoire = key
        selected = {n: vals for n, vals in records.items() if len(vals) >= 3}
        tempo = {n: median(log(sum(g) / len(g)) for g in vals) for n, vals in selected.items()}
        for short, long in product((4, 5), (7, 8, 9, 10)):
            if short not in selected or long not in selected:
                continue
            rhythms = []
            for intervals in selected[short]:
                log_scale = sum(map(log, intervals)) / len(intervals)
                normalized = [log(g) - log_scale for g in intervals]
                rhythms.append(tuple(-1 if x < -0.5 else 1 if x > 0.5 else 0 for x in normalized))
            case = day, place, repertoire, short, long
            name = list(clans[key])
            cases[case] = (tempo[short], tempo[long], name[0] if len(name) == 1 else "",
                           {p: n / len(rhythms) for p, n in Counter(rhythms).items()})
            strata[(place, short, long)].append(case)
    return cases, strata


def weighted(values, weights):
    return sum(v * w for v, w in zip(values, weights)) / sum(weights)


def calculate(query, alternatives, panel):
    dates = Counter(key[0] for key in alternatives)
    classes = defaultdict(set)
    for key in alternatives:
        classes[panel[key][2]].add(key[0])
    legal = sorted(clan for clan in classes.keys() & NAMES
                   if len(classes[clan]) >= 3 and len({d[:4] for d in classes[clan]}) >= 2)
    if len(legal) < 2:
        return None
    rows = [(panel[key], 1 / dates[key[0]]) for key in alternatives]
    px = sum(sample[0] * w for sample, w in rows) / len(dates)
    py = sum(sample[1] * w for sample, w in rows) / len(dates)
    xx = sum((sample[0] - px) ** 2 * w for sample, w in rows) / len(dates)
    xy = sum((sample[0] - px) * (sample[1] - py) * w for sample, w in rows) / len(dates)
    beta = xy / (xx + 0.01)
    x, y, observed_label, pattern = panel[query]
    base = py + beta * (x - px)
    def kernel(reference):
        return exp(-4 * sum(abs(pattern.get(key, 0) - reference.get(key, 0))
                            for key in set(pattern) | set(reference)))

    weight, offsets, scores = [], [], []
    residuals, smooth_weights = [], []
    for sample, w in rows:
        residuals.append(sample[1] - py - beta * (sample[0] - px))
        smooth_weights.append(w * kernel(sample[3]))
    for clan in legal:
        indexes = [i for i, (sample, _) in enumerate(rows) if sample[2] == clan]
        mass = sum(rows[i][1] for i in indexes)
        aggregate = defaultdict(float)
        for i in indexes:
            sample, w = rows[i]
            for style, proportion in sample[3].items():
                aggregate[style] += w * proportion / mass
        weight.append(mass)
        offsets.append(sum(residuals[i] * rows[i][1] for i in indexes) / mass)
        scores.append(mass * kernel(aggregate))
    center = weighted(offsets, weight)
    archive = base + offsets[legal.index(observed_label)] - center if observed_label in legal else None
    return y, base, base + weighted(offsets, scores) - center, base + weighted(residuals, smooth_weights), archive


def independently_score(catalog, retain):
    _, time, blocks = catalog
    panel, strata = panels(catalog, retain)
    predictions = {}
    misses = Counter()
    for query in panel:
        day, area, _, short, long = query
        training = [key for key in strata[area, short, long] if time[key[0]][1] < time[day][0]]
        values = calculate(query, training, panel)
        if values is None:
            misses["under two eligible classes" if training else "no earlier history"] += 1
        else:
            predictions[query] = values
    by_date = defaultdict(list)
    for query, (y, base, clan, direct, archive) in predictions.items():
        by_date[query[0]].append((abs(y - base), abs(y - clan), abs(y - direct)))
    result = {"candidate_cases": len(panel), "abstentions": misses, "cases": len(predictions),
              "dates": len(by_date), "areas": len({q[1] for q in predictions}),
              "blocks": len({blocks[int(day[:4])] for day in by_date})}
    if by_date:
        result.update({label: mean(mean(values[i] for values in day) for day in by_date.values())
                       for i, label in enumerate(("baseline", "clan", "label_free"))})
        result["primary_gain"] = result["baseline"] - result["clan"]
        result["primary_interval"] = interval(by_date, blocks, 0)
        result["label_free_interval"] = interval(by_date, blocks, 2)
    return result, predictions


def interval(date_errors, year_blocks, comparator):
    parts = defaultdict(list)
    for day, errors in date_errors.items():
        parts[year_blocks[int(day[:4])]].append(mean(e[comparator] - e[1] for e in errors))
    arrays = [parts[key] for key in sorted(parts)]
    rng = random.Random(241950)
    size = len(arrays)
    estimates = sorted(mean(value for _ in range(size) for value in arrays[int(rng.random() * size)])
                       for _ in range(10000))
    bounds = []
    for percentile in (0.025, 0.975):
        index = percentile * 9999
        left = int(index)
        fraction = index - left
        bounds.append((1 - fraction) * estimates[left] + fraction * estimates[left + 1])
    return bounds

def match(predictions, source_cases):
    other = {tuple(key): [y, *pred[:4]] for key, y, pred, _ in source_cases}
    if predictions.keys() != other.keys():
        raise SystemExit("independent analysis disagrees on case membership")
    max_error = 0
    for key, values in predictions.items():
        for actual, expected in zip(values, other[key]):
            if actual is None or expected is None:
                if actual != expected:
                    raise SystemExit("independent analysis disagrees on archive benchmark eligibility")
                continue
            max_error = max(max_error, abs(actual - expected))
    if max_error > 1e-10:
        raise SystemExit(f"independent forecast disagreement: {max_error}")
    return max_error


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source")
    parser.add_argument("--compare-private-cases")
    args = parser.parse_args()
    reference = None
    if args.compare_private_cases:
        with open(args.compare_private_cases, encoding="utf-8") as file:
            reference = json.load(file)
    catalog = catalogue(args.source)
    result = {}
    for name, retain in (("primary", False), ("retain_equal_vectors", True)):
        summary, predictions = independently_score(catalog, retain)
        if reference is not None:
            summary["max_case_prediction_disagreement"] = match(predictions, reference[name]["scored"])
        result[name] = summary
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
