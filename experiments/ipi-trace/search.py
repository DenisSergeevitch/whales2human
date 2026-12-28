"""Find a linked event without access to the target mean, then delete it."""
from collections import defaultdict
import csv
from fractions import Fraction
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import trace

RULES = ('centered','mean_gap','raw','reverse')


def trials(edges):
    groups = defaultdict(list)
    for a,b,i,j,x,y in edges:
        groups[a,b,len(x)].append((i,j,x,y))
        groups[b,a,len(x)].append((j,i,y,x))
    for (a,b,n),items in groups.items():
        assert len({j for _,j,_,_ in items})==len(items)
        if len(items)<3:
            continue
        for _,target,x,_ in items:
            distances = [(j,trace.distances(x,y)) for _,j,_,y in items]
            for k,scale in enumerate((n*n,n,n,n*n)):
                ranked = sorted((Fraction(v[k],scale),j) for j,v in distances)
                deleted = [r for r in ranked if r[1]!=target]
                yield a[:-1],RULES[k],target,ranked[:2],deleted[:2]


def pick(two,cut):
    (d,i),(runner_up,_) = two
    return i if d<runner_up and (cut is None or d<cut) else None


def summary(edges):
    panels = defaultdict(list)
    for g,rule,target,r,d in trials(edges):
        panels[g,rule].append((target,r,d))
    dates = sorted({g for g,_ in panels})
    for rule in RULES:
        for g in dates:
            held = panels[g,rule]
            train = sorted(d[0][0] for h in dates if h!=g for _,_,d in panels[h,rule])
            for gate,cut in [('none',None),('trained',train[(len(train)-1)//20] if train else Fraction(0))]:
                right = wrong = substitutes = 0
                for target,full,deleted in held:
                    chosen = pick(full,cut)
                    right += chosen==target
                    wrong += chosen is not None and chosen!=target
                    substitutes += pick(deleted,cut) is not None
                yield dict(method=rule,group=g,gate=gate,training=len(train),cut=cut,
                           queries=len(held),right=right,wrong=wrong,
                           abstain=len(held)-right-wrong,substitutes=substitutes)


if __name__ == '__main__':
    rows = list(summary(trace.links(Path(sys.argv[1]))))
    trace.write('search.csv',rows)
