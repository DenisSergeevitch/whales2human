"""Verify the result with SQL grouping and exact fractions."""
import csv
import io
import json
import math
import sqlite3
import subprocess
from decimal import Decimal
from fractions import Fraction
from pathlib import Path

REVISION = "81602e3ff7b26fbbbe691744db5477ea72607e67"
FILE = "experiments/moonrise/results/cases.csv"
BLOB = "37fc4f15b838a6507d2ada4466693dff0291d12c"


def match(actual, stated):
    if actual is None:
        if stated is not None:
            raise ValueError(f"Expected an undefined value, got {stated}")
    elif stated is None or not math.isclose(float(actual), stated, rel_tol=1e-12, abs_tol=1e-13):
        raise ValueError(f"Exact {actual} disagrees with reported {stated}")


def cases(connection):
    raw = subprocess.check_output(["git", "cat-file", "blob", f"{REVISION}:{FILE}"])
    blob = subprocess.check_output(["git", "hash-object", "--stdin"], input=raw).decode().strip()
    if blob != BLOB:
        raise ValueError("Unexpected case blob")
    connection.execute(
        "CREATE TABLE cases (sea, station, event, day, utc, month, observed, expected,"
        " UNIQUE(sea, station, event, day))"
    )
    n = 0
    for n, row in enumerate(csv.DictReader(io.StringIO(raw.decode())), 1):
        if (row["animal"], row["time"]) != ("sperm", "dark"):
            continue
        day = Decimal(row["day"])
        month = math.floor((day - Decimal("5.6")) / Decimal("29.530589"))
        measures = [Fraction(row[column]) * 10000 for column in ("after", "expected")]
        if any(x.denominator != 1 or not 0 <= x <= 10000 for x in measures):
            raise ValueError("Case fraction is outside its recorded precision or range")
        if row["event"] not in ("rise", "set") or row["sea"] not in ("atlantic", "gulf"):
            raise ValueError("Unexpected crossing or sea")
        connection.execute(
            "INSERT INTO cases VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            (row["sea"], row["site"], row["event"], str(day), math.floor(day + Decimal("0.5")),
             month, *map(int, measures)),
        )
    connection.execute("""
        CREATE TABLE grouped AS
        SELECT sea, station, month,
               SUM(event = 'rise') AS nr, SUM(event = 'set') AS ns,
               SUM(CASE event WHEN 'rise' THEN observed ELSE 0 END) AS obs_rise,
               SUM(CASE event WHEN 'set' THEN observed ELSE 0 END) AS obs_set,
               SUM(CASE event WHEN 'rise' THEN expected ELSE 0 END) AS exp_rise,
               SUM(CASE event WHEN 'set' THEN expected ELSE 0 END) AS exp_set
        FROM cases GROUP BY sea, station, month
    """)
    return n


def turn(rows):
    rise = sum(row[2] for row in rows)
    setting = sum(row[3] for row in rows)
    if not rise or not setting:
        return (None, None, None), None
    rise_change = Fraction(sum(row[0] for row in rows), rise) - 1
    set_change = Fraction(sum(row[1] for row in rows), setting) - 1
    multiplier = sum(abs(Fraction(row[2], rise) - Fraction(row[3], setting)) for row in rows) / 2
    return (rise_change, set_change, (rise_change - set_change) / 2), multiplier


def evaluate(rows):
    full, leverage_full = turn(rows)
    shared = [row for row in rows if row[2] and row[3]]
    common, leverage_common = turn(shared)
    if not shared:
        return full, common, (None, None, None), leverage_full, leverage_common, shared
    joint_exposure = sum(min(row[2:]) for row in shared)
    rise = sum(Fraction(min(er, es), joint_exposure) * Fraction(o_rise - er, er)
               for o_rise, _, er, es in shared)
    setting = sum(Fraction(min(er, es), joint_exposure) * Fraction(o_set - es, es)
                  for _, o_set, er, es in shared)
    return full, common, (rise, setting, (rise - setting) / 2), leverage_full, leverage_common, shared


