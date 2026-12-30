"""Second lag calculation from sample values, without the cross spectrum or CubicSpline."""
from pathlib import Path
import sys

import numpy as np
from scipy.signal import butter, filtfilt
from scipy.interpolate import make_interp_spline
import soundfile as sf

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lags
import panel

# Real periodic cardinal kernel for even length 192, with a cosine Nyquist term.
T = np.arange(-144, 145)/16
t = T[:, None] - np.arange(-95, 96)
K = np.sinc(t)*np.cos(np.pi*t/192)/np.sinc(t/192)
K[t == 0] = 1


def direct(x):
    assert x.shape == (3, 6400)
    strength = [sum((x[1, k]-x[1, k-1])**2 for k in range(a-4, a+4))
                for a in range(3168, 3233)]
    offset = strength.index(max(strength))-32
    out = []
    for start, size in ((3176, 96), (3152, 96), (3168+offset, 64)):
        if abs(x[:, start:start+size]).max() >= 1-2**-23:
            return None, offset
        b, a = butter(4, [.3125 if size == 96 else .4, .9], btype="band")
        w = .5 - .5*np.cos((np.arange(size)*2*np.pi)/(size-1))
        y = filtfilt(b, a, x)[:, start:start+size] * w
        if (y*y).sum(1).min() == 0:
            return None, offset
        y /= np.sqrt((y*y).sum(1))[:, None]
        views = []
        for i, j in [(0, 1), (0, 2), (1, 2)]:
            profile = np.convolve(y[i], y[j, ::-1])
            if size == 96:
                scores = K @ profile
            else:
                scores = make_interp_spline(np.arange(-63, 64), profile)(T)
            views.append(scores)
        out.append(views)
    return np.array(out), offset


def audit(root, heading, audio):
    rows, _ = panel.prepare(root, heading, audio)
    checked = modes = high = valid = 0
    max_error = 0.
    for case in rows.values():
        for site in case["sites"]:
            name = "AMAR{device}.{stamp}.flac".format(**site)
            for mark in site["ticks"]:
                for dt in (-1600, 0, 1600):
                    t0 = mark + dt
                    z = lags.cut(audio, site, t0)
                    v = lags.peaks(z)
                    corr, shift = lags.correlations(z)
                    raw, rate = sf.read(Path(audio)/name, start=t0-3200, stop=t0+3200)
                    other, off = direct(raw.T[1:])
                    assert rate == 16000 and off == shift == v["shift"]
                    z[:, 0] = np.nan
                    assert lags.peaks(z) == v
                    if corr is None:
                        assert other is None
                        continue
                    max_error = max(max_error, float(abs(other-corr).max()))
                    assert np.array_equal(other.argmax(2)-144, v["best"])
                    assert (other.max(2).min() >= .4) == (v["reason"] == "")
                    for row, expected in zip(other, v["all"], strict=True):
                        for scores, positions in zip(row, expected, strict=True):
                            seen = [k-144 for k, r in enumerate(scores) if r >= .4
                                    and r == max(scores[max(0,k-1):k+2])]
                            assert seen == positions
                            checked += 1
                            modes += len(seen)
                            if not dt:
                                valid += 1
                                high += len(seen)
    assert max_error < 1e-8
    print(checked, "curves. All maximizing lags and", modes, "local maxima agree.")
    print(valid, "unshifted curves,", high, "qualifying local maxima.")
    print("All grid values agree within 1e-8. Replacing channel 1 by NaNs changed no reading.")


if __name__ == "__main__":
    audit(*sys.argv[1:])
