"""Frozen cross-pair comparison on the S2537K trial table."""
import argparse
from collections import Counter, defaultdict
import csv
import hashlib
from itertools import product
import json
import math
from pathlib import Path
import random

SHA = "85ed68d65fccc06bfa125f0a565e8c4743ad9082ac12091b387fe34c350dfe4b"
PAIRS = ("CA", "DR")
ROUNDED = ("DR", "151")
PENALTY = 0.01
DRAWS = 2000


def read(path):
    data = Path(path).read_bytes()
    if hashlib.sha256(data).hexdigest() != SHA:
        raise ValueError("Unexpected S2537K input digest")
    rows = list(csv.DictReader(data.decode("utf-8-sig").splitlines()))
    keys = set()
    for row in rows:
        key = row["pair"], row["id"]
        if key in keys:
            raise ValueError(f"Duplicate key {key}")
        keys.add(key)
    return rows


def prepare(raw, mode, support=None):
    blocks = defaultdict(lambda: ([], []))
    cases = {}
    flags = Counter()
    eligible = []
    for row in raw:
        pair, trial, day, session = (row[key] for key in ("pair", "id", "date", "sess"))
        key = pair, trial
        outcome = row["outcome"]
        role = row["delayed dolphin"].strip()
        try:
            phase = int(row["phase2"])
        except ValueError:
            phase = -1
        try:
            delay = int(row["delay_interval"])
        except ValueError:
            delay = -1
        try:
            count = int(row["numberof whistles"])
        except ValueError:
            count = -1
        try:
            gap = float(row["time between button press"])
        except ValueError:
            gap = math.nan
        if count >= 0 and row["whistle presence (binary)"] != str(int(count > 0)):
            flags[pair] += 1
        reason = None
        if pair not in PAIRS or not trial or not day or not session:
            reason = "invalid trial context"
        elif outcome not in ("Success", "Failure"):
            reason = "unknown outcome"
        elif not 0 <= phase <= 4:
            reason = "phase outside 0–4"
        elif not 0 <= delay <= 20:
            reason = "delay outside 0–20"
        elif delay and not role:
            reason = "missing delayed dolphin"
        elif count < 0:
            reason = "invalid whistle count"
        elif mode != "all":
            if not math.isfinite(gap) or gap < 0:
                reason = "missing or invalid gap"
            elif outcome == "Success" and gap > 1:
                reason = "success gap above 1 s"
            elif outcome == "Failure" and not (
                1 < gap <= 3 or (mode == "near" and key == ROUNDED and gap == 1)
            ):
                reason = "failure outside near-miss rule"
        if reason:
            cases[key] = reason
        else:
            block = pair, day, session, phase, delay, role if delay else ""
            eligible.append((block, key, count, int(outcome == "Failure")))

    if support is None:
        by_pair = {
            pair: {block[3:5] for block, *_ in eligible if block[0] == pair}
            for pair in PAIRS
        }
        support = by_pair["CA"] & by_pair["DR"]
    for block, key, count, failure in eligible:
        if block[3:5] not in support:
            cases[key] = "phase and delay outside common support"
        else:
            blocks[block][failure].append((key, count))

    by_day = {pair: defaultdict(list) for pair in PAIRS}
    coverage = {pair: Counter() for pair in PAIRS}
    comparisons = {}
    for block, (successes, failures) in sorted(blocks.items()):
        pair, day = block[:2]
        counts = coverage[pair]
        counts["common_blocks"] += 1
        counts["common_rows"] += len(successes) + len(failures)
        if not successes or not failures:
            for key, _ in successes + failures:
                cases[key] = "block with one endpoint"
            continue
        counts["blocks"] += 1
        counts["successes"] += len(successes)
        counts["failures"] += len(failures)
        full = Counter()
        positive = Counter()
        for (win, high), (lose, low) in product(successes, failures):
            feature = difference(high, low)
            full[feature] += 1
            if high and low:
                positive[feature] += 1
            comparisons[win, lose] = feature
        for key, _ in successes + failures:
            cases[key] = "scored"
        counts["comparisons"] += sum(full.values())
        counts["positive_comparisons"] += sum(positive.values())
        counts["different_positive_counts"] += sum(n for (_, dose), n in positive.items() if dose)
        by_day[pair][day].append((full, positive))

    for pair in PAIRS:
        counts = coverage[pair]
        counts["days"] = len(by_day[pair])
        counts["dose_days"] = sum(
            any(dose for _, positive in daily for _, dose in positive)
            for daily in by_day[pair].values()
        )
        counts["flag_disagreements"] = flags[pair]
        counts["row_dispositions"] = dict(Counter(value for key, value in cases.items() if key[0] == pair))
    return support, by_day, coverage, cases, comparisons