def check_panel(db, panel, reported):
    where = "1" if panel == "both" else f"sea = '{panel}'"
    select = "obs_rise, obs_set, exp_rise, exp_set"
    records = db.execute(f"SELECT {select} FROM grouped WHERE {where}").fetchall()
    full, common, balanced, raw_leverage, shared_leverage, shared = evaluate(records)
    for mode, exact in (("full", full), ("common", common), ("balanced", balanced)):
        for key, value in zip(("rise", "set", "turn"), exact):
            match(value, reported["turns"][mode][key])
    match(raw_leverage, reported["leverage"]["full"])
    match(shared_leverage, reported["leverage"]["common"])
    match(0 if shared else None, reported["leverage"]["balanced"])
    match(len(shared), reported["shared_cells"])
    match(full[2] - common[2], reported["support_contribution"])
    match(common[2] - balanced[2], reported["weight_contribution"])
    match(abs(full[2]) / raw_leverage if raw_leverage else None, reported["full_turn_nuisance_bound"])

    for reason, condition in (
        ("missing_crossing", "(nr = 0 OR ns = 0)"),
        ("zero_expected_sum", "(nr > 0 AND ns > 0 AND (exp_rise = 0 OR exp_set = 0))"),
    ):
        counts = db.execute(
            f"SELECT COUNT(*), TOTAL(nr), TOTAL(ns) FROM grouped WHERE {where} AND {condition}"
        ).fetchone()
        for key, count in zip(("cells", "rise", "set"), counts):
            match(count, reported["excluded"][reason][key])

    for mode, restriction in (
        ("full", "1"), ("common", "exp_rise > 0 AND exp_set > 0"),
    ):
        for crossing in ("rise", "set"):
            counts = db.execute(f"""
                SELECT COUNT(*), COUNT(DISTINCT c.sea || '/' || c.station),
                       COUNT(DISTINCT utc), COUNT(DISTINCT c.month),
                       COUNT(DISTINCT c.sea || '/' || c.month),
                       COUNT(DISTINCT c.sea || '/' || c.station || '/' || c.month),
                       TOTAL(observed), TOTAL(expected)
                FROM cases c JOIN grouped g USING (sea, station, month)
                WHERE {where} AND {restriction} AND event = ?
            """, (crossing,)).fetchone()
            exact = (*counts[:6], Fraction(int(counts[6]), 10000), Fraction(int(counts[7]), 10000))
            for key, value in zip(
                ("rows", "sites", "dates", "months", "sea_months", "cells", "observed", "expected"),
                exact,
            ):
                match(value, reported[mode][crossing][key])

    for mode, group, predicate in (
        ("recorder", "station", "station = ?"),
        ("four_month_block", "month", "month BETWEEN ? AND ?"),
    ):
        dropped = []
        choices = db.execute(f"SELECT DISTINCT sea, {group} FROM grouped WHERE {where}").fetchall()
        for sea, value in choices:
            args = (sea, value) if group == "station" else (sea, value, value + 3)
            remaining = db.execute(
                f"SELECT {select} FROM grouped WHERE {where} AND NOT (sea = ? AND {predicate})",
                args,
            ).fetchall()
            _, common_drop, balanced_drop, _, _, _ = evaluate(remaining)
            dropped.append((balanced_drop[2], None if balanced_drop[2] is None
                            else common_drop[2] - balanced_drop[2]))
        for column, key in enumerate(("balanced_turn", "weight_contribution")):
            known = [pair[column] for pair in dropped if pair[column] is not None]
            published = reported["influence"][mode][key]
            match(len(choices), published["deletions"])
            match(len(choices) - len(known), published["undefined"])
            match(min(known) if known else None, published["min"][0] if published["min"] else None)
            match(max(known) if known else None, published["max"][0] if published["max"] else None)
    print(f"{panel}: {len(shared)} shared cells, {100 * float(balanced[2]):+.4f}% balanced turn")


def main():
    with sqlite3.connect(":memory:") as db:
        rows = cases(db)
        summary = json.loads(Path(__file__).with_name("results.json").read_text(encoding="utf-8-sig"))
        if summary["case_blob"] != BLOB or rows != summary["csv_rows"]:
            raise ValueError("Summary refers to a different input")
        for panel in ("both", "atlantic", "gulf"):
            check_panel(db, panel, summary["panels"][panel])
    print("SQL and exact-fraction verification passed")


if __name__ == "__main__":
    main()
