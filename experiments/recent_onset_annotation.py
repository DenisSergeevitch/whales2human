'''T-866 follow-up. See recent-onset-annotation-plan.md.'''
import argparse
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
import csv
from decimal import Decimal, InvalidOperation, getcontext
import hashlib
import io
import json
import math
import os
from pathlib import Path
import random
from statistics import mean

for variable in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"):
    os.environ[variable] = "1"
import numpy as np
from scipy.optimize import minimize
from scipy.special import expit

getcontext().prec = 50
QUARTER = Decimal(".25")
HALF = Decimal(".5")
DATE_TAGS = {
    "2014-04-16": "106a 106b", "2014-04-24": "114a 114b",
    "2014-04-29": "119a 119b", "2015-03-02": "061b",
    "2015-03-19": "078a 078b 078c", "2015-03-26": "085a",
    "2015-03-31": "090a 090b", "2015-04-01": "091a 091b",
    "2015-04-07": "097a", "2015-04-10": "100a 100b",
    "2016-04-24": "115b", "2016-05-13": "134a",
}
DATE = {"sw" + tag: date for date, tags in DATE_TAGS.items() for tag in tags.split()}
HASHES = (
    "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2",
    "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
)


def decimal(text):
    try:
        value = Decimal(text)
    except InvalidOperation:
        return None
    return value if value.is_finite() else None


def positive_integer(text):
    value = decimal(text)
    return int(value) if value is not None and value > 0 and value % 1 == 0 else None


def read(path, side, counts):
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != HASHES[side]:
        raise ValueError(f"Input {side + 1} failed SHA-256 verification")
    result = defaultdict(lambda: defaultdict(list))
    for number, row in enumerate(csv.DictReader(io.StringIO(raw.decode("utf-8"))), 2):
        rec = row["REC"]
        tag = rec[:6]
        start = decimal(row["TsTo"])
        if tag not in DATE or (side == 1 and tag != row["Tag"]):
            counts[f"source {side + 1}: outside tag scope"] += 1
        elif start is None or start < 0:
            counts[f"source {side + 1}: invalid start"] += 1
        else:
            result[rec][start].append((number, row))
    return result


def clock_rows(first, second, counts):
    lo = max(min(first), min(second))
    hi = min(max(first), max(second))
    keys = sorted(t for t in first.keys() | second.keys() if lo <= t <= hi)
    counts["outside common marked spans"] += sum(
        len(rows) for stream in (first, second) for t, rows in stream.items()
        if t < lo or t > hi
    )
    s01 = {t: positive_integer(first[t][0][1]["Whale"]) for t in keys if len(first.get(t, ())) == 1}
    s19 = {t: decimal(second[t][0][1]["Focal"]) for t in keys if len(second.get(t, ())) == 1}
    pairs = s01.keys() & s19.keys()
    counts["shared singleton keys"] += len(pairs)
    calibration = [t for t in keys if t in pairs and s19[t] == 1][:2]
    if len(calibration) < 2:
        counts["REC: insufficient calibration anchors"] += 1
        return None
    first_time, ready = calibration
    role = s01[first_time]
    if role is None or s01[ready] != role or any(
        t <= ready and s01[t] == role and s19[t] == 0 for t in pairs
    ):
        counts["REC: inconsistent calibration"] += 1
        return None

    wearer, alternate, reference, disputed = [], [], [], []
    for t in keys:
        if len(first.get(t, ())) > 1 or len(second.get(t, ())) > 1:
            disputed.append(t)
            counts["disputed: tied key"] += 1
        elif t in pairs and s01[t] == role and s19[t] == 1:
            wearer.append(t)
        elif t in pairs and s01[t] not in (None, role) and s19[t] == 0:
            alternate.append(t)
            reference.append(t)
        elif t not in pairs and ((t in s01 and s01[t] not in (None, role))
                                 or (t in s19 and s19[t] == 0)):
            (alternate if t in s01 else reference).append(t)
            counts["unmatched S01 cue" if t in s01 else "unmatched S19A cue"] += 1
        else:
            disputed.append(t)
            counts["disputed: role or unmatched wearer"] += 1
    return ready, wearer, disputed, alternate, reference


def duration(row):
    count = positive_integer(row["nClicks"])
    if count is None or count < 2 or count > 41:
        return None
    gaps = [decimal(row[f"ICI{i}"]) for i in range(1, count)]
    if any(g is None or g <= 0 for g in gaps):
        return None
    return count, sum(gaps)


def intervals(stream, t, width, offset=Decimal(0)):
    return (bisect_left(stream, t - width - offset),
            bisect_left(stream, min(t, t - offset)))


