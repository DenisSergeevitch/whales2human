"""Independent recount using SQLite lag and direct prefix queries."""

import csv
import hashlib
import sqlite3
import sys
from pathlib import Path

path = Path(sys.argv[1])
if (
    hashlib.sha256(path.read_bytes()).hexdigest()
    != "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
):
    raise ValueError("Wrong S19A release")
db = sqlite3.connect(":memory:")
db.row_factory = sqlite3.Row
db.execute("create table marks(tag,rec,bout,role,b integer,t real,e real,f,id,day)")
with path.open(encoding="utf-8") as file:
    for r in csv.DictReader(file):
        d, m, y = r["Date"].split("-")
        day = y + {"מרץ": "03", "מאי": "05"}.get(m, m) + d
        db.execute(
            "insert into marks values(?,?,?,?,?,?,?+?,?,?,?)",
            (
                r["Tag"],
                r["REC"],
                r["Bout"],
                r["Whale"],
                r["Focal"],
                r["TsTo"],
                r["TsTo"],
                r["Duration"],
                r["guy_coda_type"].strip(),
                r["IDN"],
                day,
            ),
        )

db.executescript("""
create view ordered as
select *, rowid as i, lag(rowid) over (partition by rec order by t,e,rowid) as prev
from marks;
create temp table cases as
with own as (
 select i, count(*) over hist as n,group_concat(f,'|') over hist as recent,
        lag(id) over hist as lastid
 from ordered where b=1 and f<>''
 window hist as (partition by rec order by t,e,i rows between 5 preceding and 1 preceding)
)
select a.*,x.f as answer,x.t as ret,x.bout as retbout,own.lastid,own.recent
from ordered x join ordered a on x.prev=a.i join own on x.i=own.i
where a.b=0 and a.f<>'' and x.t-a.e between 0 and 10 and own.n>=2
and instr('|'||own.recent||'|','|'||a.f||'|')=0;

create temp view prefix as
select c.i,m.rowid as j,m.t,m.e,m.f,m.b,m.bout=c.bout and m.tag=c.tag as here,
       m.tag=c.tag as on_tag,m.b=0 and m.role<>c.role as third
from cases c join marks m on
(m.tag=c.tag and m.e<c.t) or (m.day<c.day and m.id=c.lastid and c.lastid not in ('0','9999',''))
where m.f<>'';
create temp table evidence as
select c.*,
(select count(*) from prefix p where p.i=c.i and b=1 and on_tag) as depth,
(select count(*) from prefix p where p.i=c.i and b=1 and p.f=c.f) as known,
(select count(*) from prefix p where p.i=c.i and here and third and p.f=c.f) as outside,
(select third from prefix p where p.i=c.i and here and p.f=c.f order by t,e,j limit 1) as first_c
from cases c;
""")
print("date, B same/total on tag, B same/total earlier dates, C count, first leads (s)")
for c in db.execute("select * from evidence where f=answer order by day,tag,ret"):
    old, older_total = db.execute(
        """select coalesce(sum(f=?),0),count(*) from prefix
           where i=? and b=1 and not on_tag""",
        (c["f"], c["i"]),
    ).fetchone()
    leads = db.execute(
        """select case when b=1 then 'B' when third then 'C' else 'A' end as label,
                  round(? - min(t),2)
           from prefix where i=? and f=? and here group by label order by min(t)""",
        (c["t"], c["i"], c["f"]),
    )
    print(
        c["day"],
        c["known"] - old,
        c["depth"],
        old,
        older_total,
        c["outside"],
        dict(leads),
    )
print("cases, hits, prior B, prior C, C first, both, hits with either")
print(
    *db.execute("""
select count(*),sum(f=answer),sum(known>0),sum(outside>0),sum(first_c),
sum(known>0 and outside>0),sum(f=answer and known+outside>0) from evidence
""").fetchone()
)

pairs = hits = controls = hidden = recovered = 0
score = 0.0
for c in db.execute("select * from evidence"):
    past = db.execute(
        "select * from prefix where i=? order by t,e,j", (c["i"],)
    ).fetchall()
    own = [p["f"] for p in past if p["on_tag"] and p["b"] == 1]
    if len(own) > 5:
        controls += 1
        if own[-1] not in own[-6:-1]:
            hidden += 1
            recovered += own[-1] in own[:-6]
    recent = db.execute(
        "select e from marks where rec=? and b=1 and f<>'' and t<? order by t desc,e desc,rowid desc limit 5",
        (c["rec"], c["ret"]),
    ).fetchall()
    if c["bout"] != c["retbout"] or max(r[0] for r in recent) >= c["t"]:
        continue
    forms = {p["f"]: p["third"] for p in reversed(past) if p["here"]}
    rivals = []
    for f, third in forms.items():
        n = sum(p["b"] == 1 and p["f"] == f for p in past)
        if (
            third
            and f != c["f"]
            and f not in c["recent"].split("|")
            and min(2, n) == min(2, c["known"])
        ):
            rivals.append(f)
    if rivals:
        pairs += 1
        hits += c["f"] == c["answer"]
        score += int(c["answer"] in rivals) / len(rivals)
print("control", controls, hidden, recovered)
print("comparisons, A, C", pairs, hits, score)
