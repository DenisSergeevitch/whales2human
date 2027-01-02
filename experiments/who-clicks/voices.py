"""voices.py CLICKS_DIR META.yaml OUT.csv PROCESSES FILES.txt

One row for every whale in every minute: its voice (the spacing of the pulses inside its clicks) and its direction. Rules: plan.md"""
import sys
from datetime import datetime, timezone
from functools import partial
from multiprocessing import Pool
from pathlib import Path

import numpy as np
import yaml
from scipy.ndimage import gaussian_filter1d, median_filter

NAMES, TRIANGLES = ["A1", "A2", "A3", "C", "B1", "B2", "B3"], [(0, 1, 2), (4, 5, 6)]
MOVED = datetime(2023, 12, 11, 10, tzinfo=timezone.utc).timestamp()      # a net had shifted B3 by 80 m, its place is measured only from here on
SOUND, WIN = 1469.0, 60.0                                                # m/s, s
stamp = lambda s: datetime.fromisoformat(str(s)).replace(tzinfo=timezone.utc).timestamp()
when = lambda name: datetime.strptime(name[:20], "%Y-%m-%d--%H-%M-%S").replace(tzinfo=timezone.utc).timestamp()

# ---- clicks with one delay

BIN, TURN = .0010, 4e-3                                                  # s, and s of delay per s: a whale at 3 m/s
CLOCK = .040                                                             # s by which a delay may exceed the distance, because the clocks drift


def line(t, u, far, mid, need):
    """The delay u - t, a curve in time, that most of the clicks t share: for each t its partner in u or -1, and the delay at mid"""
    lo, hi = np.searchsorted(u, t - far), np.searchsorted(u, t + far)
    i = np.repeat(np.arange(len(t)), hi - lo)
    if len(i) < need:
        return None
    j = np.concatenate([np.arange(a, b) for a, b in zip(lo, hi)])
    x, d, best = t[i] - mid, u[j] - t[i], (0, 0, 0)
    for b in np.arange(-TURN, TURN + 1e-9, BIN / WIN):
        h = np.bincount(((d - b * x + far + TURN * WIN) / BIN).astype(int))
        h = h[1:] + h[:-1]
        k = int(h.argmax())
        if h[k] > best[0]:
            best = h[k], b, (k + 1) * BIN - far - TURN * WIN
    if best[0] < need:
        return None
    p = np.array(best[1:])
    for width in (2 * BIN, BIN, BIN):
        m = abs(d - np.polyval(p, x)) < width
        if m.sum() < need:
            return None
        p = np.polyfit(x[m], d[m], 2 if m.sum() > 12 and np.ptp(x[m]) > WIN / 2 else 1)
    r = abs(d - np.polyval(p, x))
    out, off = np.full(len(t), -1), np.full(len(t), np.inf)
    for a, b, q in zip(i[r < BIN], j[r < BIN], r[r < BIN]):
        if q < off[a]:
            out[a], off[a] = b, q
    s = t[out >= 0] - mid
    return (out, float(np.polyval(p, np.clip(0, s.min(), s.max())))) if len(s) else None


