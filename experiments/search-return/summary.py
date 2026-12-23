"""Summarize paired row tables from score.py without assuming independent windows."""
import csv
import math
import sys
from collections import defaultdict
from statistics import mean, median


def loss(r, model):
    return (float(r[model])-float(r["target_log"]))**2


def score(file):
    with open(file, newline="") as f:
        rows = list(csv.DictReader(f))
    days = defaultdict(list)
    for r in rows:
        days[r["day"]].append(r)

    def flag(r):
        return int(r["returnA"]) > 0

    def avg(func):
        return mean(mean(map(func, group)) for group in days.values())

    def saving(r):
        return loss(r, "history")-loss(r, "plusA")

    def residual(r):
        return float(r["target_log"])-float(r["history"])

    print("n, flags, multiples, depth separation >20 m, gains, flagged gains")
    for day, group in list(days.items()) + [("pooled", rows)]:
        print(day, len(group), sum(map(flag, group)), sum(int(r["countA"])>1 for r in group),
              sum(float(r["separation"])>20 for r in group),
              sum(saving(r)>0 for r in group), sum(saving(r)>0 and flag(r) for r in group))
    weight = avg(flag)
    boost = avg(lambda r: residual(r)*flag(r))/weight
    mse = avg(lambda r: loss(r, "history"))
    print("best signed change, gain%", boost, 100*weight*boost**2/mse)
    print("gain% from B's own flag", 100*(1-mse/avg(lambda r: loss(r, "neither"))))
    for key in ("returnA", "returnB"):
        for present in (True, False):
            subset = [r for r in rows if (int(r[key])>0) == present]
            turns = [[math.expm1(float(r[k])) for r in subset]
                     for k in ("pre_log", "recent_log", "target_log")]
            print(key, present, len(subset), "pooled medians (pre, recent, future)",
                  *(round(median(t), 4) for t in turns),
                  "recent > pre, future > recent",
                  *(sum(a>b for a, b in zip(t, s)) for s, t in zip(turns, turns[1:])))
    for day, group in days.items():
        marked = [r for r in group if flag(r)]
        for select in (min, max):
            r = select(marked, key=saving)
            print(day, r["sec"], r["returnA"], r["lastB"], "history, plus A, observed",
                  *(round(math.expm1(float(r[k])), 5)
                    for k in ("history", "plusA", "target_log")), "saving", round(saving(r), 6))


if __name__ == "__main__":
    for filename in sys.argv[1:]:
        score(filename)
