"""Replay the registered S101B pursuit order and S148M search budget test."""
import argparse
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from datetime import date, timedelta
from decimal import Decimal
from hashlib import sha256
from io import TextIOWrapper
import json
import math
import os
from pathlib import Path
import random
from statistics import mean, median
from zipfile import ZipFile

for variable in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[variable] = "1"

import numpy as np
import rdata

S = 10**9
MS = 10**6
MIN = 60 * S
DAY = 1440 * MIN
PAD = S // 4
YEARS = (2005, 2008, 2009, 2010, 2016, 2017)
HASHES = (
    "2b11e1a81e552916a49a3a494ad588dddaa992a8d728b25bd2f1cdc9897b7be5",
    "966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb",
)
KNOWN = set("""
sw05_196a sw05_199a sw05_199b sw05_199c sw08_152a
sw09_141a sw09_142a sw09_153a sw09_160a sw10_147a sw10_149a sw10_150a
sw16_126a sw16_130a sw16_131a sw16_134a sw16_134b sw16_135a sw16_136a
sw17_180a sw17_182a sw17_182b sw17_184a sw17_186a sw17_186b sw17_188a sw17_191a
""".split())
TIED_GROUPS = (
    ("sw05_199a", "sw05_199b", "sw05_199c"),
    ("sw16_134a", "sw16_134b", "sw16_135a", "sw16_136a"),
    ("sw17_182a", "sw17_182b"),
    ("sw17_186a", "sw17_186b"),
)


@dataclass(frozen=True)
class Mark:
    row: int
    start: int
    stop: int
    depth: float
    speed: float


@dataclass(frozen=True)
class Minute:
    start: int
    utc: int
    count: float
    buzz: int | None
    regular: int | None
    session: str | None


def quantize(value, scale):
    return round(Decimal(str(value)) * scale)


def millis(value):
    return quantize(value, 1000) * MS


def depth_value(value):
    return float(value) if value not in ("", "NA") else math.nan


def read_inputs(zip_path, minute_path):
    for path, expected in zip((zip_path, minute_path), HASHES, strict=True):
        if sha256(path.read_bytes()).hexdigest() != expected:
            raise ValueError(f"Wrong archive release: {path.name}")

    marks, bad_time, bad_duration = defaultdict(list), Counter(), defaultdict(list)
    inventory = Counter()
    with ZipFile(zip_path) as archive, archive.open("IsojunnoMiller_2018_btab.csv") as file:
        rows = csv.DictReader(TextIOWrapper(file, encoding="utf-8", newline=""))
        for number, row in enumerate(rows, 1):
            tag = row["ind"]
            if tag in ("", "NA"):
                continue
            inventory[tag] += 1
            start, duration = (depth_value(row[k]) for k in ("sfromtot", "duration"))
            if not math.isfinite(start) or start < 0:
                bad_time[tag] += 1
            elif not math.isfinite(duration) or millis(duration) <= 0:
                bad_duration[tag].append(millis(start))
            else:
                start = millis(start)
                marks[tag].append(Mark(number, start, start + millis(duration),
                                       depth_value(row["depth_mean"]), depth_value(row["vspeed_mean"])))

    table = rdata.read_rda(minute_path)["mtab"]
    # T-795 documents every member of this fixed 28-of-28 join as used.
    if not KNOWN <= set(inventory) <= set(table.Tag_ID) or len(inventory) != 28:
        raise ValueError("Fixed T-795 cohort membership no longer agrees with the sources")
    minute_columns = ["Tag_ID", "sfromtot", "Start_UTC", "nBUZZ", "BUZZ_prop", "RC_prop", "Session"]
    numeric = table[minute_columns[1:-1]].to_numpy(float, na_value=np.nan)
    minutes, bad_origin = defaultdict(list), set()
    for (tag, session), (elapsed, utc, count, buzz, regular) in zip(
        table[["Tag_ID", "Session"]].itertuples(index=False, name=None), numeric, strict=True,
    ):
        if tag not in inventory:
            continue
        if not (math.isfinite(elapsed) and math.isfinite(utc)):
            bad_origin.add(tag)
            continue
        minutes[tag].append(Minute(millis(elapsed), millis(utc), count,
                                   quantize(buzz, S) if math.isfinite(buzz) else None,
                                   quantize(regular, S) if math.isfinite(regular) else None,
                                   session if isinstance(session, str) else None))
    return marks, minutes, inventory, bad_time, bad_duration, bad_origin


