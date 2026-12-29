"""Score phase excursions and run the registered lone-train calibration."""

import argparse
from collections import Counter, defaultdict
import csv
from decimal import Decimal
import hashlib
from itertools import accumulate, permutations, product
import json
from math import factorial, sqrt, tanh
from pathlib import Path
from random import Random
from statistics import fmean, median


PINNED = {
    "Multi_male_pop_analysis.csv": "91c07b8798378ca399f3f566ab4828ffa23b46fc8322e89b5a660ebcec73369e",
    "full_dataset_for_linear_regression.csv": "1e23b874afab5f000a32af7793597803187d875afb645924574f9014f95331aa",
    "Moore_et_al_localised_pop_data_for_Proc_B.xlsx": "43ef72e826876e0ba4a49ff9b94926316bf70fab9ed8dbbe02288d2c79e64ffc",
}
SCENARIOS = ("autonomous_shared_tempo", "restoring_phase", "common_phase")


def verify_inputs(folder):
    for name, digest in PINNED.items():
        if hashlib.sha256((folder / name).read_bytes()).hexdigest() != digest:
            raise ValueError(f"Unexpected SHA-256 for {name}")


def read_inputs(folder):
    paired, solo = defaultdict(list), defaultdict(list)
    with (folder / "Multi_male_pop_analysis.csv").open(encoding="utf-8-sig", newline="") as source:
        for row in csv.DictReader(source):
            key = row["Alliance"], int(row["trains"])
            paired[key].append((Decimal(row["male 1"]), Decimal(row["male 2"])))
    with (folder / "full_dataset_for_linear_regression.csv").open(encoding="utf-8-sig", newline="") as source:
        for row in csv.DictReader(source):
            if row["Label"] == "IPI" and row["train"].strip():
                solo[row["train"]].append(Decimal(row["Duration (s)"]))
    trains = [tuple(values) for values in solo.values() if len(values) >= 2]
    if (len(paired), sum(map(len, paired.values()))) != (21, 96):
        raise ValueError("Unexpected paired frame")
    if (len(trains), sum(map(len, trains))) != (279, 2413):
        raise ValueError("Unexpected lone frame")
    usable = [tuple(map(float, values)) for values in trains if all(v.is_finite() and v > 0 for v in values)]
    return list(paired.items()), usable, len(trains) - len(usable)


def cumulative(pairs):
    a, b = zip(*pairs)
    return (0, *accumulate(a)), (0, *accumulate(b))


def interleaves(a, b):
    lower = max(x - y for x, y in zip(a, b))
    upper = min(x - y for x, y in zip(a[1:], b))
    if lower < upper:
        return True
    lower = max(y - x for x, y in zip(a, b))
    upper = min(y - x for x, y in zip(a, b[1:]))
    return lower < upper


def excursion(a, b):
    total = a[-1] + b[-1]
    delta = b[-1] - a[-1]
    squared = sum(((y - x) * total - delta * (x + y)) ** 2 for x, y in zip(a[1:-1], b[1:-1]))
    return round(sqrt(squared / (len(a) - 2)) * (2 * (len(a) - 1)) / total**2, 12)


