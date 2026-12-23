"""Chosen after the score: the silence before leaving and the codas just after it. after.py S06 retag.csv. Counts only."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import last_minute as m  # noqa: E402

rng = np.random.default_rng(20261222)
depth, codas = m.load(sys.argv[1], sys.argv[2])
rows = m.shared(depth)
second = {}
for d, g in m.PAIRS.items():
    for k in g:
        second[d + k] = np.array([x[1] for x in m.stays(d + k, *depth[d + k])])
hears = {t: codas[t][:, 0] for t in codas}


def count(w, a, b):
    return int(np.searchsorted(w, b, "right") - np.searchsorted(w, a, "right"))


print("stays with a coda, by time from the first departure, minutes")
bins = [(-10, -5), (-5, -2), (-2, 0), (0, 1), (1, 2), (2, 5), (5, 10)]
for name, use in (("together", [r for r in rows if r[4]]), ("apart", [r for r in rows if not r[4]])):
    print(f"  {name:9s} " + ", ".join(f"{a} to {b}: {sum(count(m.heard(codas, r[1]), r[3] + 60 * a, r[3] + 60 * b) > 0 for r in use)}" for a, b in bins) + f"  of {len(use)}")

print("does a coda come before the second whale has left?")
n = before = 0
for d, tags, begin, end, both, first in rows:
    if both:
        other = tags[1] if first == tags[0] else tags[0]
        gone = second[other][np.argmin(np.abs(second[other] - end))]
        w = m.heard(codas, tags)
        k = w[(w > end) & (w <= end + 120)]
        n += len(k) > 0
        before += len(k) > 0 and k[0] <= gone
print(f"  of {n} joint departures followed by a coda within 2 min, the coda came before the second whale left in {before}")

print("every departure of a tag with codas, own clock only, one tag at a time")
where = []
for t in sorted(codas):
    span = hears[t].min(), hears[t].max()
    for x in second[t]:
        if span[0] - 600 <= x <= span[1] + 600:          # where the table still lists codas on this tag
            where.append((t, x))
for a, b in ((-300, 0), (-120, 0), (-60, 0), (0, 60), (0, 120), (0, 300)):
    hit = sum(count(hears[t], x + a, x + b) > 0 for t, x in where)
    lo = {t: (hears[t].min(), hears[t].max()) for t in codas}
    luck = [sum(count(hears[t], y + a, y + b) > 0 for t, y in ((t, rng.uniform(*lo[t])) for t, _ in where)) for _ in range(4999)]
    print(f"  {a:5d} to {b:4d} s: {hit:2d} of {len(where)}, at random times between the first and last coda {np.mean(luck):4.1f}, as many p {(1 + np.sum(np.array(luck) >= hit)) / 5000:.4f}, as few p {(1 + np.sum(np.array(luck) <= hit)) / 5000:.4f}")

print("silence before leaving, among joint stays with a coda in the stay")
use = [r for r in rows if r[4] and count(m.heard(codas, r[1]), r[2], r[3])]
share = []
for r in use:
    w = m.heard(codas, r[1])
    w = w[(w >= r[2]) & (w <= r[3])]
    # order kept, all codas of the stay moved round together: how often does the last silence come out this long or longer?
    turn = rng.uniform(0, r[3] - r[2], 9999)
    last = r[3] - r[2] - ((w[:, None] - r[2] + turn) % (r[3] - r[2])).max(0)
    share.append((last >= 300).mean())
share = np.array(share)
print(f"  at least 5 min in {sum(r[3] - max(x for x in m.heard(codas, r[1]) if x <= r[3]) >= 300 for r in use)} of {len(use)}, by luck {share.sum():.1f}, all of them p {np.prod(share):.5f}")

print("clock: joint departures followed by a coda within 2 min if codas are moved")
for move in (-600, -300, -120, -60, -30, 0, 30, 60, 120, 300, 600):
    print(f"  {move:+5d} s: before {sum(count(m.heard(codas, r[1]) + move, r[3] - 120, r[3]) > 0 for r in rows if r[4])}, after {sum(count(m.heard(codas, r[1]) + move, r[3], r[3] + 120) > 0 for r in rows if r[4])}")

print("a coda within 2 min after the first departure, together against apart")
hit = np.array([count(m.heard(codas, r[1]), r[3], r[3] + 120) > 0 for r in rows])
yes, day = np.array([r[4] for r in rows]), np.array([r[0] for r in rows])
listed = np.array([any(hears[t].min() - 120 <= r[3] <= hears[t].max() for t in r[1] if t in hears) for r in rows])
for name, k in (("all stays", np.ones(len(rows), bool)), ("only while the table still lists codas on either tag", listed)):
    got, null = (hit & yes)[k].sum(), []
    for _ in range(9999):
        s = hit.copy()
        for d in sorted(set(day[k])):
            j = np.flatnonzero(k & (day == d))
            s[j] = s[rng.permutation(j)]
        null.append((s & yes)[k].sum())
    print(f"  {name}: together {got} of {(k & yes).sum()}, apart {(hit & ~yes)[k].sum()} of {(k & ~yes).sum()}; dealt out again within dates {np.mean(null):.1f}, p {(1 + (np.array(null) >= got).sum()) / 10000:.4f}")

cut = m.common("sw15_078c", m.SKIP["sw15_078c"][0])
k = np.array([not ("sw15_078c" in r[1] and r[3] > cut) for r in rows])
print(f"  without 078c after its skip of unknown length: together {(hit & yes & k).sum()} of {(yes & k).sum()}, apart {(hit & ~yes & k).sum()} of {(~yes & k).sum()}")
