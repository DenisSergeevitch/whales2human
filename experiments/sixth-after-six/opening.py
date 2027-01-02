"""What information could matching the returning opening remove?"""
import csv
import subprocess
import sys
from collections import defaultdict
from fractions import Fraction
from math import comb
from pathlib import Path
from statistics import mean

folder = Path(__file__).parent
with open(sys.argv[1]) as source:
    data = dict(enumerate(csv.DictReader(source), 2))


def opening(i):
    gaps = [Fraction(data[i][f"ICI{k}"]) for k in range(1, 5)]
    if min(gaps) > 0:
        return tuple(x/sum(gaps) for x in gaps)


def distance(x, y):
    return sum((a-b)**2 for a, b in zip(x, y))


def compare(flags):
    cmd = [sys.executable, "-I", str(folder/"conditional.py"), sys.argv[1], "--rows", *flags]
    output = subprocess.check_output(cmd, text=True)
    groups = defaultdict(list)
    for line in output.splitlines():
        if line.startswith("group "):
            break
        tag, p, a, b, _, _ = line.split()
        ids = tuple(map(int, (p, a, b)))
        first, cue, last = (Fraction(data[i]["nClicks"]) for i in ids)
        if first == last == 5 and cue >= 5 and all(map(opening, ids)):
            groups[tag, data[ids[2]]["REC"], cue].append(ids)
    days = defaultdict(list)
    print(flags, "eligible", sum(map(len, groups.values())), "groups", len(groups))
    for (tag, rec, count), triples in groups.items():
        if len(triples) < 2:
            continue
        for ids in triples:
            p, a, b = map(opening, ids)
            others = [opening(t[1]) for t in triples if t != ids]
            before = mean(distance(p, c) for c in others) - distance(p, a)
            after = mean(distance(b, c) for c in others) - distance(b, a)
            score = after - before
            assert score == mean(2 * sum((y-x)*(u-v) for x, y, u, v in zip(p,b,a,c))
                                 for c in others)
            days[tag[:5]].append((before, after, score))
            if "--rows" in sys.argv:
                print(*ids, float(score))
    scores = []
    for day, rows in sorted(days.items()):
        values = list(map(mean, zip(*rows)))
        print(day, len(rows), *map(float, values))
        scores.append(values[-1])
    n = sum(x != 0 for x in scores)
    wins = sum(x > 0 for x in scores)
    print("equal dates", *[float(mean(mean(x[k] for x in rows) for rows in days.values()))
                            for k in range(3)])
    rest = [mean(x[-1] for x in rows) for d, rows in days.items() if d != "sw061"]
    print("omit061", float(mean(rest)) if rest else None, "tail",
          sum(comb(n,k) for k in range(wins,n+1))/2**n)
    print(next(line for line in output.splitlines() if line.startswith("history ")))
    subprocess.run([sys.executable, "-I", str(folder/"rhythm.py"), sys.argv[1], *flags],
                   check=True)


compare([])
compare(["--screen"])
