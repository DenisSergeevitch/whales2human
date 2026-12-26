"""Independently rebuild the test, then compare its case-level results."""

import csv
import hashlib
import json
import math
import subprocess
import sys
from collections import Counter
from fractions import Fraction as Q
from itertools import accumulate
from pathlib import Path
from statistics import median

from scipy.io import loadmat


PINS = (
    "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
    "f8a49612a76605918ee1876c7d5b16911c81ad5a3e2c3ced080f019aa879d82e",
    "b7baa5cc481c90b2492d3cb0ade81c56fd33735ef0a8d885e965e5388c059853",
)
PRIMARY = (1500, Q("0.5"), 1, Q("0.0005"), Q("0.0001"))
WIDE = (1536, 1, 5, Q("0.001"), Q("0.0002"))


def need(condition, label):
    if not condition:
        raise AssertionError(label)


def read(rows):
    found, incomplete = {}, []
    for row_id, row in enumerate(rows, 2):
        name = row["Tag"]
        if name not in ("sw091a", "sw091b"):
            continue
        need(row["Date"] == "01-04-2015", "unexpected date encoding in the pinned source")
        try:
            length = Q(row["nClicks"])
            if length.denominator != 1 or not 4 <= length <= 41:
                raise ValueError("count")
            start = Q(row["TsTo"])
            gaps = [Q(row[f"ICI{i}"]) for i in range(1, int(length))]
            if min(gaps) <= 0:
                raise ValueError("gap")
        except (ValueError, ZeroDivisionError):
            incomplete.append(row_id)
            continue
        pulses = []
        for ordinal in range(1, min(int(length), 40) + 1):
            try:
                spacing = Q(row[f"IPI{ordinal}"])
                if 0 < spacing < 65535:
                    pulses.append(spacing)
            except (ValueError, ZeroDivisionError):
                pass
        credit = Q(row["Focal"])
        found[row_id] = {"tag": name, "rec": row["REC"].strip(), "own": str(credit),
                         "marks": tuple(accumulate(gaps, initial=start)),
                         "ipi": median(pulses) if len(pulses) >= 3 else None}
    return found, incomplete


def rebuild(rows):
    a = [i for i in rows if rows[i]["tag"] == "sw091a"]
    b = [i for i in rows if rows[i]["tag"] == "sw091b"]
    candidates = []
    for i in a:
        for j in b:
            am, bm = rows[i]["marks"], rows[j]["marks"]
            if len(am) != len(bm):
                continue
            delays = [v - u for u, v in zip(am, bm)]
            if all(abs(d - e) <= Q(1, 500) for d, e in zip(delays, delays[1:])):
                candidates.append((i, j, delays[0]))
    bins = Counter(math.floor(delay + Q(1, 2)) for _, _, delay in candidates)
    best = max(bins.values(), default=0)
    peaks = [k for k, n in bins.items() if n == best]
    anchor = peaks[0] if best >= 5 and len(peaks) == 1 else None
    retained = [(i, j) for i, j, delay in candidates
                if anchor is not None and abs(delay - anchor) <= Q(3, 2)]
    degrees = Counter(row for link in retained for row in link)
    links = sorted(((i, j) for i, j in retained if degrees[i] == degrees[j] == 1),
                   key=lambda link: (rows[link[0]]["marks"][0], *link))
    seen = {i for a, b, _ in candidates for i in (a, b)}
    references = [[rows[i]["ipi"] for i in indices if i not in seen
                   and rows[i]["own"] == "1" and rows[i]["ipi"] is not None]
                  for indices in (a, b)]
    signatures = [median(x) for x in references] if min(map(len, references)) >= 10 else []
    close = set(retained)
    linked = {i for link in links for i in link}
    return links, signatures, {
        "complete": [len(a), len(b)], "candidates": len(candidates), "anchor": anchor,
        "retained": len(retained), "links": len(links),
        "out_of_anchor": [[i, j] for i, j, _ in candidates if (i, j) not in close],
        "unlinked_rows": [i for i in (*a, *b) if i not in linked],
        "ambiguous_links": [[i, j] for i, j in retained if degrees[i] > 1 or degrees[j] > 1],
        "ambiguous_rows": sorted(i for i in degrees if degrees[i] > 1),
        "reference_counts": list(map(len, references)),
        "signatures_ms": list(map(float, signatures)) if signatures else None,
    }


