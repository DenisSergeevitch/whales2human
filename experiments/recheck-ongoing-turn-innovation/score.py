"""Frozen comparison of marked outside openings with matched earlier moments."""

import argparse
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from decimal import Decimal
import hashlib
import json
import math
import os
from pathlib import Path
import random
from statistics import mean

for variable in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[variable] = "1"

import numpy as np
from scipy.io import loadmat


RETAG = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
# Copies of the frozen S06 pins and S1639B attachment endpoints, for sparse checkouts.
TAGS = {
    "sw106a": ("2014-04-16", "sw14_106a", 9925, 30598, 30568,
               "22565bea4ff573ea949fd30f37bd0ce32a242f5a995c503c2feaa39929d7460c"),
    "sw061b": ("2015-03-02", "sw15_061b", 0, 26738, 26708,
               "3d3e087e4a81676b1d643f9f92687da0fd6879458521642f6cadafb7111f8861"),
    "sw078a": ("2015-03-19", "sw15_078a", 0, 35538, 35508,
               "d5ddb1935a153bfd8e9d95d2ba59e22f3a9465989e3c7f15a3b68f5ace7a011c"),
    "sw085a": ("2015-03-26", "sw15_085a", 0, 34153, 34123,
               "4eb203ba4c8e54d6a8531677f4bcaae9f7388c2899bfa65f1e012993b87491bc"),
    "sw090b": ("2015-03-31", "sw15_090b", 0, 32423, 28329,
               "277e832d6a0729ed0b7a0fae3a1127c0dbfc4d0a2aebe724612671b1613c7ff8"),
    "sw097a": ("2015-04-07", "sw15_097a", 0, 23060, 23030,
               "10bc24d323132cfc7db2fbde61b60b9dd98e6ec460ed84d7e96b86cac378aac5"),
    "sw100b": ("2015-04-10", "sw15_100b", 0, 33917, 33887,
               "4d379bf111dc7341e2115b9fc4dc101b877f0358a546630e89f8c696a008467b"),
    "sw103a": ("2016-04-12", "sw16_103a", 0, 22118, 22088,
               "5a6a8e10032a2e332dacbd10a29df5ffca0023308f6287500fb1381a1717171d"),
}
ALTERNATES = {"sw078a": ("sw078c", Decimal("-2466.838")),
              "sw090b": ("sw090a", Decimal("1449.715"))}
CALIPERS = (2, 2, 2, 10, 10, 10, 1, 1)
GAP_TOLERANCE = Decimal("0.002")
ONSET_TOLERANCE = Decimal("0.10")


def checked(path, digest):
    with path.open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != digest:
            raise ValueError(f"Unexpected input digest: {path.name}")
    return path


def number(value):
    result = Decimal(value or "NaN")
    return result if result.is_finite() else None


def integer(value):
    result = number(value)
    return int(result) if result is not None and result == int(result) else None


@dataclass(frozen=True)
class Mark:
    line: int
    rec: str
    t: Decimal
    focal: int | None
    whale: int | None
    identity: int | None
    count: int | None
    gaps: tuple
    clicks: tuple

    @property
    def role(self):
        if self.focal == 1 and self.whale == 1:
            return "focal"
        if self.focal == 0 and self.whale is not None and self.whale > 1:
            return "outside"
        return "unresolved"

    @property
    def complete(self):
        return self.count is not None and 3 <= self.count <= 41 and len(self.clicks) == self.count


def read_marks(path):
    grouped = defaultdict(list)
    missing = defaultdict(list)
    with checked(path, RETAG).open(encoding="utf-8-sig", newline="") as stream:
        for line, row in enumerate(csv.DictReader(stream), 2):
            tag = row["Tag"]
            if tag not in TAGS and tag not in {v[0] for v in ALTERNATES.values()}:
                continue
            t = number(row["TsTo"])
            if t is None:
                missing[tag].append(line)
                continue
            count = integer(row["nClicks"])
            gaps = []
            clicks = [t]
            for index in range(1, min(count or 1, 41)):
                gap = number(row[f"ICI{index}"])
                if gap is None or gap <= 0:
                    break
                gaps.append(gap)
                clicks.append(clicks[-1] + gap)
            grouped[tag].append(Mark(line, row["REC"], t, integer(row["Focal"]), integer(row["Whale"]),
                                     integer(row["IDN"]), count, tuple(gaps), tuple(clicks)))
    return {tag: sorted(rows, key=lambda row: (row.t, row.line)) for tag, rows in grouped.items()}, missing


