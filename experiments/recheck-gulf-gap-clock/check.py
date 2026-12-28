"""Independent SQL eligibility and decimal-millisecond timing recount."""

import csv
import hashlib
import io
import json
import math
import sqlite3
import statistics
import subprocess
import sys
from collections import Counter
from decimal import Decimal
from pathlib import Path

RELEASE = "46e965c3d5ab1b60ec055b1d3923d238d8c95ae9"
DIGESTS = (
    ("after-a-call", "listeners.csv", "8afddbdfb2eef8f40ba88d7572dd0d8e92b2422f71ad2b539fb05df1ecd5067d"),
    ("after-a-call", "looks.csv", "68866c6853e9b85477cc7efdb8eccceb203e593d2c7e9deb4146ab2e86badd10"),
    ("gulf-fast-start", "calls.csv", "d121f06b5e96898b7c2b0bf4d6a972b4ccc4081c4c5b67104ee80acbbd6423cc"),
    ("gulf-fast-start", "whole.csv", "b797f539ea87dc8b4f2ce6598db12aec17bf266bccd75934417667aa15ae7850"),
)


def read(folder):
    tables = {}
    for directory, name, digest in DIGESTS:
        data = (
            (Path(folder) / name).read_bytes() if folder else
            subprocess.run(["git", "show", f"{RELEASE}:experiments/{directory}/{name}"],
                           capture_output=True, check=True).stdout
        )
        if hashlib.sha256(data).hexdigest() != digest:
            raise ValueError(f"Wrong input digest for {name}")
        table = csv.reader(io.StringIO(data.decode("utf-8-sig")))
        tables[name] = next(table), list(table)
    return tables


def finite_values(*values):
    try:
        numbers = [float(x) for x in values]
        return all(map(math.isfinite, numbers)) and min(numbers[-3:]) > 0
    except (TypeError, ValueError):
        return False


def install(connection, name, fieldnames, rows):
    columns = ", ".join(f'"{field}" TEXT' for field in fieldnames)
    connection.execute(f"CREATE TABLE {name} ({columns})")
    parameters = ", ".join("?" for _ in fieldnames)
    connection.executemany(f"INSERT INTO {name} VALUES ({parameters})", rows)


def milliseconds(value):
    return None if value is None else int(Decimal(value) * 1000)


def bin_class(begin, cue):
    if cue - begin >= 5001:
        return "early"
    if cue - begin < -1:
        return "after"
    return "overlap_or_uncertain"


