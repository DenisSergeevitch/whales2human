"""Replay the frozen S19A forecast. Never write per-case records without --private."""
import argparse
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from datetime import date, timedelta
import hashlib
import json
import math
import os
from pathlib import Path
import re

for key in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"):
    os.environ[key] = "1"
import numpy as np

DIGEST = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
DAYS = """
2014-04-16 sw106a
2014-04-24 sw114b
2014-04-29 sw119a
2015-03-02 sw061b
2015-03-19 sw078a
2015-03-26 sw085a
2015-03-31 sw090a
2015-04-01 sw091b
2015-04-07 sw097a
2015-04-10 sw100b
2016-04-12 sw103a
2016-04-24 sw115b
2016-05-12 sw133a
2016-05-13 sw134a
"""
TAG_BY_DAY = dict(line.split() for line in DAYS.strip().splitlines())
MODELS = ("persistence", "history", "stale", "fresh")

def number(value):
    try:
        value = float(value)
        if math.isfinite(value):
            return value
    except (ValueError, TypeError):
        pass
    return math.nan

def label(value):
    value = value.strip()
    return value if value.lower() not in ("", "nan", "none", "null") else None

@dataclass(frozen=True)
class Row:
    line: int
    day: str
    tag: str
    rec: str
    bout: str
    start: float
    role: float
    wearer_id: float
    size: float
    gaps: tuple

    @property
    def gap(self):
        return self.gaps[0]

    @property
    def end(self):
        return self.start + self.gap

    @property
    def valid(self):
        return self.size >= 2 and self.gap > 0

