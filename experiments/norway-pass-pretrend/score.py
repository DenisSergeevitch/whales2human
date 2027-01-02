"""Forecast and lead contrast on matched active and silent vessel passes."""
import argparse
from collections import Counter, defaultdict
import csv
from datetime import datetime, timedelta
from fractions import Fraction
import gzip
import hashlib
import io
import json
from math import comb
import subprocess

BLOB = (
    "17a427defdd6b1d084c02b253203027dbef7eb91:"
    "experiments/tagged-course/norway/headings.csv.gz"
)
DIGEST = "40861bc52ad8806c68e23821bbb3bee837b227b464123b85f6d0d28b3433759b"
GROUPS = {
    "2009-05-21": ("sw09_141a",),
    "2009-05-22/23": ("sw09_142a",),
    "2016-05-09": ("sw16_130a",),
    "2016-05-13/16": ("sw16_134b", "sw16_135a", "sw16_136a"),
    "2017-06-29/30": ("sw17_180a",),
    "2017-07-01/02": ("sw17_182b",),
    "2017-07-03/04": ("sw17_184a",),
    "2017-07-05/06": ("sw17_186b",),
    "2017-07-07/08": ("sw17_188a",),
    "2017-07-10/11": ("sw17_191a",),
    "2019-09-05/06": ("sw19_248b",),
    "2019-09-12/13": ("sw19_255b",),
    "2019-09-16/17": ("sw19_259b",),
}
ACTIVE = set("CAS CAS2 HPAS HPAS_ds HPASF-C HPASS-C HPASS-D MPAS MPASS-C PAS_mf XHPAS-C XHPAS-D".split())
SILENT = {"NSF", "NSS"}
MINUTE = timedelta(minutes=1)
DEPTH_OFFSETS = (*range(-9, 0), 1, 2, 3)


def average(values):
    values = list(values)
    return sum(values) / len(values)


def mean_contrasts(rows):
    return tuple(average(column) for column in zip(*rows))


def read_minutes():
    data = subprocess.check_output(["git", "show", BLOB])
    if hashlib.sha256(data).hexdigest() != DIGEST:
        raise ValueError("Unexpected minute export digest")
    minutes = {tag: {} for tags in GROUPS.values() for tag in tags}
    for row in csv.DictReader(io.StringIO(gzip.decompress(data).decode("utf-8"))):
        tag = row["tag"]
        if tag not in minutes:
            continue
        time = datetime.fromisoformat(row["start_utc"])
        if time in minutes[tag]:
            raise ValueError(f"Duplicate minute for {tag} at {time}")
        minutes[tag][time] = row
    if any(not rows for rows in minutes.values()):
        raise ValueError("Missing roster tag")
    return minutes


def describe_trials(minutes):
    eligible = defaultdict(lambda: defaultdict(list))
    trials = []
    for tag, rows in minutes.items():
        previous_session = None
        for time, row in sorted(rows.items()):
            session = row["session"]
            is_start = session != previous_session
            previous_session = session
            if not is_start or session not in ACTIVE | SILENT:
                continue
            arm = "active" if session in ACTIVE else "silent"
            trial = {"tag": tag, "utc": time.isoformat(), "session": session, "arm": arm}
            trials.append(trial)
            window = {j: rows.get(time + j * MINUTE) for j in range(-10, 4)}
            if None in window.values():
                trial["status"] = "missing coverage"
                continue
            if any(window[j]["sonar"] != "no" for j in range(-10, 0)):
                trial["status"] = "prior sonar"
                continue
            expected_sonar = "yes" if arm == "active" else "no"
            if any(
                window[j]["session"] != session or window[j]["sonar"] != expected_sonar
                for j in range(4)
            ):
                trial["status"] = "pass mismatch"
                continue
            try:
                depth = {j: Fraction(window[j]["least_depth_m"]) for j in DEPTH_OFFSETS}
            except ValueError:
                trial["status"] = "missing depth"
                continue

            def residual(anchor):
                slope = (depth[anchor] - depth[anchor - 3]) / 3
                return average(depth[anchor] + k * slope - depth[anchor + k] for k in (2, 3, 4))

            eligible[tag][arm].append((
                trial,
                average(depth[j] for j in (-9, -8, -7, -6)),
                (depth[-6] - depth[-9]) / 3,
                residual(-1),
                residual(-6),
            ))
            trial["status"] = "unmatched"
    return trials, eligible


