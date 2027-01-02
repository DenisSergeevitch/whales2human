#!/usr/bin/env python3
"""A second reading of the kept p values, written from plan.md alone by the supervisor.

It reads pvalues.txt (the step t of every study) and makes F80, F100, F120, D, the
resampled interval, its word and the nominal pair again, with its own code. It imports
nothing from roc.py. It runs no study: the studies behind pvalues.txt are checked by
roc.py's checks N and P against the published counts.

    python3 -I -B experiments/tag-ref-roc/recount.py experiments/tag-ref-roc/pvalues.txt
    python3 -I -B experiments/tag-ref-roc/recount.py experiments/tag-ref-roc/pvalues.txt experiments/tag-ref-roc/roc.txt

With one argument it prints one line per pair of a reference with the matched one.
With two it also compares each line with the D line of roc.txt and ends with an error
when one differs. numpy is needed for the resampling draws only.
"""
import re
import sys
from math import comb

import numpy as np

TOP = 101
KEY = 830011
RESAMPLES = 2000
# The plan's table of g, by (cue world, share, size).
G = {}
for n, world in enumerate(("W0", "L50a", "L50b", "L75a", "L75b", "W1")):
    G[(world, "0.2", 7)] = 2 * n
    G[(world, "0.5", 7)] = 2 * n + 1
G[("W0", "0.2", 29)] = 12

LINE = re.compile(r"^P kind=(null|planted) cue=(\S+) share=(\S+) size=(\d+) ref=(\S+) seeds=(\d+)-(\d+): (.*)$")


def read_steps(path):
    nulls, plants = {}, {}
    for line in open(path):
        m = LINE.match(line.rstrip("\n"))
        if not m:
            continue
        kind, cue, share, size, ref, first, last, rest = m.groups()
        steps = [int(x) for x in rest.split()]
        if len(steps) != int(last) - int(first) + 1 or min(steps) < 1 or max(steps) > TOP:
            raise SystemExit(f"bad line: {line[:80]}")
        if kind == "null":
            nulls[(cue, int(size), ref)] = steps
        else:
            plants[(cue, share, int(size), ref)] = steps
    return nulls, plants


def at_most(steps):
    """counts[c] = studies with t <= c, c = 0..101."""
    counts = [0] * (TOP + 1)
    for t in steps:
        counts[t] += 1
    total = 0
    for c in range(TOP + 1):
        total += counts[c]
        counts[c] = total
    return counts


def found_at(a, f, target):
    low = max(c for c in range(TOP + 1) if a[c] <= target)
    w = (target - a[low]) / (a[low + 1] - a[low])
    return f[low] + w * (f[low + 1] - f[low])


def binom_two_sided(more, fewer):
    n = more + fewer
    if n == 0:
        return 1.0
    k = min(more, fewer)
    return min(1.0, 2 * sum(comb(n, i) for i in range(k + 1)) / 2 ** n)


def percentile(sorted_values, q):
    pos = (len(sorted_values) - 1) * q / 100
    lo = int(pos)
    hi = min(lo + 1, len(sorted_values) - 1)
    return sorted_values[lo] + (pos - lo) * (sorted_values[hi] - sorted_values[lo])


def role_refs(cue):
    refs = [cue]
    for ref in ("W1", "W0"):
        if ref != cue:
            refs.append(ref)
    return refs


def main(argv):
    nulls, plants = read_steps(argv[1])
    out = {}
    for (cue, share, size), g in sorted(G.items(), key=lambda kv: kv[1]):
        refs = role_refs(cue)
        null_arr = {r: np.array(nulls[(cue, size, r)]) for r in refs}
        plant_arr = {r: np.array(plants[(cue, share, size, r)]) for r in refs}
        curve = {r: (at_most(nulls[(cue, size, r)]), at_most(plants[(cue, share, size, r)])) for r in refs}
        F = {r: {t: found_at(*curve[r], t) for t in (80, 100, 120)} for r in refs}
        rng = np.random.default_rng([KEY, g])
        boot = {r: [] for r in refs}
        for _ in range(RESAMPLES):
            pick_null = rng.integers(0, 2000, size=2000)
            pick_plant = rng.integers(0, 1000, size=1000)
            for r in refs:
                boot[r].append(found_at(at_most(null_arr[r][pick_null].tolist()), at_most(plant_arr[r][pick_plant].tolist()), 100))
        for r in refs[1:]:
            d = sorted(x - y for x, y in zip(boot[r], boot[cue]))
            lo, hi = percentile(d, 2.5), percentile(d, 97.5)
            word = "fewer at an equal false-alarm rate" if hi < 0 else "more at an equal false-alarm rate" if lo > 0 else "not told apart"
            mine = [t <= 5 for t in plants[(cue, share, size, r)]]
            base = [t <= 5 for t in plants[(cue, share, size, cue)]]
            more = sum(1 for x, y in zip(mine, base) if x and not y)
            fewer = sum(1 for x, y in zip(mine, base) if y and not x)
            p = binom_two_sided(more, fewer)
            nominal = "not-told-apart" if p > 0.05 else ("more" if more > fewer else "fewer")
            out[(cue, share, size, r)] = (
                f"F100={F[r][100]:.2f} matched={F[cue][100]:.2f} D={F[r][100] - F[cue][100]:+.2f} "
                f"interval={lo:+.2f}..{hi:+.2f} [{word}] D80={F[r][80] - F[cue][80]:+.2f} D120={F[r][120] - F[cue][120]:+.2f} | "
                f"nominal found={sum(mine)} matched={sum(base)} diff={more - fewer:+d} more={more} fewer={fewer} [{nominal}]"
            )
            print(f"R cue={cue} share={share} size={size} ref={r} {out[(cue, share, size, r)]}")
    if len(argv) < 3:
        return 0
    theirs = {}
    pattern = re.compile(r"^D cue=(\S+) share=(\S+) size=(\d+) ref=(\S+) role=\S+ (.*)$")
    for line in open(argv[2]):
        m = pattern.match(line.rstrip("\n"))
        if m:
            theirs[(m.group(1), m.group(2), int(m.group(3)), m.group(4))] = m.group(5)
    same = 0
    for key, text in out.items():
        if theirs.get(key) == text:
            same += 1
        else:
            print(f"DIFFERS {key}\n  recount: {text}\n  roc.txt: {theirs.get(key)}")
    extra = sorted(set(theirs) - set(out))
    print(f"recount: {same} of {len(out)} D lines the same; lines of roc.txt without a recount: {len(extra)}")
    return 0 if same == len(out) and not extra else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
