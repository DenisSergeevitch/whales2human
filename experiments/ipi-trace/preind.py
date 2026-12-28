"""Recount prefix ambiguity by exact pairwise ICI deviations."""
from collections import Counter, defaultdict
import csv
from decimal import Decimal, InvalidOperation
from pathlib import Path
from runpy import run_path
import sys

HERE = Path(__file__).resolve().parent
M = run_path(str(HERE/"trace.py"))
METHODS = ("timing","pulse","agreement")


def best(rows):
    results = []
    for k in (0,1):
        values = sorted((score[k],row) for row,score in rows.items())
        unique = len(values)==1 or values[0][0]<values[1][0]
        results.append((values[0][0],values[0][1] if unique else None))
    return results


def panels(source):
    times = {}
    for i,r in enumerate(M["read"](source,M["PINS"][0]),2):
        try:
            v = Decimal(r["ICI1"]),Decimal(r["ICI2"])
        except InvalidOperation:
            continue
        if all(t.is_finite() and t>0 for t in v):
            times[i] = v
    groups = defaultdict(list)
    for a,b,i,j,x,y in M["links"](source):
        groups[a,b].append((i,j,x,y))
        groups[b,a].append((j,i,y,x))
    assert sum(map(len,groups.values()))==642
    counts = defaultdict(Counter)
    trials = defaultdict(list)
    for (a,b),links in groups.items():
        date = a[:-1]
        tally = counts[date]
        assert len({j for _,j,_,_ in links})==len(links)
        for i,j,x,_ in links:
            tally["queries"] += 1
            options = {}
            for _,k,_,y in links:
                if i not in times or k not in times:
                    continue
                d,e = (p-q for p,q in zip(times[i],times[k]))
                spread = max(abs(d),abs(e),abs(d+e))
                if spread<=Decimal("0.005"):
                    options[k] = spread,sum(abs(p-q) for p,q in zip(x[:3],y[:3]))
            tally["absent"] += j not in options
            if len(options)<2:
                tally["single" if options else "empty"] += 1
                continue
            tally["ambiguous"] += 1
            tally["ambiguous_absent"] += j not in options
            first = best(options)
            options.pop(j,None)
            trials[date].append((j,first,best(options)))
    return counts,trials


def decisions(scores,gates):
    t,p = [winner if gates is None or (gate is not None and value<gate) else None
           for (value,winner),gate in zip(scores,gates or [None,None])]
    return t,p,t if t==p else None


def audit(source):
    counts,trials = panels(source)
    dates = sorted(counts)
    results = {}
    for day in dates:
        train = [deleted for d in dates if d!=day for _,_,deleted in trials[d]]
        gates = [sorted(z[k][0] for z in train)[(len(train)-1)//20] if train else None
                 for k in (0,1)]
        for label,cut in (("open",None),("gated",gates)):
            tally = counts[day].copy()
            for ref,full,deleted in trials[day]:
                picks = decisions(full,cut)
                subs = decisions(deleted,cut)
                for name,pick,sub in zip(METHODS,picks,subs):
                    result = "hold" if pick is None else "right" if pick==ref else "wrong"
                    tally[name+"_"+result] += 1
                    tally[name+"_sub"] += sub is not None
                tally["pulse_only_right"] += picks[1]==ref and picks[0]!=ref
                tally["timing_only_right"] += picks[0]==ref and picks[1]!=ref
            results[label,day] = tally
            if label=="gated":
                print(day,len(train),*gates)
    fields = "queries absent empty single ambiguous ambiguous_absent".split()
    fields += [m+"_"+s for m in METHODS for s in ("right","wrong","hold","sub")]
    fields += ["pulse_only_right","timing_only_right"]
    for label in ("open","gated"):
        for scope,day in [("all","")]+[(s,d) for s in ("only","omit") for d in dates]:
            keep = [d for d in dates if scope=="all" or (scope=="only")== (day==d)]
            total = sum((results[label,d] for d in keep),Counter())
            yield dict(rule=label,scope=scope,date=day,contributing=sum(bool(trials[d]) for d in keep),
                       **{field:total[field] for field in fields})


if __name__=="__main__":
    rows = list(audit(Path(sys.argv[1])))
    with (HERE/"preind.csv").open("w",newline="") as out:
        writer = csv.DictWriter(out,rows[0].keys(),lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
