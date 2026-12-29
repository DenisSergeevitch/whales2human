"""Input handling and fixed opportunity accounting for the local phase test."""
import argparse
from bisect import bisect_left
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass, replace
from decimal import Decimal
from functools import lru_cache
from hashlib import file_digest
from itertools import accumulate, product
import json
from math import ceil, floor
from pathlib import Path

import numpy as np
from scipy.io import loadmat

D = Decimal
PAIRS = (
    ("14_119a", "14_119b", D("-1870.161"), "2014-04-29", "119"),
    ("15_078a", "15_078c", D("-2466.838"), "2015-03-19", "078"),
    ("15_090a", "15_090b", D("-1449.715"), "2015-03-31", "090/091"),
    ("15_091a", "15_091b", D("-2000.202"), "2015-04-01", "090/091"),
)
WEAR = {
    "106a": (9925, 30598), "114b": (0, 23339), "119a": (697, 33363),
    "119b": (0, 31572), "061b": (0, 26738), "078a": (0, 35538),
    "078c": (0, 36143), "085a": (0, 34153), "090a": (0, 36851),
    "090b": (0, 32423), "091a": (0, 31504), "091b": (5373, 29500),
    "097a": (0, 23060), "100b": (0, 33917),
}
FAULT = {
    "106a": [(0, 1.2)], "114b": [(0, 1.2)], "119a": [(0, 1.2)],
    "119b": [(0, 1.2), (1021.2, 1021.3), (2819.8, 2819.8)],
    "061b": [(0, 1.1)], "078a": [(0, 1.2), (3999.1, 3999.1)],
    "090b": [(0, 1)], "091b": [(0, 1.1)], "100b": [(0, 1)],
}
BREAKS = {"078c": 16346, "091a": 6432}
STRICT = {**BREAKS, "090b": 28329}
GRID_TAGS = {"106a", "114b", "119b", "061b", "078a", "085a", "090b", "097a", "100b"}
FREQUENCIES = tuple(range(10, 36))
HALF = D(".5")
ZERO = D(0)
TOL = D(".002")
OFFSETS = (-HALF, ZERO, HALF)
TAU = 2 * np.pi


@dataclass(frozen=True)
class Mark:
    tag: str
    line: int
    start: Decimal
    count: int
    gaps: tuple
    role: str

    @property
    def complete(self):
        return 1 <= self.count <= 41 and len(self.gaps) == self.count - 1

    @property
    def end(self):
        return self.start + sum(self.gaps)

    @property
    def clicks(self):
        return tuple(accumulate(self.gaps, initial=self.start)) if self.complete else (self.start,)


@dataclass(frozen=True)
class Record:
    pressure: np.ndarray
    pitch: np.ndarray
    marks: list
    clicks: list
    starts: list


def verify(path, expected):
    with path.open("rb") as stream:
        actual = file_digest(stream, "sha256").hexdigest()
    if actual != expected:
        raise ValueError(f"Unexpected SHA-256 for {path.name}: {actual}")


def read_inputs(csv_file, first, second):
    pins = {}
    for line in Path(__file__).with_name("inputs.sha256").read_text().splitlines():
        digest, name = line.split()
        pins[Path(name).name] = digest
    verify(csv_file, pins["dswp-2014-2016-retagged-maor-2025.csv"])
    codes = {name[5:9]: name[2:-9] for name in pins if name.endswith("prh10.mat")}
    marks = defaultdict(list)
    with csv_file.open(encoding="utf-8-sig", newline="") as stream:
        for i, row in enumerate(csv.DictReader(stream), 2):
            tag = codes.get(row["Tag"][2:])
            if tag is None:
                continue
            count = int(row["nClicks"])
            gaps = tuple(D(row[f"ICI{k}"]) for k in range(1, count)) if 1 <= count <= 41 else ()
            focal, whale = row["Focal"], row["Whale"]
            role = "A" if (focal, whale) == ("1.0", "1") else (
                "B" if focal == "0.0" and whale not in ("", "1") else "?"
            )
            marks[tag].append(Mark(tag, i, D(row["TsTo"]), count, gaps, role))
    records = {}
    for name in sorted(pins):
        if not name.endswith("prh10.mat"):
            continue
        tag = name[2:-9]
        rows = marks[tag]
        file = first / name if (first / name).is_file() else second / name
        verify(file, pins[name])
        mat = loadmat(file, squeeze_me=True, variable_names=["p", "pitch", "fs"])
        if mat["fs"] != 10 or len(mat["p"]) != len(mat["pitch"]):
            raise ValueError(f"Unexpected sensor layout: {name}")
        records[tag] = Record(
            mat["p"], np.rad2deg(mat["pitch"]), rows,
            sorted((click, mark.line) for mark in rows for click in mark.clicks),
            sorted((mark.start, mark.line) for mark in rows),
        )
    expected = {tag for pair in PAIRS for tag in pair[:2]}
    expected |= {name[2:-9] for name in pins if name[5:9] in GRID_TAGS}
    if set(records) != expected:
        raise ValueError("Expected exactly the registered sensor series")
    return records


