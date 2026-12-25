"""score.py TABLE.csv

Does the voice of a male sperm whale say who clicks, does he stay for days, do two fall silent together? All rules are in plan.md."""
import sys
from collections import defaultdict
from datetime import datetime, timezone

import numpy as np

DEPTH = dict(A1=42.6, A2=65.8, A3=45.5, C=288.5, B1=83.5, B2=77.6, B3=101.3)          # m
CLEAR, SHORTEST, ECHO, DIFFER, DRAWS = 2.0, 5.75, .3, .10, 10000
rng = np.random.default_rng(20231217)
R = np.genfromtxt(sys.argv[1], delimiter=",", names=True, dtype=None, encoding=None)
NIGHT = ((R["time"] + 4 * 3600) // 86400).astype(int) - 1                             # the evening it begins
day = lambda n: datetime.fromtimestamp(int(n) * 86400, timezone.utc).strftime("%d %b")
gap = lambda a, b: np.round(abs(a - b), 6)                                             # .1 in the table is .1 here
turn = lambda i, j: gap((R["way"][i] - R["way"][j] + 180) % 360, 180)
clear = {f: (R["quality" + f] >= CLEAR) & (R["voice" + f] > SHORTEST) for f in ["", "A", "B", *DEPTH]}
own = R["share"] < ECHO
heard = defaultdict(list)
for i in np.flatnonzero(own):
    heard[R["site"][i], round(float(R["time"][i]))].append(i)
two = [(s, t, i, j) for (s, t), k in sorted(heard.items(), key=lambda x: x[0][::-1]) for i in k for j in k if i != j]
verdict = {}


def interval(rows, f):
    """95% of f over nights drawn with replacement; the first column of rows is the night"""
    by = [rows[rows[:, 0] == n] for n in np.unique(rows[:, 0])]
    return np.quantile([f(np.concatenate([by[k] for k in rng.integers(0, len(by), len(by))])) for _ in range(DRAWS)], [.025, .975])


span = lambda q: "%.1f%% to %.1f%%" % tuple(100 * q)


def tell(title, rows, col):
    """Prints a share; returns it, the lower end of its interval, the cases and the nights"""
    if not len(rows):
        print(f"  {title}: no case")
        return 0, 0, 0, 0
    most = rows[:, 0] == max(set(rows[:, 0]), key=list(rows[:, 0]).count)
    rest = f"{rows[~most, col].mean():.0%}" if (~most).any() else "none"
    share, q, n = rows[:, col].mean(), interval(rows, lambda x: x[:, col].mean()), len(set(rows[:, 0]))
    print(f"  {title}: right in {int(rows[:, col].sum())} of {len(rows)}, {share:.1%} ({span(q)}), {n} nights, {rest} without the fullest one; "
          f"{np.mean([rows[rows[:, 1] == p, col].mean() for p in set(rows[:, 1])]):.0%} if each of {len(set(rows[:, 1]))} pairs of males counts once")
    return share, q[0], len(rows), n


def males(pairs, n, s, a, b):
    """number of the pair of males: same night and group, both voices within .12 ms of its first case, whoever of the two is asked for"""
    a, b, s = min(a, b), max(a, b), s + str(gap(a, b) >= DIFFER)
    for k, p in enumerate(pairs):
        if p[:2] == (n, s) and max(gap(p[2], a), gap(p[3], b)) <= .12:
            return k
    pairs.append((n, s, a, b))
    return len(pairs) - 1


v = R["voice"]
print(f"{len(R)} trains on {len(set(NIGHT))} nights, {day(NIGHT.min())} to {day(NIGHT.max())}; echoes {np.sum(~own)}; clear voice {np.sum(clear[''] & own)}; "
      f"two or more whales in {sum(len(k) > 1 for k in heard.values())} of {len(heard)} minutes")

print("\n1. FAR EARS. Two whales at one group. Which of them did the far hydrophones hear?")
far, blind, pairs = [], [], []
for s, t, i, j in two:
    a, b = R["voice" + s][i], R["voice" + s][j]
    if clear[s][i] and clear[s][j] and turn(i, j) >= 3:
        for f in ("C", "AB".replace(s, "")):
            if clear[f][i]:
                far.append((NIGHT[i], males(pairs, NIGHT[i], s, a, b), gap(R["voice" + f][i], a) < gap(R["voice" + f][i], b), gap(a, b) >= DIFFER, f == "C", clear[f][j]))
                others = R["voice" + f][clear[f] & own & (R["site"] == s) & (NIGHT != NIGHT[i])]
                if gap(a, b) >= DIFFER:
                    x = rng.choice(others, DRAWS) if len(others) else a
                    blind.append(gap(x, a) < gap(x, b) if len(others) else np.ones(DRAWS, bool))
far, blind = np.array(far, float).reshape(-1, 6), np.array(blind).reshape(-1, DRAWS)
apart = far[:, 3] == 1


def luck(k):
    """Prints and returns what the voices of other nights reach in these cases: the mean and the highest 97.5% of the draws"""
    usual, most = (blind[k].mean(), np.quantile(blind[k].mean(0), .975)) if k.any() else (1, 1)
    print(f"      by chance, with the far voice of a train of another night: {usual:.1%}, 97.5% of draws at most {most:.1%}")
    return most


share, low, n, nights = tell("voices .1 ms or more apart", far[apart], 2)
most = luck(np.ones(len(blind), bool))
verdict[1] = "undecided" if n < 40 or nights < 8 else "passes" if share >= .8 and low >= .65 and low > most else "fails"
for name, k in (("both males can be read at the far place", far[apart, 5] == 1), ("only the one we ask for", far[apart, 5] == 0)):
    tell("  " + name, far[apart][k], 2)
    luck(k)
tell("  the deep hydrophone", far[apart & (far[:, 4] == 1)], 2)
tell("  the other group", far[apart & (far[:, 4] == 0)], 2)
tell("closer voices", far[~apart], 2)
print("  by night:", ", ".join(f"{day(n)} {int(x[:, 2].sum())}/{len(x)}" for n in np.unique(far[apart, 0]) for x in [far[apart & (far[:, 0] == n)]]))

print("\n2. FOUND AGAIN. Two whales at one group. Which of them is heard one to three minutes later?")
again, pairs = [], []
for s, t, i, j in two:
    if clear[""][i] and clear[""][j] and turn(i, j) >= 5:
        for late in (60, 120, 180):
            for m in heard.get((s, t + late), []):
                if clear[""][m] and turn(m, i) <= 2 and turn(m, j) >= 3:
                    alone = not any(turn(k, i) <= 2 for k in heard[s, t] + heard[s, t + late] if k not in (i, m))
                    again.append((NIGHT[i], males(pairs, NIGHT[i], s, v[i], v[j]), *(gap(R[f][m], R[f][i]) < gap(R[f][m], R[f][j]) for f in ("voice", "gap", "level")), gap(v[i], v[j]) >= DIFFER, alone))
again = np.array(again, float).reshape(-1, 7)
apart = again[:, 5] == 1
(share, low, n, nights), *_ = [tell(name, again[apart], k) for k, name in enumerate(("voice", "pace", "loudness"), 2)]
over = [interval(again[apart], lambda x: (x[:, 2] - x[:, k]).mean()) if n else np.zeros(2) for k in (3, 4)]
print("  voice above pace by", span(over[0]), "points, above loudness by", span(over[1]))
verdict[2] = "undecided" if n < 40 or nights < 12 else "passes" if share >= .75 and low >= .6 and over[0][0] > 0 and over[1][0] > 0 else "fails"
one = again[apart & (again[:, 6] == 1)]
tell("nobody else within 2 degrees, voice", one, 2)
tell("nobody else within 2 degrees, loudness", one, 4)
tell("closer voices, voice", again[~apart], 2)
print("  by night, voice:", ", ".join(f"{day(n)} {int(x[:, 2].sum())}/{len(x)}" for n in np.unique(again[apart, 0]) for x in [again[apart & (again[:, 0] == n)]]))

print("\n3. NOT AN ECHO. The same clicks at a shallow and a deeper hydrophone")
fine = []
for a, b in (("A1", "A2"), ("A3", "A2"), ("A1", "C"), ("A3", "C"), ("A2", "C"), ("B2", "C"), ("B1", "C"), ("B3", "C")):
    m = clear[a] & clear[b] & own
    if not m.any():
        fine.append(None)
        continue
    x, y = R["voice" + a][m], R["voice" + b][m]
    ratio, same = np.median(y / x), np.mean(gap(x, y) <= .15)
    fine.append(.98 <= ratio <= 1.02 and same >= .6)
    print(f"  {a} and {b}: {DEPTH[b] / DEPTH[a]:.2f} times as deep, spacing {ratio:.3f} times as long in {m.sum()} trains; within .15 ms in {same:.0%}")
verdict[3] = "undecided" if None in fine else "passes" if all(fine) else "fails"

GAP, LEAST, SAME, OTHER, CLOSE = 45, 4, .12, .25, 10                                  # minutes, trains, ms, ms, minutes


def visits():
    """(group, night, first and last minute after midnight, voice, {minute: train})"""
    out = []
    for s in "AB":
        for n in np.unique(NIGHT):
            open_ = []
            for i in sorted(np.flatnonzero(clear[""] & own & (R["site"] == s) & (NIGHT == n)), key=lambda i: (R["time"][i], v[i])):
                c = [(d, k) for k, w in enumerate(open_) if R["time"][i] - R["time"][w[-1]] <= GAP * 60 and (d := gap(np.median(v[w[-9:]]), v[i])) <= SAME]
                if not c:
                    open_.append([i])
                elif R["time"][open_[min(c)[1]][-1]] < R["time"][i]:
                    open_[min(c)[1]].append(i)
            minute = lambda i: round((R["time"][i] - (n + 1) * 86400) / 60, 1)
            out += [(s, n, minute(w[0]), minute(w[-1]), np.median(v[w]), {minute(i): i for i in w}) for w in open_ if len(w) >= LEAST]
    return out


A = visits()
S, N, V = np.array([a[0] for a in A]), np.array([a[1] for a in A]), np.array([a[4] for a in A])
print(f"\n{len(A)} visits (a voice heard in {LEAST} or more minutes, with no silence over {GAP}) on {len(set(N))} nights")

print("\n4. THE SAME MALES STAY. Pairs of visits on different nights with voices at most .03 ms apart, against .1 to .25 ms")
D, up = gap(V[:, None], V[None]), np.triu(np.ones((len(V), len(V)), bool), 1)
wide = up & (D >= .1) & (D <= .25)
nights, at = np.unique(N, return_inverse=True)


def contrast(names, w=.03, like=up & (D <= .03)):
    L = abs(names[at][:, None] - names[at][None])
    return [like[m].sum() / w / (wide[m].sum() / .15) if wide[m].any() else np.nan for m in ((L >= 1) & (L <= 7), L >= 14)]


a, b = contrast(nights)
null = np.array([np.subtract(*contrast(rng.permutation(nights))) for _ in range(DRAWS)])
p = (1 + np.sum(null >= a - b)) / (1 + np.sum(~np.isnan(null)))
verdict[4] = "passes" if a > b and p <= .05 else "undecided"
print(f"  1 to 7 nights apart {a:.2f} times the usual, 14 or more {b:.2f}; difference {a - b:+.2f}, p = {p:.4f} with the nights in random order")
print("  the difference if voices count as one at most", ", ".join(f"{w} ms apart {np.subtract(*contrast(nights, w, up & (D <= w))):+.2f}" for w in (.04, .05, .06)))
L = abs(N[:, None] - N[None])
print("  by nights apart:", ", ".join(f"{x}-{y} {k / .03 / (wide[m].sum() / .15):.2f} ({k} like)" for x, y in ((1, 1), (2, 3), (4, 7), (8, 13), (14, 24), (25, 60))
                                      for m in [(L >= x) & (L <= y)] for k in [np.sum(up & m & (D <= .03))] if wide[m].any()))

print(f"\n5. FALLING SILENT TOGETHER. Two males heard at once. Do both fall silent for {GAP} minutes within {CLOSE} minutes of each other, in either order?")


def couples(ends, cross, after=0):
    """Overlapping visits of males OTHER ms apart, one of them over for after minutes: (x, y, the other over within the next CLOSE minutes, really one night)"""
    e, out = 3 if ends else 2, []
    for x in range(len(A)):
        for y in range(x):
            a, b = A[x], A[y]
            if (a[0] == b[0]) == cross or gap(a[4], b[4]) < OTHER or (max(a[3], b[3]) >= 240 - GAP if ends else min(a[2], b[2]) <= GAP - 240):
                continue
            apart = abs(a[e] - b[e])
            if (both := a[5].keys() & b[5].keys()) and (apart > after or not after) and (a[1] != b[1] or cross or max(turn(a[5][k], b[5][k]) for k in both) >= 3):
                out.append((x, y, apart <= after + CLOSE, a[1] == b[1]))
    return np.array(out, int).reshape(-1, 4)


def test(p, drop=None):
    """Share of the pairs of one night that are close, the usual share when every visit gets the night of another visit to its group, and p"""
    keep = N != drop
    q, m, null = p[keep[p[:, 0]] & keep[p[:, 1]]], N.copy(), []
    for _ in range(DRAWS):
        for s in "AB":
            m[keep & (S == s)] = rng.permutation(N[keep & (S == s)])
        w = m[q[:, 0]] == m[q[:, 1]]
        null.append(q[w, 2].mean() if w.any() else np.nan)
    null = np.array(null)[~np.isnan(null)]
    got, usual = q[q[:, 3] == 1, 2].mean(), null.mean()
    return got, usual, (1 + np.sum(abs(null - usual) >= abs(got - usual) - 1e-12)) / (1 + len(null))


verdict[5] = verdict["5 in order"] = "undecided"
for title, ends, cross, after in (("one group, ends", True, False, 0), (f"in order: one has been silent for {CLOSE} minutes, does the other fall silent in the next {CLOSE}", True, False, CLOSE),
                                  ("one group, beginnings", False, False, 0), ("the two groups, ends", True, True, 0), ("the two groups, beginnings", False, True, 0)):
    p = couples(ends, cross, after)
    one = p[:, 3] == 1
    if len(set(N[p[one, 0]])) < 2 or one.all():
        print(f"  {title}: {one.sum()} pairs of one night, too few")
        continue
    got, usual, chance = test(p)
    n = {k: (int(x.sum()), len(x)) for k in np.unique(N[p[one, 0]]) for x in [p[one & (N[p[:, 0]] == k), 2]]}
    top = max(n, key=lambda k: (n[k][0] if got >= usual else n[k][1] - n[k][0], n[k][1]))       # adds most to the difference from the usual
    rest = test(p, top)
    if ends and not cross and max(chance, rest[2]) <= .05:
        verdict["5 in order" if after else 5] = "passes" if got > usual else "the opposite"
    print(f"  {title}: same night {p[one, 2].sum()} of {one.sum()}, {got:.1%} ({span(interval(np.c_[N[p[one, 0]], p[one, 2]], lambda x: x[:, 1].mean()))}), usual {usual:.1%}, p = {chance:.4f}; "
          f"without {day(top)} {rest[0]:.1%}, usual {rest[1]:.1%}, p = {rest[2]:.4f}; pairs of other nights {p[~one, 2].sum()} of {np.sum(~one)}")
    print("    by night:", ", ".join(f"{day(k)} {a}/{b}" for k, (a, b) in n.items()))

print("\nVERDICT by plan.md:", ", ".join(f"{k} {x}" for k, x in verdict.items()))
