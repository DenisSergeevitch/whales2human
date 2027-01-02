"""Independently reconstruct the T-2592 trial and date results."""
import csv
import hashlib
import json
import math
import random
import subprocess
import sys
from collections import defaultdict
from pathlib import Path

DIGESTS = (
    "973ca45ca6de2f5d9e9ac6f15738161a90bc2938c855ae87433570c532ad4ab6",
    "af1b87edd154a33a6000b469e7d14376f2a5094ab4899617239d11a37fe099c1",
)
COLUMNS = ("path", "reference_path", "efficiency", "reference_efficiency",
           "speed", "geometry", "gain", "geometry_minus_speed")


def require(condition, message):
    if not condition:
        raise AssertionError(message)


def close(a, b):
    return math.isclose(a, b, rel_tol=0, abs_tol=1e-10)


def file_rows(folder):
    for n, expected in zip((3, 6), DIGESTS):
        file = folder / f"41598_2026_35574_MOESM{n}_ESM.csv"
        raw = file.read_bytes()
        require(hashlib.sha256(raw).hexdigest() == expected, f"supplement {n} digest")
        yield csv.DictReader(raw.decode("utf-8-sig").splitlines())


def magnitude(vector):
    return math.hypot(*vector)


def subtract(head, tail):
    return tuple(x - y for x, y in zip(head, tail))


def summarize_geometry(points, starts):
    lengths = [magnitude(subtract(points[i + 1], points[i])) for i in starts]
    total = math.fsum(lengths)
    if total == 0:
        return None
    chord = magnitude(subtract(points[starts[-1] + 1], points[starts[0]]))
    return (total / 900, chord / total, *(length / 300 for length in lengths))


def decompose(observed, reference):
    speed, efficiency = observed[:2]
    other_speed, other_efficiency = reference[:2]
    first = other_speed * other_efficiency
    last = speed * efficiency
    change_speed_first = speed * other_efficiency
    change_geometry_first = other_speed * efficiency
    speed_term = ((change_speed_first - first) + (last - change_geometry_first)) / 2
    geometry_term = ((change_geometry_first - first) + (last - change_speed_first)) / 2
    return (speed, other_speed, efficiency, other_efficiency, speed_term, geometry_term,
            last - first, geometry_term - speed_term)


def calculate(track, current, anchor, pool, shift=0, known=None, local=False):
    points, missing, bouts = track
    left = anchor - 4
    stop = anchor + 3 + shift
    indices = set(range(left, stop))
    if left < 0 or stop >= len(points) or missing.intersection(range(left, stop + 1)):
        return {"excluded": "missing_coverage"}, ()
    if any(indices.intersection(core) for onset, (_, core) in bouts.items()
           if onset != current):
        return {"excluded": "other_exposure"}, ()
    past = summarize_geometry(points, range(left, anchor - 1))
    present = summarize_geometry(points, range(anchor + shift, stop))
    if past is None or present is None:
        return {"excluded": "stationary_history_or_outcome"}, ()
    if known is None:
        matches = []
        for ref_anchor, ref_history in pool.items():
            if local and abs(ref_anchor - anchor) > 24:
                continue
            distance = magnitude([(p - q) * 2 for p, q in zip(past[2:], ref_history[2:])])
            distance = round(math.hypot(distance, (past[1] - ref_history[1]) * 4), 12)
            if distance <= 2:
                matches.append((distance, ref_anchor))
        known = sorted(matches)[:5]
    if len(known) < 3:
        return {"excluded": "fewer_than_three_donors", "donors": len(known)}, known
    references = [summarize_geometry(points, range(i + shift, i + shift + 3))
                  for _, i in known]
    if None in references:
        return {"excluded": "stationary_shifted_donor", "donors": len(known)}, known
    rows = [decompose(present, reference) for reference in references]
    result = {key: math.fsum(col) / len(rows) for key, col in zip(COLUMNS, zip(*rows))}
    result.update(donors=len(known), nearest=known[0][0], farthest=known[-1][0])
    return result, known


def reconstruct(folder):
    trials, records = file_rows(folder)
    orders = {(r["ID"], int(r["Order"].removeprefix("#"))): r["Stimuli"] for r in trials}
    groups = defaultdict(list)
    for row in records:
        groups[row["ID"]].append(row)
    result = []
    dates = {}
    for number, (tag, rows) in enumerate(sorted(groups.items()), 1):
        code = f"W{number}"
        dates[code] = tag[:8]
        points = [
            None if {r["x"], r["y"]}.intersection({"", "NA"})
            else tuple(float(r[axis]) * 1000 for axis in ("x", "y"))
            for r in rows
        ]
        missing = {i for i, p in enumerate(points) if p is None or not all(map(math.isfinite, p))}
        labels = [r["PB"] if r["PB"] not in ("", "NA") else "Upsweep" for r in rows]
        bounds = [i for i, label in enumerate(labels) if i == 0 or label != labels[i - 1]]
        bouts = {}
        blocked = set()
        for start, end in zip(bounds, bounds[1:] + [len(labels)]):
            if labels[start] != "OFF":
                core = set(range(start - 1, end + 3))
                bouts[start] = (labels[start], core)
                blocked.update(core | set(range(start - 8, start + 7)))
        pool = {}
        for i in range(4, len(points) - 4):
            if missing.intersection(range(i - 4, i + 5)) or blocked.intersection(range(i - 4, i + 4)):
                continue
            history = summarize_geometry(points, range(i - 4, i - 1))
            future = summarize_geometry(points, range(i, i + 3))
            if history and future:
                pool[i] = history
        track = points, missing, bouts
        for order, (t, (kind, _)) in enumerate(bouts.items(), 1):
            require(orders.pop((tag, order)) == kind, "stimulus and order")
            case = {"tag": code, "kind": kind, "order": order, "pool": len(pool)}
            case["weak"] = {"oo23_181b": "interpolated", "oo22_228a": "short"}.get(tag)
            if kind == "Upsweep":
                case["main"] = {"excluded": "upsweep_missing_track"}
            else:
                case["main"], known = calculate(track, t, t, pool)
                case["placebo"], _ = calculate(track, t, t - 4, pool)
                case["local"], _ = calculate(track, t, t, pool, local=True)
                for label, shift in (("early", -1), ("late", 1)):
                    if "excluded" in case["main"]:
                        case[label] = {"excluded": "main_unavailable"}
                    else:
                        case[label], _ = calculate(track, t, t, pool, shift=shift, known=known)
            result.append(case)
    require(not orders, "unmatched trial table rows")
    return result, dates


