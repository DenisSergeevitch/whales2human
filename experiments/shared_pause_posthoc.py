"""T-1268 post hoc checks, chosen after the primary score (not in the frozen plan).

Usage: python3 -I experiments/shared_pause_posthoc.py INPUTS
1. Role-change rate by pause length.
2. Primary common-support comparison scored separately by who made the last coda
   (wearer, Focal = 1, or another role).
3. Own-pace rival: add the last caller's own previous pause (from its latest earlier
   coda in the series; targets without one get the training median and a flag) to
   both models, then ask whether the current pause still adds in common support.
"""
import importlib.util
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("shared_pause", HERE / "shared_pause.py")
sp = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sp)


def main():
    root = Path(sys.argv[1]).resolve()
    if root.is_relative_to(HERE.parent):
        raise SystemExit("keep inputs outside the repository")
    targets, _ = sp.load(root)

    print("1. ROLE-CHANGE RATE BY PAUSE (all targets, pooled; counts are arrivals)")
    edges = [0, 0.5, 1, 1.5, 2, 2.5, 3, 3.5, 4, 5, 6, 8, 10.01]
    for lo, hi in zip(edges, edges[1:]):
        g = [t for t in targets if lo <= t["p"] < hi]
        if g:
            k = sum(t["y"] for t in g)
            dates = len({t["date"] for t in g})
            print(f"  {lo:5.2f}-{hi:5.2f} s: {k:4d}/{len(g):4d} = {k / len(g):.3f} on {dates} dates")

    print("\n2. COMMON SUPPORT, SCORED BY WHO MADE THE LAST CODA (same fits as the primary)")
    fl = sp.folds(targets, .10, True)
    prim = sp.lodo(fl)
    for label, want in (("last coda by the wearer", 1.0), ("last coda by another role", 0.0)):
        gains, wins, n = [], 0, 0
        for date, train, test, lim in fl:
            r = prim[date]
            sub = [t for t in test if t["x"][0] == want]
            if r[2] is None or not sp.scorable(sub):
                continue
            m0, m1 = r[5]
            g = sp.brier(m0, sub, False) - sp.brier(m1, sub, True)
            gains.append(g)
            wins += g > 0
            n += len(sub)
        print(f"  {label}: {n} targets, {len(gains)} scored dates, mean gain "
              f"{sum(gains) / len(gains):+.6f}, better on {wins}/{len(gains)}")

    print("\n3. OWN-PACE RIVAL IN COMMON SUPPORT")
    have = sum(t["own"] is not None for t in targets)
    print(f"  targets with an earlier coda by the last caller in the series: {have}/{len(targets)}")
    gains, wins, coefs = [], 0, []
    for date, train, test, lim in fl:
        if not sp.scorable(test):
            continue
        med = sorted(t["own"] for t in train if t["own"] is not None)
        med = med[len(med) // 2]

        def aug(ts):
            out = []
            for t in ts:
                u = dict(t)
                miss = t["own"] is None
                u["x"] = t["x"] + [math.log1p(med if miss else max(t["own"], 0.0)), float(miss)]
                out.append(u)
            return out
        tr, te = aug(train), aug(test)
        m0, m1 = sp.fit(tr, False), sp.fit(tr, True)
        g = sp.brier(m0, te, False) - sp.brier(m1, te, True)
        gains.append(g)
        wins += g > 0
        coefs.append(m1[0][-1])
        print(f"  {date}: n {len(te):3d}  gain {g:+.6f}  pause coef {m1[0][-1]:+.4f}  "
              f"own-pace coef in M1 {m1[0][-3]:+.4f}")
    print(f"  G = {sum(gains) / len(gains):+.6f} on {len(gains)} dates; better on {wins}/{len(gains)}; "
          f"pause coef < 0 in {sum(c < 0 for c in coefs)}/{len(coefs)}")

    print("\n4. FIXED RANGES CHOSEN AFTER TABLE 1 (pauses from LO to 10 s, same models and scoring)")
    for lo in (2.0, 2.5, 3.0):
        sub = [t for t in targets if lo <= t["p"] <= 10]
        fl4 = [(d, tr, te, (lo, 10.0)) for d, tr, te, _ in sp.folds(sub, .10, False)]
        res = sp.lodo(fl4)
        sc = [r for r in res.values() if r[2] is not None]
        hits = 0
        null = [sp.one_perm((fl4, res, sp.SEED + i)) for i in range(200)]
        g = sp.gain(res)
        hits = sum(x >= g for x in null)
        print(f"  {lo:.1f}-10 s: {len(sub)} targets, {sum(t['y'] for t in sub)} changes; scored dates {len(sc)}; "
              f"G = {g:+.6f}; better on {sum(r[2] > r[3] for r in sc)}/{len(sc)}; pause coef < 0 in "
              f"{sum(r[4] < 0 for r in sc)}/{len(sc)}; permutation p = {hits}/200")


if __name__ == "__main__":
    main()
