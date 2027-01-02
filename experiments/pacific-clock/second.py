"""Short second program for the main number, standard library only: python3 -I second.py times.csv pacific_coda_data.csv
Chance is found by dealing the types anew 200 times inside each session instead of by formula."""
import calendar, csv, random, sys, time
from itertools import groupby
s02 = list(csv.reader(open(sys.argv[2], encoding="utf-8-sig"))); h = s02[0]
T, N, G = h.index("coda_type"), h.index("nclicks"), h.index("ICI1")
t = list(csv.DictReader(open(sys.argv[1]))); bad = {r["time"][:10] for r in t if r["gaps"] == "doubled"}
day = {}
for r in t:
    d = r["time"][:10]
    if d in bad or d >= "2013" or r["note"] == "year differs": continue
    q = s02[int(r["row"])]
    day.setdefault(d, []).append((calendar.timegm(time.strptime(r["time"], "%Y-%m-%d %H:%M:%S")), q[T], int(q[N]), [float(z) for z in q[G:G + 30]]))
def steps(calls):
    st = [(a, [c[1] for c in g if c[1] != "#N/A"]) for a, g in groupby(calls, key=lambda c: c[0])]
    return [sum(x == y for x in A for y in B) / (len(A) * len(B)) for (a, A), (b, B) in zip(st, st[1:]) if b - a <= 10 and A and B]
rng, out = random.Random(7), []
for d, v in day.items():
    v.sort(key=lambda c: c[0]); k = []
    for c in v:
        twin = c[2] >= 4 and any(c[0] - e[0] <= 2 and c[2] == e[2] and all(abs(x - y) <= .001 for x, y in zip(c[3], e[3])) for e in k[-60:])
        if not twin: k.append(c)
    ses = [[]]
    for c in k:
        if ses[-1] and c[0] - ses[-1][-1][0] > 300: ses.append([])
        ses[-1].append(c[:2])
    ses = [s for s in ses if sum(c[1] != "#N/A" for c in s) > 1]
    real = [z for s in ses for z in steps(s)]
    if len(real) < 20: continue
    ch = 0
    for _ in range(200):
        got = []
        for s in ses:
            types = [c[1] for c in s if c[1] != "#N/A"]; rng.shuffle(types); it = iter(types)
            got += steps([(c[0], next(it) if c[1] != "#N/A" else c[1]) for c in s])
        ch += sum(got) / len(got) / 200
    out.append((sum(real) / len(real), ch))
n = len(out); print(n, "days, same %.4f, chance %.4f, excess %+.4f" % (sum(a for a, _ in out) / n, sum(b for _, b in out) / n, sum(a - b for a, b in out) / n))
