"""Check whether one fitted exposure fraction reproduces whistle counts."""
import argparse
from collections import Counter, defaultdict
import csv
import hashlib
from itertools import chain
import math
from pathlib import Path
import random

SHA = "85ed68d65fccc06bfa125f0a565e8c4743ad9082ac12091b387fe34c350dfe4b"
PAIRS = {"CA": "female pair", "DR": "male pair"}
DRAWS = 10_000


def read_rows(source):
    raw = Path(source).read_bytes()
    if hashlib.sha256(raw).hexdigest() != SHA:
        raise ValueError("Unexpected S2537K file digest")
    rows = csv.DictReader(raw.decode("utf-8-sig").splitlines())
    days = defaultdict(set)
    trial_keys = set()
    eligible = []
    excluded = Counter()
    flags = Counter()
    audit = []
    for row in rows:
        pair = row["pair"]
        day = row["date"]
        trial = row["id"]
        if pair not in PAIRS or not day or (pair, trial) in trial_keys:
            raise ValueError(f"Unexpected identity fields: {pair}, {day}, {trial}")
        trial_keys.add((pair, trial))
        days[pair].add(day)
        outcome = row["outcome"]
        raw_gap = row["time between button press"]
        raw_count = row["numberof whistles"]
        try:
            count = int(raw_count)
        except ValueError:
            count = -1
        try:
            gap = float(raw_gap)
        except ValueError:
            gap = math.nan
        if count >= 0 and row["whistle presence (binary)"] != str(int(count > 0)):
            flags[pair] += 1
        reason = None
        if not math.isfinite(gap) or gap < 0:
            reason = f"missing or invalid gap ({outcome})"
        elif count < 0:
            reason = "missing or invalid whistle count"
        elif outcome not in {"Success", "Failure"}:
            reason = "unknown outcome"
        elif outcome == "Success" and gap > 1:
            reason = "success with gap >1 s"
        elif outcome == "Failure" and gap > 3:
            reason = "failure with gap >3 s"
        elif outcome == "Failure" and gap <= 1 and (pair, trial, gap) != ("DR", "151", 1):
            reason = "failure at or below the success threshold"
        if reason:
            excluded[pair, reason] += 1
            audit.append((pair, trial, reason))
            continue
        delay = int(row["delay_interval"])
        if delay < 0:
            raise ValueError(f"Negative release delay: {pair}, {trial}")
        level = 0 if delay == 0 else 1 if delay <= 5 else 2
        block = (pair, day, row["sess"], row["phase2"], level)
        role = row["delayed dolphin"].strip()
        # At zero delay there is no second release, so role is known to be inapplicable.
        fine = (*block, delay, role if delay else "simultaneous") if role or delay == 0 else None
        eligible.append((pair, trial, block, fine, int(outcome == "Failure"), count))
    return days, eligible, excluded, flags, audit


def matched(rows, key_index=2):
    blocks = defaultdict(lambda: [Counter(), Counter()])
    for row in rows:
        key = row[key_index]
        if key is not None:
            blocks[key][row[4]][row[5]] += 1
    size = 1 + max(row[5] for row in rows) if rows else 1
    by_day = {}
    supported = set()
    unsupported = Counter()
    for block, histograms in sorted(blocks.items()):
        pair, day = block[:2]
        n, m = map(sum, (hist.values() for hist in histograms))
        if not n or not m:
            unsupported[pair, "blocks"] += 1
            unsupported[pair, "successes"] += n
            unsupported[pair, "near misses"] += m
            continue
        supported.add(block)
        acc = by_day.setdefault((pair, day), [[0.0] * size, [0.0] * size, 0, 0, 0])
        weight = n * m / (n + m)
        for side, total in enumerate((n, m)):
            for count, frequency in histograms[side].items():
                acc[side][count] += weight * frequency / total
        acc[2] += n
        acc[3] += m
        acc[4] += 1
    return by_day, supported, unsupported


def fit(days):
    if not days:
        return None
    success, near = ([sum(counts) for counts in zip(*(d[i] for d in days))] for i in (0, 1))
    ps = [n / sum(success) for n in success]
    pn = [n / sum(near) for n in near]
    zero = pn[0] - ps[0]
    if ps[0] == 1.0:
        fraction = None
        predicted = [1.0] + [0.0] * (len(ps) - 1)
    else:
        if zero <= 0.0:
            fraction = 1.0
        elif pn[0] == 1.0:
            fraction = 0.0
        else:
            low, high = 0.0, 1.0
            for _ in range(46):
                midpoint = (low + high) / 2
                implied = sum(p * (1 - midpoint) ** k for k, p in enumerate(ps))
                if implied > pn[0]:
                    low = midpoint
                else:
                    high = midpoint
            fraction = (low + high) / 2
        predicted = [
            sum(ps[k] * math.comb(k, j) * fraction**j * (1 - fraction)**(k - j)
                for k in range(j, len(ps)))
            for j in range(len(ps))
        ]
    observed_one = pn[1] if len(pn) > 1 else 0.0
    predicted_one = predicted[1] if len(predicted) > 1 else 0.0
    return fraction, zero, observed_one - predicted_one, ps, pn, predicted


def percentile(values, p):
    order = sorted(values)
    position = p * (len(order) - 1)
    lower = int(position)
    return order[lower] + (order[math.ceil(position)] - order[lower]) * (position - lower)


def sign(value):
    return (value > 0) - (value < 0)


def number(value):
    return "NA" if value is None else f"{value:.8f}"


