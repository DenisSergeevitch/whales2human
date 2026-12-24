"""Recover paired archive labels from ten codas using matched historical donors."""
import argparse
from collections import Counter, defaultdict
import csv
from datetime import date
from decimal import Decimal, InvalidOperation
from hashlib import sha256
from itertools import combinations
import json
from math import log, prod
from pathlib import Path
from random import Random


DIGEST = "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"
MISSING = {"", "#N/A", "NA"}
THRESHOLD = Decimal(".002")


def shape(gaps):
    code = 0
    for left, right in zip(gaps[:3], gaps[1:4]):
        code = code * 3 + (0 if 10 * right < 9 * left else 2 if 10 * right > 11 * left else 1)
    return code


def load(path, copies):
    if sha256(path.read_bytes()).hexdigest() != DIGEST:
        raise ValueError("unexpected S02 version")
    groups = defaultdict(list)
    seen = set()
    earlier = defaultdict(list)
    counts = Counter()
    with path.open(encoding="utf-8-sig", newline="") as source:
        for line, row in enumerate(csv.DictReader(source), 2):
            counts["source rows"] += 1
            stamp = row["date"]
            try:
                day = date.fromisoformat(stamp)
                if stamp != day.isoformat() or day.year != int(row["year"]):
                    raise ValueError
            except ValueError:
                counts["invalid or conflicting dates"] += 1
                continue
            key = stamp, row["grpvar"], row["coda_number"]
            if key in seen:
                raise ValueError(f"duplicate key at line {line}")
            seen.add(key)
            feature = None
            try:
                length = int(row["nclicks"])
                if length not in range(5, 11):
                    raise ValueError
                gaps = tuple(Decimal(row[f"ICI{i}"]) for i in range(1, length))
                if not all(gap.is_finite() and gap > 0 for gap in gaps):
                    raise ValueError
            except (ValueError, InvalidOperation):
                counts["ineligible timing rows"] += 1
            else:
                candidates = earlier[stamp, length]
                if not copies and any(
                    all(abs(a - b) < THRESHOLD for a, b in zip(gaps, old))
                    for old in candidates
                ):
                    counts["later near copies"] += 1
                else:
                    candidates.append(gaps)
                    feature = length, shape(gaps)
            groups[key[:2]].append((row["loc"].strip(), row["clan_name"].strip(), line, feature))
    return groups, counts


def prepare(groups, counts):
    donors = defaultdict(lambda: defaultdict(list))
    targets = defaultdict(list)
    for (stamp, group), rows in sorted(groups.items()):
        areas, labels = {r[0] for r in rows}, {r[1] for r in rows}
        features = [(r[2], r[3]) for r in rows if r[3] is not None]
        if not labels - MISSING:
            counts["fully missing groups"] += 1
        elif len(labels) > 1:
            counts["partial or inconsistent groups"] += 1
        else:
            counts["labelled groups"] += 1
        if len(areas) != 1 or areas & MISSING:
            counts["mixed or missing area groups"] += 1
            continue
        if len(labels) != 1 or labels & MISSING or not features:
            continue
        area, clan = next(iter(areas)), next(iter(labels))
        cell = area, int(stamp[:4]), clan
        donors[cell][stamp].extend(feature for _, feature in features)
        targets[cell].append((stamp, group, features))
    return donors, targets


def retained(day, replicate):
    return replicate < 0 or sha256(f"09|{replicate}|{day}".encode()).digest()[-1] % 2 == 0