def eligible_calls(rows, links):
    dirty = set()
    grouped = {}
    for i, row in rows.items():
        grouped.setdefault((row["tag"], row["rec"]), []).append(i)
    for indices in grouped.values():
        active = []
        for i in sorted(indices, key=lambda j: rows[j]["marks"][0]):
            active = [j for j in active if rows[j]["marks"][-1] >= rows[i]["marks"][0]]
            if active:
                dirty.update((*active, i))
            active.append(i)

    found, rejected = {}, {}
    for first, second in zip(links, links[1:]):
        slots = first, second
        starts = [[rows[i]["marks"][0] for i in link] for link in slots]
        ends = [[rows[i]["marks"][-1] for i in link] for link in slots]
        credits = ["".join(rows[i]["own"] for i in link) for link in slots]
        recs = [[rows[i]["rec"] for i in link] for link in slots]
        if recs[0] != recs[1] or not all(recs[0]):
            rejected[slots] = "different or missing excerpt"
        elif any(not 0 < y - x <= 8 for x, y in zip(*starts)):
            rejected[slots] = "onset horizon"
        elif any(y - x <= Q(1, 500) for x, y in zip(ends[0], starts[1])):
            rejected[slots] = "separation between marked call spans"
        elif dirty.intersection((*first, *second)):
            rejected[slots] = "overlapping row"
        elif sorted(credits) != ["01", "10"]:
            rejected[slots] = "not opposite exclusive credits"
        elif not (30 <= starts[0][0] <= ends[1][0] <= 31474
                  and 5403 <= starts[0][1] <= ends[1][1] <= 29470
                  and not starts[0][0] <= 6432 <= ends[1][0]):
            rejected[slots] = "attachment or skip"
        else:
            found[slots] = (0, 1) if credits[0] == "10" else (1, 0)
    return found, rejected


def depth(series, mark):
    index = (10 * mark.numerator) // mark.denominator
    if index < 0 or index >= series.size or not math.isfinite(series[index]):
        return None
    return Q(float(series[index]))


def geometry(clicks, depths, owners, settings):
    c, error, radius, onset, drift = settings
    if any(p is None or p + error < 0 for click in depths for p in click):
        return None
    lags = [b - a for a, b in clicks]
    delta = c * (lags[0] - lags[1]) * (1 if owners[0] == 0 else -1)
    time_span = max(abs(now - prev) for now, prev in zip(clicks[1], clicks[0]))
    tolerance = c * (4 * onset + drift * (time_span + 2 * onset))
    direct, added = [], []
    for (a, b), owner in zip(depths, owners):
        ends = sorted(((max(0, a - error), a + error), (max(0, b - error), b + error)))
        vertical = max(0, ends[1][0] - ends[0][1])
        direct.append(max(-radius, vertical - 2 * radius))
        added.append(2 * ((a, b)[owner] + error))
    lower = sum(direct)
    bounds = {"DD": lower, "RD": lower - added[0], "DR": lower - added[1],
              "RR": lower - sum(added)}
    excluded = [pattern for pattern in bounds if bounds[pattern] > delta + tolerance]
    return delta, tolerance, bounds, excluded


def check_witness(clicks, depths, owners, reported, delta, pattern):
    zs = [[max(0, p) for p in click] for click in depths]
    p, q = (abs(a - b) for a, b in zs)
    bounces = [2 * z[owner] if leg == "R" else 0
               for z, owner, leg in zip(zs, owners, pattern)]
    target = delta - 3 + sum(bounces)
    if target + 6 < p + q:
        need(reported is None, ("no witness", pattern))
        return
    need(reported is not None, ("missing witness", pattern))
    if target > p + q:
        # Invert the sum of the two hypotenuses without iterative root finding.
        h = math.sqrt((target**2 - (p + q)**2) * (target**2 - (p - q)**2) / (4 * target**2))
    else:
        h = 0
    need(abs(h - reported["min_h_m"]) <= 1.01e-6, ("witness separation", pattern, h, reported))
    need([cap for cap in (10, 25, 50, 100) if h <= cap] == reported["caps_m"],
         ("witness range caps", pattern))
    inferred = []
    for (a, b), dz, reflection, owner in zip(clicks, (p, q), bounces, owners):
        length = math.hypot(float(dz), reported["min_h_m"]) - float(reflection)
        inferred.append(float(b - a) - (1 if owner == 0 else -1) * length / 1500)
    expected = (max(inferred) - 0.001, min(inferred) + 0.001)
    need(expected[0] <= expected[1] + 1e-12, ("infeasible reported common offset", pattern))
    need(max(abs(v - w) for v, w in zip(expected, reported["offset_s"])) <= 1e-12,
         ("witness offset", pattern))


