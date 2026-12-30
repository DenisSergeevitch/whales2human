"""Independent recount using ordered runs and integer tenths of a metre."""
from collections import defaultdict
import csv
from datetime import datetime, timedelta
from decimal import Decimal, InvalidOperation
from fractions import Fraction
import gzip
import hashlib
from itertools import groupby, product
import json
from pathlib import Path
import subprocess
import sys

REFERENCE = (
    "17a427defdd6b1d084c02b253203027dbef7eb91:"
    "experiments/tagged-course/norway/headings.csv.gz"
)
HASH = "40861bc52ad8806c68e23821bbb3bee837b227b464123b85f6d0d28b3433759b"
ROSTER = set("""
sw09_141a sw09_142a sw16_130a sw16_134b sw16_135a sw16_136a sw17_180a sw17_182b
sw17_184a sw17_186b sw17_188a sw17_191a sw19_248b sw19_255b sw19_259b
""".split())
ARM = dict.fromkeys("CAS CAS2 HPAS HPAS_ds HPASF-C HPASS-C HPASS-D MPAS MPASS-C PAS_mf XHPAS-C XHPAS-D".split(), "active")
ARM.update(NSF="silent", NSS="silent")


def require(condition, explanation):
    if not condition:
        raise ValueError(explanation)


def load():
    compressed = subprocess.check_output(["git", "show", REFERENCE])
    require(hashlib.sha256(compressed).hexdigest() == HASH, "Minute export digest")
    tracks = defaultdict(list)
    for tag, utc, _, _, depth, sonar, label, _ in csv.reader(
        gzip.decompress(compressed).decode("utf-8").splitlines()
    ):
        if tag in ROSTER:
            tracks[tag].append((datetime.fromisoformat(utc), label, sonar, depth))
    require(set(tracks) == ROSTER, "Roster mismatch")
    for events in tracks.values():
        events.sort()
        require(len({event[0] for event in events}) == len(events), "Duplicate time")
    return tracks


def connected_groups(tracks):
    days = {tag: {row[0].date() for row in rows} for tag, rows in tracks.items()}
    pending = set(days)
    groups = {}
    while pending:
        tags = {min(pending)}
        used_days = set(days[min(pending)])
        while True:
            overlapping = {tag for tag in pending if used_days & days[tag]}
            if tags == overlapping:
                break
            tags = overlapping
            used_days = set.union(*(days[tag] for tag in tags))
        pending -= tags
        first = min(used_days).isoformat()
        last = max(used_days).isoformat()
        key = first if first == last else first + "/" + last[-2:]
        groups.update(dict.fromkeys(tags, key))
    require(len(set(groups.values())) == 13, "Group count mismatch")
    return groups


def tenth(text):
    value = Decimal(text) * 10
    require(value.is_finite() and value == value.to_integral_value(), "Invalid tenth-metre field")
    return int(value)


def enumerate_windows(track, tag):
    trials = {}
    values = {}
    i = 0
    for label, run in groupby(track, key=lambda row: row[1]):
        start = i
        i += sum(1 for _ in run)
        if label not in ARM:
            continue
        utc = track[start][0].isoformat()
        arm = ARM[label]
        status = "unmatched"
        window = track[max(0, start - 10):start + 4]
        if len(window) != 14 or any(
            later[0] - earlier[0] != timedelta(seconds=60)
            for earlier, later in zip(window, window[1:])
        ):
            status = "missing coverage"
        elif set(row[2] for row in window[:10]) != {"no"}:
            status = "prior sonar"
        elif {(row[1], row[2]) for row in window[10:]} != {
            (label, "yes" if arm == "active" else "no")
        }:
            status = "pass mismatch"
        else:
            try:
                early0, early1, early2, early3, _, b0, _, _, b3, p0, p1, p2 = (
                    tenth(row[3]) for row in window[1:10] + window[11:]
                )
            except (InvalidOperation, ValueError):
                status = "missing depth"
            else:
                lead = 6 * early3 - 3 * early0 - sum(tenth(row[3]) for row in window[6:9])
                post = 6 * b3 - 3 * b0 - p0 - p1 - p2
                values[utc] = (early0 + early1 + early2 + early3, early3 - early0, post, lead)
        trials[utc] = {"tag": tag, "utc": utc, "arm": arm, "session": label, "status": status}
    return trials, values