def between(keys, p, q):
    return bisect_left(keys, p) < bisect_right(keys, q)


def build(s01_path, s19_path):
    counts = Counter()
    s01, s19 = read(s01_path, 0, counts), read(s19_path, 1, counts)
    common_recs = sorted(s01.keys() & s19.keys())
    counts["shared RECs"] = len(common_recs)
    counts["rows outside shared RECs"] = sum(
        len(rows) for view in (s01, s19) for rec in view.keys() - set(common_recs)
        for rows in view[rec].values()
    )
    gaps, records, bins = [], {}, []
    for rec in common_recs:
        match = clock_rows(s01[rec], s19[rec], counts)
        if match is None:
            continue
        ready, wearer, disputed, alternate, reference = match
        records[rec] = (alternate, reference)
        durations = {t: duration(s19[rec][t][0][1]) for t in wearer}
        for k, (p, q) in enumerate(zip(wearer, wearer[1:])):
            if p < ready or between(disputed, p, q):
                counts["gap: before calibration" if p < ready else "gap: disputed bridge"] += 1
                continue
            previous_call = durations[p]
            if previous_call is None:
                counts["gap: incomplete anchor"] += 1
                continue
            click_count, dur = previous_call
            origin = p + dur + QUARTER
            if not 0 < q - origin <= 30:
                counts["gap: outside time window"] += 1
                continue
            prev = None
            if k:
                prior = wearer[k - 1]
                measurement = durations[prior]
                if prior >= ready and measurement and not between(disputed, prior, p):
                    candidate = p - prior - measurement[1]
                    if 0 < candidate <= 30:
                        prev = candidate
            gid = len(gaps)
            gaps.append((DATE[rec[:6]], rec, s19[rec][p][0][0], s19[rec][q][0][0]))
            t = origin
            j = 0
            while t < q:
                age = bisect_right((2, 4, 8, 16, 32), j)
                b0, b1 = intervals(wearer, t, 60)
                a0, a1 = intervals(reference, t, 30)
                values = (math.log(click_count), math.log(float(max(dur, Decimal(".001")))),
                          math.log(float(prev)) if prev else 0., float(prev is None),
                          math.log1p(b1-b0), math.log1p(a1-a0), float(a1 == a0))
                bins.append((gid, rec, t, p, j, age, values, int(q <= t + QUARTER)))
                t += QUARTER
                j += 1
    counts["eligible tags"] = len({rec[:6] for _, rec, *_ in gaps})
    counts["eligible RECs"] = len({rec for _, rec, *_ in gaps})
    return gaps, records, bins, counts


def cue_ranges(bins, records, side, offset=Decimal(0)):
    return [intervals(records[rec][side], t, HALF, offset) for _, rec, t, *_ in bins]


def binary(ranges):
    return np.fromiter((left < right for left, right in ranges), bool, count=len(ranges))


def score_design(age, features, y, train, test):
    groups = [[i] for i in range(6)]
    while True:
        weak = next((i for i, group in enumerate(groups)
                     if len(set(y[train & np.isin(age, group)])) < 2), None)
        if weak is None:
            break
        if len(groups) == 1:
            raise ValueError("Training split has only one outcome class")
        lower = max(0, weak - 1)
        groups[lower:lower+2] = [groups[lower] + groups[lower+1]]
    h = np.stack([np.isin(age, group) for group in groups], axis=1).astype(float)
    standard = features[train].std(axis=0)
    standard[standard == 0] = 1.
    x = np.column_stack((h, (features - features[train].mean(axis=0)) / standard))
    x_train = x[train]
    y_train = y[train]
    n_age = len(groups)
    rates = (x_train[:, :n_age].T @ y_train) / x_train[:, :n_age].sum(axis=0)
    w0 = np.zeros(x.shape[1])
    w0[:n_age] = np.log(rates / (1-rates))

    def objective(w):
        eta = x_train @ w
        slopes = w[n_age:]
        penalty = slopes @ slopes / 2
        gradient = x_train.T @ (expit(eta) - y_train)
        gradient[n_age:] += slopes
        return math.fsum(np.logaddexp(0., eta) - y_train * eta) + penalty, gradient

    fit = minimize(objective, w0, jac=True, method="L-BFGS-B",
                   options={"maxiter": 2000, "ftol": 1e-12, "gtol": 1e-7})
    if not fit.success or not np.all(np.isfinite(fit.x)):
        raise ValueError(f"Nonconverged fit: {fit.message}")
    return x[test] @ fit.x, fit.x[-1] / standard[-1]


