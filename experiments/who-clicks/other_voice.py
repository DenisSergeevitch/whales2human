"""other_voice.py CLICKS_DIR META.yaml OUT.csv PROCESSES FILES.txt

The table of voices.py with the spacing of the pulses measured another way. Trains, directions and all other columns stay the same.
voices.py looks for ripples in the logarithm of a click's spectrum. Here a click is laid over a later copy of itself, and we ask at which delay the
two match best on average over the train: averaged autocorrelation, Antunes et al. 2010, https://doi.org/10.1121/1.3327509"""
import sys
from functools import partial
from multiprocessing import Pool
from pathlib import Path

import numpy as np
from scipy.fft import ifft, rfft
from scipy.ndimage import gaussian_filter1d, median_filter

sys.path.insert(0, str(Path(__file__).parent))
import voices                                                            # noqa: E402

F = np.fft.rfftfreq(4096, 1e-5)
PASS = 1 / (1 + (2000 / np.maximum(F, 1)) ** 8) / (1 + (F / 9000) ** 8)  # power that a Butterworth filter of order 4 passes, 2 to 9 kHz
LAG = np.arange(250, 1151) / 100                                         # ms, one sample is .01 ms


def spacing(cuts):
    """Spacing of the pulses in ms and its quality, the squared height of the best peak over the next best"""
    if len(cuts) < 8:
        return np.nan, 0.0
    p = abs(rfft(np.asarray(cuts, np.float32) * voices.TAPER, 4096, axis=1)) ** 2 * PASS
    a = abs((ifft(p, 4096, axis=1)[:, 250:1151] / p.mean(1, keepdims=True)).mean(0))      # size of the mean autocorrelation of the clicks
    usual = median_filter(a, 401)                                        # over 4 ms
    a = gaussian_filter1d(a - usual, 4)
    k = np.flatnonzero((a[1:-1] >= a[:-2]) & (a[1:-1] > a[2:])) + 1
    k = k[(LAG[k] >= voices.LOW) & (LAG[k] <= voices.HIGH)]
    if not len(k) or a[k].max() <= 0:
        return np.nan, 0.0
    i = k[a[k].argmax()]
    near = abs(LAG - LAG[i]) < .305
    w = np.maximum(a, 0) ** 2 * near
    return float((LAG * w).sum() / w.sum()), float((a[i] / max(a[k[~near[k]]].max(initial=0), 1.5 * usual[i])) ** 2)


voices.spacing = spacing                                                 # up here, because every process of the pool reads this file anew

if __name__ == "__main__":
    clicks, meta, out, jobs, files = sys.argv[1:]
    with Pool(int(jobs)) as pool, open(out, "w") as f:
        print(*voices.HEAD, sep=",", file=f)
        for r in pool.imap(partial(voices.rows, clicks=clicks, meta=meta), Path(files).read_text().split()):
            for q in r:
                print(*(v if isinstance(v, (str, int)) else f"{v:.10g}" if k == "time" else f"{v:.3f}" for k, v in zip(voices.HEAD, q)), sep=",", file=f)
