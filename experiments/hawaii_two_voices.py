"""Can the S08 towed array separate two regular sperm whale click trains in one minute?

Exploratory availability screen. For each six-channel FLAC minute:
1. band-pass 3-20 kHz, decimate to 100 kHz, pick clicks on the rear triplet (phones 4-6);
2. bearing (cone angle) from the phone 4 to phone 6 delay; keep picks with normalized correlation > Q;
3. a bearing cluster carries a "train" if, inside an 8-degree window, consecutive gaps of
   0.3-3 s agree within a tolerance for RUN consecutive gap pairs;
4. the statistic is the largest number of trains, at separate bearings, whose qualifying runs overlap in
   time for at least OVERLAP seconds (sequential runs do not count);
5. compare that number with 200 within-minute shuffles of bearings (times kept);
6. planted control: insert a synthetic regular train (real click waveform, 0.9 s period,
   bearing 50 degrees, envelope peak scaled to the median accepted pick
   after the channels are re-delayed) and ask whether a cluster appears there.

Usage: python3 -I experiments/hawaii_two_voices.py DIR [DIR ...] (FLACs listed in hawaii-two-voices.sha256)
Needs numpy, scipy, soundfile.
"""
import hashlib, pathlib, sys
import numpy as np
import soundfile as sf
from scipy import signal

FS0, DEC = 500_000, 5
FS, C, SPACING = FS0 // DEC, 1500.0, 2.0          # m/s; phones 4 and 6 are 2 m apart
SETTINGS = {"strict": dict(k=6, q=.6, tol=.2, run=3), "relaxed": dict(k=4, q=.45, tol=.35, run=2)}
SHUFFLES, PLANT_DEG, PLANT_PERIOD, OVERLAP = 200, 50.0, 0.9, 1.0
MANIFEST = pathlib.Path(__file__).with_name("hawaii-two-voices.sha256")


def load(path):
    x, fs = sf.read(path, dtype="float32")
    assert fs == FS0, fs
    sos = signal.butter(4, [3000, 20000], "bandpass", fs=FS0, output="sos")
    return signal.sosfiltfilt(sos, x, axis=0)[::DEC].astype(np.float32)


def envelope(y):
    return signal.convolve(np.abs(signal.hilbert(y, axis=0)).sum(1), np.ones(20) / 20, "same")


def picks(y, k, refr=0.02):
    env = envelope(y)
    blk = FS // 2; nb = len(env) // blk
    b = env[: nb * blk].reshape(nb, blk); med = np.median(b, 1)
    thr = np.repeat(med + k * 1.4826 * np.median(np.abs(b - med[:, None]), 1), blk)
    thr = np.r_[thr, np.full(len(env) - len(thr), thr[-1])]
    out, last = [], -10**9
    for j in np.flatnonzero(env > thr):
        if j - last > refr * FS:
            p = j + int(np.argmax(env[j: j + int(.002 * FS)]))
            out.append((p, env[p]))
        last = j
    return out


def bearing(y, i, w=0.001):
    n, m = int(w * FS), int(SPACING / C * 1.1 * FS)
    a, b = y[i - n: i + n, 0], y[i - n: i + n, 2]
    if len(a) < 2 * n:
        return np.nan, 0.0
    cc = signal.correlate(b, a, "full"); lags = np.arange(-len(a) + 1, len(a))
    keep = np.abs(lags) <= m; c = cc[keep]; j = int(np.argmax(c))
    q = c[j] / (np.linalg.norm(a) * np.linalg.norm(b) + 1e-12); lag = float(lags[keep][j])
    if 0 < j < len(c) - 1:
        lag += 0.5 * (c[j - 1] - c[j + 1]) / (c[j - 1] - 2 * c[j] + c[j + 1] + 1e-12)
    return float(np.degrees(np.arccos(np.clip(lag / FS * C / SPACING, -1, 1)))), q


def accepted(y, s):
    rows = []
    for i, e in picks(y, s["k"]):
        ang, q = bearing(y, i)
        if q > s["q"]:
            rows.append((i / FS, ang, e))
    return np.array(rows).reshape(-1, 3)


def clusters(r, s):
    """Bearing clusters that carry a train: (centre, [(first, last) time of every qualifying run])."""
    hits = []
    for b0 in range(0, 180, 4):
        t = np.sort(r[(r[:, 1] >= b0) & (r[:, 1] < b0 + 8), 0])
        g = np.diff(t); run, spans = 0, []
        for i, (a, b) in enumerate(zip(g[:-1], g[1:])):
            run = run + 1 if (.3 <= a <= 3 and abs(b - a) <= s["tol"] * a) else 0
            if run >= s["run"]:
                spans.append((t[i + 1 - run], t[i + 2]))
        if spans:
            hits.append((b0 + 4, spans))
    groups = []
    for h, spans in hits:
        if groups and h - groups[-1][0][-1] <= 8:
            groups[-1][0].append(h); groups[-1][1].extend(spans)
        else:
            groups.append(([h], list(spans)))
    return [(float(np.mean(c)), spans) for c, spans in groups]