def valid(m):
    return 3 <= m.count <= 41 and m.complete and min(m.gaps) > 0


def score_links(xs, ys, offset):
    """Check fingerprints before endpoint windows and role screens."""
    pools = defaultdict(list)
    for y in ys:
        if valid(y):
            pools[y.count].append(y)
    clock, double = [], set()
    for x in filter(valid, xs):
        for y in pools[x.count]:
            if any(abs(g - h) > TOL for g, h in zip(x.gaps, y.gaps)):
                continue
            if x.role == y.role == "A":
                double.update((x.line, y.line))
            if abs(y.start - x.start - offset) <= HALF and abs(y.end - x.end - offset) <= HALF:
                clock.append((x, y))
    return clock, double


def check_links(xs, ys, offset):
    """Enumerate clock candidates by bounds, then look up the matching fingerprint."""
    pools = defaultdict(list)
    for mark in xs + ys:
        if valid(mark):
            pools[mark.tag, mark.count].append(mark)
    clock, double = [], set()
    for count in range(3, 42):
        left = pools[xs[0].tag, count]
        right = sorted(pools[ys[0].tag, count], key=lambda m: m.start)
        starts = [mark.start for mark in right]
        for x in left:
            first = bisect_left(starts, x.start + offset - HALF)
            last = bisect_left(starts, x.start + offset + HALF + D("1e-20"))
            for y in right[first:last]:
                if abs(y.end - x.end - offset) <= HALF and max(map(abs, (
                    g - h for g, h in zip(x.gaps, y.gaps)
                ))) <= TOL:
                    clock.append((x, y))
        for x, y in product((m for m in left if m.role == "A"), (
            m for m in right if m.role == "A"
        )):
            if all(g - TOL <= h <= g + TOL for g, h in zip(x.gaps, y.gaps)):
                double.update((x.line, y.line))
    return clock, double


def assignments(records, link):
    result = {}
    audit = []
    for x_tag, y_tag, offset, date, group in PAIRS:
        xs, ys = records[x_tag].marks, records[y_tag].marks
        clock, double = link(xs, ys, offset)
        degree = Counter(mark.line for pair in clock for mark in pair)
        roles_available = any(m.role == "A" for m in xs) and any(m.role == "A" for m in ys)
        retained = []
        for x, y in sorted(clock, key=lambda pair: (pair[0].line, pair[1].line)):
            reason = "linked"
            if degree[x.line] != 1 or degree[y.line] != 1:
                reason = "ambiguous"
            elif {x.role, y.role} != {"A", "B"}:
                reason = "roles"
            elif x.line in double or y.line in double:
                reason = "double wearer"
            elif not roles_available:
                reason = "no wearer"
            else:
                retained.append((x, y) if x.role == "A" else (y, x))
            audit.append({"date": date, "rows": [x.line, y.line], "status": reason})
        retained.sort(key=lambda pair: (
            next(m.start for m in pair if m.tag == x_tag), pair[0].line, pair[1].line
        ))
        result[date] = (retained, group)
    return result, audit


def crosses(tag, start, stop):
    code = tag[3:]
    return code in BREAKS and start <= BREAKS[code] < stop


def segment(record, tag, start, stop):
    code = tag[3:]
    i, j = ceil(10 * start), ceil(10 * stop)
    lo, hi = WEAR[code]
    if not lo * 10 <= i < j <= min(hi * 10, len(record.pitch)):
        return None
    if crosses(tag, start, stop):
        return None
    for left, right in FAULT.get(code, []):
        if start <= D(str(right)) + 1 and stop > D(str(left)) - 1:
            return None
    pressure, pitch = record.pressure[i:j], record.pitch[i:j]
    if not (np.all(np.isfinite(pressure)) and np.all(np.isfinite(pitch))):
        return None
    return i, pressure, pitch


