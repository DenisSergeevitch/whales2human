"""Were calls lost? Listens for each whale, at its own place, in the sound clips of every listed call.

usage (numpy, scipy). FOLDER as for panama.py, plus instrument_positions.txt and clips/ (the .mat files of matfiles.zip)
  python3 -I sound.py tune   FOLDER     # 26 January only: one whale calling, all 25 recorders on the sea floor
  python3 -I sound.py cover  FOLDER     # 29 January: how long each whale can be listened to; opens clip headers, no sound
  python3 -I sound.py score  FOLDER     # 29 January, the one score of the sound
"""
import glob, os, sys
import numpy as np
from scipy.io import loadmat
from scipy.signal import butter, sosfiltfilt
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import panama as P

BAND = (32, 40)              # Hz: the first and strongest second of the call, about 36 Hz
NEAR = 4                     # recorders nearest to the whale
STEP = .1                    # s
HEARD = 17.                  # dB: a call must rise this much, in the middle (median) of the four recorders. On 26 January: listed calls 20 and more, places 10 km off at most 16.3
LAG = .7                     # s from the first arrival to the crest of the smoothed sound, seen on 26 January
SAME = 2.                    # s: a sound this close to a listed call of that whale is that call
ECHO = 12.                   # s: a sound up to this long after a listed call of the same whale is its echo between sea floor and surface (4, 8 s)


def recorders(folder):
    s = {}
    for l in open(folder + "/instrument_positions.txt"):
        n, a, b, d = l.split()
        if n[:2] == "NG":
            s[n] = ((float(b) + 83.78) * 111.1, (float(a) - 3.27) * 110.6, -float(d))
    return s


def clip(path, sta, sound=True):
    m = loadmat(path)
    h = m["hdr"][0, 0]
    t0 = (h["tbeg"].ravel() - 719529) * 86400
    st = h["st"].ravel()
    out = {}
    for i, (n, d) in enumerate(zip(h["sta"].ravel(), m["dath"].ravel())):
        n, d = str(n[0]), d.ravel().astype(float)
        if n not in sta or d.size < 500 or not np.isfinite(d).all() or d.std() == 0:
            continue
        dt = float(st[i] if st.size > 1 else st[0])
        out[n] = (float(t0[i] if t0.size > 1 else t0[0]), dt, d if sound else d.size)
    return out


def level(d, dt):
    """power in BAND, smoothed over half a second, dB, every STEP"""
    v = sosfiltfilt(butter(4, BAND, "band", fs=1 / dt, output="sos"), d) ** 2
    w = int(.5 / dt)
    v = np.convolve(v, np.ones(w) / w, "same")
    v = 10 * np.log10(v + 1e-3 * np.median(v) + 1e-30)
    return np.interp(np.arange(0, len(v) * dt, STEP), np.arange(len(v)) * dt, v)


def rises(lv):
    """at each moment: crest within 0.3 s either side, less the highest level from 2.0 to 1.0 s before. Sudden sounds only, no echoing tails"""
    n = len(lv)
    r = np.full(n, np.nan)
    for i in range(20, n - 3):
        r[i] = lv[i - 3:i + 4].max() - lv[i - 20:i - 9].max()
    return r


def listen(R, sta, place, times):
    """score (dB) for a call made at `place` (function of time -> km) at each of `times`; nan where one of the four nearest recorders cannot tell"""
    x, y = place(times)
    near = {n: np.sqrt((x - sta[n][0]) ** 2 + (y - sta[n][1]) ** 2 + sta[n][2] ** 2) for n in R}
    if len(near) < NEAR:
        return np.full(len(times), np.nan)
    names = list(near)
    order = sorted(names, key=lambda n: near[n].mean())[:NEAR]
    s = []
    for n in order:
        t0, r = R[n]
        i = np.round((times + near[n] / P.C + LAG - t0) / STEP).astype(int)
        ok = (i >= 0) & (i < len(r))
        s.append(np.where(ok, r[np.clip(i, 0, len(r) - 1)], np.nan))
    return np.median(np.array(s), 0)                 # nan if any of them cannot tell


def peaks(times, s, least=HEARD):
    """moments at which the score crests above `least`, the highest first, 2 s apart"""
    s, out = np.where(np.isnan(s), -99, s), []
    while s.max() >= least:
        i = int(np.argmax(s))
        out.append((times[i], s[i]))
        s[np.abs(times - times[i]) < 2] = -99
    return out


