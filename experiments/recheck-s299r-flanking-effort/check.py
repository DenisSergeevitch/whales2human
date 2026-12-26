"""Independent SQL chronology and pure-Python ridge replay for T-3121."""

import argparse
from collections import Counter, defaultdict
import csv
import hashlib
import json
from math import inf, isfinite, isclose, log, log1p
from pathlib import Path
import sqlite3
from statistics import fmean, stdev
import subprocess
import sys


EXPECTED = "6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d"
SPENT = ("sw16_126a", "sw16_130a", "sw16_131a", "sw16_134a", "sw16_134b", "sw16_135a",
         "sw16_136a", "sw17_180a", "sw17_182a", "sw17_182b", "sw17_184a", "sw17_186a",
         "sw17_186b", "sw17_188a", "sw17_191a")


def finite(text):
    if text.strip() in {"", "NA", "NULL"}:
        return None
    try:
        val = float(text)
    except ValueError:
        return None
    return val if isfinite(val) else None


def create_sequence(db, path):
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(131072), b""):
            digest.update(block)
    if digest.hexdigest() != EXPECTED:
        raise ValueError("Original S299R digest does not match")
    db.execute("""
        CREATE TABLE original(
          tag TEXT, t REAL, duration REAL, exp TEXT, label TEXT,
          d REAL, pitch REAL, speed REAL, effort REAL
        )
    """)
    excluded, missing = set(), Counter()
    expected = set(SPENT)
    used = set()
    numeric = ("depth_first", "pitch_first", "vspeed_mean", "odba_rms")
    with path.open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.reader(handle)
        columns = {name: index for index, name in enumerate(next(reader))}
        for row in reader:
            tag, start, exp, label, duration = (
                row[columns[name]].strip()
                for name in ("ind", "sfromtot", "ExposureType", "label", "duration")
            )
            if tag not in expected:
                continue
            t = finite(start)
            if t is None:
                if exp in {"CAS", "HPS", "MPS"}:
                    raise ValueError("Cannot order exposure")
                missing[tag[:8]] += 1
                if exp == "BP":
                    excluded.add(tag)
                continue
            used.add(tag)
            values = [finite(row[columns[key]]) for key in numeric]
            db.execute("INSERT INTO original VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
                       (tag, t, finite(duration), exp, label, *values))
    if used != expected:
        raise ValueError("Missing spent tag")
    db.create_function("infinity", 0, lambda: inf)
    db.executescript("""
        CREATE TEMP VIEW first_exposure AS
            SELECT tag, MIN(t) AS exposure_start
            FROM original WHERE exp IN ('CAS', 'HPS', 'MPS') GROUP BY tag;

        CREATE TEMP VIEW unique_values AS SELECT DISTINCT * FROM original;

        CREATE TEMP TABLE sequence AS
            SELECT tag, t, duration, exp, label, d, pitch, speed, effort,
                   COUNT(*) AS versions,
                   ROW_NUMBER() OVER (PARTITION BY tag ORDER BY t) AS position
            FROM unique_values GROUP BY tag, t;

        CREATE INDEX position_index ON sequence(tag, position);

        CREATE TEMP TABLE opportunity AS
            SELECT c.tag, c.position AS id, c.t AS target, a.t AS first, b.t AS middle,
                   b.label AS cue, a.effort AS ea, c.effort AS ec, a.d AS ad, c.d AS cd,
                   a.pitch AS ap, c.pitch AS cp, a.speed AS av, a.duration AS la,
                   b.duration AS lb, b.t - (a.t + a.duration) AS g1,
                   c.t - (b.t + b.duration) AS g2,
                   c.t - (a.t + a.duration) AS elapsed,
                   CASE WHEN p.versions = 1 AND p.label = 'RC' AND p.exp = 'BP'
                           AND p.duration > 0 AND p.effort > 0
                           AND p.t + p.duration < COALESCE(x.exposure_start, infinity())
                           AND a.t - (p.t + p.duration) BETWEEN 0 AND 300
                        THEN p.effort END AS ep
            FROM sequence c
            JOIN sequence b ON b.tag = c.tag AND b.position = c.position - 1
            JOIN sequence a ON a.tag = c.tag AND a.position = c.position - 2
            LEFT JOIN sequence p ON p.tag = c.tag AND p.position = c.position - 3
            LEFT JOIN first_exposure x ON x.tag = c.tag
            WHERE a.versions = 1 AND b.versions = 1 AND c.versions = 1
              AND a.label = 'RC' AND b.label IN ('RC', 'BUZZ') AND c.label = 'RC'
              AND a.exp = 'BP' AND b.exp = 'BP' AND c.exp = 'BP'
              AND a.duration > 0 AND b.duration > 0 AND c.duration > 0
              AND MAX(a.t + a.duration, b.t + b.duration, c.t + c.duration)
                   < COALESCE(x.exposure_start, infinity())
              AND b.t - (a.t + a.duration) BETWEEN 0 AND 300
              AND c.t - (b.t + b.duration) BETWEEN 0 AND 300
              AND a.d IS NOT NULL AND c.d IS NOT NULL
              AND a.pitch IS NOT NULL AND c.pitch IS NOT NULL AND a.speed IS NOT NULL
              AND a.effort > 0 AND c.effort > 0;

        CREATE INDEX matching_index ON opportunity(tag, cue, target);
    """)
    return excluded, missing