def cv(bins, gaps, reference, banned=None):
    gid = np.array([row[0] for row in bins])
    bin_dates = np.array([gaps[i][0] for i in gid])
    age = np.array([row[5] for row in bins])
    base = np.array([row[6] for row in bins])
    y = np.array([row[7] for row in bins])
    full = np.column_stack((base, reference))
    dates = sorted(set(bin_dates) - {banned})
    prediction = np.zeros((3, len(bins)))
    slope = {}
    for date in dates:
        test = bin_dates == date
        train = (bin_dates != banned) & ~test if banned else ~test
        prediction[0, test], _ = score_design(age, base, y, train, test)
        prediction[1, test], effect = score_design(age, full, y, train, test)
        prediction[2, test] = effect
        slope[date] = effect
    eta_zero = prediction[1] - reference * prediction[2]
    logscore = lambda eta: (y * eta - np.logaddexp(0., eta)) / math.log(2)
    ll_base = logscore(prediction[0])
    off = logscore(eta_zero) - ll_base
    add = logscore(eta_zero + prediction[2]) - ll_base - off
    date_to_gaps = {date: [i for i, g in enumerate(gaps) if g[0] == date] for date in dates}
    return gid, date_to_gaps, off, add, slope


def gap_scores(model, bits, gap_count):
    gid, _, off, add, _ = model
    return np.bincount(gid, weights=off+bits*add, minlength=gap_count)


def date_scores(model, bits, gap_count):
    scores = gap_scores(model, bits, gap_count)
    return np.array([scores[group].mean() for group in model[1].values()])


def percentile(values, probability):
    ordered = sorted(values)
    rank = (len(ordered) - 1) * probability
    lower = int(rank)
    return ordered[lower] + (ordered[math.ceil(rank)] - ordered[lower]) * (rank - lower)


def interval(values):
    rng = random.Random(20261223)
    draws = [mean(rng.choices(list(values), k=len(values))) for _ in range(10000)]
    return [float(percentile(draws, p)) for p in (.025, .975)]


def changed(bits, base, bins, gaps):
    ids = {bins[i][0] for i in np.flatnonzero(bits != base)}
    return len(ids), len({gaps[i][0] for i in ids})


