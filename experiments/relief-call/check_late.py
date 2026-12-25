"""Added after the review of T-2758: which made-up world gives what was found once the nest is empty for 3 minutes?

  python3 -I check_late.py RUNS

Made-up pairs and rule are those of relief.py. "quick" is new: a planted link in which he comes about as fast after a
call as in the real table (half within 1.65 min, three quarters within 3 min). "Mood" is the weak shared mood of 3 h
that every planted link of the plan carries. Strengths are set so that all scenes show about the +17.3 points found.
No real table is read.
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

FOUND = 0.045
src = inspect.getsource(R.invent)
old = "rng.lognormal(math.log(1.9), 1.0)"
assert src.count(old) == 1
space = dict(vars(R))
exec(src.replace(old, "rng.lognormal(math.log(1.65), .85)"), space)

scenes = [("he stands by, 15% of cases", R.invent, R.SCENES["athand"]),
          ("he stands by, 11%, and mood", R.invent, dict(R.SCENES["athand"], near=.11, mood=.7)),
          ("link of 10 points, and mood", R.invent, dict(R.SCENES["link"], link=.10)),
          ("the same, he comes quickly", space["invent"], dict(R.SCENES["link"], link=.10)),
          ("quick link, no mood", space["invent"], dict(R.SCENES["link"], link=.16, mood=0.0))]
runs = int(sys.argv[1])
print("runs", runs, "| real table: +17.3 points, after 3 minutes +4.5, undecided")
print("%-30s %6s | after 3 min: mean, middle 95%% of sets | +4.5 or more | yes   undecided  no | held" % ("made-up pairs", "effect"))
for name, make, par in scenes:
    got, say = [], []
    for i in range(runs):
        r = R.analyse(R.arrays(R.table(make(np.random.default_rng([41, i]), **dict(R.BASE, **par)))))
        got.append((r["D"][0], r["late"][0], r["verdict"] == "held"))
        say.append(r["after 3 minutes"])
    g = np.array(got, float)
    lo, hi = np.percentile(g[:, 1], [2.5, 97.5])
    print("%-30s %+6.1f | %+5.1f (%+.1f to %+.1f) | %5.1f%% | %5.1f%% %5.1f%% %5.1f%% | %5.1f%%" % (
        name, 100 * g[:, 0].mean(), 100 * g[:, 1].mean(), 100 * lo, 100 * hi, 100 * (g[:, 1] >= FOUND).mean(),
        *[100 * say.count(k) / runs for k in ("yes", "undecided", "no")], 100 * g[:, 2].mean()), flush=True)
