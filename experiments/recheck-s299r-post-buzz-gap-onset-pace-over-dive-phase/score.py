"""Reconstruct and score the frozen S299R post-buzz comparison."""
import argparse
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
import hashlib
import json
from pathlib import Path
import random

import numpy as np


SHA = "6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d"
TAGS = {
    "sw16_" + tag for tag in ("126a", "130a", "131a", "134a", "134b", "135a", "136a")
} | {
    "sw17_" + tag for tag in ("180a", "182a", "182b", "184a", "186a", "186b", "188a", "191a")
}
ACTIVE = {"CAS", "HPS", "MPS"}
LABELS = {"RC", "BUZZ"}
FIELDS = ("depth_first", "pitch_first", "pausedur", "ICI_first", "ICI_med")


def decimal(value):
    try:
        result = Decimal(value or "")
    except InvalidOperation:
        return None
    return result if result.is_finite() else None


@dataclass
class Mark:
    start: Decimal
    duration: Decimal
    label: str
    exposure: str
    count: Decimal
    values: dict
    next_label: str

    @property
    def end(self):
        return self.start + self.duration


def agreed(rows, field, parse=decimal):
    values = {parse(row[field]) for row in rows}
    return values.pop() if len(values) == 1 else None


def read_tags(path):
    with path.open("rb") as raw:
        digest = hashlib.file_digest(raw, "sha256").hexdigest()
    if digest != SHA:
        raise ValueError("S299R supplement checksum mismatch")
    tags = defaultdict(list)
    with path.open(encoding="utf-8-sig", newline="") as source:
        for row in csv.DictReader(source):
            tags[row["ind"]].append(row)
    if set(tags) != TAGS:
        raise ValueError("S299R tag roster differs from the frozen roster")
    return tags


def ordered_marks(rows, counts):
    starts = defaultdict(list)
    sonar = []
    for row in rows:
        start = decimal(row["sfromtot"])
        duration = decimal(row["duration"])
        count = decimal(row["ClickN"])
        if row["ExposureType"] in ACTIVE:
            if start is None or start < 0:
                counts["unresolved_tag"] += 1
                return []
            sonar.append(start)
        if duration is not None and 0 <= duration <= Decimal("1e-9") and count == 0:
            counts["empty"] += 1
            continue
        if start is None or start < 0:
            counts["unresolved_tag"] += 1
            return []
        starts[start].append(row)
    cutoff = min(sonar, default=Decimal("Infinity"))
    marks = []
    for start, copies in sorted(starts.items()):
        if start >= cutoff:
            counts["cutoff_rows"] += len(copies)
            continue
        signatures = defaultdict(list)
        for row in copies:
            key = decimal(row["duration"]), row["label"], row["ExposureType"], decimal(row["ClickN"])
            signatures[key].append(row)
        counts["duplicate_surplus"] += len(copies) - len(signatures)
        if any(duration is None or duration < 0 for duration, *_ in signatures):
            counts["censor_start"] += 1
            cutoff = start
            break
        collision = len(signatures) != 1
        if collision:
            counts["collision"] += 1
            marks.append(Mark(start, max(sig[0] for sig in signatures), "", "", None, {}, None))
            continue
        (duration, label, exposure, count), group = next(iter(signatures.items()))
        values = {field: agreed(group, field) for field in FIELDS}
        marks.append(Mark(start, duration, label, exposure, count, values,
                          agreed(group, "nextLabel", str)))
    return marks, cutoff


def segments(marks, cutoff, counts):
    segment = []
    i = 0
    while i < len(marks):
        current = marks[i]
        component_end = current.end
        j = i + 1
        while j < len(marks) and marks[j].start < component_end:
            component_end = max(component_end, marks[j].end)
            j += 1
        if j > i + 1:
            counts["overlap_marks"] += j - i
        usable = (
            j == i + 1 and current.duration > 0 and current.end <= cutoff
            and current.exposure == "BP" and current.label in LABELS
        )
        if usable:
            if segment and current.start - segment[-1].end > 300:
                yield segment
                segment = []
            segment.append(current)
        else:
            counts["barrier_marks"] += j - i
            if segment:
                yield segment
                segment = []
        i = j
    if segment:
        yield segment


def interval(mark, field):
    value = mark.values[field]
    return (
        mark.count is not None and mark.count >= 2
        and value is not None and Decimal(".20") <= value <= Decimal("2.50")
        and value <= mark.duration
    )


