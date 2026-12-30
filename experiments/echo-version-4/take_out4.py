"""Version 4 of the remover: takes the echoes of hunting whales out of the sound of one microphone.

out_of_hunting4(x, lines) -> the sound without its echoes, its clicks after that, the lines of version 1 of the finder that are left, the cuts, the times of the echoes that were taken one by one.

As version 3 (../one-against-four/remover3.py), and these are the changes:
 1. A fault is mended. Version 3 named an echo by its neighbours and then guarded it like a click of the whale, so nothing was pressed (../one-against-four/press_check.py).
 2. Lines: those of version 1 and those of version 4 of the finder together, in the first two rounds.
 3. Each sound is asked both ways: how well is it backed as the echo of an earlier click, and how well as a click with an echo of its own? It is taken only if the first is better by SURER.
 4. When an echo is pressed, two kinds of sounds around it are guarded: faint ones (10 to 18 dB) that are not better backed as an echo, and those of 18 dB or more that have an echo of their own.
 5. A sound that a looser rule calls an echo is not guarded as a stranger's click. Before, one echo could keep the cleaning away from another.
 6. After the loud rounds the faint echoes, 14 to 18 dB and 10 to 14 dB, are asked behind the clicks of 18 dB or more that are left.
"""
import numpy as np
import finder4, read_steps as rs, remover as rm, remover3 as r3
import whale as w
from whales import echo_of

STRICT, LOOSE, SURER, ROUNDS = (1.8, 5), (1.6, 3), 1.5, 5                 # neighbours: times chance (powers of 2), least number; difference asked for (powers of 2); rounds
FAINT, FAINT_RULE, FROM, LOUD = ((14., 18.), (10., 14.)), (1.4, 4), 10., 18.           # dB; as STRICT; least sound that is guarded; least click behind which faint echoes are looked for
SPAN, WIDE, EDGE, OVER, ASIDE = 6., .5, (-8., 3.), 3., (-60., -45., -30., 30., 45., 60.)      # s; ms; ms around the line; dB; wrong delays


def named(t, s, L, how):
    was = r3.LIMIT, r3.LEAST; r3.LIMIT, r3.LEAST = how
    try: return r3.rule(t, s, L)
    finally: r3.LIMIT, r3.LEAST = was


def _pairs(t, s, line, A, B, far):
    """Pairs of a sound of A and a later one of B (numbers in t) within `far` ms of the line's delay, and how far from it, in ms."""
    mid, ms, way = line[:3]; a = A[(t[A] >= mid - 32) & (t[A] < mid + 32)]
    if len(a) < 4: return None
    lag = ms + way * (t[a] - mid); u = t[B]; i, j = np.searchsorted(u, t[a] + (lag - far) / 1e3), np.searchsorted(u, t[a] + (lag + far) / 1e3)
    if not (j > i).any(): return None
    I = np.repeat(a, j - i); K = B[np.concatenate([np.arange(x, y) for x, y in zip(i, j)])]; lag = np.repeat(lag, j - i); g = (K > I) & (s[K] <= s[I] + OVER); return I[g], K[g], (1e3 * (t[K] - t[I]) - lag)[g]


def _backed(t, I, K, off, rest, width):
    """For each pair near the line: how many pairs within SPAN have the same delay to within WIDE, and how much more that is than by chance (powers of 2)."""
    q = np.flatnonzero((off >= EDGE[0]) & (off < EDGE[1]))
    if not len(q): return None
    q = q[np.argsort(t[I[q]], kind="stable")]; T, o = t[I[q]], off[q]; a, b = np.searchsorted(T, T - SPAN), np.searchsorted(T, T + SPAN); same = np.array([(abs(o[x:y] - v) <= WIDE).sum() - 1 for x, y, v in zip(a, b, o)]); R = np.sort(rest)
    return I[q], K[q], same, np.log2((same + .5) / ((np.searchsorted(R, T + SPAN) - np.searchsorted(R, T - SPAN)) / width * 2 * WIDE + .5))


def both_ways(t, s, L):
    """How well each sound is backed as an echo, and as a click with an echo of its own."""
    E, C, all_ = np.zeros(len(t)), np.zeros(len(t)), np.arange(len(t))
    for line in L:
        p = _pairs(t, s, line, all_, all_, 40.); r = p and _backed(t, *p, t[p[0][abs(p[2]) > 12]], 56.)
        if r: I, K, n, v = r; m = n >= 3; np.maximum.at(E, K[m], v[m]); np.maximum.at(C, I[m], v[m])
    return E, C


