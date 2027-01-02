#!/usr/bin/env python3
"""Takes echoes out of sound. Each echo is cut from where it begins to where it ends.

T-2975 (../distil-echoes/clean.py) cut 13 ms behind every click, whatever the echo was like. On calls that we knew this left about half of the soft echoes in (known.txt).
A rough sea and a rough ground stretch an echo: it begins before its loudest moment and can go on for 30 ms. So here both ends are measured first, for each call or each minute of a whale anew:

1. behind(): how loud is it at each delay after the clicks, compared with the click itself? Sound right behind clicks of others is left out. Over the clicks we take the 30% point, so a few strange clicks cannot make an echo.
2. ends(): from the loudest delay we go both ways as long as the level stands THR dB over that of the 30 ms before and after.
3. strangers(): which clicks belong to somebody else? Those that lie outside the echo, and those more than OVER dB louder than it.
4. press(): between the two ends the sound is pressed down, tone by tone, to the noise of the 50 ms around. The first 4 ms of a stranger's click stay, and so do the first 9 ms of the whale's own next click.
"""
import numpy as np
from numba import njit
from numpy.lib.stride_tricks import sliding_window_view
from scipy.fft import irfft, rfft

THR, BACK, ON, HOLE, RING = 3., 10., 30., 1.5, 30.       # dB; ms: furthest beginning before and end after the loudest delay; ms: a hole this long does not end an echo; ms on each side whose level is the ground
SHARE, WIDE = .30, 8                                     # point over the clicks; steps of the level in one value, 2 ms
OVER = 7.                                                # dB over the echo: too loud for an echo
OTHER, OWN, AROUND = (-.0006, .004), (-.001, .009), .05  # s: what stays of a click of another whale, of the whale's own next click; s of sound around, for the noise
FRAME = .0013                                            # s


@njit(cache=True)
def _behind(L, at, base, n, mt, ms, cs):
    R = np.empty((len(at), n))
    for q in range(len(at)):
        u = np.empty(n + WIDE); a = at[q] + base[q]
        for x in range(n + WIDE): u[x] = 10. ** (L[a + x] / 40.) if 0 <= a + x < len(L) else np.nan
        for m in range(len(mt)):
            if abs(mt[m] - at[q]) <= 18: continue
            d = mt[m] - a
            tail = 123 if ms[m] >= cs - 6. else 62           # 30 ms after a click about as loud, 15 ms after a fainter one
            for x in range(max(0, d - 8), min(n + WIDE, d + tail + 1)): u[x] = np.nan
        for x in range(n):
            s = 0.; c = 0
            for y in range(x, x + WIDE):
                if u[y] == u[y]: s += u[y]; c += 1
            R[q, x] = 10. * np.log10(s / c) - cs if c >= 6 else np.nan
    return R


def behind(z, FB, T, s, base, n, lag=None, share=SHARE):
    """Level at base + 0 to n steps behind each click, in dB of the click: the 30% point over the clicks. base: ms for each click. lag: delay of the echo in ms, one for each click; clicks that stand there may be the echo itself and are not left out."""
    at = np.array([max(0, i - 3) + int(np.argmax(z["L"][max(0, i - 3):i + 4])) for i in np.round(np.asarray(T) * FB).astype(int)]); k = (z["t"] > T[0] - .1) & (z["t"] < T[-1] + (np.max(base) + n / FB * 1e3) / 1e3 + .1) & (z["s"] >= s - 9); mt = np.round(z["t"][k] * FB).astype(np.int64); ms = z["s"][k].astype("f8")
    if lag is not None and len(mt):
        near = np.abs((mt[None] - at[:, None]) / FB * 1e3 - np.asarray(lag)[:, None]) < 4
        if near.any(1).sum() >= 3: mt, ms = mt[~near.any(0)], ms[~near.any(0)]
    R = _behind(z["L"], at, np.round(np.asarray(base) * FB / 1e3).astype(np.int64), n, mt, ms, float(s)); c = np.isfinite(R).sum(0); q = np.maximum(1, np.ceil(share * c - 1e-9)).astype(int); m = np.take_along_axis(np.sort(R, 0), (q - 1)[None], 0)[0]; m[c < max(3, np.ceil(.5 * len(T)))] = np.nan; return m