def fit(dates):
    mass = [0.] * 162
    for features in dates.values():
        weight = 10 / (len(dates) * len(features))
        for length, opening in features:
            mass[(length - 5) * 27 + opening] += weight
    count = [(sum(mass[i:i+27]) + 1) / 16 for i in range(0, 162, 27)]
    joint = [
        (value + 1) * count[i // 27] / (sum(mass[(i // 27)*27:(i // 27+1)*27]) + 27)
        for i, value in enumerate(mass)
    ]
    return count, joint


def model(libraries, area, year, clans, replicate):
    fits = [[], []]
    days = [set(), set()]
    for block in sorted(libraries):
        if block[0] == area or block[1] >= year:
            continue
        pair = [{d: f for d, f in libraries[block].get(c, {}).items() if retained(d, replicate)}
                for c in clans]
        if min(sum(map(len, dates.values())) for dates in pair) < 10:
            continue
        for i, dates in enumerate(pair):
            days[i].update(dates)
            fits[i].append(fit(dates))
    if min(map(len, days)) < 2:
        return None
    pooled = [tuple([sum(values) / len(side) for values in zip(*table)] for table in zip(*side))
              for side in fits]
    return [[log(a / b) for a, b in zip(left, right)] for left, right in zip(*pooled)]


def decision(values, sample):
    scores = [sum(values[0][length - 5] for length, opening in sample),
              sum(values[1][(length - 5)*27 + opening] for length, opening in sample)]
    return [int(s > 1e-12) - int(s < -1e-12) for s in scores]


def weights(cases):
    hierarchy = [Counter(key[:size] for key in {case[:size+1] for case in cases})
                 for size in range(6)]
    return {case: 1 / prod(level[case[:i]] for i, level in enumerate(hierarchy))
            for case in cases}


def assess(donors, targets):
    libraries = defaultdict(dict)
    for (area, year, clan), dates in donors.items():
        libraries[area, year][clan] = dates
    catalogue = defaultdict(list)
    for area, year, clan in targets:
        catalogue[area, year].append(clan)

    predictions = {}
    unsupported = []
    masks = defaultdict(list)
    for (area, year), candidates in sorted(catalogue.items()):
        for clans in combinations(sorted(candidates), 2):
            arms = [targets[area, year, clan] for clan in clans]
            shared = {x[0] for x in arms[0]} & {x[0] for x in arms[1]}
            instances = {}
            for index, arm in enumerate(arms):
                for day, group, features in arm:
                    if day in shared or len(features) < 10:
                        continue
                    selected = sorted(features, key=lambda f: sha256(str(f[0]).encode()).digest())[:10]
                    instances[area, year, clans, clans[index], day, group] = [f for _, f in selected]
            values = model(libraries, area, year, clans, -1)
            if values is None or {case[3] for case in instances} != set(clans):
                unsupported.append([area, year, clans, len(instances), len(shared), values is not None])
                continue
            for case, sample in instances.items():
                predictions[case] = decision(values, sample)
            for replicate in range(64):
                masked = model(libraries, area, year, clans, replicate)
                if masked is None:
                    continue
                for case, sample in instances.items():
                    masks[replicate].append((case, decision(masked, sample)))
    return predictions, masks, unsupported


def credit(case, prediction):
    truth = 1 if case[3] == case[2][0] else -1
    return [0.5 + 0.5 * truth * value for value in prediction]


def day_omissions(predictions):
    gains = {}
    for day in sorted({case[4] for case in predictions}):
        remaining = {case: vote for case, vote in predictions.items() if case[4] != day}
        arms = Counter(case[:3] for case in {key[:4] for key in remaining})
        both = {case: vote for case, vote in remaining.items() if arms[case[:3]] == 2}
        mass = weights(both)
        gains[day] = sum(mass[case] * (scores[1] - scores[0]) for case, vote in both.items()
                         for scores in [credit(case, vote)])
    return gains


def summarize(predictions, masks):
    mass = weights(predictions)
    totals = defaultdict(lambda: [0., 0., 0., 0])
    for case, prediction in predictions.items():
        score = credit(case, prediction)
        values = totals[case[0]]
        for index, value in enumerate((*score, 1.)):
            values[index] += mass[case] * value
        values[3] += 1
    area = {k: (a/c, b/c, n) for k, (a,b,c,n) in sorted(totals.items())}
    if not area:
        return {"areas": {}, "accuracy": None, "mask": []}
    differences = [shape_rate - count for count, shape_rate, _ in area.values()]
    n_area = len(differences)
    rng = Random(922)
    bootstrap = sorted(sum(rng.choices(differences, k=n_area))/n_area for _ in range(2000))
    sensitivity = []
    for replicate in range(64):
        covered = masks.get(replicate, [])
        coverage = sum(mass[case] for case, _ in covered)
        scores = [sum(mass[case] * credit(case, pred)[i] for case, pred in covered)
                  for i in range(2)]
        sensitivity.append([coverage, *[x + (1 - coverage) / 2 for x in scores]])
    return {"areas": area,
            "accuracy": [sum(v[i] for v in area.values()) / n_area for i in range(2)],
            "interval": [bootstrap[49], bootstrap[1949]],
            "omit_area": {k: sum(d for j, d in enumerate(differences) if j != i) / (n_area - 1)
                          for i, k in enumerate(area)} if n_area > 1 else {},
            "mask": sensitivity, "omit_date": day_omissions(predictions)}


def run(args):
    groups, counts = load(args.csv, args.include_copies)
    donors, targets = prepare(groups, counts)
    predictions, masks, unsupported = assess(donors, targets)
    return {"audit": dict(counts), "unsupported": unsupported,
            "summary": summarize(predictions, masks),
            "cases": [[list(case), score] for case, score in sorted(predictions.items())]}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--include-copies", action="store_true")
    args = parser.parse_args()
    args.output.write_text(json.dumps(run(args), indent=2) + "\n", encoding="utf-8")
