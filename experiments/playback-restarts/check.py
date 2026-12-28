"""Independent SQL reconstruction for T-3914, using the private transcription."""
import csv
from fractions import Fraction as F
from hashlib import sha256
from pathlib import Path
import sqlite3
import sys

DIGEST = "9adcab96e2e433d7cf52ae71cde56335908dad4ecebfc9ed91f293ba42261e4d"


def database(file):
    if sha256(file.read_bytes()).hexdigest() != DIGEST:
        raise ValueError("Check the spelling and format of the private input")
    db = sqlite3.connect(":memory:")
    db.execute("""CREATE TABLE data (start TEXT PRIMARY KEY, g INTEGER, played INTEGER,
                  stim TEXT, clan TEXT, label TEXT, a INTEGER, b INTEGER, c INTEGER,
                  CHECK((stim=clan)=(label='Y')), CHECK(min(a,b,c)>=0))""")
    with file.open(newline="") as f:
        source = csv.reader(f, delimiter="\t")
        next(source)
        db.executemany("INSERT INTO data VALUES(?,?,?,?,?,?,?,?,?)", source)
    db.execute("""CREATE VIEW bouts AS
        SELECT *,date(start) AS day, stim=clan AS matched,
        strftime('%s',start)-strftime('%s',lag(start) OVER
        (PARTITION BY date(start) ORDER BY start)) AS elapsed FROM data""")
    basics = db.execute("""SELECT count(*),sum(matched),sum(a>0),sum(a>0 and b=0),
                           sum(b>0),sum(b>0 and c=0) FROM bouts""").fetchone()
    print("bouts, matches, earlier active, earlier stops, active, stops", *basics)
    assert basics == (66,45,32,8,31,10)
    return db


def mean(x):
    return sum(x, F(0))/len(x) if x else None


def combine(daily, omit=0):
    groups = {g: mean([s for (h, day), s in daily.items() if h == g])
              for g in sorted(set(k[0] for k in daily)) if g != omit}
    return groups, mean(list(groups.values()))


def contrasts(db, where, outcome, full=False):
    query = f"""SELECT g, day, matched, sum({outcome}), count(*) FROM bouts
                WHERE {where} GROUP BY g, day, matched ORDER BY g, day, matched"""
    rates = {(g,d,m):F(k,n) for g,d,m,k,n in db.execute(query)}
    panel = list(db.execute("SELECT DISTINCT g,day FROM bouts ORDER BY g,day"))
    def diff(g,d,z):
        return rates.get((g,d,1),F(z))-rates.get((g,d,0),F(1-z))
    vals = {(g,d): diff(g,d,0) for g,d in panel if (g,d,1) in rates and (g,d,0) in rates}
    groups, overall = combine(vals)
    if full:
        bounds = [combine({(g,d):diff(g,d,z) for g,d in panel if g <= 3})[1] for z in (0,1)]
        print("three group completion", *bounds)
        for g in (1,2,3):
            print("omit", g, combine(vals, g)[1])
        for name, idx in (("Short", (1,2)), ("Regular", (3,))):
            print(name, mean([groups[g] for g in idx if g in groups]))
    return vals, overall


def run(db):
    crossover = "stim in ('Short','Regular')"
    quiet = crossover+" AND b=0"
    active = crossover+" AND b>0"
    post = "c>0"
    q, raw = contrasts(db, quiet, post, True)
    print("quiet", combine(q))
    print("before", combine(contrasts(db, quiet, "a>0")[0]))
    t, _ = contrasts(db, active, post)
    print("active", combine(t))
    print("interaction on shared dates", combine({k:q[k]-t[k] for k in q if k in t}))
    for label, cond in [("longer quiet",quiet+" AND a=0"),
                        ("no recent listed",quiet+" AND coalesce(elapsed,60)>=60"),
                        ("three codas",quiet+" AND played=3"), ("all quiet","b=0")]:
        print(label, combine(contrasts(db, cond, post)[0]))
    changed = []
    for (stamp,) in db.execute("SELECT start FROM data ORDER BY start").fetchall():
        db.execute("SAVEPOINT change")
        db.execute("UPDATE data SET c=(c=0) WHERE start=?", (stamp,))
        changed.append(contrasts(db, quiet, post)[1])
        db.execute("ROLLBACK TO change")
        db.execute("RELEASE change")
    assert contrasts(db, quiet, post)[1] == raw
    print("one flag", min(changed), max(changed), "modified", sum(x != raw for x in changed))


if __name__ == "__main__":
    run(database(Path(sys.argv[1])))
