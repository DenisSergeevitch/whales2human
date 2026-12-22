"""Independent S01 primary selection: Decimal, direct scans, no model import."""
import csv
import re
import subprocess
import sys
from collections import defaultdict
from decimal import Decimal as D
from pathlib import Path

if len(sys.argv) != 2:
    raise SystemExit("usage: python opening_contour_recount.py path-to-S01")
source = Path(sys.argv[1])
tags = {"106a":"2014-04-16","114b":"2014-04-24","119b":"2014-04-29",
        "061b":"2015-03-02","078a":"2015-03-19","085a":"2015-03-26","090b":"2015-03-31"}
days = {tag[:3]: day for tag,day in tags.items()}
groups, credited = defaultdict(list), defaultdict(list)
ms2 = D(".002")
with source.open(newline="") as f:
    for row, read in enumerate(csv.DictReader(f),2):
        rec = read["REC"]
        tag = rec[2:6]
        if tag[:3] not in days:
            continue
        role = int(read["Whale"])
        gaps = [D(read["ICI"+str(k)]) for k in range(1, int(read["nClicks"]))]
        times = [D(read["TsTo"])]
        for gap in gaps:
            times.append(times[-1]+gap)
        if any(g<=0 for g in gaps):
            role = 0
        if tag in tags:
            groups[rec].append((row,role,times,gaps))
        if role==1:
            credited[tag[:3],len(gaps)].append((tag,gaps))

def opening(c):
    return len(c[3])>=2 and all(D(".02")<=g<=D("1.5") for g in c[3][:2])

chosen = {}
for rec, rows in groups.items():
    rows.sort(key=lambda c:(c[2][0],c[0]))
    tag=rec[2:6]
    def tied(c):
        return sum(x[2][0]==c[2][0] for x in rows)>1
    def conflict(c):
        return any(abs(t-u)<=ms2 for t in c[2][:3] for q in rows
                   if q[0]!=c[0] for u in q[2])
    def duplicate(c):
        return any(t!=tag and max(abs(x-y) for x,y in zip(c[3],g,strict=True))<=ms2
                   for t,g in credited[tag[:3],len(c[3])])
    for i in range(1,len(rows)-1):
        p,a,b=rows[i-1:i+2]
        if (p[1],b[1])!=(1,1) or a[1]<2 or not all(map(opening,(p,a,b))):
            continue
        older=next((x for x in reversed(rows[:i]) if x[1]==a[1]),None)
        if older is None or not opening(older):
            continue
        start,decision,reply=a[2][0],a[2][2],b[2][0]
        if not (D(".10")<=reply-decision<=5 and reply>a[2][-1]
                and start-older[2][0]<=30 and start-p[2][0]<=30
                and older[2][2]<start and p[2][2]<decision):
            continue
        if (any(map(tied,(older,p,a,b))) or any(q[2][-1]>=start for q in rows[:i])
                or conflict(a) or conflict(b) or duplicate(p) or duplicate(b)):
            continue
        cue=(a[3][1]-a[3][0])/sum(a[3][:2])
        outcome=(b[3][1]-b[3][0])/sum(b[3][:2])
        chosen[tuple(x[0] for x in (older,p,a,b))]=(cue,outcome)
script=Path(__file__).with_name("opening_contour.py")
result=subprocess.check_output([sys.executable,"-I",str(script),str(source),"--details","--verify"],text=True)
computed={}
for line in result.split("RUN strict")[0].splitlines():
    m=re.search(r"\((\d+, \d+, \d+, \d+)\) cue=([+\-.\d]+) y=([+\-.\d]+)",line)
    if m:
        rs=tuple(map(int,m[1].split(", ")))
        computed[rs]=(D(m[2]),D(m[3]))
assert chosen.keys()==computed.keys(), (chosen.keys()-computed.keys(),computed.keys()-chosen.keys())
for rows, ab in chosen.items():
    assert all(abs(u-v)<=D(".00000051") for u,v in zip(ab,computed[rows],strict=True)), rows
print(f"Direct Decimal source recount matched {len(chosen)} primary row sets and their contours.")
