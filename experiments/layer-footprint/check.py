"""Recount independently in SQL. Use elevation alone, then a grid for the nearest cases."""
import csv
import gzip
import sqlite3
from math import acos, cos, degrees, radians, sin
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent / "whale-minutes"


def load(db, name, columns):
    db.execute(f"CREATE TABLE {name} ({columns})")
    names = [c.split()[0] for c in columns.split(",")]
    insert = f"INSERT INTO {name} VALUES ({','.join('?' for _ in names)})"
    files = [BASE / "days.csv"] if name == "days" else sorted((BASE / name).glob("*.csv.gz"))
    for path in files:
        site = path.name.split(".")[0]
        if name != "days" and site[:3] not in ("HAT", "VAC", "JAX"):
            continue
        with (gzip.open(path, "rt") if name != "days" else path.open()) as f:
            db.executemany(insert, ([row.get(k, site) or None for k in names] for row in csv.DictReader(f)))


def grid(angles):
    # Lower bound from elevation alone. Upper bound from a 0.01 degree sweep.
    lower = max(abs(75-h) for h, _ in angles)
    rays = [(sin(radians(h))*sin(radians(75)), cos(radians(h))*cos(radians(75)), radians(b))
            for h, b in angles]
    best = max(min(p + q*cos(x-b) for p, q, b in rays) for x in map(radians, (i/100 for i in range(36000))))
    return lower, degrees(acos(min(1, best)))


def check():
    db = sqlite3.connect(":memory:")
    load(db, "minutes", "recorder,recording,whale INT,minute INT,clicks INT,interval REAL,height REAL,bearing REAL")
    load(db, "whales", "recorder,recording,whale INT,steady INT,uneven REAL,interval REAL,low REAL")
    load(db, "recordings", "recorder,recording,seconds INT,fit REAL")
    load(db, "days", "recorder,day,kind")
    db.executescript("""
    CREATE TEMP TABLE pairs AS
    SELECT recorder, recording, minute, a.whale i, b.whale j,
           a.height h, b.height g, a.bearing x, b.bearing y,
           a.interval*b.interval p
    FROM minutes a JOIN minutes b USING(recorder, recording, minute)
    WHERE a.whale < b.whale AND a.clicks>0 AND b.clicks>0;
    CREATE TEMP TABLE repeated AS
    SELECT a.*, b.h hh, b.g gg, b.x xx, b.y yy, b.p pp
    FROM pairs a JOIN pairs b USING(recorder, recording, i, j)
    WHERE a.minute=b.minute+1;
    CREATE TEMP TABLE pace AS SELECT * FROM repeated WHERE p IS NOT NULL AND pp IS NOT NULL;
    CREATE TEMP TABLE good AS
    SELECT a.* FROM pace a JOIN days d USING(recorder)
    JOIN recordings r USING(recorder, recording)
    JOIN whales u USING(recorder, recording) JOIN whales v USING(recorder, recording)
    WHERE day=substr(recording,1,8) AND kind='sperm' AND u.whale=i AND v.whale=j
    AND fit>=70 AND seconds>=60*(minute+1)
    AND u.steady>=60 AND v.steady>=60 AND min(u.uneven,v.uneven)>=0.5 AND max(u.uneven,v.uneven)<10
    AND recorder NOT IN ('HAT2018-381','VAC2019-510')
    AND (recorder!='VAC2018-510' OR
        (u.low+v.low+u.interval+v.interval IS NOT NULL
         AND (u.low<0.9 OR u.interval<1.4) AND (v.low<0.9 OR v.interval<1.4)
         AND recording<'20190711T134700Z'))
    AND (recorder!='VAC2018-506' OR recording<'20180626T213000Z');
    """)
    # Verify no ambiguity at the two cutoffs before using the simpler start comparison.
    from datetime import datetime, timedelta
    for site, stop in [('VAC2018-510', '20190711T134700Z'), ('VAC2018-506', '20180626T213000Z')]:
        for stamp, length in db.execute("SELECT recording, seconds FROM recordings WHERE recorder=?", (site,)):
            start = datetime.strptime(stamp, "%Y%m%dT%H%M%SZ")
            if stamp < stop <= (start+timedelta(seconds=length)).strftime("%Y%m%dT%H%M%SZ"):
                assert not db.execute("SELECT 1 FROM pace WHERE recorder=? AND recording=?", (site,stamp)).fetchone()
    for table in ("pairs", "repeated", "pace", "good"):
        fields = "h,x,g,y" if table == "pairs" else "h,x,g,y,hh,xx,gg,yy"
        values = list(db.execute(f"SELECT {fields} FROM {table}"))
        points = [list(zip(v[::2], v[1::2])) for v in values]
        ceiling = max(min(h for h, _ in obs) for obs in points)
        assert ceiling < 69
        best = min(grid(obs)[1] for obs in points if min(h for h, _ in obs) == ceiling)
        assert abs(best - (75-ceiling)) < 1e-6
        relaxed = sum(all(abs(h)>=39 for h, _ in obs) for obs in points)
        print(table, len(values), "fit 0, relaxed", relaxed, "best radius", round(best, 5))
    times = list(db.execute("""SELECT recorder, recording, minute FROM pace WHERE recorder!='JAX2020-495'"""))
    for shift in (0, 30):
        matches = []
        for site, stamp, m in times:
            t = datetime.strptime(stamp, "%Y%m%dT%H%M%SZ") + timedelta(minutes=m-1)
            phase = shift if site.startswith(("HAT2017","JAX2017")) else shift+47
            if (t - timedelta(minutes=phase)).strftime("%M%S") <= "1000":
                matches.append((site, stamp, m))
        print("shift", shift, len(matches), "of", len(times))
        if not shift:
            for entry in matches:
                print(*entry)


if __name__ == "__main__":
    check()
