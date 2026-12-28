#!/usr/bin/env python3
"""The calls of the first reading beside those of the second one, for which the running sum of the finder was mended (mended.py): what falls out, what comes in, and what became of each.

    python3 compare.py first/whole.csv mended/whole.csv mended-calls.csv        in the folder of work.py, without sound
"""
import csv, sys
import numpy as np
from collections import Counter
from every_call import CLASSES, place
from score import delay, encounters, heard, key, load, readable

NEAR = .003                                                         # s: the same call starts within this
WORDS = ("cannot be read, other clicks hide the time after it", "cannot be read, other sound right before its clicks", "no echo heard", "echo before 100 ms", "echo at 100 ms or later")


def main(first, second, out):
    A, B = encounters(load(first)), encounters(load(second)); at = {}
    for r in B: at.setdefault((r["deployment"], r["file"]), []).append(r)
    pairs, gone, used = [], [], set()
    for r in A:
        s = next((s for s in at.get((r["deployment"], r["file"]), []) if abs(s["start"] - r["start"]) < NEAR and s["clicks"] == r["clicks"]), None)
        if s is None: gone.append(r)
        else: pairs.append((r, s)); used.add(id(s))
    new = [s for s in B if id(s) not in used]; print(f"{len(A)} calls in {len({r['encounter'] for r in A})} encounters, then {len(B)} in {len({r['encounter'] for r in B})}: {len(gone)} fall out, {len(new)} come in, {len(pairs)} stay")
    for name, C in (("fall out", gone), ("come in", new)): n = Counter(place(r) for r in C); print(f"   {name}: " + ", ".join(f"{n[k]} {WORDS[k]}" for k in sorted(n)) + f"; level {min(r['level'] for r in C):.1f} to {max(r['level'] for r in C):.1f} dB, {sum(r['level'] < 25 for r in C)} of {len(C)} below 25")
    other = [(r, s) for r, s in pairs if place(r) != place(s)]; print(f"   of those that stay {len(other)} get another class: " + "; ".join(f"{key(r)} {WORDS[place(r)]} -> {WORDS[place(s)]}" for r, s in other))
    moved = [(r, s) for r, s in pairs if place(r) == place(s) > 2 and abs(delay(r) - delay(s)) > 1]; print(f"   and of those with an echo in both {len(moved)} have it more than 1 ms elsewhere: " + "; ".join(f"{key(r)} {delay(r):.1f} -> {delay(s):.1f} ms" for r, s in moved))
    for k in ("level", "clutter"): d = np.array([abs(s[k] - r[k]) for r, s in pairs if r[k] is not None and s[k] is not None]); print(f"   {k}: {(d <= .1).mean():.1%} within .1 dB of the first reading, at most {d.max():.1f} dB away")
    with open(out, "w", newline="") as f:
        W = csv.writer(f, lineterminator="\n"); W.writerow("what deployment file start encounter kind clicks gaps level clutter echo_ms became".split())
        for what, C in (("in", new), ("out", gone)):
            for r in C: W.writerow([what, r["deployment"], r["file"], f"{r['start']:.4f}", r["encounter"], r["kind"], int(r["clicks"]), r["gaps"], r["level"], r["clutter"], f"{delay(r):.1f}" if place(r) > 2 else "", WORDS[place(r)]])


if __name__ == "__main__": main(*sys.argv[1:4])