def simultaneous(cl):
    """Most clusters with runs in progress together for at least OVERLAP seconds."""
    if len(cl) < 2:
        return len(cl)
    starts = [a for _, spans in cl for a, _ in spans]
    return max(sum(any(a <= t and b >= t + OVERLAP for a, b in spans) for _, spans in cl) for t in starts) or 1


def plant(y, r):
    """Add a regular train at PLANT_DEG built from the minute's strongest accepted click."""
    i = int(r[np.argmax(r[:, 2]), 0] * FS); n = int(.0015 * FS)
    snip = y[i - n: i + n].copy()
    f = np.fft.rfftfreq(len(snip), 1 / FS)
    tau = np.cos(np.radians(PLANT_DEG)) / C          # per metre of spacing
    own = np.array([0, 1, 2]) * (SPACING / 2) * tau   # phone 4 waveform, re-delayed for phones 5 and 6
    base = np.fft.rfft(snip[:, 0])
    train = np.column_stack([np.fft.irfft(base * np.exp(-2j * np.pi * f * d), len(snip)) for d in own])
    train *= np.median(r[:, 2]) / envelope(np.pad(train, ((n, n), (0, 0)))).max()  # same measure as picks()
    z = y.copy()
    for t in np.arange(0.5, len(y) / FS - 0.5, PLANT_PERIOD):
        k = int(t * FS)
        z[k - n: k + n] += train
    return z


def minute(path):
    full = load(path)
    tri = [3, 4, 5] if full.shape[1] == 6 else [0, 1, 2]
    y = full[:, tri]
    rng = np.random.default_rng(20171028)
    res = {"channels": full.shape[1]}
    for name, s in SETTINGS.items():
        r = accepted(y, s); obs = clusters(r, s); trains = simultaneous(obs)
        null = []
        for _ in range(SHUFFLES):
            sh = r.copy(); sh[:, 1] = rng.permutation(sh[:, 1]); null.append(simultaneous(clusters(sh, s)))
        null = np.array(null)
        pl = clusters(accepted(plant(y, r), s), s) if len(r) else []
        res[name] = dict(picks=len(r), trains=trains, anytime=len(obs), null_mean=null.mean(),
                         p=(1 + (null >= trains).sum()) / (1 + SHUFFLES),
                         planted_found=any(abs(c - PLANT_DEG) <= 8 for c, _ in pl),
                         found=[(c, round(float(min(a for a, _ in v)), 1), round(float(max(b for _, b in v)), 1)) for c, v in obs])
    return res


def manifest():
    return {ln.split()[1]: ln.split()[0] for ln in MANIFEST.read_text().splitlines() if ln and not ln.startswith("#")}


if __name__ == "__main__":
    want = manifest(); found = {}
    for d in sys.argv[1:]:
        for p in pathlib.Path(d).glob("*.flac"):
            if p.name in want:
                found[p.name] = p
    missing = sorted(set(want) - set(found))
    if missing:
        sys.exit(f"missing {len(missing)} manifest files, e.g. {missing[0]}")
    print("file | ch | strict picks, simultaneous trains (at any time), shuffled mean, p, planted | relaxed picks, trains, shuffled mean, p, planted")
    tot = {k: [0, 0, 0] for k in SETTINGS}
    for name in sorted(want):
        h = hashlib.sha256(found[name].read_bytes()).hexdigest()
        if h != want[name]:
            sys.exit(f"hash mismatch {name}")
        r = minute(found[name]); cells = []
        for k in SETTINGS:
            v = r[k]; cells.append(f"{v['picks']} {v['trains']} ({v['anytime']}) {v['null_mean']:.2f} {v['p']:.3f} {'yes' if v['planted_found'] else 'no'}")
            tot[k][0] += v["trains"] >= 2; tot[k][1] += v["trains"] >= 2 and v["p"] <= .05; tot[k][2] += v["planted_found"]
        if r["strict"]["anytime"] >= 2:
            print(f"  strict clusters (bearing, first, last second of runs) {r['strict']['found']}")
        print(f"{name[:19]} | {r['channels']} | " + " | ".join(cells), flush=True)
    for k, (two, sig, pl) in tot.items():
        print(f"{k}: minutes with >=2 simultaneous trains {two}/{len(want)}; of those beating shuffles at p<=0.05 {sig}; planted train found {pl}/{len(want)}")
