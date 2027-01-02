#!/usr/bin/env python3
"""Version 3 of the remover for whales that hunt. It takes echoes out of the sound of one microphone.

Version 1 (../echo-steps/remover.py) was locked for the test at six Pacific islands. It works behind clicks of 22 dB or more and leaves loud single echoes in, because it takes each click that is much louder than the usual echo for a click of another whale.
Version 2 (../echo-steps/fainter.py) works behind faint clicks, too. The loud echoes stay in.
Version 3 is version 2 and one rule more, for the loud ones:

rule()    A click is an echo if its neighbours say so. We take every click that stands where a line says that the echo of an earlier click has to be (EDGE ms beside the delay, at most OVER dB louder than that click). Then we ask how many other such pairs of clicks within SPAN s
          have the same delay to within WIDE ms, and how many should have by chance, from the pairs 12 to 40 ms aside. It is an echo with LEAST such neighbours or more and 2 to the power LIMIT times as many as by chance.
          And the line itself has to prove that it can tell: at its true delay the rule must take TIMES as many clicks as on average at the six delays in WRONG, and two more. Else a rapid series of clicks (dolphins, a machine) looks like a row of echoes.
          Such a click is no stranger and no click of the whale, and it is pressed down by itself, from OUT[0] to OUT[1] s.
The numbers were chosen on known recordings, those of the first season at the landers and those of the rehearsal at the islands (tried3.txt).
"""
import pathlib, sys
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(1, str(HERE.parent / "echo-steps"))
import remover as rm

LOUD, RISE, FEWEST, ROUNDS = 18., 1.4, 8, 5              # as version 2: dB over the noise of a click behind which it works; times the energy where the echo should be; clicks in a line; rounds
EDGE, OVER, SPAN, WIDE, LEAST, LIMIT, TIMES, WRONG, OUT = (-8., 3.), 3., 6., .5, 3, 1.6, 2., (-75., -60., -45., 45., 60., 75.), (-.001, .009)


def by_neighbours(t, s, line, aside=0.):
    """The clicks (numbers in t) that their neighbours call echoes of this line. aside: ms added to its delay."""
    mid, ms, way, _ = line; none = np.zeros(0, int); a = np.arange(np.searchsorted(t, mid - 32), np.searchsorted(t, mid + 32)); lag = ms + way * (t[a] - mid) + aside; i, j = np.searchsorted(t, t[a] + (lag - 40) / 1e3), np.searchsorted(t, t[a] + (lag + 40) / 1e3)
    if not len(a) or not (j > i).any(): return none
    I = np.repeat(a, j - i); K = np.concatenate([np.arange(x, y) for x, y in zip(i, j)]); lag = np.repeat(lag, j - i); g = (s[K] <= s[I] + OVER) & (K > I); I, K = I[g], K[g]; off = 1e3 * (t[K] - t[I]) - lag[g]; q = np.flatnonzero((off >= EDGE[0]) & (off < EDGE[1]))
    if not len(q): return none
    q = q[np.argsort(t[I[q]])]; T, o, k = t[I[q]], off[q], K[q]; a, b = np.searchsorted(T, T - SPAN), np.searchsorted(T, T + SPAN); same = np.array([(np.abs(o[x:y] - v) <= WIDE).sum() - 1 for x, y, v in zip(a, b, o)])
    rest = np.sort(t[I[np.abs(off) > 12]]); chance = (np.searchsorted(rest, T + SPAN) - np.searchsorted(rest, T - SPAN)) / 56. * 2 * WIDE; return np.unique(k[(same >= LEAST) & (np.log2((same + .5) / (chance + .5)) > LIMIT)])


def rule(t, s, L, aside=0.):
    """Which of the listed clicks (times t, dB over the noise s) are echoes, by the lines L?"""
    o = np.zeros(len(t), bool)
    for line in L:
        if line[1] + aside < rm.EARLY: continue
        k = by_neighbours(t, s, line, aside); wrong = [len(by_neighbours(t, s, line, aside + d)) for d in WRONG if line[1] + aside + d > 20]
        if len(k) >= TIMES * np.mean(wrong) + 2: o[k] = True
    return o


def out_of_hunting(x, w, lines, echo_of, find, beside=0.):
    """The sound x (200,000 samples a second) without its echoes, its clicks and lines after that, the cuts of all rounds, and the times of the clicks that the rule took. beside: ms by which every cut comes too late, a control."""
    y = x.astype("f8"); z = w.clicks(x); F = find(z); done, taken = [], []
    for r in range(ROUNDS):
        L = np.array([f for f in F if f[1] >= rm.EARLY], float).reshape(-1, 4); t, s = z["t"], z["s"]; E = 10 ** (z["L"].astype("f8") / 40); n = 0
        if not len(L): break
        e = rule(t, s.astype(float), L, beside)
        if e.any(): rm.press(y, w.FS, t[e], np.full(e.sum(), OUT[0]), np.full(e.sum(), OUT[1]), t[~e]); taken.append(t[e]); n += 1
        for mid, ms, way, score in sorted(map(tuple, L), key=lambda f: -f[3]):
            k = np.flatnonzero((t >= mid - 30) & (t < mid + 30) & (s >= LOUD) & ~e); k = k[echo_of(E, w.FB, t[k], mid, ms, way) >= RISE] if len(k) else k
            if len(k) < FEWEST: continue
            T, level = t[k], float(np.median(s[k])); lag = ms + way * (T - mid); a, b, top = rm.ends(rm.behind(z, w.FB, T, level, lag - 45., int(.12 * w.FB), lag), w.FB, 45.); a, b = lag - 45. + a + beside, lag - 45. + b + beside
            O = rm.strangers(z, T, level, a, b, top); O = O[~np.isin(O, t[e])]; rm.press(y, w.FS, T, a / 1e3, b / 1e3, O); done.append(dict(round=r, mid=mid, ms=ms, way=way, clicks=len(k), begins=float(np.median(a - lag)), ends=float(np.median(b - lag)), top=top)); n += 1
        if not n: break
        z = w.clicks(y.astype("f4")); F = find(z)
    return y, z, F, done, np.concatenate(taken) if taken else np.zeros(0)