def ends(m, FB, lag, thr=THR, back=BACK, on=ON):
    """Beginning and end of the echo in ms, and its highest level. m: from behind(), lag: its loudest delay in ms on the axis of m."""
    f = FB / 1e3; i = int(round((lag - WIDE / 2 / f) * f)); a0, b0 = max(0, i - int(back * f)), min(len(m), i + int(on * f)); ring = np.r_[m[max(0, a0 - int(RING * f)):a0], m[b0:min(len(m), b0 + int(RING * f))]]; ring = ring[np.isfinite(ring)]; h = int(HOLE * f)
    if len(ring) < 30: a, b = lag - .8, lag + 13.
    else:
        up = m - np.median(ring) >= thr; k = [i, i]
        for w, steps in ((0, range(i, a0 - 1, -1)), (1, range(i, b0))):
            miss = 0
            for x in steps:
                if 0 <= x < len(m) and up[x]: k[w] = x; miss = 0
                else:
                    miss += 1
                    if miss > h: break
        a, b = k[0] / f + .7, (k[1] + WIDE) / f
    top = m[max(0, int(a * f)):int(b * f) + 1]; return a, b, float(np.nanmax(top)) if np.isfinite(top).any() else -10.


def strangers(z, T, s, a, b, top):
    """Clicks that are neither the whale's own nor like its echo. a, b: ends of the echo in ms, one for each click; top: its level."""
    if not len(z["t"]): return np.zeros(0)
    d = 1e3 * (z["t"][:, None] - np.asarray(T)[None]); own = np.abs(d).min(1) < 2.; echo = ((d >= np.asarray(a) - 1) & (d <= np.asarray(b) + 1)).any(1) & (z["s"] <= s + top + OVER); return z["t"][~own & ~echo]


@njit(cache=True)
def _add(out, Y, at, hop, half):
    """Lays pieces of sound (one a row, each hop samples after the one before, middle first) over each other."""
    for m in range(len(at)):
        i = at[m] * hop - half
        for k in range(Y.shape[1]):
            if 0 <= i + k < len(out): out[i + k] += Y[m, k]


def press(x, fs, T, a, b, others=(), around=AROUND):
    """x with the sound from a to b (s, one for each click) behind each click pressed down to the noise around it. Works in place.
    In windows of FRAME s, three quarters over each other: what is taken away is built from the windows inside the echo alone, so the sound beside it stays to the bit."""
    hop = max(16, round(FRAME * fs / 4)); n = 4 * hop; W = np.hanning(n + 1)[:-1]; T, a, b, others = (np.asarray(q, float) for q in (T, a, b, others))
    for c, u, v in zip(T, a, b):
        i0, i1 = max(0, int((c + u - around - .01) * fs)), min(len(x), int((c + v + around + .01) * fs))
        if i1 - i0 < 4 * n: continue
        X = rfft(sliding_window_view(np.r_[np.zeros(2 * hop), x[i0:i1], np.zeros(2 * hop)], n)[::hop] * W, axis=1); t = (np.arange(len(X)) * hop + i0) / fs; P = np.abs(X) ** 2; near = others[(others > t[0] - .05) & (others < t[-1] + .05)]; own = T[(T > t[0] - .05) & (T < t[-1] + .05)]; loud = np.zeros(len(t), bool)
        for o in np.r_[near, own]: loud |= (t > o - .002) & (t < o + .02)
        for k in np.flatnonzero((T + b > t[0] - .01) & (T + a < t[-1] + .01)): loud |= (t > T[k] + a[k] - .002) & (t < T[k] + b[k] + .002)
        inside = (t >= c + u) & (t <= c + v)
        for o in near: inside &= ~((t >= o + OTHER[0]) & (t <= o + OTHER[1]))
        for o in own: inside &= ~((t >= o + OWN[0]) & (t <= o + OWN[1]))
        if not inside.any(): continue
        quiet = ~loud
        if quiet.sum() < 8: quiet = ~inside
        N = np.median(P[quiet], 0) / np.log(2); k = np.flatnonzero(inside); away = irfft(X[k] * (1 - np.minimum(1, np.sqrt(N / np.maximum(P[k], 1e-30)))), n, axis=1) * W; y = np.zeros(i1 - i0); _add(y, away, k, hop, 2 * hop); x[i0:i1] -= y / (W * W)[::hop].sum()
    return x


def fixed(before=.8, after=13.):
    """The cut of T-2975, the same for every echo."""
    return lambda m, FB, lag: (lag - before, lag + after, float(np.nanmax(m)) if np.isfinite(m).any() else -10.)


# ---------------------------------------------------------------- calls

RISE, CLEAR, LATEST, ROUNDS = 5., 4., 460., 3    # dB: rise of an echo over the level beside it; dB over the loudest place before the clicks, where no echo can be; ms that are looked at; rounds


