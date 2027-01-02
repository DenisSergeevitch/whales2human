"""Audit date and tag concentration in the published W01 and W02 panels."""
import argparse
from collections import Counter
import csv
from fractions import Fraction as F
from io import StringIO
from itertools import product
from hashlib import sha256
import json
from pathlib import Path
import subprocess

REV = "3fcfdcb75210e1d5fd1cd55ac50d1471906e92b9"
PINS = {
    "experiments/dive-events.csv": "12b3e74147c3ee497712ee967bd9b88346ae4936aa61e3519be10cac7efb1429",
    "discoveries/dive.md": "7bf9b2d74933eba548fa1de771dcd0c9164a2ae364afddfcaafd329f2047ee68",
    "theories/current/blind-view.md": "6207a867c114c7a89072190830a06ebfec1e014176960a9a140b19073e236a30",
    "theories/current/may-boundaries.md": "a2d89583911dd2d53109f28bf2395193e381438ebcd1f84a3e261ce512a05041",
    "discoveries/closing.md": "db6f68ef38bd7cb73af2e324c9fb0d8f561673c47a4498ff0ba898fc14df1279",
    "experiments/second-view/README.md": "3a105ede8a0c1fc402d0b103b01cf5fd13ef3f87844a0b9d384e837cef057649",
    "experiments/retagged-closing-cases.csv": "ee783a379d4b8877cd6f3abce9f791b6db8666daa8a461b964eb21d571e71e3e",
    "discoveries/closing-retagged.md": "a06efef87fcacfe3b2df3d37ac6cd179989887d2d6adad979fcb61a0f6ce4865",
    "discoveries/dive-equal-date.md": "4dc2803a5cdc16acad1ac09d1b2ddb4ec57220447bb859aa24bc63cb50ce4769",
}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def snapshot(root=None):
    """Read a fixed set of public summaries. Do not use a moving checkout."""
    files = {}
    for name, digest in PINS.items():
        if root is None:
            data = subprocess.check_output(["git", "--no-replace-objects", "--no-lazy-fetch",
                                            "cat-file", "blob", f"{REV}:{name}"])
        else:
            data = (root / name).read_bytes()
        require(sha256(data).hexdigest() == digest, f"Expected {name} from {REV}")
        files[name] = data.decode("utf-8")
    return files


def profile(counts):
    require(counts and all(m > 0 for m in counts.values()), "Expected nonempty groups")
    n = sum(counts.values())
    top = sorted(counts, key=lambda k: (-counts[k], k))
    return dict(n=n, groups=len(counts), counts=dict(counts),
                largest=top[0], share=counts[top[0]]/n, without_largest=n-counts[top[0]],
                top_two=sum(counts[k] for k in top[:2]),
                balanced_groups=n*n/sum(m*m for m in counts.values()))


def schedules(files):
    # Read S01 denominators in the original columns, skipping dates with no forecast.
    full, matched = {}, {}
    for line in files["theories/current/blind-view.md"].splitlines():
        if line.startswith(("| 2014-", "| 2015-")):
            d, _, _, a, b, _ = (v.strip() for v in line.split("|")[1:-1])
            if a != "–":
                full[d], matched[d] = (int(x.split("/")[1]) for x in (a, b))
    require(sum(full.values()) == 74 and sum(matched.values()) == 54, "S01 counts")
    may = files["theories/current/may-boundaries.md"]
    require("forecasts had matches, one on each date" in may, "S04 counts")
    for day in ("20", "23"):
        key = "2018-05-" + day
        full[key] = sum(line.startswith("| " + day + " |") for line in
                        may.split("## Can we trust")[0].splitlines())
        matched[key] = 1
    w01 = files["discoveries/closing.md"]
    require(all(t in w01 for t in ("79 / 84", "72 / 76", "74/79", "69/73", "50/52", "69/72")),
            "Birth or screen counts")
    require("31 March 2015" in files["experiments/second-view/README.md"], "Date of duplicates")
    full["2023-07-08"], matched["2023-07-08"] = 84, 76
    result = {}
    for name, counts, left in (("all", full, 79), ("matched", matched, 73)):
        result[name] = profile(counts)
        counts["2015-03-31"] -= 2
        counts["2023-07-08"] = left
        result[name + "_screened"] = profile(counts)
    return result