def ticks(t, third):
    return math.floor(10 * t), math.ceil(10 * third)


def prefix(row):
    return (len(row.gaps) >= 2 and min(row.gaps[:2]) >= Decimal("0.015")
            and sum(row.gaps[:2]) <= Decimal("1.00"))


def same_gaps(a, b, count):
    return len(a.gaps) >= count and len(b.gaps) >= count and all(
        abs(a.gaps[i] - b.gaps[i]) <= GAP_TOLERANCE for i in range(count)
    )


class Listing:
    def __init__(self, rows):
        self.marks = sorted((t, row.line) for row in rows for t in row.clicks)
        self.times = [t for t, _ in self.marks]
        self.roles = defaultdict(list)
        self.extents = {}
        self.focal = []
        for row in rows:
            self.roles[row.rec, row.role].append(row.t)
            if row.role == "focal":
                self.focal.append(row)
            self.extents.setdefault(row.rec, [row.t, row.t])[1] = row.t

    def collision(self, t, j, ignore=None):
        lo = bisect_left(self.times, t - ONSET_TOLERANCE)
        hi = bisect_right(self.times, Decimal(j) / 10)
        return any(line != ignore for _, line in self.marks[lo:hi])

    def duplicate(self, row):
        return any(abs(row.t - other.t) <= ONSET_TOLERANCE and same_gaps(row, other, 2)
                   for other in self.focal)

    def counts(self, rec, t):
        values = []
        for role in ("focal", "outside"):
            starts = self.roles[rec, role]
            values.append(bisect_left(starts, t) - bisect_left(starts, t - 10))
        return tuple(values)

    def covered(self, rec, lo, hi):
        start, end = self.extents[rec]
        return start <= Decimal(lo) / 10 and Decimal(hi) / 10 <= end


class Sensor:
    def __init__(self, head, pitch, depth, lower, upper):
        self.head, self.pitch, self.depth = head, pitch, depth
        self.lower, self.upper = lower, upper
        with np.errstate(invalid="ignore"):
            self.steps = (np.diff(head) + 180) % 360 - 180

    def bad_window(self, lo, hi):
        if lo < self.lower or hi >= min(self.upper, len(self.head)):
            return "bound"
        sample = slice(lo, hi + 1)
        depth, pitch, head = self.depth[sample], self.pitch[sample], self.head[sample]
        if not all(np.isfinite(data).all() for data in (head, pitch, depth)):
            return "nonfinite"
        if (depth < 2).any() or (np.abs(pitch) > 45).any():
            return "posture"
        if (np.abs(np.diff(depth)) > 1).any() or (np.abs(self.steps[lo:hi]) > 15).any():
            return "step"
        return None

    def delta(self, lo, hi):
        return float(self.steps[lo:hi].sum())

    def rates(self, w, sign):
        return [2 * sign * self.delta(end - 5, end) for end in range(w - 25, w + 1, 5)]

    def residual(self, k, j, sign):
        w = k - 5
        levels = self.rates(w, sign)
        centers = np.arange(-2.75, 0, 0.5)
        slope, intercept = np.linalg.lstsq(np.column_stack((centers, np.ones(6))), levels, rcond=None)[0]
        observed = sign * self.delta(j + 5, j + 30)
        midpoint = (j + 17.5 - w) / 10
        return observed, observed - 2.5 * (intercept + slope * midpoint), observed - 2.5 * mean(levels)