def measure(w, z, g, last):
    """The echo of one call, as T-2994 measures it."""
    e = w.echo(z, g["T"], g["s"], last); e.update(w.loud(z, g["T"], g["s"], last, g["i"])); return e


def strong(e, n, back=False): return e["loud_back" if back else "loud"] >= max(4, .8 * n - 1e-9)


def heard(e, n, clear=CLEAR, back=False):
    """Is there an echo? A sharp one: four fifths of the clicks have a click behind them at one delay. A soft one: a hump RISE over what is beside it and clear dB over the loudest place on the other side of the clicks. back: the same with time turned round, where no echo can be."""
    ms, rise, db, other = (("ms", "rise", "db", "clutter"), ("back_ms", "back_rise", "back_db", "top"))[back]; return bool(strong(e, n, back) or e[ms] is not None and e[other] is not None and e[rise] >= RISE and e[db] >= e[other] + clear)


def copies(C):
    """Numbers of the calls that are the echo of a call before them (who.py of T-2975)."""
    import clean
    return clean.jobs([dict(t=g["T"], s=g["s"], g=g["g"]) for g in C])[0] if len(C) > 1 else set()


def same(a, b): return np.sum(np.abs(a["T"][:, None] - b["T"][None]).min(1) < .001) >= len(a["T"]) - 1


def out_of_calls(x, w, last, cut=ends, rounds=ROUNDS, beside=0.):
    """x without the echoes behind its calls. w: call finder; last: latest delay of a first echo. beside: ms by which every cut is put too late, as a control. Gives the sound, its clicks and rows of clicks before and after, and what was done."""
    y = x.astype("f8"); z = w.clicks(x); G = first = w.groups(z); done = []
    for r in range(rounds):
        C = [g for g in G if w.kind(g)]; echo = copies(C); n = 0
        for i, g in enumerate(C):
            if i in echo: continue
            q = len(g["T"]); e = measure(w, z, g, last)
            if not heard(e, q): continue
            lag = np.full(q, e["loud_ms"] if strong(e, q) else e["ms"]); m = behind(z, w.FB, g["T"], g["s"], np.zeros(q), int(LATEST * w.FB / 1e3), lag); a, b, top = cut(m, w.FB, lag[0]); a, b = np.full(q, a + beside), np.full(q, b + beside); press(y, w.FS, g["T"], a / 1e3, b / 1e3, strangers(z, g["T"], g["s"], a, b, top)); n += 1
            done.append(dict(round=r, start=float(g["T"][0]), ms=float(lag[0]), begins=float(a[0]), ends=float(b[0]), top=top))
        if not n: break
        z = w.clicks(y.astype("f4")); G = w.groups(z)
    return y, z, first, G, done


# ---------------------------------------------------------------- the clicks of hunting whales

SELF, PULL, LEAST, EARLY = 22., 2., 8, 25.       # dB over the noise: clicks that are looked at; times the energy just before: this click has the echo of the line; clicks of a line; ms: earliest echo off the surface


def out_of_hunting(x, w, lines, echo_of, find, cut=ends, rounds=ROUNDS, beside=0.):
    """x without the echoes behind the clicks of hunting whales. find(z): the lines of echoes, each a minute long (middle in s, delay in ms, drift in ms a second, score). beside: as above. Gives the sound, its clicks and lines at the end, and what was done."""
    y = x.astype("f8"); z = w.clicks(x); F = find(z); done = []
    for r in range(rounds):
        E = 10 ** (z["L"].astype("f8") / 40); n = 0
        for mid, ms, way, score in sorted(F, key=lambda f: -f[3]):
            if ms < EARLY: continue
            t, s = z["t"], z["s"]; k = np.flatnonzero((t >= mid - 30) & (t < mid + 30) & (s >= SELF)); k = k[echo_of(E, w.FB, t[k], mid, ms, way) >= PULL] if len(k) else k
            if len(k) < LEAST: continue
            T, level = t[k], float(np.median(s[k])); lag = ms + way * (T - mid); m = behind(z, w.FB, T, level, lag - 45., int(.12 * w.FB), lag); a, b, top = cut(m, w.FB, 45.); a, b = lag - 45. + a + beside, lag - 45. + b + beside; press(y, w.FS, T, a / 1e3, b / 1e3, strangers(z, T, level, a, b, top)); done.append(dict(round=r, mid=mid, ms=ms, way=way, score=score, clicks=len(k), begins=float(a[0] - lag[0]), ends=float(b[0] - lag[0]), top=top)); n += 1
        if not n: break
        z = w.clicks(y.astype("f4")); F = find(z)
    return y, z, F, done
