"""Replay the frozen disjoint-panel forecast on a private S02 v2 CSV."""
import argparse
import csv
import hashlib
import json
import math
import random
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import date
from statistics import mean, median

SHA = "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"
CLANS = {"FP", "PALI", "PO", "REG", "RI", "SH", "SI"}
SHORT = (4, 5)
LONG = range(7, 11)
MISSING = {"", "#N/A"}


class Groups:
    def __init__(self):
        self.parent = {}

    def root(self, item):
        self.parent.setdefault(item, item)
        while self.parent[item] != item:
            self.parent[item] = self.parent[self.parent[item]]
            item = self.parent[item]
        return item

    def join(self, left, right):
        self.parent[self.root(right)] = self.root(left)


@dataclass
class Case:
    ident: tuple
    cutoff: int
    end: int
    block: int
    clan: str
    x: float
    y: float
    shape: dict

    @property
    def day(self):
        return self.ident[0]

    @property
    def stratum(self):
        return self.ident[1], *self.ident[3:]


def full_date(value, year):
    try:
        day = date.fromisoformat(value)
        if value == day.isoformat() and day.year == int(year):
            return day
    except ValueError:
        pass
    return None


def pattern(gaps):
    logs = list(map(math.log, gaps))
    center = mean(logs)
    return tuple(int(delta > 0.5) - int(delta < -0.5) for delta in (g - center for g in logs))


def read_cases(path, keep_ties):
    graph, years = Groups(), Groups()
    dated = []
    bad_groups = set()
    counts = Counter()
    with open(path, encoding="utf-8-sig", newline="") as inp:
        for raw in csv.DictReader(inp):
            counts["source_rows"] += 1
            row = {k: v.strip() for k, v in raw.items()}
            group = row["grpvar"]
            day = full_date(row["date"], row["year"])
            if group in MISSING or day is None:
                counts["unresolved_date_or_repertoire"] += 1
                if group not in MISSING:
                    bad_groups.add(group)
                continue
            graph.join(("date", day), ("repertoire", group))
            dated.append((day, row))
    ranges = defaultdict(set)
    for day, _ in dated:
        ranges[graph.root(("date", day))].add(day.year)
    for vals in ranges.values():
        for year in vals:
            years.join(min(vals), year)
    year_blocks = {y: min(v for v in years.parent if years.root(v) == years.root(y)) for y in years.parent}
    excluded = {graph.root(("repertoire", group)) for group in bad_groups}
    groups, labels = defaultdict(lambda: defaultdict(list)), defaultdict(set)
    keys, vectors = set(), set()
    for day, row in dated:
        component = graph.root(("date", day))
        if component in excluded:
            counts["linked_unresolved_date"] += 1
            continue
        if row["loc"] in MISSING or row["coda_number"] in MISSING:
            counts["missing_area_or_call_id"] += 1
            continue
        click_count = int(row["nclicks"])
        if click_count not in SHORT and click_count not in LONG:
            counts["outside_count_bands"] += 1
            continue
        try:
            gaps = tuple(float(row[f"ICI{i}"]) for i in range(1, click_count))
        except ValueError:
            gaps = ()
        if not gaps or any(not math.isfinite(v) or v <= 0 for v in gaps):
            counts["invalid_intervals"] += 1
            continue
        key = (day, row["grpvar"], row["coda_number"])
        if key in keys:
            counts["repeated_call_ids"] += 1
            continue
        keys.add(key)
        shape_key = (day, click_count, gaps)
        if not keep_ties and shape_key in vectors:
            counts["equal_vector_exclusions"] += 1
            continue
        vectors.add(shape_key)
        panel = (day, row["loc"], row["grpvar"])
        if row["clan_name"] not in MISSING:
            labels[panel].add(row["clan_name"])
        groups[panel][click_count].append(gaps)
        counts["retained_calls"] += 1
    cases = []
    for panel, bands in sorted(groups.items()):
        day, _, _ = panel
        vals = ranges[graph.root(("date", day))]
        medians = {size: median(math.log(mean(gaps)) for gaps in rows) for size, rows in bands.items()
                   if len(rows) >= 3}
        label_set = labels[panel]
        clan = next(iter(label_set)) if len(label_set) == 1 and label_set <= CLANS else ""
        for c in SHORT:
            if c not in medians:
                continue
            shape = {key: count / len(bands[c]) for key, count in
                     Counter(map(pattern, bands[c])).items()}
            for k in LONG:
                if k in medians:
                    cases.append(Case((*panel, c, k), min(vals), max(vals), year_blocks[day.year],
                                      clan, medians[c], medians[k], shape))
    counts["retained_panels"] = len(groups)
    counts["panels_with_both_bands"] = len({case.ident[:3] for case in cases})
    counts["date_repertoire_components"] = len(ranges)
    counts["unresolved_components"] = len(excluded & ranges.keys())
    return cases, counts


