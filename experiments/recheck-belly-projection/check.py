"""Second calculation from pinned input rows and MATLAB records, using SQL for aggregation."""
import argparse
import csv
from hashlib import sha256
from io import StringIO
import json
import math
import os
import random
from pathlib import Path
import sqlite3
import subprocess

os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"

from scipy.io import loadmat

ROOT = Path(__file__).resolve().parents[2]
BASE = "8f90e2d502a94403471a2b97830e937c86f29dc1"
DATES = (
    ("2014-04-16", "sw14_106a", 0), ("2014-04-24", "sw14_114b", 0), ("2014-04-29", "sw14_119b", 0),
    ("2015-03-02", "sw15_061b", 0), ("2015-03-19", "sw15_078a", 0), ("2015-03-26", "sw15_085a", 0),
    ("2015-03-31", "sw15_090b", 0), ("2015-04-07", "sw15_097a", 0), ("2015-04-10", "sw15_100b", 0),
    ("2016-04-12", "sw16_103a", 0), ("2016-05-13", "sw16_134a", 1),
)
COLUMNS = ("total_post", "pitch_post", "roll_post", "total_pre", "pitch_pre", "roll_pre")


def project_text(path):
    return subprocess.check_output(["git", "show", f"{BASE}:{path}"], cwd=ROOT).decode("utf-8-sig")


def csv_reader(text):
    return csv.DictReader(StringIO(text))


def numeric(text):
    try:
        return float(text)
    except ValueError:
        return float("nan")


def changed_terms(p1, r1, p2, r2):
    x, y = p1 * r1, p2 * r2
    change_pitch_first = p2 * r1 - x
    change_pitch_last = y - p1 * r2
    change_roll_first = p1 * r2 - x
    change_roll_last = y - p2 * r1
    return y - x, (change_pitch_first + change_pitch_last) / 2, (change_roll_first + change_roll_last) / 2


def rebuild(connection, inputs):
    hashes = {}
    for item in project_text("experiments/same-call/inputs.sha256").splitlines():
        digest, path = item.split()
        hashes[path.rsplit("/", 1)[1]] = digest
    source = inputs / "retag.csv"
    assert sha256(source.read_bytes()).hexdigest() == hashes["dswp-2014-2016-retagged-maor-2025.csv"]
    rows = list(enumerate(csv_reader(source.read_text(encoding="utf-8-sig")), 2))
    limits = {r["tag"]: r for r in csv_reader(project_text("experiments/behaviour-labels/deployments.csv"))}
    reasons = {}
    scored = []
    for day, name, higher_rate in DATES:
        filename = f"{name}prh{13 if higher_rate else 10}.mat"
        path = inputs / filename
        assert sha256(path.read_bytes()).hexdigest() == hashes[filename], filename
        data = loadmat(path, squeeze_me=True, variable_names=["pitch", "roll", "fs"])
        fs = float(data["fs"])
        assert fs == (12.5 if higher_rate else 10)
        pitch, roll = data["pitch"], data["roll"]
        assert pitch.ndim == roll.ndim == 1 and pitch.shape == roll.shape
        on, off = (float(limits[name][k]) for k in ("on_whale_s", "off_whale_s"))
        spans = {}
        for line, row in rows:
            if row["Tag"] != "sw" + name[5:]:
                continue
            target = int(row["guy_coda_type"].strip() == "1+1+3")
            start = numeric(row["TsTo"])
            if not math.isfinite(start) or start < 0:
                reasons[line] = "bad_clock"
                continue
            n = numeric(row["nClicks"])
            has_intervals = n.is_integer() and 2 <= n <= 41
            duration = numeric(row["Duration"])
            if has_intervals:
                gaps = [numeric(row[f"ICI{k}"]) for k in range(1, int(n))]
                has_intervals = all(g > 0 and math.isfinite(g) for g in gaps)
                if has_intervals:
                    duration = sum(gaps)
            end = start + (duration if math.isfinite(duration) and duration > 0 else 0)
            spans[line] = start, end, row, target, n == 5 and has_intervals

        for line, (start, end, row, target, five) in spans.items():
            if not five or row["guy_coda_type"].strip().casefold() in ("", "unknown", "na", "nan", "unclassified"):
                reasons[line] = "clicks_or_type"
                continue
            bout, role = numeric(row["Bout"]), numeric(row["Whale"])
            if numeric(row["Focal"]) != 0 or not (bout >= 0 and role >= 2 and bout.is_integer() and role.is_integer()):
                reasons[line] = "role_or_bout"
                continue
            if any(k != line and max(start - .010, a) <= min(end + .010, z)
                   for k, (a, z, *_) in spans.items()):
                reasons[line] = "overlap"
                continue
            size = int(fs * 5)
            b = -math.floor(-fs * (start - .2)) - size
            c = -math.floor(-fs * (end + .2))
            a = 2 * b - c
            stop = c + size
            if a < 0 or not a / fs >= on:
                reasons[line] = "early"
                continue
            if stop > len(pitch) or not (stop - 1) / fs < off:
                reasons[line] = "late"
                continue
            if any(not (math.isfinite(pitch[i]) and math.isfinite(roll[i])) for i in range(a, c)):
                reasons[line] = "nonfinite_before"
                continue
            if any(not (math.isfinite(pitch[i]) and math.isfinite(roll[i])) for i in range(c, stop)):
                reasons[line] = "nonfinite_after"
                continue
            values = []
            for left, right in ((b, c), (a, b)):
                terms = []
                for i, j in zip(range(left, left + size), range(right, right + size)):
                    terms.append(changed_terms(math.cos(pitch[i]), math.cos(roll[i]),
                                               math.cos(pitch[j]), math.cos(roll[j])))
                values.extend(math.fsum(axis) / size for axis in zip(*terms))
            scored.append((line, day, int(bout), int(role), target, *values))

    fields = ", ".join(f"{x} REAL" for x in COLUMNS)
    connection.execute(f"CREATE TABLE marks (line INT, day TEXT, bout INT, role INT, target INT, {fields})")
    connection.executemany("INSERT INTO marks VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)", scored)
    return reasons