def compare(expected, checked, location):
    if isinstance(expected, dict):
        require(expected.keys() == checked.keys(), location)
        for key in expected:
            compare(expected[key], checked[key], f"{location}/{key}")
    elif isinstance(expected, list):
        require(len(expected) == len(checked), location)
        for i, (a, b) in enumerate(zip(expected, checked)):
            compare(a, b, f"{location}/{i}")
    elif isinstance(expected, float):
        require(close(expected, checked), location)
    else:
        require(expected == checked, location)


def panel_rows(cases):
    pilot = {r["tag"]: r for r in cases if r["kind"] == "PW"}
    noise = {r["tag"]: r for r in cases if r["kind"] == "Noise"}
    reports = defaultdict(list)

    def add(label, tag, values):
        if "excluded" not in values:
            reports[label].append((tag, values))

    def difference(a, b):
        return {k: a[k] - b[k] for k in COLUMNS}

    for tag, r in pilot.items():
        add("pilot", tag, r["main"])
        add("pilot_local", tag, r["local"])
        if not r["weak"]:
            add("pilot_quality", tag, r["main"])
        if "excluded" not in r["main"] and "excluded" not in r["placebo"]:
            add("pilot_placebo_common", tag, r["main"])
            add("placebo", tag, r["placebo"])
            add("pilot_minus_placebo", tag, difference(r["main"], r["placebo"]))
        if "excluded" not in r["early"] and "excluded" not in r["late"]:
            add("onset_common", tag, r["main"])
            add("shift_early", tag, r["early"])
            add("shift_late", tag, r["late"])
        if (tag in noise and "excluded" not in r["main"]
                and "excluded" not in noise[tag]["main"]):
            excess = difference(r["main"], noise[tag]["main"])
            add("pilot_minus_noise", tag, excess)
            add("pilot_first" if r["order"] == 1 else "pilot_second", tag, excess)
    for tag, r in noise.items():
        add("noise", tag, r["main"])
    return reports


def avg(rows):
    return {key: math.fsum(row[key] for row in rows) / len(rows) for key in COLUMNS}


def summarize(entries, dates, uncertainty):
    groups = defaultdict(list)
    for tag, values in entries:
        groups[dates[tag]].append(values)
    means = [avg(groups[d]) for d in sorted(groups)]
    result = {"trials": len(entries), "tags": len({t for t, _ in entries}), "dates": len(means)}
    if means:
        result.update(avg(means), date_means=means)
    if means and uncertainty:
        contrasts = [r["geometry_minus_speed"] for r in means]
        size = len(contrasts)
        random_draw = random.Random(259243).random
        distribution = sorted(
            math.fsum(contrasts[int(random_draw() * size)] for _ in contrasts) / size
            for _ in range(20_000)
        )
        result["contrast_95"] = [
            distribution[math.floor(x)] * (math.ceil(x) - x)
            + distribution[math.ceil(x)] * (x - math.floor(x))
            if x != math.floor(x) else distribution[math.floor(x)]
            for x in (0.025 * 19_999, 0.975 * 19_999)
        ]
        if size > 1:
            omits = [(math.fsum(contrasts) - v) / (size - 1) for v in contrasts]
            result["omit_date_contrast"] = [min(omits), max(omits)]
    return result


def decision(p):
    if min(p["pilot"]["dates"], p["pilot_placebo_common"]["dates"]) < 5:
        return "unresolved_coverage"
    checks = ("pilot_quality", "shift_early", "shift_late")
    if any(p[key]["dates"] < 4 for key in checks):
        return "unresolved_coverage"
    m = p["pilot"]
    if m["gain"] <= 0:
        return "gain_absent"
    guards = [p[key]["geometry_minus_speed"] for key in (*checks, "pilot_minus_placebo")]
    bounds = m["contrast_95"] + m["omit_date_contrast"] + guards
    if min(bounds) > 0 and m["geometry"] > 0:
        return "geometry_led"
    if max(bounds) < 0 and m["speed"] > 0:
        return "speed_led"
    return "unresolved_order"


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Usage: check.py DIR")
    folder = Path(sys.argv[1])
    checked, dates = reconstruct(folder)
    score = Path(__file__).with_name("score.py")
    output = json.loads(subprocess.check_output([sys.executable, "-I", str(score), str(folder)]))
    compare(output["cases"], checked, "trials")
    groups = panel_rows(checked)
    panels = {k: summarize(groups[k], dates, k == "pilot") for k in output["panels"]}
    compare(output["panels"], panels, "panels")
    require(decision(panels) == output["classification"], "decision")
    print(f"Verified {len(checked)} trial records, {len(panels)} panels, interval and decision: "
          f"{decision(panels)}")
