"""A reviewer's attacks, chosen after reading the result. Uses the sets and tests of score.py.

  review_attack.py BIRDS SETS SLOW_SETS

1. Real pairs with every quick answer taken away: one bird's whole recording is moved by 3 to 10 s. The birds still share
   their busy minutes. A test that notices answers should fall silent.
2. Birds that never met, one of them moved round by 100 to 800 s, so that both no longer start at the start of a session.
   If the false alarms stay, they do not come from birds that call in the same part of a session.
3. The direct count: share of calls answered 0.1 to 0.3 s after their end, pair by pair, and what wrong names could add.
"""
import random
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import score as s  # noqa: E402

data, n, slow = s.read(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3])


def moved(x, d):
    return sorted((a + d, e + d) if a + d < s.LENGTH and a + d >= 0 else ((a + d) % s.LENGTH, (a + d) % s.LENGTH + e - a) for a, e in x)


def one(test, kind, i, lo, hi):
    rng, f = random.Random(f"attack {i}"), s.USUAL[test.split()[0]] / s.BIRD
    s.t2381.scaled = True
    pairs = [(u, moved(v, rng.uniform(lo, hi) * rng.choice((-1, 1)))) if hi else (u, v) for u, v in s.make(data, kind, i)]
    return s.TESTS[test]([tuple([(a * f, e * f) for a, e in x] for x in p) for p in pairs], i)


print("3. calls answered 0.1 to 0.3 s after their end")
rows = []
for a, b, k, u, v in data["real"]:
    h = 0
    for x, y in ((u, v), (v, u)):
        y0 = np.array([c[0] for c in y])
        h += sum(np.searchsorted(y0, e + .3) > np.searchsorted(y0, e + .1) for _, e in x)
    rows.append((h, len(u) + len(v), "".join(sorted((a, b)))))
H, N = (sum(r[i] for r in rows) for i in (0, 1))
print(f"   all real pairs {H} of {N} = {H / N:.1%}; by session, middle {np.median([h / m for h, m, _ in rows]):.1%}, "
      f"sessions under 3%: {sum(h / m < .03 for h, m, _ in rows)} of {len(rows)}")
for q in sorted({r[2] for r in rows}):
    h, m = (sum(r[i] for r in rows if r[2] == q) for i in (0, 1))
    print(f"   {q}: {h} of {m} = {h / m:.1%}; without this pair {(H - h) / (N - m):.1%}")
own = [(sum(np.searchsorted(t, e + .3) > np.searchsorted(t, e + .1) for _, e in x[3]), len(x[3])) for x in data["alone"] for t in [np.array([c[0] for c in x[3]])]]
print(f"   a lonely bird follows its own call after 0.1 to 0.3 s in {sum(a for a, _ in own) / sum(b for _, b in own):.1%} of calls", flush=True)

for title, kinds, lo, hi in (("1. real pairs", ("real",), 3, 10), ("2. never met", ("lonely", "strangers"), 100, 800)):
    print(title)
    for test in ("T-124", "T-178", "T-1027", "T-2381", "T-2381 whole", "T-465", "T-548"):
        m = slow if test in ("T-465", "T-548") else n
        if title[0] == "2" and test == "T-548":
            continue
        for kind in kinds:
            s.summary([one(test, kind, i, 0, 0) for i in range(m)], f"{test} {kind}, as is")
            s.summary([one(test, kind, i, lo, hi) for i in range(m)], f"{test} {kind}, moved")
