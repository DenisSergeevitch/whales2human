"""After the independent review of T-2619, no vote: what the review asked for.

    python3 -I after_review.py

Reads only the tables here and in ../slow-listeners. Needs numpy. About one minute."""
import csv
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE)]
import answers as A


def both(hit, q, week, keep):
    """Test of "as many by chance" when close pairs that arise by chance are lost as often as answers"""
    return A.decide(hit, A.share(q, 0, keep), week, 1.0)[1:3], A.share(q, 0, keep).sum()


def loss():
    print("1. The same loss in both tests")
    for name, R in (("all callers more than 15 degrees apart", A.read()), ("callers more than 40 degrees apart", A.read(apart=40))):
        C, hit, q, week = A.test(R)
        for keep in (1.0, 0.86, 0.80, 0.75):
            (p, p2), n = both(hit, q, week, keep)
            no, no2 = A.decide(hit, q, week, keep)[3:]
            print(f"   {name}, {keep:.0%} listed: {hit.sum()} of {len(hit)}, {n:.1f} by chance, p {p:.3f} ({p2:.3f} without the best week); as few if a third answered {no:.3f} ({no2:.3f})")


def doubtful():
    print("2. Clear and doubtful rows. A row is clear if it is still found in less than CUT of the trials with moved clicks")
    H = {(r["recording"], r["begin_s"]): float(r["still_found_when_moved"]) for r in csv.DictReader(open(HERE / "heard.csv"))}
    C, hit, q, week = A.test(A.read())
    still = lambda r: np.array([H[r["rec"], f"{b:.1f}"] for b in r["rows"][:, 0]])
    for cut in (0.2, 0.25, 0.3, 0.4):
        ok = np.array([(still(r) < cut).sum() >= 2 for r in C])                 # as in after.py: two clear callers or more
        rng = np.random.default_rng(3)
        pool = {(long, z): [(x, r["minute"] // 1440) for r in C if r["long"] == long for x, s in zip(r["rows"], still(r)) if (s < cut) == z] for long in (True, False) for z in (True, False)}
        like = []                                                              # chance from the callers of the 56 recordings, each replaced by one of its own kind
        for r in C:
            y = np.zeros((4000, len(r["rows"]), 4))
            for j, s in enumerate(still(r)):
                p = [x for x, d in pool[r["long"], bool(s < cut)] if d != r["minute"] // 1440]
                y[:, j] = np.array(p)[rng.integers(0, len(p), 4000)] if p else r["rows"][j]
            like.append(A.soon(y).mean())
        like = np.array(like)
        for name, k in (("two clear", ok), ("doubtful", ~ok)):
            print(f"   cut {cut:.2f}, {name:9s} {hit[k].sum():2d} of {k.sum():2d}, by chance {q[k].sum():4.1f} from all callers, {like[k].sum():4.1f} from callers of the same kind, p {A.spread(like[k])[hit[k].sum():].sum():.3f}")
    F = A.read(apart=40)
    C, hit, q, week = A.test(F)
    ok = np.array([(still(r) < 0.25).sum() >= 2 for r in C])
    for name, k in (("two clear", ok), ("doubtful", ~ok)):
        print(f"   more than 40 degrees apart, cut 0.25, {name:9s} {hit[k].sum():2d} of {k.sum():2d}, by chance {q[k].sum():4.1f} from all callers")


def detector():
    print("3. How often both callers are listed when one is added to the other's recording (overlap.csv), mean over pairs of recordings")
    O = [r for r in csv.DictReader(open(HERE / "overlap.csv")) if r["kind"] in ("near", "apart")]
    for name, close in (("rows that overlap or nearly do, against rows that do not (plan)", lambda r: r["kind"] == "near"), ("begins at most 60 s apart, against more (as the rule counts)", lambda r: abs(float(r["seconds_after"])) <= A.SOON)):
        d = {}
        for r in O:
            d.setdefault((r["first"], r["second"]), ([], []))[0 if close(r) else 1].append(int(r["first_found"]) * int(r["second_found"]))
        m = np.array([(np.mean(a), np.mean(b)) for a, b in d.values() if a and b])
        rng = np.random.default_rng(0)
        z = m[rng.integers(0, len(m), (10000, len(m)))].mean(1)
        lo, hi = np.percentile(z[:, 0] / z[:, 1], [2.5, 97.5])
        print(f"   {name}: {m[:, 0].mean() / m[:, 1].mean():.2f} (95% {lo:.2f} to {hi:.2f}), {len(m)} pairs")


def bigger(n=1000):
    print(f"4. A larger set, 100 recordings: our 56 and a copy of the first 44, put in other weeks but grouped in weeks the same way. {n} studies a row")
    R = A.read()
    one = [(r["long"], len(r["rows"]), r["minute"] // 10080) for r in A.cases(R)]
    more = one + [(a, b, w + 1000) for a, b, w in one[:44]]
    lengths = np.array([v["end"] - v["begin"] for r in R for v in r["all"]])
    for name, how in (("nobody answers", {}), ("nobody answers, 25% of close pairs lost", dict(lost=0.25)), ("a third answer", dict(answer=A.THIRD)), ("a third answer, 25% of close pairs lost", dict(answer=A.THIRD, lost=0.25))):
        rng = np.random.default_rng(12)
        w = [A.study(rng, more, lengths, **how) for _ in range(n)]
        print(f"   {name:42s} together {np.mean([v.startswith('BEGIN') for v in w]):.3f}, not answered {np.mean([v == 'NOT ANSWERED' for v in w]):.3f}, undecided {np.mean([v == 'undecided' for v in w]):.3f}")


if __name__ == "__main__":
    loss(), doubtful(), detector(), bigger()