@lru_cache(maxsize=None)
def design(n, freq):
    t = np.arange(n) / 10
    linear = np.column_stack((np.ones(n), t - np.mean(t)))
    angle = TAU * freq / 100 * t
    return np.column_stack((linear, np.cos(angle), np.sin(angle)))


@lru_cache(maxsize=None)
def pinv(n, freq):
    return np.linalg.pinv(design(n, freq))


@lru_cache(maxsize=None)
def projection(n, freq):
    x = design(n, freq)
    trend = x[:, :2]
    waves = x[:, 2:]
    adjusted = waves - trend @ np.linalg.lstsq(trend, waves, rcond=None)[0]
    return trend, waves, adjusted, np.linalg.inv(adjusted.T @ adjusted)


def fit_matrix(y, freq):
    x = design(len(y), freq)
    beta = pinv(len(y), freq) @ y
    residual = y - x @ beta
    t = x[:, 1]
    centered = y - np.mean(y)
    linear_residual = centered - t * (centered @ t / (t @ t))
    return beta[2:], residual @ residual, linear_residual @ linear_residual


def fit_projected(y, freq):
    trend, waves, adjusted, inverse = projection(len(y), freq)
    detrended = y - trend @ np.linalg.lstsq(trend, y, rcond=None)[0]
    amplitudes = inverse @ (adjusted.T @ detrended)
    residual = detrended - adjusted @ amplitudes
    return amplitudes, np.sum(residual ** 2), np.sum(detrended ** 2)


def fit_stats(fit, data, freq, reference):
    i, _, y = data
    (c, s), error, total = fit(y, freq)
    phase = np.arctan2(-s, c) / TAU + freq / 100 * float(reference - D(i) / 10)
    return float(phase % 1), float(np.hypot(c, s)), float(1 - error / total) if total > 0 else 0


def history_fit(fit, record, tag, start, end):
    data = segment(record, tag, start - 16, start)
    if data is None:
        return "history sensor", None
    _, pressure, y = data
    depth = float(np.median(pressure))
    if depth < 20:
        return "shallow", None
    best, minimum = 0, float("inf")
    for freq in FREQUENCIES:
        _, sse, _ = fit(y, freq)
        if sse < minimum - 1e-12:
            best, minimum = freq, sse
    phase, amplitude, explained = fit_stats(fit, data, best, end)
    if amplitude < .5 or explained < .40:
        return "weak history", None
    slope = np.polyfit(np.arange(len(pressure)) / 10, pressure, 1)[0]
    return "ok", {"freq": best, "prior": phase, "depth": depth, "slope": float(slope)}


def followup(fit, record, tag, start, end, freq):
    issue = end + HALF
    data = segment(record, tag, issue, issue + 12)
    if data is None or crosses(tag, start - 16, issue + 12):
        return "target sensor", None
    phase, amplitude, explained = fit_stats(fit, data, freq, end)
    if amplitude < .25 or explained < .20:
        return "weak target", None
    return "ok", (data, phase, amplitude)


def interference(record, m, start, issue):
    for click in m.clicks:
        i = bisect_left(record.clicks, (click - D(".003"), 0))
        while i < len(record.clicks) and record.clicks[i][0] <= click + D(".003"):
            if record.clicks[i][1] != m.line:
                return True
            i += 1
    return any(start <= x.start < issue + 12 and x.line != m.line for x in record.marks)