def ready(c):
    return {n: (t0, rises(level(d, dt))) for n, (t0, dt, d) in c.items()}


def span(c):
    a = min(t0 for t0, _, _ in c.values())
    return np.arange(a - 6, a + 33, STEP)


def tune(folder):
    sta, z = recorders(folder), P.places(folder)
    on, off, decoy, sec = [], [], [], 0
    for f in sorted(glob.glob(folder + "/clips/2015_01_26_2*.mat")):
        R = ready(clip(f, sta))
        if len(R) < 15:
            continue
        t = span(clip(f, sta))
        k = np.flatnonzero((z[:, 0] > t[0]) & (z[:, 0] < t[-1]) & (z[:, 3] < 4))
        if len(k) != 1:
            print(os.path.basename(f), "placed calls in the clip:", len(k), "- left out")
            continue
        t1, x1, y1 = z[k[0], :3]
        s = listen(R, sta, lambda q: (np.full(len(q), x1), np.full(len(q), y1)), t)
        a = np.abs(t - t1) < 1
        on.append(np.nanmax(s[a]))
        rest = np.where(np.abs(t - t1) < SAME, np.nan, s)
        off.append(np.nanmax(rest))
        sec += np.isfinite(rest).sum() * STEP
        w = []
        for dx, dy in ((10, 0), (-10, 0), (0, 10), (0, -10), (8, 8), (-8, 8), (8, -8), (-8, -8)):
            if abs(x1 + dx) < 13 and abs(y1 + dy) < 14:
                w.append(np.nanmax(listen(R, sta, lambda q: (np.full(len(q), x1 + dx), np.full(len(q), y1 + dy)), t)))
        decoy += w
        print(os.path.basename(f)[:19], f"call at its place {on[-1]:.0f} dB, best moment elsewhere in the clip {off[-1]:.0f} dB, at places 10 km away", np.round(w).astype(int))
    print(f"{len(on)} clips: weakest listed call {min(on):.1f} dB, strongest false one at the place {max(off):.1f} dB in {sec:.0f} s, "
          f"at {len(decoy)} wrong places {max(decoy):.1f} dB")


KINDS = ("5 to 30 s after a neighbour's call arrived", "0 to 5 s after", "neighbour's call still on its way", "any other time")


def kind(tr, i, times):
    """what whale i has just heard at each moment. The latest call of a neighbour decides"""
    ti, xi, yi = tr[i]
    x, y = np.interp(times, ti, xi), np.interp(times, ti, yi)
    out = np.full(len(times), 3)
    for j in range(3):
        if j != i:
            for t, a, b in zip(*tr[j]):
                lag = times - t - np.hypot(x - a, y - b) / P.C
                out[(times >= t) & (lag < 0) & (out == 3)] = 2
                out[(lag >= 0) & (lag < 5) & (out != 0)] = 1
                out[(lag >= 5) & (lag < 30)] = 0
    return out


def pace(t, times):
    """T-2751's usual pace: the whale's own calls 120 to 300 s before and after, per second"""
    F = lambda q: np.searchsorted(t, q)
    return (F(times + 300) - F(times + 120) + F(times - 120) - F(times - 300)) / 360


def visits(folder, sound):
    """every clip of 29 January with each whale on record: listed calls in reach are not read here"""
    sta, tr = recorders(folder), P.tracks(P.places(folder))
    for f in sorted(glob.glob(folder + "/clips/2015_01_29_*.mat")):
        c = clip(f, sta, sound)
        if len(c) < NEAR:
            continue
        t = span(c) if sound else np.arange(min(q[0] for q in c.values()) - 6, min(q[0] for q in c.values()) + 33, STEP)
        R = ready(c) if sound else {n: (t0, np.r_[np.full(20, np.nan), np.zeros(int(d * dt / STEP) - 23), np.full(3, np.nan)]) for n, (t0, dt, d) in c.items()}
        for i, (ti, xi, yi) in enumerate(tr):
            on = (t >= ti[0]) & (t <= ti[-1])
            if on.any():
                place = lambda q, ti=ti, xi=xi, yi=yi: (np.interp(q, ti, xi), np.interp(q, ti, yi))
                s = np.where(on, listen(R, sta, place, t), np.nan)
                yield os.path.basename(f)[:19], i, t, s, tr, R, sta, place


