"""Coverage audit for T-2916. Reads pinned published tables, never audio."""

import argparse
import collections
import csv
import hashlib
import io
import json
import math
import re
import statistics
import subprocess
from pathlib import Path

REV = "46e965c3d5ab1b60ec055b1d3923d238d8c95ae9"
INPUTS = {
    "after-a-call/listeners.csv": "8afddbdfb2eef8f40ba88d7572dd0d8e92b2422f71ad2b539fb05df1ecd5067d",
    "after-a-call/looks.csv": "68866c6853e9b85477cc7efdb8eccceb203e593d2c7e9deb4146ab2e86badd10",
    "gulf-fast-start/calls.csv": "d121f06b5e96898b7c2b0bf4d6a972b4ccc4081c4c5b67104ee80acbbd6423cc",
    "gulf-fast-start/whole.csv": "b797f539ea87dc8b4f2ce6598db12aec17bf266bccd75934417667aa15ae7850",
}
BAD_S9_ONSET = 1585785600  # 2020-04-02 00:00:00 UTC


def load(folder):
    tables = {}
    for path, digest in INPUTS.items():
        name = Path(path).name
        data = (
            (folder / name).read_bytes() if folder
            else subprocess.check_output(["git", "show", f"{REV}:experiments/{path}"])
        )
        if hashlib.sha256(data).hexdigest() != digest:
            raise ValueError(f"SHA-256 mismatch: {name}")
        tables[name] = list(csv.DictReader(io.StringIO(data.decode("utf-8-sig"))))
    return tables


def joins(row, call):
    return (
        call is not None
        and row["deployment"] == call["deployment"]
        and row["kind"] == call["kind"]
        and abs(float(row["moment"]) - float(call["clock"])) <= .0011
    )


def bad_s9(deployment, clock):
    return bool(re.search(r"(?:^|_)s9(?:_|$)", deployment, re.I)) and clock >= BAD_S9_ONSET


