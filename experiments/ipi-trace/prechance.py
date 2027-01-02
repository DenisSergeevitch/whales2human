"""Exact conditional expectations for pulse minima given roster and timing."""
from collections import Counter, defaultdict
import csv
from fractions import Fraction
from pathlib import Path
from runpy import run_path
import sys

HERE = Path(__file__).resolve().parent
NAMES = ("rescue","wrong_agreement","retain","deleted","forced","competitive")


def compare(counts,label,pool,chosen,target):
    # Conditional on the score multiset, the unique winner (if any) is uniform.
    pulse = [score[1] for score in pool.values()]
    unique = pulse.count(min(pulse))==1
    counts[label+"_n"] += 1
    counts[label+"_pulse_ties"] += not unique
    counts[label+"_observed"] += chosen is not None and chosen==target
    counts[label+"_expected"] += Fraction(int(unique and target in pool),len(pool))


def recount(source,helper):
    m = run_path(str(helper))
    directions = defaultdict(Counter)
    rescues = Counter()
    for a,b,i,j,pool in m["rosters"](source):
        c = directions[a,b]
        c["queries"] += 1
        if len(pool)<2:
            continue
        c["ambiguous"] += 1
        time,pulse,agree = m["decide"](pool)
        if time is None:
            c["timing_ties"] += 1
        elif time!=j:
            if pulse==j:
                rescues[frozenset((i,j))] += 1
            compare(c,"rescue",pool,pulse,j)
            compare(c,"wrong_agreement",pool,agree,time)
        else:
            compare(c,"retain",pool,pulse,j)
        remaining = {k:v for k,v in pool.items() if k!=j}
        t,_,agreement = m["decide"](remaining)
        c["deleted_timing_ties"] += t is None
        compare(c,"deleted",remaining,agreement,t)
        compare(c,"forced" if len(remaining)==1 else "competitive",remaining,agreement,t)
    print("Distinct rescued links and bidirectional rescues",len(rescues),sum(n==2 for n in rescues.values()))
    dates = sorted({a[:-1] for a,b in directions})
    panels = [("all","",list(directions))]
    for d in dates:
        panels.append(("only",d,[k for k in directions if k[0][:-1]==d]))
        panels.append(("omit",d,[k for k in directions if k[0][:-1]!=d]))
    panels.extend(("direction",a+">"+b,[(a,b)]) for a,b in sorted(directions))
    for scope,group,keys in panels:
        totals = sum((directions[k] for k in keys),Counter())
        row = dict(scope=scope,group=group)
        for key in ("queries","ambiguous","timing_ties","deleted_timing_ties"):
            row[key] = totals[key]
        for name in NAMES:
            for field in ("n","pulse_ties","observed","expected"):
                key = name+"_"+field
                value = totals[key]
                row[key] = f"{float(value):.6f}" if field=="expected" else value
        yield row


if __name__=="__main__":
    helper = Path(sys.argv[2]) if len(sys.argv)>2 else HERE/"prefix.py"
    rows = list(recount(Path(sys.argv[1]),helper))
    with (HERE/"prechance.csv").open("w",newline="") as out:
        writer = csv.DictWriter(out,rows[0].keys(),lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
