"""One whale carried two tags at the same time, sw19_248a and sw19_248b. Do their click lists agree? Counted after the reading.
sw19_248b has a vote. sw19_248a was left out, because its list falls silent in most buzzes (T-2964). So it can check the slower clicks and the way into a buzz, and hardly the end of one.

python3 two_recorders.py CLALL > two-recorders.txt"""
import sys
from collections import defaultdict

import numpy as np

import ends as E

SAME, FAR, DOWN = .003, .012, .05                                    # s: the same click; a click that is off its place. A gap is shorter or longer than the one before by more than 5%
RUN = 6                                                              # gaps in a row that have to agree to find the common clock

both = {tag: t for tag, t, _ in E.lists(sys.argv[1]) if tag in ("sw19_248a", "sw19_248b")}
a, b = both["sw19_248a"], both["sw19_248b"]
ga, gb = np.diff(a), np.diff(b)
place = defaultdict(list)
for j in range(len(gb) - RUN):
    place[round(1000 * gb[j]), round(1000 * gb[j + 1])].append(j)
at, shift = [], []
for i in range(len(ga) - RUN):
    if ga[i:i + RUN].min() < .2 or ga[i:i + RUN].max() > 3:
        continue                                                     # slow clicks only: their gaps are hardly ever alike by chance
    p, q = round(1000 * ga[i]), round(1000 * ga[i + 1])
    for j in {j for x in (-1, 0, 1) for y in (-1, 0, 1) for j in place.get((p + x, q + y), ())}:
        if np.abs(ga[i:i + RUN] - gb[j:j + RUN]).max() < .0006:
            at.append(a[i])
            shift.append(b[j] - a[i])
at, shift = np.array(at), np.array(shift)
good = np.abs(shift - np.median(shift)) < 2
for _ in range(30):                                                  # the clocks drift evenly: one straight line, without the runs that lie more than 2 ms off it
    line = np.polyfit(at[good], shift[good], 1)
    rest = shift - np.polyval(line, at)
    good = np.abs(rest) < .002
print(f"{len(at)} runs of {RUN} gaps agree. One straight line joins the clocks, {3600e3 * line[0]:.1f} ms an hour: {good.sum()} runs lie on it to 2 ms, 99% of these to {1000 * np.quantile(np.abs(rest[good]), .99):.1f} ms")
A = a + np.polyval(line, a)
inside = (A > b[0] + 5) & (A < b[-1] - 5) & (a >= at.min()) & (a <= at.max())


def d(x, y):
    """How far the nearest click of y lies from each click of x."""
    k = np.clip(np.searchsorted(y, x), 1, len(y) - 1)
    return np.where(np.abs(y[k] - x) < np.abs(y[k - 1] - x), y[k] - x, y[k - 1] - x)


print(f"{(a[inside][-1] - a[inside][0]) / 3600:.1f} shared hours, {inside.sum()} clicks of sw19_248a in them")
g = np.r_[np.diff(A), np.inf]
for name, lo, hi in (("slow clicks, gaps of 0.2785 s or more", E.SPLIT, 9e9), ("gaps of 40 to 278 ms, as near the end of a buzz", .04, E.SPLIT), ("gaps under 40 ms, inside a buzz", 0, .04)):
    o = d(A[inside & (g >= lo) & (g < hi)], b)
    late = -1000 * o[(o < -SAME) & (o >= -FAR)]
    print(f"   {name}: {len(o)} clicks | both lists alike, to 3 ms, {100 * np.mean(np.abs(o) <= SAME):.1f}% | sw19_248a marks it later {len(late)}" + (f" (middle one {np.median(late):.1f} ms, {(late > 8).sum()} by more than 8 ms)" if len(late) else "")
          + f", sw19_248b later {((o > SAME) & (o <= FAR)).sum()} | no click of sw19_248b within 12 ms {(np.abs(o) > FAR).sum()}, {((o < -FAR) & (o >= -.02)).sum()} of these 12 to 20 ms earlier")
