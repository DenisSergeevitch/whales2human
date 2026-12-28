#!/usr/bin/env python3
"""A second program, written from the text of plan.md and not from whale.py, direction.py or score.py.

It takes from the first program only the way into the archive (whale.sound) and the list of calls (file and start of the
first click). It finds the clicks, the gaps, the kind, the echo and the way again, chooses the votes and counts.

    python3 recount.py calls.csv looks.csv hearing.csv recount.csv
"""
import csv, sys
import numpy as np
from collections import defaultdict
from multiprocessing import Pool
from scipy.ndimage import maximum_filter1d, uniform_filter1d
from scipy.signal import butter, firwin, sosfilt, upfirdn
from scipy.stats import beta, hypergeom
import whale

RATE, STEP = 197368 / 4, 12
MS = 1e3 * STEP / RATE                                   # one step in ms
FIR, SOS = firwin(56, 20500, window=("kaiser", 6), fs=197368), butter(4, 2500, "highpass", fs=RATE, output="sos")
FILES = {}


def ear(x):
    """Rules 2: level of every step in dB (quarters), times and levels of the clicks, thinned sound."""
    y = sosfilt(SOS, upfirdn(FIR, x.astype("f8"), 1, 4)[7:]); e = uniform_filter1d(y ** 2, 10); n = len(e) // STEP; b = e[:n * STEP].reshape(n, STEP).max(1)
    at = np.arange(0, n + 1028, 1028); noise = np.interp(np.arange(n), at, [np.median(b[max(0, a - 4112):a + 4112][::7]) for a in at]); level = np.clip(np.round(40 * np.log10(np.maximum(b / noise, 1))) / 4, 0, 63.75)
    top = np.flatnonzero((e == maximum_filter1d(e, 2 * int(.004 * RATE) + 1)) & (np.arange(len(e)) >= 48) & (np.arange(len(e)) < len(e) - 444)); db = 10 * np.log10(e[top] / noise[np.minimum(top // STEP, n - 1)]); k = db >= 18
    return level, top[k] / RATE, db[k], y


def alike(y, i, j):
    """Rule 3: correlation of two clicks (samples of their peaks)."""
    def r(d):
        a, b = max(10, 10 - d), min(400, 400 - d); u = y[i - 48 + a:i - 48 + b]; v = y[j - 48 + a + d:j - 48 + b + d]; return (u @ v) / np.sqrt((u @ u) * (v @ v) + 1e-30)
    best, shift = max((r(d), d) for d in range(-6, 7))
    if best < .72:
        for q, sign in ((j, 1), (i, -1)):
            w = np.abs(y[q - 48:q + 396]) / np.abs(y[q - 48:q + 396]).max(); w[:10] = 0; w[400:] = 0; w[48 - 29:48 + 30] = 0
            for _ in range(2):
                p = int(w.argmax())
                if w[p] < .55: break
                c, d = max((r(sign * (p - 48) + e), sign * (p - 48) + e) for e in (-3, -2, -1, 0, 1, 2, 3))
                if c > best + .08: best, shift = c, d
                w[max(0, p - 29):p + 30] = 0
    return best, shift


def row(y, t, s, first):
    """Rules 3 and 4: the row of clicks that starts with click number first, and whether it stands alone."""
    n = np.round(t * RATE).astype(int); memo = {}
    def tie(i):
        if i in memo: return memo[i]
        found = None
        for j in range(i + 1, len(t)):
            if t[j] - t[i] > .6: break
            if t[j] - t[i] > .012 and abs(s[j] - s[i]) <= 9:
                c, d = alike(y, n[i], n[j])
                if c >= .65 and (found is None or (t[j] - t[found[0]] < .04 and c > found[1] + .1)): found = (j, c, d)
        memo[i] = found; return found
    def owner(j):
        q = [(tie(i)[1], -i) for i in range(max(0, np.searchsorted(t, t[j] - .6)), j) if tie(i) and tie(i)[0] == j]; return -max(q)[1] if q else None
    c, d = [first], [0]
    while tie(c[-1]) and owner(tie(c[-1])[0]) == c[-1] and len(c) < 21: k = tie(c[-1]); c.append(k[0]); d.append(d[-1] + k[2])
    T = t[c] + np.array(d) / RATE; m = np.median(s[c]); near = [j for j in range(len(t)) if T[0] - .6 <= t[j] <= T[-1] + .6 and (j < c[0] or j > c[-1]) and abs(s[j] - m) <= 9]
    return c, T, m, owner(first) is None and not any(alike(y, n[q], n[j])[0] >= .65 for q in (c[0], c[len(c) // 2], c[-1]) for j in near)


def kind(T, m):
    g = 1e3 * np.diff(T); change = np.sort(np.abs(np.diff(np.log(g)))); f = g[:4].sum(); q = np.abs(np.log(g / np.median(g))[:, None] - np.log([1, 2, 3])).min(1)
    if not 5 <= len(T) <= 9 or not 40 <= np.median(g) <= 300 or m < 24 or g.min() < 30 or g.max() > 500 or (len(change) > 1 and change[-2] >= .75): return "none"
    return "fast" if f < 500 else "slower" if f < 850 and not (np.median(g) >= 150 and (q < .13).all()) else "none"


def after(level, t, s, T, m, sign, reach=.95):
    """Rule 5: value at every delay after (or before) the clicks."""
    n = int(reach / MS * 1e3); c = [max(0, i - 3) + int(level[max(0, i - 3):i + 4].argmax()) for i in np.round(T * 1e3 / MS).astype(int)]; E = 10 ** (level / 10); R = np.full((len(c), n), np.nan); other = np.round(t * 1e3 / MS).astype(int)
    for q, i in enumerate(c):
        x = i + sign * np.arange(n + 8); ok = (x >= 0) & (x < len(E)); w = np.where(ok, E[np.clip(x, 0, len(E) - 1)], np.nan)
        for j, l in zip(other, s):
            if l < m - 9 or abs(j - i) <= 18 or abs(j - i) > n + 200: continue
            tail = 123 if l >= m - 6 else 62; lo, hi = sorted((sign * (j - 8 - i), sign * (j + tail - i))); w[max(0, lo):max(0, hi + 1)] = np.nan
        good = np.isfinite(w); C = np.r_[0, np.cumsum(np.where(good, w, 0))]; K = np.r_[0, np.cumsum(good)]; k = K[8:8 + n] - K[:n]
        with np.errstate(all="ignore"): R[q] = np.where(k >= 6, 10 * np.log10((C[8:8 + n] - C[:n]) / k) - m, np.nan)
    N = np.isfinite(R).sum(0); S = np.sort(R, 0); v = S[np.maximum(np.ceil(.3 * N - 1e-9).astype(int), 1) - 1, np.arange(n)]; return np.where(N >= max(3, np.ceil(.6 * len(c))), v, np.nan)


def copies(t, s, T, m, own, end):
    """Rule 5, loud echoes: the largest number of clicks of the call that are followed by some other click at one delay (1.5 ms wide), and that delay."""
    free = [u for j, (u, l) in enumerate(zip(t, s)) if j not in own and l >= m - 9]; best = (0, None)
    D = [np.array([1e3 * (u - c) for u in free if 21 <= 1e3 * (u - c) <= end]) for c in T]
    for d in np.concatenate(D) if D else []:
        k = sum(bool(((x >= d) & (x <= d + 1.5)).any()) for x in D)
        if k > best[0] or (k == best[0] and k and d + .75 < best[1]): best = (k, d + .75)
    return best


def echo(level, t, s, T, m, H, own):
    f, b = after(level, t, s, T, m, 1), after(level, t, s, T, m, -1); x2 = 34000 * H; end = min(400, (np.sqrt(x2 + 9 * H * H) - np.sqrt(x2 + H * H)) / 1.5); i0, i1 = int(21 / MS), int(end / MS); best = (-9, None)
    for i in range(i0, i1):
        if not np.isfinite(f[i]) or f[i] < np.nanmax(f[max(57, i - 16):i + 17]): continue
        r = np.r_[f[max(57, i - 164):max(57, i - 20)], f[i + 20:i + 164]]; r = r[np.isfinite(r)]
        if len(r) >= 60 and f[i] - np.median(r) > best[0]: best = (f[i] - np.median(r), i)
    k, at = copies(t, s, T, m, own, end); strong = k >= max(4, .8 * len(T) - 1e-9); win = b[i0:i1]; clutter = np.nanmax(win) if np.isfinite(win).any() else None; part = np.isfinite(f[i0:i1]).mean(); good = clutter is not None and round(clutter, 2) <= -24 and (strong or round(part, 2) >= .5)
    return clutter, part, good, at if strong else (best[1] + 4) * MS if best[1] is not None and clutter is not None and best[0] >= 5 and f[best[1]] >= clutter + 4 else None, strong


def way(level, t, s, mid, m, ms, H, strong):
    """Rule 6."""
    q = np.flatnonzero((np.abs(t - mid) <= 45) & (s >= m - 8))
    if len(q) < 15: return "cannot tell"
    if len(q) > 300: q = q[np.linspace(0, len(q) - 1, 300).astype(int)]
    ahead, back = lines(level, t, s, q, mid, ms, strong); limit = 6
    if ahead[0] >= 6 and back[0] >= 6:                    # clicks that are echoes themselves
        loud = t[s >= m - 8]; q = np.array([i for i in q if np.abs(loud - (t[i] - (back[2] + back[1] * (t[i] - mid)) / 1e3)).min() > .004], int)
        if len(q) < 15: return "cannot tell"
        ahead, back = lines(level, t, s, q, mid, ms, strong); limit = max(6, ahead[0] / 2)
    if ahead[0] < 6 or back[0] >= limit: return "cannot tell"
    low = .2 if H < 990 else .3; return "down" if ahead[1] > low - .01 else "up" if ahead[1] < .01 - low else "level"


def lines(level, t, s, q, mid, ms, strong):
    """Rule 6: score, speed and delay of the best line after and before the clicks q."""
    w = 4 * MS; n = int((ms + 117) / w) + 4; score = {}; L = np.minimum(level, 16.)
    for sign in (1, -1):
        A = np.full((len(q), n + 30), np.nan)
        for k, i in enumerate(q):
            a = np.round(t[i] * 1e3 / MS + sign * 4 * np.arange(n + 30) - 2).astype(int); ok = (a >= 0) & (a + 4 <= len(L)); A[k, ok] = L[a[ok][:, None] + np.arange(4)].mean(1)
            for j in [] if strong else np.flatnonzero((np.abs(t - t[i]) >= .0035) & (np.abs(t - t[i]) <= (n + 40) * w / 1e3) & (s >= s[i] - 8)):
                x = int(round(sign * (t[j] - t[i]) * 1e3 / w)); A[k, max(0, x + (-2 if sign > 0 else -8)):max(0, x + (8 if sign > 0 else 2))] = np.nan
        V = np.full((len(q), n), np.nan)
        for j in range(2, n):
            ring = np.c_[A[:, max(2, j - 14):j - 3], A[:, j + 6:j + 20]] if j > 5 else A[:, j + 6:j + 20]; c = np.isfinite(ring).sum(1); ok = c >= 8; V[ok, j] = A[ok, j] - np.nansum(ring[ok], 1) / c[ok]
        sd = np.sqrt(np.nanmean(V[:, 4:] ** 2)); best = (-9, 0, 0); first = round((ms - 3) / w) - 1
        for v in np.arange(-25, 26) / 10:
            z = []
            for j in range(first, round((ms + 3) / w) + 2):
                k = j + np.round(v * (t[q] - mid) / w).astype(int); ok = (k >= 4) & (k < n); u = V[np.flatnonzero(ok), k[ok]]; u = u[np.isfinite(u)]; z.append(u.sum() / np.sqrt(len(u)) / sd if len(u) >= max(3, .3 * len(q)) else np.nan)
            for a in range(1, len(z) - 1):
                p = [x for x in z[a - 1:a + 2] if x == x]
                if p and np.mean(p) * 3 ** .5 > best[0]: best = (np.mean(p) * 3 ** .5, v, (first + a) * w)
        score[sign] = best
    return score[1], score[-1]


def one(r):
    """A call from the list, again from the sound."""
    name, size = FILES[r["deployment"], r["file"]]; t0 = float(r["start"]); H = r["H"]; x, a = whale.sound(name, size, max(0, t0 - 3.2), t0 + 6.7); level, t, s, y = ear(x); o = dict(call=f"{r['file']}@{t0:.4f}", deployment=r["deployment"], clock=whale.clock(name) + t0, first_program=r["kind"])
    if not len(t) or np.abs(t + a - t0).min() > .002: return dict(o, kind="not found")
    c, T, m, alone = row(y, t, s, int(np.abs(t + a - t0).argmin())); k = kind(T, m) if alone else "none"
    if k == "none": return dict(o, kind="none", clicks=len(T), alone=alone, m=round(m, 1), first4=round(1e3 * (T[min(4, len(T) - 1)] - T[0]), 1))
    clutter, part, good, ms, strong = echo(level, t, s, T, m, H, set(c)); return dict(o, kind=k, clicks=len(T), m=round(m, 1), first4=round(1e3 * (T[4] - T[0]), 1), clutter=None if clutter is None else round(clutter, 2), open=round(part, 2), readable=good, ms=None if ms is None else round(ms, 1), mid=T.mean() + a, strong=strong)


def follow(r):
    name, size = FILES[r["deployment"], r["call"].split("@")[0]]; x, a = whale.sound(name, size, max(0, r["mid"] - 46), min(whale.length(name), r["mid"] + 46.5)); level, t, s, _ = ear(x); return way(level, t, s, r["mid"] - a, r["m"], r["ms"], r["H"], r["strong"])


def fisher(a, n, b, m): return hypergeom.sf(a - 1, n + m, a + b, n) if n and m else 1.


def main(calls, looks, hearing, out):
    P = {r["deployment"]: r for r in csv.DictReader(open(__file__.replace("recount.py", "deployments.csv")))} | {"dep01_s6": dict(place="S6", depth_m=685, dives_seen=.66)}; H = lambda d: float(P[d]["depth_m"]) - 10; R = [dict(r, H=H(r["deployment"])) for r in csv.DictReader(open(calls))]; eye = {r["call"]: r["eye"] for r in csv.DictReader(open(looks))}
    for d in {r["deployment"] for r in R}: FILES.update({(d, whale.stamp(n)): (n, s) for n, s, _ in whale.recordings(d)})
    heard = {f"{r['file']}@{float(r['start']):.4f}" for r in R if r["looked"] == "1"}; Q = []
    with Pool(6) as p:
        A = sorted(p.map(one, R, chunksize=4), key=lambda r: (r["deployment"], r["clock"])); met = [defaultdict(list), defaultdict(list)]; e = 0
        for i, r in enumerate(A):
            if i and (A[i - 1]["deployment"] != r["deployment"] or r["clock"] - A[i - 1]["clock"] >= 21600): e += 1
            r["encounter"] = e; r["H"] = H(r["deployment"])
            if r.get("readable"):
                for part in met[:1 + (r["call"] in heard)]: part[e, r["kind"]].append(r)
        for part in met:                                      # all calls, then only those that the first look heard itself
            Q.append([])
            for k in part:
                for r in sorted(part[k], key=lambda r: (r["clutter"], r["clock"]))[:3]:
                    if eye.get(r["call"]) == "call": Q[-1].append(r); break
        V = list({r["call"]: r for r in Q[0] + Q[1]}.values())
        for r, w in zip([r for r in V if r["ms"] is not None], p.map(follow, [r for r in V if r["ms"] is not None], chunksize=1)): r["way"] = w
    for r in V: r["vote"] = r.get("way", "no echo")
    with open(out, "w", newline="") as f: w = csv.DictWriter(f, "call deployment encounter first_program kind clicks first4 m clutter open readable strong ms vote".split(), extrasaction="ignore", lineterminator="\n"); w.writeheader(); w.writerows(A)
    same = sum(r["kind"] == r["first_program"] for r in A); print(f"{len(A)} calls in the list, {same} of the same kind here, {sum(r['kind'] in ('fast', 'slower') for r in A) - same} of the other kind, {sum(r['kind'] == 'none' for r in A)} not a call here, {sum(r['kind'] == 'not found' for r in A)} without a click at that time")
    ears = defaultdict(lambda: [0, 0])
    for r in csv.DictReader(open(hearing)): ears[r["place"]][0] += int(r["heard"]) - int(r["fooled"]); ears[r["place"]][1] += int(r["readable"])
    every = sum(v[0] for v in ears.values()) / sum(v[1] for v in ears.values()); said = []
    for text, V in zip(("all calls", "only calls that the first look heard itself"), Q):
        F, S = [[r["vote"] for r in V if r["kind"] == k] for k in ("fast", "slower")]; n, m = len(F), len(S); print(text)
        for k, X in (("fast", F), ("slower", S)): print(k, len(X), "votes:", {w: X.count(w) for w in ("down", "level", "up", "cannot tell", "no echo")})
        sense = np.mean([(ears[P[r["deployment"]]["place"]][0] / ears[P[r["deployment"]]["place"]][1] if ears[P[r["deployment"]]["place"]][1] >= 50 else every) * float(P[r["deployment"]]["dives_seen"]) * float(r["open"]) for r in V if r["kind"] == "fast"])
        k = F.count("down") + F.count("cannot tell"); most = beta.ppf(.975, k + 1, n - k) / sense if k < n else 1 / sense; told = n - F.count("cannot tell") - F.count("no echo"); p = fisher(F.count("down"), n, S.count("down"), m)
        print(f"p = {p:.3g}; S = {sense:.2f}; at most {most:.0%} of fast callers go down"); said.append("carries over" if p <= .05 and told and F.count("down") >= 2 / 3 * told else "does not carry over" if most < 2 / 3 else "undecided"); print(said[-1])
    print("VERDICT of the second program, without the eye's reading of echoes and without the whales that leave the surface:", "undecided" if said[0] == "does not carry over" != said[1] else said[0])


if __name__ == "__main__": main(*sys.argv[1:5])
