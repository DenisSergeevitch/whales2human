"""Reconstruct pairs with SQL and compare every scored forecast to --details."""
import csv
import sqlite3
import sys
from decimal import Decimal
from itertools import accumulate
from statistics import mean

# Use only after score.py has checked both releases.
query = """
WITH candidate AS (
  SELECT b.id b, min(a.id) a
  FROM calls b JOIN calls a ON b.rec=a.rec AND b.id<>a.id
    AND abs(a.t-b.t)<=2500000 AND a.t<=b.t+b.p+b.q
  GROUP BY b.id HAVING count(*)=1
)
SELECT b.rec, a.id AS a, b.id AS b, iif(a.t>b.t,1,-1) s,
       2*b.r-b.p-b.q residual
FROM candidate c JOIN calls b ON c.b=b.id JOIN calls a ON c.a=a.id
WHERE a.role<>b.role AND abs(a.t-b.t)>=100000
  AND b.t+b.p+b.q-a.t>=500000
  AND min(b.p,b.q)>=300000 AND max(b.p,b.q)<=3000000
  AND 5*max(b.p,b.q)<=6*min(b.p,b.q) AND b.r<=5000000
  AND NOT EXISTS (
    SELECT 1 FROM marks m WHERE m.rec=b.rec AND (
      (m.t<=b.t+b.p+b.q AND (
        (m.id<>a.id AND abs(m.t-a.t)<=20000) OR
        (m.id<>b.id AND min(abs(m.t-b.t),abs(m.t-b.t-b.p),
                            abs(m.t-b.t-b.p-b.q))<=20000)
      )) OR (m.id<>b.id AND abs(m.t-b.t-b.p-b.q-b.r)<=20000)
    )
  )
"""


def check(path, tags, detail):
    db = sqlite3.connect(":memory:")
    db.executescript("""
      CREATE TABLE calls(rec, id INTEGER PRIMARY KEY, role, t, p, q, r);
      CREATE TABLE marks(rec, id, t);
      CREATE TABLE split(id INTEGER PRIMARY KEY);
      CREATE INDEX bytime ON marks(rec,t);
    """)
    with open(path, newline="", encoding="utf-8-sig") as raw:
        for i, row in enumerate(csv.DictReader(raw), 2):
            rec = row["REC"]
            if rec[2:6] not in tags:
                continue
            fields = ["TsTo", *(f"ICI{n}" for n in range(1, int(row["nClicks"])))]
            v = [round(Decimal(row[k])*10**7) for k in fields]
            if (len(v) == 5 and all(2000000 <= g <= 3200000 for g in v[1:3])
                    and all(1000000 <= g <= 2000000 for g in v[3:])
                    and 10*sum(v[1:3]) >= 14*sum(v[3:])):
                db.execute("INSERT INTO split VALUES(?)", (i,))
            db.execute("INSERT INTO calls VALUES(?,?,?,?,?,?,?)",
                       [rec, i, row["Whale"], *(v+[None]*3)[:4]])
            db.executemany("INSERT INTO marks VALUES(?,?,?)",
                           ((rec, i, t) for t in accumulate(v)))
    expected = {}
    for line in detail:
        if line.startswith("sw") and line[2:6] in tags:
            rec, a, b, s, p, q, status, *out = line.split()
            if status == "ok":
                expected[rec, int(a), int(b), int(s)] = tuple(map(float, out[-2:]))
    errors = {}
    for rec, a, b, s, d in db.execute(query):
        base, order = abs(d)/20000, abs(d-s*100000)/20000
        loss, gain = expected.pop((rec, a, b, s))
        assert abs(loss-order) < 1e-8 and abs(gain-base+order) < 1e-8
        errors.setdefault(rec[2:6], []).append((base, order, s*d > 0))
    assert not expected
    print(len(errors), "dates,", sum(map(len, errors.values())), "verified")
    for k in range(3):
        print(["M", "order", "fraction toward (equal dates)"][k],
              mean(mean(row[k] for row in day) for day in errors.values()))
    return db


