"""Do two sound cleaners keep marked sperm whale clicks? The whole count on open data (S07, CC BY 4.0), with every step that decides a number.

  python3 -I open_check.py fetch FOLDER      original files, 270 MB, each checked by SHA-256
  uv run --no-project --python 3.11 --with numpy --with scipy --with soundfile --with noisereduce==3.0.3 --with torch python open_check.py score FOLDER
  python3 -I open_check.py table [FILE]      score table and ranges again from by_day.csv or another file, standard library only

clips.csv: clip of the DSWP release, its row in DominicaCodas.csv (header = line 1, pairs of ../s07-join-audit/clip-rows.csv), day, SHA-256."""
import csv, hashlib, io, math, random, sys, urllib.request, zipfile
from collections import defaultdict
from pathlib import Path
HERE = Path(__file__).resolve().parent
CLIPS = list(csv.DictReader(open(HERE / 'clips.csv')))
S07 = 'https://huggingface.co/datasets/orrp/DSWP/resolve/a2e5d6dd02fc60343e1288c33314e14e8b7aa5be/'
ZENODO = 'https://zenodo.org/api/records/10817697/files/pratyushasharma/sw-combinatoriality-sw-combinatoriality.zip/content'
NOAA = 'https://storage.googleapis.com/noaa-passive-bioacoustic/sanctsound/audio/'
SEA = {   # first 5,000,000 bytes of each file, SHA-256 of these bytes
    'ci01/sanctsound_ci01_01/audio/SanctSound_CI01_01_671379494_20181101T055951Z.flac': 'e0447fa2e0ddd893eb7f88e5001430fd0bf78d77164b4b186b58fc96a52f9353',
    'gr01/sanctsound_gr01_01/audio/SanctSound_GR01_01_671363112_20181218T011127Z.flac': '3c8d3ced221858d86ecf640559112f53a8a9801419d1f0c04a0aad77384e3705',
    'gr02/sanctsound_gr02_02/audio/SanctSound_GR02_02_470331456_190514075005.flac': 'bcd29c15eb37dfd862b2d527d93c7af0ccee15044877a99e1b404394f832b098',
    'gr03/sanctsound_gr03_02/audio/SanctSound_GR03_02_671666216_190504113002.flac': '565f0a428903a938a39f4369cdeed6e2b6c282f328b02635b376cf4041418cb8'}
NET = 'https://storage.googleapis.com/esp-public-files/biodenoising/model-16kHz-dns48.th'
TABLE_SHA, NET_SHA = '53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45', 'e1f0da9dcecbba5c7fe497daa6e2e35d9f55af895ff893d56ff93409ce7bd24a'
FIELDS = ['sea_sound_added', 'cleaner', 'day', 'marks', 'found_before', 'kept', 'moved_over_1ms', 'in_loudest']
sha = lambda b: hashlib.sha256(b).hexdigest()

def checked(path, want):
    b = Path(path).read_bytes()
    if sha(b) != want: sys.exit(f'{path}: another file, SHA-256 {sha(b)}')
    return path

def fetch(root):
    def get(url, path, want, part=None):
        if path.exists() and sha(path.read_bytes()) == want: return
        path.parent.mkdir(parents=True, exist_ok=True)
        q = urllib.request.Request(url, headers={'Range': f'bytes=0-{part - 1}'} if part else {}); b = urllib.request.urlopen(q).read()
        if path.name == 'DominicaCodas.csv': z = zipfile.ZipFile(io.BytesIO(b)); b = z.read(next(n for n in z.namelist() if n.endswith('/DominicaCodas.csv')))
        if sha(b) != want: sys.exit(f'{url}: SHA-256 {sha(b)}, expected {want}')
        path.write_bytes(b)
    get(ZENODO, root / 'DominicaCodas.csv', TABLE_SHA); get(NET, root / 'net/model-16kHz-dns48.th', NET_SHA)
    for u, h in SEA.items(): get(NOAA + u, root / 'sea' / u.split('/')[-1], h, 5_000_000)
    for r in CLIPS: get(f"{S07}{r['clip']}.wav", root / f"S07/{r['clip']}.wav", r['sha256'])

def quantile(v, p):
    v = sorted(v); i = p * (len(v) - 1); a = int(i); return v[a] + (v[min(a + 1, len(v) - 1)] - v[a]) * (i - a)

