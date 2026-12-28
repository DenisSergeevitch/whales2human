#!/usr/bin/env python3
"""Every call in which W01 is not right gets the first reason that fits. No verdict hangs on it.

    python3 reasons.py calls.csv others.csv reasons.csv
"""
import collections, csv, sys
import numpy as np
import count, holes, words as W
from jump import JUMP, jump

BACK = 1 / W.HOLE                                 # the pace comes back: the middle of the gaps after the wide one is less than 1/1.6 of it
WRONG = ("a row of more than 25 clicks, as hunting whales make them. No call off Dominica is as long",
         "no jump: the call was slow already when its first gap of 100 ms came",
         "a jump, and then the call goes on slowly for three clicks and more",
         "a jump, and then the quick pace comes back: a pause inside the call, or clicks that nobody heard")
OPEN = ("a hole: the pace asks for clicks there, and the sound does not show them",
        "a click could hide in a wide gap, beside another whale's")


def reason(r):
    g = r["g"]
    if r["place"] == "wrong":
        if len(g) + 1 > count.LONGEST: return WRONG[0]
        x, _, k = jump(g)
        return WRONG[1] if x < JUMP else WRONG[2] if np.median(g[k:]) >= BACK * g[k - 1] else WRONG[3]
    left = [h for h in r["holes"].split() for _, _, a, b in [h.split(":")] if float(a) - float(b) < holes.MORE]
    return OPEN[0] if left else OPEN[1]


def main(calls, others, out):
    R = [r for r in count.table(calls, others) if r["place"] in ("wrong", "open")]
    with open(out, "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n"); w.writerow("sea deployment encounter utc file start clicks word left reason gaps_ms".split())
        for r in R: r["reason"] = reason(r); w.writerow([r["sea"], r["deployment"], r["encounter"], r["utc"], r["file"], r["start"], r["clicks"], r["place"], r["left"], r["reason"], r["gaps_ms"]])
    for word, names in (("wrong", WRONG), ("open", OPEN)):
        for sea in dict.fromkeys(r["sea"] for r in R):
            Q = [r for r in R if r["sea"] == sea and r["place"] == word]; c = collections.Counter(r["reason"] for r in Q); print(f"\n{sea}: {len(Q)} {word}")
            for n in names: q = [r for r in Q if r["reason"] == n]; print(f"   {c[n]:4d}   {n}" + (f" ({len({r['encounter'] for r in q})} encounters)" if q else ""))
        three = [r for r in R if r["place"] == word == "wrong"]
        if three: print(f"\nclicks that are left where W01 is wrong: " + ", ".join(f"{k}: {v}" for k, v in sorted(collections.Counter(int(r["left"]) for r in three).items())))


if __name__ == "__main__": main(*sys.argv[1:])
