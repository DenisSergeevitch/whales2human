"""The test that keeps the phase of the dive with 200,000 draws, every reading, also without 2021. Then, for the one reading that passes at the end of the dive, without each date and each stretch. fine.py EXPERIMENTS CLALL"""
import sys, math
import importlib.util, os
spec = importlib.util.spec_from_file_location("rules", os.path.join(os.path.dirname(os.path.abspath(__file__)), "rules.py")); R = importlib.util.module_from_spec(spec); spec.loader.exec_module(R)
import numpy as np
from itertools import product
from multiprocessing import get_context
R.ph.DRAWS = 200000
def job(k):
    _, deep = R.build(CLICKS, *k); out = []
    for how in ("start", "end"):
        q = R.ph.test(deep, how, np.random.default_rng(77)); d = list(q["each"])
        rest = R.ph.test([w for w in deep if w["date"] != "sw21_215"], how, np.random.default_rng(77))
        out.append((how, q["ratio"], q["low"], q["high"], d[int(np.argmin(q["out"]))], min(q["out"]), q["lo"], rest["high"]))
    return k, out
def less(a):
    name, keep = a; R.ph.DRAWS = 50000
    return name, R.ph.test([DEEP[i] for i in keep], "end", np.random.default_rng(78))
if __name__ == "__main__":
    CLICKS = {k: v for k, v in R.cs.read(sys.argv[2]).items() if any(k in g for gs in R.ht.NEAR.values() for g in gs)}
    keys = list(product(("cut", "moment", "kept"), ("cut", "whole"), ("all", "usual"), ("nine", "seven")))
    with get_context("fork").Pool(6) as p:
        for k, out in p.imap(job, keys):
            print(*(f"{x:6s}" for x in k), *(f"| {h}: {r:.3f}, lower limit {lo:.3f}, p high {hi:.4f}, lowest without {d} {m:.3f}, p high without sw21_215 {q:.3f}" for h, r, low, hi, d, m, lo, q in out), flush=True)
    PASS = ("kept", "whole", "usual", "seven"); DEEP = R.build(CLICKS, *PASS)[1]; n = range(len(DEEP))
    dates = [(f"without {d}", [i for i in n if DEEP[i]["date"] != d]) for d in sorted({w["date"] for w in DEEP})]
    single = [(f"without one stretch of {DEEP[k]['date']}, {len(DEEP[k]['clear'])} s", [i for i in n if i != k]) for k in n]
    with get_context("fork").Pool(6) as p: out = p.map(less, dates + single, 1)
    line = lambda name, q: print(f"  {name:42s} {q['ratio']:.3f} ({q['lo']:.3f}-{q['hi']:.3f}), p high {q['high']:.4f}")
    print("\nfrom the end,", *PASS)
    for name, q in out[:len(dates)]: line(name, q)
    rest = sorted(out[len(dates):], key=lambda x: -x[1]["high"])
    print(f"  one stretch left out: p stays at .025 or below in {sum(q['high'] <= .025 for _, q in rest)} of {len(rest)}, the three largest")
    for name, q in rest[:3]: line(name, q)
