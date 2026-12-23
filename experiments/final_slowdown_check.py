"""Second implementation of the T-240 eligibility and outcome counts, written in SQL.

Usage: python3 -I experiments/final_slowdown_check.py PATH/sperm-whale-dialogues.csv
It shares no code with final_slowdown.py. It recounts eligible cue codas and other-voice
starts within 2 s per tag, and must print the same numbers as the main report.
"""
import csv
import sqlite3
import sys

TAGS = "sw106a sw114b sw119a sw061b sw078a sw085a sw090a sw091b sw097a sw100b sw115b sw133b sw134a".split()

db = sqlite3.connect(":memory:")
db.execute("create table c(rowno, rec, tag, role, n, start, fin, maxgap, mingap)")
with open(sys.argv[1], newline="", encoding="utf-8-sig") as f:
    for i, d in enumerate(csv.DictReader(f), 2):
        g = [float(d[f"ICI{k}"]) for k in range(1, int(d["nClicks"]))] or [0.0]
        s = float(d["TsTo"])
        db.execute("insert into c values (?,?,?,?,?,?,?,?,?)",
                   (i, d["REC"], d["REC"][:6], d["Whale"], int(d["nClicks"]), s, s + sum(g), max(g), min(g)))
query = """
with cue as (
  select c.* from c
  where n >= 4 and mingap > 0 and maxgap <= 1.0
    and not exists (select 1 from c o where o.rec = c.rec and o.role <> c.role
                    and ((o.start between c.start and c.fin) or (o.start < c.fin and o.fin > c.fin)))
    and c.fin + 2.0 <= (select max(start) from c o where o.rec = c.rec))
select tag, count(*),
       sum(exists (select 1 from c o where o.rec = cue.rec and o.role <> cue.role
                   and o.start > cue.fin and o.start <= cue.fin + 2.0))
from cue group by tag"""
for tag, n, k in sorted(db.execute(query), key=lambda r: TAGS.index(r[0]) if r[0] in TAGS else 99):
    if tag in TAGS:
        print(f"{tag} eligible {n} other starts {k}")