def load_sensor(root, tag, sensor_type):
    _, stem, on, off, upper, digest = TAGS[tag]
    path = checked(root / (stem + "prh10.mat"), digest)
    contents = loadmat(path, squeeze_me=True, variable_names=["p", "head", "pitch", "fs"])
    if contents["fs"] != 10:
        raise ValueError(f"Unsupported sample rate for {tag}")
    depth, head, pitch = contents["p"], contents["head"], contents["pitch"]
    if not (depth.ndim == head.ndim == pitch.ndim == 1 and len(depth) == len(head) == len(pitch)):
        raise ValueError(f"Incompatible sensor fields for {tag}")
    return sensor_type(np.degrees(head), np.degrees(pitch), depth, 10 * max(120, on + 30),
                       10 * min(off - 30, upper))


@dataclass(frozen=True)
class Origin:
    t: Decimal
    k: int
    j: int
    sign: int
    feature: tuple

    @property
    def interval(self):
        return self.k - 95, self.j + 30


def history(sensor, t, k, j, activity):
    fault = sensor.bad_window(k - 95, k - 5)
    if fault:
        return None, "history_" + fault
    end = k - 5
    rates = [2 * sensor.delta(pos - 5, pos) for pos in range(end, end - 90, -5)]
    sign = 1 if rates[0] >= 0 else -1
    age = next((i for i, rate in enumerate(rates) if sign * rate < 1 - 1e-10), 18)
    if age < 6:
        return None, "sweep"
    latest = mean(rates[:2])
    values = (sign * latest, sign * (latest - mean(rates[2:6])), age * 0.5,
              abs(sensor.delta(end - 5 * age, end)), sensor.depth[end], sensor.pitch[end], *activity)
    return Origin(t, k, j, sign, values), None


def overlaps(interval, reserved):
    low, high = interval
    return any(low <= stop and start <= high for start, stop in reserved)


def distance(a, b):
    if a.sign != b.sign:
        return None
    normalized = [abs(m - n) / limit for m, n, limit in zip(a.feature, b.feature, CALIPERS)]
    if max(normalized) > 1 + 1e-10:
        return None
    return round(sum(normalized), 9)


def schedule(rows, listing, sensor, tick_function):
    focal_ids = {r.identity for r in listing.focal if r.identity is not None and r.identity > 0}
    scheduled = []
    reserved = []
    excluded = []
    for row in rows:
        if row.role != "outside":
            reason = "role"
        elif len(focal_ids) != 1:
            reason = "identity"
        elif not prefix(row):
            reason = "prefix"
        else:
            k, j = tick_function(row.t, row.clicks[2])
            interval = k - 95, j + 30
            reason = None
            if listing.duplicate(row):
                reason = "duplicate"
            elif listing.collision(row.t, j, row.line):
                reason = "collision"
            elif not listing.covered(row.rec, *interval):
                reason = "excerpt"
            else:
                origin, reason = history(sensor, row.t, k, j, listing.counts(row.rec, row.t))
                if reason is None and overlaps(interval, reserved):
                    reason = "scheduled_overlap"
            if reason is None:
                scheduled.append((row, origin))
                reserved.append(interval)
                continue
        excluded.append((row.line, reason))
    return scheduled, reserved, excluded


def choices(row, real, listing, sensor, reserved, audit):
    for lag in range(24, 97, 6):
        t, k, j = real.t - lag, real.k - lag * 10, real.j - lag * 10
        interval = k - 95, j + 30
        if overlaps(interval, reserved):
            audit["overlap"] += 1
        elif not listing.covered(row.rec, *interval):
            audit["excerpt"] += 1
        elif listing.collision(t, j):
            audit["listed_click"] += 1
        else:
            control, fault = history(sensor, t, k, j, listing.counts(row.rec, t))
            if fault:
                audit[fault] += 1
            elif control.sign != real.sign:
                audit["sign"] += 1
            else:
                separation = distance(real, control)
                if separation is None:
                    audit["caliper"] += 1
                else:
                    audit["eligible"] += 1
                    yield separation, lag, control