def date_weights(cases):
    totals = Counter(case.day for case in cases)
    return [1 / totals[case.day] for case in cases]


def supported(cases):
    dates = defaultdict(set)
    for case in cases:
        if case.clan:
            dates[case.clan].add(case.day)
    return {clan for clan, ds in dates.items() if len(ds) >= 3 and len({d.year for d in ds}) >= 2}


def average(values, weights):
    return math.fsum(value * weight for value, weight in zip(values, weights)) / math.fsum(weights)


def shape_distance(left, right):
    return math.fsum(abs(left.get(key, 0) - right.get(key, 0)) for key in left.keys() | right.keys()) / 2


def forecast(query, cue_donors, pace_donors):
    classes = sorted(supported(cue_donors) & supported(pace_donors))
    if len(classes) < 2:
        return None
    pace_weights = date_weights(pace_donors)
    mx = average([donor.x for donor in pace_donors], pace_weights)
    my = average([donor.y for donor in pace_donors], pace_weights)
    cov = average([(donor.x - mx) * (donor.y - my) for donor in pace_donors], pace_weights)
    var = average([(donor.x - mx) ** 2 for donor in pace_donors], pace_weights)
    slope = cov / (var + 0.01)
    baseline = my + slope * (query.x - mx)
    residuals = [donor.y - (my + slope * (donor.x - mx)) for donor in pace_donors]
    shape_weights = [weight * math.exp(-8 * shape_distance(query.shape, donor.shape))
                     for donor, weight in zip(pace_donors, pace_weights)]
    direct = baseline + average(residuals, shape_weights)
    cue_weights = date_weights(cue_donors)
    prior, adjustments, probabilities = [], [], []
    for clan in classes:
        hist = Counter()
        cue_weight = 0
        for donor, weight in zip(cue_donors, cue_weights):
            if donor.clan == clan:
                hist.update({key: weight * freq for key, freq in donor.shape.items()})
                cue_weight += weight
        shape = {key: value / cue_weight for key, value in hist.items()}
        prior.append(cue_weight)
        pairs = [(r, w) for donor, r, w in zip(pace_donors, residuals, pace_weights) if donor.clan == clan]
        adjustments.append(average(*zip(*pairs)))
        probabilities.append(cue_weight * math.exp(-8 * shape_distance(query.shape, shape)))
    center = average(adjustments, prior)
    contributions = {clan: (weight / math.fsum(probabilities)) * (delta - center)
                     for clan, weight, delta in zip(classes, probabilities, adjustments)}
    assigned = max(zip(probabilities, classes), key=lambda pair: pair[0])[1]
    archive = baseline + adjustments[classes.index(query.clan)] - center if query.clan in classes else None
    return baseline, baseline + math.fsum(contributions.values()), direct, archive, assigned, contributions


def score(cases):
    histories = defaultdict(list)
    for case in cases:
        histories[case.stratum].append(case)
    primary, parity, refused = [], [], defaultdict(list)
    for query in cases:
        history = [d for d in histories[query.stratum] if d.end < query.cutoff]
        entry = forecast(query, history, history)
        if entry is None:
            reason = "no earlier history" if not history else "under two eligible classes"
            refused[reason].append(query)
            continue
        primary.append((query, entry))
        odd = [d for d in history if d.day.year % 2]
        even = [d for d in history if not d.day.year % 2]
        forward, reverse = forecast(query, odd, even), forecast(query, even, odd)
        if forward and reverse:
            parity.append((query, forward, reverse))
    return primary, parity, refused


def losses(item):
    query, pred = item
    return [abs(query.y - estimate) if estimate is not None else None for estimate in pred[:4]]


def date_means(items, metric):
    groups = defaultdict(list)
    for item in items:
        groups[item[0].day].append(metric(item))
    return {day: mean(values) for day, values in sorted(groups.items())}


def loss_average(items, index):
    return mean(date_means(items, lambda item: losses(item)[index]).values())


def metrics(items):
    if not items:
        return {"cases": 0, "dates": 0, "years": 0, "areas": 0, "blocks": 0}
    return {"cases": len(items), "dates": len({x.day for x, _ in items}),
            "years": len({x.day.year for x, _ in items}), "areas": len({x.ident[1] for x, _ in items}),
            "blocks": len({x.block for x, _ in items}),
            **{key: loss_average(items, i) for i, key in enumerate(("baseline", "clan", "label_free"))}}


def difference(items, first=0, second=1):
    return mean(date_means(items, lambda item: losses(item)[first] - losses(item)[second]).values())


