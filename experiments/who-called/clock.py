#!/usr/bin/env python3
"""Is it the whale, or only the time? Sound may drift, so that a call resembles whatever was heard last, whoever made it.

    python3 clock.py time                              without any voice: how well does an ear do that knows nothing but how long ago a call was?
    python3 clock.py practice near.csv far.csv         rule 4 on 19 July 2017
    python3 clock.py test near.csv far.csv OUT.csv     rule 4 of plan.md (note after the first count) on the other encounters, every case as a line

A case of rule 4: a call, the last call of another whale (1 ms or more away, not more than 300 s ago), and the last call from its own direction (within .3 ms) that had ended before that one began, not more than 300 s ago.
So the call of the other whale is always the younger one. An ear that goes by the time is wrong in every case, an ear that hears nothing is right in half.
"""
import csv, sys, warnings
import numpy as np
import whose as W

FAR = 300.
warnings.filterwarnings("ignore", "All-NaN")        # whose.py also looks for stays, and here are none


def against(by, same=W.SAME):
    o = []
    for e, v in by.items():
        a, b, m = (np.array([float(r[k]) for r in v]) for k in ("start", "end", "delay_ms"))
        for x in range(len(v)):
            ago = a[x] - b; B = np.flatnonzero((ago > 0) & (np.abs(m - m[x]) >= W.OTHER) & (ago <= FAR))
            if not len(B): continue
            j = min(B, key=lambda y: ago[y]); A = np.flatnonzero((np.abs(m - m[x]) <= same) & (ago <= FAR) & (b < a[j]))
            if len(A): i = min(A, key=lambda y: ago[y]); o.append((e, v[x], v[i], v[j], False, ago[i], ago[j]))
    return o


def equal(by, most=1.5):
    """One case for each call: an own earlier call and one of another whale that are about equally old, the pair with the most equal ages."""
    o = []
    for e, v in by.items():
        a, b, m = (np.array([float(r[k]) for r in v]) for k in ("start", "end", "delay_ms"))
        for x in range(len(v)):
            ago = a[x] - b; A, B = (np.flatnonzero((ago > 0) & (ago <= FAR) & s) for s in (np.abs(m - m[x]) <= W.SAME, np.abs(m - m[x]) >= W.OTHER))
            if len(A) and len(B):
                r = np.abs(np.log(ago[A][:, None] / ago[B][None])); i, j = np.unravel_index(r.argmin(), r.shape)
                if r[i, j] <= np.log(most): o.append((e, v[x], v[A[i]], v[B[j]], False, ago[A[i]], ago[B[j]]))
    return o


def say(name, K, D):
    c = W.Count(K, D)
    if len(c.D) < 2: print(f"{name}: {len(c.D)} cases"); return np.nan, 0., 0
    k = np.arange(len(c.D)); x = c.measures(k)[1]; L = [c.limits(g)[:, 1] for g in (c.e, c.block)]; print(f"{name}: right whale in {int((c.D > 0).sum())} of {len(c.D)} = {100 * x:.0f} of 100 (" + "; ".join(f"{100 * l[0]:.0f} to {100 * l[1]:.0f}" for l in L) + f"), {len(set(c.e))} encounters"); return x, min(l[0] for l in L), len(c.D)


def time():
    """Rule 1 of the plan, asked of an ear that has no voice to go by."""
    by, *_ = W.calls()
    for name, B in (("19 July 2017", {W.PRACTICE: by[W.PRACTICE]}), ("the other encounters", {e: v for e, v in by.items() if e != W.PRACTICE})):
        K = W.cases(B); a, b, s = (np.array(q) for q in zip(*((k[5], k[6], k[4]) for k in K))); q = lambda v: "{:.0f} s ({:.0f} to {:.0f})".format(np.median(v), *np.percentile(v, (25, 75))); print(f"{name}: {len(K)} cases. In stays the own call was {q(a[s])} ago and the other's {q(b[s])}, in turns {q(a[~s])} and {q(b[~s])}")
        for words, g in (("the logarithm of the time", lambda t: -np.log(np.maximum(t, .3))), ("the time", lambda t: -t), ("a likeness that is gone after about 10 s", lambda t: np.exp(-t / 10)), ("a likeness that is gone after about 30 s", lambda t: np.exp(-t / 30))): c = W.Count(K, g(a) - g(b)); x = c.measures(np.arange(len(K))); print(f"   an ear that knows only {words}: stays told from turns {x[0]:.2f}, right whale {100 * x[1]:.0f} of 100, in turns {100 * x[3]:.0f}")


def count(B, near, far, out=None):
    V, U = W.sounds(near), W.sounds(far); K = against(B); D = W.differences(K, V); z = W.score(D); has = np.isfinite(z); first = {(k[0], k[1]["start"]) for k in W.cases(B) if not k[4]}; seen = np.array([(k[0], k[1]["start"]) in first for k in K]); own = np.array([k[5] for k in K]); part = lambda s: ([k for k, q in zip(K, s) if q], z[s])
    print(f"{len(K)} cases, {has.sum()} with sound. The own call was {np.median(own[has]):.0f} s ago in the middle, the other's {np.median([k[6] for k, q in zip(K, has) if q]):.0f} s. First range: encounters drawn by lot, second: stretches of five minutes\n")
    x, low, n = say("RULE 4  the clock points to the other whale", K, z); new = say("   the cases that were no turn of the first count", *part(~seen)); say("   the turns of the first count", *part(seen))
    print("   " + ("held" if x >= .6 and low > .5 and new[0] > .5 and n >= 100 else "undecided, too few cases" if n < 100 else "not held") + "\n\nWithout a vote")
    for lo, hi in ((0, 60), (60, 120), (120, 300)): say(f"own call {lo} to {hi} s ago", *part((own > lo) & (own <= hi)))
    c = [k[0] for k, q in zip(K, has) if q]; big = max(sorted(set(c)), key=c.count); say(f"without the biggest encounter, {big}", *part(np.array([k[0] != big for k in K]))); say("row of pulses alone", K, D[:, 0]); say("tone alone", K, D[:, 1]); say("all at the far end of the line", K, W.score(W.differences(K, U))); say("the call at the far end, the earlier ones at the near end", K, W.score(W.differences(K, U, V))); Q = against(B, .15); say("directions within .15 ms", Q, W.score(W.differences(Q, V)))
    for n, d in W.rivals(K).items(): say(n, K, np.where(has, d, np.nan))
    Q = equal(B); say("\nAn own call and another whale's about equally old, one at most 1.5 times as old as the other", Q, W.score(W.differences(Q, V))); print("\nEvery encounter"); [print(f"   {e}: {int((z[has & np.array([k[0] == e for k in K])] > 0).sum())} of {c.count(e)}") for e in sorted(set(c))]
    if out:
        with open(out, "w", newline="") as h:
            w = csv.writer(h, lineterminator="\n"); w.writerow("encounter call own_call other_call own_s other_s turn_of_first_count row tone score right".split())
            for (e, y, i, j, _, a, b), (r, t), s, q in zip(K, D, z, seen): w.writerow([e, y["start"], i["start"], j["start"], round(a, 2), round(b, 2), int(q), *(("", "", "", "") if not np.isfinite(s) else (round(r, 4), round(t, 4), round(s, 3), int(s > 0)))])


if __name__ == "__main__":
    if sys.argv[1:] == ["time"]: time()
    elif sys.argv[1:2] in (["practice"], ["test"]): by = W.calls()[0]; day = sys.argv[1] == "practice"; count({e: v for e, v in by.items() if (e == W.PRACTICE) == day}, *sys.argv[2:])
    else: sys.exit(__doc__)