def difference(success_count, failure_count):
    success_dose = math.log((1 + success_count) / 2) if success_count else 0.0
    failure_dose = math.log((1 + failure_count) / 2) if failure_count else 0.0
    return int(success_count > 0) - int(failure_count > 0), success_dose - failure_dose


def distribution(daily, column):
    out = Counter()
    for block in daily:
        frequencies = block[column]
        total = sum(frequencies.values())
        if total:
            out.update({feature: n / total for feature, n in frequencies.items()})
    blocks = sum(bool(block[column]) for block in daily)
    return {feature: weight / blocks for feature, weight in out.items()}


def combine(days):
    totals = Counter()
    for day in days:
        totals.update(day)
    return [(feature, weight / len(days)) for feature, weight in totals.items()]


def margin(beta, feature):
    return sum(b * x for b, x in zip(beta, feature))


def logistic_loss(value):
    return max(0.0, -value) + math.log1p(math.exp(-abs(value)))


def loss(beta, data):
    return math.fsum(w * logistic_loss(margin(beta, x)) for x, w in data)


def fit(data, dim):
    beta = (0.0,) * dim
    for _ in range(100):
        gradient = [PENALTY * b for b in beta]
        h00 = PENALTY
        h01 = 0.0
        h11 = PENALTY
        for feature, weight in data:
            x, y = feature
            tail = 1.0 / (1.0 + math.exp(margin(beta, feature)))
            curvature = weight * tail * (1 - tail)
            gradient[0] -= weight * x * tail
            h00 += curvature * x * x
            if dim == 2:
                gradient[1] -= weight * y * tail
                h01 += curvature * x * y
                h11 += curvature * y * y
        if max(map(abs, gradient)) < 1e-8:
            return beta
        if dim == 1:
            step = (gradient[0] / h00,)
        else:
            g0, g1 = gradient
            det = h00 * h11 - h01 * h01
            step = ((h11 * g0 - h01 * g1) / det, (h00 * g1 - h01 * g0) / det)
        previous = loss(beta, data) + PENALTY / 2 * sum(b * b for b in beta)
        for shrink in range(50):
            trial = tuple(b - d * 0.5**shrink for b, d in zip(beta, step))
            objective = loss(trial, data) + PENALTY / 2 * sum(b * b for b in trial)
            if objective <= previous + 1e-15:
                beta = trial
                break
        else:
            raise ArithmeticError("Newton backtracking failed")
    raise ArithmeticError("Newton fit did not converge")


def evaluation(donor_days, target_days, target_positive=()):
    if not donor_days or not target_days:
        return None
    train = combine(donor_days)
    test = combine(target_days)
    binary = fit(train, 1)
    dose = fit(train, 2)
    baseline_loss = loss(binary, test)
    count_loss = loss(dose, test)
    pos_gain = None
    if target_positive:
        positive_test = combine(target_positive)
        pos_gain = loss(binary, positive_test) - loss(dose, positive_test)
    return {
        "presence_beta": binary, "count_beta": dose, "presence_loss": baseline_loss,
        "count_loss": count_loss, "gain": baseline_loss - count_loss,
        "presence_gain": math.log(2) - baseline_loss, "both_whistled_gain": pos_gain,
    }


def percentile(values, probability):
    if not values:
        return None
    values = sorted(values)
    rank = (len(values) - 1) * probability
    floor = int(rank)
    return values[floor] + (rank - floor) * (values[math.ceil(rank)] - values[floor])