def reconstruct(records, assigned, fit, offsets=(ZERO, ZERO), translation=0, check_cutoff=False):
    cases = []
    for date, (pairs, group) in assigned.items():
        reserved = {}
        for a, b in pairs:
            role_rows = []
            for m, offset in zip((a, b), offsets):
                start = m.start + offset + translation
                end = m.end + offset + translation
                record = records[m.tag]
                status, history = history_fit(fit, record, m.tag, start, end)
                role_rows.append((m, record, start, end, status, history))
            row = {
                "date": date, "group": group, "rows": [a.line, b.line],
                "history": [item[4] for item in role_rows],
                "long_competitor": [any(
                    x.count > 41 and x.line != m.line and start - 16 <= x.start < end + HALF + 12
                    for x in record.marks
                ) for m, record, start, end, _, _ in role_rows],
            }
            cases.append(row)
            if row["history"] != ["ok", "ok"]:
                row["status"] = "history"
                continue
            if any(start - 16 < reserved.get(m.tag, ZERO)
                   for m, _, start, _, _, _ in role_rows):
                row["status"] = "spacing"
                continue
            row["status"] = "issued"
            row["roles"] = []
            row["target"] = []
            row["strict"] = all(m.tag[3:] not in STRICT or end + HALF + 12 <= STRICT[m.tag[3:]]
                                for m, _, _, end, _, _ in role_rows)
            row["clean"] = True
            for m, record, start, end, _, history in role_rows:
                issue = end + HALF
                if check_cutoff:
                    cutoff = ceil(10 * issue)
                    hidden_pitch = record.pitch.copy()
                    hidden_pressure = record.pressure.copy()
                    hidden_pitch[cutoff:] = np.nan
                    hidden_pressure[cutoff:] = np.nan
                    hidden = replace(record, pitch=hidden_pitch, pressure=hidden_pressure)
                    if history_fit(fit, hidden, m.tag, start, end) != ("ok", history):
                        raise AssertionError("Later sensor samples changed the issued history")
                reserved[m.tag] = issue + 12
                role = dict(history)
                role["interval"] = float(end - start) * role["freq"] / 100
                role["recent_marks"] = sum(start - 16 <= t < issue and line != m.line
                                           for t, line in record.starts)
                reason, target = followup(fit, record, m.tag, start, end, role["freq"])
                row["target"].append(reason)
                if target is not None:
                    role["observed"] = target[1]
                row["roles"].append(role)
                row["clean"] &= not interference(record, m, start, issue)
    return cases


def complete(cases):
    return [c for c in cases if c.get("target") == ["ok", "ok"]]


def weights(rows):
    counts = Counter((row["group"], row["date"]) for row in rows)
    dates = Counter(group for group, _ in counts)
    return [1 / (counts[row["group"], row["date"]] * dates[row["group"]] * len(dates))
            for row in rows]


def distance(x, y):
    delta = abs(x - y) % 1
    return min(delta, 1 - delta)


def predictions(cases):
    results = []
    full = complete(cases)
    issued = [row for row in cases if row["status"] == "issued"]
    folds = {}
    for group in sorted({row["group"] for row in issued}):
        train = [row for row in full if row["group"] != group]
        phasors = []
        for role in (0, 1):
            circle = np.array([
                [np.exp(1j * TAU * (row["roles"][role]["observed"] - shift *
                                   row["roles"][role]["interval"])) for shift in (0, 1)]
                for row in train
            ])
            phasors.append(np.array(weights(train)) @ circle if train else np.zeros(2))
        folds[group] = phasors
    for row in issued:
        centers = folds[row["group"]]
        if any(np.any(np.abs(center) <= 1e-12) for center in centers):
            continue
        forecasts = []
        for role, center in zip(row["roles"], centers):
            end, start = np.angle(center) / TAU
            pred = (role["prior"], end % 1, (start + role["interval"]) % 1)
            values = [distance(item, role["observed"]) for item in pred] if "observed" in role else None
            forecasts.append({"phase": [float(x) for x in pred], "errors": values})
        results.append({**row, "forecasts": forecasts})
    return results


def contrasts(rows):
    if not rows:
        return {"n": 0}
    values = []
    for row in rows:
        (a0, ae, _), (b0, be, bs) = [f["errors"] for f in row["forecasts"]]
        values.append((a0 - ae, b0 - be, b0 - be - (a0 - ae), bs - be))
    totals = np.array(weights(rows)) @ np.array(values)
    return dict(zip(("A_gain", "B_gain", "role_gap", "B_end_vs_first"), map(float, totals)),
                n=len(rows), dates=dict(Counter(row["date"] for row in rows)))


def missing_bounds(rows):
    if not rows:
        return None
    low, high = [], []
    for row in rows:
        a, b = (item["errors"] for item in row["forecasts"])
        gain_a = a[0] - a[1] if a is not None else None
        gain_b = b[0] - b[1] if b is not None else None
        low.append((gain_b if gain_b is not None else -.5) -
                   (gain_a if gain_a is not None else .5))
        high.append((gain_b if gain_b is not None else .5) -
                    (gain_a if gain_a is not None else -.5))
    return [float(np.array(weights(rows)) @ np.array(v)) for v in (low, high)]


