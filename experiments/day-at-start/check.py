"""Independent review of strict admission. No generated classification files."""
import csv
import gzip
import hashlib
import sqlite3
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = HERE.parent / "whale-minutes"


def rows(name):
    path = DATA / name
    with (gzip.open(path, "rt") if name.endswith(".gz") else path.open()) as f:
        yield from csv.DictReader(f)


def main():
    for entry in (HERE / "inputs.sha256").read_text().splitlines():
        expected, name = entry.split()
        if hashlib.sha256((DATA / name).read_bytes()).hexdigest() != expected:
            raise ValueError(name)

    db = sqlite3.connect(":memory:")
    db.executescript("""
        CREATE TABLE lengths (r, stamp, seconds INTEGER, PRIMARY KEY (r,stamp));
        CREATE TABLE tracks (r, stamp, clear INTEGER, rate INTEGER);
    """)
    for info in rows("recorders.csv"):
        r = info["recorder"]
        db.executemany("INSERT INTO lengths VALUES (?,?,?)", (
            (r, x["recording"], int(x["seconds"]))
            for x in rows(f"recordings/{r}.csv.gz")))
        db.executemany("INSERT INTO tracks VALUES (?,?,?,?)", (
            (r, x["recording"], int(bool(x["pulses"])), int(info["samples_per_s"]))
            for x in rows(f"whales/{r}.csv.gz")))

    # Integer margin per file. Summing file margins gives the daily decision.
    db.executescript("""
        CREATE TABLE files AS
        SELECT r, stamp, substr(stamp,1,8) AS day, rate,
               3600*substr(stamp,10,2)+60*substr(stamp,12,2)+substr(stamp,14,2) AS s,
               seconds, count(*) AS n, 20*sum(clear)-3*count(*) AS margin
        FROM tracks JOIN lengths USING (r, stamp)
        GROUP BY r, stamp;
        CREATE INDEX byday ON files(r,day);
    """)
    assert db.execute("SELECT sum(n) FROM files").fetchone() == db.execute(
        "SELECT count(*) FROM tracks").fetchone()
    for name, test in [
        ("P", "b.s+b.seconds < a.s"),
        ("P60", "b.s+b.seconds+60 <= a.s"),
        ("P20", "b.s+b.seconds < a.s AND b.s+1200 <= a.s"),
        ("PH", "b.s+b.seconds < a.s AND b.s+1200 <= a.s AND b.s/3600 < a.s/3600"),
    ]:
        # The missing past gives NULL. An empty past cannot pass the WHERE test.
        counts = db.execute(f"""
            WITH census AS (
                SELECT a.r, a.stamp, a.day, a.margin AS here, a.n AS size,
                       sum(b.margin) AS whole,
                       sum(b.margin) FILTER (WHERE {test}) AS past
                FROM files AS a JOIN files AS b USING (r,day)
                WHERE a.rate=16000
                GROUP BY a.r,a.stamp
            )
            SELECT count(*), sum(past<0), sum((past<0)*size),
                   count(DISTINCT CASE WHEN past<0 THEN r||'/'||day END),
                   sum(past<0 AND whole-here>=0 AND past+here>=0)
            FROM census WHERE whole>=0 AND past IS NOT NULL
        """).fetchone()
        print(name, *counts)


if __name__ == "__main__":
    main()
