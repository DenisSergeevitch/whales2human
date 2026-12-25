"""A right whale call finder with three ways of taking the background away. Own work, numpy and scipy only.

One recorder's sound becomes a picture (time by pitch, 47 to 305 Hz). The background is taken away by one of three
rules used in published programs, 1.8-second pieces go through a small network, and pieces above a limit are entries.
  file  each pitch minus its middle value over the whole 15-minute file
  run   each pitch minus a running mean of the sound before it (weight 15% after 10 s; Baumgartner and Mussoline 2011)
  gpl   each pitch over the mean of its tightest half within a block of 60 s (Helble and others 2012, 2015)
"""
import csv, glob, os, subprocess, urllib.request
import numpy as np
from scipy.signal import lfilter
FS, N, H = 2000, 256, 64
DT = H / FS                       # 32 ms a frame
K0, K1 = 6, 40                    # pitch rows kept
P0, P1, HALF = 3, 26, 16          # rows of 70 to 250 Hz, half a second either side: used for loudness
W, STEP, NMS = 56, 2, 1.0         # piece 1.8 s, looked at every 64 ms, no two entries within 1.0 s
PAD = W // 2 + 2
B60 = int(60 / DT)
EPS = 1 - np.exp(np.log(.15) * DT / 10)
HAN = np.hanning(N + 1)[:-1].astype(np.float32)
BGS = ['file', 'run', 'gpl']
TUNE = ['20190228', '20190328', '20190425']
WEB = 'https://storage.googleapis.com/noaa-passive-bioacoustic/dclde/2027/'

def fetch(folder, name):
    """name: day_time of a sound file or day of a list"""
    p = os.path.join(folder, name + ('.flac' if '_' in name else '.selections.txt'))
    if not os.path.exists(p):
        u = WEB + ('dclde2027_acoustic_monitoring_in_cape_cod_bay/audio/85941ORSUCCB01_002K_M05_multi_%sZ.flac' if '_' in name else 'dclde2027_narw_detections_in_cape_cod_bay/data/%s.selections.txt') % name
        for k in range(5):
            try: b = urllib.request.urlopen(u, timeout=90).read(); break
            except Exception as e: err = e
        else: raise err
        open(p + '.part', 'wb').write(b); os.rename(p + '.part', p)
    return p

def load(p):
    b = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-f', 's16le', '-'], capture_output=True, check=True).stdout
    return np.frombuffer(b, '<i2').reshape(-1, 5).astype(np.float32)

def readlist(p):
    """the authors' list by sound file: recorder 0 to 4, begin, end, score"""
    out = {}
    for r in csv.DictReader(open(p), delimiter='\t'):
        o = float(r['File Offset (s)'])
        out.setdefault(r['Begin File'].split('_multi_')[1][:15], []).append((int(r['Channel']) - 1, o, o + float(r['End Time (s)']) - float(r['Begin Time (s)']), float(r['Score'])))
    return out

frame = lambda t: int(round((t - N / 2 / FS) / DT))          # frame whose middle is at t seconds

def stft(x):
    n = (len(x) - N) // H + 1
    return np.fft.rfft(np.lib.stride_tricks.sliding_window_view(x, N)[::H][:n] * HAN, axis=1)[:, K0:K1].astype(np.complex64)

def db(X): return 20 * np.log10(np.abs(X) + 1.0)

def bg_run(X, m0):
    S = db(X); m, _ = lfilter([EPS], [1, -(1 - EPS)], S, axis=0, zi=((1 - EPS) * m0)[None])
    return S - np.vstack([m0[None], m[:-1]]), m

def mu60(X):
    A = np.sort(np.abs(X), 0); h = len(A) // 2; j = (A[h:] - A[:len(A) - h]).argmin(0)
    c = np.vstack([np.zeros((1, A.shape[1])), np.cumsum(A, 0, dtype=float)]); k = np.arange(A.shape[1])
    return (c[j + h, k] - c[j, k]) / h