def recount(tables):
    db = sqlite3.connect(":memory:")
    db.row_factory = sqlite3.Row
    db.create_function("join_key", 2, lambda f, s: f"{f}@{float(s):.4f}", deterministic=True)
    db.create_function("first_gap", 1, lambda g: g.split()[0] if g and g.split() else None)
    db.create_function("valid_numbers", -1, finite_values)
    db.create_function("ms", 1, milliseconds)
    install(db, "l", *tables["listeners.csv"])
    install(db, "votes", *tables["looks.csv"])
    cols, old = tables["calls.csv"]
    new_cols, new = tables["whole.csv"]
    if cols != new_cols:
        raise ValueError("Call table schema disagreement")
    install(db, "c", cols, old + new)
    db.execute("CREATE UNIQUE INDEX call_key ON c (join_key(file, start))")
    db.executescript("""
        CREATE TEMP TABLE cases AS
        SELECT l.*, c.clock, first_gap(c.gaps) AS gap,
               c.clock IS NOT NULL AND c.deployment=l.deployment AND c.kind=l.kind
                 AND ABS(ms(c.clock)-ms(l.moment))<=1 AS linked,
               EXISTS(SELECT 1 FROM votes WHERE call=l.call AND eye='not') AS bad_look
        FROM l LEFT JOIN c ON l.call=join_key(c.file, c.start)
        WHERE l.training='0' AND l.what IN ('bout', 'hole')
          AND NOT (instr('_' || lower(l.deployment) || '_', '_s9_') > 0
                   AND ms(l.moment)>=1585785600000);

        CREATE TEMP TABLE decisions AS
        SELECT *,
          CASE
            WHEN bad_look THEN 'eye_not'
            WHEN delay='' THEN 'no_line'
            WHEN own_ms<>'' THEN 'own_line'
            WHEN clock IS NULL THEN 'missing_join'
            WHEN NOT linked THEN 'metadata_mismatch'
            WHEN NOT valid_numbers(delay,strength,last,before,way,age,quiet,gap) THEN 'invalid'
            ELSE 'keep'
          END AS decision
        FROM cases WHERE what='bout';
    """)
    raw = db.execute("SELECT COUNT(DISTINCT call), COUNT(*) FROM decisions").fetchone()
    exclusions = dict(db.execute(
        "SELECT decision, COUNT(*) FROM decisions WHERE decision<>'keep' GROUP BY decision"
    ).fetchall())
    pre_own = db.execute("SELECT COUNT(*) FROM decisions WHERE NOT bad_look AND delay<>''").fetchone()[0]
    anchors = dict(db.execute("""
        WITH options AS (SELECT * FROM cases WHERE what='bout' OR linked),
             start AS (
               SELECT encounter,MIN(ms(moment)) AS t
               FROM options GROUP BY encounter HAVING COUNT(DISTINCT deployment)=1
             )
        SELECT o.encounter, MIN(ms(o.clock))-3600000
        FROM options o JOIN start s USING(encounter)
        GROUP BY o.encounter
        HAVING COUNT(DISTINCT CASE WHEN ms(o.moment)=s.t THEN o.call END)=1
          AND COUNT(DISTINCT CASE WHEN o.quiet='100000.0' THEN o.call END)=1
          AND MIN(CASE WHEN ms(o.moment)=s.t THEN o.linked AND o.quiet='100000.0' ELSE 1 END)=1
    """).fetchall())
    # SQLite MIN(clock) above uses the first joined onset: any earlier unlinked raw
    # row has already made its encounter's anchor ineligible.
    rows = db.execute("""
        SELECT encounter, deployment, clock, gap, COUNT(*) AS lines,
               COUNT(CASE WHEN caller<>'' THEN 1 END) AS echo_lines
        FROM decisions WHERE decision='keep'
        GROUP BY encounter, deployment, clock, gap, call
        ORDER BY encounter, clock
    """).fetchall()

    first, last, first_lines, last_lines = Counter(), Counter(), Counter(), Counter()
    encounter_counts = {}
    offsets = []
    totals = Counter(exclusions)
    totals["before_own_screen"] = pre_own
    for encounter, deployment, clock, gap, lines, echo_lines in rows:
        tick = milliseconds(clock)
        cue = tick + Decimal(gap)
        if encounter in anchors:
            grid = (tick - anchors[encounter]) // 5000 * 5000 + anchors[encounter]
            onset = bin_class(grid, cue)
            end = bin_class(grid + 115000, cue)
            offsets.append(round(float(grid - cue), 3))
        else:
            first_phases = {bin_class(tick, cue), bin_class(tick - 5000, cue)}
            last_phases = {bin_class(tick + 115000, cue), bin_class(tick + 110000, cue)}
            onset = first_phases.pop() if len(first_phases) == 1 else "overlap_or_uncertain"
            end = last_phases.pop() if len(last_phases) == 1 else "overlap_or_uncertain"
        first[onset] += 1
        last[end] += 1
        first_lines[onset] += lines
        last_lines[end] += lines
        totals["caller_field_calls"] += bool(echo_lines)
        totals["caller_field_lines"] += echo_lines
        totals["strict_calls"] += onset == end == "after"
        totals["strict_lines"] += lines * (onset == end == "after")
        e = encounter_counts.setdefault(encounter, Counter())
        e.update({"calls": 1, "lines": lines, onset: 1})

    largest = min(encounter_counts, key=lambda e: (-encounter_counts[e]["calls"], int(e)))
    dropped = encounter_counts[largest]
    return {
        "raw_calls": raw[0],
        "raw_lines": raw[1],
        "eligible": {
            "calls": len(rows),
            "encounters": len(encounter_counts),
            "deployments": len({r["deployment"] for r in rows}),
            "dates": len({milliseconds(r["clock"]) // 86400000 for r in rows}),
            "weeks": len({milliseconds(r["clock"]) // 604800000 for r in rows}),
        },
        "eligible_lines": sum(r["lines"] for r in rows),
        "counts": dict(totals),
        "known_anchor_calls": len(offsets),
        "unknown_anchor_calls": len(rows) - len(offsets),
        "start_minus_cue_ms_min_median_max": [min(offsets), statistics.median(offsets), max(offsets)],
        "first_bin_calls": dict(first),
        "last_bin_calls": dict(last),
        "first_bin_lines": dict(first_lines),
        "last_bin_lines": dict(last_lines),
        "directly_reconstructable_postcue_calls": 0,
        "certified_bycue_recipient_calls": 0,
        "largest_encounter_omission": {
            "removed_calls": dropped["calls"],
            "removed_lines": dropped["lines"],
            "remaining_calls": len(rows) - dropped["calls"],
            "remaining_first_bin": dict({band: count - dropped[band] for band, count in first.items()}),
        },
    }


if __name__ == "__main__":
    if len(sys.argv) > 2:
        raise SystemExit("usage: check.py [INPUT_DIR]")
    print(json.dumps(recount(read(sys.argv[1] if len(sys.argv) == 2 else None)), indent=2, sort_keys=True))