def once(seen, i, t, s):
    """clips overlap: each tenth of a second of each whale counts once"""
    key = np.round(t / STEP).astype(np.int64)
    new = np.isfinite(s) & np.array([(i, k) not in seen for k in key])
    seen.update((i, k) for k in key[new])
    return new


def by_chance(folder, worlds=2000):
    """if whales had no link and nobody lost a call: how many calls would fall in the listened seconds 5 to 30 s after an arrival?
    Each whale's calls are moved in time against the clips and against the arrivals, by up to 15 minutes; the real number is not computed"""
    seen, S = set(), [[], [], []]
    for f, i, t, s, tr, *_ in visits(folder, False):
        new = once(seen, i, t, s)
        S[i].append(t[new & (kind(tr, i, t) == 0)])
    S = [np.unique(np.round(np.concatenate(z) / STEP).astype(np.int64)) for z in S]
    rng, n = np.random.default_rng(3), []
    for _ in range(worlds):
        n.append(sum(np.isin(np.round((tr[i][0] + rng.choice([-1, 1]) * rng.uniform(60, P.MOVE)) / STEP).astype(np.int64), S[i]).sum() for i in range(3)))
    n = np.array(n)
    print(f"whales moved in time: {n.mean():.1f} calls on average in those seconds; none in {np.mean(n == 0):.3f} of worlds, one or two in {np.mean((n > 0) & (n < 3)):.3f}")


def cover(folder):
    seen, sec, due = set(), np.zeros((3, 4)), np.zeros((3, 4))
    n = set()
    for f, i, t, s, tr, *_ in visits(folder, False):
        n.add(f)
        new = once(seen, i, t, s)
        k = kind(tr, i, t)
        for q in range(4):
            m = new & (k == q)
            sec[i, q] += m.sum() * STEP
            due[i, q] += pace(tr[i][0], t[m]).sum() * STEP
    print(len(n), "clips of 29 January; seconds in which each whale can be listened to, and calls due in them at its usual pace")
    for q in range(4):
        print(f"  {KINDS[q]}: {sec[:, q].sum():.0f} s, due {due[:, q].sum():.1f} (" + ", ".join(f"{P.NAMES[i]} {due[i, q]:.1f}" for i in range(3)) + ")")


def whereis(R, sta, t1, place):
    """the best place (2 km steps) for the sound heard at `place` when made at t1; km from the whale's own place"""
    x0, y0 = (float(q[0]) for q in place(np.array([t1])))
    best = (-99, 0)
    for gx in np.arange(-16, 21, 2.):
        for gy in np.arange(-16, 21, 2.):
            t = t1 + np.arange(-8, 8, STEP)
            s = listen(R, sta, lambda q: (np.full(len(q), gx), np.full(len(q), gy)), t)
            v = np.nanmax(s) if np.isfinite(s).any() else -99
            best = max(best, (v, np.hypot(gx - x0, gy - y0)))
    return best


def score(folder):
    seen, got, sec, due = set(), [], np.zeros(4), np.zeros(4)
    listed = {}                                               # (whale, number of the call) -> best score in any clip
    own, plant = {}, {0: [], 1: [], 2: [], 3: []}
    rng = np.random.default_rng(5)
    sta = recorders(folder)
    for f, i, t, s, tr, R, _, place in visits(folder, True):
        new = once(seen, i, t, s)
        k = kind(tr, i, t)
        for q in range(4):
            m = new & (k == q)
            sec[q] += m.sum() * STEP
            due[q] += pace(tr[i][0], t[m]).sum() * STEP
        for n in np.flatnonzero((tr[i][0] > t[0]) & (tr[i][0] < t[-1])):
            a = np.abs(t - tr[i][0][n]) < SAME
            if np.isfinite(s[a]).all():
                listed[i, n] = max(listed.get((i, n), -99), s[a].max())
        for u, v in peaks(t, s):
            if not ((u - tr[i][0] > -SAME) & (u - tr[i][0] < ECHO)).any():
                got.append((u, i, v, int(k[np.argmin(np.abs(t - u))]), f, *whereis(R, sta, u, place)))
    v = np.array(list(listed.values()))
    print(f"listed calls that lie whole in a clip: {len(v)}; heard at {HEARD:.0f} dB or more: {(v >= HEARD).sum()}; lowest tenth {np.percentile(v, 10):.0f}, middle {np.median(v):.0f} dB")
    print("  by whale:", ", ".join(f"{P.NAMES[i]} {sum(w >= HEARD for (j, _), w in listed.items() if j == i)} of {sum(j == i for j, _ in listed)}" for i in range(3)))
    planted(folder)
    for q in range(4):
        print(f"{KINDS[q]}: listened {sec[q]:.0f} s, due {due[q]:.1f}, sounds at the whale's place that are not listed: {sum(g[3] == q for g in got)}, "
              f"of these a call from there (best place within 5 km): {sum(g[3] == q and g[6] <= 5 for g in got)}")
    print("every sound not listed: time, whale, dB, class, clip, best dB anywhere, km from the whale")
    from datetime import datetime, timezone
    for g in sorted(got):
        print("  ", datetime.fromtimestamp(g[0], timezone.utc).strftime("%H:%M:%S"), P.NAMES[g[1]], f"{g[2]:.0f}", KINDS[g[3]], g[4], f"{g[5]:.0f} {g[6]:.0f}")


