"""Replay the frozen April two-tag surface-path test."""

import csv
import hashlib
import json
import sys
from collections import Counter
from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal, InvalidOperation, ROUND_FLOOR
from itertools import product
from math import hypot, isfinite
from statistics import median


HASHES = (
    "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
    "f8a49612a76605918ee1876c7d5b16911c81ad5a3e2c3ced080f019aa879d82e",
    "b7baa5cc481c90b2492d3cb0ade81c56fd33735ef0a8d885e965e5388c059853",
)
TAGS = ("sw091a", "sw091b")
PATTERNS = {"DD": (0, 0), "RD": (1, 0), "DR": (0, 1), "RR": (1, 1)}
GAP = Decimal("0.002")
PRIMARY = (1500, 0.5, 1, 0.0005, 0.0001)
WIDE = (1536, 1, 5, 0.001, 0.0002)
CAPS = (10, 25, 50, 100)


@dataclass(frozen=True)
class Call:
    number: int
    rec: str
    focal: str
    marks: tuple
    gaps: tuple
    ipi: Decimal | None


def decimal(value):
    try:
        number = Decimal(value)
    except (InvalidOperation, TypeError):
        return None
    return number if number.is_finite() else None


def april_first(value):
    for pattern in ("%Y-%m-%d", "%d-%b-%y", "%m/%d/%Y", "%m/%d/%y",
                    "%d/%m/%Y", "%d/%m/%y", "%Y/%m/%d", "%d-%m-%Y"):
        try:
            if datetime.strptime(value, pattern).date().isoformat() == "2015-04-01":
                return True
        except ValueError:
            continue
    return False


def read_calls(path):
    records = {tag: [] for tag in TAGS}
    misses = []
    with open(path, encoding="utf-8-sig", newline="") as source:
        for number, row in enumerate(csv.DictReader(source), 2):
            tag = row["Tag"]
            if tag not in TAGS or not april_first(row["Date"]):
                continue
            count = decimal(row["nClicks"])
            start = decimal(row["TsTo"])
            if count is None or not 4 <= count <= 41 or count != int(count):
                misses.append([tag, number, "click count"])
                continue
            if start is None:
                misses.append([tag, number, "start"])
                continue
            count = int(count)
            gaps = tuple(decimal(row[f"ICI{i}"]) for i in range(1, count))
            if any(gap is None or gap <= 0 for gap in gaps):
                misses.append([tag, number, "incomplete gaps"])
                continue
            marks = [start]
            for gap in gaps:
                marks.append(marks[-1] + gap)
            ipis = [decimal(row[f"IPI{i}"]) for i in range(1, min(count, 40) + 1)]
            valid = [ipi for ipi in ipis if ipi is not None and 0 < ipi < 65535]
            focal = decimal(row["Focal"])
            records[tag].append(Call(
                number, row["REC"].strip(), str(int(focal)) if focal in (0, 1) else "",
                tuple(marks), gaps, median(valid) if len(valid) >= 3 else None,
            ))
    return tuple(records[tag] for tag in TAGS), misses


def match(records):
    candidates = [
        (a, b, b.marks[0] - a.marks[0])
        for a, b in product(*records)
        if len(a.marks) == len(b.marks)
        and all(abs(x - y) <= GAP for x, y in zip(a.gaps, b.gaps))
    ]
    bins = Counter(int((lag + Decimal("0.5")).to_integral_value(rounding=ROUND_FLOOR))
                   for _, _, lag in candidates).most_common(2)
    anchor = None
    if bins and bins[0][1] >= 5 and (len(bins) == 1 or bins[0][1] > bins[1][1]):
        anchor = bins[0][0]
    retained = [(a, b) for a, b, lag in candidates
                if anchor is not None and abs(lag - anchor) <= Decimal("1.5")]
    degrees = Counter(row.number for link in retained for row in link)
    links = [link for link in retained if all(degrees[row.number] == 1 for row in link)]
    links.sort(key=lambda link: (link[0].marks[0], link[0].number, link[1].number))
    used = {row.number for a, b, _ in candidates for row in (a, b)}
    references = [[r.ipi for r in tag if r.number not in used and r.focal == "1"
                   and r.ipi is not None] for tag in records]
    info = {"anchor": anchor, "candidates": len(candidates), "retained": len(retained),
            "out_of_anchor": [[a.number, b.number] for a, b, lag in candidates
                              if anchor is None or abs(lag - anchor) > Decimal("1.5")],
            "ambiguous_links": [[a.number, b.number] for a, b in retained
                                if degrees[a.number] > 1 or degrees[b.number] > 1],
            "ambiguous_rows": sorted(row for row, degree in degrees.items() if degree > 1),
            "links": len(links), "reference_counts": list(map(len, references))}
    linked = {row.number for link in links for row in link}
    info["unlinked_rows"] = [r.number for tag in records for r in tag if r.number not in linked]
    signatures = None
    if all(len(values) >= 10 for values in references):
        signatures = tuple(median(values) for values in references)
    return links, signatures, info


