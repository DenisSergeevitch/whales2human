#!/usr/bin/env python3
"""Is a sperm whale clicking in the first seconds of a recording? For the 8 kHz recordings of JASCO's station 5. Needs numpy, scipy, ffmpeg.

  python3 -I finder.py list NAMES                          names and sizes of all recordings of the station, from the archive's public listing
  python3 -I finder.py fetch NAMES DAYS OUT.npz [THREADS]  DAYS: text file, one day (20160615) a line, or a month (201606). Reads the first BYTES of every recording of these days
                                                           and keeps only click times and loudness. No sound is written to disk
  python3 -I finder.py table OUT.csv IN.npz...             one row a recording: start, whale 0 or 1, clicks, background
  python3 -I finder.py days HEARD.csv LIST.csv             the finder against the owners' daily list (ESRF_stn5_SpermWhale_Presence.csv)
  python3 -I finder.py plant NAMES STAMPS MODEL SEED [sonar]   real clicks of a loud whale (recording MODEL, a time stamp) laid over the recordings of STAMPS (text file, a stamp
                                                           a line) as steady rows of several loudness: the share found. sonar: made-up sonar is laid over them too

The rule is in plan.md, "The finder".
"""
import json, re, subprocess, sys, time, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from scipy.ndimage import median_filter
from scipy.signal import butter, sosfilt

BUCKET, PREFIX = 'noaa-passive-bioacoustic', 'jasco/audio/jasco-esrf/stn5/'
BYTES = 360000                 # first bytes of a recording; 23 to 30 s of sound
SPAN = 22.0                    # seconds used of each, from SKIP on
SKIP = .5                      # the filter settles
FS = 8000
HIGH = butter(6, 2000, 'high', fs=FS, output='sos')
BLOCK = 100                    # 0.2 s: background is the median of 2 ms pieces in a block, then the median over 11 blocks
KEEP, LOUD = 6., 8.            # dB over background: kept in the file, counted as a click
REST = 25                      # 50 ms after a click no second one
ICI = (.4, 1.6)                # s between clicks of a steady row
STEADY, EVEN = .10, 8.         # the next interval differs by at most a tenth, neighbours by at most 8 dB
LEAST = 5                      # clicks in the row


def listing(path):
    out, tok = [], None
    while True:
        q = {'prefix': PREFIX, 'maxResults': 1000}
        if tok: q['pageToken'] = tok
        d = json.load(urllib.request.urlopen(f'https://storage.googleapis.com/storage/v1/b/{BUCKET}/o?' + urllib.parse.urlencode(q), timeout=60))
        out += [(x['name'], int(x['size'])) for x in d.get('items', []) if x['name'].endswith('.flac')]; tok = d.get('nextPageToken')
        if not tok: break
    json.dump(out, open(path, 'w'))


def names(path, days):
    """8 kHz recordings of these days: time stamp and name"""
    out = []
    for n, _ in json.load(open(path)):
        m = re.search(r'\.1\.(\d{8})T(\d{6})Z\.flac$', n)
        if m and (m[1] in days or m[1][:6] in days): out.append((m[1] + 'T' + m[2], n))
    return sorted(out)


def sound(name, size=BYTES):
    for i in range(8):
        try:
            h = {'Range': f'bytes=0-{size - 1}'} if size else {}
            raw = urllib.request.urlopen(urllib.request.Request(f'https://storage.googleapis.com/{BUCKET}/' + urllib.parse.quote(name), headers=h), timeout=90).read(); break
        except Exception: time.sleep(2 + 4 * i)
    else: return None
    p = subprocess.run(['ffmpeg', '-v', 'quiet', '-i', '-', '-f', 'f32le', '-'], input=raw, capture_output=True); return np.frombuffer(p.stdout, '<f4')


def loudness(x):
    """dB of every 2 ms of the band above 2 kHz over its background, and the background itself (dB re full scale)"""
    y = sosfilt(HIGH, x)[int(SKIP * FS):]; n = len(y) // (16 * BLOCK) * BLOCK; q = np.sqrt((y[:n * 16].reshape(-1, 16) ** 2).mean(1)) + 1e-12
    b = median_filter(np.median(q.reshape(-1, BLOCK), 1), 11, mode='nearest'); k = np.arange(len(b)) * BLOCK + BLOCK / 2
    return 20 * np.log10(q / np.interp(np.arange(n), k, b)), 20 * np.log10(np.median(b))


def clicks(x, limit=KEEP):
    r, noise = loudness(x); i = np.flatnonzero((r[1:-1] > limit) & (r[1:-1] >= r[:-2]) & (r[1:-1] > r[2:])) + 1; o = []
    for j in i:
        if o and j - o[-1] < REST:
            if r[j] > r[o[-1]]: o[-1] = j
        else: o.append(j)
    o = np.array(o, int); return o * .002, r[o], noise, len(r) * .002


