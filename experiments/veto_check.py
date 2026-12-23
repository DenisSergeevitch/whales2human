"""Independent SQL recount in integer tenths of microseconds, after veto.py."""
import csv
import sqlite3
import sys
from decimal import Decimal

db = sqlite3.connect(":memory:")
db.execute("create table calls(id, rec, role, t, x, y)")
with open(sys.argv[1], newline="", encoding="utf8") as f:
    for i, row in enumerate(csv.DictReader(f), 2):
        values = [round(Decimal(row[k])*10**7) for k in ("TsTo", "ICI1", "ICI2")]
        db.execute("insert into calls values (?,?,?,?,?,?)",
                   (i, row["REC"], int(row["Whale"]), *values))

db.executescript("""
create view ordered as
select *, row_number() over (partition by rec order by t,id) as n
from calls where substr(rec,1,6) in
('sw106a','sw114a','sw119a','sw061b','sw078a','sw085a','sw090a');

create temp table checks as
with turns as (
  select b.rec, b.id, b.role, a.role as other, b.n,
         p.y-p.x as d, a.y-a.x as cue, b.x, b.y
  from ordered b join ordered a on a.rec=b.rec and a.n=b.n-1
                 join ordered p on p.rec=b.rec and p.n=b.n-2
  where p.role=b.role and a.role<>b.role and min(a.role,b.role)>0
    and min(a.x,a.y,p.x,p.y,b.x,b.y)>0
    and b.t-a.t between a.x+a.y+1000000 and 50000000
    and a.t-p.t between p.x+p.y+1000000 and 50000000
), errors as (
  select *, abs(x-y)/10000.0 as flat, abs(max(0,2*x+d)-2*y)/20000.0 as own,
         coalesce(lag(cue) over w, last_value(cue) over w) as placebo
  from turns window w as (partition by rec,role,other order by n
                         rows between unbounded preceding and unbounded following)
)
select *, iif(d*cue<0,flat,own) as veto, iif(d*placebo<0,flat,own) as rotated
from errors;
""")
for query in [
    """select substr(rec,1,6),count(distinct rec),count(*),sum(d*cue<0),
       sum(veto<own),sum(veto>own),avg(own),avg(flat),avg(veto),avg(rotated)
       from checks group by 1""",
    "select id,own,veto from checks order by veto-own desc limit 3",
    "select id,own,veto from checks order by veto-own limit 3",
]:
    for result in db.execute(query):
        print(*result)
