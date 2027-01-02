"""checks.py TABLE.csv NOISE.csv

Looks that decide nothing: they show how far the answers of score.py reach. Uses its tables and rules."""
import contextlib
import io
import sys

import numpy as np

with contextlib.redirect_stdout(io.StringIO()):
    import score as q
R, v, rng = q.R, q.v, np.random.default_rng(1)

clear = q.clear[""] & q.own
print(f"a clear voice in {clear.sum()} of {q.own.sum()} trains ({clear.sum() / q.own.sum():.0%})")
pairs = [(i, j) for s, t, i, j in q.two if i < j and q.turn(i, j) >= 3]
apart = np.array([q.gap(v[i], v[j]) for i, j in pairs if clear[i] and clear[j]])
print(f"two whales 3 degrees or more apart in one minute: {len(pairs)} times. Both voices clear in {len(apart) / len(pairs):.0%}. Of these {np.mean(apart < q.DIFFER):.0%} are closer than .1 ms")

print("\none direction followed while no other whale is heard: is the voice still within .12 ms?")
rows, usual = [], []
for s in "AB":
    for n in np.unique(q.NIGHT):
        k = sorted(np.flatnonzero(q.own & (R["site"] == s) & (q.NIGHT == n)), key=lambda i: R["time"][i])
        c = [i for i in k if clear[i]]
        usual += [q.gap(v[i], v[j]) <= .12 for i, j in rng.choice(c, (20 * len(c), 2)) if i != j] if len(c) > 1 else []
        alone = {i for i in k if len(q.heard[s, round(float(R["time"][i]))]) == 1}
        for x, i in enumerate(k):
            last = i
            for m in k[x + 1:] if clear[i] and i in alone else []:
                if m not in alone or R["time"][m] - R["time"][last] > 600 or q.turn(m, last) > 4:
                    break
                last = m
                rows += [(round((R["time"][m] - R["time"][i]) / 60), q.gap(v[m], v[i]) <= .12, q.gap(v[m], v[i]))] if clear[m] else []
rows = np.array(rows)
for a, b in ((1, 3), (4, 6), (7, 15), (16, 60)):
    x = rows[(rows[:, 0] >= a) & (rows[:, 0] <= b), 1]
    like = rows[(rows[:, 0] >= a) & (rows[:, 0] <= b) & (rows[:, 2] <= .3), 2]
    print(f"  {a} to {b} minutes later {x.mean():.0%} of {len(x)}, middle difference of those within .3 ms {np.median(like):.3f} ms" if len(x) else f"  {a} to {b} minutes later: none")
print(f"  any two minutes of one night and group {np.mean(usual):.0%}")

print("\nfound again, by minutes later")
for d in (60, 120, 180):
    r = np.array([[q.gap(R[f][m], R[f][i]) < q.gap(R[f][m], R[f][j]) for f in ("voice", "gap", "level")] for s, t, i, j in q.two
                  if q.clear[""][i] and q.clear[""][j] and q.turn(i, j) >= 5 and q.gap(v[i], v[j]) >= q.DIFFER
                  for m in q.heard.get((s, t + d), []) if q.clear[""][m] and q.turn(m, i) <= 2 and q.turn(m, j) >= 3]).reshape(-1, 3)
    print(f"  {d // 60}: voice {r[:, 0].mean():.0%}, pace {r[:, 1].mean():.0%}, loudness {r[:, 2].mean():.0%} of {len(r)}")

print("\nhow long a voice stays: pairs of single minutes with voices within .03 ms, times the usual (.1 to .25 ms)")
k = np.flatnonzero(q.clear[""] & q.own)
D, T, N = (abs(np.subtract.outer(x, x)) for x in (v[k], R["time"][k] / 60, q.NIGHT[k]))
up = np.triu(np.ones_like(D, bool), 1)
for name, m in [(f"{a} to {b} min", (N == 0) & (T > a - .5) & (T <= b + .5)) for a, b in ((1, 1), (2, 5), (6, 20), (21, 80), (81, 480))] + \
               [(f"{a} to {b} nights", (N >= a) & (N <= b)) for a, b in ((1, 2), (3, 7), (8, 13), (14, 24), (25, 60))]:
    d = D[up & m]
    if len(d):
        print(f"  {name}: {np.mean(d < .03) / .03 / (np.mean((d >= .1) & (d < .25)) / .15):.2f} ({len(d)} pairs)")

print("\nnoise at the group's hydrophones, dB, in the 30 minutes after the later end minus the 30 before")
noise = {round(float(x["time"])): [x[h] for h in q.DEPTH] for x in np.genfromtxt(sys.argv[2], delimiter=",", names=True)}
level = lambda s, t, a, b: np.nanmedian([noise.get(round(t + 60 * m), [np.nan] * 7)[c] for c in ((0, 1, 2) if s == "A" else (4, 5, 6)) for m in range(a, b)])
rise = []
for x, y, close, one in q.couples(True, False):
    if one:
        end = (q.A[x][1] + 1) * 86400 + 60 * max(q.A[x][3], q.A[y][3])
        rise.append((close, level(q.A[x][0], end, 1, 31) - level(q.A[x][0], end, -30, 0), q.A[x][1]))
rise = np.array(rise)
for c, name in ((1, "fell silent together"), (0, "did not")):
    k = rise[rise[:, 0] == c, 1]
    print(f"  {name}: {len(k)} pairs, middle {np.nanmedian(k) if len(k) else np.nan:+.1f}", *(f"{x:+.1f}" for x in sorted(k)[-12:]))

print("\nadded after the score: is it the noise?")
for least in (3, 5):
    up = rise[:, 1] >= least
    print(f"  it rose by {least} dB or more at {rise[up, 0].sum():.0f} of {rise[:, 0].sum():.0f} pairs that fell silent together and at {np.sum(up & (rise[:, 0] == 0))} of {np.sum(rise[:, 0] == 0)} others; "
          f"without these {rise[~up, 0].sum():.0f} of {np.sum(~up)} fell silent together")
top = max(set(rise[:, 2]), key=lambda n: rise[rise[:, 2] == n, 0].sum())
start = (top + 1) * 86400 - 4 * 3600 + 30
print(f"  {q.day(top)}, the night that adds most, {rise[rise[:, 2] == top, 0].sum():.0f} of {np.sum(rise[:, 2] == top)} pairs. From 20:00 UTC, by quarter of an hour:")
for s in "AB":
    print(f"    group {s}, noise in dB:", *(f"{level(s, start + 900 * k, 0, 15):.1f}" for k in range(12)), "| trains:", *(np.sum(q.own & (R["site"] == s) & (R["time"] >= start + 900 * k) & (R["time"] < start + 900 * (k + 1))) for k in range(12)))
