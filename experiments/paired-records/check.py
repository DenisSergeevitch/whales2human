"""Independent recount from TSV data rows, using SQL rather than event headers."""
import sqlite3
import sys
from itertools import combinations
from pathlib import Path

db = sqlite3.connect(":memory:")
for table, file in (("s", "964726.tab"), ("d", "968456.tab")):
    # Use body precision only. Retain no coordinates outside transient memory.
    rows = (Path(sys.argv[1]) / file).read_text(encoding="utf-8").splitlines()
    start = next(i for i, line in enumerate(rows) if line.startswith("Event\tDate/Time"))
    labels = rows[start].split("\t")
    fields = ["Event", "Date/Time", "Latitude", "Longitude", "Spec ID", "Dive no"]
    if table == "s":
        fields += ["DDU [s]", "Dive depth [m]", "Dive no buzzes [#]"]
    else:
        fields.append("DMD [m]")
    indices = [labels.index(x) for x in fields]
    db.execute(f"create table {table}(e,t,x,y,id,n,duration,z real,buzz int)")
    for line in rows[start + 1:]:
        cells = line.split("\t")
        vals = [cells[i] for i in indices]
        db.execute(f"insert into {table} values(?,?,?,?,?,?,?,?,?)",
                   vals if table == "s" else vals[:-1] + [None, vals[-1], None])
    db.execute(f"""create view {table}0 as
                   select e, min(t) t0, date(min(t)) day, x,y,id
                   from {table} group by e,x,y,id""")


def check(query, expected):
    value = db.execute(query).fetchall()
    if value != expected:
        raise ValueError(f"Re-check {query}: unexpected aggregate.")
    print(value)


check("""select count(*),sum(a.id=b.id),sum(a.id=b.id and a.day!=b.day
      and (a.x!=b.x or a.y!=b.y)),sum(a.day=b.day and a.x=b.x and a.y=b.y)
      from s0 a cross join d0 b""", [(132, 10, 6, 6)])
db.execute("""create view matches as select a.e s_event, b.e d_event, a.day day,
           unixepoch(a.t0)-unixepoch(b.t0) dt from s0 a join d0 b using(day,x,y)""")
check("select day,dt from matches order by day",
      [("2018-10-19", -20), ("2019-03-29", 138), ("2019-05-17", -5887),
       ("2019-06-07", 4), ("2019-06-09", 73), ("2019-06-12", 7)])
check("""select count(*),sum(exists(select 1 from s where s.e=m.s_event and s.n=d.n))
      from matches m join d on m.d_event=d.e""", [(57, 56)])
check("""select count(*), count(distinct s.n) from matches m join s on m.s_event=s.e
      join d0 on d0.e=m.d_event where m.day='2019-05-17' and s.t<d0.t0""", [(219, 7)])
check("""select k,count(*) from (select count(*) k from s where duration='30'
      group by e,t) group by k order by k""", [(1, 448), (2, 4585)])
db.execute("""create view peaks as
              select e,cast(n as integer) n,max(z) z from s
              where duration='30' group by e,cast(n as integer)""")
check("""select count(*),sum(p.z>d.z),sum(p.z>d.z+10),sum(p.z>d.z+100),
         round(max(p.z-d.z),2) from matches m join peaks p on m.s_event=p.e
         join d on d.e=m.d_event and p.n=cast(d.n as integer)""",
      [(56, 12, 10, 4, 392.96)])
check("""select count(*),sum(s.buzz),max(s.z) from matches m
         join s on s.e=m.s_event join d0 on d0.e=m.d_event
         where m.day='2019-05-17' and s.t<d0.t0""", [(219, 0, 253.774)])
check("""select min(t) from s where e=(select s_event from matches
         where day='2019-05-17') and duration='30' and n in
         (select n from s u where u.e=s.e and u.duration='30' and u.buzz>0)""",
      [('2019-05-17T16:09:00',)])

# Exhaustive five-dive search for May without dynamic programming.
targets = [z for z, in db.execute("""select z from d where e=(select d_event
            from matches where day='2019-05-17') order by cast(n as integer)""")]
fits = []
for event, day in db.execute("select e,day from s0"):
    order = db.execute("select n,z from peaks where e=? order by n", (event,)).fetchall()
    if len(order) < len(targets):
        continue
    loss, path = min((sum(abs(z-y) for (_, z), y in zip(group, targets))/len(targets),
                      tuple(n for n, _ in group))
                     for group in combinations(order, len(targets)))
    fits.append((round(loss, 3), day, path))
fits.sort()
if (len(fits) != 9 or fits[0] != (3.903, "2019-05-17", (10, 12, 13, 15, 17))
        or fits[1][:2] != (42.866, "2019-03-29")):
    raise ValueError("Unexpected May fit. Review order and depth fields.")
print("May, first and second smallest depth errors", fits[:2])
# Separate manual reading of Guerra et al. Table 1, in minutes from midnight.
a, b = 16*60 + 24, 17*60 + 9
if min(a+408, b+384)-max(a,b) != 363:
    raise ValueError("Check attachment durations")
print("Recount passed. No recipient outcome used.")