def matched(db):
    records = {
        (record["tag"], record["id"]): record
        for record in db.execute("SELECT * FROM opportunity")
    }
    edges = db.execute("""
        SELECT b.tag, b.id AS buzz, r.id AS control, b.target AS bt, r.target AS rt,
               ABS(b.target-r.target)/1800 + ABS(b.cd-r.cd)/100 +
               ABS(b.elapsed-r.elapsed)/60 AS distance
        FROM opportunity b
        JOIN opportunity r ON r.tag = b.tag AND r.cue = 'RC'
             AND r.target BETWEEN b.target - 1800 AND b.target + 1800
        WHERE b.cue = 'BUZZ' AND ABS(b.id - r.id) >= 3
          AND ABS(b.target-r.target) <= 1800
          AND ABS(b.cd-r.cd) <= 100 AND ABS(b.elapsed-r.elapsed) <= 60
        ORDER BY b.tag, distance, bt, rt
    """)
    picked, used = defaultdict(list), set()
    identifiers = []
    for edge in edges:
        tag = edge["tag"]
        buzz = tag, edge["buzz"]
        control = tag, edge["control"]
        if buzz in used or control in used:
            continue
        used.update((buzz, control))
        picked[tag[:8]].append((records[buzz], records[control]))
        identifiers.append((tag, edge["bt"], edge["rt"]))
    digest = hashlib.sha256(json.dumps(sorted(identifiers), separators=(",", ":")).encode()).hexdigest()
    return picked, digest


def solve(matrix, rhs):
    table = [list(row) + [target] for row, target in zip(matrix, rhs)]
    for column in range(len(table)):
        largest = max(range(column, len(table)), key=lambda index: abs(table[index][column]))
        table[column], table[largest] = table[largest], table[column]
        divisor = table[column][column]
        table[column] = [value / divisor for value in table[column]]
        for index, row in enumerate(table):
            if index != column:
                weight = row[column]
                table[index] = [entry - weight * pivot for entry, pivot in zip(row, table[column])]
    return [row[-1] for row in table]


def design(event, show_label):
    values = [
        log(event["ea"]), event["ad"], event["ap"], event["cd"], event["cp"], event["av"],
        log(event["la"]), log(event["lb"]), log1p(event["g1"]), log1p(event["g2"]),
    ]
    if show_label:
        values.append(float(event["cue"] == "BUZZ"))
    return values


def model(training, testing, cue):
    observed = [log(row["ec"]) for row in training]
    columns = list(zip(*(design(row, cue) for row in training)))
    offsets = [fmean(column) for column in columns]
    scales = [stdev(column) or 1.0 for column in columns]
    predictors = [
        [(value - offset) / scale for value in column]
        for column, offset, scale in zip(columns, offsets, scales)
    ]
    intercept = fmean(observed)
    centered = [value - intercept for value in observed]
    gram = [
        [sum(x * y for x, y in zip(col, other)) + (i == j)
         for j, other in enumerate(predictors)]
        for i, col in enumerate(predictors)
    ]
    rhs = [sum(x * y for x, y in zip(column, centered)) for column in predictors]
    coefficients = solve(gram, rhs)
    errors = [
        log(row["ec"]) - intercept - sum(
            beta * (value - offset) / scale
            for beta, value, offset, scale in zip(coefficients, design(row, cue), offsets, scales)
        )
        for row in testing
    ]
    return fmean(error ** 2 for error in errors), coefficients[-1] / scales[-1]


