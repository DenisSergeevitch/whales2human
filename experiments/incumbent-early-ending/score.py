"""Issue and score archived first-role forecasts; save case details privately."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from decimal import Decimal as D, InvalidOperation
import hashlib
import io
import json
from math import log, log1p, sqrt
from pathlib import Path
from statistics import median

DIGEST = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
DATES = dict(zip(
    "sw106a sw114b sw119a sw061b sw078a sw085a sw090a".split(),
    ("2014-04-16", "2014-04-24", "2014-04-29", "2015-03-02", "2015-03-19",
     "2015-03-26", "2015-03-31"),
))
EXCLUDED = {"sw061b00", "sw061b002_14375", "sw085a001_1109", "sw085a002_9376"}
QUIET = D(".30")
COPY = D(".002")
HORIZON = D(4)


@dataclass(frozen=True)
class Row:
    key: int
    start: D
    role: int | None
    clicks: tuple[D, ...]

    def prefix(self, time):
        return Row(self.key, self.start, self.role,
                   tuple(click for click in self.clicks if click <= time))


def read(path):
    payload = path.read_bytes()
    if hashlib.sha256(payload).hexdigest() != DIGEST:
        raise ValueError("S01 digest mismatch")
    records, broken, counts = defaultdict(list), set(), Counter()
    for key, row in enumerate(csv.DictReader(io.StringIO(payload.decode("utf-8-sig"))), 1):
        rec = row["REC"]
        if rec[:6] not in DATES or rec in EXCLUDED:
            counts["noncanonical_or_excluded"] += 1
            continue
        try:
            start = D(row["TsTo"])
            if not start.is_finite():
                raise ValueError
        except (InvalidOperation, ValueError):
            broken.add(rec)
            counts["invalid_start"] += 1
            continue
        try:
            role, count = int(row["Whale"]), int(row["nClicks"])
            if role <= 0 or not 1 <= count <= 29:
                raise ValueError
            if (rec.startswith("sw061b") and key in {51, 52, 128, 129}
                    or rec.startswith("sw119") and key in {3513, 3514}):
                raise ValueError
            clicks = [start]
            for i in range(1, count):
                gap = D(row[f"ICI{i}"])
                if not gap.is_finite() or gap < D(".015"):
                    raise ValueError
                clicks.append(clicks[-1] + gap)
        except (InvalidOperation, ValueError):
            role, clicks = None, []
            counts["blocker"] += 1
        records[rec].append(Row(key, start, role, tuple(clicks)))
    for rec in broken:
        counts["discarded_rec_rows"] += len(records.pop(rec, []))
    return {rec: sorted(rows, key=lambda row: (row.start, row.key))
            for rec, rows in records.items()}, counts


def opening(row):
    return (row.clicks[2] - row.start) / 2


def collide(left, right):
    return any(abs(a - b) <= COPY for a in left for b in right)


def gaps(clicks):
    return (b - a for a, b in zip(clicks, clicks[1:]))


def issue(a, b, segment, margin):
    """Receive only the prefix at the predetermined decision time."""
    arm = None
    count_at = Counter(row.start for row in segment)
    t = b.start + D("1.25")
    if a.role is None or b.role is None or a.role == b.role:
        return "invalid_or_same_role", arm, None
    if count_at[a.start] != 1 or count_at[b.start] != 1:
        return "anchor_tie", arm, None
    if not 0 < b.start - a.start <= D("1.20"):
        return "start_lag", arm, None
    if (len(a.clicks) < 3 or a.clicks[2] >= b.start - margin
            or len(b.clicks) < 3):
        return "three_click_prefix", arm, None
    if min(t - a.clicks[-1], t - b.clicks[-1]) < QUIET:
        return "quiet", arm, None
    delta = a.clicks[-1] - b.start
    if delta >= margin:
        arm = 1
    elif D("-.40") <= delta <= -margin:
        arm = 0
    else:
        return "pair_gap", arm, None
    same_gaps = len(a.clicks) == len(b.clicks) and all(
        abs(left - right) <= COPY for left, right in zip(gaps(a.clicks), gaps(b.clicks)))
    if collide(a.clicks, b.clicks) or same_gaps:
        return "copy_or_shared_click", arm, None
    if any(row.key not in {a.key, b.key} and (
        a.start <= row.start <= t or any(a.start <= click <= t for click in row.clicks)
    ) for row in segment):
        return "intervening_mark", arm, None
    history = [row for row in segment if a.start - 30 <= row.start < a.start]
    if any(row.role is None for row in history):
        return "prior_blocker", arm, None
    if any(count_at[row.start] > 1 for row in history):
        return "history_tie", arm, None
    past_a = [row for row in history if row.role == a.role]
    past_b = [row for row in history if row.role == b.role]
    if not past_a or not past_b:
        return "own_history", arm, None

    pace = opening(a)
    candidates = [row for past in past_a if (
        len((row := past.prefix(a.start)).clicks) >= 3
        and a.start - row.clicks[-1] >= QUIET
        and D(".8") * pace <= opening(row) <= D("1.25") * pace
    )]
    if not candidates:
        return "pace_reference", arm, None
    reference = candidates[-1]
    if any(row.key != reference.key and collide(
            reference.clicks, row.prefix(a.start).clicks) for row in segment):
        return "reference_collision", arm, None

    def cadence(prior, current):
        return log(median(list(gaps([row.start for row in prior] + [current.start]))[-3:]))

    shortfall = len(reference.clicks) - len(a.clicks)
    features = [
        arm, shortfall, log(opening(reference)), len(reference.clicks),
        float(b.start - a.start), float(t - a.clicks[-1]), float(t - b.clicks[-1]),
        cadence(past_a, a), cadence(past_b, b),
        log1p(len(past_a)), log1p(len(past_b)),
        log1p(len(history) - len(past_a) - len(past_b)),
        log(opening(b)), len(b.clicks), int(a.role == 1),
    ]
    return "supported", arm, {
        "a": a.key, "b": b.key, "ref": reference.key,
        "start": str(a.start), "t": str(t), "x": features,
    }


def split_segments(rows):
    segments = []
    for row in rows:
        if not segments or row.start - segments[-1][-1].start > 10:
            segments.append([])
        segments[-1].append(row)
    return segments


def opportunities(rows, margin):
    candidates, flow = [], Counter()
    segments = split_segments(rows)
    for segment in segments:
        for a, b in zip(segment, segment[1:]):
            t = b.start + D("1.25")
            prefix = [row.prefix(t) for row in segment if row.start <= t]
            by_key = {row.key: row for row in prefix}
            why, arm, case = issue(by_key[a.key], by_key[b.key], prefix, margin)
            flow[f"{arm}/{why}"] += 1
            if case is not None:
                candidates.append(case)
    candidates.sort(key=lambda case: (D(case["t"]), case["a"], case["b"]))
    last_end = D("-Infinity")
    keep = []
    for case in candidates:
        if D(case["start"]) <= last_end:
            flow[f'{case["x"][0]}/window_overlap'] += 1
            continue
        last_end = D(case["t"]) + HORIZON
        keep.append(case)
    return keep, flow


def label(rows, case):
    t = D(case["t"])
    a = next(row for row in rows if row.key == case["a"])
    b = next(row for row in rows if row.key == case["b"])
    later = [row for row in rows if t < row.start <= t + HORIZON]
    if not later:
        return "unlisted", None, None
    first = later[0]
    if (len(later) > 1 and later[1].start == first.start) or first.role is None:
        return "tied_or_blocked", first.key, None
    if any(t < click <= first.start for row in rows if row.start <= t for click in row.clicks):
        return "prior_row_click", first.key, None
    category = "A" if first.role == a.role else "B" if first.role == b.role else "third"
    return category, first.key, int(category == "A")


def calibrate(cases, added):
    by_date = defaultdict(list)
    for case in cases:
        if case["y"] is not None:
            by_date[case["date"]].append(case)
    n = 16 if added else 15

    def design(case):
        row = case["x"]
        return row + [row[0] * row[1]] if added else row

    if not by_date:
        return None
    weighted = [(design(case), case["y"], 1 / (len(by_date) * len(group)))
                for group in by_date.values() for case in group]
    means = [sum(w * row[i] for row, _, w in weighted) for i in range(n)]
    spans = [
        0 if len({row[i] for row, _, _ in weighted}) == 1 else sqrt(
            sum(w * (row[i] - means[i])**2 for row, _, w in weighted))
        for i in range(n)
    ]

    def scaled(row):
        return [1.0] + [(x - mean) / span if span else 0.
                        for x, mean, span in zip(row, means, spans)]

    lhs = [[0.] * (n + 2) for _ in range(n + 1)]
    for row, y, w in weighted:
        x = scaled(row) + [y]
        for i in range(n + 1):
            for j in range(n + 2):
                lhs[i][j] += w * x[i] * x[j]
    for i in range(1, n + 1):
        lhs[i][i] += .05
    for i in range(n + 1):
        denominator = lhs[i][i]
        lhs[i] = [element / denominator for element in lhs[i]]
        for j in range(n + 1):
            if i != j:
                multiplier = lhs[j][i]
                lhs[j] = [x - multiplier * y for x, y in zip(lhs[j], lhs[i])]
    coefficients = [row[-1] for row in lhs]

    def predict(case):
        return min(1., max(0., sum(x * v for x, v in zip(scaled(design(case)), coefficients))))

    return coefficients, predict


def average(values):
    return sum(values) / len(values) if values else None


def analyses(cases):
    groups = defaultdict(list)
    for case in cases:
        groups[case["date"]].append(case)
    output, predictions = {}, {}
    for date, group in sorted(groups.items()):
        train = [case for key, rows in sorted(groups.items()) if key != date for case in rows]
        basic, enhanced = calibrate(train, False), calibrate(train, True)
        resolved = [case for case in group if case["y"] is not None]
        by_arm = [{"issued": 0, "scored": 0, "positive": 0, "nonpositive": 0}
                  for _ in range(2)]
        outcomes = Counter(case["result"] for case in group)
        for case in group:
            arm, deficit = case["x"][:2]
            by_arm[arm]["issued"] += 1
            if case["y"] is not None:
                by_arm[arm]["scored"] += 1
                by_arm[arm]["positive" if deficit > 0 else "nonpositive"] += 1
        stats = {"arms": by_arm, "outcomes": dict(outcomes), "scored": len(resolved)}
        output[date] = stats
        if basic is None or enhanced is None:
            continue
        sums = [0., 0.]
        bounds = [0., 0.]
        interaction = enhanced[0][-1]
        for case in group:
            p, q = basic[1](case), enhanced[1](case)
            y = case["y"]
            record = {"base": p, "added": q,
                      "base_miss": None if y is None else int(p >= .5) != y,
                      "added_miss": None if y is None else int(q >= .5) != y}
            predictions[case["a"], case["b"]] = record
            possible = [(p - y0)**2 - (q - y0)**2 for y0 in (0, 1)]
            if y is None:
                bounds[0] += min(possible)
                bounds[1] += max(possible)
            else:
                sums[0] += (p - y)**2
                sums[1] += (q - y)**2
                bounds[0] += possible[y]
                bounds[1] += possible[y]
        stats["interaction"] = interaction
        stats["brier"] = [value / len(resolved) for value in sums] if resolved else None
        stats["gain"] = (sums[0] - sums[1]) / len(resolved) if resolved else None
        stats["bounds"] = [value / len(group) for value in bounds]
    fitted = [row for row in output.values() if row.get("gain") is not None]
    scored = sum(row["scored"] for row in output.values())
    support_dates = sum(all(arm["scored"] >= 3 and arm["positive"] and arm["nonpositive"]
                            for arm in row["arms"]) for row in output.values())
    base_added = [average([row["brier"][i] for row in fitted]) for i in (0, 1)]
    pooled = (sum(row["gain"] * row["scored"] for row in fitted)
              / sum(row["scored"] for row in fitted)) if fitted else None
    bounded = [row for row in output.values() if "bounds" in row]
    result = {
        "dates": output, "issued": len(cases), "scored": scored,
        "fitted_dates": len(fitted), "supported_dates": support_dates,
        "support": scored >= 40 and support_dates >= 4,
        "brier": base_added, "gain": average([row["gain"] for row in fitted]),
        "pooled_gain": pooled,
        "bounds": [average([row["bounds"][i] for row in bounded]) for i in (0, 1)],
        "all_interactions_positive": bool(fitted) and all(row["interaction"] > 0 for row in fitted),
    }
    return result, predictions


def build(records, margin):
    cases, flow = [], {}
    for rec, rows in sorted(records.items()):
        issued, counts = opportunities(rows, margin)
        date = DATES[rec[:6]]
        flow.setdefault(date, Counter()).update(counts)
        for case in issued:
            result, target, y = label(rows, case)
            cases.append(dict(case, date=date, rec=rec, result=result, target=target, y=y))
    return cases, flow


def verdict(main, leave, strict, no_march):
    if not main["support"]:
        return "INADEQUATE_SUPPORT"
    if main["gain"] is not None and main["gain"] <= 0:
        return "FAILED"
    if (main["gain"] is not None and main["gain"] >= .005 and main["all_interactions_positive"]
            and leave["gain"] is not None and leave["gain"] > 0
            and all(panel["fitted_dates"] >= 3 and panel["gain"] > 0
                    for panel in (strict, no_march))):
        return "ARCHIVE_ASSOCIATION"
    return "INCONCLUSIVE"


def run(path):
    records, exclusions = read(path)
    primary, flow = build(records, D(".04"))
    strict, strict_flow = build(records, D(".08"))
    main_stats, main_predictions = analyses(primary)
    strict_stats, strict_predictions = analyses(strict)
    no_march, march_predictions = analyses([row for row in primary
                                             if row["date"] != "2015-03-02"])
    biggest = min(main_stats["dates"], key=lambda date: (-main_stats["dates"][date]["scored"], date),
                  default=None)
    omitted, omit_predictions = analyses([row for row in primary if row["date"] != biggest])
    summary = {
        "verdict": verdict(main_stats, omitted, strict_stats, no_march),
        "primary": main_stats, "strict_separation": strict_stats,
        "omit_2_march": no_march, "omit_largest": omitted, "largest_date": biggest,
        "input_exclusions": dict(exclusions), "primary_flow": flow, "strict_flow": strict_flow,
    }
    private = {"primary": primary, "strict": strict}
    for part, predictions in (("primary", main_predictions), ("strict", strict_predictions)):
        for case in private[part]:
            key = case["a"], case["b"]
            case["predictions"] = predictions.get(key)
            if part == "primary":
                case["omit_largest_predictions"] = omit_predictions.get(key)
                case["omit_march_predictions"] = march_predictions.get(key)
    return summary, private


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("private_cases", type=Path)
    args = parser.parse_args()
    summary, private = run(args.input)
    print(json.dumps(summary, indent=2, sort_keys=True))
    args.private_cases.write_text(json.dumps(private, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