def planted(folder):
    """a call of whale i, cut from its own clip nearest in time, is added to clips of the other whales, made at a random moment
    0 to 20 s after the listed call: is it heard at its place?"""
    sta, tr = recorders(folder), P.tracks(P.places(folder))
    files = sorted(glob.glob(folder + "/clips/2015_01_29_*.mat"))
    C = [clip(f, sta) for f in files]
    a = np.array([min(q[0] for q in c.values()) for c in C])
    home = {}
    for i in range(3):
        for u in tr[i][0]:
            k = np.flatnonzero((a > u - 12) & (a < u))
            if len(k):
                home.setdefault(i, []).append((u, int(k[-1])))
    rng, hit = np.random.default_rng(5), []
    for i in range(3):
        U = np.array([u for u, _ in home[i]])
        for j in range(3):
            for u, k in home[j] if j != i else ():
                if not tr[i][0][0] < u < tr[i][0][-1]:
                    continue
                u1, k1 = home[i][int(np.argmin(np.abs(U - u)))]
                if k1 == k:
                    continue
                at = u + rng.uniform(0, 20)
                mix = {}
                for n, (t0, dt, d) in C[k].items():
                    if n in C[k1] and abs(C[k1][n][1] - dt) < 1e-6:
                        s0, _, e = C[k1][n]
                        b = u1 + np.sqrt(np.hypot(np.interp(u1, tr[i][0], tr[i][1]) - sta[n][0], np.interp(u1, tr[i][0], tr[i][2]) - sta[n][1]) ** 2 + sta[n][2] ** 2) / P.C
                        p, r = int((b - .4 - s0) / dt), int((b - .4 + at - u1 - t0) / dt)      # 4.5 s of sound from 0.4 s before it arrives
                        m = min(int(4.5 / dt), len(e) - p, len(d) - r)
                        d = d.copy()
                        if p >= 0 and r >= 0 and m > 0:
                            w = e[p:p + m] - np.median(e)
                            d[r:r + m] += w * np.minimum(1, np.minimum(np.arange(m), np.arange(m)[::-1]) * dt / .1)
                    mix[n] = (t0, dt, d)
                t = at + np.arange(-1, 1.05, STEP)
                s = listen(ready(mix), sta, lambda q: (np.full(len(q), np.interp(u1, tr[i][0], tr[i][1])), np.full(len(q), np.interp(u1, tr[i][0], tr[i][2]))), t)
                if np.isfinite(s).all():
                    hit.append((at - u, s.max()))
    hit = np.array(hit)
    print("calls planted after another whale's listed call:", "; ".join(
        f"{a} to {b} s after it was made: heard {(hit[k, 1] >= HEARD).sum()} of {k.sum()}" for a, b in ((0, 5), (5, 10), (10, 15), (15, 20)) for k in [(hit[:, 0] >= a) & (hit[:, 0] < b)]))


if __name__ == "__main__":
    a = sys.argv
    if len(a) < 3:
        sys.exit(__doc__)
    if a[1] == "cover":
        cover(a[2])
        by_chance(a[2])
    else:
        {"tune": tune, "score": score}[a[1]](a[2])
