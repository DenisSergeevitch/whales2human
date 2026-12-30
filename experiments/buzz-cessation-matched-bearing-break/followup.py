"""Post-score caliper sensitivity for T-4258. Run from the repository root."""
import csv
import hashlib
import io
import random
import sqlite3
import subprocess
from collections import defaultdict
from statistics import mean

BLOB = "dc33a818501abd1790928c2b0d6d663eaa01196b"
SHA = "4aace657af55a490e94b0aa9767f7eb5203352ba5b83f72771f0da766f43cad3"
SETTINGS = [(0.5, 15), (0.25, 15), (1, 15), (2, 15), (0.5, 7.5), (0.5, 30)]


def candidates():
    raw = subprocess.check_output(["git", "cat-file", "blob", BLOB])
    if hashlib.sha256(raw).hexdigest() != SHA:
        raise ValueError("input digest differs from plan")
    rows = csv.DictReader(io.StringIO(raw.decode("utf-8")))
    db = sqlite3.connect(":memory:")
    db.row_factory = sqlite3.Row
    db.execute("""
        CREATE TABLE cues (
            i INTEGER PRIMARY KEY, role TEXT, receiver TEXT, date TEXT, file TEXT,
            sec REAL, a TEXT, b TEXT, cell INTEGER, separation REAL,
            pre REAL, change REAL, run TEXT
        )
    """)
    for i, r in enumerate(rows, 2):
        if not r["recorder"].startswith("BLE"):
            continue
        if r["what"] != "silent" and (r["what"], r["a_stops"]) != ("buzz", "yes"):
            continue
        pre = float(r["before"])
        db.execute("INSERT INTO cues VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)", (
            i, r["what"], r["recorder"], r["recording"][:8], r["recording"],
            float(r["second"]), r["a"], r["b"], int(r["kind"]),
            abs(float(r["a_minus_b_deg"])), pre, float(r["after"]) - pre, r["buzz"],
        ))
    ordered = db.execute("""
        SELECT b.date, b.run, s.receiver, s.file, s.sec,
               b.change - s.change AS excess,
               b.file = s.file AS within,
               b.file = s.file AND b.a = s.a AND b.b = s.b AS same_tracks,
               abs(b.pre - s.pre) AS slope_gap,
               abs(b.separation - s.separation) AS separation_gap
        FROM cues b JOIN cues s USING (receiver, date, cell)
        WHERE b.role = 'buzz' AND s.role = 'silent'
          AND (b.file <> s.file OR abs(b.sec - s.sec) >= 190)
        ORDER BY same_tracks DESC, within DESC, slope_gap, separation_gap, b.i, s.i
    """).fetchall()
    db.close()
    return ordered


def matched(edges):
    buzz, silent = set(), set()
    for edge in edges:
        key = edge["receiver"], edge["file"], edge["sec"]
        if edge["run"] in buzz or key in silent:
            continue
        buzz.add(edge["run"])
        silent.add(key)
        yield edge


def by_run(edges):
    runs = defaultdict(list)
    for edge in edges:
        runs[edge["date"], edge["run"]].append(edge["excess"])
    return [(date, mean(values)) for (date, _), values in sorted(runs.items())]


def summarize(pairs):
    by_date = defaultdict(list)
    for d, effect in pairs:
        by_date[d].append(effect)
    date_means = [mean(v) for _, v in sorted(by_date.items())]
    n = len(date_means)
    rng = random.Random(4258)
    draws = sorted(mean(date_means[rng.randrange(n)] for _ in date_means)
                   for _ in range(10_000))

    def percentile(fraction):
        p = (len(draws) - 1) * fraction
        i = int(p)
        return draws[i] + (p - i) * (draws[i + 1] - draws[i])

    omissions = [mean(date_means[:i] + date_means[i + 1:]) for i in range(n)]
    return n, mean(date_means), percentile(.025), percentile(.975), max(omissions)


def main():
    graph = candidates()
    for x, y in SETTINGS:
        edges = [r for r in graph if r["slope_gap"] <= x and r["separation_gap"] <= y]
        selected = list(matched(edges))
        days, point, low, high, leave_one_max = summarize(
            (edge["date"], edge["excess"]) for edge in selected
        )
        print(f"calipers {x:g}/{y:g}: {len(selected)}/{days}, {point:+.3f} "
              f"[{low:+.3f}, {high:+.3f}], largest omission {leave_one_max:+.3f}, "
              f"within-recording {sum(r['within'] for r in selected)}/"
              f"{sum(r['within'] for r in edges)} selected/eligible")
        if (x, y) == SETTINGS[0]:
            runs = by_run(edges)
            days, point, low, high, leave_one_max = summarize(runs)
            print(f"candidate-edge means per quick run: {len(runs)}/{days}, "
                  f"{point:+.3f} [{low:+.3f}, {high:+.3f}], "
                  f"largest omission {leave_one_max:+.3f}")


if __name__ == "__main__":
    main()
