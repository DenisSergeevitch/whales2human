"""Rebuild the split, thresholds and paired recoveries with SQLite."""
import csv
import hashlib
import sqlite3
import sys
from pathlib import Path

db = sqlite3.connect(":memory:")
for filename, digest in (
    ("pieces", "a75f130ea2ed69a1aa52f605a4ada568b666a3b614e418c336fe28cb36294b74"),
    ("finds", "b7f5b7593db78052f08254b02c635fb940536c4b579b88bcc839d377c579e366"),
    ("trials", "4d76374effacab53130f3bc12150f9845ed89cf53a328a6888487cf2c8e8dae4"),
):
    content = (Path(sys.argv[1]) / (filename + ".csv")).read_bytes()
    assert hashlib.sha256(content).hexdigest() == digest
    rows = csv.reader(content.decode().splitlines())
    fields = next(rows)
    db.execute(f'CREATE TABLE {filename} ({",".join(fields)})')
    db.executemany(f'INSERT INTO {filename} VALUES ({",".join("?" for _ in fields)})', rows)

db.executescript("""
CREATE TABLE files AS
SELECT recorder, recording, COUNT(DISTINCT round) AS copies
FROM pieces GROUP BY recorder, recording;
CREATE TABLE p AS
SELECT pieces.*, files.rowid AS file, files.copies
FROM pieces JOIN files USING (recorder, recording);
CREATE UNIQUE INDEX idx ON p(piece);
CREATE INDEX f ON finds(piece);
CREATE INDEX t ON trials(piece);
""")


def run(r, train=2, omit=0, sea=""):
    """One round. File keys never reused across the two groups."""
    args = dict(r=r, m=train, o=omit, s=sea)
    n, = db.execute("""
    SELECT CAST(SUM(seconds)/360 AS INTEGER)
    FROM p WHERE round=:r AND copies=:m AND file!=:o AND hunting='1'""", args).fetchone()
    for method in ("first", "both"):
        args["method"] = method
        args["n"] = n
        cut, = db.execute("""
        SELECT CAST(score AS REAL) FROM finds JOIN p USING (piece)
        WHERE round=:r AND method=:method AND copies=:m AND hunting='1' AND file!=:o
        ORDER BY CAST(score AS REAL) DESC LIMIT 1 OFFSET :n""", args).fetchone()
        args[method] = cut
        floors = db.execute("""
        SELECT MIN(CAST(score AS REAL)) FROM finds JOIN p USING(piece)
        WHERE round=:r AND method=:method GROUP BY sea""", args).fetchall()
        assert len(floors) == 2 and all(v <= cut for v, in floors)

    mask = "round=:r AND copies=1 AND file!=:o AND (:s='' OR sea=:s)"
    hours, = db.execute(f"SELECT SUM(seconds)/3600 FROM p WHERE hunting='1' AND {mask}",
                         args).fetchone()
    a, b = db.execute(f"""
    SELECT SUM(method='first' AND CAST(score AS REAL)>:first),
           SUM(method='both' AND CAST(score AS REAL)>:both)
    FROM p JOIN finds USING(piece) WHERE hunting='1' AND {mask}""", args).fetchone()
    # Give each unique real call and each hidden trial one vote.
    paired = db.execute(f"""
    WITH cases AS (
      SELECT what, CASE WHEN what='hidden' THEN trials.rowid ELSE call END AS unit,
             first!='' AND CAST(first AS REAL)>:first AS x,
             both!='' AND CAST(both AS REAL)>:both AS y
      FROM p JOIN trials USING(piece) WHERE {mask}
      AND (what='real' OR CAST(level_db AS REAL)>=22)
    ), rate AS (
      SELECT what, unit, AVG(y-x) AS delta,
             AVG(y AND NOT x) AS gain, AVG(x AND NOT y) AS loss
      FROM cases GROUP BY what, unit
    )
    SELECT COUNT(*), 100*AVG(delta), SUM(gain), SUM(loss)
    FROM rate GROUP BY what ORDER BY what""", args).fetchall()
    return ((b-a)/hours, paired[0][1], paired[1][1]), (a, b, *paired)


report = (Path(__file__).resolve().parent / "result.txt").read_text()
for r in ("1", "2"):
    section = report.split("round " + r)[1].split("round")[0].splitlines()
    for group in ("exclusive", "gulf", "pacific", "recalibrated"):
        sea = group if group in ("gulf", "pacific") else ""
        d, records = run(r, train=1 if group == "recalibrated" else 2, sea=sea)
        start = next(i for i, ln in enumerate(section) if ln.startswith(group))
        assert list(map(int, section[start+1].split()[3:5])) == list(records[:2])
        for j in range(3):
            line = section[start+1+j]
            assert f"change {d[j]:.6f}" in line
            if j:
                n, _, wins, losses = records[1+j]
                assert n == int(line.split()[1])
                assert list(map(float, line.split()[-2:])) == [wins, losses]
    for m, title in ((2, "calibrator"), (1, "exclusive")):
        changes = [run(r, omit=f)[0] for f, in db.execute(
            "SELECT DISTINCT file FROM p WHERE copies=? AND round=?", (m, r))]
        successes = sum(x <= 0 and y > 0 and z > 0 for x, y, z in changes)
        start = next(i for i, ln in enumerate(section) if ln.startswith("omit " + title))
        assert section[start].endswith(f"{len(changes)} / {len(changes)} pass {successes}")
        for i, column in enumerate(zip(*changes)):
            assert section[start+i+1].endswith(f"{min(column):.6f} {max(column):.6f}")
    print("round", r, "primary, seas, recalibration and omission summaries agree")