def features(current, buzz, prior, first, gap):
    anchor_depth = current.values["depth_first"]
    buzz_depth = buzz.values["depth_first"]
    return [
        float(anchor_depth),
        float(current.values["pitch_first"]),
        float(anchor_depth - buzz_depth),
        float((buzz_depth - prior.values["depth_first"]) / (buzz.start - prior.start)),
        float(np.log1p(float(current.start - first))),
        float(np.log1p(float(buzz.duration))),
        float(np.log(float(prior.values["ICI_med"]))),
        float(np.log1p(float(gap))),
    ]


def select(segment, tag, counts):
    prior_rc = None
    for i, current in enumerate(segment):
        if current.label != "RC":
            continue
        if i > 0 and segment[i - 1].label == "BUZZ":
            buzz = segment[i - 1]
            gap = current.start - buzz.end
            depths = (buzz.values["depth_first"], current.values["depth_first"])
            pause = buzz.values["pausedur"]
            counts["buzz_rc_candidates"] += 1
            if buzz.next_label not in (None, "", "NA", "RC"):
                counts["next_label_disagreement"] += 1
            if not (0 < gap <= 60 and pause is not None and abs(gap - pause) <= Decimal(".1")):
                counts["gap_or_clock"] += 1
            elif any(depth is None or depth < 200 for depth in depths):
                counts["depth"] += 1
            elif prior_rc is None or prior_rc.values["depth_first"] is None:
                counts["prior_rc"] += 1
            elif current.values["pitch_first"] is None:
                counts["anchor_pitch"] += 1
            elif not interval(current, "ICI_first"):
                counts["target_interval"] += 1
            else:
                counts["eligible"] += 1
                vector = features(current, buzz, prior_rc, segment[0].start, gap)
                yield {
                    "tag": tag, "date": tag[:-1], "start": str(current.start),
                    "buzz_start": str(buzz.start), "previous_rc_start": str(prior_rc.start),
                    "x": vector, "gap": float(gap), "phase_age": float(current.start - segment[0].start),
                    "y": float(np.log(float(current.values["ICI_first"]))),
                }
        if interval(current, "ICI_med"):
            prior_rc = current


def scaled(train, test):
    keep = np.ptp(train, axis=0) > 0
    center = train[:, keep].mean(axis=0)
    sd = train[:, keep].std(axis=0)
    return (train[:, keep] - center) / sd, (test[:, keep] - center) / sd, keep, sd


def fit_fold(train, test):
    train_x = np.array([case["x"] for case in train])
    test_x = np.array([case["x"] for case in test])
    train_y = np.array([case["y"] for case in train])
    if np.ptp(train_y) == 0 or np.ptp(train_x[:, -1]) == 0:
        raise ValueError("constant training cue or outcome")
    common, held, keep, _ = scaled(train_x[:, :-1], test_x[:, :-1])
    squares = np.flatnonzero(keep) < 5
    quadratic, quadratic_held, _, _ = scaled(common[:, squares] ** 2, held[:, squares] ** 2)
    one = np.column_stack((np.ones(len(train)), common, quadratic))
    one_held = np.column_stack((np.ones(len(test)), held, quadratic_held))
    gap, gap_held, _, gap_sd = scaled(train_x[:, -1:], test_x[:, -1:])

    def ridge(design):
        penalty = np.eye(design.shape[1])
        penalty[0, 0] = 0
        return np.linalg.lstsq(
            np.vstack((design, penalty)),
            np.concatenate((train_y, np.zeros(design.shape[1]))),
            rcond=None,
        )[0]

    base = one_held @ ridge(one)
    beta = ridge(np.column_stack((one, gap)))
    added = np.column_stack((one_held, gap_held)) @ beta
    q25, median, q75 = np.quantile(train_x[:, -1], [.25, .5, .75])
    contrast = float(beta[-1] * (q75 - q25) / gap_sd[0])
    return base, added, contrast, (float(q25), float(median), float(q75))


