"""Audit S01 decisions in W02 and W03. Python 3.11+, standard library."""

import argparse
import csv
import hashlib
from collections import defaultdict
from decimal import Decimal
from itertools import pairwise
from pathlib import Path

HERE = Path(__file__).resolve().parent
TAGS = {
    "106a",
    "106b",
    "114a",
    "114b",
    "119a",
    "119b",
    "061b",
    "078a",
    "078b",
    "078c",
    "085a",
    "090a",
    "090b",
}


def rows(path):
    with path.open(newline="", encoding="utf-8-sig") as stream:
        return list(csv.DictReader(stream))


def require(ok, message):
    if not ok:
        raise ValueError(message)


def read_calls(path):
    expected = next(
        line.split()[0]
        for line in (HERE / "inputs.sha256").read_text().splitlines()
        if line.endswith("  S01/sperm-whale-dialogues.csv")
    )
    require(hashlib.sha256(path.read_bytes()).hexdigest() == expected, "S01 checksum")
    return {i: r for i, r in enumerate(rows(path), 2) if r["REC"][2:6] in TAGS}


def gaps(row):
    return [1000 * Decimal(row[f"ICI{k}"]) for k in range(1, int(row["nClicks"]))]


def start(row):
    return 1000 * Decimal(row["TsTo"])


def regular(row):
    prefix = gaps(row)[:4]
    return (
        len(prefix) == 4
        and 360 <= sum(prefix) <= 600
        and 2 * max(prefix) <= 3 * min(prefix)
    )


def split(row):
    g = gaps(row)
    return (
        len(g) == 4
        and all(200 <= v <= 320 for v in g[:2])
        and all(100 <= v <= 200 for v in g[2:])
        and 5 * sum(g[:2]) >= 7 * sum(g[2:])
    )


def qualifies(call, prior, first):
    prev = prior.get(call["Whale"])
    return (
        prev is not None
        and regular(prev)
        and start(prev) + sum(gaps(prev)) < start(first)
        and start(call) - start(prev) <= 16000
        and bool(gaps(call))
    )


def rebuild(calls):
    recordings = defaultdict(list)
    for i, call in calls.items():
        recordings[call["REC"]].append(i)
    for rec, ids in recordings.items():
        ids.sort(key=lambda i: start(calls[i]))
        prior = {}
        for i, j in pairwise(ids):
            a, b = calls[i], calls[j]
            lag = start(b) - start(a)

            if (
                a["Whale"] != b["Whale"]
                and lag <= 1500
                and qualifies(a, prior, a)
                and qualifies(b, prior, a)
            ):
                yield (i, j), (rec, lag, lag - gaps(a)[0], int(split(a) and split(b)))
            prior[a["Whale"]] = a


def check_pairs(calls):
    expected = {}
    for row in rows(HERE / "paired-starts.csv"):
        if row["recording"] == "sw140b_Coda_27":
            continue
        key = int(row["earlier"]), int(row["later"])
        require(key not in expected, f"Duplicate pair {key}")
        expected[key] = (
            row["recording"],
            Decimal(row["lag_ms"]),
            Decimal(row["margin_ms"]),
            int(row["both_split"]),
        )
    found = dict(rebuild(calls))
    require(
        found.keys() == expected.keys(),
        f"Pair mismatch {found.keys() ^ expected.keys()}",
    )
    for key, value in found.items():
        require(
            value == expected[key],
            f"{key} reconstructed {value}, saved {expected[key]}",
        )
    print(
        "W03 tagged pairs",
        len(found),
        "joint changes",
        sum(v[3] for v in found.values()),
    )


def check_trips(calls):
    trips = rows(HERE / "dive-events.csv")
    require(
        len({r["dialogue_row"] for r in trips}) == len(trips) == 45, "W02 row inventory"
    )
    for trip in trips:
        i = int(trip["dialogue_row"])
        row = calls[i]
        require(
            row["REC"][:6] == trip["tag"] and row["Whale"] == "1",
            f"W02 tag or role {i}",
        )
        require(
            len(gaps(row)) >= 4 and int(trip["fast"]) == (sum(gaps(row)[:4]) < 500),
            f"W02 tempo {i}",
        )
    for omit in (set(), {2100, 2152}):
        keep = [r for r in trips if int(r["dialogue_row"]) not in omit]
        hits = [
            sum(r[key] == r["away"] for r in keep) for key in ("fast", "descending")
        ]
        print("W02 trips", len(keep), "sound and movement hits", *hits)


def check_roles(calls):
    for i in (3401, 3402, 3403):
        a, b = calls[i], calls[i + 95]
        require(
            a["Whale"] == b["Whale"] == "1" and a["REC"][:6] != b["REC"][:6],
            f"Roles {i}",
        )
        delta = max(abs(x - y) for x, y in zip(gaps(a), gaps(b), strict=True))
        print(
            "Role 1 on both",
            i,
            i + 95,
            "offset ms",
            start(b) - start(a),
            "max gap difference ms",
            delta,
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dialogues", type=Path)
    calls = read_calls(parser.parse_args().dialogues)
    check_pairs(calls)
    check_trips(calls)
    check_roles(calls)