def match(tag_trials):
    edges = []
    for active in tag_trials["active"]:
        for silent in tag_trials["silent"]:
            depth_distance = abs(active[1] - silent[1])
            slope_distance = abs(active[2] - silent[2])
            if depth_distance <= 100 and slope_distance <= 20:
                distance = depth_distance / 100 + slope_distance / 20
                edges.append((distance, active[0]["utc"], silent[0]["utc"], depth_distance, slope_distance, active, silent))
    pairs = []
    for _, active_time, silent_time, depth_distance, slope_distance, active, silent in sorted(edges):
        if active[0]["status"] != "unmatched" or silent[0]["status"] != "unmatched":
            continue
        active[0]["status"] = silent[0]["status"] = "matched"
        post = active[3] - silent[3]
        lead = active[4] - silent[4]
        pairs.append({
            "tag": active[0]["tag"],
            "active": active_time,
            "silent": silent_time,
            "depth_distance": depth_distance,
            "slope_distance": slope_distance,
            "contrast": (post, lead, post - lead),
        })
    return pairs


def score():
    trials, eligible = describe_trials(read_minutes())
    pairs = []
    groups = {}
    for group, tags in GROUPS.items():
        tag_means = []
        for tag in tags:
            tag_pairs = match(eligible[tag])
            if tag_pairs:
                tag_means.append(mean_contrasts([row["contrast"] for row in tag_pairs]))
                pairs.extend(dict(row, group=group) for row in tag_pairs)
        if tag_means:
            groups[group] = mean_contrasts(tag_means)
    group_means = list(groups.values())
    average_result = mean_contrasts(group_means) if group_means else None
    leave_out = {
        omitted: mean_contrasts([means for group, means in groups.items() if group != omitted])
        for omitted in groups
    } if len(groups) > 1 else {}
    positive = sum(means[2] > 0 for means in group_means)
    negative = sum(means[2] < 0 for means in group_means)
    nonzero = positive + negative
    sign_tail = Fraction(sum(comb(nonzero, k) for k in range(positive, nonzero + 1)), 2**nonzero)
    if len(groups) < 5:
        verdict = "inadequate support"
    else:
        post, lead, excess = average_result
        if (
            post >= 5 and excess >= 5 and abs(lead) < post / 2
            and all(p > 0 and q > 0 for p, _, q in leave_out.values())
        ):
            verdict = "post-specific"
        elif lead >= 5 and lead >= post:
            verdict = "pre-existing"
        elif post <= 0 or excess <= 0:
            verdict = "failed prediction"
        else:
            verdict = "inconclusive"
    return {
        "trials": trials, "pairs": pairs, "groups": groups,
        "mean": average_result, "leave_out": leave_out,
        "signs": [positive, len(groups) - nonzero, negative], "sign_tail": sign_tail,
        "verdict": verdict,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    result = score()
    if args.json:
        print(json.dumps(result, default=str))
    else:
        for arm in ("active", "silent"):
            counts = Counter(row["status"] for row in result["trials"] if row["arm"] == arm)
            print(arm, sum(counts.values()), dict(sorted(counts.items())))
        if result["mean"] is not None:
            print("P/L/Q in metres", " / ".join(f"{float(value):.6f}" for value in result["mean"]))
        print(f'{len(result["pairs"])} pairs, {len(result["groups"])} groups: {result["verdict"]}')
