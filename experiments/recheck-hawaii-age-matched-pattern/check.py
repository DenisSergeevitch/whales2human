"""Recount in SQLite with exact rational interpolation from the source tables."""

import bisect
import csv
from fractions import Fraction as F
import hashlib
import itertools
import sqlite3
import subprocess
import sys


def get_rows(revision, filename, digest):
    contents = subprocess.run(["git", "show", f"{revision}:experiments/{filename}"],
                              check=True, capture_output=True).stdout
    if hashlib.sha256(contents).hexdigest() != digest:
        raise ValueError(f"Wrong input digest: {filename}")
    return list(csv.DictReader(contents.decode("ascii").splitlines()))


def resample(gaps_text, count):
    gaps = [F(gap) for gap in gaps_text.split()]
    if not gaps or len(gaps) + 1 != count or min(gaps) <= 0:
        raise ValueError("invalid gaps")
    time_knots = [F(0), *itertools.accumulate(gaps)]
    click_knots = [F(i, count - 1) for i in range(count)]
    output = []
    for j in range(1, 32):
        x = F(j, 32)
        i = bisect.bisect_right(click_knots, x)
        weight = (x - click_knots[i - 1]) / (click_knots[i] - click_knots[i - 1])
        output.append(((1 - weight) * time_knots[i - 1] + weight * time_knots[i])
                      / time_knots[-1])
    return output


def reference_ids(connection):
    sql = """
        WITH candidates AS (
          SELECT q.id qi, n.id ni, f.id fi,
                 ROW_NUMBER() OVER (
                   PARTITION BY q.id
                   ORDER BY ABS(n.started-f.started), n.started+f.started DESC, n.id, f.id
                 ) rank
          FROM detected q
          JOIN detected n ON n.site=q.site AND n.finished<q.started
            AND n.started>=q.started-600000 AND ABS(n.delay-q.delay)<=300
          JOIN detected f ON f.site=q.site AND f.finished<q.started
            AND f.started>=q.started-600000 AND ABS(f.delay-q.delay)>=1000
            AND ABS(n.started-f.started)<=50000
        )
        SELECT qi, ni, fi FROM candidates WHERE rank=1 ORDER BY qi
    """
    return list(connection.execute(sql))


def tally(label, rows):
    grouped = {}
    for row in rows:
        grouped.setdefault(row[3], []).append(row[-3:])
    if not rows:
        print(label, "empty")
        return ()
    print(label, "n", len(rows), "pairs", len({(row[1], row[2]) for row in rows}),
          "fields", len(grouped), "credits",
          tuple(str(F(sum(row[-3 + k] for row in rows), 2)) for k in range(3)))
    rates = tuple(sum(F(sum(votes[k] for votes in cases), 2 * len(cases))
                      for cases in grouped.values()) / len(grouped) for k in range(3))
    print(label, "equal field", *map(str, rates), "pulse minus recency", rates[0] - rates[2])
    return rates


