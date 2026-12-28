"""Likeness of a click with the 20 ms after it, 3 to 25 kHz, from short cuts of the sound.

turn(x, places, rate) -> place of the peak of each filtered click, and the likeness as a complex number at every second sample.
At delay 0 it is 1. A copy of the click d ms later makes a peak at d: its height is the height of the copy over that of the click, its angle tells which way up it is (0 as the click, 180 upside down).
"""
import numpy as np
from scipy.fft import fft, ifft, irfft, rfft
from scipy.signal import butter, sosfreqz

PRE, POST, LAST, NF = .25e-3, .6e-3, 20e-3, 8192      # s of the click before and after its peak, s that are searched, length of the transform
_H = {}


def band(rate):
    if rate not in _H:
        f = np.fft.rfftfreq(NF, 1 / rate); _H[rate] = (np.abs(sosfreqz(butter(4, [3000, 25000], btype="band", fs=rate, output="sos"), 2 * np.pi * f / rate)[1]) ** 2).astype("f4")
    return _H[rate]


def turn(x, p, rate, few=400):
    a0 = int(PRE * rate); m = a0 + int(POST * rate); n = int(LAST * rate); pad = 700; H = band(rate); Q, O = [], []
    for i in range(0, len(p), few):
        g = p[i:i + few]; S = irfft(rfft(x[g[:, None] + np.arange(-pad, NF - pad)], axis=1) * H, NF, axis=1)
        q = pad - 20 + np.argmax(np.abs(S[:, pad - 20:pad + 21]), 1); Y = S[np.arange(len(g))[:, None], q[:, None] + np.arange(-a0, m - a0 + n)]; T = Y[:, :m]
        C = np.conj(fft(T, NF, axis=1)) * fft(Y, NF, axis=1); C[:, NF // 2:] = 0; C[:, 1:NF // 2] *= 2
        O.append((ifft(C, NF, axis=1)[:, :n:2] / (T.astype("f8") ** 2).sum(1, keepdims=True)).astype("c8")); Q.append(g - pad + q)
    return np.concatenate(Q), np.concatenate(O)