def close(expected, observed):
    if not isclose(expected, observed, rel_tol=0, abs_tol=1e-8):
        raise AssertionError(f"Independent replay disagrees: {expected} versus {observed}")


def check_contrast(rows, expected, value):
    if set(rows) != set(expected["days"]):
        raise AssertionError("Contrast coverage differs")
    stats = [fmean(value(buzz, control) for buzz, control in pairs) for pairs in rows.values()]
    for day, actual in zip(rows, stats):
        close(expected["days"][day], actual)
    if stats:
        close(expected["mean"], fmean(stats))


def after(buzz, control):
    return log(buzz["ec"] / buzz["ea"]) - log(control["ec"] / control["ea"])


def before(buzz, control):
    return log(buzz["ea"] / buzz["ep"]) - log(control["ea"] / control["ep"])


def check_losses(rows, expected):
    if len(rows) < 2:
        if expected["days"]:
            raise AssertionError("Insufficient days were scored")
        return 0
    events = {day: [event for pair in pairs for event in pair] for day, pairs in rows.items()}
    if set(events) != set(expected["days"]):
        raise AssertionError("Forecast coverage differs")
    for day, testing in events.items():
        training = [event for other_day, group in events.items() if day != other_day for event in group]
        base, _ = model(training, testing, False)
        cue, coefficient = model(training, testing, True)
        reference = expected["days"][day]
        close(reference["base_mse"], base)
        close(reference["cue_mse"], cue)
        close(reference["cue_coefficient"], coefficient)
        if base:
            close(reference["gain"], (base - cue) / base)
    return len(events)


def check_variant(rows, reference):
    complete = {}
    for day, pairs in rows.items():
        sub = [(buzz, control) for buzz, control in pairs if buzz["ep"] and control["ep"]]
        if sub:
            complete[day] = sub
    if ({day: len(pairs) for day, pairs in rows.items()} != reference["pairs"]
            or {day: len(pairs) for day, pairs in complete.items()} != reference["complete"]):
        raise AssertionError("Pair counts differ")
    check_contrast(rows, reference["d"], after)
    check_contrast(complete, reference["d_complete"], after)
    check_contrast(complete, reference["e"], before)
    check_contrast(complete, reference["d_minus_e"], lambda b, c: after(b, c) - before(b, c))
    return check_losses(rows, reference["forecast"]) + check_losses(complete, reference["complete_forecast"])


def verify(path):
    runner = Path(__file__).with_name("score.py")
    reference = json.loads(subprocess.check_output(
        [sys.executable, "-I", str(runner), str(path)], encoding="utf-8",
    ))
    with sqlite3.connect(":memory:") as db:
        db.row_factory = sqlite3.Row
        excluded, missing = create_sequence(db, path)
        rows, digest = matched(db)
        for day, counts in reference["coverage"].items():
            eligible = dict(db.execute(
                "SELECT cue, COUNT(*) FROM opportunity WHERE SUBSTR(tag,1,8) = ? GROUP BY cue", (day,),
            ))
            if (eligible.get("BUZZ", 0) != counts.get("eligible_buzz", 0)
                    or eligible.get("RC", 0) != counts.get("eligible_rc", 0)
                    or missing[day] != counts.get("unplaceable", 0)):
                raise AssertionError(f"Eligibility counts differ for {day}")
    if digest != reference["pair_ids_sha256"]:
        raise AssertionError("Independent match identities differ")
    dominant = sorted(rows, key=lambda day: (-len(rows[day]), day))[0] if rows else None
    if dominant != reference["dominant_day"]:
        raise AssertionError("Largest day differs")
    without = {day: pairs for day, pairs in rows.items() if day != dominant}
    folds = check_variant(rows, reference["primary"])
    folds += check_variant(without, reference["leave_dominant_out"])
    if excluded:
        valid = {}
        for day, pairs in rows.items():
            group = [(buzz, control) for buzz, control in pairs if buzz["tag"] not in excluded]
            if group:
                valid[day] = group
        folds += check_variant(valid, reference["placeable"])
    elif reference["placeable"] != "same":
        raise AssertionError("Unplaceable-row guard differs")
    print(f"PASS: {sum(map(len, rows.values()))} identical pairs, {len(rows)} dates, "
          f"{folds} held-day comparisons and matched contrasts within 1e-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    verify(parser.parse_args().input)