def feat(S, c):
    S = np.clip(S, -5, 25); T = (S[:-1] + S[1:]) / 2
    return (T[c[:, None] - W // 2 + np.arange(0, W, 2)[None]] / 10).reshape(len(c), -1).astype(np.float32)

def score(m, F):
    mu, sd, w, b, v, c = m
    return np.maximum((F - mu) / sd @ w + b, 0) @ v + c[0]

def peaks(c, s, th):
    k = np.where(s > th)[0]; k = k[np.argsort(-s[k], kind='stable')]; o = []
    for i in k:
        if all(abs(c[i] - j) * DT >= NMS for j in o): o.append(int(c[i]))
    return sorted(o)

def bandpow(X):
    p = (np.abs(X[:, P0:P1]) ** 2).sum(1); c = np.r_[0, np.cumsum(p, dtype=float)]; o = np.full(len(p), np.nan)
    o[HALF:len(p) - HALF] = (c[2 * HALF + 1:] - c[:-2 * HALF - 1]) / (2 * HALF + 1)
    return o

def noise(bp, i, w=1875): return np.nanmedian(bp[max(0, i - w):i + w])   # middle one-second loudness within a minute either side

class Chan:
    """one recorder in one file; calls can be added to its picture without touching the sound"""
    def __init__(s, x):
        s.X = stft(x); s.n = len(s.X); S = db(s.X); s.med = np.median(S, 0); s.m0 = np.median(S[:300], 0); s.m = bg_run(s.X, s.m0)[1]; s.bp = bandpow(s.X)
    def view(s, plants, lo, hi):
        lo = max(lo, 0); hi = min(hi, s.n); fb = max(1, s.n // B60)
        b0 = min(lo // B60, fb - 1) * B60; e = min((hi - 1) // B60, fb - 1); b1 = (e + 1) * B60 if e < fb - 1 else s.n
        a0 = min([lo] + [max(0, f) for f, _ in plants]); a = min(a0, b0); X = s.X[a:max(b1, hi)].copy()
        for f, C in plants:
            i = f - a; j0 = max(0, -i); j1 = min(len(C), len(X) - i)
            if j1 > j0: X[i + j0:i + j1] += C[j0:j1]
        S = db(X[lo - a:hi - a]); out = {'file': S - s.med}
        out['run'] = bg_run(X[a0 - a:hi - a], s.m[a0 - 1] if a0 > 0 else s.m0)[0][lo - a0:]
        g = np.empty_like(S); q = b0
        while q < hi:
            k = q // B60; e = (k + 1) * B60 if k < fb - 1 else s.n; u0, u1 = max(q, lo), min(e, hi)
            if u1 > u0: g[u0 - lo:u1 - lo] = 20 * np.log10((np.abs(X[u0 - a:u1 - a]) + 1) / (mu60(X[q - a:e - a]) + 1))
            q = e
        out['gpl'] = g
        return lo, out
    def entries(s, M, TH, plants, lo, hi):
        lo = max(lo, PAD); hi = min(hi, s.n - PAD)
        if hi <= lo: return {b: [] for b in M}
        l, V = s.view(plants, lo - PAD, hi + PAD); c = np.arange(lo, hi, STEP)
        return {b: peaks(c, score(M[b], feat(V[b], c - l)), TH[b]) for b in M}
    def whole(s, M):
        l, V = s.view([], 0, s.n); c = np.arange(PAD, s.n - PAD, STEP)
        return c, {b: np.concatenate([score(M[b], feat(V[b], q)) for q in np.array_split(c, 8)]) for b in M}

def models(p):
    z = np.load(p); return {b: [z[b + str(i)] for i in range(6)] for b in BGS}, {b: float(z['th_' + b]) for b in BGS}
def tunefiles(folder, d): return sorted(glob.glob(os.path.join(folder, d + '_*.flac')))
