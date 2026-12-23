"""Mains-hum comb on whole files, read at the FLAC header rate. Prints the best comb fundamental in 40-100 Hz
(the centre of the plateau of equal scores; spectral resolution 0.125 Hz, so +-0.06 Hz)
(covers 50 and 60 Hz and their x4/3 images 66.7 and 80 Hz) and the comb score at fixed candidates.
If the header clock is right, a 60 Hz-family line sits near 60 Hz; if the samples really ran at 3/4 of
the header rate (the catalogue's 4/3 durations), the same line would read 80 Hz. Mains hum measures
speed relative to whatever stage added it (field, playback or transfer equipment), so a line near
60 Hz shows that the file clock agrees with that hum, not that the tape ran at field speed.
usage: humcheck.py file.flac ..."""
import sys, numpy as np, soundfile as sf
from scipy.signal import welch
from scipy.ndimage import median_filter
def comb(f, p, f0, H=6):
    v = []
    for h in range(1, H + 1):
        if h * f0 > 600: break
        i = np.argmin(np.abs(f - h * f0)); v.append(p[max(0, i - 1):i + 2].max())
    return float(np.mean(v))
for path in sys.argv[1:]:
    x, fs = sf.read(path, dtype='float64', always_2d=True); x = x[:, 0]
    nper = int(fs * 8)  # 0.125 Hz resolution
    nper = min(nper, len(x))
    f, P = welch(x, fs=fs, nperseg=nper, noverlap=nper // 2)
    m = f <= 700; f, P = f[m], P[m]
    L = 10 * np.log10(P + 1e-30)
    W = L - median_filter(L, size=int(6 / (f[1] - f[0])) | 1)   # whitened, dB above local median
    grid = np.arange(40, 100.0001, 0.01)
    sc = np.array([comb(f, W, g) for g in grid])
    def centre(i):   # centre of the run of equal scores around grid point i (the +-1 bin max makes plateaus)
        lo = hi = i
        while lo > 0 and sc[lo - 1] == sc[i]: lo -= 1
        while hi + 1 < len(sc) and sc[hi + 1] == sc[i]: hi += 1
        return 0.5 * (grid[lo] + grid[hi])
    b = centre(int(np.argmax(sc)))
    fixed = {c: round(comb(f, W, c), 1) for c in (50.0, 60.0, 66.667, 80.0)}
    # top 3 local maxima
    order = np.argsort(sc)[::-1]; tops = []
    for i in order:
        c = centre(int(i))
        if all(abs(c - t) > 1.0 for t, _ in tops): tops.append((round(float(c), 2), round(float(sc[i]), 1)))
        if len(tops) == 3: break
    print(f"{path.split('/')[-1]} fs={fs} dur={len(x)/fs:.3f}s res={f[1]-f[0]:.3f}Hz best={b:.2f}Hz top3={tops} fixed={fixed}")