def pressure(path):
    from scipy.io import loadmat

    data = loadmat(path, variable_names=("p", "fs"), squeeze_me=True)
    if float(data["fs"]) != 10 or data["p"].ndim != 1:
        raise ValueError("expected a one-dimensional 10 Hz depth series")
    return data["p"]


def sample(series, t):
    index = int((10 * t).to_integral_value(rounding=ROUND_FLOOR))
    if 0 <= index < len(series) and isfinite(series[index]):
        return float(series[index])
    return None


def pressure_intervals(depths, error):
    if any(value is None or value + error < 0 for depth in depths for value in depth):
        return None
    return [[(max(0, value - error), value + error) for value in depth] for depth in depths]


def witness(depths, owners, reflect, x, speed, mark_error, lags):
    depths = [[max(0, p) for p in click] for click in depths]
    gaps = [a - b for a, b in depths]
    offsets = [2 * flag * depths[i][j] for i, (flag, j) in enumerate(zip(reflect, owners))]
    zero_drift_budget = speed * 4 * mark_error

    def total(h):
        return sum(hypot(h, d) - extra for d, extra in zip(gaps, offsets))

    lower, upper = x - zero_drift_budget, x + zero_drift_budget
    at_zero = total(0)
    if at_zero > upper:
        return None
    hi = 0
    if at_zero < lower:
        lo = 0
        hi = max(1, (lower + sum(offsets)) / 2)
        while total(hi) < lower:
            hi *= 2
        while hi - lo > 0.000001:
            mid = (hi + lo) / 2
            if total(mid) < lower:
                lo = mid
            else:
                hi = mid
        if total(hi) > upper:
            return None
    centers = [lag - (1 - 2 * j) * (hypot(hi, gap) - extra) / speed
               for lag, j, gap, extra in zip(lags, owners, gaps, offsets)]
    left = max(center - 2 * mark_error for center in centers)
    right = min(center + 2 * mark_error for center in centers)
    if left > right + 1e-12:
        raise ArithmeticError("constructed paths have no common clock offset")
    return {"min_h_m": hi, "caps_m": [cap for cap in CAPS if total(cap) >= lower],
            "offset_s": [left, max(left, right)]}


def compare(times, depths, first_owner, assumptions, constructive=False):
    speed, error, radius, mark_error, drift = assumptions
    intervals = pressure_intervals(depths, error)
    if intervals is None:
        return None
    owners = (first_owner, 1 - first_owner)
    waits = tuple(t2 - t1 for t1, t2 in zip(*times))
    lags = [float(b - a) for a, b in times]
    x = speed * (1 - 2 * first_owner) * float(waits[0] - waits[1])
    budget = speed * (4 * mark_error + drift * (float(max(map(abs, waits))) + 2 * mark_error))
    lengths = []
    for j, (a, b) in zip(owners, intervals):
        gap = max(0, a[0] - b[1], b[0] - a[1])
        near_upper = (a, b)[j][1]
        direct = max(0, gap - radius) - radius
        lengths.append((direct, direct - 2 * near_upper))
    bounds = {pattern: lengths[0][ref[0]] + lengths[1][ref[1]]
              for pattern, ref in PATTERNS.items()}
    missed = [pattern for pattern, bound in bounds.items() if x + budget < bound]
    details = {"x_m": x, "error_m": budget, "lower_m": bounds, "excluded": missed,
               "extra_ms": max(0, bounds["DD"] - x - budget) * 1000 / speed}
    if constructive:
        details["witnesses"] = {pattern: witness(depths, owners, ref, x, speed, mark_error, lags)
                                for pattern, ref in PATTERNS.items()}
    return details


