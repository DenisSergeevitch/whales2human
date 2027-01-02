"""Post hoc screens and a stress test of the original T-865 rule."""
from collections import defaultdict
import csv
import hashlib
from math import exp
from pathlib import Path
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(1, str(HERE.parent))
import score as m
import lead_placebo as parent


def check_endpoints(rows, duplicate):
    original, _ = m.risks(rows, duplicate, 1, "parent")
    open_both, _ = m.risks(rows, duplicate, 1, "mirrored")
    mirror, _ = m.risks(rows, duplicate, -1, "mirrored")
    assert original.keys()==open_both.keys()
    onsets = {(r.tag,r.start) for r in rows if r.role=="0.0"}
    for name, ids in (("all",set(original)), ("paired", original.keys() & mirror.keys())):
        events = [r for r in rows if r.line in ids]
        counts = [sum((r.tag,r.start+i*m.S) in onsets for r in events) for i in (-1,0,1)]
        changed = np.sum([original[j][1][0,:2]!=open_both[j][1][0,:2] for j in ids],axis=0)
        print(name, len(events), "A at -1,0,+1", *counts, "flags changed", *changed)
    # Endpoints alone, including the case of a tied onset at t.
    for step, expected in [(-1,(False,False)),(0,(True,False)),(1,(False,True))]:
        row = m.Row(1,"test","0.0",step*m.S,3,(m.S//10,)*2)
        assert m.features([row],set(),"parent")(0)[:2]==expected
        assert m.features([row],set(),"mirrored")(0)[:2]==(False,False)


def screens(rows, duplicate):
    def collisions(sign):
        grouped = defaultdict(list)
        for row in rows:
            grouped[row.tag].append(row._replace(start=row.start*sign))
        for seq in grouped.values():
            b = sorted(t for row in seq if row.role=="1.0" for t in row.clicks())
            for row in seq:
                if row.role=="0.0" and m.touching(row,b):
                    yield row.line
    a,b = set(collisions(1)),set(collisions(-1))
    print("A dropped forward, reverse, union",len(a),len(b),len(a|b))
    path = HERE.parents[1]/"tools"/"coda-pairs.csv"
    if hashlib.sha256(path.read_bytes()).hexdigest()!=(
            "61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b"):
        raise ValueError("unexpected T-3074 list")
    revised = set()
    wearer = {r.line for r in rows if r.role=="1.0"}
    with path.open() as f:
        for row in csv.DictReader(f):
            if row["table"]=="S19A":
                lines = {int(row["line"]),int(row["other_line"])}
                if wearer & lines:
                    revised.update(lines)
    print("flags old, revised, added, lost",
          len(duplicate),len(revised),len(revised-duplicate),len(duplicate-revised))
    for label, flags, skip in [("union",duplicate,a|b),
                               ("T-3074",revised,set()),("both",revised,a|b)]:
        f,r = (m.risks(rows,flags,s,"mirrored",skip)[0] for s in (1,-1))
        ids = sorted(f.keys() & r.keys())
        fw,rv = ([d[j][1][:,:2] for j in ids] for d in (f,r))
        assert all(np.array_equal(x[0],y[0,::-1]) for x,y in zip(fw,rv))
        odd = exp((m.contrast(fw)-m.contrast(rv))/2)
        print(label,len(ids),"events",len({f[i][0][:5] for i in ids}),"days",
              f"R={exp(m.contrast(fw+rv,.5)):.6f} odd={odd:.6f}")


def schedule(delay):
    seq = []
    for i in range(1,8):
        p,a = 300+2*i,25+i
        q = p+60+i+delay*100
        for block in range(3+i):
            for role, offsets in [("1.0",[0,p,p+q,2*p+q]),
                                  ("0.0",[p-a,p+a,p+q-a,p+q+a])]:
                for offset in offsets:
                    t = (12000*block + offset)*m.S//100
                    gap = (10+i)*m.S//100
                    seq.append(m.Row(len(seq)+1,f"sw{i:03}a",role,t,3,(gap,gap)))
    return seq


def original(seq, sign):
    # Re-run T-865's own row, comparator, fit, jackknife and decision functions.
    parent_rows = []
    date = {}
    for r in seq:
        date[r.tag] = r.tag[:5]
        row = dict(nClicks="3",Tag=r.tag, Focal=r.role, TsTo=f"{sign*r.start//(m.S//100)/100:.2f}",
                   ICI1=f"{r.gaps[0]/m.S:.2f}",ICI2=f"{r.gaps[1]/m.S:.2f}")
        parent_rows.append(parent.parse_row(r.line,row))
    parent.flag_duplicates(parent_rows,date)
    spans, _ = parent.build_intervals(parent_rows,date)
    tags = {tag:parent.Tag([r for r in parent_rows if r.tag==tag]) for tag in date}
    sets = parent.risk_sets(spans,tags,[(-1,0),(0,1)])
    a,b,*_ = parent.fit(sets,6)
    se = parent.jackknife(sets,date,6,lambda beta: beta[0]-beta[1])
    votes = []
    for t in tags:
        part = [s for s in sets if s[0]==t]
        if len(part)>=10:
            x,y = parent.o_e(part,0)
            z,w = parent.o_e(part,1)
            votes.append(x/y>z/w)
    verdict = parent.decide(len(sets),parent.o_e(sets,0)[1],parent.o_e(sets,1)[1],
                            a-b,se,sum(votes),len(votes))
    return a-b,se,verdict.split()[0]


def stress(delay,sign):
    seq = schedule(delay)
    sets,_ = m.risks(seq,m.flags(seq),sign,"parent")
    days = sorted({tag for tag,_ in sets.values()})
    data = [x for _,x in sets.values()]
    delta = m.contrast(data)
    estimates, votes = [], []
    for day in days:
        part = [x for t,x in sets.values() if t==day]
        other = [x for t,x in sets.values() if t!=day]
        estimates.append(m.contrast(other))
        if len(part)>=10:
            a,b = sum(r[0,:2] for r in part)/sum(r[:,:2].mean(axis=0) for r in part)
            votes.append(a>b)
    se = np.std(estimates)*np.sqrt(len(days)-1)
    lo,hi = delta-1.96*se,delta+1.96*se
    if len(data)<100 or min(sum(r[:,:2].mean(axis=0) for r in data))<15:
        verdict = "evidence"
    elif delta>0 and lo>0 and 2*sum(votes)>=len(votes):
        verdict = "directional"
    elif exp(hi)<1.5 and (lo<=0<=hi or delta<=0):
        verdict = "symmetric"
    else:
        verdict = "inconclusive"
    d,s,v = original(seq,sign)
    assert abs(delta-d)<1e-8 and abs(se-s)<1e-8 and verdict==v
    print("delay",delay,"sign",sign,"n",len(data),m.summary(data),
          f"R={exp(delta):.6f} SE={se:.6f} bounds={exp(lo):.6f}/{exp(hi):.6f}",
          f"votes={sum(votes)}/{len(votes)}",verdict,"agrees with T-865")


if __name__ == "__main__":
    rows = list(m.load(Path(sys.argv[1])))
    duplicate = m.flags(rows)
    check_endpoints(rows,duplicate)
    screens(rows,duplicate)
    for delay in (0,1):
        for sign in (1,-1):
            stress(delay,sign)
