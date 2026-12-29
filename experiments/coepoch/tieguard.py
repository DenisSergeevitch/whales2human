"""Reproduce the original exact ramps, validating the prior fit case by case."""
from collections import Counter, defaultdict
import csv
from pathlib import Path
from runpy import run_path
import sys

HERE = Path(__file__).resolve().parent


def replay(folder, helper):
    lag = run_path(str(HERE/"lag.py"))
    tie = run_path(str(helper/"tie.py"))
    drift = tie["drift"]
    panels = defaultdict(Counter)
    for group,kind,a,b in lag["panels"](folder):
        if kind=="context":
            continue
        panel = "development" if group=="2022" else "spent"
        counts = panels[panel,kind]
        counts["offers"] += 1
        if lag["test"](a,b) is None:
            continue
        counts["eligible"] += 1
        prior = drift.evaluate(a,b,plant=True)[1]
        start = min(a[0],b[0])
        end = max(a[-1],b[-1])-start
        x = [t-start for t in a]
        early = [2*t<end for t in x]
        y = [v+100*drift.MS for v in drift.project(x,end,500)]
        fitted = tie["evaluate"](x,y,end,early)
        assert fitted["old"] == dict(train_hits=prior["train"],slope=prior["slope"],
                                    lag=prior["lag"],held_hits=prior["held"],
                                    max_rotation=prior["control"],flag=prior["flag"])
        counts["train"] += sum(early)
        n = len(x)-sum(early)
        counts["held"] += n
        for method,r in fitted.items():
            assert r["train_hits"]==sum(early)
            exact = (r["slope"],r["lag"])==(500,100)
            counts[method+"_hits"] += r["held_hits"]
            counts[method+"_flags"] += int(r["flag"])
            counts[method+"_recovered"] += int(exact and r["held_hits"]==n and r["flag"])
    assert sum(c["eligible"] for c in panels.values())==9
    return panels


if __name__=="__main__":
    if len(sys.argv)>3:
        sys.path.insert(0,sys.argv[3])
    panels = replay(Path(sys.argv[1]),Path(sys.argv[2]) if len(sys.argv)>2 else HERE)
    with (HERE/"tieguard.csv").open("w",newline="") as out:
        fields = ("panel kind offers eligible train held old_hits old_flags old_recovered "
                  "new_hits new_flags new_recovered").split()
        writer = csv.DictWriter(out,fields,lineterminator="\n",restval=0)
        writer.writeheader()
        for (panel,kind),counts in sorted(panels.items()):
            writer.writerow(dict(panel=panel,kind=kind,**counts))