def ipi_supported(links, owners, signatures):
    if signatures is None or abs(signatures[0] - signatures[1]) < Decimal("0.10"):
        return False
    center = sum(signatures) / 2
    return all(row.ipi is not None
               and abs(row.ipi - signatures[owner]) < abs(row.ipi - signatures[1 - owner])
               and abs(row.ipi - center) <= center / 4
               for link, owner in zip(links, owners) for row in link)


def collision_rows(records):
    return {a.number for tag in records for a in tag for b in tag
            if a.number != b.number and a.rec == b.rec
            and a.marks[0] <= b.marks[-1] and b.marks[0] <= a.marks[-1]}


def opportunities(links, colliding):
    misses, eligible = [], []
    for first, second in zip(links, links[1:]):
        reject = None
        if any(not a.rec or a.rec != b.rec for a, b in zip(first, second)):
            reject = "different or missing excerpt"
        elif any(not 0 < b.marks[0] - a.marks[0] <= 8 for a, b in zip(first, second)):
            reject = "onset horizon"
        elif any(b.marks[0] - a.marks[-1] <= GAP for a, b in zip(first, second)):
            reject = "separation between marked call spans"
        elif any(row.number in colliding for row in (*first, *second)):
            reject = "overlapping row"
        else:
            first_credit = tuple(row.focal for row in first)
            second_credit = tuple(row.focal for row in second)
            if set((first_credit, second_credit)) != {("1", "0"), ("0", "1")}:
                reject = "not opposite exclusive credits"
            elif (first[0].marks[0] < 30 or second[0].marks[-1] > 31474
                  or first[1].marks[0] < 5403 or second[1].marks[-1] > 29470
                  or first[0].marks[0] <= 6432 <= second[0].marks[-1]):
                reject = "attachment or skip"
        if reject:
            misses.append({"rows": row_numbers(first, second), "reason": reject})
        else:
            eligible.append((first, second, first_credit.index("1")))
    return eligible, misses


def row_numbers(first, second):
    return [tuple(row.number for row in link) for link in (first, second)]


def evaluate(first, second, first_owner, sensors, signatures):
    def marks(ordinal1, ordinal2):
        times = [tuple(call.marks[i] for call in link)
                 for link, i in ((first, ordinal1), (second, ordinal2))]
        depths = [tuple(sample(series, t) for series, t in zip(sensors, event)) for event in times]
        return times, depths

    def both(ordinal1, ordinal2, assumptions=PRIMARY, constructive=False):
        times, depths = marks(ordinal1, ordinal2)
        return [compare(times, depths, owner, assumptions, constructive) for owner in
                (first_owner, 1 - first_owner)]

    first_result = both(0, 0, constructive=True)
    ordinal_failures = []
    all_direct, all_reflected = True, True
    for i, j in product(range(len(first[0].marks)), range(len(second[0].marks))):
        nominal, swap = both(i, j)
        if swap is None:
            ordinal_failures.append([i + 1, j + 1, "pressure"])
            all_direct = all_reflected = False
            continue
        directional = "DD" not in nominal["excluded"] and "DD" in swap["excluded"]
        robust = directional and len(swap["excluded"]) == len(PATTERNS)
        if not directional:
            ordinal_failures.append([i + 1, j + 1, "direct directional exclusion absent"])
        elif not robust:
            ordinal_failures.append([i + 1, j + 1, "reflection exclusion absent"])
        all_direct &= directional
        all_reflected &= robust
    return {"rows": row_numbers(first, second), "excerpt": [row.rec for row in first],
            "ipi_supported": ipi_supported((first, second), (first_owner, 1 - first_owner), signatures),
            "first": first_result, "terminal": both(-1, -1),
            "all_ordinals_direct": all_direct, "all_ordinals_reflected": all_reflected,
            "ordinal_failures": ordinal_failures,
            "wide": both(0, 0, WIDE),
            "radii": {r: both(0, 0, (1500, 0.5, r, 0.0005, 0.0001))
                      for r in (0, 2, 5, 10)}}