def group_sizes(calls):
    return {
        "calls": len(calls),
        "encounters": len({r[0] for r in calls}),
        "deployments": len({r[1] for r in calls}),
        "dates": len({int(r[2] // 86400) for r in calls}),
        "weeks": len({int(r[2] // 604800) for r in calls}),
    }


def classify(start, cue):
    if start + 5 <= cue - .001:
        return "early"
    if start > cue + .001:
        return "after"
    return "overlap_or_uncertain"


def audit(tables):
    call_lookup = {}
    for row in tables["calls.csv"] + tables["whole.csv"]:
        key = f'{row["file"]}@{float(row["start"]):.4f}'
        if key in call_lookup:
            raise ValueError(f"Duplicate call key: {key}")
        call_lookup[key] = row
    eye_not = {r["call"] for r in tables["looks.csv"] if r["eye"] == "not"}

    anchors = collections.defaultdict(list)
    raw = collections.defaultdict(list)
    for row in tables["listeners.csv"]:
        if row["training"] != "0" or row["what"] not in {"bout", "hole"}:
            continue
        key = row["call"]
        call = call_lookup.get(key)
        moment = float(row["moment"])
        if bad_s9(row["deployment"], moment):
            continue
        linked = joins(row, call)
        if row["what"] == "bout" or linked:
            anchors[row["encounter"]].append((moment, key, row["deployment"], row["quiet"], linked))
        if row["what"] == "bout":
            raw[key].append(row)

    origin = {}
    for encounter, entries in anchors.items():
        first = min(e[0] for e in entries)
        earliest = {e[1] for e in entries if e[0] == first}
        sentinel_keys = {e[1] for e in entries if e[3] == "100000.0"}
        if (len(earliest) == 1 and earliest == sentinel_keys
                and all(e[4] for e in entries if e[0] <= first)
                and len({e[2] for e in entries}) == 1):
            origin[encounter] = float(call_lookup[next(iter(earliest))]["clock"]) - 3600

    eligible = {}
    counts = collections.Counter()
    for key, rows in raw.items():
        call = call_lookup.get(key)
        for row in rows:
            if key in eye_not:
                counts["eye_not"] += 1
                continue
            if not row["delay"]:
                counts["no_line"] += 1
                continue
            counts["before_own_screen"] += 1
            if row["own_ms"]:
                counts["own_line"] += 1
                continue
            if call is None:
                counts["missing_join"] += 1
                continue
            if not joins(row, call):
                counts["metadata_mismatch"] += 1
                continue
            try:
                delay, age, strength, last, before, way, quiet = (
                    float(row[name])
                    for name in ("delay", "age", "strength", "last", "before", "way", "quiet")
                )
                gap = float(call["gaps"].split()[0])
                if not all(map(math.isfinite, (delay, age, strength, last, before, way, quiet, gap))):
                    raise ValueError("Nonfinite required field")
                if min(age, quiet, gap) <= 0:
                    raise ValueError("Nonpositive age, quiet or gap")
            except (ValueError, IndexError):
                counts["invalid"] += 1
                continue
            info = (row["encounter"], row["deployment"], float(call["clock"]), gap / 1000)
            entry, caller_flags = eligible.setdefault(key, (info, []))
            if entry != info:
                raise ValueError(f"Inconsistent retained rows: {key}")
            caller_flags.append(bool(row["caller"]))

    start_bands = collections.Counter()
    end_bands = collections.Counter()
    start_lines = collections.Counter()
    end_lines = collections.Counter()
    offsets = []
    miss_rows = []
    by_encounter = collections.defaultdict(collections.Counter)
    for key, ((encounter, deployment, s, gap), caller_flags) in eligible.items():
        cue = s + gap
        if encounter in origin:
            anchor = origin[encounter]
            start = anchor + 5 * int((s - anchor) / 5)
            offsets.append(round(1000 * (start - cue), 3))
            first, last = classify(start, cue), classify(start + 115, cue)
        else:
            # Onset-bin start is in (s-5, s] for every possible grid phase.
            first_best, first_worst = classify(s, cue), classify(s - 5, cue)
            last_best, last_worst = classify(s + 115, cue), classify(s + 110, cue)
            first = first_best if first_best == first_worst else "overlap_or_uncertain"
            last = last_best if last_best == last_worst else "overlap_or_uncertain"

        start_bands[first] += 1
        end_bands[last] += 1
        start_lines[first] += len(caller_flags)
        end_lines[last] += len(caller_flags)
        by_encounter[encounter].update({"calls": 1, "lines": len(caller_flags), first: 1})
        strict = first == last == "after"
        counts["strict_calls"] += strict
        counts["strict_lines"] += strict * len(caller_flags)
        counts["caller_field_calls"] += any(caller_flags)
        counts["caller_field_lines"] += sum(caller_flags)
        if not strict:
            miss_rows.append(dict(call=key, encounter=encounter, first=first, last=last))

    largest = min(by_encounter, key=lambda group: (-by_encounter[group]["calls"], int(group)))
    tied_largest = by_encounter[largest]
    report = {
        "raw_calls": len(raw),
        "raw_lines": sum(map(len, raw.values())),
        "eligible": group_sizes([entry for entry, _ in eligible.values()]),
        "eligible_lines": sum(len(flags) for _, flags in eligible.values()),
        "counts": dict(counts),
        "known_anchor_calls": len(offsets),
        "unknown_anchor_calls": len(eligible) - len(offsets),
        "start_minus_cue_ms_min_median_max": [min(offsets), statistics.median(offsets), max(offsets)],
        "first_bin_calls": dict(start_bands),
        "last_bin_calls": dict(end_bands),
        "first_bin_lines": dict(start_lines),
        "last_bin_lines": dict(end_lines),
        "directly_reconstructable_postcue_calls": 0,
        "certified_bycue_recipient_calls": 0,
        "largest_encounter_omission": {
            "removed_calls": tied_largest["calls"],
            "removed_lines": tied_largest["lines"],
            "remaining_calls": len(eligible) - tied_largest["calls"],
            "remaining_first_bin": {
                band: count - tied_largest[band] for band, count in start_bands.items()
            },
        },
    }
    return report, by_encounter, miss_rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input_dir", nargs="?", type=Path)
    parser.add_argument("--private-details", type=Path, help="optional case list outside public tree")
    args = parser.parse_args()
    report, encounters, misses = audit(load(args.input_dir))
    if args.private_details:
        args.private_details.write_text(
            json.dumps({"encounters": encounters, "misses": misses}, indent=2) + "\n",
            encoding="utf-8",
        )
    print(json.dumps(report, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