def by_date(cases):
    out = defaultdict(Counter)
    for row in cases:
        count = out[row["date"]]
        count[row["status"]] += 1
        for role, reason in zip("AB", row["history"]):
            count[f"{role} history {reason}"] += 1
        for role, reason in zip("AB", row.get("target", [])):
            count[f"{role} {reason}"] += 1
        if row.get("target") == ["ok", "ok"]:
            count["complete"] += 1
        if any(row["long_competitor"]):
            count["long competing mark"] += 1
    return out


def keys(rows):
    return {tuple(row["rows"]) for row in rows}


def subset(rows, common):
    return [row for row in rows if tuple(row["rows"]) in common]


def classify_plant(phase, end, start, prior):
    errors = {"end": distance(phase, end), "start": distance(phase, start),
              "continue": distance(phase, prior)}
    ordered = sorted(errors, key=errors.get)
    best, second = ordered[:2]
    return best if errors[best] + .05 <= errors[second] else "unresolved"


def calibration(records, fit, review_separation=False):
    by_tag = {}
    raw = []
    review = defaultdict(lambda: {"readable": 0, "separated": 0,
                                  "all": Counter(), "screened": Counter()})
    labels = ("end", "start", "continue", "drift")
    for tag, record in sorted(records.items()):
        if tag[3:] not in GRID_TAGS:
            continue
        lengths = [m.end - m.start for m in record.marks if m.role == "B" and m.complete
                   and 0 < m.end - m.start <= 4 and all(g > 0 for g in m.gaps)]
        counts = Counter()
        rates = {str(shift): Counter() for shift in OFFSETS}
        by_tag[tag] = {"retention": counts, "tested": rates}
        if not lengths:
            counts["no durations"] += 1
            continue
        for j in range(1, floor(WEAR[tag[3:]][1] / 40) + 1):
            end = D(j * 40)
            start = end - lengths[(j - 1) % len(lengths)]
            target_end = end + HALF + 12
            row = {"tag": tag, "grid": j}
            raw.append(row)
            reason = None
            for m in record.marks:
                if start - 16 <= m.start < target_end or (
                    m.complete and m.start < start - 16 <= m.end
                ) or (m.count > 41 and start - 30 <= m.start < start):
                    reason = "near annotation"
                    break
            if reason is None:
                reason, history = history_fit(fit, record, tag, start, end)
                if reason == "ok":
                    reason, follow = followup(fit, record, tag, start, end, history["freq"])
            row["status"] = reason
            counts[reason] += 1
            if reason != "ok":
                continue
            data, observed, amplitude = follow
            i, p, y = data
            time = (i + np.arange(len(y))) / 10 - float(end)
            f = history["freq"] / 100
            duration = float(end - start)
            background = y - amplitude * np.cos(TAU * (f * time + observed))
            phases = (
                f * time, f * (time + duration), f * time + history["prior"],
                f * time + history["prior"] + (-1) ** j * .25 * (time / 12.5) ** 2,
            )
            if review_separation:
                check = review[tag]
                check["readable"] += 1
                separated = min(distance(f * duration, 0), distance(history["prior"], 0)) >= .15
                check["separated"] += separated
            row["planted"] = {}
            for label, phase in zip(labels, phases):
                wave = amplitude * np.cos(TAU * phase)
                trace = background + wave
                measured, _, _ = fit_stats(fit, (i, p, trace), history["freq"], end)
                outcomes = []
                for shift in OFFSETS:
                    adjust = f * float(shift)
                    result = classify_plant(measured, -adjust, f * duration - adjust, history["prior"])
                    outcomes.append(result)
                    rates[str(shift)][f"{label} as {result}"] += 1
                row["planted"][label] = {"phase": measured, "calls": outcomes}
                if review_separation:
                    clean, _, _ = fit_stats(fit, (i, p, wave), history["freq"], end)
                    clean_call = classify_plant(clean, 0, f * duration, history["prior"])
                    for kind, call in (("with_residual", outcomes[1]), ("noise_free", clean_call)):
                        check["all"][f"{kind}_{label}_as_end"] += call == "end"
                        if separated:
                            check["screened"][f"{kind}_{label}_as_end"] += call == "end"
    pooled = {}
    for shift in OFFSETS:
        cols = {}
        for label in labels:
            cols[label] = {}
            for guess in ("end", "start", "continue", "unresolved"):
                rates = [data["tested"][str(shift)][f"{label} as {guess}"] /
                         data["retention"]["ok"] for data in by_tag.values() if data["retention"]["ok"]]
                cols[label][guess] = sum(rates) / len(rates) if rates else None
        pooled[str(shift)] = cols
    return {"tags": by_tag, "equal_tag_rates": pooled}, raw, review