def load(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != DIGEST:
        raise ValueError("S19A hash mismatch")
    result = []
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for line, raw in enumerate(csv.DictReader(stream), 2):
            tag = raw["Tag"].strip()
            year = int(re.search(r"(\d{4})\s*$", raw["Date"])[1])
            day = (date(year, 1, 1) + timedelta(days=int(tag[2:5]) - 1)).isoformat()
            explicit = re.fullmatch(r"(\d{1,2})-(\d{1,2})-(\d{4})", raw["Date"].strip())
            if explicit and date(*map(int, explicit.groups()[::-1])).isoformat() != day:
                raise ValueError(f"Explicit date disagrees on input line {line}")
            focal, role = map(number, (raw["Focal"], raw["Whale"]))
            wearer_id = number(raw["IDN"])
            if wearer_id == 9999:
                wearer_id = math.nan  # S19A's unknown wearer sentinel
            credited = (focal == 1 and role == 1) or (focal == 0 and role >= 2 and role.is_integer())
            result.append(Row(line, day, tag, label(raw["REC"]), label(raw["Bout"]),
                              number(raw["TsTo"]), role if credited else math.nan,
                              wearer_id, number(raw["nClicks"]),
                              tuple(number(raw[f"ICI{i}"]) for i in range(1, 4))))
    if set(TAG_BY_DAY.items()) - {(row.day, row.tag) for row in result}:
        raise ValueError("Pinned roster is missing a tag")
    if set(row.day for row in result) != set(TAG_BY_DAY):
        raise ValueError("Unexpected date roster")
    return result

def features(a, past):
    histories = [r for r in reversed(past) if r.role == a.role][:2]
    wearers = [r for r in reversed(past) if r.role == 1][:2]
    if len(histories) < 2 or len(wearers) < 2:
        return None, "missing_history"
    a0, a1 = histories
    b0, b1 = wearers
    if not all(r.valid and r.end < a.start and a.start - r.start <= 60
               for r in (a0, a1, b0, b1)):
        return None, "invalid_history"
    counts = Counter(r.role == 1 for r in past if r.start >= a.start - 16)
    values = [math.log(r.gap) for r in (b0, b1, a0)]
    values.extend(math.log1p(x) for x in (
        a.start - b0.start, a.start - a0.start, b0.start - b1.start,
        counts[True], counts[False]))
    values.extend((math.log(a0.gap / a1.gap), math.log(a.gap / a0.gap)))
    return (values, a0, a1, b0, b1), None

def opportunities(rows):
    counts = Counter()
    groups = defaultdict(list)
    for row in rows:
        if row.tag != TAG_BY_DAY[row.day]:
            continue
        counts["primary_rows"] += 1
        if row.rec is None or row.bout is None:
            counts["missing_group_rows"] += 1
        else:
            groups[(row.day, row.rec, row.bout)].append(row)
    cases = []
    for group in groups.values():
        group.sort(key=lambda r: r.start)
        starts = {r.start for r in group}
        if len(starts) < len(group) or not all(map(math.isfinite, starts)):
            counts["bad_start_groups"] += 1
            counts["bad_start_rows"] += len(group)
            continue
        for index, a in enumerate(group):
            if not a.role >= 2:
                continue
            counts["cue_starts"] += 1
            if not a.valid:
                counts["invalid_cue"] += 1
                continue
            target = group[index + 1] if index + 1 < len(group) else None
            if target is not None and target.start <= a.end:
                counts["start_through_cutoff"] += 1
                continue
            inputs, why = features(a, group[:index])
            if why:
                counts[why] += 1
                continue
            counts["issued"] += 1
            truncated = [row for row in group if row.start < a.start]
            truncated_inputs, check = features(a, truncated)
            if check or truncated_inputs != inputs:
                raise AssertionError("History changed under source truncation")
            # A synthetic onset at issue cannot change the history snapshot.
            mutated = group + [Row(-1, a.day, a.tag, a.rec, a.bout, a.end,
                                   math.nan, math.nan, math.nan, (math.nan,) * 3)]
            if features(a, [row for row in mutated if row.start < a.start])[0] != inputs:
                raise AssertionError("Future onset entered history")
            if target is None:
                counts["no_next_mark"] += 1
            elif target.role != 1:
                counts["next_mark_not_wearer"] += 1
            elif not 0.10 <= target.start - a.end <= 10:
                counts["target_outside_window"] += 1
            elif not target.valid:
                counts["invalid_target"] += 1
            else:
                x, a0, a1, b0, b1 = inputs
                cases.append((a, a0, a1, b0, b1, target, x))
    counts["groups"] = len(groups)
    counts["resolved"] = len(cases)
    for position in (0, 5):
        if len({case[position].line for case in cases}) != len(cases):
            raise AssertionError("Nonunique opportunities")
    return cases, counts

def fit(training, scoring, columns):
    x = np.array([r[-1] for r in training])[:, columns]
    test = np.array([r[-1] for r in scoring])[:, columns]
    y = np.log([r[5].gap for r in training])
    sizes = Counter(r[0].day for r in training)
    weights = np.array([1 / (len(sizes) * sizes[r[0].day]) for r in training])
    center = weights @ x
    std = np.sqrt(weights @ (x - center) ** 2)
    use = np.ptp(x, axis=0) > 0
    scale = np.where(use, std, 1)
    x = np.column_stack((np.ones(len(x)), (x - center) / scale * use))
    test = np.column_stack((np.ones(len(test)), (test - center) / scale * use))
    penalty = np.diag([0] + [math.sqrt(0.1)] * len(columns))
    w = np.sqrt(weights)
    beta = np.linalg.lstsq(np.vstack((x * w[:, None], penalty)),
                           np.concatenate((y * w, np.zeros(len(columns) + 1))),
                           rcond=None)[0]
    return np.exp(test @ beta), float(beta[-1]) if use[-1] else 0.0

def evaluate(cases, rows):
    tags = defaultdict(set)
    by_date = defaultdict(set)
    for row in rows:
        if (row.tag != "sw133b" and row.role == 1 and row.wearer_id > 0
                and row.wearer_id.is_integer()):
            tags[(row.day, row.tag)].add(row.wearer_id)
            by_date[row.day].add(row.wearer_id)
    identified = {day for day, tag in TAG_BY_DAY.items() if len(tags[day, tag]) == 1}
    resolved_days = Counter(r[0].day for r in cases)
    coefficients, all_scores = {}, []
    for day in sorted(identified & resolved_days.keys()):
        training = [r for r in cases if r[0].day in identified and r[0].day != day
                    and not by_date[day].intersection(by_date[r[0].day])]
        scoring = [r for r in cases if r[0].day == day]
        train_days = sorted({r[0].day for r in training})
        if len(train_days) < 3:
            continue
        base = list(range(8))
        history, _ = fit(training, scoring, base)
        stale, _ = fit(training, scoring, base + [8])
        fresh, coefficient = fit(training, scoring, base + [9])
        coefficients[day] = {"fresh": coefficient, "training_dates": train_days}
        all_scores.extend((case, (case[3].gap, float(h), float(s), float(f)))
                          for case, h, s, f in zip(scoring, history, stale, fresh))
    return all_scores, coefficients, sorted(identified), dict(sorted(resolved_days.items()))

def paired_audit(rows, scores):
    tags = defaultdict(list)
    for r in rows:
        if (r.tag != "sw133b" and math.isfinite(r.start) and r.size >= 4
                and r.size.is_integer() and all(g > 0 for g in r.gaps)):
            tags[r.day, r.tag].append(r)
    report, matches = {}, defaultdict(list)
    for (day, tag), alternate in sorted(tags.items()):
        if tag == TAG_BY_DAY[day]:
            continue
        primary = tags.get((day, TAG_BY_DAY[day]), ())
        pairs = [(a, b, b.start - a.start) for a in primary for b in alternate
                 if a.size == b.size and all(abs(x-y) < .001 for x, y in zip(a.gaps, b.gaps))]
        bins = Counter(round(d) for a, b, d in pairs).most_common(2)
        details = {"candidates": len(pairs), "retained": 0, "shift_minus_30": 0,
                   "shift_plus_30": 0, "anchor": False}
        report[f"{day}_{tag}"] = details
        if not bins or bins[0][1] < 5 or len(bins) == 2 and bins[0][1] == bins[1][1]:
            continue
        offset = bins[0][0]
        details["anchor"] = True
        for shift, name in ((0, "retained"), (-30, "shift_minus_30"), (30, "shift_plus_30")):
            selected = [(a, b) for a, b, d in pairs if abs(d - offset - shift) <= 1.5]
            left = Counter(a.line for a, b in selected)
            right = Counter(b.line for a, b in selected)
            unique = [(a, b) for a, b in selected if left[a.line] == right[b.line] == 1]
            details[name] = len(unique)
            if shift == 0:
                for a, b in unique:
                    matches[a.line].append(b)
    audit = Counter()
    subset = []
    for case, prediction in scores:
        a, a0, a1, b0, b1, target, _ = case
        written = (a, a0, a1, b0, b1, target)
        audit["any_link"] += any(matches.get(r.line) for r in written)
        audit["all_inputs_and_target_linked"] += all(matches.get(r.line) for r in written)
        double = any(b.role == 1 for r in (b0, b1, target) for b in matches.get(r.line, ()))
        other_ids = {r.line: {b.wearer_id for b in matches.get(r.line, ())
                             if b.role == 1 and b.wearer_id > 0 and b.wearer_id.is_integer()}
                     for r in (a, a0, a1)}
        swap = any(i != j and x != y for i, ids in other_ids.items()
                   for j, others in other_ids.items() for x in ids for y in others)
        audit["duplicate_wearer"] += double
        audit["different_nonwearer_ids"] += swap
        if not double and not swap:
            subset.append((case, prediction))
    return subset, dict(audit), report

def direction(value, reference):
    diff = value - reference
    return 0 if abs(diff) <= 1e-12 else (1 if diff > 0 else -1)

def aggregate(scores):
    by_date = defaultdict(list)
    for case, prediction in scores:
        by_date[case[0].day].append((case, prediction))
    per_day = {}
    for day, items in sorted(by_date.items()):
        errors = [[] for _ in MODELS]
        directions = Counter()
        for case, prediction in items:
            truth = case[5].gap
            for dest, pred in zip(errors, prediction):
                dest.append(abs(pred - truth) * 1000)
            baseline = case[3].gap
            stale, fresh = [direction(p, baseline) for p in prediction[2:]]
            outcome = direction(truth, baseline)
            if stale == 0 or fresh == 0 or outcome == 0:
                directions["ties"] += 1
            elif stale != fresh:
                directions["disagreements"] += 1
                directions["fresh_correct"] += fresh == outcome
                directions["stale_correct"] += stale == outcome
        per_day[day] = {"score_n": len(items), **{name: math.fsum(v) / len(v)
                                                  for name, v in zip(MODELS, errors)},
                        "directions": dict(directions)}
    equal = {n: math.fsum(p[n] for p in per_day.values()) / len(per_day)
             for n in MODELS} if per_day else {}
    deletion = {name: [min(vals), max(vals)] for name in MODELS[:-1] if
                (vals := [math.fsum(p[name] - p["fresh"] for d, p in per_day.items() if d != omit)
                          / (len(per_day) - 1) for omit in per_day if len(per_day) > 1])}
    return {"n": len(scores), "dates": per_day, "equal_date_mae_ms": equal,
            "leave_one_date_gain_ms": deletion}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path)
    parser.add_argument("--private", type=Path, help="private destination for case-level diagnostics")
    parser.add_argument("--exclude-ambiguous-cue", action="store_true",
                        help="post-review sensitivity: omit sw061b00 role 2 cues before fitting")
    args = parser.parse_args()
    rows = load(args.csv)
    cases, counts = opportunities(rows)
    ambiguous = {case[0].line for case in cases
                 if (case[0].tag, case[0].rec, case[0].role) == ("sw061b", "sw061b00", 2)}
    if args.exclude_ambiguous_cue:
        cases = [case for case in cases if case[0].line not in ambiguous]
    scores, coefficients, identified, resolved_days = evaluate(cases, rows)
    audit_scores, audit_counts, links = paired_audit(rows, scores)
    full = aggregate(scores)
    absolute_window = [(r, p) for r, p in scores if 1 <= r[5].start - r[0].start <= 10]
    result = {"input_rows": len(rows), "selection": dict(counts), "identified_dates": identified,
              "resolved_by_date": resolved_days, "ambiguous_cue_count": len(ambiguous),
              "excluded_ambiguous_cues": args.exclude_ambiguous_cue, "main": full, "folds": coefficients,
              "first_mark_horizon": aggregate(absolute_window), "credit_audit": audit_counts,
              "cross_tag_pairs": links, "credit_audit_subset": aggregate(audit_scores)}
    print(json.dumps(result, indent=2, sort_keys=True))
    if args.private:
        details = [{"lines": [r.line for r in case[:6]], "day": case[0].day,
                    "issue_to_target_s": case[5].start - case[0].end,
                    "observed_s": case[5].gap, "predicted_s": dict(zip(MODELS, prediction)),
                    "absolute_error_s": {m: abs(p - case[5].gap)
                                         for m, p in zip(MODELS, prediction)}}
                   for case, prediction in scores]
        args.private.write_text(json.dumps(details, indent=2) + "\n", encoding="utf-8")

if __name__ == "__main__":
    main()
