"""Independent W04 replay; does not import w04_overlap.py.

Run with --s01 and --s19a.  Assertions are the checked expected counts from
the frozen plan, not a second choice of thresholds.
"""
import argparse
import csv
import hashlib
import math
from collections import defaultdict
from fractions import Fraction
from pathlib import Path

HASHES = {
    "s01": "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2",
    "s19a": "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
}
DATES = {
    "sw106a": "2014-04-16", "sw106b": "2014-04-16",
    "sw114a": "2014-04-24", "sw114b": "2014-04-24",
    "sw119a": "2014-04-29", "sw119b": "2014-04-29",
    "sw061b": "2015-03-02", "sw078a": "2015-03-19",
    "sw078b": "2015-03-19", "sw078c": "2015-03-19",
    "sw085a": "2015-03-26", "sw090a": "2015-03-31", "sw090b": "2015-03-31",
}


def read(path, source):
    assert hashlib.sha256(path.read_bytes()).hexdigest() == HASHES[source]
    valid, all_valid, previous, eligible = [], [], defaultdict(list), []
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for number, raw in enumerate(csv.DictReader(stream), 2):
            tag = raw["REC"][:6]
            if tag not in DATES or int(raw["nClicks"]) < 4:
                continue
            n = int(raw["nClicks"])
            try:
                gaps = [float(raw[f"ICI{i}"]) for i in range(1, n)]
                start = float(raw["TsTo"])
            except (KeyError, ValueError, TypeError):
                continue
            if not all(gap > 0 for gap in gaps):
                continue
            times = [start]
            for gap in gaps:
                times.append(times[-1] + gap)
            item = {"row": number, "tag": tag, "date": DATES[tag],
                    "rec": raw["REC"], "role": raw.get("Whale", ""),
                    "n": n, "gaps": gaps, "times": times}
            all_valid.append(item)
            old = previous[DATES[tag], n]
            if any(other["tag"] != tag and len(other["gaps"]) == len(gaps) and
                   all(abs(a - b) < .002 for a, b in zip(gaps, other["gaps"]))
                   for other in old):
                continue
            old.append(item)
            valid.append(item)
            if min(gaps[:2]) >= .220 and .015 <= gaps[2] < .160:
                item["sharp"] = 3 * gaps[2] < (gaps[0] + gaps[1]) / 2
                eligible.append(item)
            else:
                item["sharp"] = None
    return valid, eligible, all_valid


def peers_for(sharp, mild):
    peers = [m for m in mild if all(
        sharp["gaps"][i] / 1.15 <= m["gaps"][i] <= sharp["gaps"][i] * 1.15
        for i in (0, 1))]
    peers.sort(key=lambda m: (sum((math.log(sharp["gaps"][i]) - math.log(m["gaps"][i])) ** 2
                                  for i in (0, 1)), m["row"]))
    return peers[:3]


def disjoint(partners, eligible):
    flagged = set()
    for i, left in enumerate(partners):
        for right in partners[i + 1:]:
            if left["rec"] == right["rec"] and max(
                    left["times"][0], right["times"][0]) < min(
                    left["times"][-1], right["times"][-1]) - 1e-9:
                flagged.update((left["row"], right["row"]))
    survivors = [row for row in eligible if row["row"] not in flagged]
    by_date = defaultdict(list)
    for row in survivors:
        by_date[row["date"]].append(row)
    cases = []
    for rows in by_date.values():
        sharp = [row for row in rows if row["sharp"]]
        mild = [row for row in rows if not row["sharp"]]
        for row in sharp:
            peers = peers_for(row, mild)
            if peers:
                expected = Fraction(sum(peer["n"] >= 7 for peer in peers), len(peers))
                cases.append((row, expected))
    observed = sum(row["n"] >= 7 for row, _ in cases)
    expected = sum((value for _, value in cases), Fraction(0))
    return {
        "sharp": sum(row["sharp"] for row in eligible),
        "mild": sum(not row["sharp"] for row in eligible),
        "overlap_eligible": sum(row["row"] in flagged for row in eligible),
        "disjoint_sharp": sum(row["sharp"] for row in survivors),
        "disjoint_mild": sum(not row["sharp"] for row in survivors),
        "matched": len(cases), "observed": observed,
        "expected": str(expected), "difference": str(Fraction(observed) - expected),
    }


