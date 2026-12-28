"""Descriptive timing support and weight checks after external review."""
from collections import Counter, defaultdict
from statistics import mean, median
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import score

panel = score.roster.build(*sys.argv[1:])
counts = Counter()
for rows,edges in panel.values():
    valid = set(edges)
    for i,a in enumerate(rows):
        for j in range(i+1,len(rows)):
            b = rows[j]
            if b.time//60 != a.time//60 or (j-1,j) not in valid:
                break
            kind = "adjacent" if j == i+1 else "nonadjacent"
            counts[kind] += 1
            if b.time-a.time < 5:
                counts[kind+"_short"] += 1
for key in sorted(counts):
    print(key, counts[key])

edges = list(score.eligible(panel,set()))
obs = [abs(a.ipi-b.ipi) for d,t,m,a,b,x,y in edges]
print("movable, sw061b, median_ms, over_half_ms", len(obs),
      sum(t=="sw061b" for d,t,*_ in edges), "%.9f" % median(obs), sum(v>.5 for v in obs))
for cap in (float("inf"), .1, .03):
    groups = defaultdict(list)
    for (d,t,m,a,b,x,y),v in zip(edges,obs):
        expected = mean(min(cap,abs(u.ipi-w.ipi)) for u in x for w in y if u.line!=w.line)
        groups[d,t].append((min(cap,v),expected))
    days = defaultdict(list)
    for (d,t), values in groups.items():
        days[d].append(score.means(values))
    daily = [score.means(v) for v in days.values()]
    o,e = score.means(daily)
    if cap == float("inf"):
        print("single tag dates", sum(len(v)==1 for v in days.values()))
        a,b = score.means(pair for v in groups.values() for pair in v)
        print("pooled reduction %.6f" % (1-a/b))
    print("cap_ms",cap,"date_equal_reduction %.6f" % (1-o/e))
