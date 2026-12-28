"""Recount confirmed overlap views and enumerate exact two-way splits."""
from collections import Counter, defaultdict
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from itertools import combinations
from pathlib import Path
from runpy import run_path
import csv
import sys

HERE = Path(__file__).resolve().parent
M = run_path(str(HERE.parent/"hear-overlap-crossview/run.py"))


def views(path):
    assert not M["DUPFIX"]
    _,rows,_ = M["load"](path)
    confirmed = defaultdict(set)
    roles = {}
    for role in ("DEV","HELD"):
        for a,b in M[role]:
            offset = M["offset"](rows,a,b)[0]
            for tag,ref,delay in ((a,b,offset),(b,a,-offset)):
                roles[tag] = role
                answers = M["outcomes"](rows,tag,ref,delay)
                confirmed[tag].update(k for k,v in answers.items() if v=="same")
    for tag in sorted(roles):
        for cluster in M["clusters"](rows,tag):
            keys = cluster["rows"]
            if not confirmed[tag].issuperset(keys) or any(rows[k]["maxici"]>1 for k in keys):
                continue
            if M["ctype"](rows,cluster)=="overlapping":
                yield roles[tag],tag[:-1],cluster,rows


def score(times,pulses,truth):
    n = len(times)
    def loss(group):
        vals = sorted(pulses[i] for i in group)
        mid = vals[(len(vals)-1)//2]
        pulse = sum(abs(v-mid) for v in vals)
        timing = sum(abs(times[i]+times[k]-2*times[j]) for i,j,k in zip(group,group[1:],group[2:]))
        return pulse,timing

    opt = [None,None]
    for size in range(3,n-2):
        for tail in combinations(range(1,n),size-1):
            first = (0,*tail)
            second = tuple(i for i in range(1,n) if i not in first)
            if second[0]>=first[-1]:
                continue
            for k,(u,v) in enumerate(zip(loss(first),loss(second))):
                if opt[k] is None or u+v<opt[k][0]:
                    opt[k] = (u+v,"right" if frozenset(first) in truth else "wrong")
                elif u+v==opt[k][0]:
                    opt[k] = (u+v,"hold")
    return [v[1] for v in opt]


def replay(path):
    with path.open(encoding="utf-8-sig",newline="") as f:
        raw = list(csv.DictReader(f))
    counts = defaultdict(Counter)
    for role,day,c,rows in views(path):
        tally = counts[role,day]
        tally["confirmed"] += 1
        if len(c["rows"])!=2:
            tally["other_rows"] += 1
            continue
        if len(c["t"])>16:
            tally["long"] += 1
            continue
        marks = sorted((round(float(t)*1000000),k,j) for k in c["rows"]
                       for j,t in enumerate(rows[k]["clicks"],1))
        times = [t for t,_,_ in marks]
        if len(set(times))!=len(times):
            tally["simultaneous"] += 1
            continue
        assert times==[round(float(t)*1000000) for t in c["t"]]
        try:
            values = [Decimal(raw[k][f"IPI{j}"]) for _,k,j in marks]
        except InvalidOperation:
            values = []
        if not values or not all(v.is_finite() and v>Decimal("2.72") and v!=65535 for v in values):
            tally["invalid"] += 1
            continue
        pulses = [int((v*120).to_integral_value(rounding=ROUND_HALF_UP)) for v in values]
        p,t = score(times,pulses,c["truth"])
        tracker = M["tracker"](c["t"],1.1,0.6,0.9)
        tally["eligible"] += 1
        tally["pulse_"+p] += 1
        tally["time_"+t] += 1
        tally["tracker_"+("right" if tracker==c["truth"] else "wrong")] += 1
    fields = ("confirmed other_rows long simultaneous invalid eligible pulse_right pulse_wrong "
              "pulse_hold time_right time_wrong time_hold tracker_right tracker_wrong").split()
    for role,target in (("DEV",56),("HELD",13)):
        daily = {d:c for (r,d),c in counts.items() if r==role}
        daily["all"] = sum(daily.values(),Counter())
        assert daily["all"]["confirmed"]==target
        for day,c in sorted(daily.items()):
            yield dict(role=role,date=day,**{k:c[k] for k in fields})


if __name__=="__main__":
    rows = list(replay(Path(sys.argv[1])))
    with (HERE/"check.csv").open("w",newline="") as out:
        writer = csv.DictWriter(out,rows[0].keys(),lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