def bootstrap(days):
    rng = random.Random(2537)
    gains = {pair: [] for pair in PAIRS}
    failures = {pair: 0 for pair in PAIRS}
    for _ in range(DRAWS):
        draws = {
            pair: [rng.choice(list(days[pair].values())) for _ in range(len(days[pair]))]
            for pair in PAIRS
        }
        for donor, target in (PAIRS, PAIRS[::-1]):
            try:
                result = evaluation(draws[donor], draws[target])
            except ArithmeticError:
                result = None
            if result is None:
                failures[target] += 1
            else:
                gains[target].append(result["gain"])
    return {pair: {
        "failed_draws": failures[pair],
        "interval": [percentile(gains[pair], p) for p in (0.0125, 0.9875)],
    } for pair in PAIRS}


def analyze(dataset, with_bootstrap):
    support, by_day, coverage, cases, comparisons = dataset
    days = {
        pair: {day: distribution(blocks, 0) for day, blocks in sorted(by_day[pair].items())}
        for pair in PAIRS
    }
    positive = {
        pair: [dist for blocks in by_day[pair].values() if (dist := distribution(blocks, 1))]
        for pair in PAIRS
    }
    directions = {}
    misses = []
    for donor, target in (PAIRS, PAIRS[::-1]):
        result = evaluation(list(days[donor].values()), list(days[target].values()), positive[target])
        if result is None:
            directions[f"{donor}->{target}"] = None
            continue
        ranks = Counter()
        for (win, lose), feature in sorted(comparisons.items()):
            if win[0] != target:
                continue
            labels = []
            for key in ("presence_beta", "count_beta"):
                score = margin(result[key], feature)
                label = "tie" if score == 0 else "miss" if score < 0 else "hit"
                ranks[f"{key}:{label}"] += 1
                labels.append(label)
            if labels != ["hit", "hit"]:
                misses.append([target, win[1], lose[1], *labels])
        result["comparison_ranks"] = dict(ranks)
        directions[f"{donor}->{target}"] = result

    if with_bootstrap:
        intervals = bootstrap(days)
        gate = all(row["days"] >= 6 and row["dose_days"] >= 3 for row in coverage.values())
        for donor, target in (PAIRS, PAIRS[::-1]):
            result = directions[f"{donor}->{target}"]
            if result is None:
                continue
            omissions = []
            for omit_pair in PAIRS:
                for omit_day in days[omit_pair]:
                    samples = {
                        pair: [features for day, features in days[pair].items()
                               if (pair, day) != (omit_pair, omit_day)]
                        for pair in PAIRS
                    }
                    omitted = evaluation(samples[donor], samples[target])
                    omissions.append([omit_pair, omit_day, omitted["gain"] if omitted else None])
            supported = [gain for _, _, gain in omissions if gain is not None]
            result.update(intervals[target])
            result["eligible_for_verdict"] = gate
            result["omissions"] = omissions
            result["omission_range"] = [min(supported), max(supported)] if supported else None
            result["verdict"] = "insufficient coverage" if not gate else "unresolved"
            lo, hi = result["interval"]
            if gate and not result["failed_draws"] and len(supported) == len(omissions) and supported:
                if lo > 0 and min(supported) > 0:
                    result["verdict"] = "supports gain"
                elif hi <= 0 and max(supported) <= 0:
                    result["verdict"] = "fails positive gain"
    public = {"support": sorted(support), "coverage": coverage, "directions": directions}
    private = {
        "rows": [[*key, reason] for key, reason in sorted(cases.items())],
        "misses_and_ties": misses,
    }
    return public, private


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv")
    parser.add_argument("--cases", type=Path)
    args = parser.parse_args()
    rows = read(args.csv)
    near = prepare(rows, "near")
    public = {}
    private = {}
    for mode, dataset in (
        ("near", near), ("all", prepare(rows, "all")), ("drop_rounded", prepare(rows, "drop", near[0])),
    ):
        public[mode], private[mode] = analyze(dataset, mode == "near")
    print(json.dumps(public, ensure_ascii=False, indent=2, sort_keys=True))
    if args.cases:
        args.cases.write_text(json.dumps(private, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
