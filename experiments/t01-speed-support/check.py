"""Independent SQL aggregation of #172. Run after audit.py verifies the input."""
import csv
import sqlite3

db = sqlite3.connect(":memory:")
db.execute("create table cues(d,t,id integer,rec,w,f integer,o integer,x integer,"
           "y integer,down,away,v real)")
with open("experiments/t01-listener-events.csv") as source:
    data = csv.reader(source)
    next(data)
    db.executemany("insert into cues values(?,?,?,?,?,?,?,?,?,?,?,?)", data)
db.execute("create view kept as select * from cues where o=0 and x=0")
assert db.execute("select count(*),sum(f),sum(y),sum(f*y) from kept").fetchone() == (319,58,5,0)
for pool, omit, expected in [(0,0,(4,2,0)), (1,0,(4,2,2)), (0,923,(2,0,0))]:
    result = db.execute("""
        with ranges as (
          select a.id,a.v,min(b.v) lo,max(b.v) hi
          from kept a left join kept b
          on a.d=b.d and a.t=b.t and a.rec=b.rec and a.down=b.down
          and (? or a.w=b.w) and b.f=1 and b.y=0 and b.id<>?
          where a.y=1 and a.f=0 group by a.id
        )
        select count(hi),sum(hi>=v),sum(v between lo and hi) from ranges
    """, (pool,omit)).fetchone()
    print(pool, omit, result)
    assert result == expected
print(db.execute("""
    select f,count(*),max(v),sum(v >= (select min(v) from kept where y=1))
    from kept where y=0 and (d,t,rec,w,down) in
    (select d,t,rec,w,down from kept where y=1) group by f
""").fetchall())