def joined_counts(valid, same_role):
    groups = defaultdict(list)
    for row in valid:
        groups[(row["rec"], row["role"]) if same_role else row["rec"]].append(row)
    answer = {}
    for group in groups.values():
        for target in group:
            chain, times, end = {target["row"]}, set(target["times"]), target["times"][-1]
            while True:
                candidates = []
                for other in group:
                    if other["row"] in chain or other["times"][0] < target["times"][0]:
                        continue
                    if other["times"][0] == target["times"][0] and other["row"] <= target["row"]:
                        continue
                    if other["times"][0] - end < .600 - 1e-9:
                        candidates.append(other)
                if not candidates:
                    break
                other = min(candidates, key=lambda row: (row["times"][0], row["row"]))
                chain.add(other["row"])
                times.update(other["times"])
                end = max(end, other["times"][-1])
            answer[target["row"]] = len(times)
    return answer


def rejoined(valid, eligible, same_role):
    joined = joined_counts(valid, same_role)
    by_date = defaultdict(list)
    for row in eligible:
        by_date[row["date"]].append(row)
    cases, mild = [], []
    for rows in by_date.values():
        sharp = [row for row in rows if row["sharp"]]
        controls = [row for row in rows if not row["sharp"]]
        mild.extend(controls)
        for row in sharp:
            peers = peers_for(row, controls)
            if peers:
                expected = Fraction(sum(joined[peer["row"]] >= 7 for peer in peers), len(peers))
                cases.append((row, expected))
    observed = sum(joined[row["row"]] >= 7 for row, _ in cases)
    expected = sum((value for _, value in cases), Fraction(0))
    changed_sharp = sum((joined[row["row"]] >= 7) != (row["n"] >= 7)
                        for rows in by_date.values() for row in rows if row["sharp"])
    changed_mild = sum((joined[row["row"]] >= 7) != (row["n"] >= 7) for row in mild)
    return len(cases), observed, str(expected), changed_sharp, changed_mild


EXPECTED_DISJOINT = {
    "s01": {"sharp": 63, "mild": 368, "overlap_eligible": 278,
            "disjoint_sharp": 20, "disjoint_mild": 133, "matched": 20,
            "observed": 12, "expected": "17/6", "difference": "55/6"},
    "s19a": {"sharp": 62, "mild": 364, "overlap_eligible": 274,
             "disjoint_sharp": 20, "disjoint_mild": 132, "matched": 20,
             "observed": 12, "expected": "17/6", "difference": "55/6"},
}
EXPECTED_DISJOINT_RETAINED = {
    "s01": {"sharp": 63, "mild": 368, "overlap_eligible": 276,
            "disjoint_sharp": 21, "disjoint_mild": 134, "matched": 21,
            "observed": 12, "expected": "17/6", "difference": "55/6"},
    "s19a": {"sharp": 62, "mild": 364, "overlap_eligible": 271,
             "disjoint_sharp": 21, "disjoint_mild": 134, "matched": 21,
             "observed": 12, "expected": "17/6", "difference": "55/6"},
}
EXPECTED_JOINED = {
    ("s01", True): (62, 29, "23/3", 0, 2),
    ("s01", False): (62, 38, "70/3", 9, 106),
    ("s19a", True): (62, 29, "23/3", 0, 0),
    ("s19a", False): (62, 38, "67/3", 9, 102),
}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--s01", type=Path, required=True)
    parser.add_argument("--s19a", type=Path, required=True)
    args = parser.parse_args()
    for source, path in (("s01", args.s01), ("s19a", args.s19a)):
        valid, eligible, all_valid = read(path, source)
        actual = disjoint(all_valid, eligible)
        assert actual == EXPECTED_DISJOINT[source], (source, actual)
        print(source, "disjoint (all valid partners)", actual)
        retained = disjoint(valid, eligible)
        assert retained == EXPECTED_DISJOINT_RETAINED[source], (source, retained)
        print(source, "disjoint (retained partners)", retained)
        for same_role in (True, False):
            actual = rejoined(valid, eligible, same_role)
            assert actual == EXPECTED_JOINED[source, same_role], (source, same_role, actual)
            print(source, "same-role" if same_role else "any-voice", actual)
    print("Independent W04 disjoint and rejoining checks passed for S01 and S19A.")


if __name__ == "__main__":
    main()