def source_witness(row, same, other, offset):
    if not row.complete:
        return "incomplete"

    def compatible(a, b, delay):
        return (a.count == b.count and b.complete
                and abs(b.t - a.t - delay) <= ONSET_TOLERANCE
                and same_gaps(a, b, a.count - 1))

    candidates = [b for b in other if compatible(row, b, offset)]
    if len(candidates) != 1:
        return "ambiguous" if candidates else "unlinked"
    b = candidates[0]
    if sum(compatible(b, a, -offset) for a in same) != 1:
        return "ambiguous"
    if row.role == b.role == "focal":
        return "disputed"
    return "linked_focal" if b.role == "focal" else "linked_nonfocal"


def readout(sensor, origin):
    observed, trend, constant = sensor.residual(origin.k, origin.j, origin.sign)
    _, lead, _ = sensor.residual(origin.k - 60, origin.j - 60, origin.sign)
    return observed, trend, constant, lead


def shifted(sensor, real, control, shift):
    origins = []
    for origin in (real, control):
        k, j = origin.k + shift, origin.j + shift
        new, fault = history(sensor, origin.t, k, j, origin.feature[-2:])
        if fault or new.sign != origin.sign or sensor.bad_window(k - 5, j + 30):
            return None
        origins.append(new)
    if distance(*origins) is None:
        return None
    return [readout(sensor, origin) for origin in origins]


def pairs(rows, other, offset, sensor, tick_function):
    listing = Listing(rows)
    scheduled, reserved, excluded = schedule(rows, listing, sensor, tick_function)
    decisions = [{"line": line, "reason": reason} for line, reason in excluded]
    for row, real in scheduled:
        audit = Counter()
        seen = list(choices(row, real, listing, sensor, reserved, audit))
        if not seen:
            decisions.append({"line": row.line, "reason": "unmatched", "earlier_filters": dict(audit)})
            continue
        separation, lag, control = min(seen, key=lambda value: value[:2])
        reserved.append(control.interval)
        real_fault = sensor.bad_window(real.k - 5, real.j + 30)
        control_fault = sensor.bad_window(control.k - 5, control.j + 30)
        decision = {"line": row.line, "lag": lag, "sign": real.sign, "distance": separation,
                    "real_fault": real_fault, "control_fault": control_fault, "earlier_filters": dict(audit)}
        if real_fault or control_fault:
            decision["reason"] = "followup"
        else:
            decision["reason"] = "scored"
            decision["nominal"] = [readout(sensor, origin) for origin in (real, control)]
            decision["minus"] = shifted(sensor, real, control, -5)
            decision["plus"] = shifted(sensor, real, control, 5)
            if offset is not None:
                decision["source"] = source_witness(row, rows, other, offset)
                decision["decoys"] = [source_witness(row, rows, other, offset + step)
                                      for step in range(-10, 11) if step]
        decisions.append(decision)
    return sorted(decisions, key=lambda d: d["line"])


def run(annotation, directory, sensor_type=Sensor, tick_function=ticks):
    marks, missing = read_marks(annotation)
    output = {}
    for tag, spec in TAGS.items():
        other, offset = ALTERNATES.get(tag, (None, None))
        sensor = load_sensor(directory, tag, sensor_type)
        decisions = pairs(marks[tag], marks.get(other, []), offset, sensor, tick_function)
        decisions.extend({"line": line, "reason": "missing_onset"} for line in missing[tag])
        output[spec[0]] = decisions
    return output


def daily(rows, key, common=None):
    pair_values = [row[key] for row in rows if row["reason"] == "scored"
                   and (common is None or row[common] is not None)]
    if not pair_values:
        return {"n": 0}
    columns = [mean(real[i] - pseudo[i] for real, pseudo in pair_values) for i in range(4)]
    return {"n": len(pair_values), "real": mean(pair[0][1] for pair in pair_values),
            "earlier": mean(pair[1][1] for pair in pair_values), "observed": columns[0],
            "trend": columns[1], "constant": columns[2], "lead": columns[3],
            "after_minus_lead": columns[1] - columns[3]}


