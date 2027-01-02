"""Checks chosen AFTER the score.   python3 -I after.py FOLDER"""
import os, sys
from datetime import datetime, timezone
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import panama as P
import sound as S

folder = sys.argv[1]
sta, tr = S.recorders(folder), P.tracks(P.places(folder))
hms = lambda s: datetime.fromtimestamp(s, timezone.utc).strftime("%H:%M:%S")
BINS = (("on its way", -99, 0), ("0 to 5 s after", 0, 5), ("5 to 10 s after", 5, 10), ("10 to 30 s after", 10, 30))


def since(tr, i, t):
    """seconds from the latest arrival of a neighbour's call at whale i (negative: a call is on its way and none arrived in the last 45 s); nan: neither"""
    ti, xi, yi = tr[i]
    x, y = np.interp(t, ti, xi), np.interp(t, ti, yi)
    past, way = np.full(len(t), np.inf), np.full(len(t), np.nan)
    for j in range(3):
        if j != i:
            for u, a, b in zip(*tr[j]):
                lag = t - u - np.hypot(x - a, y - b) / P.C
                past = np.where(lag >= 0, np.minimum(past, lag), past)
                way = np.where((t >= u) & (lag < 0), lag, way)
    return np.where(past < 45, past, way)


# 1. every sound not listed, placed again: only sounds made within 1.5 s of it may compete, so another whale's own call can not win
print("1. sounds not listed, placed with a narrow search; echoes (3 to 12 s after an earlier one of the same whale) left out")
cand = []
for f, i, t, s, _, R, _, place in S.visits(folder, True):
    for u, v in S.peaks(t, s):
        if not ((u - tr[i][0] > -S.SAME) & (u - tr[i][0] < S.ECHO)).any():
            x0, y0 = (float(q[0]) for q in place(np.array([u])))
            best = (-99, 0, 0, 0)
            q = u + np.arange(-1.5, 1.55, S.STEP)
            for gx in np.arange(-16, 21, 1.):
                for gy in np.arange(-16, 21, 1.):
                    z = S.listen(R, sta, lambda w: (np.full(len(w), gx), np.full(len(w), gy)), q)
                    if np.isfinite(z).any():
                        best = max(best, (np.nanmax(z), np.hypot(gx - x0, gy - y0), gx, gy))
            cand.append((u, i, v, f, best))
found = []
for u, i, v, f, b in sorted(cand):
    echo = any(k == i and 0 <= u - w < S.ECHO for w, k in found)
    t = tr[i][0]
    k = np.searchsorted(t, u)
    if 0 < k < len(t):
        g = np.diff(t)
        usual = np.median(np.r_[g[max(k - 4, 0):k - 1], g[k:k + 3]])
        fits = f"last listed call {(u - t[k - 1]) / usual:.2f}, next {(t[k] - u) / usual:.2f} usual gaps away"
    others = [(u - w, j) for j in range(3) if j != i for w in tr[j][0] if abs(u - w) < 60]
    ok = not echo and b[1] <= 5
    if ok:
        found.append((u, i))
    print(f"  {hms(u)} {P.NAMES[i]:13s} {v:3.0f} dB; best place {b[0]:.0f} dB, {b[1]:4.1f} km from the whale; {fits}; after " +
          ", ".join(f"{P.NAMES[j]} {d:+.0f} s" for d, j in others) + ("  <- counted" if ok else "  (echo or the same)" if echo else "  (not from there)"))
print(f"  counted as calls lost by the list: {len(found)}")

full = [tuple(np.array(sorted([*zip(*tr[i])] + [(u, np.interp(u, tr[i][0], tr[i][1]), np.interp(u, tr[i][0], tr[i][2])) for u, k in found if k == i])).T) for i in range(3)]

