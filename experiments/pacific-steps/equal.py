#!/usr/bin/env python3
"""Are the equal calls of the coarse days copies, or are they equal by chance because of the steps?

  equal.py TABLE     TABLE is pacific_coda_data.csv of S02

It counts pairs of calls of one day, one clan and one type that are equal in every gap: on the coarse days, on all other days after the same steps are laid on their gaps, and on all other
days as they are. If the steps alone make calls equal, the first two agree. Standard library only.
"""
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent)); import coarse


def step(ms): return 5 * round(12.5 * round(ms / 12.5) / 5 + 1e-9)                         # to 12.5 ms, then to the 5 ms the table shows


def groups(head, rows, flag, gaps, when, which, change):
    clan, kind, n = (head.index(k) for k in ("clan_name", "coda_type", "nclicks")); g = defaultdict(list)
    for r, c in zip(rows, flag):
        d = coarse.day(r[when])
        if c != which or d is None or r[clan] in ("", "NA", "#N/A") or (not which and coarse.FIRST <= d <= coarse.LAST): continue
        g[d, r[clan], int(float(r[n]))].append((r[kind], tuple(change(1000 * float(r[i])) for i in gaps[:int(float(r[n])) - 1])))
    return g


def share(g):
    equal, pairs = Counter(), Counter()
    for (_, _, k), calls in g.items():
        pairs[k] += sum(m * (m - 1) // 2 for m in Counter(kind for kind, _ in calls).values()); equal[k] += sum(m * (m - 1) // 2 for m in Counter(calls).values())
    return equal, pairs


def main(path):
    head, rows = coarse.read(path); flag, gaps, when = coarse.coarse(head, rows); get = lambda which, change: share(groups(head, rows, flag, gaps, when, which, change))
    three = get(True, lambda ms: 5 * round(ms / 5)), get(False, step), get(False, lambda ms: round(ms, 3))
    print("clicks | coarse days | other days with the same steps laid on | other days as they are")
    for k in range(3, 9): print(k, "|", " | ".join(f"{e[k]} of {a[k]} = {e[k] / max(a[k], 1):.3%}" for e, a in three))


if __name__ == "__main__":
    if len(sys.argv) != 2 or sys.argv[1] == "--help": print(__doc__); sys.exit(sys.argv[1:] != ["--help"])
    main(sys.argv[1])
