"""Is there a sounder's beat in a recording, and when does its last ping come?

    python3 pings.py list.csv sounds/        # streams each recording, keeps only the times of its short sounds
    python3 pings.py beats sounds/ out.csv   # looks for groups of three pulses that come again every 3 s

A sound counts when it stands 10 dB over the median of its second (2 to 7.5 kHz, 1 ms).
"""
import csv, hashlib, io, os, sys, urllib.request
import numpy as np

FAR = 'https://storage.googleapis.com/noaa-passive-bioacoustic/'
STEP = .0005


def fetch(name):
    for again in range(4):
        try:
            return urllib.request.urlopen(FAR + name, timeout=300).read()
        except Exception:
            if again == 3: raise


def peaks(x, fs):
    """Times and loudness over the background of the short sounds."""
    n = len(x)
    size, edge = fs * 30, fs // 10
    w = max(1, int(fs * .001)); hop = int(round(fs * STEP))
    env = []
    for a in range(0, n, size):
        lo, hi = max(0, a - edge), min(n, a + size + edge)
        f = np.fft.rfft(x[lo:hi]); q = np.fft.rfftfreq(hi - lo, 1 / fs)
        f[(q < 2000) | (q > 7500)] = 0
        y = np.fft.irfft(f, hi - lo) ** 2
        c = np.concatenate([[0], np.cumsum(y, dtype=np.float64)])
        # one grid of steps over the whole recording. The first version stopped each block one window short and so lost 1 ms every 30 s
        s = np.arange(-(-a // hop) * hop, min(n - w, a + size), hop) - lo
        env.append((c[s + w] - c[s]) / w)
    e = 10 * np.log10(np.concatenate(env) + 1e-20); assert len(e) == len(range(0, n - w, hop))
    per = int(1 / STEP); k = len(e) // per
    m = np.median(e[:k * per].reshape(k, per), 1)
    b = np.interp(np.arange(len(e)), (np.arange(k) + .5) * per, m)
    d = e - b; r = 10
    top = np.max(np.lib.stride_tricks.sliding_window_view(np.pad(d, r, constant_values=-99), 2 * r + 1), 1)
    i = np.flatnonzero((d >= 6) & (d == top))
    return (i * hop + w / 2) / fs, d[i], n / fs


def listen(job):
    import soundfile as sf
    row, folder = job
    path = os.path.join(folder, f"{row['recorder']}_{row['stamp']}.npz")
    if os.path.exists(path): return
    raw = fetch(row['file']); x, fs = sf.read(io.BytesIO(raw), dtype='float32', always_2d=True)
    t, s, n = peaks(x[:, 0].astype(float), fs)
    np.savez_compressed(path, t=t.astype(np.float64), s=s.astype(np.float32), n=n, sha=hashlib.sha256(raw).hexdigest(), size=len(raw))


def near(t, x, w):
    if len(t) < 2: return np.zeros(np.shape(x), bool)
    i = np.clip(np.searchsorted(t, x), 1, len(t) - 1)
    return np.minimum(abs(t[i] - x), abs(t[i - 1] - x)) <= w


def change(hit):
    """For every column: from the first group to which last group is the beat most clearly there?"""
    N = len(hit); c = np.cumsum(hit, 0); e = np.arange(1, N + 1)[:, None]
    a, b = c / e, (c[-1] - c) / np.maximum(1, N - e)
    log = lambda p, m: m * (p * np.log(np.clip(p, 1e-3, 1)) + (1 - p) * np.log(np.clip(1 - p, 1e-3, 1)))
    # against chance: the share after the end, or one group in twenty if that is more
    q = np.clip(np.maximum(b, .05), 1e-3, 1 - 1e-3); q = np.minimum(q, .999)
    gain = log(a, e) - e * (a * np.log(q) + (1 - a) * np.log(1 - q))
    return np.where((a >= .6) & (e >= 8), gain, -1.), a, b


def beat(t, s, n, period, gaps):
    """The best beat from the start of the recording to one last group of three pulses, `gap` apart."""
    t = t[s >= 10]; best = (-1.,) + (0,) * 6
    for P in period + np.arange(-6, 7) * 3e-5:
        k = int(round(P / .002)); at = np.arange(int(n / P) - 1)[:, None] * P + np.arange(k)[None] * P / k
        one = near(t, at, .003).astype(np.int8)
        for g in gaps:
            j = int(round(g / .002)); hit = (one + np.roll(one, -j, 1) + np.roll(one, -2 * j, 1)) >= 2
            keep = np.flatnonzero(hit.sum(0) >= 5)
            if not len(keep): continue
            v, a, b = change(hit[:, keep]); i, m = np.unravel_index(np.argmax(v), v.shape)
            if v[i, m] > best[0]: best = (float(v[i, m]), i + 1, float(a[i, m]), float(b[i, m]), float(P), float(g), float(keep[m] * P / k))
    return best


def last(t, n, P, g, ph, groups):
    """Period and gap once more from the pulses themselves, then the last ping, with sounds from 6 dB on."""
    for again in range(4):
        i = np.arange(groups if again < 3 else int((n - ph) / P)); X, Y = [], []
        for j in range(3):
            want = i * P + ph + j * g; m = np.clip(np.searchsorted(t, want), 1, len(t) - 1)
            got = np.where(abs(t[m] - want) < abs(t[m - 1] - want), t[m], t[m - 1]); ok = abs(got - want) <= .004
            X += [(q, 1, j) for q in i[ok]]; Y += list(got[ok])
        if again == 3: break
        P, ph, g = np.linalg.lstsq(np.array(X, float), np.array(Y), rcond=None)[0]
    s = np.arange(int((n - ph - 2 * g) / P) + 1) * P + ph
    hit = (near(t, s, .003).astype(int) + near(t, s + g, .003) + near(t, s + 2 * g, .003)) >= 2
    v, a, b = change(hit[:, None]); i = int(np.argmax(v)); cut = i >= len(s) - 4
    return P, g, float(s[i]), i + 1, float(a[i, 0]), float('nan') if cut else float(b[i, 0]), cut


def score(path):
    z = np.load(path); t, s, n = z['t'], z['s'], float(z['n'])
    v = beat(t, s, n, 3.0, np.arange(.540, .5561, .002))
    # clocks that nobody runs: the same search with other periods and gaps
    wrong = max(beat(t, s, n, p, np.arange(g, g + .0161, .002))[0] for p, g in ((2.83, .540), (3.17, .540), (3.0, .610), (3.0, .470)))
    P, g, end, groups, a, b, cut = last(t, n, v[4], v[5], v[6], v[1]) if v[0] > 0 else (0., 0., float('nan'), 0, 0., 0., False)
    return (os.path.basename(path)[:-4], v[0], groups, a, b, P, g, end, 'yes' if cut else 'no', wrong, str(z['sha']), int(z['size']), round(n, 2), int((s >= 10).sum()))


def main():
    from multiprocessing import get_context
    with get_context('fork').Pool(4) as pool:
        if sys.argv[1] != 'beats':
            rows = list(csv.DictReader(open(sys.argv[1]))); os.makedirs(sys.argv[2], exist_ok=True)
            for _ in pool.imap_unordered(listen, [(r, sys.argv[2]) for r in rows]): pass
            return
        out = pool.map(score, sorted(os.path.join(sys.argv[2], f) for f in os.listdir(sys.argv[2]) if f.endswith('.npz')), chunksize=2)
    with open(sys.argv[3], 'w', newline='') as f:
        c = csv.writer(f, lineterminator='\n')
        c.writerow('recording,strength,groups,share_before,share_after,period,gap,last_ping,to_the_end,strength_wrong_clock,sha256,bytes,seconds,sounds'.split(','))
        for r in out: c.writerow([f'{x:.5f}' if i in (5, 6) else f'{x:.3f}' if isinstance(x, float) else x for i, x in enumerate(r)])


if __name__ == '__main__':
    main()
