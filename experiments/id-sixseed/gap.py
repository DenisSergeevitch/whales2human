"""Spacing sensitivity on published forecasts only. No mark output."""
import csv
from decimal import Decimal
from hashlib import sha256
from itertools import combinations
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]/"six-in-mixtures"
GAPS = (6,12,24)


def table(name):
    with (ROOT/name).open(newline="") as stream:
        return list(csv.DictReader(stream))


def choices(rows, clip):
    p = {int(r["j"]):Decimal(r["P"]) for r in rows}
    assert sorted(p) == [int(r["j"]) for r in rows]
    assert len(p) == int(clip["histories"])
    text = "".join(f"{r['j']},{clip['C']},{p[int(r['j'])]:.10f},{int(r['D']):.10f},{clip['flat']}\n"
                   for r in rows)
    assert sha256(text.encode()).hexdigest() == clip["predictions_sha256"]
    result = {}
    for gap in GAPS:
        valid = [(i,j) for i,j in combinations(p,2) if j-i >= gap]
        pick = min(valid,key=lambda pair: (-sum(p[j] for j in pair),pair),default=())
        result[gap] = (len(valid),tuple(sorted(pick,key=lambda j:(-p[j],j))))
    return result


def main():
    held, forecasts, rows = map(table,("held.csv","forecasts.csv","outcomes.csv"))
    assert len(held) == len(forecasts) == 18 and len(rows) == 1073
    assert [r["recording"] for r in held] == [r["recording"] for r in forecasts]
    parts = [[r for r in rows if int(r["clip"]) == i] for i in range(1,19)]
    selected = [choices(part,clip) for part,clip in zip(parts,forecasts)]
    survived = [{int(r["j"]) for r in part if int(r["intact"])} for part in parts]
    out = csv.writer(sys.stdout,lineterminator="\n")
    out.writerow("gap mixture feasible_pairs infeasible_clips changed_clips first_hits rescued_clips double_hits successful_clips mixture_success gained lost".split())
    for gap in GAPS:
        results = []
        for m in range(9):
            ids = (2*m,2*m+1)
            assert held[ids[0]]["pair"] == held[ids[1]]["pair"]
            counts = [0]*7
            baseline = True
            for i in ids:
                n, pick = selected[i][gap]
                original = selected[i][6][1]
                baseline &= bool(survived[i].intersection(original))
                first, second = [j in survived[i] for j in pick] if pick else (False,False)
                stats = [n,not pick,bool(pick and pick!=original),first,second and not first,
                         first and second,first or second]
                counts = [x+y for x,y in zip(counts,stats)]
            success = counts[-1]==2
            result = [*counts,int(success),int(success and not baseline),int(baseline and not success)]
            out.writerow([gap,m+1,*result])
            results.append(result)
        out.writerow([gap,"all",*map(sum,zip(*results))])


if __name__ == "__main__":
    main()
