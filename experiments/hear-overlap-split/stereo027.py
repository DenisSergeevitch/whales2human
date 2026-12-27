"""Exploratory addendum (post hoc, after (A) and (B) were scored): channel delay on the one stereo file.

For every annotated click of CETI22-027 (S62R), band-pass both channels 2-24 kHz, take 4 ms around the
channel-1 peak (within +-1.5 ms of the mark) and find the lag of maximum cross-correlation within +-2 ms.
Interleaved pairs (plan definition) are compared with odd/even halves of single rows of 6+ clicks,
by the same AUC separation (>= 0.8) on delay alone. Clicks within 3 ms of another row's click are left out.
Usage: python3 -I stereo027.py <S62R folder>
"""
import os, sys, math
import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfiltfilt, correlate

D = sys.argv[1]
sys.argv = [sys.argv[0], D]
here = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(here, 'split.py')).read().replace('\nmain()\n', '\n')
ns = {'__file__': os.path.join(here, 'split.py'), '__name__': 'sp'}
exec(compile(src, 'split.py', 'exec'), ns)

rows = ns['read_rows'](os.path.join(D, 'CETI22-027.xls'))
pairs = ns['interleaved_pairs'](rows)
ov = set(a for p in pairs for a in p)
x, fs = sf.read(os.path.join(D, 'wav', 'CETI22-027.WAV'), dtype='float64')
sos = butter(4, [2000, 24000], btype='bandpass', fs=fs, output='sos')
y1 = sosfiltfilt(sos, x[:, 0]); y2 = sosfiltfilt(sos, x[:, 1])
print('channel correlation (whole file, band-passed):', round(float(np.corrcoef(y1, y2)[0, 1]), 3))
allc = sorted((t, ri) for ri, r in enumerate(rows) for t in r)
times = np.array([a for a, _ in allc]); owners = np.array([b for _, b in allc])
L = int(0.002 * fs); H = int(0.002 * fs)


def delays(ri):
    out = []
    for t in rows[ri]:
        if ((np.abs(times - t) < 0.003) & (owners != ri)).any():
            continue
        c = int(round(t * fs)); h = int(round(0.0015 * fs))
        p = c - h + int(np.argmax(np.abs(y1[c - h:c + h + 1])))
        a, b = p - H, p + H
        s1 = y1[a:b]; s2 = y2[a - L:b + L]
        cc = correlate(s2, s1, mode='valid')  # index k -> lag k - L samples (ch2 later if positive)
        k = int(np.argmax(np.abs(cc)))
        out.append((k - L) / fs * 1000)
    return out


dl = [delays(ri) for ri in range(len(rows))]
auc = ns['auc']
P = []
for a, b in pairs:
    if len(dl[a]) >= 3 and len(dl[b]) >= 3:
        s = 2 * abs(auc(dl[a], dl[b]) - .5)
        P.append((a, b, s, np.median(dl[a]), np.median(dl[b])))
Cn = []
for ri in range(len(rows)):
    if ri not in ov and len(rows[ri]) >= 6 and len(dl[ri]) >= 6:
        Cn.append(2 * abs(auc(dl[ri][0::2], dl[ri][1::2]) - .5))
sp = sum(p[2] >= 0.8 for p in P); sc = sum(c >= 0.8 for c in Cn)
print(f'interleaved pairs {len(pairs)}, eligible {len(P)}; delay-separated {sp}/{len(P)}')
print(f'control single rows {len(Cn)}; delay-separated {sc}/{len(Cn)}')
md = [abs(p[3] - p[4]) for p in P]
print('median |delay difference| between paired rows (ms):', round(float(np.median(md)), 3) if md else None)
sd = [np.std(d) for d in dl if len(d) >= 3]
print('median within-row delay SD (ms):', round(float(np.median(sd)), 3))
for p in P:
    print(f'  rows {p[0]:3d},{p[1]:3d}  sep {p[2]:.2f}  median delay {p[3]:+.3f} vs {p[4]:+.3f} ms')
