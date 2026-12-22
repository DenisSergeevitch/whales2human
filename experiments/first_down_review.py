"""T-577. Reviewer's controls on the original determined orders."""
from collections import Counter, defaultdict
from math import exp
from pathlib import Path
import runpy
from statistics import mean, median
import sys

nor = runpy.run_path(str(Path(__file__).with_name("first_down.py")))
dom = runpy.run_path(str(Path(__file__).with_name("first_down_dominica.py")))


def prob(x):
    return 1/(1+exp(-x))


def summary(name, rows):
    if not rows:
        return
    columns = list(zip(*(v for y,v in rows)))
    ys = [y for y,v in rows]
    print(name, len(rows), "correct", *(sum((p >= .5) == y for p,y in zip(col,ys))
                                       for col in columns))
    scores = [mean((p-y)**2 for p,y in zip(col,ys)) for col in columns]
    show(name, scores)
    return scores


def show(name, scores):
    print(name, "Brier", *(f"{s:.9f}" for s in scores))
    if len(scores) == 5:
        print(name, "gains", *(f"{scores[j]-scores[j+1]:+.9f}" for j in (0,2)))


def combine(groups):
    for omit in [None]+list(groups):
        selected = {g:rows for g,rows in groups.items() if g != omit and rows}
        if not selected:
            continue
        label = "all" if omit is None else "without "+omit
        summary(label+" pooled", sum(selected.values(), []))
        scores = [[mean((v[j]-y)**2 for y,v in rows) for j in range(len(rows[0][1]))]
                  for rows in selected.values()]
        show(label+" equal", list(map(mean,zip(*scores))))


def norway(root, limit):
    groups = defaultdict(list)
    margins = defaultdict(list)
    print("Norway", limit, "movement adjusted arrival adjusted depth")
    for group, tracks in nor["load"](root):
        if group == "Gulf":
            continue
        positions = {k:dict(zip(s.rows, s.ticks)) for k,s in tracks.items()}
        ambiguous = []
        for r in nor["freeze"](tracks, limit, Counter()):
            status = nor["resolve"](r, tracks)
            if status not in ("ordered","overlap"):
                continue
            a,b,t = r["a"],r["b"],r["t"]
            loc = a,r["arow"],b,r["brow"]
            rest = (positions[b][r["brow"]]-positions[a][r["arow"]])/3000
            def depth(k):
                s = tracks[k]
                return s.z[s.ticks.searchsorted(t, side="right")-1]
            z = r["ua"]-r["ub"]
            delta = (r["mb"]-r["ma"])/10
            values = (r["p"], r["q"], prob(rest), prob(rest+delta),
                      prob((depth(a)-depth(b))/10))
            if status == "overlap":
                print("unresolved", *loc, r["a_hit_s"], r["b_hit_s"])
                ambiguous.append(values)
                continue
            groups[group].append((r["y"],values))
            margins[group].append((abs(z),abs(delta)))
            for i,base in [(0,z),(2,rest)]:
                if (values[i]>=.5) != (values[i+1]>=.5):
                    print("flip", "movement" if not i else "arrival", *loc, base, base+delta,
                          values[i], values[i+1], "A first", r["y"])
        if ambiguous:
            for i in (0,2):
                def gain(y, v):
                    return (v[i]-y)**2-(v[i+1]-y)**2
                total = sum(gain(y, v) for y,v in groups[group])
                n = len(groups[group])+len(ambiguous)
                limits = [(total+sum(f(gain(0,v),gain(1,v)) for v in ambiguous))/n
                          for f in (min,max)]
                print("bounds", group, "movement" if not i else "arrival", *limits)
        if groups.get(group):
            summary(group, groups[group])
    if limit == 10:
        for name, entries in [*margins.items(), ("pooled",sum(margins.values(), []))]:
            gaps, shifts = zip(*entries)
            cap = max(shifts)
            print("reach", name, "n", len(gaps), "gap min median max",
                  min(gaps), median(gaps), max(gaps), "shift mean max", mean(shifts), cap,
                  "reachable ties", sum(g < cap for g in gaps), sum(g == cap for g in gaps))
    combine(groups)


def dominica(root):
    cohorts = defaultdict(lambda:defaultdict(list))
    for a,b,offset in dom["align"](root):
        views = [dom["view"](dom["read"](root,k), dt, False)
                 for k,dt in ((a,0),(b,offset))]
        for limit in (5,10,20):
            for t, indices in dom["pairs"](views, limit):
                result, loss = dom["case"](views,t,indices)
                if loss is None:
                    continue
                terms = [(dom["utility"](v,t,idx),
                          (t-v.time[idx[1]])/(5*dom["MINUTE"]), v.depth[idx[2]]/10)
                         for v,idx in zip(views,indices)]
                values = tuple(prob(x-y) for x,y in zip(*terms))
                y = int(result[3]=="A")
                assert abs((values[0]-y)**2-loss)<1e-12
                cohorts[limit][a[:3]].append((y,values))
    for limit, groups in sorted(cohorts.items()):
        print("Dominica", limit, "movement arrival depth")
        for day, rows in groups.items():
            summary(day, rows)
        combine(groups)


if __name__ == "__main__":
    for threshold in (5,10,20):
        norway(Path(sys.argv[1]), threshold)
    dominica(Path(sys.argv[2]))