def main(revision):
    catalogue = get_rows(revision, "hawaii-codas.csv",
                         "04df1e8bec4fb3bce690b22d05907c230fab2968a7a2e4c9f48d2c12a0f99ba0")
    encounter_table = get_rows(revision, "hawaii-codas-encounters.csv",
                               "5967a39e721ffb9d7ab20a0d706ecfa26fd75d4eb28d6e7bb45540c433f7ea66")
    pulses = get_rows(revision, "who-clicks/codas-voices.csv",
                      "879389406673e17bd6e079bd2721025f433a3f36cd6bd66ad8345a7f4e9d59dc")
    fields = {row["encounter"]: row["field_encounter"] for row in encounter_table}
    measured = {}
    dropped_score = dropped_flags = dropped_pulse = 0
    for pulse in pulses:
        idx = int(pulse["row"])
        entry = catalogue[idx]
        if F(entry["likely"]) < F(1, 2):
            dropped_score += 1
            continue
        if {"double", "endfire", "echo"}.intersection(entry["flags"].split()):
            dropped_flags += 1
            continue
        halves = [round(1000 * F(pulse[key])) for key in ("front_ms", "rear_ms")]
        if F(pulse["quality"]) < F(6, 5) or abs(halves[0] - halves[1]) > 100:
            dropped_pulse += 1
            continue
        measured[idx] = (entry["encounter"], round(10000 * F(entry["start"])),
                         round(10000 * F(entry["end"])), round(1000 * F(entry["delay_ms"])),
                         round(1000 * F(pulse["spacing_ms"])))
    print("Filtered / retained:", dropped_score, dropped_flags, dropped_pulse, len(measured))
    with sqlite3.connect(":memory:") as database:
        database.execute("CREATE TABLE detected (id INTEGER, site TEXT, started INTEGER,"
                         " finished INTEGER, delay INTEGER)")
        database.executemany("INSERT INTO detected VALUES (?, ?, ?, ?, ?)",
                             ((idx, *data[:4]) for idx, data in measured.items()))
        triples = reference_ids(database)

    near_hits = far_hits = 0
    checked = []
    for qi, ni, fi in triples:
        near = abs(measured[ni][4] - measured[qi][4])
        far = abs(measured[fi][4] - measured[qi][4])
        near_hits += near <= 100
        far_hits += far <= 100
        records = [catalogue[i] for i in (qi, ni, fi)]
        counts = [int(row["clicks"]) for row in records]
        try:
            query_curve, near_curve, far_curve = [
                resample(row["gaps_ms"], count) for row, count in zip(records, counts)]
        except (ValueError, ZeroDivisionError):
            print("Invalid rhythm in", (qi, ni, fi))
            continue
        near_rhythm = (abs(counts[0] - counts[1]),
                       sum(abs(q - n) for q, n in zip(query_curve, near_curve)))
        far_rhythm = (abs(counts[0] - counts[2]),
                      sum(abs(q - f) for q, f in zip(query_curve, far_curve)))
        ranked = ((near, far), (near_rhythm, far_rhythm), (measured[fi][1], measured[ni][1]))
        votes = tuple(1 + (a < b) - (a > b) for a, b in ranked)
        site = measured[qi][0]
        is_flagged = any({"turning", "loose"}.intersection(row["flags"].split())
                         for row in records)
        checked.append((qi, ni, fi, fields[site], site, measured[qi][1], is_flagged,
                        len(set(counts)) == 1, near, far, *votes))
    print("Parent opportunities / near / far:", len(triples), near_hits, far_hits)
    if (len(triples), near_hits, far_hits) != (72, 50, 1):
        raise ValueError("Parent opportunity or hit count mismatch")
    primary = [row for row in checked if row[-2] == 0]
    for name, panel in (("All", checked), ("Primary", primary),
                        ("Equal-count", [row for row in primary if row[7]])):
        tally(name, panel)
        tally(name + " unflagged", [row for row in panel if not row[6]])
        singles = {}
        for row in panel:
            key = row[4], row[1], row[2]
            if key not in singles or (row[5], row[0]) < (singles[key][5], singles[key][0]):
                singles[key] = row
        tally(name + " first per pair", list(singles.values()))
    contributing = {row[3] for row in primary}
    omissions = []
    for field in sorted(contributing | {"1706-58"}):
        tally("Primary " + field, [row for row in primary if row[3] == field])
        omissions.append(tally("Omit " + field, [row for row in primary if row[3] != field]))
    if len(contributing - {"1706-58"}) < 2 or not all(omissions):
        print("Verdict: INSUFFICIENT FIELD COVERAGE")
    else:
        rates = tally("Verdict input", primary)
        if rates[0] <= max(F(1, 2), rates[2]):
            print("Verdict: FAILED")
        elif any(rate[0] <= max(F(1, 2), rate[2]) for rate in omissions):
            print("Verdict: LIMITED TO CONTRIBUTING CASES")
        else:
            print("Verdict: PASSES ON REUSED PANEL")
    print("Case audit SHA-256:", hashlib.sha256(repr(sorted(checked)).encode()).hexdigest())


if __name__ == "__main__":
    main(sys.argv[1])