def table(name='by_day.csv'):
    """Each day of 20 clicks or more gives one share, kept / found before. Their plain mean is the score.
    Range: draw as many days, with replacement, 4,000 times; take the mean each time; cut .35% at each end (99.3%, seven questions of one plan share .05)."""
    g = defaultdict(list); out = []
    for r in csv.DictReader(open(HERE / name)): g[r['sea_sound_added'], r['cleaner']].append(r)
    for (z, name), rows in g.items():
        use = [r for r in rows if int(r['found_before']) >= 20]; f = lambda r, k: int(r[k]) / int(r['found_before'])
        k = [f(r, 'kept') for r in use]; m = [int(r['moved_over_1ms']) / int(r['kept']) for r in use if int(r['kept'])]
        rnd = random.Random(1); B = [sum(rnd.choices(k, k=len(k))) / len(k) for _ in range(4000)]; lo, hi = quantile(B, .0035), quantile(B, .9965); s = sum(k) / len(k); mv = sum(m) / len(m) if m else 0
        out.append(dict(sea_sound_added=z, cleaner=name, clicks=sum(int(r['found_before']) for r in use), days=len(use), kept=f'{s:.3f}', low=f'{lo:.3f}', high=f'{hi:.3f}', worst_day=f'{min(k):.3f}', best_day=f'{max(k):.3f}', one_pot=f"{sum(int(r['kept']) for r in use) / sum(int(r['found_before']) for r in use):.3f}",
                        moved_over_1ms=f'{mv:.3f}', in_loudest=f"{sum(f(r, 'in_loudest') for r in use) / len(use):.3f}", verdict='safe' if s >= .95 and lo >= .90 and mv <= .05 else 'unsafe' if hi < .95 else 'not shown safe'))
    w = csv.DictWriter(sys.stdout, out[0], lineterminator='\n'); w.writeheader(); w.writerows(out)

