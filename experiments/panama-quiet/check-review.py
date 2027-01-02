"""The reviewer's own count, written from plan.md, without panama.py, sound.py or check.py (numpy, scipy).
  python3 -I check-review.py FOLDER"""
import glob, os, sys
import numpy as np
from datetime import datetime, timezone
from scipy.io import loadmat
from scipy.signal import firwin, fftconvolve

I, V, ST = sys.argv[1], 1.5, .1
T0 = datetime(2015, 1, 29, tzinfo=timezone.utc).timestamp()
NAME = ("north", "ahead", "behind")
clock = lambda s: "%02d:%02d:%02d" % (s // 3600, s % 3600 // 60, s % 60)

# ---- the list: seconds of the day, km east, km north
W = [[], [], []]
for line in open(I + "/NonLinLoc_locations.txt"):
    c = line.split()
    if c and c[0] == "150129":
        h = c[1].zfill(4)
        s = int(h[:2]) * 3600 + int(h[2:]) * 60 + float(c[2])
        if s < 43200:
            continue
        x, y = (83.78 - abs(float(c[5])) - abs(float(c[6])) / 60) * 111.1, (float(c[3]) + float(c[4]) / 60 - 3.27) * 110.6
        W[0 if y > 5 else 1 if s < 64800 and x > -6 + 4 * (s / 3600 - 14) else 2].append((s, x, y))
for i in range(3):
    keep = []
    for c in sorted(W[i]):
        if not keep or c[0] - last >= 10:
            keep.append(c)
        last = c[0]
    W[i] = np.array(keep)
print("calls of the three whales:", [len(w) for w in W])


def at(w, t):
    return np.interp(t, w[:, 0], w[:, 1]), np.interp(t, w[:, 0], w[:, 2])


def between(t, a, b):
    """calls in [a, b)"""
    return np.searchsorted(t, b) - np.searchsorted(t, a)


def heard(W):
    """one row per neighbour's call: arrival, travel time, listener, usual pace per second"""
    out = []
    for i, me in enumerate(W):
        for j, he in enumerate(W):
            if i != j:
                x, y = at(me, he[:, 0])
                d = np.hypot(x - he[:, 1], y - he[:, 2])
                a, t, u = he[:, 0] + d / V, me[:, 0], he[:, 0]
                ok = ((d >= 10) & (d < 45) & (a - 320 >= t[0]) & (a + 320 <= t[-1]) & (between(t, a - 320, a + 320) <= 7) & (between(u, u - 320, u + 320) <= 8))
                p = (between(t, a + 120, a + 300) + between(t, a - 300, a - 120)) / 360
                out += [(a[k], d[k] / V, i, p[k], i * 3 + j) for k in np.flatnonzero(ok)]
    return np.array(out)


def seen_due(W, lo, hi, q=None):
    q = heard(W) if q is None else q
    n = sum(between(W[i][:, 0], q[q[:, 2] == i, 0] + lo, q[q[:, 2] == i, 0] + hi).sum() for i in range(3))
    return n, (hi - lo) * q[:, 3].sum()


def before(W):
    q = heard(W)
    n = sum(between(W[i][:, 0], q[q[:, 2] == i, 0] - 2 * q[q[:, 2] == i, 1], q[q[:, 2] == i, 0]).sum() for i in range(3))
    return n, (2 * q[:, 1] * q[:, 3]).sum()


def shift(W, rng, most=900):
    out = []
    for w in W:
        w = w.copy()
        w[:, 0] += rng.uniform(-most, most)
        out.append(w)
    return out


print("1. the list: heard %d; 10 to 30 s after %d of %.1f; before %d of %.1f; first 10 s %d of %.1f" % (len(heard(W)), *seen_due(W, 10, 30), *before(W), *seen_due(W, 0, 10)))
rng = np.random.default_rng(777)
low = 0
for _ in range(4999):
    a, b = seen_due(shift(W, rng), 10, 30)
    low += a == 0
print("   whales moved in time: none seen in %d of 4999 worlds, p = %.4f" % (low, (1 + low) / 5000))

# ---- the sound
sta = {}
for line in open(I + "/instrument_positions.txt"):
    n, a, b, d = line.split()
    if n.startswith("NG"):
        sta[n] = ((float(b) + 83.78) * 111.1, (float(a) - 3.27) * 110.6, abs(float(d)))


def read(path):
    m = loadmat(path)
    h = m["hdr"][0, 0]
    st, tb, out = h["st"].ravel(), h["tbeg"].ravel(), {}
    for k, (n, d) in enumerate(zip(h["sta"].ravel(), m["dath"].ravel())):
        n, d = str(n[0]), np.asarray(d, float).ravel()
        if n in sta and len(d) > 500 and np.isfinite(d).all() and d.std() > 0:
            dt = float(st[min(k, len(st) - 1)])
            f = fftconvolve(d - d.mean(), firwin(int(1.2 / dt) | 1, (32, 40), pass_zero=False, fs=1 / dt), "same") ** 2
            w = np.ones(int(.5 / dt)) / int(.5 / dt)
            p = fftconvolve(f, w, "same")
            p = 10 * np.log10(np.maximum(p, 1e-3 * np.median(p)) + 1e-30)
            g = np.interp(np.arange(0, len(p) * dt, ST), np.arange(len(p)) * dt, p)
            r = np.full(len(g), np.nan)
            for q in range(20, len(g) - 3):
                r[q] = g[q - 3:q + 4].max() - g[q - 20:q - 9].max()
            out[n] = ((float(tb[min(k, len(tb) - 1)]) - 719529) * 86400 - T0, r)
    return out


def ear(C, x, y, t):
    """rise in dB for a call made at (x, y) at times t: middle of the four nearest recorders"""
    far = sorted((np.sqrt((sta[n][0] - x) ** 2 + (sta[n][1] - y) ** 2 + sta[n][2] ** 2), n) for n in C)[:4]
    S = []
    for d, n in far:
        b, r = C[n]
        k = np.round((t + d / V + .7 - b) / ST).astype(int)
        S.append(np.where((k >= 0) & (k < len(r)), r[np.clip(k, 0, len(r) - 1)], np.nan))
    return np.median(S, 0)


def state(W, i, t):
    """seconds since the latest arrival of a neighbour's call at whale i; negative while one is on its way; nan else"""
    x, y = at(W[i], t)
    past, way = np.full(len(t), np.inf), np.full(len(t), np.nan)
    for j in range(3):
        if j != i:
            for s, a, b in W[j]:
                lag = t - s - np.hypot(x - a, y - b) / V
                past = np.where(lag >= 0, np.minimum(lag, past), past)
                way = np.where((t >= s) & (lag < 0), lag, way)
    return np.where(past < 45, past, way)


files = sorted(glob.glob(I + "/clips/2015_01_29_*.mat"))
ears = [set(), set(), set()]
finds = []
for f in files:
    C = read(f)
    if len(C) < 4:
        continue
    b = min(v[0] for v in C.values())
    t = np.round((b - 6 + np.arange(0, 45, ST)) / ST) * ST
    for i, w in enumerate(W):
        u = t[(t >= w[0, 0]) & (t <= w[-1, 0])]
        if not len(u):
            continue
        x, y = at(w, u.mean())
        s = ear(C, x, y, u)
        ears[i].update(np.round(u[np.isfinite(s)] / ST).astype(int).tolist())
        s = np.where(np.isnan(s), -99, s)
        while s.max() >= 17:
            k = int(s.argmax())
            z = u[k]
            if not ((w[:, 0] > z - 12) & (w[:, 0] < z + 2)).any():
                g = [(np.nanmax(np.r_[-99, ear(C, a, c, z + np.arange(-1.5, 1.6, ST))]), np.hypot(a - x, c - y)) for a in np.arange(-16, 21, 1.) for c in np.arange(-16, 21, 1.)]
                finds.append((z, i, s[k], max(g)[1], os.path.basename(f)[11:19]))
            s[np.abs(u - z) < 2] = -99
print("2. sounds at a whale's place that are not listed (time, whale, dB, km from best place, s since the nearest listed call of another whale)")
got = []
for z, i, v, d, f in sorted(finds):
    again = any(k == i and 0 <= z - q < 12 for q, k, _ in got)
    o = min((z - s for j in range(3) if j != i for s in W[j][:, 0]), key=abs)
    print("   %s %-6s %2.0f dB %4.1f km %+4.0f s, arrival %+5.1f s%s" % (clock(z), NAME[i], v, d, o, state(W, i, np.array([z]))[0], "  again or echo" if again else "  not from there" if d > 5 else ""))
    if not again and d <= 5:
        got.append((z, i, v))
print("   counted: %d, of 25 dB or more %d" % (len(got), sum(v >= 24.5 for *_, v in got)))


def add(least):
    out = []
    for i in range(3):
        n = [(z, *at(W[i], z)) for z, k, v in got if k == i and v >= least]
        out.append(np.array(sorted([tuple(r) for r in W[i]] + n)))
    return out


ALL, CLEAR = add(17), add(24.5)
E = [np.array(sorted(e)) for e in ears]
print("3. listed and found calls in the seconds listened to")
HEAR = {(-99, 0): 199 / 227, (0, 5): 180 / 224, (5, 10): .90, (10, 30): .96, (5, 30): .92}      # share of planted calls heard, after2.txt (rounded)
since = [state(W, i, E[i] * ST) for i in range(3)]
for lo, hi in HEAR:
    K = [E[i][(since[i] >= lo) & (since[i] < hi)] for i in range(3)]
    n = lambda F, mv=(0, 0, 0): sum(np.isin(np.round((F[i][:, 0] + mv[i]) / ST).astype(int), K[i]).sum() for i in range(3))
    due = sum(((between(ALL[i][:, 0], k * ST + 120, k * ST + 300) + between(ALL[i][:, 0], k * ST - 300, k * ST - 120)) / 360).sum() * ST for i, k in enumerate(K))
    w = np.array([n(ALL, rng.choice([-1, 1], 3) * rng.uniform(60, 900, 3)) for _ in range(4000)])
    a = n(ALL)
    thin = rng.binomial(w, HEAR[lo, hi])
    print("   %s to %d s: %5.0f s, listed %d, with clear finds %d, with all %d, due %.1f; no link: as few %.3f, as many %.3f; as few when our hearing (%.0f%%) is allowed for %.3f"
          % (lo if lo > -99 else "on its way", hi, sum(map(len, K)) * ST, n(W), n(CLEAR), a, due, (w <= a).mean(), (w >= a).mean(), 100 * HEAR[lo, hi], (thin <= a).mean()))
print("4. found calls put back: 10 to 30 s after %d of %.1f, before %d of %.1f (clear); %d of %.1f, %d of %.1f (all)" % (*seen_due(CLEAR, 10, 30), *before(CLEAR), *seen_due(ALL, 10, 30), *before(ALL)))


def deaf(F, size):
    """a whale's call is lost if a call of another whale reached its place in the `size` s before"""
    out = []
    for i in range(3):
        q = state(F, i, F[i][:, 0]) if size <= 45 else since_long(F, i)
        out.append(F[i][~((q >= 0) & (q < size))])
    return out


def since_long(F, i):
    t = F[i][:, 0]
    best = np.full(len(t), np.inf)
    for j in range(3):
        if j != i:
            x, y = np.interp(F[j][:, 0], t, F[i][:, 1]), np.interp(F[j][:, 0], t, F[i][:, 2])
            a = F[j][:, 0] + np.hypot(x - F[j][:, 1], y - F[j][:, 2]) / V
            lag = t[:, None] - a
            best = np.minimum(best, np.where(lag >= 0, lag, np.inf).min(1))
    return best


print("5. the later pile-up: calls 60 to 130 s after an arrival, times the usual; and the highest of all 70 s windows that start 30 to 100 s after")
top = lambda F, q: max(np.divide(*seen_due(F, a, a + 70, q)) for a in range(30, 101, 10))
q = heard(W)
r, m = np.divide(*seen_due(W, 60, 130, q)), top(W, q)
print("   real list %.2f, highest window %.2f" % (r, m))
for size in (0, 30, 45, 60, 75, 90):
    v = []
    for _ in range(600):
        F = shift(ALL, rng)
        F = deaf(F, size) if size else F
        q = heard(F)
        v.append((np.divide(*seen_due(F, 60, 130, q)), top(F, q), seen_due(F, 10, 30, q)[0]))
    v = np.array(v)
    print("   no link, calls lost for %d s after an arrival: middle %.2f, as high %.3f; highest window as high %.3f" % (size, np.median(v[:, 0]), (v[:, 0] >= r).mean(), (v[:, 1] >= m).mean()))
print("6. how many separate couples of calls stand behind the row 'neither whale can have heard the other', and behind the pile-up")
for name, F in (("list", W), ("with clear finds", CLEAR), ("with all finds", ALL)):
    c = {(i, j, a[0], b[0]) for i in range(3) for j in range(i + 1, 3) for a in F[i] for b in F[j] for d in [np.hypot(*(np.array(at(F[i], b[0])) - b[1:]))] if abs(a[0] - b[0]) < d / V and F[i][0, 0] <= b[0] <= F[i][-1, 0]}
    print("   %s: %d counts, %d couples of calls made closer in time than sound travels" % (name, before(F)[0], len(c)))
q = heard(W)
for k in (1, 2, 5):
    m = np.isin(q[:, 4], (k, {1: 3, 2: 6, 5: 7}[k]))
    print("   %s and %s, 60 to 130 s after an arrival: %d of %.1f; -60 to -30 s: %d of %.1f" % (NAME[k // 3], NAME[k % 3], *seen_due(W, 60, 130, q[m]), *seen_due(ALL, -60, -30, heard(ALL)[np.isin(heard(ALL)[:, 4], (k, {1: 3, 2: 6, 5: 7}[k]))])))
for a, b in ((14, 17), (17, 22)):
    m = (q[:, 0] >= a * 3600) & (q[:, 0] < b * 3600)
    print("   %d to %d h: 60 to 130 s after %d of %.1f; 10 to 30 s after %d of %.1f" % (a, b, *seen_due(W, 60, 130, q[m]), *seen_due(W, 10, 30, q[m])))
print("7. files of the whole set, all days: seconds from the start of one file to the next")
import zipfile
import xml.etree.ElementTree as ET
z, N = zipfile.ZipFile(I + "/whale_call_labels.xlsx"), "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
name = sorted({"".join(t.text or "" for t in s.iter(N + "t")).strip("'")[:19] for s in ET.fromstring(z.read("xl/sharedStrings.xml")).findall(N + "si")})
name = [n for n in name if n[:4] == "2015"]
t = np.array([datetime.strptime(n, "%Y_%m_%d_%H_%M_%S").timestamp() for n in name])
g = np.diff(t)
for day in ("", "2015_01_29", "2015_02_14"):
    k = np.array([n.startswith(day) for n in name[:-1]])
    print("   %s: %d files; next file after 0 to 20 s %d, 20 to 50 s %d, 50 to 80 s %d" % (day or "all days", k.sum(), *(((g[k] >= a) & (g[k] < b)).sum() for a, b in ((0, 20), (20, 50), (50, 80)))))
