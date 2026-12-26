"""SQLite recount of selected rotation draws and direct check of all summary statistics."""
import csv
from fractions import Fraction
import io
from pathlib import Path
from random import Random
import runpy
import sqlite3
import subprocess
import sys

SAMPLE = (-1, 0, 1, 39, 99, 199, 299, 399)


def compare(db, query, expected):
    db.executescript("""
        CREATE TEMP TABLE original AS SELECT * FROM bout;
        CREATE TEMP TABLE mapping (recipient, donor);
    """)
    names = [list(row[0].split(",")) for row in db.execute("""
        SELECT group_concat(name) FROM (
            SELECT DISTINCT r.season, r.seconds < 400 short, r.name
            FROM rec r JOIN original b ON r.name = b.rec
            ORDER BY r.season, short, r.name
        ) GROUP BY season, short ORDER BY season, short
    """)]
    for seed in SAMPLE:
        rng = Random(seed)
        db.execute("DELETE FROM mapping")
        for group in names:
            if seed == -1:
                donors = group
            else:
                shift = rng.randint(1, len(group) - 1)
                donors = group[shift:] + group[:shift]
            db.executemany("INSERT INTO mapping VALUES (?, ?)", zip(group, donors))
        db.execute("DELETE FROM bout")
        db.execute("""
            INSERT INTO bout SELECT o.season, o.id, m.recipient, o.begin, o.end
            FROM original o JOIN mapping m ON o.rec = m.donor
        """)
        rows = list(db.execute(query))
        certified = [r for r in rows if r[5] == "certified"]

        def numerator(items):
            return sum(abs(row[12] - row[11]) - abs(row[11] - row[10]) for row in items)

        facts = (seed, len(rows), numerator(rows), len(certified), numerator(certified),
                 sum(row[5] == "impossible" for row in rows))
        if facts != expected[seed]:
            raise ValueError(f"Rotation {seed} does not reproduce: {facts}")


def summary(rows):
    quantities = [[], [], []]
    for _, n, total, n_cert, cert, impossible in rows:
        certified = Fraction(cert, 12 * n_cert)
        for group, value in zip(quantities, (
            certified, certified - Fraction(total, 12 * n), Fraction(impossible, n)
        )):
            group.append(value)
    lines = []
    for label, (observed, *values) in zip(
        ("Certified contrast", "Certified minus all", "Impossible share"), quantities
    ):
        ordered = sorted(values)
        # With 400 draws, floor(0.025 * 399) = 9 and ceil(0.975 * 399) = 390.
        lo, hi = ordered[9], ordered[390]
        mean = sum(ordered) / 400
        tail = sum(value <= observed for value in ordered)
        lines.append(f"{label}: observed {float(observed):+.6f}, null mean {float(mean):+.6f}, "
                     f"central 95% [{float(lo):+.6f}, {float(hi):+.6f}], null <= observed {tail}/400")
    return "\n".join(lines) + "\n"


def main():
    folder = Path(__file__).parent
    if len(sys.argv) > 2:
        raise SystemExit("usage: check_null.py [draws.csv]")
    if len(sys.argv) == 2:
        data = Path(sys.argv[1]).read_text(encoding="utf-8-sig")
    else:
        data = subprocess.check_output((sys.executable, "-I", str(folder / "null.py"), "--draws"),
                                       text=True)
    reader = csv.reader(io.StringIO(data))
    next(reader)
    rows = [tuple(map(int, row)) for row in reader]
    if [r[0] for r in rows] != list(range(-1, 400)):
        raise ValueError("Missing or unordered rotation draws")
    check = runpy.run_path(str(folder / "check.py"))
    db = sqlite3.connect(":memory:")
    db.executescript(check["SCHEMA"])
    check["load"](db)
    db.execute("DELETE FROM bout WHERE season = 2023")
    compare(db, check["QUERY"], {r[0]: r for r in rows})
    if summary(rows) != (folder / "null.txt").read_text():
        raise ValueError("Null summary does not reproduce")
    print("SQLite agrees on the observed and seven predetermined rotated inventories.")
    print("All 400 draw totals reproduce the three saved summary lines.")


if __name__ == "__main__":
    main()
