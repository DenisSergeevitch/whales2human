"""Nearest partner-tag alternative and all-rival baseline on the same queries."""
from collections import Counter, defaultdict
import csv
from decimal import Decimal, InvalidOperation
from fractions import Fraction
from pathlib import Path
from runpy import run_path
from statistics import mean
import sys

HERE = Path(__file__).resolve().parent
METHODS = ("centred","mean_gap","raw","reversed")


def average(rows):
    return tuple(mean(vals) for vals in zip(*rows))


def replay(m,source):
    links = m["links"](source)
    starts = {}
    for i,r in enumerate(m["read"](source,m["PINS"][0]),2):
        try:
            t = Decimal(r["TsTo"])
        except InvalidOperation:
            continue
        if t.is_finite():
            starts[i] = t
    dates = sorted({a[:-1] for a,*_ in links})
    counts = defaultdict(Counter)
    results = defaultdict(lambda:defaultdict(list))
    for a,*_ in links:
        counts[a[:-1]]["eligible"] += 2
    for a,b,i,j,x,y,options in m["comparisons"](links):
        info = counts[a[:-1]]
        info["primary"] += 1
        truth = m["distances"](x,y)
        rivals = []
        for _,k,z in options:
            score = tuple(Fraction((p<q)+(p<=q),2) for p,q in zip(truth,m["distances"](x,z)))
            gap = abs(starts[j]-starts[k]) if j in starts and k in starts else None
            rivals.append((gap,score))
        gaps = [d for d,_ in rivals if d is not None]
        info["missing_comparisons"] += len(rivals)-len(gaps)
        if gaps:
            nearest = min(gaps)
            best = [s for d,s in rivals if d==nearest]
            scores = average(best)+average([s for _,s in rivals])
            for w in (10,60,None):
                if w is None or nearest<w:
                    results[w][a,b].append((nearest,len(best),len(rivals),scores))
    for window in (10,60,None):
        directions = results[window]
        for mode,d in [("all","")]+[(mode,d) for mode in ("only","omit") for d in dates]:
            kept = [day for day in dates if mode=="all" or (day==d)==(mode=="only")]
            total = sum((counts[day] for day in kept),Counter())
            groups = defaultdict(list)
            support = Counter()
            for (a,b),items in directions.items():
                if a[:-1] not in kept:
                    continue
                groups[a[:-1]].append(average([r[-1] for r in items]))
                for gap,n,matches,_ in items:
                    support.update(issued=1,tied_nearest=int(n>1),zero_gap=int(gap==0),
                                   nearest_rivals=n,all_rivals=matches)
            out = dict(window=window or "any",scope=mode,date=d,dates=len(groups),
                       directions=sum(map(len,groups.values())))
            for key in ("eligible","primary","missing_comparisons"):
                out[key] = total[key]
            for key in ("issued","tied_nearest","zero_gap","nearest_rivals","all_rivals"):
                out[key] = support[key]
            if groups:
                values = average([average(vals) for vals in groups.values()])
                for prefix,s in (("near",values[:4]),("all",values[4:])):
                    for k,v in zip((*METHODS,"gain"),(*s,s[0]-s[-1])):
                        out[prefix+"_"+k] = f"{float(v):.9f}"
            yield out


if __name__=="__main__":
    helper = Path(sys.argv[2]) if len(sys.argv)>2 else HERE/"trace.py"
    rows = list(replay(run_path(str(helper)),Path(sys.argv[1])))
    with (HERE/"local.csv").open("w",newline="") as out:
        writer = csv.DictWriter(out,rows[0].keys(),lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