def score(root):
    import numpy as np, soundfile as sf, noisereduce as nr, torch, torch.nn as N, torch.nn.functional as F
    from scipy import signal
    from scipy.ndimage import median_filter
    torch.set_num_threads(2); torch.backends.mkldnn.enabled = False

    # ---------- marks: the gaps of the table laid on the clip, first click at .5 s
    f = lambda x: float(x or 0)
    line = {i: r for i, r in enumerate(csv.DictReader(open(checked(root / 'DominicaCodas.csv', TABLE_SHA), encoding='utf-8-sig')), 2)}
    def marks(x, sr, r):
        g = [f(r[f'ICI{k}']) for k in range(1, 10)][:int(f(r['nClicks'])) - 1]
        e = np.abs(signal.hilbert(signal.sosfiltfilt(signal.butter(4, (2000, min(20000, .45 * sr)), 'band', fs=sr, output='sos'), x.astype('f8')))); w = max(1, int(.0005 * sr)); e = np.convolve(e, np.ones(w) / w, 'same'); e /= np.median(e) + 1e-12
        pk = signal.find_peaks(e, height=max(1 + 15 * np.median(abs(e - 1)), .05 * e.max()), distance=int(.005 * sr))[0] / sr; p = .5 + np.r_[0, np.cumsum(g)]; best = (0, None)
        for s in (.99, .995, 1, 1.005, 1.01):        # a clock error of 1% at most; the stretch that puts most clicks within 6 ms of a peak
            q = .5 + (p - .5) * s; h = np.mean([len(pk) > 0 and abs(pk - t).min() < .006 for t in q])
            if h > best[0]: best = (h, q)
        if best[0] < .8: sys.exit('marks do not fit')
        return np.array([(max(int((u - .006) * sr), 0) + int(e[max(int((u - .006) * sr), 0):int((u + .006) * sr)].argmax())) / sr for u in best[1]])   # each mark goes to the loudest point within 6 ms

    # ---------- the Earth Species network (Demucs, 48 channels, 5 layers), written out by us from its description
    class Label: pass          # stands in for one class name in the file, so no outside code runs
    class Net(N.Module):
        def __init__(s, k):
            super().__init__(); s.k, s.st, s.re, s.depth, s.floor = k['kernel_size'], k['stride'], k['resample'], k['depth'], k.get('floor', 1e-3); s.encoder = N.ModuleList(); s.decoder = N.ModuleList(); a = b = 1; h = k['hidden']
            for i in range(s.depth):
                s.encoder.append(N.Sequential(N.Conv1d(a, h, s.k, s.st), N.ReLU(), N.Conv1d(h, 2 * h, 1), N.GLU(1))); d = [N.Conv1d(h, 2 * h, 1), N.GLU(1), N.ConvTranspose1d(h, b, s.k, s.st)]
                if i > 0: d.append(N.ReLU())
                s.decoder.insert(0, N.Sequential(*d)); a = b = h; h *= k['growth']
            s.lstm = N.Module(); s.lstm.lstm = N.LSTM(a, a, 2, bidirectional=not k['causal'])
            if not k['causal']: s.lstm.linear = N.Linear(2 * a, a)
            t = torch.linspace(-55.5, 55.5, 112) * math.pi; w = .5 - .5 * torch.cos(2 * math.pi * torch.arange(1, 224, 2) / 224); s.register_buffer('sinc', ((t.sin() / t) * w)[None, None], persistent=False)
        def up(s, x): b, c, n = x.shape; y = F.conv1d(x.reshape(-1, 1, n), s.sinc, padding=56)[..., 1:].view(b, c, n); return torch.stack([x, y], -1).view(b, c, -1)
        def down(s, x):
            if x.shape[-1] % 2: x = F.pad(x, (0, 1))
            e, o = x[..., ::2], x[..., 1::2]; b, c, n = o.shape; return (e + F.conv1d(o.reshape(-1, 1, n), s.sinc, padding=56)[..., :-1].view(b, c, n)) / 2
        def valid(s, n):
            n = math.ceil(n * s.re)
            for _ in range(s.depth): n = max(math.ceil((n - s.k) / s.st) + 1, 1)
            for _ in range(s.depth): n = (n - 1) * s.st + s.k
            return math.ceil(n / s.re)
        def forward(s, x):
            x = x[:, None]; sd = x.std(-1, keepdim=True); n = x.shape[-1]; x = F.pad(x / (s.floor + sd), (0, s.valid(n) - n)); K = []
            for _ in range(int(math.log2(s.re))): x = s.up(x)
            for e in s.encoder: x = e(x); K.append(x)
            x = s.lstm.lstm(x.permute(2, 0, 1))[0]; x = (s.lstm.linear(x) if hasattr(s.lstm, 'linear') else x).permute(1, 2, 0)
            for d in s.decoder: k = K.pop(); x = d(x + k[..., :x.shape[-1]])
            for _ in range(int(math.log2(s.re))): x = s.down(x)
            return (x[..., :n] * sd)[:, 0]
    torch.serialization.add_safe_globals([(Label, 'biodenoising.denoiser.demucs.Demucs')])
    z = torch.load(checked(root / 'net/model-16kHz-dns48.th', NET_SHA), map_location='cpu', weights_only=True)['model']; print('network settings', {k: v for k, v in z['kwargs'].items()}, file=sys.stderr)
    net = Net(z['kwargs']); net.load_state_dict(z['state'], strict=True); net.eval()
    def through(x):
        with torch.no_grad(): return net(torch.tensor(np.asarray(x, np.float32))[None])[0].numpy()       # clips are shorter than 10 s, so one piece

    # ---------- cleaners: name -> (rate the clicks are read at, function on 48 kHz sound)
    to16 = lambda x: signal.resample_poly(x, 1, 3).astype(np.float32)
    def remover(x):                                    # control that must fail: every 4 ms piece that stands out is scaled down
        n = 192; m = len(x) // n; e = np.sqrt((x[:m * n].reshape(m, n) ** 2).mean(1) + 1e-20); g = np.minimum(1, 2 * median_filter(e, 51) / e); y = x.copy(); y[:m * n] *= np.repeat(g, n); return y
    gate = lambda still: lambda x: nr.reduce_noise(y=x, sr=48000, stationary=still).astype(np.float32)
    CLEAN = {'as it is': (48000, lambda x: x.copy()), 'as it is, 16 kHz': (16000, to16), 'noisereduce, default': (48000, gate(False)), 'noisereduce, steady noise': (48000, gate(True)),
             'network, 16 kHz (default)': (16000, lambda x: through(to16(x))), 'network, full rate': (48000, through), 'click remover (control)': (48000, remover)}

    # ---------- click finder: level 2 to 20 kHz (to 7.5 kHz at 16 kHz), mean over 1 ms, every quarter ms; peaks 20 ms apart
    def env(x, sr):
        y = signal.sosfiltfilt(signal.butter(4, [2000, min(20000, .47 * sr)], 'band', fs=sr, output='sos'), x); n = sr // 1000; return 10 * np.log10(np.convolve(y * y, np.ones(n) / n, 'same')[::sr // 4000] + 1e-14), y
    def picks(e, bar): p, _ = signal.find_peaks(e, height=bar, distance=80); return p / 4000., e[p]
    near = lambda T, m: np.array([np.abs(T - a).min() if len(T) else 9 for a in m]) <= .005
    def lag(a, before, after, sr):                     # ms between the wave of a click before and its best match after
        w = int(.010 * sr); i = int(round(a * sr))
        if i - w < 0 or i + w + 1 > len(after): return 0.
        c = np.abs(signal.correlate(after[i - w:i + w + 1], before[i - w // 2:i + w // 2 + 1], 'valid')); return (c.argmax() - (len(c) - 1) / 2) / sr * 1000
    sea = []
    for u, h in sorted(SEA.items(), key=lambda q: q[0].split('/')[-1]):
        b = []; s = sf.SoundFile(checked(root / 'sea' / u.split('/')[-1], h))
        while sum(map(len, b)) < 60 * s.samplerate: b.append(s.read(s.samplerate, dtype='float32', always_2d=True)[:, 0])
        x = np.concatenate(b)[:60 * s.samplerate]; sea.append(signal.resample_poly(x, 48000 // 1000, s.samplerate // 1000).astype(np.float32) if s.samplerate != 48000 else x)

    D = defaultdict(lambda: np.zeros(5, int))
    for r in CLIPS:
        c = int(r['clip']); x, sr = sf.read(checked(root / f'S07/{c}.wav', r['sha256']), dtype='float32', always_2d=True); x = x[:, int(np.argmax((x ** 2).mean(0)))]; m = marks(x, sr, line[int(r['line'])])
        d = line[int(r['line'])]['Date'].replace('-', '/').split('/'); assert r['day'] == f'{d[2]}-{d[1]}-{d[0]}'
        x = x - x.mean(); g = math.gcd(sr, 48000); x = (signal.resample_poly(x, 48000 // g, sr // g) if sr != 48000 else x).astype(np.float32); x = x / (np.abs(x).max() + 1e-9) * .5; m = m[(m > .05) & (m < len(x) / 48000 - .05)]
        for noisy in (0, 1):
            y = x
            if noisy:                                  # the middle marked click stands 20 dB over the middle level of the sea sound
                e, _ = env(x, 48000); top = [e[max(0, i - 20):i + 21].max() for i in np.round(m * 4000).astype(int)]; a = (7 * c % 50) * 48000; v = sea[c % 4][a:a + len(x)]; y = x + v * 10 ** ((np.median(top) - 20 - np.median(env(v, 48000)[0])) / 20)
            before = {k: env(q, k) for k, q in ((48000, y), (16000, to16(y)))}
            for name, (rate, fn) in CLEAN.items():
                e0, w0 = before[rate]; bar = np.median(e0) + 12; t0, _ = picks(e0, bar); was = near(t0, m); e1, w1 = env(fn(y), rate); now = near(picks(e1, bar)[0], m) & was
                t, h = picks(e1, -1e9); top = near(t[np.argsort(-h)[:len(t0)]], m) & was; mv = sum(abs(lag(a, w0, w1, rate)) > 1 for a in m[now])
                D[noisy, name, r['day']] += [len(m), was.sum(), now.sum(), mv, top.sum()]
    with open(HERE / 'by_day.csv', 'w') as o:
        w = csv.writer(o, lineterminator='\n'); w.writerow(FIELDS)
        for noisy in (0, 1):
            for name in CLEAN:
                for day in sorted({r['day'] for r in CLIPS}): w.writerow([noisy, name, day, *D[noisy, name, day]])

if __name__ == '__main__':
    if sys.argv[1] == 'fetch': fetch(Path(sys.argv[2]))
    if sys.argv[1] == 'score': score(Path(sys.argv[2]))
    if sys.argv[1] == 'score': table()
    if sys.argv[1] == 'table': table(*sys.argv[2:3])