def utc_day(day):
    return (date(1970, 1, 1) + timedelta(days=day)).isoformat()


def components(minutes):
    component = {tag: {tag} for tag in minutes if minutes[tag]}
    starts, stops = {}, {}
    for tag in component:
        starts[tag] = min(m.utc for m in minutes[tag]) // DAY
        stops[tag] = (max(m.utc for m in minutes[tag]) + MIN - 1) // DAY
    for tag in component:
        for other in component:
            if max(starts[tag], starts[other]) <= min(stops[tag], stops[other]):
                union = component[tag] | component[other]
                for member in union:
                    component[member] = union
    for known in TIED_GROUPS:
        union = set().union(*(component.get(tag, set()) for tag in known))
        for tag in union:
            component[tag] = union
    names = {tag: utc_day(min(starts[m] for m in group))
             for tag, group in component.items()}
    return names, {tag: [utc_day(starts[tag]), utc_day(stops[tag])] for tag in starts}


def union_length(spans, left, right):
    if left >= right:
        return 0
    total, previous = 0, left
    for a, b in sorted(spans):
        end = min(b, right)
        if end > max(a, previous):
            total += end - max(a, previous)
            previous = end
    return total


def bins_between(left, right, reference):
    if left >= right:
        return range(0)
    left_edge = reference + (left-reference) // MIN * MIN
    return range(left_edge, right, MIN)