def row(t, a):
    """clicks in the longest steady row, and its last interval"""
    n = len(t)
    if n < 2: return n, 0.
    k, m = np.searchsorted(t, t + ICI[0]), np.searchsorted(t, t + ICI[1], 'right'); into = [[] for _ in range(n)]; best, at = 1, 0.
    for i in range(n):
        for j in range(k[i], m[i]):
            if abs(a[i] - a[j]) > EVEN: continue
            d = t[j] - t[i]; L = 2 + max((l - 1 for e, l in into[i] if abs(d - e) <= STEADY * e), default=0); into[j].append((d, L))
            if L > best: best, at = L, d
    return best, at


GRID = (4, 6, 8, 10, 13, 16, 20, 25, 30, 40, 50, 65, 80, 100, 130, 170, 220, 280)
_cut = {}


def need(n, span=SPAN):
    """row length that clicks strewn at random reach in at most 1 of 100 tries, plus one; at least LEAST"""
    g = min((x for x in GRID if x >= n), default=GRID[-1])
    if (g, span) not in _cut:
        rng = np.random.default_rng([g, 7]); v = []
        for _ in range(300): t = np.sort(rng.uniform(0, span, g)); t = t[np.r_[True, np.diff(t) > .05]]; v.append(row(t, rng.normal(11, 2.5, len(t)))[0])
        _cut[g, span] = max(LEAST, int(np.percentile(v, 99)) + 1)
    return _cut[g, span]


def heard(t, a, start=0., span=SPAN, loud=LOUD):
    """is there a steady row? and the number of clicks (at most about 280)"""
    m = (t >= start) & (t < start + span) & (a >= loud)
    if m.sum() > GRID[-1]: m &= a >= np.sort(a[m])[-GRID[-1]]             # very many clicks: the loudest 280
    n = int(m.sum()); return n >= LEAST and row(t[m], a[m])[0] >= need(n, span), n


def fetch(path, days, out, threads=6):
    N = names(path, days); R = {}
    def one(z):
        for size in (BYTES, 2 * BYTES, 4 * BYTES):                            # loud sound packs less well: read more if it is too short
            x = sound(z[1], size)
            if x is not None and len(x) >= (SKIP + SPAN + .2) * FS: return z[0], clicks(x[:int((SKIP + SPAN + .2) * FS)])
        return z[0], None
    with ThreadPoolExecutor(threads) as ex:
        for k, v in ex.map(one, N):
            if v is None: print('not read', k, flush=True)
            else: R[k] = v
    ks = sorted(R); np.savez_compressed(out, key=np.array(ks), dur=np.array([R[k][3] for k in ks]), noise=np.array([R[k][2] for k in ks]), off=np.cumsum([0] + [len(R[k][0]) for k in ks]),
                                        t=np.concatenate([R[k][0] for k in ks]).astype('f4'), a=np.concatenate([R[k][1] for k in ks]).astype('f4'))
    print(len(ks), 'of', len(N), 'recordings', flush=True)


def table(out, files):
    R = {}
    for f in files:
        z = np.load(f); o = z['off']
        for i, k in enumerate(z['key'].tolist()): h, n = heard(z['t'][o[i]:o[i + 1]], z['a'][o[i]:o[i + 1]]); R[k] = (int(h), n, round(float(z['noise'][i]), 1))
    with open(out, 'w') as g:
        g.write('start,whale,clicks,noise\n')
        for k in sorted(R): g.write(f'{k[:4]}-{k[4:6]}-{k[6:8]}T{k[9:11]}:{k[11:13]}:{k[13:15]},{R[k][0]},{R[k][1]},{R[k][2]}\n')
    print(len(R), 'recordings, whale heard in', sum(v[0] for v in R.values()))


def days(heard_csv, owners):
    import collections, csv, datetime as dt
    L = {dt.datetime.strptime('20' + r[0], '%Y,%b,%d').date(): r[1] for r in list(csv.reader(open(owners)))[1:] if r[0] != 'NA'}; D = collections.defaultdict(list)
    for r in csv.DictReader(open(heard_csv)): t = dt.datetime.fromisoformat(r['start']); D[t.date()].append((t.hour, int(r['whale'])))
    X = [(d.strftime('%Y-%m'), L[d] == '1', sum(w for _, w in v), len({h for h, w in v if w})) for d, v in sorted(D.items()) if len(v) >= 70 and d in L]; y = np.array([x[1] for x in X]); k = np.array([x[2] for x in X]); a, b = k[y][:, None], k[~y]
    print(f'days {len(X)}: {y.sum()} with 1 in the list, {(~y).sum()} with NA. A day with 1 has more recordings with a whale than a day with NA in {np.mean((a > b) + .5 * (a == b)):.3f} of the pairs')
    for c in (1, 2, 4): print(f'  days with {c} or more such recordings: of the days with 1 {np.mean(k[y] >= c):.3f}, of the days with NA {np.mean(k[~y] >= c):.3f}')
    for m in sorted({x[0] for x in X}): v = [x for x in X if x[0] == m]; z = [x[3] for x in v if not x[1]]; print(f'  {m}: days {len(v)}, with 1 {sum(x[1] for x in v)}, hours a day with a whale {np.mean([x[3] for x in v]):.1f}' + (f', on days with NA {np.mean(z):.1f}' if z else ''))


