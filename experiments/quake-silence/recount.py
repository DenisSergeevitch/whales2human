"""The main number again from the tables, standard library only, sharing no code with score.py.

    python3 -I recount.py        (reads before.csv, after.csv, low.csv beside it)

Also: the first minute with the false sounds of the rumble taken off (plant.txt: 0.29 a second in it, 0.03 before)."""
import csv
import math
import os
import random

here = os.path.dirname(os.path.abspath(__file__))
read = lambda f: {(r["site"], r["id"]): r for r in csv.DictReader(open(os.path.join(here, f)))}
B, A, L = read("before.csv"), read("after.csv"), read("low.csv")


def table(first=False, strong=False, minus=0., skip=()):
    days = {}
    for k, b in B.items():
        if not b["seconds"].isdigit() or int(b["seconds"]) < 100 or int(b["sounds"]) < .3 * int(b["seconds"]) or int(b["rows"]) < 3:
            continue
        q, a = b["kind"] == "quake", A[k]
        loud = float(L[k]["peak50"]) >= 36
        if q and (strong and not loud or b["utc"][:10] in skip):
            continue
        n, s = (int(a["sounds60"]), int(a["seconds60"])) if first else (int(a["sounds"]), int(a["seconds"]))
        if s < (30 if first else 100):
            continue
        rate = max(n / s - (minus if q and loud else 0), 0)
        x = math.log((rate + .05) / (int(b["sounds"]) / int(b["seconds"]) + .05))
        days.setdefault((k[0] == "hawaii", q, b["utc"][:10]), []).append(x)
    return [(h, q, sum(v) / len(v)) for (h, q, _), v in days.items()]


def gap(t):
    top = low = 0
    for h in (True, False):
        a, b = [x for g, q, x in t if g == h and q], [x for g, q, x in t if g == h and not q]
        if a and b:
            w = len(a) * len(b) / (len(a) + len(b))
            top, low = top + w * (sum(a) / len(a) - sum(b) / len(b)), low + w
    return top / low


def report(name, t, n=4000):
    rng, d, hit = random.Random(11), gap(t), 0
    for _ in range(n):
        new = []
        for h in (True, False):
            g = [r for r in t if r[0] == h]
            names = [r[1] for r in g]
            rng.shuffle(names)
            new += [(h, q, r[2]) for q, r in zip(names, g)]
        hit += abs(gap(new)) >= abs(d) - 1e-12
    print(f"{name}: {sum(q for _, q, _ in t)} against {sum(not q for _, q, _ in t)} days, rate x {math.exp(d):.3f}, p {(hit + 1) / (n + 1):.3f}")


report("main", table())
report("strong", table(strong=True))
report("main without two doubtful starts (2014-08-15, 2016-09-01)", table(skip=("2014-08-15", "2016-09-01")))
report("strong, first minute", table(True, True))
report("strong, first minute, false sounds taken off", table(True, True, .26))
report("strong, first minute, false sounds taken off, without 2018-08-28", table(True, True, .26, ("2018-08-28",)))