def faint_echoes(t, s, L):
    """Sounds of 14 to 18 dB, then of 10 to 14 dB, that stand behind loud clicks at a line, by their neighbours, more often than at wrong delays."""
    e = np.zeros(len(t), bool)
    for lo, hi in FAINT:
        A, B = np.flatnonzero((s >= LOUD) & ~e), np.flatnonzero((s >= lo) & (s < hi)); new = np.zeros(len(t), bool)
        if len(A) < 4 or not len(B): continue
        for line in L:
            p = _pairs(t, s, line, A, B, 90.) if line[1] >= rm.EARLY else None
            if p is None: continue
            def ask(d):
                I, K, off = p; r = _backed(t, I, K, off - d, t[I[(abs(off - d) > 12) & (abs(off) <= 85)]], 146.); return np.zeros(0, int) if r is None else np.unique(r[1][(r[2] >= FAINT_RULE[1]) & (r[3] > FAINT_RULE[0])])
            y = ask(0.); wrong = [len(ask(d)) for d in ASIDE if line[1] + d > 20]
            if len(y) >= 2 * np.mean(wrong) + 2: new[y] = True
        e |= new
    return e


def together(F, N):
    """The lines of version 1 and those of version 4 that are not among them."""
    L = [tuple(f) for f in F if f[1] >= rm.EARLY]; return L + [tuple(u[:4]) for u in N if u[1] >= rm.EARLY and not any(abs(v[0] - u[0]) <= 20 and abs(v[1] + v[2] * (u[0] - v[0]) - u[1]) < 4 for v in L)]


def press_at(y, t, guard): rm.press(y, w.FS, t - 1000., np.full(len(t), 1000. + r3.OUT[0]), np.full(len(t), 1000. + r3.OUT[1]), guard)      # far from the "own click" that press() guards


def out_of_hunting4(x, new=None):
    """x: 200,000 samples a second. new: the lines of find4(), if they are there already."""
    y = x.astype("f8"); z = w.clicks(x); F = rs.find(z); done, taken = [], []; new = finder4.find4(z, F)[0] if new is None else new; first = together(F, new)
    for r in range(ROUNDS):
        L = together(F, new if r < 2 else []); t, s = z["t"], z["s"].astype(float); E = 10 ** (z["L"].astype("f8") / 40); n = 0
        if not L: break
        A = np.array(L, float).reshape(-1, 4); as_echo, as_click = both_ways(t, s, L); surer = as_echo - as_click > SURER; e = named(t, s, A, STRICT) & surer; loose = e | named(t, s, A, LOOSE) & surer
        q = finder4.sounds(z, FROM); a, b = both_ways(q["t"], q["s"], L); guard = q["t"][((q["s"] < LOUD) & ~((a >= 1.) & (a > b))) | ((q["s"] >= LOUD) & (b >= 1.) & (b > a) & ~np.isin(q["t"], t[loose]))]
        if e.any(): press_at(y, t[e], t[~e]); taken.append(t[e]); n += 1
        for mid, ms, way, score in sorted(L, key=lambda f: -f[3]):
            k = np.flatnonzero((t >= mid - 30) & (t < mid + 30) & (s >= r3.LOUD) & ~e); k = k[echo_of(E, w.FB, t[k], mid, ms, way) >= r3.RISE] if len(k) else k
            if len(k) < r3.FEWEST: continue
            T, level = t[k], float(np.median(s[k])); lag = ms + way * (T - mid); a, b, top = rm.ends(rm.behind(z, w.FB, T, level, lag - 45., int(.12 * w.FB), lag), w.FB, 45.); a, b = lag - 45. + a, lag - 45. + b
            O = rm.strangers(z, T, level, a, b, top); rm.press(y, w.FS, T, a / 1e3, b / 1e3, np.r_[O[~np.isin(O, t[loose])], guard]); done.append(dict(round=r, mid=mid, ms=ms, way=way, clicks=len(k), begins=float(np.median(a - lag)), ends=float(np.median(b - lag)), top=top)); n += 1
        if not n: break
        z = w.clicks(y.astype("f4")); F = rs.find(z)
    if first:
        q = finder4.sounds(z); e = faint_echoes(q["t"], q["s"], first)
        if e.any(): press_at(y, q["t"][e], q["t"][~e & (q["s"] >= FROM)]); taken.append(q["t"][e]); z = w.clicks(y.astype("f4")); F = rs.find(z)
    return y, z, F, done, np.concatenate(taken) if taken else np.zeros(0)