# ---------- planted whales ----------
def models(x, k=40):
    """the k loudest single clicks of a recording: 24 ms each of the sound itself, divided by their loudness in the finder's band"""
    y = sosfilt(HIGH, x); r, _ = loudness(x); t, a, _, _ = clicks(x); i = np.argsort(-a)[:k]; out = []
    for j in i:
        c = int((t[j] + SKIP) * FS); w = x[c - 48:c + 144].copy(); e = y[c - 48:c + 144]
        if len(w) == 192: out.append(w * np.hanning(192) ** .25 / np.sqrt(np.convolve(e ** 2, np.ones(16) / 16, 'valid').max()))
    return out


def pings(x, rng):
    """made-up sonar after table 2 of the paper: every 15 to 40 s a tone of 1 to 14.5 s that slides within 2.8 to 3.9 kHz, 10 to 40 dB over the background of the band"""
    y = sosfilt(HIGH, x)[4000:]; b = np.sqrt(np.median(y ** 2)); x = x.copy(); t = rng.uniform(-10, 5)
    while t < len(x) / FS:
        d = rng.uniform(1, 14.5); n = np.arange(max(int(t * FS), 0), min(int((t + d) * FS), len(x)))
        if len(n): f0, f1 = rng.uniform(2800, 3900, 2); u = (n / FS - t); x[n] += b * 10 ** (rng.uniform(10, 40) / 20) * np.sqrt(2) * np.sin(2 * np.pi * (f0 * u + (f1 - f0) * u ** 2 / 2 / d))
        t += d + rng.uniform(5, 25)
    return x


def level(x):
    y = sosfilt(HIGH, x)[4000:]; return np.median(np.sqrt((y[:len(y) // 16 * 16].reshape(-1, 16) ** 2).mean(1)))


def whale(x, C, db, rng, b):
    """adds one steady row: interval .5 to 1.1 s, each interval off by 3%, clicks db over the background b, give or take 3 dB"""
    x = x.copy(); g = rng.uniform(.5, 1.1); t = rng.uniform(0, g); end = len(x) / FS - .1
    while t < end:
        c = int(t * FS); x[c:c + 192] += C[rng.integers(len(C))] * b * 10 ** ((db + rng.normal(0, 3)) / 20)
        t += g * (1 + rng.normal(0, .03))
    return x


def planted(path, stamps, model, seed, sonar=False):
    rng = np.random.default_rng(seed); want = open(stamps).read().split(); N = dict(names(path, {w[:8] for w in want + [model]})); C = models(sound(N[model], None)); n = int((SKIP + SPAN + .2) * FS); R = []
    DB = (None, 6, 8, 10, 12, 15, 20)
    for w in want:
        x = sound(N[w], 2 * BYTES)
        if x is None or len(x) < n: print('not read', w); continue
        x = x[:n]; b = level(x); x = pings(x, rng) if sonar else x; v = []
        for db in DB: t, a, noise, _ = clicks(x if db is None else whale(x, C, db, rng, b)); v.append(bool(heard(t, a)[0]))
        t, a, noise, _ = clicks(x); R.append([noise, len(t)] + v)
    R = np.array(R, float); print(len(R), 'recordings', 'with made-up sonar' if sonar else '', '; found with nothing added', R[:, 2].mean().round(2)); half = np.median(R[:, 0])
    for name, k in (('all', R[:, 0] < 99), (f'quieter half, background under {half:.0f} dB', R[:, 0] < half), ('louder half', R[:, 0] >= half)): print(f'  {name}: ' + ', '.join(f'{d} dB {R[k, 3 + i].mean():.2f}' for i, d in enumerate(DB[1:])), flush=True)


if __name__ == '__main__':
    if sys.argv[1] == 'list': listing(sys.argv[2])
    if sys.argv[1] == 'fetch': fetch(sys.argv[2], set(open(sys.argv[3]).read().split()), sys.argv[4], int(sys.argv[5]) if len(sys.argv) > 5 else 6)
    if sys.argv[1] == 'plant': planted(sys.argv[2], sys.argv[3], sys.argv[4], int(sys.argv[5]), 'sonar' in sys.argv[6:])
    if sys.argv[1] == 'table': table(sys.argv[2], sys.argv[3:])
    if sys.argv[1] == 'days': days(*sys.argv[2:4])