def index_orders(length, rng):
    left, right = range(length // 2), range(length // 2, length)
    if factorial(len(left)) * factorial(len(right)) <= 512:
        return (a + b for a, b in product(permutations(left), permutations(right)))
    return (tuple(rng.sample(left, len(left)) + rng.sample(right, len(right))) for _ in range(512))


def assess(pairs, rng):
    length = len(pairs)
    row = dict(n=length, status="short", total=0, feasible=0, moving=0.0, ties=0,
               actual=None, comparator=None, retained=None)
    if any(not value.is_finite() or value <= 0 for pair in pairs for value in pair):
        return row | {"status": "invalid"}
    if length < 4:
        return row
    # A common integer unit preserves strict decimal offset comparisons.
    places = max(-v.as_tuple().exponent for pair in pairs for v in pair)
    values = tuple(tuple(int(v.scaleb(places)) for v in pair) for pair in pairs)
    a, b = cumulative(values)
    actual = excursion(a, b)
    if not interleaves(a, b):
        return row | {"status": "no_alternation", "actual": actual}
    retained = []
    total = 0
    for order in index_orders(length, rng):
        total += 1
        a, b = cumulative([values[i] for i in order])
        if interleaves(a, b):
            retained.append(excursion(a, b))
    frequencies = Counter(retained)
    modal_count = max(frequencies.values(), default=0)
    moving = (len(retained) - modal_count) / len(retained) if retained else 0.0
    status = "mobile" if len(retained) >= 2 and 5 * modal_count <= 4 * len(retained) else "immobile"
    return row | dict(status=status, total=total, feasible=len(retained), moving=moving,
                      actual=actual, comparator=median(retained) if retained else None,
                      ties=frequencies[actual], retained=retained)


def grouped_mobile(rows):
    groups = defaultdict(list)
    for row in rows:
        if row["status"] == "mobile":
            groups[row["alliance"]].append(row)
    return groups


def contrast(rows, seed=None):
    groups = grouped_mobile(rows)
    picked = [row for group in groups.values() for row in group]
    if not groups:
        return dict(trains=0, groups=0, intervals=0, actual=None, comparator=None, improvement=None,
                    p=None, null_ties=0)
    actual = fmean(fmean(row["actual"] for row in group) for group in groups.values())
    comparator = fmean(fmean(row["comparator"] for row in group) for group in groups.values())
    p = None
    null_ties = 0
    if seed is not None:
        rng = Random(seed)
        draws = [fmean(fmean(rng.choice(row["retained"]) for row in group)
                       for group in groups.values()) for _ in range(999)]
        observed = round(actual, 12)
        rounded_draws = [round(draw, 12) for draw in draws]
        p = (1 + sum(value <= observed for value in rounded_draws)) / 1000
        null_ties = rounded_draws.count(observed)
    return dict(trains=len(picked), groups=len(groups), intervals=sum(row["n"] for row in picked),
                actual=actual, comparator=comparator, improvement=comparator - actual, p=p,
                null_ties=null_ties)


def supported(result, trains, groups):
    return result["trains"] >= trains and result["groups"] >= groups


def decision(rows, seed):
    result = contrast(rows, seed)
    if not supported(result, 8, 3):
        return "inconclusive", result
    reduced = (contrast([row for row in rows if row["alliance"] != "RR"]),
               contrast([row for row in rows if row["ordinal"] != 14]))
    candidate = (round(result["improvement"], 12) >= 0.05 and result["p"] <= 0.05
                 and all(supported(value, 4, 2) and value["improvement"] > 0 for value in reduced))
    return ("candidate" if candidate else "criterion_failed"), result


def simulated_pairs(windows, sign):
    length = len(windows[0])
    envelope = [0.065 * (1 + sign * 0.25 * (2 * i / (length - 1) - 1)) for i in range(length)]

    def normalize(window):
        weights = [period * value for period, value in zip(envelope, window)]
        scale = sum(envelope) / sum(weights)
        return [value * scale for value in weights]

    baseline = list(zip(*(normalize(window) for window in windows)))
    relative_phase = 0.0
    restored = []
    for a, b in baseline:
        phase = (relative_phase + b - a) / 2
        change = phase - relative_phase
        restored.append(((a + b - change) / 2, (a + b + change) / 2))
        relative_phase = phase

    def common_gaps(window):
        mean = fmean(window)
        jitter = [0.0] + [0.10 * fmean(envelope) * tanh(value / mean - 1.0) for value in window]
        return [period + late - early for period, early, late in zip(envelope, jitter, jitter[1:])]

    common = list(zip(*(common_gaps(window) for window in windows)))
    return [[tuple(Decimal(f"{value:.12f}") for value in pair) for pair in data]
            for data in (baseline, restored, common)]


def calibrate(frame, donors, cases):
    rng = Random(252603)
    lengths = {len(pairs) for _, pairs in frame if len(pairs) >= 4}
    eligible = {n: [index for index, values in enumerate(donors) if len(values) >= n] for n in lengths}
    used = Counter()
    outcomes = {name: Counter() for name in SCENARIOS}
    panel_improvements = defaultdict(list)
    for panel in range(200):
        panel_rows = {name: [] for name in SCENARIOS}
        for slot, ((alliance, _), pairs) in enumerate(frame):
            length = len(pairs)
            if length < 4 or len(eligible[length]) < 2:
                status = "short" if length < 4 else "no_donors"
                for name in SCENARIOS:
                    outcomes[name][status] += 1
                    cases[name][status][panel].append(slot + 1)
                continue
            donor_indices = rng.sample(eligible[length], 2)
            used.update(donor_indices)
            windows = []
            for index in donor_indices:
                donor = donors[index]
                start = rng.randrange(len(donor) - length + 1)
                windows.append(donor[start:start + length])
            samples = simulated_pairs(windows, rng.choice((-1, 1)))
            for name, sample in zip(SCENARIOS, samples):
                row = assess(sample, Random(252604 + 100 * panel + slot))
                row.update(alliance=alliance, ordinal=slot + 1)
                panel_rows[name].append(row)
                tally = outcomes[name]
                tally[row["status"]] += 1
                tally["eligible_ipis"] += row["n"] * (row["status"] == "mobile")
                tally["exact_ties"] += row["ties"]
                tally["slots_with_exact_ties"] += row["ties"] > 0
                if row["status"] != "mobile":
                    cases[name][row["status"]][panel].append(slot + 1)
        for name, rows in panel_rows.items():
            verdict, result = decision(rows, 272604 + panel)
            outcomes[name][verdict] += 1
            if verdict != "inconclusive":
                panel_improvements[name].append(result["improvement"])
                outcomes[name]["passes_effect_alone"] += round(result["improvement"], 12) >= 0.05
                outcomes[name]["passes_tail_alone"] += result["p"] <= 0.05
            outcomes[name]["null_ties"] += result["null_ties"]
            if verdict != "candidate":
                cases[name][verdict][panel].extend(row["ordinal"] for row in rows if row["status"] == "mobile")
    return dict(donor_occurrences=sum(used.values()), unique_donors=len(used),
                repeat_occurrences=sum(used.values()) - len(used), eligible_donors_by_length={
                    n: len(indices) for n, indices in sorted(eligible.items())
                }, scenarios={name: dict(counts) | {
                    "scorable_panels": len(panel_improvements[name]),
                    "median_improvement": median(panel_improvements[name]) if panel_improvements[name] else None,
                } for name, counts in outcomes.items()})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", type=Path)
    parser.add_argument("--cases", type=Path)
    args = parser.parse_args()
    verify_inputs(args.data)
    frame, donors, invalid_donors = read_inputs(args.data)
    real_rng = Random(252601)
    rows = []
    for ordinal, ((alliance, train), pairs) in enumerate(frame, 1):
        row = assess(pairs, real_rng)
        rows.append(row | dict(ordinal=ordinal, train=train, alliance=alliance))
    verdict, overall = decision(rows, 252602)
    exclusions = {status: dict(trains=count, intervals=sum(row["n"] for row in rows if row["status"] == status))
                  for status, count in sorted(Counter(row["status"] for row in rows).items())}
    by_alliance, dropping = {}, {}
    for alliance in dict.fromkeys(row["alliance"] for row in rows):
        by_alliance[alliance] = contrast([row for row in rows if row["alliance"] == alliance], 252602)
        dropping[alliance] = contrast([row for row in rows if row["alliance"] != alliance], 252602)
    calibration_cases = {name: defaultdict(lambda: defaultdict(list)) for name in SCENARIOS}
    calibration = calibrate(frame, donors, calibration_cases)
    mobile = [row for row in rows if row["status"] == "mobile"]
    print(json.dumps(dict(
        frame=dict(trains=len(rows), intervals=sum(row["n"] for row in rows),
                   feasible_trains=sum(row["status"] in ("mobile", "immobile") for row in rows),
                   feasible_intervals=sum(row["n"] for row in rows if row["status"] in ("mobile", "immobile")),
                   eligible_reference_orders=sum(row["feasible"] for row in mobile),
                   attempted_reference_orders=sum(row["total"] for row in mobile),
                   moving_fraction_range=[min(row["moving"] for row in mobile),
                                          max(row["moving"] for row in mobile)] if mobile else None),
        verdict=verdict, overall=overall, coverage=exclusions,
        by_alliance=by_alliance, dropping_alliance=dropping,
        dropping_train_14=contrast([row for row in rows if row["ordinal"] != 14], 252602),
        invalid_donors=invalid_donors, calibration=calibration), indent=2))
    if args.cases:
        args.cases.write_text(json.dumps(dict(trains=rows, calibration_misses=calibration_cases), indent=2) + "\n",
                              encoding="utf-8")


if __name__ == "__main__":
    main()
