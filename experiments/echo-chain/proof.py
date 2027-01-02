"""Cross-difference gap audit of repeat seeds. Integer microseconds throughout."""
from itertools import product
from pathlib import Path
from random import Random
from runpy import run_path
import csv

HERE = Path(__file__).resolve().parent
LIMIT, GAP = 2000000,250000


def feasible(x,y):
    # Only open exclusion bands intersecting the search domain matter.
    d = sorted(t-u for t in x for u in y if abs(t-u)<LIMIT+GAP)
    if any(all(abs(z-v)>=GAP for v in d) for z in (-LIMIT,LIMIT)):
        return True
    return any(max(-LIMIT,a+GAP)<=min(LIMIT,b-GAP) for a,b in zip(d,d[1:]))


def fixtures():
    left = [-1750000+400000*i for i in range(10)]
    for sign in (-1,1):
        assert feasible([sign*v for v in left],[0])
        assert not feasible([sign*v for v in [left[0]-1,*left[1:]]],[0])
    inner = list(range(-LIMIT,LIMIT+1,400000))
    inner[4] = -500000
    assert feasible(inner,[0])
    inner[4] += 1
    assert not feasible(inner,[0])


def assess(groups):
    n = sum(map(len,groups))
    return (1,int(n>241),int(n>168),int(not feasible(*groups)))


def replay():
    m = run_path(str(HERE.parent/"echo-dependence/simulate.py"))
    for miss,speed in product((.05,.35),(0,2)):
        trials = {(panel,regime):[] for panel,regime in product(("all","paired"),("exclusive","two"))}
        for seed in range(102128,102256):
            passed = {}
            for regime in ("exclusive","two"):
                cell = regime,miss,speed
                result = (0,0,0,0)
                if m["run"](seed,cell)[3]:
                    paths = m["scene"](seed,*cell)[0][0]
                    passed[regime] = [sorted(paths[k]) for k in (0,1)]
                    result = assess(passed[regime])
                trials["all",regime].append(result)
            if len(passed)==2:
                counts = [min(map(len,g)) for g in zip(*passed.values())]
                for regime,groups in passed.items():
                    thin = [Random(10000000+seed*2+k).sample(g,counts[k])
                            for k,g in enumerate(groups)]
                    trials["paired",regime].append(assess(thin))
        for (panel,regime),rows in trials.items():
            n = len(rows)
            passes,weak,strong,calls = map(sum,zip(*rows))
            worst = max if regime=="exclusive" else min
            rate = worst((calls-row[-1])/(n-1) for row in rows)
            yield dict(panel=panel,regime=regime,miss=miss,speed=speed,n=n,passes=passes,
                       over241=weak,over168=strong,calls=calls,worst_omission=f"{rate:.6f}")


if __name__=="__main__":
    fixtures()
    rows = list(replay())
    with (HERE/"proof.csv").open("w",newline="") as out:
        writer = csv.DictWriter(out,rows[0].keys(),lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
