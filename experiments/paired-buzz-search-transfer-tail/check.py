"""Independently reconstruct the frozen audit with SQL and exact fractions."""

import csv
from fractions import Fraction
import hashlib
import io
from itertools import combinations
import json
from pathlib import Path
import sqlite3
from statistics import median
import sys


HERE = Path(__file__).resolve().parent
INPUT = Path("experiments/buzz-search/cases.csv")
IDENTITY = "31cada600acc2dfb33a0ee170ddeb39fe3980ef8"
COUNTS = {
    "sw18_140": (185, 126),
    "sw19_241": (230, 112),
    "sw03_253": (100, 56),
    "sw19_255": (112, 19),
    "sw19_259": (86, 35),
    "pm13_061": (7, 3),
}


def check_breakpoints():
    # Compare the order-statistic result with every possible retained subset.
    examples = [(1, 2, -3, 8), (1, 1, 1), (0, 3, 3, -2), (-1, -4)]
    for values in examples:
        for count in range(1, len(values) + 1):
            actual = min(sum(chosen) for chosen in combinations(values, count))
            assert actual == sum(sorted(values)[:count])


def load_db(path):
    data = path.read_bytes()
    identity = hashlib.new("sha1")
    identity.update(b"blob %d\0" % len(data))
    identity.update(data)
    assert identity.hexdigest() == IDENTITY
    db = sqlite3.connect(":memory:")
    entries = csv.reader(io.StringIO(data.decode("ascii")))
    assert next(entries) == [
        "pair", "tag", "run", "real", "sham", "base", "cue", "gain", "sham_gain", "stable", "clean"
    ]
    db.executescript("""
        CREATE TABLE all_cases (
            pair TEXT, tag TEXT, run INTEGER CHECK(run > 0), real TEXT, sham TEXT,
            base INTEGER, cue INTEGER, gain INTEGER, earlier INTEGER,
            PRIMARY KEY(tag, pair, run)
        );
        CREATE VIEW matched AS SELECT *, gain-earlier AS d, substr(tag, -1) || '>' ||
            replace(pair, substr(tag, -1), '') AS direction
            FROM all_cases WHERE real='ok' AND sham='ok';
    """)
    records = [
        (pair, tag, int(run), real, sham, *(int(field) if field else None for field in gains))
        for pair, tag, run, real, sham, *gains, _, _ in entries
    ]
    db.executemany("INSERT INTO all_cases VALUES (?,?,?,?,?,?,?,?,?)", records)
    assert len(records) == 3670
    invalid = db.execute("""
        SELECT count(*) FROM all_cases WHERE instr(pair, substr(tag,-1))=0
        OR (real='ok' AND (base IS NULL OR cue IS NULL OR gain IS NULL
                          OR base<0 OR cue<0 OR base-cue<>gain))
        OR (sham='ok' AND (real<>'ok' OR earlier IS NULL))
        OR (sham<>'ok' AND earlier IS NOT NULL)
    """).fetchone()[0]
    assert not invalid
    return db


def verify(db, date, expected):
    args = (date,)
    by_date = "substr(tag,1,length(tag)-1)=?"
    total, real = db.execute(
        f"SELECT count(*), sum(real='ok') FROM all_cases WHERE {by_date}", args
    ).fetchone()
    assert (total, real) == (expected["rows"], expected["real"])
    for field, condition, key in (
        ("real", "real<>'ok'", "real_exclusions"),
        ("sham", "real='ok' AND sham<>'ok'", "sham_exclusions"),
    ):
        statuses = db.execute(
            f"SELECT {field}, count(*) FROM all_cases WHERE {by_date} AND {condition} GROUP BY {field}",
            args,
        )
        assert dict(statuses) == expected[key]

    n, *sums = db.execute(
        "SELECT count(*), sum(base), sum(cue), sum(gain), sum(earlier), sum(d), "
        f"sum(d>0), sum(d=0), sum(d<0), sum(d>=100000) FROM matched WHERE {by_date}", args
    ).fetchone()
    assert (real, n) == COUNTS[date]
    assert n == expected["matched"]
    fields = ["base_sum", "cue_sum", "gain_sum", "earlier_gain_sum", "contrast_sum"]
    assert sums == [*(expected[field] for field in fields), *expected["signs"], expected["at_least_one"]]
    directions = db.execute(
        f"SELECT direction,count(*),sum(d),sum(d>0),sum(d=0),sum(d<0) FROM matched "
        f"WHERE {by_date} GROUP BY direction", args
    )
    assert {label: [count, total, signs] for label, count, total, *signs in directions} == expected["directions"]

    cases = db.execute(
        f"SELECT tag,pair,run,d FROM matched WHERE {by_date} ORDER BY d,tag,pair,run", args
    ).fetchall()
    values = [row[3] for row in cases]
    assert median(values) * 2 == expected["contrast_median_twice"]
    assert list(cases[0]) == expected["min_case"]
    assert list(next(row for row in cases if row[3] == values[-1])) == expected["max_case"]

    # Independently sum every size of retained subset from smallest to largest.
    curves = {n - retained: Fraction(sum(values[:retained]), retained) for retained in range(1, n + 1)}
    breaks = {
        "below_one": min((k for k, mean in curves.items() if mean < 100_000), default=None),
        "nonpositive": min((k for k, mean in curves.items() if mean <= 0), default=None),
    }
    for name, k in breaks.items():
        assert expected[name] == k
    points = {0, n // 5}
    if n >= 2:
        points.add(1)
    for k in breaks.values():
        if k is not None:
            points.update({k, max(0, k - 1)})
    assert {str(k): [n - k, int(curves[k] * (n - k))] for k in points} == expected["retained"]
    if date in {"sw19_255", "sw19_259"}:
        k = n - 1 if None in breaks.values() else max(breaks.values())
        removed = db.execute(
            f"SELECT tag,pair,run,d FROM matched WHERE {by_date} ORDER BY d DESC,tag,pair,run LIMIT ?",
            (date, k)
        )
        assert [list(row) for row in removed] == expected["top_deleted"]


def main():
    path = Path(sys.argv[1]) if len(sys.argv) == 2 else INPUT
    summary = json.loads((HERE / "result.json").read_text(encoding="utf-8"))
    check_breakpoints()
    with load_db(path) as db:
        assert {row[0] for row in db.execute("SELECT DISTINCT substr(tag,1,length(tag)-1) FROM all_cases")} == set(COUNTS)
        assert set(summary) == set(COUNTS)
        for date in COUNTS:
            verify(db, date, summary[date])
    print("CHECK_PASS: 3670 rows, 351 matches, 6 date groups")
    for date in ("sw19_255", "sw19_259"):
        stats = summary[date]
        print(f"{date}: below 1 ms at {stats['below_one']}/{stats['matched']}; "
              f"at most zero at {stats['nonpositive']}/{stats['matched']}")


if __name__ == "__main__":
    main()