def run(fit, link):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("retag", type=Path)
    parser.add_argument("sensor_dir", type=Path)
    parser.add_argument("extra_sensor_dir", type=Path)
    parser.add_argument("case_path", nargs="?", type=Path)
    parser.add_argument("--cases", type=Path)
    parser.add_argument("--review-separation", action="store_true",
                        help="report the post hoc phase separation assay at nominal alignment")
    args = parser.parse_args()
    if args.case_path and args.cases:
        parser.error("Use a single private case path")
    records = read_inputs(args.retag, args.sensor_dir, args.extra_sensor_dir)
    assigned, linkage = assignments(records, link)
    result = {"linkage": {date: dict(Counter(row["status"] for row in linkage if row["date"] == date))
                          for date in assigned}}
    scenarios = {}
    all_cases = {}
    for off in product(OFFSETS, repeat=2):
        name = ",".join(map(str, off))
        cases = reconstruct(records, assigned, fit, off, check_cutoff=off == (ZERO, ZERO))
        all_cases[name] = {"sensor": cases, "forecast": predictions(cases)}
        scenarios[name] = complete(all_cases[name]["forecast"])
    cases = all_cases["0,0"]["sensor"]
    nominal = scenarios["0,0"]
    earlier_cases = reconstruct(records, assigned, fit, translation=-32)
    earlier = complete(predictions(earlier_cases))
    common = keys(nominal) & keys(earlier)
    shared_offsets = set.intersection(*(keys(rows) for rows in scenarios.values()))
    result.update({
        "eligibility": by_date(cases),
        "nominal": contrasts(nominal),
        "cutoff_role_checks": 2 * sum(row["status"] == "issued" for row in cases),
        "nominal_readable_pairs": len(complete(cases)),
        "nominal_unscorable_after_readability": len(complete(cases)) - len(nominal),
        "earlier_readable_pairs": len(complete(earlier_cases)),
        "nominal_earlier_common_readable": len(keys(complete(cases)) & keys(complete(earlier_cases))),
        "offset_readable": {name: len(complete(block["sensor"])) for name, block in all_cases.items()},
        "offset_common_readable": len(set.intersection(*(
            keys(complete(block["sensor"])) for block in all_cases.values()
        ))),
        "missing_role_gap_bounds": missing_bounds(all_cases["0,0"]["forecast"]),
        "earlier_eligibility": by_date(earlier_cases),
        "earlier": contrasts(earlier),
        "nominal_common_earlier": contrasts(subset(nominal, common)),
        "earlier_common_nominal": contrasts(subset(earlier, common)),
        "strict_clock": contrasts([row for row in nominal if row["strict"]]),
        "interference": contrasts([row for row in nominal if row["clean"]]),
        "omissions": {g: contrasts([row for row in nominal if row["group"] != g])
                      for g in sorted({grp for _, grp in assigned.values()})},
        "offsets": {name: contrasts(rows) for name, rows in scenarios.items()},
        "offset_common": {name: contrasts(subset(rows, shared_offsets)) for name, rows in scenarios.items()},
    })
    def shared_direction(row):
        a, b = (role["slope"] for role in row["roles"])
        return abs(a) >= .1 and abs(b) >= .1 and a * b > 0
    result["context"] = {
        "same_vertical_direction": contrasts([r for r in nominal if shared_direction(r)]),
        "other_vertical_direction": contrasts([r for r in nominal if not shared_direction(r)]),
    }
    result["calibration"], controls, review = calibration(records, fit, args.review_separation)
    if args.review_separation:
        samples = {"all": "readable", "screened": "separated"}
        result["post_hoc_separation"] = {"tags": review, "equal_tag_rates": {
            subset: {metric: float(np.mean([row[subset][metric] / row[count]
                                            for row in review.values() if row[count]]))
                     for metric in sorted({key for row in review.values() for key in row[subset]})}
            for subset, count in samples.items()
        }}
    path = args.cases or args.case_path
    if path:
        path.write_text(json.dumps({
            "linkage": linkage, "scenarios": all_cases, "earlier": earlier_cases,
            "earlier_forecast": predictions(earlier_cases), "calibration": controls, "summary": result,
        }, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2, allow_nan=False))
