"""Follow-up to check.py. Supply the same input directory, from repository root."""
import csv
import runpy
import sys
from collections import defaultdict
from itertools import accumulate, product
from pathlib import Path
from statistics import mean

base = Path(__file__).with_name("check.py")
api = runpy.run_path(str(base))
folder = Path(sys.argv[1])


def match(t, lo=20000, hi=150000):
    """Enumerate matchings. Odd tails may skip their first mark once.
    Prune branches as soon as their common lag interval is empty.
    """
    if len(t) <= 1:
        return True
    if len(t) % 2 and match(t[1:], lo, hi):
        return True
    for i in range(1, len(t)):
        delta = t[i] - t[0]
        if delta-2000 > hi:
            break
        if delta+2000 >= lo and match(t[1:i]+t[i+1:], max(lo, delta-2000), min(hi, delta+2000)):
            return True
    return False


def donors():
    path = api["source"](folder, "S01/DominicaCodas.csv")
    keep = {}
    raw = 0
    with path.open(encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            day = row["Date"]
            if int(row["codaNUM2018"]) > 4930 or not 2005 <= int(day[-4:]) <= 2012:
                continue
            if int(row["nClicks"]) != 5 or "NOISE" in row["CodaType"]:
                continue
            gaps = tuple(round(float(row[f"ICI{i}"])*10**6) for i in range(1,5))
            if min(gaps) > 0:
                raw += 1
                keep.setdefault((day,gaps), tuple(accumulate(gaps, initial=0)))
    print("raw, distinct, dates", raw, len(keep), len({d for d,g in keep}))
    return [(d,t) for (d,g),t in keep.items()]


def classify(t):
    assert len(t) >= 6
    flag = match(t)
    *_, alert, passed = api["decode"](t)
    return flag, alert, alert and not passed, alert and flag, passed and not flag


def summarize(name, trials):
    days = defaultdict(list)
    for day, result in trials:
        if result is not None:
            days[day].append(result)
    ok = [r for rr in days.values() for r in rr]
    rates = [mean(r[0] for r in rr) for rr in days.values()]
    print(name, len(trials), len(ok), *(sum(x) for x in zip(*ok)), len(days),
          f"{mean(r[0] for r in ok):.8f}", f"{mean(rates):.8f}")


def real():
    data = api["load_s19"](folder)
    groups = [(day,g) for day,rows in data.items() for g in api["clusters"](rows)]
    for name, blocks in [("S19A", groups), ("S04", list(api["may"](folder)))]:
        trials = []
        for p in api["pairs"](blocks):
            result = classify(p.time) if p.truth else None
            trials.append((p.day,result))
            if result and result[0]:
                print("matched", p.name, "alert", int(result[1]))
        summarize(name,trials)


def mixtures():
    rows = donors()
    for other, scale in product([False,True], [100,101]):
        name = ("cross" if other else "same") + str(scale)
        trials = {3:[], 5:[]}
        for i,(day,t) in enumerate(rows):
            j = i
            if other:
                while rows[j][0] == day:
                    j = (j+1)%len(rows)
            y = [round(a*scale/100) for a in rows[j][1]]
            for omit, lag in product(trials, [37000,83000,121000]):
                copy = [a+lag for k,a in enumerate(y,1) if k!=omit]
                eligible = all(abs(a-b) >= 20000 for a in t for b in copy)
                union = tuple(sorted((*t,*copy)))
                value = classify(union) if eligible and len(set(union)) == 9 else None
                trials[omit].append((day,value))
        summarize(name, trials[3]+trials[5])
        for k in trials:
            summarize(name+"-omit"+str(k),trials[k])


print("arm attempts eligible union_any alert first_veto union_veto retained days union_rate date_mean")
real()
mixtures()