def bootstrap(items, first, second):
    dates = date_means(items, lambda item: losses(item)[first] - losses(item)[second])
    blocks = defaultdict(list)
    block_of = {query.day: query.block for query, _ in items}
    for day, delta in dates.items():
        blocks[block_of[day]].append(delta)
    totals = [(math.fsum(vals), len(vals)) for _, vals in sorted(blocks.items())]
    rng = random.Random(241950)
    draws = []
    for _ in range(10000):
        pick = rng.choices(totals, k=len(totals))
        draws.append(math.fsum(v for v, _ in pick) / sum(n for _, n in pick))
    draws.sort()
    answers = []
    for q in (0.025, 0.975):
        ix = q * (len(draws) - 1)
        left = math.floor(ix)
        answers.append(draws[left] + (ix - left) * (draws[left + 1] - draws[left]))
    return answers


def summarize(cases, counts, primary, parity, refused):
    out = {"row_screen": counts, "candidate_cases": len(cases),
           "candidate_dates": len({x.day for x in cases}),
           "candidate_areas": len({x.ident[1] for x in cases}),
           "coverage": metrics(primary),
           "abstentions": {reason: {"cases": len(qs), "dates": len({q.day for q in qs}),
                                      "areas": len({q.ident[1] for q in qs})}
                           for reason, qs in sorted(refused.items())},
           "parity_cases": len(parity)}
    if not primary:
        out["verdict"] = "inconclusive coverage"
        return out
    out["primary_gain"] = difference(primary)
    out["primary_interval"] = bootstrap(primary, 0, 1)
    out["gain_over_label_free"] = difference(primary, 2, 1)
    out["label_free_interval"] = bootstrap(primary, 2, 1)
    sub = [item for item in primary if item[1][3] is not None]
    out["archive_label_subset"] = metrics(sub)
    if sub:
        out["archive_label_subset"]["archive_label_loss"] = loss_average(sub, 3)
    for field, key in (("by_area", lambda item: item[0].ident[1]),
                       ("by_year", lambda item: item[0].day.year),
                       ("by_count_pair", lambda item: str(item[0].ident[3:])),
                       ("by_inferred_label", lambda item: item[1][4])):
        buckets = defaultdict(list)
        for item in primary:
            buckets[key(item)].append(item)
        out[field] = {group: {"cases": len(bucket), "dates": len({x.day for x, _ in bucket}),
                             "gain": difference(bucket)} for group, bucket in sorted(buckets.items())}
    largest = min(out["by_area"], key=lambda a: (-out["by_area"][a]["cases"], a))
    remainder = [item for item in primary if item[0].ident[1] != largest]
    out["omit_largest_area"] = {"gain": difference(remainder) if remainder else None,
                                "cases_omitted": out["by_area"][largest]["cases"]}
    omitted = []
    for block in sorted({q.block for q, _ in primary}):
        retained = [item for item in primary if item[0].block != block]
        if retained:
            omitted.append(difference(retained))
    out["omit_year_block_gains"] = omitted
    if parity:
        out["parity_odd_cue"] = metrics([(q, f) for q, f, _ in parity])
        out["parity_even_cue"] = metrics([(q, r) for q, _, r in parity])
    deltas = [losses(item)[0] - losses(item)[1] for item in primary]
    out["case_win_tie_loss"] = [sum(d > 1e-12 for d in deltas), sum(abs(d) <= 1e-12 for d in deltas),
                               sum(d < -1e-12 for d in deltas)]
    coverage = out["coverage"]
    low, high = out["primary_interval"]
    if coverage["dates"] < 20 or coverage["blocks"] < 5 or coverage["areas"] < 3:
        verdict = "inconclusive coverage"
    elif high <= 0:
        verdict = "gain contradicted"
    elif (low > 0 and sum(s["gain"] > 0 for s in out["by_area"].values()) >= 2
          and all(d > 0 for d in omitted) and out["omit_largest_area"]["gain"] > 0):
        verdict = "supported on matched archive panel"
    else:
        verdict = "inconclusive gain"
    out["verdict"] = verdict
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source")
    parser.add_argument("--private-cases", help="Optional private predictions, misses, and abstentions JSON")
    args = parser.parse_args()
    with open(args.source, "rb") as file:
        digest = hashlib.file_digest(file, "sha256").hexdigest()
    if digest != SHA:
        raise SystemExit("S02 v2 checksum differs from the plan")
    result = {}
    private = {}
    for name, keep in (("primary", False), ("retain_equal_vectors", True)):
        cases, counts = read_cases(args.source, keep)
        primary, parity, refused = score(cases)
        result[name] = summarize(cases, counts, primary, parity, refused)
        if args.private_cases:
            private[name] = {"scored": [[q.ident, q.y, pred, losses((q, pred))] for q, pred in primary],
                             "abstentions": {reason: [q.ident for q in qs] for reason, qs in refused.items()}}
    if args.private_cases:
        with open(args.private_cases, "w", encoding="utf-8") as file:
            json.dump(private, file, indent=2, default=str)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