def check_shape(db, reference):
    """Recount from source with SQL, using the existing directed-pair audit."""
    db.execute("CREATE TEMP TABLE ok AS " + query)
    db.execute("""
      CREATE TEMP VIEW clean AS
      SELECT c.*, substr(rec,3,4) day, min(p,q)>=2000000 slow,
             2*r<p+q shorter, 5*r<=2*(p+q) strong
      FROM calls c WHERE min(p,q)>=300000 AND max(p,q)<=3000000
        AND 5*max(p,q)<=6*min(p,q) AND r<=5000000
    """)
    if reference is None:
        reference = db.execute("""
          SELECT day,slow,count(*),sum(shorter),sum(strong) FROM clean c
          WHERE NOT EXISTS (SELECT 1 FROM calls a WHERE a.rec=c.rec
                AND a.id<>c.id AND abs(a.t-c.t)<=2500000)
            AND NOT EXISTS (SELECT 1 FROM marks m WHERE m.rec=c.rec AND m.id<>c.id
                AND min(abs(m.t-c.t),abs(m.t-c.t-p),abs(m.t-c.t-p-q),
                        abs(m.t-c.t-p-q-r))<=20000)
          GROUP BY day,slow
        """).fetchall()
        assert sum(row[2] for row in reference) == 521
    db.execute("CREATE TEMP TABLE refs(day,slow,n,k,h)")
    db.executemany("INSERT INTO refs VALUES(?,?,?,?,?)", reference)
    db.execute("""
      CREATE TEMP VIEW rates AS
      SELECT c.*, (SELECT 1.0*sum(k)/sum(n) FROM refs d
                   WHERE d.day<>c.day AND d.slow=c.slow) u,
                  (SELECT 1.0*sum(h)/sum(n) FROM refs d
                   WHERE d.day<>c.day AND d.slow=c.slow) v
      FROM clean c
    """)
    paired = db.execute("""
      SELECT x.day, x.shorter*y.shorter, x.strong*y.strong, x.u*y.u, x.v*y.v
      FROM ok a JOIN ok b ON a.a=b.b AND b.a=a.b
      JOIN rates x ON x.id=a.b JOIN rates y ON y.id=a.a WHERE a.s=1
    """).fetchall()
    for col in (1,2):
        errors = {}
        for row in paired:
            errors.setdefault(row[0], []).append((row[col]-row[col+2])**2)
        print("SQL pairs, observed, expected, Brier", len(paired),
              sum(r[col] for r in paired), sum(r[col+2] for r in paired),
              mean(map(mean, errors.values())))
    print("SQL day, pairs, earlier, later, both, strong, strong split pairs", db.execute("""
      SELECT x.day, count(*), sum(x.shorter), sum(y.shorter),
             sum(x.shorter*y.shorter), sum(x.strong*y.strong),
             sum(x.strong*y.strong*(x.id IN split)*(y.id IN split))
      FROM ok a JOIN ok b ON a.a=b.b AND b.a=a.b
      JOIN clean x ON x.id=a.b JOIN clean y ON y.id=a.a
      WHERE a.s=1 GROUP BY x.day
    """).fetchall())
    print("SQL early cue N, positives, target shortenings", db.execute("""
      SELECT count(*), sum(a.shorter), sum(b.shorter)
      FROM ok o JOIN clean a ON o.a=a.id JOIN clean b ON o.b=b.id
      WHERE a.t+a.p+a.q+a.r+500000<=b.t+b.p+b.q
      AND NOT EXISTS (SELECT 1 FROM marks m WHERE m.rec=a.rec AND m.id<>a.id
        AND m.t<=b.t+b.p+b.q AND min(abs(m.t-a.t),abs(m.t-a.t-a.p),
        abs(m.t-a.t-a.p-a.q),abs(m.t-a.t-a.p-a.q-a.r))<=20000)
    """).fetchone())
    return reference


if __name__ == "__main__":
    with open(sys.argv[3]) as stream:
        lines = stream.readlines()
    first = check(sys.argv[1], "106a 114b 119b 061b 078a 085a 090a".split(), lines)
    second = check(sys.argv[2], ["103a"], lines)
    if "--shape" in sys.argv[4:]:
        check_shape(second, check_shape(first, None))
