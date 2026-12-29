"""Whole-date deletion thresholds for published W01 comparisons."""
import argparse
from collections import Counter
from fractions import Fraction as F
from math import comb
import re
from hashlib import sha256
import json
from pathlib import Path
import subprocess

REV = "3d749ffcf755198fb6b6b0b00b461e9de643bb25"
PINS = {
    "experiments/recheck-closing-disjoint/score.txt": "ef5f312cc4e40ca90de49de39fb33fdbf9e49173fb9f38cff3d75bccf7b37d22",
    "experiments/recheck-closing-disjoint/followup.txt": "1092c6bdf80830197ee9bc3e1724335d14d3a7e9e48a9e20ea8ed38e973251b7",
    "experiments/w01-single-use/audit.txt": "87ee761e60391db0fb8d34ae8f6d1752c3acd313936da7f9245e7119a2869558",
    "discoveries/closing.md": "db6f68ef38bd7cb73af2e324c9fb0d8f561673c47a4498ff0ba898fc14df1279",
    "discoveries/closing-disjoint.md": "c013246af45d15973beb42c21d2c6ca7b45866a7b138f00b8f545c124c5d7087",
    "theories/current/may-boundaries.md": "a2d89583911dd2d53109f28bf2395193e381438ebcd1f84a3e261ce512a05041",
    "experiments/second-view/README.md": "3a105ede8a0c1fc402d0b103b01cf5fd13ef3f87844a0b9d384e837cef057649",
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


def extract(text, section):
    body = text.split("== " + section + ":", 1)[1].split("\n==", 1)[0]
    pattern = (r"^    (\d{4}-\d\d-\d\d): forecasts (\d+), pairs (\d+), "
               r"max set (\d+), ([+-]\d+) to ([+-]\d+)$")
    days = {}
    for day, *values in re.findall(pattern, body, re.M):
        f, edges, n, lo, hi = map(int, values)
        require(day not in days and 0 < n <= f <= edges and -n <= lo <= hi <= n,
                "Inconsistent day")
        days[day] = f, edges, n, lo, hi
    require(days, "No days")
    return days


def count(weights):
    """Keep every date or drop it. The state records removals and remaining sum."""
    n = len(weights)
    require(n, "Need a scored date")
    start = sum(weights.values())
    dp = Counter({(0, start):1})
    for value in weights.values():
        more = dp.copy()
        for (k, total), ways in dp.items():
            more[k+1, total-value] += ways
        dp = more
    counts = [Counter() for _ in range(n)]
    for (k, value), ways in dp.items():
        if k < n:
            counts[k]["negative" if value < 0 else "zero" if value == 0 else "positive"] += ways
    require(all(row.total() == comb(n, k) for k, row in enumerate(counts)), "Partition failed")
    first = {}
    for label, signs in [("nonpositive", ("negative","zero")), ("negative", ("negative",))]:
        first[label] = None
        for k, row in enumerate(counts):
            ways = sum(row[x] for x in signs)
            if ways:
                # A witness removing the largest contributions minimizes the endpoint.
                witness = sorted(weights, key=lambda d:(-weights[d], d))[:k]
                left = start - sum(weights[d] for d in witness)
                require(left < 0 or (label == "nonpositive" and left == 0), "Invalid witness")
                first[label] = dict(removed=k, subsets=ways, possible=comb(n,k), example=witness)
                break
    return dict(first=first, by_number_removed=counts)


def summarize(days):
    f, edges, pairs, lo, hi = map(sum, zip(*days.values()))
    out = dict(dates=len(days), forecasts=f, edges=edges, pairs=pairs, extra_hits=[lo,hi])
    for mode in ("pooled", "equal_dates"):
        group = {}
        for side, pos in (("lower",3), ("upper",4)):
            weights = {d:F(row[pos], row[2] if mode == "equal_dates" else 1)
                       for d,row in days.items()}
            rate = sum(weights.values()) / (len(days) if mode == "equal_dates" else pairs)
            group[side] = dict(full_rate=str(rate), **count(weights))
        out[mode] = group
    return out


def caribbean(files, screened):
    # For ordinary matched forecasts only the signs of the two birth contrasts
    # matter. The published expectations there are rounded.
    rows = files["experiments/w01-single-use/audit.txt"].splitlines()
    prefix = "day S01 base " + ("list " if screened else "old ")
    days = {}
    for line in rows:
        if line.startswith(prefix):
            date, _, _, hits, n, exp, *_ = line[len(prefix):].split()
            if int(n):
                days[date] = (int(n), F(hits) - F(exp))
    require(len(days) == 5 and sum(v[0] for v in days.values()) == (52 if screened else 54),
            "S01 denominators")
    may = files["theories/current/may-boundaries.md"]
    closing = files["discoveries/closing.md"]
    require("one on each date" in may and "2 / 2 | 0.00" in closing, "May controls")
    for day in ("20", "23"):
        days["2018-05-" + day] = (1, F(1))
    require("69/73 vs" in closing and "38.83 expected" in closing and
            "72 / 76 | 42.17" in closing and "31 March 2015" in files["experiments/second-view/README.md"],
            "Check published screens")
    days["2023-07-08"] = (73, 69-F("38.83")) if screened else (76, 72-F("42.17"))
    return dict(forecasts=sum(v[0] for v in days.values()),
                tied_dates=[d for d, (_,x) in days.items() if x == 0],
                **count({d:x for d, (_,x) in days.items()}))


def run(files):
    score = files["experiments/recheck-closing-disjoint/score.txt"]
    follow = files["experiments/recheck-closing-disjoint/followup.txt"]
    original, strict = (extract(score, k) for k in ("R", "B1"))
    require(strict.keys() <= original.keys(), "Different sites")
    common = {d:original[d] for d in strict}
    require("62/64 vs 57.33, advantage +4.67, 19 dates, pairs 46, +3 to +4" in follow,
            "Check fixed forecasts")
    require("Exact decimals give" in files["discoveries/closing-disjoint.md"], "Check arithmetic")
    panels = {k:summarize(v) for k,v in (("original",original), ("common_dates",common),
                                         ("recent_gap",strict))}
    for k, target in [("original",(28,129,71,[6,10])), ("recent_gap",(19,64,41,[1,2]))]:
        p = panels[k]
        require((p["dates"],p["forecasts"],p["pairs"],p["extra_hits"]) == target, "Baseline")
    return dict(pacific=panels, same_64_with_original_peers=dict(pairs=46, extra_hits=[3,4]),
                caribbean_original=caribbean(files, False), caribbean_screened=caribbean(files, True))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--snapshot", type=Path, help="Directory of pinned inputs instead of Git")
    args = parser.parse_args()
    try:
        result = run(snapshot(args.snapshot))
        print(json.dumps(dict(revision=REV, **result), indent=2, sort_keys=True))
    except (OSError, ValueError, KeyError, subprocess.CalledProcessError) as exc:
        parser.error(str(exc))