def verify_case(rows, series, slots, owners, report, signatures):
    if signatures:
        supported = abs(signatures[0] - signatures[1]) >= Q(1, 10)
        for link, owner in zip(slots, owners):
            center = sum(signatures) / 2
            for row in link:
                value = rows[row]["ipi"]
                supported &= value is not None and abs(value - center) <= center / 4 and (
                    abs(value - signatures[owner]) < abs(value - signatures[1 - owner])
                )
        need(supported == report["ipi_supported"], (slots, "pulse qualification"))

    def at(i, j):
        clicks = [[rows[r]["marks"][k] for r in link] for k, link in zip((i, j), slots)]
        depths = [[depth(p, t) for p, t in zip(series, click)] for click in clicks]
        return clicks, depths

    def compare(i, j, settings, observations, witnesses=False):
        clicks, depths = at(i, j)
        for hypotheses, observation in zip((owners, owners[::-1]), observations):
            result = geometry(clicks, depths, hypotheses, settings)
            if result is None:
                need(observation is None, (slots, i, j, "pressure"))
                continue
            need(observation is not None, (slots, "missing geometry"))
            x, e, bounds, excluded = result
            need(observation["excluded"] == excluded, (slots, i, j, "exclusion", excluded))
            for label, expected in (("x_m", x), ("error_m", e),
                                    ("extra_ms", max(0, bounds["DD"] - x - e) * 1000 / settings[0])):
                need(abs(observation[label] - float(expected)) <= 1e-8, (slots, label))
            for key, value in bounds.items():
                need(abs(observation["lower_m"][key] - float(value)) <= 1e-8, (slots, key))
                if witnesses:
                    check_witness(clicks, depths, hypotheses, observation["witnesses"][key], x, key)

    compare(0, 0, PRIMARY, report["first"], True)
    compare(-1, -1, PRIMARY, report["terminal"])
    compare(0, 0, WIDE, report["wide"])
    for radius, outcome in report["radii"].items():
        compare(0, 0, (*PRIMARY[:2], int(radius), *PRIMARY[3:]), outcome)

    ordinal_failures = []
    for i in range(len(rows[slots[0][0]]["marks"])):
        for j in range(len(rows[slots[1][0]]["marks"])):
            clicks, depths = at(i, j)
            nominal = geometry(clicks, depths, owners, PRIMARY)
            swapped = geometry(clicks, depths, owners[::-1], PRIMARY)
            if nominal is None or swapped is None:
                ordinal_failures.append([i + 1, j + 1, "pressure"])
            elif "DD" in nominal[3] or "DD" not in swapped[3]:
                ordinal_failures.append([i + 1, j + 1, "direct directional exclusion absent"])
            elif len(swapped[3]) < 4:
                ordinal_failures.append([i + 1, j + 1, "reflection exclusion absent"])
    need(ordinal_failures == report["ordinal_failures"], (slots, "ordinal failures"))
    need(all(reason == "reflection exclusion absent" for _, _, reason in ordinal_failures)
         == report["all_ordinals_direct"], (slots, "persistent direct exclusion"))
    need((not ordinal_failures) == report["all_ordinals_reflected"],
         (slots, "persistent reflection exclusion"))


def main(paths):
    for filename, expected in zip(paths, PINS):
        with open(filename, "rb") as stream:
            need(hashlib.file_digest(stream, "sha256").hexdigest() == expected, "source digest")
    with open(paths[0], encoding="utf-8-sig", newline="") as stream:
        rows, incomplete = read(csv.DictReader(stream))
    series = []
    for filename in paths[1:]:
        data = loadmat(filename, variable_names=["fs", "p"])
        need(data["fs"].item() == 10, "pressure sample rate")
        series.append(data["p"].flatten())

    links, signatures, meta = rebuild(rows)
    slots, excluded = eligible_calls(rows, links)
    score = Path(__file__).with_name("score.py")
    reported = json.loads(subprocess.check_output([sys.executable, "-I", str(score), *paths]))
    for key, value in meta.items():
        need(reported[key] == value, key)
    need(incomplete == [row[1] for row in reported["incomplete"]], "incomplete rows")
    need([list(x) for x in links] == reported["timeline_links"], "the timeline links")
    need(excluded == {tuple(map(tuple, item["rows"])): item["reason"]
                      for item in reported["exclusions"]}, "the rejected roster")
    need(list(slots) == [tuple(map(tuple, case["rows"])) for case in reported["cases"]],
         "the scored roster")
    directional = robust = single_witness = double_witness = local_witness = 0
    supported = pulse_exclusions = 0
    for key, case in zip(slots, reported["cases"]):
        verify_case(rows, series, key, slots[key], case, signatures)
        nominal, swapped = case["first"]
        if nominal is None or swapped is None:
            continue
        qualifies = "DD" not in nominal["excluded"] and "DD" in swapped["excluded"]
        supported += case["ipi_supported"]
        pulse_exclusions += case["ipi_supported"] and qualifies
        directional += qualifies
        robust += qualifies and len(swapped["excluded"]) == 4
        rivals = [swapped["witnesses"][key] for key in ("RD", "DR", "RR")]
        single_witness += qualifies and any(w is not None for w in rivals[:2])
        double_witness += qualifies and rivals[2] is not None
        local_witness += qualifies and any(w is not None and 25 in w["caps_m"] for w in rivals)
    expected = (len(slots), directional, robust, single_witness, double_witness)
    keys = ("opportunities", "directional", "all_patterns_excluded", "one_witness_unbounded",
            "two_witness_unbounded")
    need(expected == tuple(reported["first"][key] for key in keys), "aggregate outcomes")
    print(f"verified {len(links)} links, {len(slots)} switches, {directional} directional DD, "
          f"{robust} survive reflection, {single_witness} single and {double_witness} double "
          f"unbounded witnesses, {local_witness} within 25 m, "
          f"{pulse_exclusions}/{supported} directional on the pulse screen")


if __name__ == "__main__":
    if len(sys.argv) != 4:
        raise SystemExit("usage: check.py RETAG.csv A.mat B.mat")
    main(sys.argv[1:])
