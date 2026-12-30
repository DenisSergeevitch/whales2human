"""Frozen retrospective comparison of quick runs and silent stops."""
import csv
import hashlib
import io
import json
import math
import random
import re
import subprocess
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean

BLOB = "dc33a818501abd1790928c2b0d6d663eaa01196b"
DIGEST = "4aace657af55a490e94b0aa9767f7eb5203352ba5b83f72771f0da766f43cad3"
FIELDS = (
    "what recorder recording second a b a_minus_b_deg kind before after "
    "had_it_turned metres buzz both_say_buzz a_stops first_heard"
).split()


def raw_table():
    root = Path(__file__).resolve().parents[2]
    raw = subprocess.check_output(["git", "cat-file", "blob", BLOB], cwd=root)
    if hashlib.sha256(raw).hexdigest() != DIGEST:
        raise ValueError("input digest differs from plan")
    return raw.decode("utf-8")


def read_rows():
    rows = csv.DictReader(io.StringIO(raw_table()))
    if rows.fieldnames != FIELDS:
        raise ValueError("unexpected input schema")
    valid, exclusions = [], Counter()
    for line, row in enumerate(rows, 2):
        what = row["what"]
        exclusions[f"source_{what}"] += 1
        if what not in {"buzz", "silent"}:
            continue
        if not row["recorder"].startswith("BLE"):
            exclusions[f"outside_Blake_{what}"] += 1
            continue
        if what == "buzz" and row["a_stops"] != "yes":
            exclusions["buzz_without_drop"] += 1
            continue
        row["line"] = line
        row["day"] = row["recording"][:8]
        for name in ("second", "a_minus_b_deg", "before", "after"):
            row[name] = float(row[name])
            if not math.isfinite(row[name]):
                raise ValueError(f"nonfinite {name} at line {line}")
        row["kind"] = int(row["kind"])
        if (not re.fullmatch(r"[0-9]{8}", row["day"])
                or row["kind"] not in range(4)
                or not row["a"] or not row["b"]
                or (what == "buzz" and not row["buzz"])):
            raise ValueError(f"invalid row at line {line}")
        valid.append(row)
        exclusions[f"eligible_{what}"] += 1
    return valid, dict(exclusions)


def match(rows):
    groups = defaultdict(lambda: ([], []))
    for row in rows:
        groups[row["recorder"], row["day"], row["kind"]][row["what"] == "silent"].append(row)
    edges = []
    for buzzes, stops in groups.values():
        for buzz in buzzes:
            for stop in stops:
                same_recording = buzz["recording"] == stop["recording"]
                if same_recording and abs(buzz["second"] - stop["second"]) < 190:
                    continue
                slope = abs(buzz["before"] - stop["before"])
                angle = abs(abs(buzz["a_minus_b_deg"]) - abs(stop["a_minus_b_deg"]))
                if slope > .5 or angle > 15:
                    continue
                same_tracks = same_recording and (buzz["a"], buzz["b"]) == (stop["a"], stop["b"])
                rank = (not same_tracks, not same_recording, slope, angle, buzz["line"], stop["line"])
                edges.append((rank, buzz, stop))
    used_buzzes, used_stops, matches = set(), set(), []
    for rank, buzz, stop in sorted(edges):
        stop_key = (stop["recorder"], stop["recording"], stop["second"])
        if buzz["buzz"] in used_buzzes or stop_key in used_stops:
            continue
        used_buzzes.add(buzz["buzz"])
        used_stops.add(stop_key)
        matches.append((rank, buzz, stop))
    return matches, edges


def summarize(matches, clip=False):
    dates = defaultdict(list)

    def slope(row, key):
        value = row[key]
        return max(-5, min(5, value)) if clip else value

    for _, buzz, stop in matches:
        b = slope(buzz, "after") - slope(buzz, "before")
        s = slope(stop, "after") - slope(stop, "before")
        dates[buzz["day"]].append((b, s, b - s, slope(buzz, "before") - slope(stop, "before")))
    return {
        date: {"n": len(stats), **dict(zip(("buzz", "silent", "contrast", "pre_gap"), map(mean, zip(*stats))))}
        for date, stats in sorted(dates.items())
    }


def uncertainty(dates):
    if not dates:
        return {"point": None, "interval": None, "omit": {}}
    scores = [day["contrast"] for day in dates.values()]
    n = len(scores)
    rng = random.Random(4258)
    draws = sorted(mean(scores[rng.randrange(n)] for _ in scores) for _ in range(10_000))

    def percentile(fraction):
        position = fraction * (len(draws) - 1)
        low = math.floor(position)
        return draws[low] + (position - low) * (draws[low + 1] - draws[low])

    return {
        "point": mean(scores),
        "interval": [percentile(.025), percentile(.975)],
        "omit": {d: mean(y for k, y in enumerate(scores) if k != i)
                 for i, d in enumerate(dates) if n > 1},
    }


def decide(n, dates, stats):
    if n < 12 or len(dates) < 6:
        return "insufficient matched support"
    lo, hi = stats["interval"]
    omitted = stats["omit"].values()
    if lo > 0 and stats["point"] >= .33 and min(omitted) > 0:
        return "exploratory positive excess"
    if hi < .33 and max(omitted) < .33:
        return "benchmark above the conditional estimates"
    return "unresolved"


def close(row):
    if not row["metres"]:
        return False
    value = float(row["metres"])
    return math.isfinite(value) and 0 <= value <= 1000


def analyze():
    rows, exclusions = read_rows()
    matches, edges = match(rows)
    dates = summarize(matches)
    clipped = summarize(matches, clip=True)
    near = summarize([m for m in matches if close(m[1]) and close(m[2])])
    stats = uncertainty(dates)
    return {
        "input_counts": exclusions,
        "eligible_dates": len({row["day"] for row in rows}),
        "edges": len(edges),
        "edge_supported_rows": [len({edge[arm]["line"] for edge in edges}) for arm in (1, 2)],
        "matched": len(matches),
        "same_recording": sum(not rank[1] for rank, _, _ in matches),
        "same_tracks": sum(not rank[0] for rank, _, _ in matches),
        "unmatched_dates": sorted({row["day"] for row in rows} - dates.keys()),
        "dates": dates,
        "mean": {key: mean(d[key] for d in dates.values()) if dates else None
                 for key in ("buzz", "silent", "pre_gap")},
        "primary": stats,
        "clipped": {"n": len(matches), **uncertainty(clipped)},
        "close": {"n": sum(d["n"] for d in near.values()), "dates": near, **uncertainty(near)},
        "verdict": decide(len(matches), dates, stats),
    }


if __name__ == "__main__":
    print(json.dumps(analyze(), indent=2))
