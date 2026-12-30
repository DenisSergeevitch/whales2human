"""Check the day bounds via a SQL rank, then independently resample week totals."""
from collections import Counter
from datetime import date
from pathlib import Path
import random
import runpy
import sqlite3

SCORE = runpy.run_path(str(Path(__file__).with_name("score.py")))


def read_by_sql():
    with sqlite3.connect(":memory:") as db:
        db.executescript("""
            CREATE TABLE days (
                station TEXT, day TEXT, kind TEXT, neighbour TEXT, pieces INTEGER,
                PRIMARY KEY (station, day)
            );
            CREATE TABLE candidates (
                station TEXT, day TEXT, start TEXT, score REAL, live TEXT,
                PRIMARY KEY (station, day, start)
            );
            CREATE TABLE clips (
                station TEXT, day TEXT, start TEXT, score REAL, live TEXT, positive INTEGER,
                PRIMARY KEY (station, day, start)
            );
        """)
        db.executemany("INSERT INTO days VALUES (?, ?, ?, ?, ?)", (
            (row["station"], row["day"], row["group"], row["neighbours_silent"], row["pieces"])
            for row in SCORE["load"]("days")
        ))
        db.executemany("INSERT INTO candidates VALUES (?, ?, ?, ?, ?)", (
            (row["station"], row["day"], row["start_utc"], row["score"], row["live_rule"])
            for row in SCORE["load"]("candidates")
        ))
        db.executemany("INSERT INTO clips VALUES (?, ?, ?, ?, ?, ?)", (
            (row["station"], row["day"], row["start_utc"], row["score"], row["live_rule"],
             (row["strict_C"], row["strict_D"], row["blue_whale_sweep"]) == ("H", "H", "0"))
            for row in SCORE["load"]("clips")
        ))
        db.executescript("""
            CREATE VIEW ranked AS
            SELECT *, ROW_NUMBER() OVER (
                PARTITION BY station, day ORDER BY score DESC, rowid
            ) AS rank
            FROM candidates WHERE score >= 0.90 OR live = '1';

            CREATE VIEW picked AS
            SELECT station, day, start, score, live FROM ranked WHERE rank <= 2;
        """)
        prefix = "SELECT station, day, start, live FROM "
        assert not db.execute(prefix + "picked EXCEPT " + prefix + "clips").fetchall()
        assert not db.execute(prefix + "clips EXCEPT " + prefix + "picked").fetchall()
        assert not db.execute("""
            SELECT 1 FROM picked AS p JOIN clips AS c USING (station, day, start)
            WHERE abs(round(p.score * 1000000) - round(c.score * 1000000)) > 500
        """).fetchall()
        db.row_factory = sqlite3.Row
        return [dict(row) for row in db.execute("""
            SELECT days.*,
                (SELECT COUNT(*) FROM ranked AS r
                 WHERE r.station = days.station AND r.day = days.day) AS eligible,
                (SELECT COUNT(*) FROM ranked AS r
                 WHERE r.station = days.station AND r.day = days.day AND r.rank > 2) AS unread,
                EXISTS (SELECT 1 FROM clips AS c
                        WHERE c.station = days.station AND c.day = days.day AND c.positive) AS hit
            FROM days ORDER BY days.rowid
        """)]


def recount(reports):
    all_days = read_by_sql()
    generator = random.Random(4)
    for coverage, (results, contrast, marks, stations, weeks) in reports.items():
        rows = [row for row in all_days if coverage == "all" or row["pieces"] >= 47]
        subsets = {
            "silent": [row for row in rows if row["kind"] == "silent"],
            "heard": [row for row in rows if row["kind"] == "heard"],
            "control": [row for row in rows if row["kind"] == "control"],
            "neighbours": [row for row in rows if row["kind"] == "silent" and row["neighbour"] == "1"],
        }
        seen_weeks = Counter()
        for row in subsets["silent"]:
            if row["unread"] and not row["hit"]:
                period = date.fromisoformat(row["day"]).isocalendar()
                seen_weeks[period.year, period.week, row["station"], row["neighbour"]] += 1
        assert seen_weeks == weeks

        for group, subset in subsets.items():
            assert len(subset) == results[group]["days"]
            assert sum(row["eligible"] for row in subset) == results[group]["eligible"]
            assert sum(row["unread"] for row in subset) == results[group]["unread"]
            hits = sum(row["hit"] for row in subset)
            possible = sum(bool(row["unread"]) and not row["hit"] for row in subset)
            assert possible == results[group]["switchable"]
            assert (hits, hits + possible * (group in ("silent", "neighbours"))) == results[group]["positives"]
            for station in ("MB01", "MB02"):
                if group == "control":
                    continue
                local = [row for row in subset if row["station"] == station]
                assert stations[station, group] == (
                    len(local), sum(row["hit"] for row in local),
                    sum(bool(row["unread"]) and not row["hit"] for row in local),
                )

        draws = {}
        for reading in ("first", "strict"):
            for group, subset in subsets.items():
                denominators = Counter()
                scores = Counter()
                extras = Counter()
                for row in subset:
                    day = date.fromisoformat(row["day"])
                    monday = day.toordinal() - day.weekday()
                    key = (row["station"], day) if group == "control" else monday
                    denominators[key] += 1
                    scores[key] += row["hit"]
                    if group in ("silent", "neighbours"):
                        extras[key] += bool(row["unread"]) and not row["hit"]
                keys = list(denominators)
                assert len(keys) == results[group]["clusters"]
                low, high = [], []
                for _ in range(4000):
                    multiplicities = Counter(generator.choice(keys) for _ in keys)
                    if reading == "strict":
                        total = sum(denominators[key] * n for key, n in multiplicities.items())
                        hits = sum(scores[key] * n for key, n in multiplicities.items())
                        gains = sum(extras[key] * n for key, n in multiplicities.items())
                        low.append(hits / total)
                        high.append((hits + gains) / total)
                if reading == "strict":
                    draws[group] = low, high
                    assert tuple((sorted(rates)[100], sorted(rates)[3899]) for rates in (low, high)) == results[group]["ranges"]

        for scenario in (0, 1):
            differences = sorted(a - b for a, b in zip(draws["silent"][scenario], draws["control"][scenario]))
            assert (differences[100], differences[3899]) == contrast[scenario]
            assert (
                sorted(draws["silent"][scenario])[100] >= 0.10,
                differences[100] > 0.05,
                sorted(draws["neighbours"][scenario])[100] >= 0.10,
            ) == marks[scenario]


if __name__ == "__main__":
    reports = SCORE["analyze"]()
    recount(reports)
    SCORE["print_report"](reports)
    print("SQL rank, day counts, week bounds and gates agree")