# which of the two is off? Each click is measured against the middle between its two neighbours in the same list
k = np.clip(np.searchsorted(b, A), 1, len(b) - 1)
k -= np.abs(b[k - 1] - A) < np.abs(b[k] - A)                         # the click of b nearest to each click of a
o, i = b[k] - A, np.arange(1, len(A) - 1)
slow = inside[i] & (np.diff(A)[i - 1] >= E.SPLIT) & (np.diff(A)[i] >= E.SPLIT) & (A[i + 1] - A[i - 1] < 3) & (np.abs(o[i - 1]) <= SAME) & (np.abs(o[i + 1]) <= SAME) & (k[i + 1] - k[i - 1] == 2)
rng = np.random.default_rng(1)
for name, which in (("sw19_248a is 5 to 9 ms later", (o[i] < -.005) & (o[i] > -.009)), ("both lists alike", np.abs(o[i]) <= SAME)):
    p = i[slow & which]
    words = []
    for t, q in ((A, p), (b, k[p])):
        off = 1000 * (t[q] - (t[q - 1] + t[q + 1]) / 2)
        lo, hi = np.quantile([np.median(off[rng.integers(len(off), size=len(off))]) for _ in range(500)], [.025, .975])
        words.append(f"{np.median(off):.1f} ms ({lo:.1f} to {hi:.1f})")
    print(f"   slow clicks between two that are alike in both lists, {name}: {len(p)}. Behind the middle between their neighbours, half of them by {words[0]} or more in sw19_248a and {words[1]} in sw19_248b")
# where the gaps of the list with a vote go up and back, has the other list the same clicks?
B = d(b, A)
span = (b > A[inside][0]) & (b < A[inside][-1])
cut = np.flatnonzero(gb >= E.SPLIT)
print("Five clicks in a row of sw19_248b, gaps of 40 to 278 ms. These runs overlap. All runs, and those where sw19_248a has the first and the last of the five clicks")
for name, test in (("a gap shorter than the one before by more than 5%", lambda x: (np.diff(x) < -DOWN * x[:-1]).any()),
                   ("up and back, each by more than 5%", lambda x: (np.diff(x) < -DOWN * x[:-1]).any() and (np.diff(x) > DOWN * x[:-1]).any()),
                   ("up and back, each by more than 16 ms", lambda x: np.diff(x).min() < -E.PULSE and np.diff(x).max() > E.PULSE)):
    seen, series, every, extra = [0, 0, 0, 0], set(), 0, 0
    for j in range(3, len(b) - 3):
        x = gb[j - 2:j + 2]
        have = np.abs(B[j - 2:j + 3]) <= SAME
        if not (span[j - 2:j + 3].all() and x.min() >= .04 and x.max() < E.SPLIT and test(x)):
            continue
        n = ((A > b[j - 2] - SAME) & (A < b[j + 2] + SAME)).sum()
        every += 1
        extra += n > 5
        if have[0] and have[-1]:
            seen[0 if have.all() and n == 5 else 1 if n < 5 else 2 if n > 5 else 3] += 1
            series.add(int(np.searchsorted(cut, j)))
    print(f"   {name}: {every} runs, more than five clicks of sw19_248a in {extra}. {sum(seen)} runs in {len(series)} series, sw19_248a has the same clicks in {seen[0]}, fewer in {seen[1]}, more in {seen[2]}, others in {seen[3]}")
full = []
for s, e in zip(np.r_[0, cut[:-1] + 1], cut):
    x = gb[s:e]
    if len(x) + 1 >= E.BUZZ and E.pace(x) <= E.PACE and span[s:e + 1].all():
        full.append(np.mean(np.abs(B[s:e + 1]) <= SAME))
        if x[-1] >= E.LONG * E.pace(x) and (np.abs(B[e - 5:e + 1]) <= SAME).all():
            other = A[np.isin(np.arange(len(A)), [np.argmin(np.abs(A - y)) for y in b[e - 5:e + 1]])]
            print(f"   a finished buzz end with its last six clicks on both lists, {'silence after it' if gb[e] >= E.SILENCE else 'the whale clicks on'}: steps up in sw19_248b {''.join('01'[int(v)] for v in E.up(x))}, in sw19_248a {''.join('01'[int(v)] for v in E.up(np.diff(other)))}")
print(f"Of {len(full)} buzzes of sw19_248b in the shared hours sw19_248a has more than half of the clicks in {sum(f > .5 for f in full)}")