def summarize(rows, linked):
    tag = Counter(r["tag"] for r in rows)
    wearer = Counter()
    day = Counter(r["date"] for r in rows)
    block = Counter()
    for r in rows:
        t, d = r["tag"], r["date"]
        wearer["FORK" if t in linked else t] += 1
        block["linked_dates" if d in linked.values() else d] += 1
    return dict(date=profile(day), tag=profile(tag), wearer_of_tag=profile(wearer),
                date_block=profile(block))


def common(trips, calls):
    summary = {}
    for field in ("date", "tag"):
        both = {r[field] for r in trips} & {r[field] for r in calls}
        summary[field] = dict(shared=sorted(both), trips=sum(r[field] in both for r in trips),
                              forecasts=sum(r[field] in both for r in calls))
    return summary


def gains(trips):
    # For each row, count every fast label in its tag once as a possible assignment.
    gains, sound, move = Counter(), Counter(), Counter()
    sizes = Counter(r["date"] for r in trips)
    for row in trips:
        d = row["date"]
        labels = [r["fast"] for r in trips if r["tag"] == row["tag"]]
        pred = row["fast"] == row["away"]
        null = F(labels.count(row["away"]), len(labels))
        gains[d] += (pred - null) / sizes[d]
        sound[d] += pred
        move[d] += row["descending"] == row["away"]
    return gains, sound, move


def flips(gains, linked_days):
    units = Counter()
    for d, value in gains.items():
        units["linked_dates" if d in linked_days else d] += value / len(gains)
    observed = sum(units.values())
    hits = 0
    for signs in product((-1, 1), repeat=len(units)):
        hits += sum(s*v for s, v in zip(signs, units.values())) >= observed
    return dict(mean=str(observed), at_least=hits, arrangements=2**len(units),
                nonzero=sum(bool(x) for x in units.values()))


def run(files):
    trips = list(csv.DictReader(StringIO(files["experiments/dive-events.csv"])))
    calls = list(csv.DictReader(StringIO(files["experiments/retagged-closing-cases.csv"])))
    matched = [r for r in calls if r["control_rows"]]
    require((len(trips), len(calls), len(matched)) == (45, 70, 51), "Unexpected panels")
    require("49 / 51" in files["discoveries/closing-retagged.md"], "T-78")
    require("FORK wore three of them (sw078a, sw085a, sw090b" in files["discoveries/dive.md"],
            "Wearer list")
    tags = {r["tag"]:r["date"] for r in trips}
    require(all(tags.get(r["tag"]) == r["date"] for r in trips+calls), "Tag/date mismatch")
    linked = {t:tags[t] for t in ("sw078a", "sw085a", "sw090b")}
    values, sound, move = gains(trips)
    reference = files["discoveries/dive-equal-date.md"]
    original = {}
    for line in reference.splitlines():
        if line.startswith(("| 2014-", "| 2015-")):
            date, size, hit, _, gain, motion = [s.strip() for s in line.split("|")[1:-1]]
            original[date] = int(size), int(hit), F(gain), int(motion)
    counts = Counter(t["date"] for t in trips)
    require(original == {d:(counts[d], sound[d], v, move[d]) for d, v in values.items()},
            "Does not recover the published date table")
    # Post-scope diagnostic. Retain the original within-tag expectations,
    # since no deployment in this panel spans two dates.
    joint = set(linked.values())
    rest = set(values) - joint
    sensitivity = dict(linked_share=str(sum(values[d] for d in joint) / sum(values.values())),
                       other_dates_mean=str(sum(values[d] for d in rest) / len(rest)),
                       other_dates_sound_minus_motion=str(sum(
                           F(sound[d]-move[d], counts[d]) for d in rest) / len(rest)))
    return dict(caribbean=schedules(files), t78=summarize(calls, linked), sensitivity=sensitivity,
                t78_matched=summarize(matched, linked), w02=summarize(trips, linked),
                overlap=common(trips, calls), overlap_matched=common(trips, matched),
                gains={k:str(v) for k, v in values.items()}, separate=flips(values, ()),
                joined=flips(values, set(linked.values())))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--snapshot", type=Path, help="Directory of pinned inputs instead of Git")
    args = parser.parse_args()
    try:
        result = run(snapshot(args.snapshot))
        print(json.dumps(dict(revision=REV, **result), indent=2, sort_keys=True))
    except (OSError, ValueError, KeyError, subprocess.CalledProcessError) as exc:
        parser.error(str(exc))