def bootstrap(values):
    rng = random.Random(26122602)
    estimates = sorted(mean(rng.choice(values) for _ in values) for _ in range(9999))
    return [float(np.interp(p * (len(estimates) - 1), range(len(estimates)), estimates))
            for p in (.025, .975)]


def summarize(cases):
    nominal = {date: daily(rows, "nominal") for date, rows in cases.items()}
    controls = {}
    for key in ("minus", "plus"):
        controls[key] = {
            "nominal": {date: daily(rows, "nominal", key) for date, rows in cases.items()},
            "shifted": {date: daily(rows, key, key) for date, rows in cases.items()},
        }
    included = sorted(date for date, value in nominal.items() if value["n"] >= 5)
    fields = ("real", "earlier", "observed", "trend", "constant", "lead", "after_minus_lead")

    def balanced(dates, values):
        return {field: mean(values[date][field] for date in dates) for field in fields} if dates else {}

    scored_dates = sorted(date for date, value in nominal.items() if value["n"])
    if included:
        result = balanced(included, nominal)
        intervals = {key: bootstrap([nominal[date][key] for date in included])
                     for key in ("trend", "after_minus_lead")}
    else:
        result, intervals = {}, {}
    omissions = {date: balanced([d for d in included if d != date], nominal) for date in included}
    omissions["wearer"] = balanced([d for d in included if d not in
                                    ("2015-03-19", "2015-03-26", "2015-03-31")], nominal)
    largest_scored = min(scored_dates, key=lambda date: (-nominal[date]["n"], date)) if scored_dates else None
    gate_controls = {}
    for key, values in controls.items():
        dates = sorted(date for date, value in values["shifted"].items() if value["n"] >= 5)
        gate_controls[key] = {"dates": dates,
                              **{name: balanced(dates, data) for name, data in values.items()}}
    verdict = "coverage inconclusive"
    if len(included) >= 4 and all(len(value["dates"]) >= 4 for value in gate_controls.values()):
        sensitivity = [value for name, value in omissions.items() if name != "wearer"]
        sensitivity.extend(value[variant] for value in gate_controls.values()
                           for variant in ("nominal", "shifted"))
        stable = all(value["trend"] > 0 and value["after_minus_lead"] > 0 for value in sensitivity)
        if result["trend"] >= 3 and min(value[0] for value in intervals.values()) > 0 and stable:
            verdict = "supported exploratory excess"
        elif intervals["trend"][1] < 3 or intervals["after_minus_lead"][1] <= 0:
            verdict = "specified excess failed"
        else:
            verdict = "effect inconclusive"
    funnel = {date: dict(Counter(row["reason"] for row in rows)) for date, rows in cases.items()}
    source = Counter(row["source"] for rows in cases.values() for row in rows if "source" in row)
    source_decoys = Counter(status for rows in cases.values() for row in rows for status in row.get("decoys", []))
    followup = dict(Counter(side + ":" + row[side + "_fault"] for rows in cases.values() for row in rows
                            if row["reason"] == "followup" for side in ("real", "control")
                            if row[side + "_fault"] is not None))
    earlier_filters = Counter()
    for rows in cases.values():
        for row in rows:
            earlier_filters.update(row.get("earlier_filters", {}))
    return {"funnel": funnel, "earlier_filters": dict(earlier_filters), "followup": followup,
            "daily": nominal, "clocks": controls,
            "scored_pairs": sum(row["n"] for row in nominal.values()), "supported_dates": included,
            "descriptive_all_dates": balanced(scored_dates, nominal), "eligible_date_mean": result,
            "intervals": intervals, "omissions": omissions, "largest_scored_date": largest_scored,
            "clock_gates": gate_controls, "source": dict(source), "offset_decoys": dict(source_decoys),
            "verdict": verdict}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("annotation", type=Path)
    parser.add_argument("sensors", type=Path)
    parser.add_argument("--cases", type=Path, help="External private JSON of all decisions")
    args = parser.parse_args()
    cases = run(args.annotation, args.sensors)
    if args.cases:
        args.cases.write_text(json.dumps(cases, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summarize(cases), indent=2))


if __name__ == "__main__":
    main()