def check(connection, excluded, report):
    for line, reason in connection.execute("""
        SELECT m.line, CASE WHEN other.day IS NULL THEN 'unsupported' ELSE 'scored' END
        FROM marks AS m LEFT JOIN (
            SELECT DISTINCT day, bout, role, target FROM marks
        ) AS other ON (m.day, m.bout, m.role, 1 - m.target) = (other.day, other.bout, other.role, other.target)
    """):
        excluded[line] = reason
    main = {record["line"]: record["reason"] for record in report["rows"]}
    assert {key: val for key, val in excluded.items() if val != "bad_clock"} == main

    expected_cells = {(x["date"], *x["bout_role"]): (x["control"], x["target"], x["weight"])
                      for x in report["strata"]}
    actual_cells = {}
    for d, b, r, n, t in connection.execute(
            "SELECT day, bout, role, COUNT(*), SUM(target) FROM marks GROUP BY day, bout, role"):
        actual_cells[d, b, r] = n - t, t, min(n - t, t)
    assert actual_cells == expected_cells

    metrics = ", ".join(f"AVG({x}) AS {x}" for x in COLUMNS)
    delta = ", ".join(f"(t.{x} - c.{x}) AS {x}" for x in COLUMNS)
    means = ", ".join(f"SUM(w * {x}) / SUM(w)" for x in COLUMNS)
    sql = f"""
        WITH cells AS (
            SELECT day, bout, role, target, COUNT(*) AS n, {metrics}
            FROM marks GROUP BY day, bout, role, target
        ), differences AS (
            SELECT t.day, MIN(t.n, c.n) AS w, t.n AS targets, c.n AS controls, {delta}
            FROM cells AS t JOIN cells AS c USING(day, bout, role)
            WHERE t.target = 1 AND c.target = 0
        )
        SELECT day, SUM(controls), SUM(targets), SUM(w), {means}
        FROM differences GROUP BY day ORDER BY day
    """
    rebuilt = {}
    error = 0.0
    for day, control, target, weight, *z in connection.execute(sql):
        rec = report["dates"][day]
        assert rec["counts"]["scored/0"] == control and rec["counts"]["scored/1"] == target
        assert rec["sum_weight"] == weight
        vector = z[:3], z[3:], [a - b for a, b in zip(z[:3], z[3:])]
        rebuilt[day] = vector
        for actual, expected in zip(vector, rec["contrast"]):
            error = max(error, *(abs(x - y) for x, y in zip(actual, expected)))
    assert set(rebuilt) == set(report["full"]["days"])
    for panel in ("full", "stable"):
        days = report[panel]["days"]
        if not days:
            continue
        rng = random.Random(2251)
        samples = [[days[int(rng.random() * len(days))] for _ in days] for _ in range(9999)]
        for i in range(3):
            for j in range(3):
                values = {d: rebuilt[d][i][j] for d in days}
                value = math.fsum(values.values()) / len(days)
                error = max(error, abs(value - report[panel]["mean"][i][j]))
                means = sorted(math.fsum(values[d] for d in draw) / len(days) for draw in samples)
                for q, bound in ((.025, "lower"), (.975, "upper")):
                    rank = q * (len(means) - 1)
                    floor = math.floor(rank)
                    interpolated = means[floor] + (rank - floor) * (means[floor + 1] - means[floor])
                    error = max(error, abs(interpolated - report[panel][bound][i][j]))
                for day, estimate in report[panel]["omit"].items():
                    omit = math.fsum(v for d, v in values.items() if d != day) / (len(days) - 1)
                    error = max(error, abs(omit - estimate[i][j]))
    assert error <= 1e-10, error
    print(f"INDEPENDENT_CHECK PASS ({len(excluded)} marked rows, {len(actual_cells)} strata, "
          f"{len(rebuilt)} dates; max error {error:.3g})")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--inputs", required=True, type=Path)
    parser.add_argument("--report", required=True, type=Path)
    args = parser.parse_args()
    with sqlite3.connect(":memory:") as connection:
        exclusions = rebuild(connection, args.inputs)
        check(connection, exclusions, json.loads(args.report.read_text(encoding="utf-8")))


if __name__ == "__main__":
    main()