# 2. list and sound together, only in the seconds that were listened to
print("2. seconds listened to, by time since a neighbour's call arrived: listed + found in the sound, against due at the usual pace")
for name, T in (("neighbours' listed calls", tr), ("neighbours' listed and found calls", full)):
    seen, W = set(), [[], [], []]
    for f, i, t, s, *_ in S.visits(folder, False):
        W[i].append(t[S.once(seen, i, t, s)])
    W = [np.unique(np.concatenate(w)) for w in W]
    sin = [since(T, i, W[i]) for i in range(3)]
    print(" ", name)
    rng = np.random.default_rng(11)
    for b, lo, hi in BINS + (("5 to 30 s after", 5, 30),):
        Q = [w[(q >= lo) & (q < hi)] for w, q in zip(W, sin)]
        K = [np.round(q / S.STEP).astype(np.int64) for q in Q]
        hit = lambda c, i: np.isin(np.round(c / S.STEP).astype(np.int64), K[i]).sum()
        a = sum(hit(tr[i][0], i) for i in range(3))
        c = sum(hit(np.array([u for u, k in found if k == i]), i) for i in range(3))
        due = sum(S.pace(full[i][0], Q[i]).sum() * S.STEP for i in range(3))
        w = np.array([sum(hit(full[i][0] + rng.choice([-1, 1]) * rng.uniform(60, P.MOVE), i) for i in range(3)) for _ in range(2000)])
        print(f"    {b}: {sum(map(len, Q)) * S.STEP:.0f} s, listed {a}, found {c}, due {due:.1f}; whales moved in time: {w.mean():.1f} on average, as few in {np.mean(w <= a + c):.3f}, as many in {np.mean(w >= a + c):.3f}")

# 3. the list with the found calls put back, all of the time (the sound covers only part of it)
print("3. T-2751's measure with the found calls put back")
q = P.rows(full)
for name, o, e in (("10 to 30 s after arrival", 0, 1), ("neither has heard the other", 4, 5), ("first 10 s", 7, 8)):
    print(f"   {name}: {q[:, o].sum():.0f} seen, {q[:, e].sum():.1f} due, ratio {P.ratio(q, o, e):.2f}")
print("   10 s steps, seen/due:", ", ".join(f"{a}: {k[:, 0].sum():.0f}/{k[:, 1].sum():.1f}" for a in range(-60, 150, 10) for k in [P.rows(full, win=(a, a + 10))]))

# 4. lost or moved? If calls are only lost, the calls that remain keep their usual number 60 to 130 s after an arrival. If whales put calls off or take turns, they pile up there
print("4. calls listed 60 to 130 s after an arrival, times the usual")
real = P.ratio(P.rows(tr, win=(60, 130)))
rng = np.random.default_rng(12)
for name, kind, size in (("no link, nothing lost", None, 0), ("no link, lost for 30 s", "lost", 30), ("no link, lost for 45 s", "lost", 45), ("no link, lost for 60 s", "lost", 60), ("put off by 10 to 60 s as in T-2751", "wait", 1)):
    v = []
    for _ in range(1000 if kind != "wait" else 300):
        m = P.moved(full, rng)
        v.append(P.ratio(P.rows(P.change(m, rng, kind, size) if kind else m, win=(60, 130))))
    print(f"   {name}: middle {np.median(v):.2f}, 2.5 to 97.5% {np.percentile(v, 2.5):.2f} to {np.percentile(v, 97.5):.2f}; as high as the real {real:.2f} in {np.mean(np.array(v) >= real):.3f}")

# 5. how close can two listed calls of different whales be?
A = sorted((t, i) for i in range(3) for t in tr[i][0])
d = sorted(b[0] - a[0] for a, b in zip(A, A[1:]) if a[1] != b[1])
print("5. shortest times between listed calls of two whales, s:", np.round(d[:8], 0).astype(int), "; found calls against the nearest listed call of another whale, s:",
      sorted(int(round(min(abs(u - w) for j in range(3) if j != i for w in tr[j][0]))) for u, i in found))
