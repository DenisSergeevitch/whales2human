"""WhaleSonic timing only. Adapted from @gulldan, T-2686 clicks.py and voices.py."""

from datetime import datetime, timezone
from collections import defaultdict
import hashlib
import numpy as np
from scipy.signal import butter, find_peaks, sosfilt
from scipy.ndimage import uniform_filter1d
import soundfile as sf


def peaks(path):
    sos = butter(4, [2000, 18000], "bandpass", fs=50000, output="sos").astype(
        np.float32
    )
    zi = np.zeros((len(sos), 2, 7), np.float32)
    channels = [[] for _ in range(7)]
    with sf.SoundFile(path) as f:
        assert (f.samplerate, f.channels, len(f)) == (200000, 7, 120000000)
        for block, x in enumerate(f.blocks(blocksize=2000000, dtype="float32")):
            half = x.reshape(-1, 2, 7).mean(1)
            y, zi = sosfilt(sos, half.reshape(-1, 2, 7).mean(1), axis=0, zi=zi)
            e = uniform_filter1d(y * y, 100, axis=0)
            for c in range(7):
                q = e[::5, c]
                med = float(np.median(q))
                thr = med + 8 * max(float(np.median(abs(q - med))), 1e-14)
                for p in find_peaks(q, height=thr, distance=300)[0]:
                    a, z = max(0, p * 5 - 5), min(len(e), p * 5 + 6)
                    i = a + int(np.argmax(e[a:z, c]))
                    channels[c].append(block * 10 + i / 50000)
    return [np.asarray(c) for c in channels]


NAMES, TRIANGLES = ["A1", "A2", "A3", "C", "B1", "B2", "B3"], [(0, 1, 2), (4, 5, 6)]
MOVED = datetime(
    2023, 12, 11, 10, tzinfo=timezone.utc
).timestamp()  # a net had shifted B3 by 80 m, its place is measured only from here on
WIN = 60.0
stamp = lambda s: (
    datetime.fromisoformat(str(s)).replace(tzinfo=timezone.utc).timestamp()
)
when = lambda name: (
    datetime.strptime(name[:20], "%Y-%m-%d--%H-%M-%S")
    .replace(tzinfo=timezone.utc)
    .timestamp()
)

# ---- clicks with one delay

BIN, TURN = 0.0010, 4e-3  # s, and s of delay per s: a whale at 3 m/s
CLOCK = 0.040  # s by which a delay may exceed the distance, because the clocks drift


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


def trains(T, seconds, far, need=15, most=8, triangles=TRIANGLES, first=0):
    """Sets of clicks with one direction: (minute, triangle, {channel: clicks}, {channel: delay})"""
    for tri in triangles:
        a, b, c = tri
        for s in np.arange(first, seconds - WIN + 1, WIN):
            i, mid = np.flatnonzero((T[a] >= s) & (T[a] < s + WIN)), s + WIN / 2
            for _ in range(most):
                if (
                    len(i) < need
                    or (p := line(T[a][i], T[b], far[a, b], mid, need)) is None
                ):
                    break
                on = p[0] >= 0
                if (q := line(T[a][i[on]], T[c], far[a, c], mid, need)) is None:
                    i = i[~on]
                    continue
                both = q[0] >= 0
                own = i[on][both]
                i, t = np.setdiff1d(i, own), T[a][own]
                g, tau = (
                    {a: own, b: p[0][on][both], c: q[0][both]},
                    {a: 0.0, b: p[1], c: q[1]},
                )
                gap = np.diff(t)
                if np.mean(gap < 0.3) >= 0.1 or not 0.35 < np.median(gap) < 2.5:
                    continue
                for k in range(len(T)):
                    if k not in tri and (
                        r := line(t, T[k], far[a, k], mid, max(12, len(own) // 4))
                    ):
                        g[k], tau[k] = r[0], r[1]
                yield s, a, g, tau


def follows(t, u):
    """The largest share of the smaller of two trains that comes at one lag, within 4 ms, of up to 10 s after a click of t"""
    d = (u[None] - t[:, None]).ravel()
    h = np.bincount((d[(d > 0) & (d < 10)] / 0.002).astype(int), minlength=2)
    return (h[1:] + h[:-1]).max() / min(len(t), len(u)), (
        int((h[1:] + h[:-1]).argmax()) + 1
    ) * 0.002


def detect_bottom(path, metadata):
    import yaml

    with metadata.open("rb") as stream:
        assert (
            hashlib.file_digest(stream, "sha256").hexdigest()
            == "7bb04fd3759ca1def67baaa49d4bcc43a0a41756ec34e595145c6fff6bf43e4a"
        )
    Y = yaml.safe_load(metadata.read_text())["hydrophones"]
    pos = np.array(
        [[Y[h]["position"][k] for k in ("x_m", "y_m", "z_m")] for h in NAMES]
    )
    T = peaks(path)
    start = when(path.name)
    for i, h in enumerate(NAMES):
        m = Y[h]["time_mapping"]
        u, s = (
            np.array([stamp(x) for x in m[k]])
            for k in ("measurement_utc_times", "measurement_sampling_times")
        )
        zero = stamp(m["reference_time"])
        T[i] += np.interp(
            start + 300,
            u,
            u - zero - np.polyval(m["polynomial_coefficients"], s - zero),
        )
    far = np.linalg.norm(pos[:, None] - pos[None], axis=2) / 1465 + CLOCK
    if start < MOVED:
        far[6], far[:, 6] = far[6] + 0.06, far[:, 6] + 0.06
    heard = list(trains(T, 600, far))
    times = defaultdict(list)
    for s, a, g, _ in heard:
        back = [
            follows(T[a][h[a]], T[a][g[a]])
            for u, b, h, _ in heard
            if (u, b) == (s, a) and h is not g
        ]
        if max([(0, 0)] + back)[0] < 0.3:
            times[NAMES[a][0], int(s)].extend(
                (T[a][g[a]] + start - (start + s + 30)).round(6)
            )
    return {key: np.unique(x) for key, x in times.items()}
