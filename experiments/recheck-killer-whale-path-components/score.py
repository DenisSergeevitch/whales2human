"""Prespecified T-2592 path decomposition. Python standard library only."""
import csv
import hashlib
import io
import json
import math
import random
import sys
from collections import defaultdict
from itertools import groupby
from pathlib import Path
from statistics import mean

HASHES = {
    3: "973ca45ca6de2f5d9e9ac6f15738161a90bc2938c855ae87433570c532ad4ab6",
    6: "af1b87edd154a33a6000b469e7d14376f2a5094ab4899617239d11a37fe099c1",
}
WEAK = {"oo23_181b", "oo22_228a"}
FIELDS = ("path", "reference_path", "efficiency", "reference_efficiency",
          "speed", "geometry", "gain", "geometry_minus_speed")


def load(folder, number):
    path = folder / f"41598_2026_35574_MOESM{number}_ESM.csv"
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != HASHES[number]:
        raise ValueError(f"Unexpected supplement {number} SHA-256")
    return list(csv.DictReader(io.StringIO(raw.decode("utf-8-sig"))))


def category(label):
    return "Upsweep" if label in ("", "NA") else label


def point(row):
    if row["x"] in ("", "NA") or row["y"] in ("", "NA"):
        return None
    x, y = float(row["x"]), float(row["y"])
    return (x, y) if math.isfinite(x) and math.isfinite(y) else None


def metrics(points, start):
    a, b, c, d = points[start:start + 4]
    steps = (math.dist(a, b), math.dist(b, c), math.dist(c, d))
    length = sum(steps)
    if length <= 0:
        return None
    return (length / 0.9, math.dist(a, d) / length,
            *(step / 0.3 for step in steps))


def complete(points, start, end):
    return 0 <= start <= end < len(points) and all(
        p is not None for p in points[start:end + 1]
    )


def runs(rows):
    result = []
    cursor = 0
    for kind, labels in groupby(category(row["PB"]) for row in rows):
        end = cursor + sum(1 for _ in labels)
        if kind != "OFF":
            result.append((cursor, end - 1, kind))
        cursor = end
    return result


def overlaps(a, b, start, end):
    return a < end and start < b


def donors(points, playbacks):
    candidates = []
    for anchor in range(4, len(points) - 4):
        left, right = anchor - 4, anchor + 4
        if any(
            overlaps(left, right, start - 8, start + 7)
            or overlaps(left, right, start - 1, stop + 4)
            for start, stop, _ in playbacks
        ):
            continue
        if not complete(points, left, right):
            continue
        history = metrics(points, left)
        outcome = metrics(points, anchor)
        if history and outcome:
            candidates.append((anchor, history))
    return candidates


def distance(h, ref):
    return math.sqrt(sum(((h[i] - ref[i]) / 0.5) ** 2 for i in (2, 3, 4))
                     + ((h[1] - ref[1]) / 0.25) ** 2)


def target(points, playbacks, current, anchor, shift):
    left, right = anchor - 4, anchor + shift + 3
    if not complete(points, left, right):
        return None, "missing_coverage"
    if any(other != current and overlaps(left, right, other[0] - 1, other[1] + 4)
           for other in playbacks):
        return None, "other_exposure"
    history, outcome = metrics(points, left), metrics(points, anchor + shift)
    if not history or not outcome:
        return None, "stationary_history_or_outcome"
    return (history, outcome), None


def components(outcome, reference):
    p, e = outcome[:2]
    p0, e0 = reference[:2]
    speed = (p - p0) * (e + e0) / 2
    geometry = (e - e0) * (p + p0) / 2
    gain = p * e - p0 * e0
    if not math.isclose(speed + geometry, gain, rel_tol=0, abs_tol=1e-12):
        raise ArithmeticError("Component identity failed")
    return dict(zip(FIELDS, (p, p0, e, e0, speed, geometry, gain, geometry - speed)))


def match(points, playbacks, current, candidates, anchor, *, shift=0, local=False,
          selected=None):
    observed, error = target(points, playbacks, current, anchor, shift)
    if error:
        return {"excluded": error}, []
    history, outcome = observed
    if selected is None:
        distances = [
            (round(distance(history, h), 12), pos)
            for pos, h in candidates
            if not local or abs(pos - anchor) <= 24
        ]
        selected = sorted(item for item in distances if item[0] <= 2)[:5]
    if len(selected) < 3:
        return {"excluded": "fewer_than_three_donors", "donors": len(selected)}, selected
    references = [metrics(points, pos + shift) for _, pos in selected]
    if any(ref is None for ref in references):
        return {"excluded": "stationary_shifted_donor", "donors": len(selected)}, selected
    result = average([components(outcome, ref) for ref in references])
    result.update(donors=len(selected), nearest=selected[0][0], farthest=selected[-1][0])
    return result, selected


def average(rows):
    return {field: mean(row[field] for row in rows) for field in FIELDS}


def compare(row, ref):
    return {field: row[field] - ref[field] for field in FIELDS}


def by_date(entries):
    nested = defaultdict(lambda: defaultdict(list))
    for tag, row in entries:
        nested[tag[:8]][tag].append(row)
    return {date: average([average(rows) for rows in tags.values()])
            for date, tags in sorted(nested.items())}


def quantile(ordered, probability):
    at = probability * (len(ordered) - 1)
    low = math.floor(at)
    high = math.ceil(at)
    return ordered[low] + (at - low) * (ordered[high] - ordered[low])