def summarize(cases, key="first", radius=None):
    counts = dict.fromkeys(
        ("opportunities", "pressure_missing", "nominal_dd_excluded", "swapped_dd_excluded",
         "directional", "all_patterns_excluded", "one_reflection_unresolved",
         "any_reflection_unresolved", "one_witness_25", "two_witness_25",
         "one_witness_unbounded", "two_witness_unbounded"), 0,
    )
    for case in cases:
        counts["opportunities"] += 1
        nominal, swap = case[key] if radius is None else case[key][radius]
        if nominal is None:
            counts["pressure_missing"] += 1
            continue
        counts["nominal_dd_excluded"] += "DD" in nominal["excluded"]
        counts["swapped_dd_excluded"] += "DD" in swap["excluded"]
        if "DD" in nominal["excluded"] or "DD" not in swap["excluded"]:
            continue
        counts["directional"] += 1
        counts["all_patterns_excluded"] += len(swap["excluded"]) == len(PATTERNS)
        counts["one_reflection_unresolved"] += any(p not in swap["excluded"] for p in ("RD", "DR"))
        counts["any_reflection_unresolved"] += len(swap["excluded"]) < len(PATTERNS)
        witnesses = swap.get("witnesses", {})
        for name, patterns in (("one", ("RD", "DR")), ("two", ("RR",))):
            hits = [w for p in patterns if (w := witnesses.get(p)) is not None]
            counts[f"{name}_witness_25"] += any(25 in w["caps_m"] for w in hits)
            counts[f"{name}_witness_unbounded"] += bool(hits)
    if key != "first":
        counts = {k: v for k, v in counts.items() if "_witness_" not in k}
    return counts


def run(csv_path, a_path, b_path):
    for path, expected in zip((csv_path, a_path, b_path), HASHES):
        with open(path, "rb") as source:
            if hashlib.file_digest(source, "sha256").hexdigest() != expected:
                raise ValueError(f"input checksum mismatch: {path}")
    records, incomplete = read_calls(csv_path)
    links, signatures, metadata = match(records)
    eligible, exclusions = opportunities(links, collision_rows(records))
    sensors = (pressure(a_path), pressure(b_path))
    cases = [evaluate(*pair, sensors, signatures) for pair in eligible]
    blocks = list(dict.fromkeys(tuple(case["excerpt"]) for case in cases))
    return {"complete": list(map(len, records)), "incomplete": incomplete, **metadata,
            "signatures_ms": list(map(float, signatures)) if signatures is not None else None,
            "timeline_links": [tuple(row.number for row in link) for link in links],
            "distinct_eligible_links": len({tuple(link) for case in cases for link in case["rows"]}),
            "exclusions": exclusions, "cases": cases, "first": summarize(cases),
            "terminal": summarize(cases, "terminal"), "wide": summarize(cases, "wide"),
            "radii": {r: summarize(cases, "radii", r) for r in (0, 2, 5, 10)},
            "ipi": summarize(c for c in cases if c["ipi_supported"]),
            "all_ordinals_direct": sum(c["all_ordinals_direct"] for c in cases),
            "all_ordinals_reflected": sum(c["all_ordinals_reflected"] for c in cases),
            "by_excerpt": [{"excerpt": block,
                            "alone": summarize(c for c in cases if tuple(c["excerpt"]) == block),
                            "without": summarize(c for c in cases if tuple(c["excerpt"]) != block)}
                           for block in blocks]}


def self_test():
    times = [(Decimal("0"), Decimal("20.010")), (Decimal("1.010"), Decimal("21"))]
    nominal = compare(times, [(4, 4), (4, 4)], 0, PRIMARY, True)
    swap = compare(times, [(4, 4), (4, 4)], 1, PRIMARY, True)
    assert "DD" not in nominal["excluded"] and "DD" in swap["excluded"]
    assert swap["witnesses"]["RR"] is None
    possible = compare(times, [(12, 12), (12, 12)], 1, PRIMARY, True)
    assert "RR" not in possible["excluded"] and possible["witnesses"]["RR"] is not None
    zero = [(Decimal("10"), Decimal("20")), (Decimal("11"), Decimal("21"))]
    equality = compare(zero, [(0, 0), (0, 0)], 0, (1500, 0, 0, 0, 0), True)
    assert equality["excluded"] == [] and equality["witnesses"]["DD"]["min_h_m"] == 0
    shifted = [(a, b + 4) for a, b in times]
    assert compare(shifted, [(4, 4), (4, 4)], 0, PRIMARY) == compare(
        times, [(4, 4), (4, 4)], 0, PRIMARY)


if __name__ == "__main__":
    if sys.argv[1:] == ["--self-test"]:
        self_test()
        print("self-test passed")
    elif len(sys.argv) == 4:
        print(json.dumps(run(*sys.argv[1:]), allow_nan=False, indent=2))
    else:
        raise SystemExit("usage: score.py RETAG.csv A.mat B.mat | --self-test")
