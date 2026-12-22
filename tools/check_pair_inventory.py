"""T01. Validate anonymized feasibility flags only. No measurements or outcome fields."""

import argparse
import csv
import re
from collections import Counter

FIELDS = [
    "group",
    "fresh",
    "split_checked",
    "source_verified",
    "clock_bounded",
    "both_tempos",
    "motion_a",
    "motion_b",
    "prior_coverage",
    "followup_coverage",
]


def classify(row):
    if set(row) != set(FIELDS) or not re.fullmatch(
        r"[a-zA-Z0-9_-]+", row["group"] or ""
    ):
        raise ValueError("Check header and anonymous group key")
    flags = [k for k in FIELDS[1:] if row[k] not in {"yes", "no", "unknown"}]
    if flags:
        raise ValueError(f"Bad flags {flags}")
    missing = [k for k in FIELDS[1:] if row[k] != "yes"]
    return missing or ["candidate"]


def summarize(rows):
    groups = set()
    counts = Counter()
    for row in rows:
        failures = classify(row)
        if row["group"] in groups:
            raise ValueError("One row per independent group")
        groups.add(row["group"])
        counts.update(failures)
    if not groups:
        raise ValueError("Empty inventory")
    print(
        "groups",
        len(groups),
        "candidates",
        counts["candidate"],
        "overlapping reasons",
        dict(counts),
    )


def self_test():
    sample = dict.fromkeys(FIELDS, "yes")
    sample["group"] = "one"
    if classify(sample) != ["candidate"]:
        raise AssertionError("Eligible group")
    for field in FIELDS[1:]:
        for flag in ("no", "unknown"):
            if classify(sample | {field: flag}) != [field]:
                raise AssertionError(field)
    for invalid in ([sample, sample], [sample | {"outcome": "yes"}], []):
        try:
            summarize(invalid)
        except ValueError:
            continue
        raise AssertionError("Invalid input accepted")
    print("Blinded inventory examples passed")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--self-test", action="store_true")
    p.add_argument("inventory", nargs="?")
    args = p.parse_args()
    if args.self_test:
        self_test()
    if args.inventory:
        with open(args.inventory, newline="") as stream:
            reader = csv.DictReader(stream, strict=True)
            if reader.fieldnames != FIELDS:
                p.error("Expected " + ",".join(FIELDS))
            summarize(reader)
    elif not args.self_test:
        p.error("Supply a local CSV or --self-test")