def recount(trials, values, group):
    ranked = {}
    active = [utc for utc in values if trials[utc]["arm"] == "active"]
    silent = [utc for utc in values if trials[utc]["arm"] == "silent"]
    for a in active:
        for b in silent:
            ad, aslope, _, _ = values[a]
            bd, bslope, _, _ = values[b]
            dd, ds = abs(ad - bd), abs(aslope - bslope)
            if dd <= 4000 and ds <= 600:
                ranked[(3 * dd + 20 * ds, a, b)] = (dd, ds)
    accepted = {}
    for index, a, b in sorted(ranked):
        if a not in active or b not in silent:
            continue
        active.remove(a)
        silent.remove(b)
        trials[a]["status"] = trials[b]["status"] = "matched"
        dd, ds = ranked[index, a, b]
        post = values[a][2] - values[b][2]
        lead = values[a][3] - values[b][3]
        accepted[a, b] = {
            "tag": trials[a]["tag"], "group": group, "active": a, "silent": b,
            "depth_distance": str(Fraction(dd, 40)), "slope_distance": str(Fraction(ds, 30)),
            "contrast": [str(Fraction(n, 30)) for n in (post, lead, post - lead)],
        }
    return accepted


def weighted_mean(measurements):
    return [
        sum(Fraction(values[j]) for values in measurements) / len(measurements)
        for j in range(3)
    ]


def validate(reference, tracks, grouper):
    expected_trials = {(row["tag"], row["utc"]): row for row in reference["trials"]}
    reported_pairs = {(row["tag"], row["active"], row["silent"]): row for row in reference["pairs"]}
    observed_pairs = {}
    by_group = defaultdict(list)
    for tag, track in tracks.items():
        trials, values = enumerate_windows(track, tag)
        expected_tag = {utc: entry for (name, utc), entry in expected_trials.items() if tag == name}
        pairs = recount(trials, values, grouper[tag])
        require(trials == expected_tag, f"Candidate or exclusion mismatch on {tag}")
        observed_pairs.update({(tag, *edge): row for edge, row in pairs.items()})
        if pairs:
            by_group[grouper[tag]].append(weighted_mean([row["contrast"] for row in pairs.values()]))
    require(observed_pairs == reported_pairs, "Matched pair or contrast mismatch")
    groups = {key: weighted_mean(tag_means) for key, tag_means in by_group.items()}
    require(
        {key: list(map(str, value)) for key, value in groups.items()} == reference["groups"],
        "Encounter contrast mismatch",
    )
    averages = weighted_mean(list(groups.values())) if groups else None
    require((list(map(str, averages)) if averages else None) == reference["mean"], "P/L/Q mismatch")
    omitted = {}
    if len(groups) > 1:
        for key in groups:
            omitted[key] = weighted_mean([value for group, value in groups.items() if group != key])
    require(
        {key: list(map(str, value)) for key, value in omitted.items()} == reference["leave_out"],
        "Leave-one-group mismatch",
    )
    positive = sum(q > 0 for _, _, q in groups.values())
    negative = sum(q < 0 for _, _, q in groups.values())
    active_signs = positive + negative
    at_least_observed = sum(
        sum(signs) >= positive for signs in product((0, 1), repeat=active_signs)
    )
    require(
        [positive, len(groups) - active_signs, negative] == reference["signs"]
        and str(Fraction(at_least_observed, 2**active_signs)) == reference["sign_tail"],
        "Exact sign-tail mismatch",
    )
    if len(groups) < 5:
        expected_verdict = "inadequate support"
    else:
        post, lead, excess = averages
        all_omissions_positive = min(min(p, q) for p, _, q in omitted.values()) > 0
        if min(post, excess) >= 5 and 2 * abs(lead) < post and all_omissions_positive:
            expected_verdict = "post-specific"
        elif lead >= max(5, post):
            expected_verdict = "pre-existing"
        elif min(post, excess) <= 0:
            expected_verdict = "failed prediction"
        else:
            expected_verdict = "inconclusive"
    require(expected_verdict == reference["verdict"], "Verdict mismatch")
    return len(observed_pairs), len(groups)


if __name__ == "__main__":
    events = load()
    groups = connected_groups(events)
    scorer = Path(__file__).with_name("score.py")
    result = json.loads(subprocess.check_output([sys.executable, "-I", str(scorer), "--json"]))
    pairs, supported = validate(result, events, groups)
    print(f"Independent check passed: {len(result['trials'])} candidates, {pairs} matched pairs, {supported} groups")
