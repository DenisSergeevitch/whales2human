"""Recount via SQLite, and verify ranks from within-pair differences."""
import csv
import gzip
import math
from pathlib import Path
import sqlite3
from statistics import median


def rows(k):
    with open(Path("experiments")/k, encoding="utf8", newline="") as f:
        return list(csv.DictReader(f))


def run():
    db = sqlite3.connect(":memory:")
    db.executescript("""
        CREATE TABLE h(id INTEGER, encounter TEXT, start REAL, stop REAL, delay REAL,
                       field TEXT, n INTEGER, pace REAL, reg REAL, nearby REAL);
        CREATE TABLE v(encounter TEXT, start REAL, stop REAL, delay REAL, number INTEGER,
                       panel INTEGER, sign INTEGER);
        CREATE TABLE p(id INTEGER, sharp REAL);
    """)
    fields = {r["encounter"]: r["field_encounter"] for r in rows("hawaii-codas-encounters.csv")}
    for i, r in enumerate(rows("hawaii-codas.csv")):
        if r["kind"] != "coda" or int(r["clicks"]) not in range(5, 15):
            continue
        g = list(map(float, r["gaps_ms"].split()))
        mean = sum(g)/len(g)
        sd = math.sqrt(sum((x-mean)**2 for x in g)/len(g))
        db.execute("INSERT INTO h VALUES (?,?,?,?,?,?,?,?,?,?)",
                   (i, r["encounter"], r["start"], r["end"], r["delay_ms"], fields[r["encounter"]],
                    r["clicks"], median(g), -sd/mean, r["near"]))
    for panel, ext in enumerate(["", "-second", "-third"]):
        pair = sorted(rows("hawaii-codas-key"+ext+".csv"), key=lambda x: int(x["number"]))
        seq = [sorted(rows("hawaii-codas-judge"+ext+"-"+n+".csv"), key=lambda x: int(x["number"]))
               for n in ("1", "2")]
        for r, x, y in zip(pair, *seq, strict=True):
            assert int(r["number"]) == int(x["number"]) == int(y["number"])
            if not r["class"] == r["kind"] == "coda":
                continue
            if panel < 2 and r["encounter"] == "2017-10-28" and float(r["start"]) >= 77164:
                continue
            votes = x["verdict"]+y["verdict"]
            sign = 1 if set(votes) <= {"C", "B"} else -1 if votes == "NN" else 0
            db.execute("INSERT INTO v VALUES (?,?,?,?,?,?,?)",
                       (r["encounter"], r["start"], r["end"], r["delay_ms"], r["number"], panel, sign))
    db.executemany("INSERT INTO p VALUES (?,?)", [(r["row"], r["quality"])
                   for r in rows("who-clicks/codas-voices.csv")])
    db.executescript("""
        CREATE VIEW detail AS
        SELECT h.*,v.sign,p.sharp FROM h JOIN v USING(encounter,start,stop,delay)
        LEFT JOIN p USING(id);
    """)
    assert db.execute("SELECT count(*),count(distinct id) FROM detail").fetchone() == (255, 255)
    sql = """
        SELECT a.id,b.id,a.reg-b.reg,a.nearby,b.nearby,a.sharp,b.sharp
        FROM detail a JOIN detail b ON a.n=b.n AND a.field=b.field
        WHERE a.sign=1 AND b.sign=-1 AND b.pace BETWEEN .8*a.pace AND 1.2*a.pace
        ORDER BY a.id, max(a.pace/b.pace,b.pace/a.pace), b.id
    """
    seen = set()
    all_pairs, full_pairs = [], []
    for i, j, r, a, b, x, y in db.execute(sql):
        if seen.intersection([i, j]):
            continue
        seen.update([i, j])
        c = r+math.log((1+b)/(1+a))/4
        all_pairs.append([r, c])
        if x is not None and y is not None:
            full_pairs.append([r, c, c+math.log((1+x)/(1+y))/4])
    for panel in (all_pairs, full_pairs):
        assert all(0 not in pair for pair in panel)
        print("pairs", len(panel), "wins", *(sum(d > 0 for d in col) for col in zip(*panel)))
    with gzip.open("experiments/who-clicks/voices.csv.gz", "rt") as f:
        controls = {(int(z["clicks"]), float(z["gap"])*1000) for z in csv.DictReader(f)}
    assert min(b for _, b in controls) > 340 > db.execute("SELECT max(pace) FROM h").fetchone()[0]
    assert not any(db.execute("SELECT count(*) FROM h WHERE n=? AND pace BETWEEN ? AND ?",
                              (n, t/1.2, t/.8)).fetchone()[0] for n, t in controls if n <= 14)
    print("disjoint pace and no count-plus-pace matches")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("assertions required")
    run()