def interval(values):
    rng = random.Random(259243)
    n = len(values)
    draws = sorted(mean(rng.choices(values, k=n)) for _ in range(20_000))
    return [quantile(draws, q) for q in (0.025, 0.975)]


def summary(entries, uncertainty=False):
    dates = by_date(entries)
    result = {"trials": len(entries), "tags": len({tag for tag, _ in entries}),
              "dates": len(dates)}
    if dates:
        result.update(average(list(dates.values())))
        result["date_means"] = list(dates.values())
    if uncertainty and dates:
        contrasts = [row["geometry_minus_speed"] for row in dates.values()]
        result["contrast_95"] = interval(contrasts)
        if len(contrasts) > 1:
            leave = [mean(contrasts[:i] + contrasts[i + 1:]) for i in range(len(contrasts))]
            result["omit_date_contrast"] = [min(leave), max(leave)]
    return result


def available(cases, variant):
    return [(case["tag"], case[variant]) for case in cases if "excluded" not in case[variant]]


def classify(panels):
    main = panels["pilot"]
    common = panels["pilot_placebo_common"]
    quality = panels["pilot_quality"]
    early = panels["shift_early"]
    late = panels["shift_late"]
    if (main["dates"] < 5 or common["dates"] < 5
            or min(quality["dates"], early["dates"], late["dates"]) < 4):
        return "unresolved_coverage"
    if main["gain"] <= 0:
        return "gain_absent"
    for winner, sign in (("geometry", 1), ("speed", -1)):
        interval_end = main["contrast_95"][0 if sign == 1 else 1]
        influence_end = main["omit_date_contrast"][0 if sign == 1 else 1]
        controls = (panels["pilot_minus_placebo"], quality, early, late)
        if (main[winner] > 0 and sign * interval_end > 0 and sign * influence_end > 0
                and all(sign * x["geometry_minus_speed"] > 0 for x in controls)):
            return winner + "_led"
    return "unresolved_order"


def analyze(folder):
    tracks = defaultdict(list)
    for row in load(folder, 6):
        tracks[row["ID"]].append(row)
    audit = defaultdict(list)
    for row in load(folder, 3):
        audit[row["ID"]].append((int(row["Order"][1:]), row["Stimuli"]))
    if audit.keys() != tracks.keys():
        raise ValueError("Tag identity mismatch")
    cases = []
    for tag, rows in sorted(tracks.items()):
        points = [point(row) for row in rows]
        playbacks = runs(rows)
        observed = [(i, kind) for i, (_, _, kind) in enumerate(playbacks, 1)]
        if observed != sorted(audit[tag]):
            raise ValueError("Stimulus/order mismatch")
        pool = donors(points, playbacks)
        for order, current in enumerate(playbacks, 1):
            t, _, kind = current
            case = {"tag": tag, "kind": kind, "order": order, "pool": len(pool)}
            if kind == "Upsweep":
                case["main"] = {"excluded": "upsweep_missing_track"}
                cases.append(case)
                continue
            case["main"], selected = match(points, playbacks, current, pool, t)
            case["placebo"], _ = match(points, playbacks, current, pool, t - 4)
            case["local"], _ = match(points, playbacks, current, pool, t, local=True)
            for key, shift in (("early", -1), ("late", 1)):
                if "excluded" in case["main"]:
                    case[key] = {"excluded": "main_unavailable"}
                else:
                    case[key], _ = match(points, playbacks, current, pool, t,
                                         shift=shift, selected=selected)
            cases.append(case)

    pilot = [case for case in cases if case["kind"] == "PW"]
    noise = [case for case in cases if case["kind"] == "Noise"]
    quality = [case for case in pilot if case["tag"] not in WEAK]
    common = [case for case in pilot if all("excluded" not in case[key]
                                            for key in ("main", "placebo"))]
    shifts = [case for case in pilot if all("excluded" not in case[key]
                                            for key in ("early", "late"))]
    paired = {case["tag"]: case for case in noise if "excluded" not in case["main"]}
    differences = [
        (case["tag"], compare(case["main"], paired[case["tag"]]["main"]), case["order"])
        for case in pilot
        if case["tag"] in paired and "excluded" not in case["main"]
    ]
    panels = {
        "pilot": summary(available(pilot, "main"), uncertainty=True),
        "pilot_quality": summary(available(quality, "main")),
        "pilot_placebo_common": summary(available(common, "main")),
        "placebo": summary(available(common, "placebo")),
        "pilot_minus_placebo": summary([(c["tag"], compare(c["main"], c["placebo"]))
                                        for c in common]),
        "onset_common": summary(available(shifts, "main")),
        "shift_early": summary(available(shifts, "early")),
        "shift_late": summary(available(shifts, "late")),
        "pilot_local": summary(available(pilot, "local")),
        "noise": summary(available(noise, "main")),
        "pilot_minus_noise": summary([(tag, diff) for tag, diff, _ in differences]),
        "pilot_first": summary([(tag, diff) for tag, diff, order in differences if order == 1]),
        "pilot_second": summary([(tag, diff) for tag, diff, order in differences if order == 2]),
    }
    aliases = {tag: f"W{i}" for i, tag in enumerate(sorted(tracks), 1)}
    for case in cases:
        case["weak"] = {"oo23_181b": "interpolated", "oo22_228a": "short"}.get(case["tag"])
        case["tag"] = aliases[case["tag"]]
    return {"classification": classify(panels), "panels": panels, "cases": cases}


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Usage: score.py DIR")
    print(json.dumps(analyze(Path(sys.argv[1])), indent=2, allow_nan=False))