def score(cases):
    dates = defaultdict(list)
    for case in cases:
        dates[case["date"]].append(case)
    supported = {key: val for key, val in sorted(dates.items()) if len(val) >= 10}
    small = {key: len(val) for key, val in sorted(dates.items()) if len(val) < 10}
    if len(supported) < 6 or sum(map(len, supported.values())) < 100:
        return {"verdict": "INCONCLUSIVE_SUPPORT", "small_dates": small, "days": {}}

    days = {}
    for date, test in supported.items():
        train = [case for other, group in supported.items() if other != date for case in group]
        try:
            base, added, contrast, quantiles = fit_fold(train, test)
        except (ValueError, np.linalg.LinAlgError) as error:
            return {"verdict": "INCONCLUSIVE_FIT", "error": str(error), "small_dates": small, "days": days}
        y = np.array([case["y"] for case in test])
        base_loss = float(np.mean((base - y) ** 2))
        added_loss = float(np.mean((added - y) ** 2))
        if base_loss == 0:
            return {"verdict": "INCONCLUSIVE_FIT", "error": "zero baseline error",
                    "small_dates": small, "days": days}
        below = sum(case["x"][-1] <= quantiles[1] for case in test)
        for case, a, b in zip(test, base.tolist(), added.tolist()):
            case.update(base=a, added=b, base_error=a - case["y"], added_error=b - case["y"])
        days[date] = {
            "n": len(test), "base": base_loss, "added": added_loss,
            "gain": 100 * (base_loss - added_loss) / base_loss, "contrast": contrast,
            "quantiles": quantiles, "low": below, "high": len(test) - below,
        }
    daily = list(days.values())
    gains = [day["gain"] for day in daily]
    avg = float(np.mean(gains))
    drop = [float(np.mean(gains[:i] + gains[i+1:])) for i in range(len(daily))]
    rng = random.Random(26123011)
    bootstrap = [float(np.mean(rng.choices(gains, k=len(gains)))) for _ in range(10000)]
    lo, hi = map(float, np.quantile(bootstrap, [.025, .975]))
    contrast = float(np.mean([day["contrast"] for day in daily]))
    sides = sum(day["low"] > 0 and day["high"] > 0 for day in daily)
    n = sum(day["n"] for day in daily)
    pooled = {key: sum(day[key] * day["n"] for day in daily) / n for key in ("base", "added")}
    if avg >= 1 and lo > 0 and contrast > 0 and min(drop) > 0 and 2 * sides >= len(days):
        verdict = "POSITIVE_ARCHIVE"
    elif 2 * sides >= len(days) and (avg <= 0 or contrast <= 0):
        verdict = "DIRECTIONAL_MISS"
    else:
        verdict = "INCONCLUSIVE"
    return {
        "verdict": verdict, "days": days, "small_dates": small, "n": n, "sides": sides,
        "gain": avg, "lo": lo, "hi": hi, "contrast": contrast, "pooled": pooled,
        "drop": drop, "drop_min": min(drop), "drop_max": max(drop),
        "base": float(np.mean([day["base"] for day in daily])),
        "added": float(np.mean([day["added"] for day in daily])),
        "worsened": sum(abs(case["added_error"]) > abs(case["base_error"]) for case in cases
                        if "base_error" in case),
    }


def extract(path):
    tags = read_tags(path)
    cases = []
    counts = {}
    for tag, rows in sorted(tags.items()):
        audit = Counter(rows=len(rows))
        ordered = ordered_marks(rows, audit)
        if ordered:
            for segment in segments(*ordered, audit):
                cases.extend(select(segment, tag, audit))
        counts[tag] = dict(audit)
    return cases, counts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("predictions", type=Path)
    args = parser.parse_args()
    cases, counts = extract(args.input)
    results = score(cases)
    args.predictions.write_text(json.dumps(
        {"cases": cases, "audit": counts, "summary": results}, indent=2, allow_nan=False
    ) + "\n", encoding="utf-8")
    audit = sum((Counter(item) for item in counts.values()), Counter())
    print("AUDIT " + " ".join(f"{key}={value}" for key, value in sorted(audit.items())))
    print("SMALL_DATES " + json.dumps(results["small_dates"]))
    for date, day in results["days"].items():
        q25, median, q75 = np.expm1(day["quantiles"])
        print(f"DATE {date} n={day['n']} base={day['base']:.6f} added={day['added']:.6f} "
              f"gain={day['gain']:+.4f}% contrast={day['contrast']:+.6f} "
              f"gap_train_q25_median_q75={q25:.3f}/{median:.3f}/{q75:.3f} "
              f"low_high={day['low']}/{day['high']}")
    if "gain" in results:
        print("SCORE n={n} dates={dates} base={base:.6f} added={added:.6f} gain={gain:+.4f}%"
              .format(dates=len(results["days"]), **results))
        print("UNCERTAINTY ci=[{lo:+.4f}%,{hi:+.4f}%] drop=[{drop_min:+.4f}%,{drop_max:+.4f}%] "
              "contrast={contrast:+.6f} both_sides={sides} worsened={worsened}".format(**results))
        print("POOLED base={base:.6f} added={added:.6f}".format(**results["pooled"]))
    print("VERDICT " + results["verdict"])


if __name__ == "__main__":
    main()
