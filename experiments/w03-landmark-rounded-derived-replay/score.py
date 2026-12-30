"""Replay the fixed 250 ms rule on two rounded representations of W03."""

import csv
from decimal import Decimal, ROUND_FLOOR
import hashlib
import io
import subprocess

SOURCE = "17a427defdd6b1d084c02b253203027dbef7eb91:experiments/paired-starts.csv"
DIGEST = "72b11eed24a749b91aa6f5bf2cf1fbfd6a1a18118c57215a18b3b3ea4113f6a4"
DEADLINE = Decimal(250)


def read_rows():
    data = subprocess.check_output(["git", "show", SOURCE])
    if hashlib.sha256(data).hexdigest() != DIGEST:
        raise ValueError("Published W03 input does not match the plan")
    return list(csv.DictReader(io.StringIO(data.decode("utf-8"))))


def rounded(value, width):
    ticks = (value / width + Decimal("0.5")).to_integral_value(rounding=ROUND_FLOOR)
    center = width * ticks
    return center, center - width / 2, center + width / 2


def replay(b1, margin, width, encoding):
    b, lo_b, hi_b = rounded(b1, width)
    a2 = b1 - margin
    if encoding == "events":
        a, lo_a, hi_a = rounded(a2, width)
        possible = lo_b <= DEADLINE and hi_a > DEADLINE
        guaranteed = hi_b <= DEADLINE and lo_a > DEADLINE
    else:
        m, lo_m, hi_m = rounded(margin, width)
        a = b - m
        possible = lo_b <= DEADLINE and min(hi_b, DEADLINE) - lo_m > DEADLINE
        guaranteed = hi_b <= DEADLINE and lo_b - hi_m >= DEADLINE
    interval = True if guaranteed else None if possible else False
    return b <= DEADLINE < a, a > DEADLINE, interval


def decisions(rows):
    results = {}
    if len(rows) != 19:
        raise ValueError("Expected 19 published opportunities")
    for row in rows:
        key = (row["date"], row["recording"], row["earlier"], row["later"])
        b1 = Decimal(row["lag_ms"])
        margin = Decimal(row["margin_ms"])
        target = row["both_split"] == "1"
        a_only = b1 - margin > DEADLINE
        if (b1 <= DEADLINE and a_only) != target:
            raise ValueError(f"Exact replay fails at {key}")
        variants = {
            (width, encoding): replay(b1, margin, Decimal(width), encoding)
            for width in (10, 50, 100)
            for encoding in ("events", "lag/margin")
        }
        if any(state is not None and state != target for _, _, state in variants.values()):
            raise ValueError(f"A rounding cell excludes the original decision at {key}")
        results[key] = target, a_only, variants
    if len(results) != 19:
        raise ValueError("Duplicate pair locator")
    return results


def counts(panel, condition):
    return sum(condition(value) for value in panel)


def summarize(results):
    panel = list(results.values())
    print("width encoding definite abstained joint_errors A_only_errors")
    print(f"exact native 19 0 0 {counts(panel, lambda row: row[0] != row[1])}")
    print(f"always-negative errors={counts(panel, lambda row: row[0])}/19")
    for width in (10, 50, 100):
        for encoding in ("events", "lag/margin"):
            variant = (width, encoding)
            definite = counts(panel, lambda row: row[2][variant][2] is not None)
            joint_errors = counts(panel, lambda row: row[0] != row[2][variant][0])
            a_errors = counts(panel, lambda row: row[0] != row[2][variant][1])
            print(width, encoding, definite, 19 - definite, joint_errors, a_errors)
    for date in sorted({key[0] for key in results}):
        same = [value for key, value in results.items() if key[0] == date]
        other = [value for key, value in results.items() if key[0] != date]
        print(f"50 ms {date} n={len(same)}", end="")
        for encoding in ("events", "lag/margin"):
            is_definite = lambda row: row[2][(50, encoding)][2] is not None
            print(f" {encoding}={counts(same, is_definite)} omit={counts(other, is_definite)}", end="")
        print()
    for key, (target, exact_a_only, variants) in results.items():
        for (width, encoding), (joint, a_only, interval) in variants.items():
            if interval is None or joint != target or a_only != exact_a_only:
                print(width, encoding, *key, f"joint_error={joint != target}",
                      f"A_only_changed={a_only != exact_a_only}", f"abstain={interval is None}")


if __name__ == "__main__":
    summarize(decisions(read_rows()))