class Tag:
    def __init__(self, marks, minutes, invalid, shift=0):
        self.marks = sorted((Mark(m.row, m.start+shift, m.stop+shift, m.depth, m.speed)
                             for m in marks), key=lambda m: (m.start, m.row))
        self.starts = [m.start for m in self.marks]
        self.max_width = max((m.stop-m.start for m in self.marks), default=0)
        self.grid = min(m.start for m in minutes)
        self.rows = defaultdict(list)
        for m in minutes:
            self.rows[m.start].append(m)
        self.invalid = sorted(t + shift for t in invalid)
        self.cache = {}

    def spans(self, left, right):
        # Bound the backward search by the maximum listed duration on this tag.
        first = bisect_right(self.starts, left-self.max_width)
        last = bisect_left(self.starts, right)
        return [(m.start, m.stop) for m in self.marks[first:last] if m.stop > left]

    def minute(self, edge):
        if edge in self.cache:
            return self.cache[edge]
        rows = self.rows.get(edge, ())
        stop = edge+MIN
        spans = self.spans(edge, stop)
        result = ("minute_missing_or_tied", None)
        if len(rows) == 1:
            row = rows[0]
            count, b, c = row.count, row.buzz, row.regular
            occupied = union_length(spans, edge, stop)
            collision = any(left[1] > right[0] or left[0] == right[0]
                            for left, right in zip(spans, spans[1:]))
            invalid = bisect_left(self.invalid, stop) > 0
            if invalid or collision:
                result = ("minute_mark_conflict", None)
            elif c is None or b is None or not math.isfinite(count):
                result = ("minute_activity_missing", None)
            elif min(b, c, count) < 0 or c+b > MIN or c > MIN-occupied or count != int(count):
                result = ("minute_budget_invalid", None)
            elif sum(a >= edge for a, _ in spans) != count:
                result = ("minute_onset_mismatch", None)
            elif abs(occupied-b) > PAD:
                result = ("minute_duration_mismatch", None)
            else:
                result = (None, row)
        self.cache[edge] = result
        return result

    def forecast(self, index):
        current = self.marks[index]
        if index < 3:
            return "insufficient_history", None
        chain = self.marks[index-3:index+1]
        gaps = [(b.start-a.stop)/S for a, b in zip(chain, chain[1:])]
        if any(not 0 < g <= 120 for g in gaps):
            return "gap_or_overlap", None
        earlier = self.marks[index-4] if index >= 4 else None
        if earlier and earlier.stop > chain[0].start:
            return "chain_collision", None
        if any(m.stop > chain[0].start for m in self.marks[:max(0, index-4)]):
            return "chain_collision", None
        if bisect_left(self.invalid, current.stop):
            return "history_mark_conflict", None
        if not (math.isfinite(current.depth) and current.depth >= 100 and math.isfinite(current.speed)):
            return "depth_or_speed", None
        edge = self.grid + (current.stop-PAD-self.grid)//MIN*MIN
        first = min(edge-3*MIN, self.grid+(chain[0].start-self.grid)//MIN*MIN)
        history = []
        for t in range(first, edge, MIN):
            why, minute = self.minute(t)
            if why:
                return "history_" + why, None
            history.append(minute)
        last = history[-1]
        prior = history[-3:]
        gaps = [math.log1p(g) for g in gaps]
        log_min, log_median, log_max = sorted(gaps)
        x = [
            math.log1p(current.stop/S), math.log1p((current.stop-current.start)/S),
            math.log1p(current.depth), current.speed, gaps[-1], log_min, log_median, log_max,
            last.regular/S, mean(m.regular/S for m in prior),
            last.buzz/S, mean(m.buzz/S for m in prior),
            last.count, mean(m.count for m in prior),
            float(last.session == "Baseline"), float(last.session is None),
        ]
        return None, (x, gaps[0]-gaps[1])

    def followup(self, index):
        mark = self.marks[index]
        next_mark = self.marks[index+1] if index+1 < len(self.marks) else None
        prior_overlap = any(old.stop > mark.start for old in self.marks[:index])
        if prior_overlap or (next_mark and (next_mark.start < mark.stop or next_mark.start == mark.start)):
            return "target_collision", None, None
        end = min(mark.stop+MIN, next_mark.start if next_mark else mark.stop+MIN)
        for edge in bins_between(mark.stop-PAD, mark.stop+MIN+PAD, self.grid):
            why, _ = self.minute(edge)
            if why:
                return why, None, None
        return None, end, int(end == mark.stop+MIN)


def budget(tag, start, end, pad):
    if start == end:
        return 0, 0
    lo, hi = 0, 0
    for edge in bins_between(start-pad, end+pad, tag.grid):
        minute = tag.rows[edge][0]
        stop = edge+MIN
        spans = [(a+pad, b-pad) for a, b in tag.spans(edge, stop) if b-a > 2*pad]
        busy = union_length(spans, edge, stop)
        x1, x2 = max(edge, start+pad), min(stop, end-pad)
        tight = max(0, x2-x1) - union_length(spans, x1, x2)
        x1, x2 = max(edge, start-pad), min(stop, end+pad)
        loose = x2-x1 - union_length(spans, x1, x2)
        lo += max(0, max(0, minute.regular-pad)-(MIN-busy-tight))
        hi += min(min(MIN, minute.regular+pad), loose)
    return lo, hi


def label(bounds):
    if bounds is None or bounds[0] > bounds[1]:
        return None
    if bounds[0] >= 5*S:
        return 1
    if bounds[1] < 5*S:
        return 0
    return None


def evaluate_inputs(zip_path, minute_path, bound_method=budget, cutoff=True):
    marks, minutes, inventory, bad_time, bad_duration, bad_origin = read_inputs(zip_path, minute_path)
    names, dates = components(minutes)
    cases, rejects = [], []
    for tag in sorted(inventory):
        rows = minutes[tag]
        offsets = [m.utc-m.start for m in rows]
        reason = None
        if bad_time[tag]:
            reason = "invalid_mark_time"
        elif tag in bad_origin or not offsets or max(abs(x-median(offsets)) for x in offsets) > MS:
            reason = "invalid_origin"
        if reason:
            rejects.append([tag, reason, inventory[tag]])
            continue

        data = Tag(marks[tag], rows, bad_duration[tag])
        shifted = {shift: Tag(marks[tag], rows, bad_duration[tag], shift*S) for shift in (-60, -1, 1, 60)}
        for index, mark in enumerate(data.marks):
            skipped, x = data.forecast(index)
            reason, end, proxy = data.followup(index)
            actual_bounds = nominal_bounds = None
            retained = []
            if reason is None:
                actual_bounds = bound_method(data, mark.stop, end, PAD)
                nominal_bounds = bound_method(data, mark.stop, end, 0)
                for shift, alternative in shifted.items():
                    still_covered = all(alternative.minute(edge)[0] is None for edge in
                                        bins_between(mark.stop-PAD, mark.stop+MIN+PAD, data.grid))
                    if still_covered:
                        retained.append(shift)
            if cutoff and x is not None:
                chain = data.marks[:bisect_left(data.starts, mark.stop)]
                observed = [m for m in rows if m.start+MIN <= mark.stop-PAD]
                prefix = Tag(chain, observed, [t for t in bad_duration[tag] if t < mark.stop])
                prefix_index = next(i for i, m in enumerate(prefix.marks) if m.row == mark.row)
                if prefix.forecast(prefix_index) != (skipped, x):
                    raise AssertionError(f"Forecast uses information beyond cutoff at source row {mark.row}")
            cases.append({
                "tag": tag, "row": mark.row, "date_group": names[tag], "year": int(names[tag][:4]),
                "issue": skipped, "features": x, "followup": reason, "bounds": actual_bounds,
                "label": label(actual_bounds), "nominal_label": label(nominal_bounds), "proxy": proxy,
                "shift_retained": retained,
            })
    return cases, {
        "original_marks": sum(inventory.values()), "tags": dates, "groups": names,
        "tag_exclusions": rejects,
        "bad_duration": {tag: len(times) for tag, times in bad_duration.items()},
    }


def training_arrays(rows, mode):
    x = np.array([r["features"][0] + ([] if mode == 0 else [mode * r["features"][1]]) for r in rows])
    y = np.array([r["label"] for r in rows], dtype=float)
    counts = Counter(r["date_group"] for r in rows)
    w = np.array([1/(len(counts)*counts[r["date_group"]]) for r in rows])
    return x, y, w


def fit(rows, mode):
    x, y, w = training_arrays(rows, mode)
    center = w @ x
    centered = x-center
    scale = np.sqrt(w @ centered**2)
    scale[np.ptp(x, axis=0) == 0] = 1
    z = centered/scale
    intercept = w @ y
    slopes = np.linalg.solve(z.T @ (z*w[:, None]) + .01*np.eye(len(center)), z.T @ (w*(y-intercept)))
    if mode and slopes[-1] > 0:
        return fit(rows, 0)

    def forecast(row):
        x0, cue = row["features"]
        values = np.array(x0 + ([] if mode == 0 else [mode*cue]))
        return float(np.clip(intercept + (values-center)/scale @ slopes, 0, 1))

    return forecast


def predict(cases, fitter=fit):
    issued = [row for row in cases if row["features"] is not None]
    unsupported = Counter()
    for year in YEARS:
        train = [row for row in issued if row["year"] != year and row["label"] is not None]
        test = [row for row in issued if row["year"] == year]
        if len({r["date_group"] for r in train}) < 2 or {r["label"] for r in train} != {0, 1}:
            unsupported[year] += len(test)
            continue
        models = [fitter(train, mode) for mode in (0, 1, -1)]
        for row in test:
            row["predictions"] = [model(row) for model in models]
    return dict(unsupported)


def loss_gain(row, index, y):
    p = row["predictions"]
    return (p[index]-y)**2-(p[1]-y)**2


def aggregate(cases):
    predicted = [row for row in cases if "predictions" in row]
    labelled = [row for row in predicted if row["label"] is not None]
    years, groups = defaultdict(list), defaultdict(list)
    for row in labelled:
        years[row["year"]].append(row)
        groups[row["date_group"]].append(row)
    all_groups = defaultdict(list)
    for row in predicted:
        all_groups[row["date_group"]].append(row)
    dominant = max(sorted(all_groups), key=lambda key: len(all_groups[key])) if all_groups else None
    group_labels = {g: dict(Counter(r["label"] for r in rows)) for g, rows in groups.items()}
    proxy_counts, proxy_by_group = Counter(), defaultdict(Counter)
    for row in cases:
        if row["proxy"] is not None:
            name = f"{row['proxy']}/{row['label']}"
            proxy_counts[name] += 1
            proxy_by_group[row["date_group"]][name] += 1

    def proxy_bounds(counts):
        total = sum(counts.values())
        if not total:
            return [None, None]
        definite = counts["0/1"] + counts["1/0"]
        uncertain = counts["0/None"] + counts["1/None"]
        return [definite/total, (definite+uncertain)/total]

    def scores(rows):
        return [mean((r["predictions"][j]-r["label"])**2 for r in rows) for j in range(3)]

    def comparison(index):
        def group_gain(rows):
            return mean(loss_gain(r, index, r["label"]) for r in rows)

        def extreme(rows, op):
            return mean(loss_gain(r, index, r["label"]) if r["label"] is not None
                        else op(loss_gain(r, index, 0), loss_gain(r, index, 1)) for r in rows)

        gains = {g: group_gain(items) for g, items in groups.items()}
        bounds = [mean(extreme(rows, op) for rows in all_groups.values()) if all_groups else None
                  for op in (min, max)]
        randomizer = random.Random(261226)
        values = list(gains.values())
        boots = sorted(mean(randomizer.choices(values, k=len(values))) for _ in range(10000)) if values else []
        leave_group = {g: mean(x for k, x in gains.items() if k != g)
                       for g in gains if len(gains) > 1}
        leave_year = {y: mean(gains[g] for g in gains if int(g[:4]) != y)
                      for y in years if len(years) > 1}
        extra = [extreme(predicted, op) if predicted else None for op in (min, max)]
        return {
            "date_weighted_gain": mean(values) if values else None,
            "pooled_gain": group_gain(labelled) if labelled else None,
            "all_bounds": bounds,
            "pooled_bounds": extra,
            "bootstrap": [boots[249], boots[9749]] if boots else None,
            "leave_group": leave_group, "leave_year": leave_year, "by_group": gains,
            "actual_helped": sum(loss_gain(r, index, r["label"]) > 0 for r in labelled),
            "actual_hurt": sum(loss_gain(r, index, r["label"]) < 0 for r in labelled),
            "omit_dominant": (mean(x for g, x in gains.items() if g != dominant)
                              if any(g != dominant for g in gains) else None),
        }

    comparisons = [comparison(i) for i in (0, 2)]
    counts = Counter(r["label"] for r in labelled)
    adequate = len(labelled) >= 100 and min(counts[0], counts[1]) >= 20 and len(groups) >= 6 and len(years) >= 3
    passed = adequate and all(c["date_weighted_gain"] > .005 and c["all_bounds"][0] > 0
                              and c["omit_dominant"] is not None and c["omit_dominant"] > 0
                              for c in comparisons)
    failed = adequate and any(c["date_weighted_gain"] <= 0 for c in comparisons)
    return {
        "verdict": "passes" if passed else "fails_resolved" if failed else "inconclusive",
        "adequate": adequate, "issued": sum(r["features"] is not None for r in cases),
        "predicted": len(predicted), "labelled": len(labelled), "unknown_predictions": len(predicted)-len(labelled),
        "classes": dict(counts), "labels_by_group": group_labels,
        "by_year": {y: dict(Counter(r["label"] for r in items)) for y, items in years.items()},
        "date_weighted_brier": np.mean([scores(r) for r in groups.values()], axis=0).tolist() if groups else None,
        "pooled_brier": scores(labelled) if groups else None,
        "dominant": dominant, "dominant_n": len(all_groups.get(dominant, ())),
        "base_vs_actual": comparisons[0], "mirror_vs_actual": comparisons[1],
        "pass_margin_lower": min(c["all_bounds"][0] for c in comparisons) if predicted else None,
        "nominal_label_changes": sum(r["label"] != r["nominal_label"] for r in cases),
        "proxy": dict(proxy_counts), "proxy_covered": sum(proxy_counts.values()),
        "proxy_by_group": {g: dict(n) for g, n in proxy_by_group.items()},
        "issue_exclusions": dict(Counter(r["issue"] for r in cases if r["issue"])),
        "coverage_exclusions": dict(Counter(r["followup"] for r in cases if r["followup"])),
        "clock_retention": {s: sum(s in r["shift_retained"] for r in cases) for s in (-60, -1, 1, 60)},
        "proxy_pooled_error_bounds": proxy_bounds(proxy_counts),
        "proxy_date_weighted_error_bounds": [
            mean(bound[i] for bound in map(proxy_bounds, proxy_by_group.values()))
            if proxy_by_group else None for i in range(2)
        ],
        "unknown_prediction_reasons": dict(Counter(r["followup"] or "budget_unresolved"
                                                  for r in predicted if r["label"] is None)),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("zip", type=Path)
    parser.add_argument("minutes", type=Path)
    parser.add_argument("--cases", type=Path)
    args = parser.parse_args()
    cases, report = evaluate_inputs(args.zip, args.minutes)
    report["unsupported_folds"] = predict(cases)
    report.update(aggregate(cases))
    if args.cases:
        args.cases.write_text(json.dumps({"summary": report, "cases": cases}, ensure_ascii=False)+"\n", encoding="utf-8")
    print(json.dumps(report, sort_keys=True))


if __name__ == "__main__":
    main()