def trains(T, seconds, far, need=15, most=8):
    """Sets of clicks with one direction: (minute, triangle, {channel: clicks}, {channel: delay})"""
    for tri in TRIANGLES:
        a, b, c = tri
        for s in np.arange(0, seconds - WIN + 1, WIN):
            i, mid = np.flatnonzero((T[a] >= s) & (T[a] < s + WIN)), s + WIN / 2
            for _ in range(most):
                if len(i) < need or (p := line(T[a][i], T[b], far[a, b], mid, need)) is None:
                    break
                on = p[0] >= 0
                if (q := line(T[a][i[on]], T[c], far[a, c], mid, need)) is None:
                    i = i[~on]
                    continue
                both = q[0] >= 0
                own = i[on][both]
                i, t = np.setdiff1d(i, own), T[a][own]
                g, tau = {a: own, b: p[0][on][both], c: q[0][both]}, {a: 0.0, b: p[1], c: q[1]}
                gap = np.diff(t)
                if np.mean(gap < .3) >= .1 or not .35 < np.median(gap) < 2.5:           # not a sperm whale that hunts
                    continue
                for k in range(7):
                    if k not in tri and (r := line(t, T[k], far[a, k], mid, max(12, len(own) // 4))):
                        g[k], tau[k] = r[0], r[1]
                yield s, a, g, tau


def follows(t, u):
    """The largest share of the smaller of two trains that comes at one lag, within 4 ms, of up to 10 s after a click of t"""
    d = (u[None] - t[:, None]).ravel()
    h = np.bincount((d[(d > 0) & (d < 10)] / .002).astype(int), minlength=2)
    return (h[1:] + h[:-1]).max() / min(len(t), len(u)), (int((h[1:] + h[:-1]).argmax()) + 1) * .002


# ---- its voice

LOW, HIGH, STEP = 3.5, 10.0, .02                                         # ms
F = np.fft.rfftfreq(4096, 1e-5)
BAND = (F > 1200) & (F < 9000)
LAG = np.arange(LOW - 1, HIGH + 1.5, STEP)
WAVE = (np.hanning(BAND.sum())[:, None] * np.exp(2j * np.pi * F[BAND][:, None] * LAG * 1e-3)).astype(np.complex64)
TAPER = np.ones(1600, np.float32)
TAPER[:80], TAPER[-150:] = .5 - .5 * np.cos(np.pi * np.arange(80) / 80), .5 + .5 * np.cos(np.pi * np.arange(150) / 150)


def spacing(cuts):
    """Spacing of the pulses in ms and its quality, the height of the best peak over the next best"""
    if len(cuts) < 8:
        return np.nan, 0.0
    s = np.log(abs(np.fft.rfft(np.asarray(cuts, np.float32) * TAPER, 4096, axis=1)[:, BAND]) ** 2 + 1e-9).astype(np.float32)
    x = (s - s.mean(1, keepdims=True)) @ WAVE
    x /= np.sqrt((abs(x) ** 2).mean(1, keepdims=True)) + 1e-9
    x *= np.minimum(1, 2 / np.maximum(abs(x), 1e-9))
    h = abs(x.sum(0)) ** 2 / len(x)
    h = h / np.maximum(median_filter(h, round(4 / STEP) + 1), 1)
    q = gaussian_filter1d(h, .08 / STEP)
    k = np.flatnonzero((q[1:-1] >= q[:-2]) & (q[1:-1] > q[2:])) + 1
    k = k[(LAG[k] >= LOW) & (LAG[k] <= HIGH)]
    if not len(k):
        return np.nan, 0.0
    i = k[q[k].argmax()]
    near = lambda x: abs(x - LAG[i]) < .3 + STEP / 2
    m = near(LAG)
    return float((LAG[m] * h[m]).sum() / h[m].sum()), float(q[i] / max(q[k[~near(LAG[k])]].max(initial=0), 3.0))


# ---- its direction

def toward(P, tau, far=6000.0):
    """Compass direction in degrees of a whale 150 m deep and far m away from the middle of a triangle, and the misfit of its delays in ms"""
    mid = P.mean(0)

    def miss(a):
        s = mid + far * np.stack([np.sin(a), np.cos(a), 0 * a], -1)
        s[..., 2] = -150
        d = np.linalg.norm(s[..., None, :] - P, axis=-1) / SOUND - tau
        return np.sqrt(((d - d.mean(-1, keepdims=True)) ** 2).mean(-1))
    a = np.radians(np.arange(0, 360, .5))
    a = a[miss(a).argmin()] + np.radians(np.arange(-.5, .5, .01))
    m = miss(a)
    return float(np.degrees(a[m.argmin()]) % 360), float(m.min() * 1e3)


def rows(name, clicks, meta):
    Y = yaml.safe_load(open(meta))["hydrophones"]
    pos = np.array([[Y[h]["position"][k] for k in ("x_m", "y_m", "z_m")] for h in NAMES])
    start, out, fix = when(name), [], []
    for h in NAMES:                                                      # what the archive's smooth clock leaves over at the checks of each recorder
        m = Y[h]["time_mapping"]
        u, s = (np.array([stamp(x) for x in m[k]]) for k in ("measurement_utc_times", "measurement_sampling_times"))
        zero = stamp(m["reference_time"])
        fix.append(np.interp(start + 300, u, u - zero - np.polyval(m["polynomial_coefficients"], s - zero)))
    with np.load(Path(clicks) / f"{name[:20]}.npz") as z:
        T, K, W, seconds = [z[f"t{c}"] + fix[c] for c in range(7)], [z[f"k{c}"] for c in range(7)], [z[f"w{c}"] for c in range(7)], float(z["seconds"])
        L = [z[f"a{c}"][:, 0] for c in range(7)]
    far = np.linalg.norm(pos[:, None] - pos[None], axis=2) / 1465 + CLOCK
    if start < MOVED:
        far[6], far[:, 6] = far[6] + .06, far[:, 6] + .06
    heard = list(trains(T, seconds, far))
    for s, a, g, tau in heard:
        back = max([(0.0, 0.0)] + [follows(T[a][h[a]], T[a][g[a]]) for u, b, h, _ in heard if (u, b) == (s, a) and h is not g])
        cuts = {c: W[c][np.isin(K[c], k[k >= 0])] for c, k in g.items()}
        ms, quality = spacing(np.concatenate(list(cuts.values())))
        each = [spacing(cuts[c]) if c in cuts else (np.nan, 0.0) for c in range(7)]
        groups = [spacing(np.concatenate([cuts[c] for c in tri if c in cuts])) if any(c in cuts for c in tri) else (np.nan, 0.0) for tri in TRIANGLES]
        tri = [a, a + 1, a + 2]
        way, misfit = toward(pos[tri], np.array([tau[c] for c in tri]))
        out.append((start + s + WIN / 2, NAMES[a][0], len(g[a]), sum(map(len, cuts.values())), ms, quality, way, misfit, len(g), *back, float(np.median(np.diff(T[a][g[a]]))), float(np.median(L[a][g[a]])), *[v for p in groups + each for v in p]))
    return out


HEAD = ["time", "site", "clicks", "cuts", "voice", "quality", "way", "misfit", "channels", "share", "lag", "gap", "level",
        *(f"{k}{n}" for n in ["A", "B", *NAMES] for k in ("voice", "quality"))]

if __name__ == "__main__":
    clicks, meta, out, jobs, files = sys.argv[1:]
    with Pool(int(jobs)) as p, open(out, "w") as f:
        print(*HEAD, sep=",", file=f)
        for r in p.imap(partial(rows, clicks=clicks, meta=meta), Path(files).read_text().split()):
            for q in r:
                assert len(q) == len(HEAD)
                print(*(v if isinstance(v, (str, int)) else f"{v:.10g}" if k == "time" else f"{v:.3f}" for k, v in zip(HEAD, q)), sep=",", file=f)