def report(pair, all_days, cases, rng):
    data = [cases[pair, day] for day in all_days if (pair, day) in cases]
    fitted = fit(data)
    if fitted is None:
        print(f"{pair}: no matched days")
        return
    fraction, zero, residual, success, near, predicted = fitted
    deleted = [fit(data[:i] + data[i + 1:]) for i in range(len(data))]
    zero_stable = all(d and d[1] < 0 for d in deleted)
    shape_stable = all(d and d[0] is not None and 0 < d[0] < 1 and
                       sign(d[2]) == sign(residual) for d in deleted)
    n, m, blocks = (sum(d[i] for d in data) for i in range(2, 5))
    print(f"REPLAY {pair} {len(data)} {blocks} {n} {m} {number(fraction)} "
          f"{zero:.8f} {residual:.8f} {zero_stable:d} {shape_stable:d}")
    print(f"{PAIRS[pair]}: success and near-miss trials = {n}, {m}; "
          f"matched blocks {blocks}; matched dates {len(data)}/{len(all_days)}.")
    print("    weighted proportions by count (success, near miss, projected near miss)")
    for k, probs in enumerate(zip(success, near, predicted)):
        print(f"    {k:>2}: " + " ".join(f"{v:.8f}" for v in probs))
    print("    mean: " + " ".join(f"{sum(k*p for k,p in enumerate(ps)):.8f}"
                                 for ps in (success, near, predicted)))
    if zero < 0:
        print("    Zero target out of range. q=1 projection shown if identifiable.")
    if fraction is None:
        print("    All matched successes are silent. q is unidentified.")
    dates = [day for day in all_days if (pair, day) in cases]
    print("    day-deletion differences (zero-share contrast, exactly-one residual)")
    for day, value in zip(dates, deleted):
        if value:
            print(f"    {day}: {value[1]-zero:+.8f} {value[2]-residual:+.8f}")
    usable_deletions = [(day, d) for day, d in zip(dates, deleted) if d]
    if usable_deletions:
        for index, label in ((1, "zero"), (2, "exactly one")):
            day, d = max(usable_deletions, key=lambda item: abs(item[1][index] - fitted[index]))
            print(f"    largest {label} deletion change: {day} {d[index]-fitted[index]:+.8f}")
    resamples = []
    for _ in range(DRAWS):
        days = [cases[pair, day] for day in rng.choices(all_days, k=len(all_days))
                if (pair, day) in cases]
        replicate = fit(days)
        if replicate:
            resamples.append(replicate[1:3])
    failed = DRAWS - len(resamples)
    print(f"    unsupported bootstrap draws: {failed}/{DRAWS}")
    if not resamples:
        print("    verdict: unresolved, no supported resamples")
        return
    intervals = [(percentile(values, .00625), percentile(values, .99375))
                 for values in zip(*resamples)]
    for label, (low, high) in zip(("zero contrast", "exactly-one residual"), intervals):
        print(f"    {label} 98.75% interval: [{low:+.8f}, {high:+.8f}]")
    zero_low, zero_high = intervals[0]
    shape_low, shape_high = intervals[1]
    if failed or len(data) < 8:
        verdict = "unresolved, insufficient date coverage"
    elif zero_high < 0 and zero_stable:
        verdict = "zero-share incompatibility"
    elif ((shape_low > 0 or shape_high < 0) and zero_low > 0 and
          fraction is not None and 0 < fraction < 1 and shape_stable):
        verdict = "count-shape incompatibility"
    else:
        verdict = "no incompatibility by the planned rule"
    print(f"    verdict: {verdict}")


def sensitivity(label, by_day):
    print(label)
    for pair in PAIRS:
        days = [values for (p, _), values in by_day.items() if p == pair]
        totals = [sum(d[i] for d in days) for i in range(2, 5)]
        result = fit(days)
        if not result:
            print(f"    {pair}: no support")
            continue
        print(f"    {pair}: dates {len(days)}, success/near/blocks {totals}, "
              f"q {number(result[0])}, zero {result[1]:+.8f}, one {result[2]:+.8f}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source")
    parser.add_argument("--audit", type=Path, help="write private eligibility audit")
    args = parser.parse_args()
    days, eligible, excluded, flags, audit = read_rows(args.source)
    primary, primary_keys, unsupported = matched(eligible)
    for pair in PAIRS:
        print(f"{pair} source exclusions: " +
              ", ".join(f"{reason}={n}" for (p, reason), n in sorted(excluded.items()) if p == pair))
        print(f"{pair} unmatched: " +
              ", ".join(f"{measure}={n}" for (p, measure), n in sorted(unsupported.items()) if p == pair))
        print(f"{pair} count/presence disagreements: {flags[pair]}")
        for day in sorted(days[pair]):
            values = primary.get((pair, day))
            counts = values[2:] if values else [0, 0, 0]
            print(f"    {day}: success {counts[0]}, near {counts[1]}, blocks {counts[2]}")
    rng = random.Random(2537)
    for pair in PAIRS:
        report(pair, sorted(days[pair]), primary, rng)
    without_boundary = [r for r in eligible if r[:2] != ("DR", "151")]
    sensitivity("Without the rounded 1 s failure", matched(without_boundary)[0])
    fine, fine_keys, _ = matched(eligible, 3)
    sensitivity("Exact release delay and second-released identity", fine)
    sensitivity("Coarse blocks on exactly the fine-supported rows",
                matched([r for r in eligible if r[3] in fine_keys])[0])
    if args.audit:
        kept = ((pair, trial, "matched block" if block in primary_keys else "unmatched block")
                for pair, trial, block, *_ in eligible)
        with args.audit.open("w", encoding="utf-8", newline="") as output:
            writer = csv.writer(output)
            writer.writerow(("pair", "trial locator", "eligibility"))
            writer.writerows(sorted(chain(audit, kept)))


if __name__ == "__main__":
    main()