def decoy_scores(model, bins, ref, gap_count):
    ordered = defaultdict(list)
    for i, row in enumerate(bins):
        ordered[row[1]].append(i)
    indexes = [sorted(ordered[rec], key=lambda i: bins[i][2:5]) for rec in sorted(ordered)]
    rng = random.Random(20261224)
    for _ in range(200):
        bits = ref.copy()
        for ix in indexes:
            m = len(ix)
            if m >= 4:
                bits[ix] = np.roll(ref[ix], rng.randint((m + 3) // 4, (3*m) // 4))
        yield date_scores(model, bits, gap_count).mean()


def deletion_bits(bins, records, ranges):
    by_rec = defaultdict(list)
    for i, (_, rec, *_) in enumerate(bins):
        by_rec[rec].append(i)
    rng = random.Random(20261225)
    for _ in range(200):
        weak = np.zeros(len(bins), bool)
        strong = weak.copy()
        for rec, (_, starts) in sorted(records.items()):
            draws = [rng.random() for _ in starts]
            for i in by_rec[rec]:
                left, right = ranges[i]
                best = max(draws[left:right], default=-1.)
                weak[i] = best >= .05
                strong[i] = best >= .10
        yield weak, strong


def gate_summary(gaps, bins, ref, alt, counts):
    exposed = changed(ref, np.zeros_like(ref), bins, gaps)
    natural = changed(alt, ref, bins, gaps)
    by_date = Counter(g[0] for g in gaps)
    general = len(gaps) >= 200 and len(by_date) >= 6 and exposed[0] >= 20 and exposed[1] >= 4
    return {"gaps": len(gaps), "bins": len(bins), "by_date": dict(sorted(by_date.items())),
            "reference_exposed_gaps_dates": exposed, "natural_changed_gaps_dates": natural,
            "general_gate": general, "natural_gate": natural[0] >= 12 and natural[1] >= 4,
            "funnel": dict(sorted(counts.items()))}


def comparison(variant, reference, no_largest, ref_no_largest, support, baseline):
    delta = interval(variant - .5 * reference)
    dominant = float(mean(no_largest) - .5 * mean(ref_no_largest))
    verdict = "inconclusive"
    if support and baseline:
        if delta[0] > 0 and dominant > 0:
            verdict = "retains at least half"
        elif delta[1] < 0 and dominant < 0:
            verdict = "loses more than half"
    return {"gain": float(mean(variant)), "contrast_interval": delta,
            "contrast_without_largest": dominant, "verdict": verdict}


def evaluate(gaps, records, bins, ranges, ref, alt, gate):
    biggest = min(gate["by_date"], key=lambda date: (-gate["by_date"][date], date))
    size = len(gaps)
    model = cv(bins, gaps, ref)
    drop = cv(bins, gaps, ref, biggest)
    reference = date_scores(model, ref, size)
    ref_drop = date_scores(drop, ref, size)
    alt_score = date_scores(model, alt, size)
    baseline_interval = interval(reference)
    decoy = percentile(decoy_scores(model, bins, ref, size), .95)
    baseline = bool(reference.mean() >= .02 and baseline_interval[0] > 0
                    and ref_drop.mean() > 0 and reference.mean() > decoy)
    natural = comparison(alt_score, reference, date_scores(drop, alt, size),
                         ref_drop, gate["natural_gate"], baseline)
    natural["paired_difference"] = float(mean(alt_score-reference))
    natural["paired_difference_interval"] = interval(alt_score-reference)
    stress = {}
    for offset in ("-.050", "-.025", ".025", ".050"):
        bits = binary(cue_ranges(bins, records, 1, Decimal(offset)))
        support = changed(bits, ref, bins, gaps)
        entry = comparison(date_scores(model, bits, size), reference,
                           date_scores(drop, bits, size), ref_drop,
                           support[0] >= 12 and support[1] >= 4, baseline)
        entry["changed_gaps_dates"] = support
        stress["shift " + offset] = entry

    repeats = [[], []]
    repeats_drop = [[], []]
    changes = [np.zeros_like(ref), np.zeros_like(ref)]
    for draw in deletion_bits(bins, records, ranges):
        for i, bits in enumerate(draw):
            changes[i] |= bits != ref
            repeats[i].append(date_scores(model, bits, size))
            repeats_drop[i].append(date_scores(drop, bits, size))
    for i, dose in enumerate((".05", ".10")):
        support = changed(ref ^ changes[i], ref, bins, gaps)
        entry = comparison(np.mean(repeats[i], axis=0), reference,
                           np.mean(repeats_drop[i], axis=0), ref_drop,
                           support[0] >= 12 and support[1] >= 4, baseline)
        each = np.mean(repeats[i], axis=1)
        entry["trial_gain_interval"] = [float(percentile(each, p)) for p in (.025, .975)]
        entry["changed_gaps_dates"] = support
        stress["deletion " + dose] = entry

    table = {date: {"reference": float(a), "alternate": float(b),
                    "ref_leave_date_out": float(mean(np.delete(reference, i))),
                    "alt_leave_date_out": float(mean(np.delete(alt_score, i))),
                    "cue_log_odds": float(model[4][date])}
             for i, (date, a, b) in enumerate(zip(model[1], reference, alt_score))}
    out = {"baseline_gain_supported": baseline, "reference_gain": float(mean(reference)),
           "reference_interval": baseline_interval, "decoy_95": float(decoy),
           "largest_date": biggest, "reference_without_largest": float(mean(ref_drop)),
           "alternate_without_largest": float(mean(date_scores(drop, alt, size))),
           "by_date": table, "natural": natural, "synthetic": stress}
    return out, gap_scores(model, ref, size), gap_scores(model, alt, size)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--s01", type=Path, required=True)
    parser.add_argument("--s19a", type=Path, required=True)
    parser.add_argument("--gate", action="store_true")
    parser.add_argument("--details", type=Path)
    args = parser.parse_args()
    gaps, records, bins, counts = build(args.s01, args.s19a)
    ranges = cue_ranges(bins, records, side=1)
    ref = binary(ranges)
    alt = binary(cue_ranges(bins, records, side=0))
    gate = gate_summary(gaps, bins, ref, alt, counts)
    print(json.dumps(gate, indent=2), flush=True)
    if args.gate or not gate["general_gate"]:
        return
    out, raw_ref, raw_alt = evaluate(gaps, records, bins, ranges, ref, alt, gate)
    print(json.dumps(out, indent=2))
    if args.details:
        s01_only = Counter(bins[i][0] for i in np.flatnonzero(alt & ~ref))
        s19_only = Counter(bins[i][0] for i in np.flatnonzero(ref & ~alt))
        differing = s01_only + s19_only
        with args.details.open("w", newline="", encoding="utf-8") as stream:
            writer = csv.writer(stream, lineterminator="\n")
            writer.writerow(("date", "REC", "S19A_P_csv_row", "S19A_Q_csv_row",
                             "reference_bits", "alternate_bits", "S01_only_bins", "S19A_only_bins"))
            for i, g in enumerate(gaps):
                if i in differing or min(raw_ref[i], raw_alt[i]) < 0:
                    writer.writerow((*g, raw_ref[i], raw_alt[i], s01_only[i], s19_only[i]))


if __name__ == "__main__":
    main()
