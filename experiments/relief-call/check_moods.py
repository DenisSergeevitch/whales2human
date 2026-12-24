"""Review of T-2758: how often does a shared mood pass question 2 when made-up birds sit as long as the real ones?

  python3 -I check_moods.py data_lapwing.RData RUNS

The made-up pairs and the rule are the author's (relief.py). Three things are changed and nothing else:
sitting lengths and empty times are drawn from the real table (by sex, by whether the bird has just relieved
its mate, by whether a change follows), the base rate of changes is lowered to the real 21%, and the mood is
as strong as needed for a link of about the size found (17 to 19 points) as well as the author's 1.5.
No call is set against an outcome in the real table.
"""
import inspect
import os
import sys

for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
    os.environ[v] = "1"
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import relief as R

SIT, GAP = {}, {}
for rows in R.rows_from(sys.argv[1]).values():
    for i, (sit, leave, length, female, call, flew, exch) in enumerate(rows):
        joined = i > 0 and abs(sit - rows[i - 1][1] - 60 * rows[i - 1][2]) <= R.JOIN
        if joined:
            SIT.setdefault((female, bool(rows[i - 1][6])), []).append((leave - sit) / 60)
        GAP.setdefault((female, bool(exch)), []).append(length)

src = inspect.getsource(R.invent)
swaps = [
    ("60 * float(np.clip(rng.lognormal(math.log(20 if female else 12), 1.1), .2, 600))",
     "60 * float(rng.choice(SIT[bool(female), bool(rows and rows[-1][6])]))"),
    ("length = float(np.clip(rng.lognormal(math.log(2.4 if exch else 3.9), 1.0), .1, 300))",
     "length = float(rng.choice(GAP[bool(female), bool(exch)]))"),
    ("logit(.21) if female", "logit(.21) + LOWER if female"),
]
space = dict(vars(R), SIT={k: np.array(v) for k, v in SIT.items()}, GAP={k: np.array(v) for k, v in GAP.items()}, LOWER=0.0)
for old, new in swaps:
    assert src.count(old) == 1, old
    src = src.replace(old, new)
exec(src, space)

runs = int(sys.argv[2])
print("runs", runs, "| real table: now +18.8, close +0.4 points; he took over at the other close departure in 1.8% (before) and 17.1% (next)")
print("%-6s %-5s %-6s | %-6s %-6s %-6s %-13s | %-6s %-6s %-6s | author's table" % ("mood", "power", "lower", "change", "now", "close", "other: -1, +1", "Q2 yes", "Q3 yes", "held"))
said = {10: 65.8, 20: 17.2, 30: 4.5, 60: 0, 180: .2}
for minutes, power, lower in [(m, p, l) for p, l in ((1.5, -.9), (1.2, -.7)) for m in (10, 20, 30, 60, 180)]:
    space["LOWER"] = lower
    got = []
    for i in range(runs):
        nests = space["invent"](np.random.default_rng([31, i]), **dict(R.BASE, mood=power, tau=minutes / 60, share=.5, pair=.5))
        a = R.arrays(R.table(nests))
        r = R.analyse(a)
        side = []
        for k in (-1, 1):
            p, q = R.shifted(a, k)
            ok = np.abs(a["t"][q] - a["t"][p]) <= R.CLOSE
            side.append(a["exch"][q][ok].mean())
        got.append([a["exch"].mean(), r["now"][0], r["close"][0], *side, r["more than a mood"] == "yes", r["after 3 minutes"] == "yes", r["verdict"] == "held"])
    m = 100 * np.mean(got, 0)
    print("%-6s %-5s %-6s | %-6.1f %+-6.1f %+-6.1f %5.1f, %5.1f  | %-6.1f %-6.1f %-6.1f | %s" % ("%dmin" % minutes, power, lower, *m, said[minutes]), flush=True)
