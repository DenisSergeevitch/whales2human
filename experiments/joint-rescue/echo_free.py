"""Look for three or four pulses on a fixed grid without selecting anchor peaks."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import run  # fix worker threads before NumPy
import numpy as np
from scipy.fft import rfft, ifft
from scipy.ndimage import maximum_filter1d


FFT = 4224
STEP = 4
W = (np.arange(FFT//2 + 1) * 2*np.pi / FFT).astype('f')
K = np.where((W >= .40) & (W <= 2.40))[0]
CENTERS = np.arange(2500, 4501, 500)
BANK = np.exp(-.5 * ((W[K] - 2*np.pi*CENTERS[:, None]/16000) * 3.65)**2).astype('f')


def _beams(x, tau):
    """Same directional projections as beam.layout, five new matched envelopes."""
    f = rfft(x, n=FFT, axis=2, workers=1)[:, :, K]
    phase = np.exp(1j * tau[:, :, None].astype('f') * W[K])
    direct = (f * phase).sum(axis=1)/2.
    reverse = (f * phase.conj()).sum(axis=1)/2.
    cross = (phase**2).mean(axis=1)
    null = (direct - cross*reverse) / np.sqrt(np.maximum(1. - abs(cross)**2, .16))

    def matched(a):
        buf = np.zeros((len(a), len(CENTERS), FFT//STEP), np.complex64)
        # Folding before inversion gives every fourth sample scaled by four.
        # The block normalization below removes this common factor.
        for start in range(0, FFT//2 + 1, FFT//STEP):
            idx = (K >= start) & (K < start + FFT//STEP)
            if idx.any():
                buf[:, :, K[idx]-start] += a[:, None, idx] * BANK[None, :, idx]
        z = abs(ifft(buf, axis=2, workers=1)[:, :, :4096//STEP])
        block_power = (z**2).reshape(len(a), len(CENTERS), 64, -1).mean(3)
        rms = np.sqrt(np.median(block_power, axis=2))
        return z / np.maximum(rms[:, :, None], 1e-8)

    return matched(direct), matched(reverse), matched(null)


def _paths(a, lo, hi):
    """Best summed scores for three then four marks, without and with one optional skip."""
    def prev(z, left, right):
        # At time t take the best predecessor t-right through t-left.
        b = maximum_filter1d(z, size=right-left+1, origin=(right-left)//2, axis=2,
                             mode='constant', cval=-1.e4)
        buf = np.full_like(z, -1.e4)
        buf[:, :, left:] = b[:, :, :-left]
        return buf

    single = a
    skipped = np.full_like(a, -1.e4)
    out = []
    for i in range(3):
        skipped = a + np.maximum(prev(single, 2*lo, 2*hi), prev(skipped, lo, hi))
        single = a + prev(single, lo, hi)
        if i >= 1:
            out.extend([single.max((1, 2)), np.maximum(single, skipped).max((1, 2))])
    return np.column_stack(out)


def extra(x, tau):
    """Return 24 finite scores per window. Inputs are waveforms and commanded delays."""
    if x.shape[1:] != (4, 4096) or tau.shape != (len(x), 4):
        raise ValueError('Expected four channels and four commanded delays.')
    if len(x) == 0:
        return np.empty((0, 24), dtype='f')
    direct, reverse, null = _beams(x, tau)
    out = []
    for a in (direct - .65*reverse, null - .35*reverse, reverse - .65*direct):
        # Keep centers at samples 128,132,...,3772. Within each 16-sample bin,
        # retain the largest clipped contrast. Paths stay in a single frequency band.
        z = np.clip(a[:, :, 32:944], 0., 4.5).reshape(len(x), len(CENTERS), -1, 4).max(3)
        out.extend([_paths(z, 30, 34), _paths(z, 23, 51)])
    return np.column_stack(out)
