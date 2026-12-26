#!/usr/bin/env python3
"""The sound against two earlier calls that are about equally old. No vote.

    python3 same_age.py near.csv same-age.csv far.csv every-case.csv clock-every-case.csv > same_age.txt

The note on rule 4 in plan.md promises this count, and clock.py makes it: for each call an earlier one of its own whale and one of another whale, both not more than 300 s old, one at most 1.5 times as old as the other. Of all such pairs the one with the most equal ages.
Here the same count stands by age, by encounter and by pair, and every case is a line of same-age.csv. Written on 26 December 2026.
The last part counts again what @alitsvin found in this table the same day (#3144): some comparisons stand in the other two counts, too, and calls are used more than once.
"""
import csv, sys
import numpy as np
import clock, whose as W

AGES = (0, 60), (60, 120), (120, 300)       # s, of the older one of the two


def closer(Q, z, V, U, tables):
    """After #3144: which comparisons had been counted before, what is left without them, and how often the younger call is the right one."""
    right, young, e = z > 0, np.array([k[5] < k[6] for k in Q]), np.array([k[0] for k in Q]); three = [tuple((k[0], k[i]["start"]) for i in (1, 2, 3)) for k in Q]
    before = {tuple((r["encounter"], r[c]) for c in ("call", "own_call", "other_call")) for f in tables for r in csv.DictReader(open(f))}; old = np.array([t in before for t in three]); both = lambda s: f"the sound is right in {right[s].sum()}, the younger call in {young[s].sum()} of {s.sum()}"
    print(f"\nCounted before, with the same three calls, in rules 1 to 3 or in rule 4: {both(old)}\nNot counted before: {both(~old)}"); clock.say("   the sound with its ranges", [k for k, o in zip(Q, old) if not o], z[~old]); print("   without " + "\n   without ".join(f"{n}: {both(~old & (e != n))}" for n in sorted(set(e))))
    used, take = set(), np.zeros(len(Q), bool)
    for i in sorted(range(len(Q)), key=lambda i: (three[i][0][0], float(three[i][0][1]))):
        if not used & set(three[i]): take[i] = True; used |= set(three[i])
    far = W.score(W.differences(Q, U, V)) > 0
    print(f"No call twice, taken in the order of time: {both(take)}\nThe new call heard at the far end of the line, the earlier ones at the near end: right in {far.sum()}. {(far & ~right).sum()} wrong answers become right and {(~far & right).sum()} right ones wrong")


def main(near, out, far, *tables):
    by = W.calls()[0]; V = W.sounds(near); Q = clock.equal({e: v for e, v in by.items() if e != W.PRACTICE}); z = W.score(W.differences(Q, V)); has = np.isfinite(z); clock.say("Two earlier calls about equally old", Q, z)
    Q, z = [k for k, q in zip(Q, has) if q], z[has]; right = z > 0; own, other = (np.array([k[i] for k in Q]) for i in (5, 6)); old = np.maximum(own, other); e = np.array([k[0] for k in Q]); names = sorted(set(e))
    print(f"In the middle the own call was {np.median(own):.0f} s old and the other one {np.median(other):.0f} s. The own one was the younger in {(own < other).sum()} of {len(Q)}\n\nBy the age of the older one"); [print(f"   {a} to {b} s: {right[s].sum()} of {s.sum()}") for a, b in AGES for s in [(old > a) & (old <= b)]]
    x = np.array([right[e == n].mean() for n in names]); D = x[np.random.default_rng(0).integers(0, len(x), (10000, len(x)))].mean(1); print("\nBy encounter: " + ", ".join(f"{n} {right[e == n].sum()} of {(e == n).sum()}" for n in names)); print("Every encounter the same: {:.0f} of 100 ({:.0f} to {:.0f})".format(100 * x.mean(), *(100 * np.percentile(D, (2.5, 97.5)))))
    P = {}; [P.setdefault((k[0], k[2]["start"], k[3]["start"]), []).append(r) for k, r in zip(Q, right)]; print(f"{len(P)} pairs of earlier calls. Each pair counted once: {100 * np.mean([np.mean(v) for v in P.values()]):.0f} of 100")
    with open(out, "w", newline="") as h: w = csv.writer(h, lineterminator="\n"); w.writerow("encounter call own_call other_call own_s other_s score right".split()); w.writerows([k[0], k[1]["start"], k[2]["start"], k[3]["start"], round(k[5], 2), round(k[6], 2), round(float(s), 3), int(r)] for k, s, r in zip(Q, z, right))
    closer(Q, z, V, W.sounds(far), tables)


if __name__ == "__main__": main(*sys.argv[1:])
