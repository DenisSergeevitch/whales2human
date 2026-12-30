"""Independently count passage membership and recompute the audit in SQLite."""

import csv
import hashlib
from fractions import Fraction
from subprocess import check_output
import sqlite3


def scale(count):
    whole, fractional = count.split(".")
    if len(fractional) != 4:
        raise ValueError("Expected the four-decimal export")
    return 10_000 * int(whole) + int(fractional)


def main():
    blob = "710aca247e4539ff1822c58d43e996a1984c9943"
    data = check_output(["git", "cat-file", "blob", blob])
    if hashlib.sha256(data).hexdigest() != (
        "c081b667b1fd91f31209f56d4b1f687256a60271d04ce5fa19939108735ce115"
    ):
        raise ValueError("Wrong input digest")
    db = sqlite3.connect(":memory:")
    db.execute("""
        CREATE TABLE rows (
            recording TEXT, direction TEXT CHECK (direction IN ('after', 'before')),
            stamp TEXT, week INTEGER, observed INTEGER, expected INTEGER,
            PRIMARY KEY (recording, stamp, direction)
        )
    """)
    header, *lines = csv.reader(data.decode("ascii").splitlines())
    assert header == ["recording", "direction", "closest_approach", "week", "observed", "expected"]
    db.executemany("INSERT INTO rows VALUES (?, ?, ?, ?, ?, ?)", (
        (recording, direction, stamp, int(week), scale(observed), scale(expected))
        for recording, direction, stamp, week, observed, expected in lines
    ))
    invalid, = db.execute("""
        SELECT count(*) FROM rows
        WHERE CAST(strftime('%s', stamp) AS INTEGER) / 604800 != week
           OR CAST(strftime('%M', stamp) AS INTEGER) % 5 != 0
           OR observed < 0 OR expected < 0
    """).fetchone()
    assert invalid == 0

    after, before = db.execute("""
        SELECT count(*), sum(observed), sum(expected) FROM rows
        GROUP BY direction ORDER BY direction
    """).fetchall()
    assert (after[0], before[0]) == (757, 775)
    paired, pa, qa, pb, qb = db.execute("""
        SELECT count(*), sum(a.observed), sum(a.expected), sum(b.observed), sum(b.expected)
        FROM rows a JOIN rows b USING (recording, stamp, week)
        WHERE a.direction = 'after' AND b.direction = 'before'
    """).fetchone()
    weeks, = db.execute("SELECT count(DISTINCT week) FROM rows").fetchone()
    full = Fraction(before[1], before[2]) - Fraction(after[1], after[2])
    same = Fraction(pb, qb) - Fraction(pa, qa)
    common = Fraction(2 * (qa - pa - qb + pb), qa + qb)
    assert full == (full - same) + (same - common) + common
    print(f"All: {after[0] + before[0] - paired} passages, {weeks} weeks, "
          f"{paired} paired, {after[0] - paired} after-only, {before[0] - paired} before-only")
    print("Point: " + ", ".join(
        f"{name} {float(value) * 100:+.3f} pp" for name, value in (
            ("D", full), ("C", same), ("P", common),
            ("membership", full - same), ("normalization", same - common)
        )
    ))


if __name__ == "__main__":
    main()
