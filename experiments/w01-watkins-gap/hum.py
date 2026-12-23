"""Hum calibration per tape (outcome-free: only the 0-1 kHz band is read).
Per FLAC channel: 20 s blocks; Welch PSD (0.1 Hz res, 0.05 Hz bins), whitened by a
running median (dB above local floor). A harmonic comb f0 in [45,70] Hz (0.005 Hz
grid) is scored by the mean whitened level at h*f0, h=1..8 (linear interpolation).
Block f0 = argmax; blocks with comb score >= MINSCORE dB are kept.
Tape estimate = median of kept block f0; uncertainty = block SD and SE.
Usage: hum.py [--rate HZ] [--groups groups.txt] out.csv file1.flac [...]
--rate reads every file at that rate instead of its FLAC header (the channel cuts are 40 kHz;
the header of 90039002 wrongly says 43,900 Hz). Also writes out_groups.csv: per group of channel
cuts (or per tape without --groups), the channels that keep at least 2 blocks and half of them with
a block SD of at most 0.1 Hz, the median of their f0 and the speed factor f0/60."""
import sys, csv, numpy as np, soundfile as sf
from scipy.signal import welch, decimate
from scipy.ndimage import median_filter
MINSCORE = 6.0
GRID = np.arange(45.0, 70.0, 0.005)
H = np.arange(1, 9)

def blocks_f0(path, block=20.0, rate=None):
    info = sf.info(path); fs = rate or info.samplerate
    x, _ = sf.read(path, always_2d=True); x = x[:, 0]
    y = x; q = int(fs // 2000)
    for step in (10, 5, 4, 2):
        while q % step == 0 and q > 1:
            y = decimate(y, step, ftype='fir', zero_phase=True); q //= step
    fsd = fs * len(y) / len(x)
    nb = int(block * fsd); res = []
    for s in range(0, len(y) - nb + 1, nb):
        f, P = welch(y[s:s+nb], fs=fsd, nperseg=int(10 * fsd), nfft=int(20 * fsd))
        L = 10 * np.log10(P + 1e-30)
        W = L - median_filter(L, size=61, mode='nearest')   # ~3 Hz floor
        m = f <= 600
        f, W = f[m], W[m]
        sc = np.mean([np.interp(h * GRID, f, W) for h in H], axis=0)
        i = int(np.argmax(sc))
        res.append((s / fsd, float(GRID[i]), float(sc[i]), [round(float(np.interp(h * GRID[i], f, W)), 1) for h in H]))
    return fs, len(x) / fs, res

if __name__ == '__main__':
    args = sys.argv[1:]; rate = None; groups = None
    while args[0].startswith('--'):
        if args[0] == '--rate':
            rate = int(args[1])
        elif args[0] == '--groups':
            groups = args[1]
        args = args[2:]
    rows = []
    for p in args[1:]:
        fs, dur, res = blocks_f0(p, rate=rate)
        kept = np.array([r[1] for r in res if r[2] >= MINSCORE])
        name = p.split('/')[-1].replace('.flac', '')
        med = float(np.median(kept)) if len(kept) else float('nan')
        sd = float(np.std(kept, ddof=1)) if len(kept) > 1 else float('nan')
        se = sd / np.sqrt(len(kept)) if len(kept) > 1 else float('nan')
        score = float(np.median([r[2] for r in res])) if res else float('nan')
        harm = res[len(res)//2][3] if res else []
        rows.append(dict(cut=name, fs=fs, dur_s=round(dur, 1), blocks=len(res), kept=len(kept), f0_med=round(med, 3),
                         f0_sd=round(sd, 3), f0_se=round(se, 3), f0_min=round(float(kept.min()), 3) if len(kept) else '',
                         f0_max=round(float(kept.max()), 3) if len(kept) else '', comb_db=round(score, 1),
                         speed_vs60=round(med / 60, 4), speed_vs50=round(med / 50, 4), harm_db_mid=' '.join(map(str, harm))))
        print(rows[-1], flush=True)
    with open(args[0], 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    # per group of channel cuts (groups.txt: id date tape factor chA chB chC chD), else per tape
    by = {}
    if groups:
        cut2g = {}
        for line in open(groups):
            p = line.split()
            if p:
                for c in p[4:8]:
                    cut2g[c] = (p[0], p[1], p[2])
        for r in rows:
            by.setdefault(cut2g.get(r['cut'], ('-', '-', r['cut'][:5])), []).append(r)
    else:
        for r in rows:
            by.setdefault(('-', '-', r['cut'][:5]), []).append(r)
    trows = []
    for key in sorted(by, key=lambda k: (k[2], k[0])):
        rs = by[key]
        # a channel counts if it keeps >= 2 blocks, at least half of them, and its block SD is <= 0.1 Hz
        use = [r for r in rs if r['kept'] >= 2 and 2 * r['kept'] >= r['blocks'] and r['f0_sd'] <= 0.1]
        f0 = [r['f0_med'] for r in use]
        med = float(np.median(f0)) if f0 else float('nan')
        trows.append(dict(group=key[0], date=key[1], tape=key[2], channels=len(rs), usable=len(use), f0_med=round(med, 3),
                          f0_min=min(f0) if f0 else '', f0_max=max(f0) if f0 else '', speed_vs60=round(med / 60, 4)))
        print('group', trows[-1], flush=True)
    with open(args[0].replace('.csv', '') + '_groups.csv', 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(trows[0])); w.writeheader(); w.writerows(trows)
