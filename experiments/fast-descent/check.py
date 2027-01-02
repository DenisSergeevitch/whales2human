"""Recompute the accepted lots and all best-case shares with SQLite."""
import csv
import hashlib
import re
import sqlite3
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent / "deep-callers"
CAT = Path(sys.argv[1])
docs = "\n".join((HERE / s).read_text() for s in ("plan.md", "inputs.md"))
digests = dict(re.findall(r"\| (\S+\.csv) \| ([a-f0-9]{64}) \|", docs))
assert len(digests) == 10


def table(path, name):
    data = (path / name).read_bytes()
    assert hashlib.sha256(data).hexdigest() == digests[name]
    return csv.DictReader(data.decode().splitlines())


def click5(start, gaps_ms):
    # Convert the first five mark times to units of 0.1 ms.
    return [round((float(start)*1000 + sum(map(float, gaps_ms[:k])))*10) for k in range(5)]


def replay(prefix):
    con = sqlite3.connect(":memory:")
    con.executescript("""
    CREATE TABLE old(i, rec, file, k, clock, fast, lottery, audible, t0, t1, t2, t3, t4);
    CREATE TABLE cat(id, rec, file, grade, t0, t1, t2, t3, t4);
    CREATE TABLE eye(k PRIMARY KEY, verdict);
    CREATE TABLE way(k PRIMARY KEY, direction);
    """)
    for i, r in enumerate(table(SOURCE, prefix+"whole.csv"), 2):
        key = r["file"]+"@"+format(float(r["start"]), ".4f")
        loud = int(r["loud"]) >= max(4, int(r["clicks"])*.8)
        yes = (r["clutter"] not in {"", "None"} and float(r["clutter"]) <= -24
               and (loud or (float(r["open"]) >= .5 and r["ms"] not in {"", "None"}
                             and float(r["rise"]) >= 5
                             and float(r["db"]) >= 4+float(r["clutter"]))))
        con.execute("INSERT INTO old VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?)",
                    (i, r["deployment"], r["file"], key, float(r["clock"]),
                     r["kind"] == "fast", hashlib.sha256(key.encode()).hexdigest(),
                     yes, *click5(r["start"], r["gaps"].split())))
    for name in ("left-out-pacific.csv", "codas-pacific.csv"):
        for c in table(CAT, name):
            if int(c["nClicks"]) >= 5:
                gaps = [float(c[f"ICI{i}"])*1000 for i in range(1, 5)]
                con.execute("INSERT INTO cat VALUES(?,?,?,?,?,?,?,?,?)",
                            (c["coda"], c["recorder"], c["recording"], c["grade"],
                             *click5(c["start_s"], gaps)))
    for name in ("looks.csv", "whole-looks.csv"):
        con.executemany("INSERT OR REPLACE INTO eye VALUES(?,?)",
                        [(r["call"], r["eye"]) for r in table(SOURCE, prefix+name) if r["eye"]])
    con.executemany("INSERT INTO way VALUES(?,?)", [(r["call"], r["way"])
                    for r in table(SOURCE, prefix+"whole-ways.csv")])
    rows = list(con.execute("""
      WITH delta AS (
        SELECT *, clock - lag(clock) OVER (PARTITION BY rec ORDER BY clock,i) AS dt FROM old
      ), groups_ AS (
        SELECT *, SUM(dt IS NULL OR dt >= 21600) OVER (ORDER BY rec,clock,i)-1 AS enc FROM delta
      ), lots AS (
        SELECT *, ROW_NUMBER() OVER (PARTITION BY enc, fast ORDER BY lottery) AS rank
        FROM groups_ JOIN way USING(k) WHERE audible AND direction IN ('up','down','level')
      ), aligned AS (
        SELECT i, id, grade, cat.t4-cat.t0 AS span, COUNT(*) OVER (PARTITION BY i) AS left_n,
               COUNT(*) OVER (PARTITION BY id) AS right_n
        FROM old JOIN cat USING(rec,file)
        WHERE abs(old.t0-cat.t0)<40 AND abs(old.t1-cat.t1)<40 AND abs(old.t2-cat.t2)<40
          AND abs(old.t3-cat.t3)<40 AND abs(old.t4-cat.t4)<40
      )
      SELECT i, enc, fast, direction='down', id IS NOT NULL
      FROM lots JOIN eye USING(k) LEFT JOIN (
          SELECT * FROM aligned WHERE left_n=1 AND right_n=1 AND grade='clear' AND span<5000
      ) USING(i)
      WHERE rank <= 5 AND verdict='call'
    """))
    log = (HERE / "result.txt").read_text().split("version " + (prefix or "original"))[1]
    log = log.split("version")[0].splitlines()
    n = sum(f for i, e, f, d, keep in rows)
    assert (n, len(rows)-n) == (48 if prefix else 49, 45)
    for kind, target in [(1, 9), (0, 8 if prefix else 7)]:
        assert sum(d for i, e, f, d, keep in rows if f == kind) == target
    frame = sorted({e for i, e, f, d, keep in rows})
    fast = [(i, e, d, keep) for i, e, f, d, keep in rows if f]
    for title, ids in (("mandatory", [i for i, e, d, k in fast if k]),
                       ("upper", [i for i, e, d, k in fast if k or d])):
        assert title + " " + " ".join(map(str, sorted(ids))) in log
    for omit in [None]+frame:
        core = [d for i, e, d, k in fast if e != omit and k]
        avail = [d for i, e, d, k in fast if e != omit and not k]
        # For fixed retained count, fill the free slots with positives first.
        options = [core+sorted(avail, reverse=True)[:k] for k in range(len(avail)+1)]
        best = max((q for q in options if q), key=lambda v: (sum(v)/len(v), len(v)))
        line = next(x for x in log if x.startswith(f"omit {omit} "))
        assert list(map(int, line.split()[2:4])) == [sum(best), len(best)]
    # Independent polynomial calculation. Each score lies in [-10,5]. Use
    # radix B exceeding the entire sample space so that powers add without
    # carries. The shift by +10 gives a polynomial with no negative powers.
    total = len(frame)**len(frame)
    B = total+1
    scores = [[3*d-2 for i, e, d, k in fast if (d or k) and e == enc] for enc in frame]
    zeros = scores.count([])**len(frame)
    power = sum(B**(10+sum(v)) for v in scores)**len(frame)
    good = (power // B**(10*len(frame))) % (B-1)
    assert 0 < good < total
    assert any(f"size {total} empty {zeros} reaching two thirds {good-zeros} " in x
               for x in log)
    print(prefix or "original", "agrees on support,", len(frame)+1, "maxima and tail")


replay("")
replay("mended/")
