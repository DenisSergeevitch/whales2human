"""Audit the public Norway heading table against table-audit-plan.md."""
from collections import Counter, defaultdict
import csv
from datetime import datetime, timezone
import gzip
from hashlib import sha256
import math
from pathlib import Path
import sys

EXPECTED_DIGESTS = {
    "40861bc52ad8806c68e23821bbb3bee837b227b464123b85f6d0d28b3433759b",
    # Corrected table: four rounded 360.0 headings are represented as 0.0.
    "b6a4970ca46733c0087e1670bfc612cfcf4bad63bc28f5c19997c99e070494a5",
}
EXPECTED_HEADER = ["tag", "start_utc", "heading_deg", "pitch_deg",
                   "least_depth_m", "sonar", "session", "usable"]


def fail_if(condition, label, failures):
    if condition:
        failures.append(label)


def main(path):
    digest = sha256(path.read_bytes()).hexdigest()
    if digest not in EXPECTED_DIGESTS:
        raise SystemExit(f"unexpected SHA-256 {digest}")

    with gzip.open(path, "rt", newline="") as stream:
        reader = csv.DictReader(stream)
        header = reader.fieldnames
        rows = list(reader)

    failures = []
    fail_if(header != EXPECTED_HEADER, "header", failures)
    tags = {row["tag"] for row in rows}
    fail_if(len(rows) != 37301, "row count", failures)
    fail_if(len(tags) != 42, "tag count", failures)

    raw_rows = Counter(tuple(row.get(k, "") for k in EXPECTED_HEADER) for row in rows)
    exact_row_duplicates = sum(n - 1 for n in raw_rows.values() if n > 1)
    raw_keys = Counter((row["tag"], row["start_utc"]) for row in rows)
    duplicate_raw_keys = sum(n - 1 for n in raw_keys.values() if n > 1)

    parsed = defaultdict(list)
    bad_time = 0
    bad_number = 0
    bad_range = 0
    unexpected_blank_depth = 0
    blank_depth = Counter()
    blank_categories = 0
    categories = {key: Counter(row[key] for row in rows)
                  for key in ("usable", "sonar", "session")}
    usable_by_tag = defaultdict(set)
    rounded_keys = Counter()
    rounded_sources = defaultdict(set)

    for row in rows:
        tag = row["tag"]
        try:
            dt = datetime.fromisoformat(row["start_utc"]).replace(tzinfo=timezone.utc)
            stamp = dt.timestamp()
            parsed[tag].append(stamp)
            minute = round(stamp / 60)
            rounded_keys[(tag, minute)] += 1
            rounded_sources[(tag, minute)].add(row["start_utc"])
        except ValueError:
            bad_time += 1

        for field, low, high, include_high in (
                ("heading_deg", 0, 360, False), ("pitch_deg", -90, 90, True)):
            try:
                value = float(row[field])
            except ValueError:
                bad_number += 1
                continue
            if not math.isfinite(value) or value < low or (value > high if include_high else value >= high):
                bad_range += 1

        if not row["least_depth_m"]:
            blank_depth[tag] += 1
            unexpected_blank_depth += tag != "sw19_255d"
        else:
            try:
                value = float(row["least_depth_m"])
                if not math.isfinite(value):
                    bad_range += 1
            except ValueError:
                bad_number += 1

        blank_categories += sum(not row[field] for field in ("usable", "sonar", "session"))
        usable_by_tag[tag].add(row["usable"])

    nonpositive = 0
    nonminute = 0
    gaps = Counter()
    out_of_order_tags = set()
    for tag, stamps in parsed.items():
        for delta in (b - a for a, b in zip(stamps, stamps[1:])):
            if delta <= 0:
                nonpositive += 1
                out_of_order_tags.add(tag)
            if delta % 60 != 0:
                nonminute += 1
            if delta > 60:
                gaps[tag] += 1

    duplicate_rounded_keys = sum(n - 1 for n in rounded_keys.values() if n > 1)
    rounding_collisions = sum(1 for key, sources in rounded_sources.items()
                              if len(sources) > 1 and rounded_keys[key] > 1)
    mixed_usable = {tag: sorted(values) for tag, values in usable_by_tag.items()
                    if len(values) != 1}
    usable_raw_duplicates = sum(n - 1 for (tag, _), n in raw_keys.items()
                                if n > 1 and usable_by_tag[tag] != {"no"})
    usable_rounded_duplicates = sum(n - 1 for (tag, _), n in rounded_keys.items()
                                    if n > 1 and usable_by_tag[tag] != {"no"})

    fail_if(exact_row_duplicates, "exact duplicate rows", failures)
    fail_if(usable_raw_duplicates, "duplicate usable raw keys", failures)
    fail_if(usable_rounded_duplicates, "duplicate usable rounded keys", failures)
    fail_if(bad_time, "unparsable timestamps", failures)
    fail_if(nonpositive, "nonincreasing timestamps", failures)
    fail_if(nonminute, "interval not an integer minute", failures)
    fail_if(bad_number or bad_range, "invalid numeric value", failures)
    fail_if(unexpected_blank_depth, "unexpected blank depth", failures)
    fail_if(blank_categories, "blank categorical value", failures)
    fail_if(mixed_usable, "usable changes within tag", failures)
    fail_if(set(categories["usable"]) - {"yes", "care", "no"}, "undocumented usable value", failures)
    fail_if(set(categories["sonar"]) - {"yes", "no"}, "undocumented sonar value", failures)

    print("SHA-256", digest)
    print("header", ",".join(header or []))
    print("rows", len(rows), "tags", len(tags))
    print("exact duplicate rows", exact_row_duplicates)
    print("duplicate raw keys", duplicate_raw_keys, "usable", usable_raw_duplicates)
    print("duplicate rounded keys", duplicate_rounded_keys, "usable", usable_rounded_duplicates,
          "rounding collisions", rounding_collisions)
    print("bad timestamps", bad_time, "nonpositive intervals", nonpositive,
          "non-minute intervals", nonminute)
    print("tags with reported gaps", len(gaps), "gap count", sum(gaps.values()),
          "largest per tag", max(gaps.values(), default=0))
    print("invalid numbers", bad_number, "out of range/nonfinite", bad_range)
    print("blank depth by tag", dict(sorted(blank_depth.items())),
          "unexpected", unexpected_blank_depth)
    for field in ("usable", "sonar", "session"):
        print(field, dict(sorted(categories[field].items())))
    print("blank categorical values", blank_categories, "mixed usable tags", mixed_usable)
    print("VERDICT", "FAIL: " + "; ".join(failures) if failures else "PASS")
    return bool(failures)


if __name__ == "__main__":
    raise SystemExit(main(Path(sys.argv[1])))
