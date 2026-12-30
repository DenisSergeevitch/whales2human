"""Estimate one nuisance direction from the observed array and project it away."""
import numpy as np
from scipy.fft import rfft, ifft
from scipy.ndimage import maximum_filter1d

_FFT = 4224
_SIZE = _FFT//4
_OMEGA = np.arange(_FFT//2+1, dtype='f') * (2*np.pi/_FFT)
_FREQ = np.array([1.00, 1.25, 1.50, 1.75], dtype='f')
_BANK = np.exp(-.5*((_OMEGA[None, :] - _FREQ[:, None])*3.6)**2).astype('f')
_BANK[:, [0, -1]] = 0


def _waves(x, tau):
    # Positive-frequency Gaussian filters. Sum aliases for every fourth sample.
    f = rfft(x.astype('f', copy=False), n=_FFT, axis=-1, workers=1)
    f *= np.exp(1j*tau[:, :, None].astype('f')*_OMEGA)
    a = f[:, None, :, :_SIZE]*_BANK[None, :, None, :_SIZE]
    a += f[:, None, :, _SIZE:-1]*_BANK[None, :, None, _SIZE:-1]
    return ifft(a, axis=3, workers=1)[:, :, :, :1024]


def _norm(x):
    return np.sqrt(np.maximum(np.sum(abs(x)**2, axis=-1, keepdims=True), 1.e-12))


def _nuisance(z, e):
    """Estimate relative phase slopes and a common four-channel vector."""
    peak = e.max(1)
    peak = peak * (peak == maximum_filter1d(peak, 89, axis=1))
    loc = np.sort(np.argsort(-peak, axis=1)[:, :4], axis=1)
    b = np.arange(len(z))[:, None]
    k = e[b, :, loc].argmax(2)
    a = z[b, k, :, loc]
    a = a/_norm(a)
    # Adjacent complex products cancel common pulse phase after centering.
    p = a[:, 1:]*a[:, :-1].conj()
    p = p*p.sum(2, keepdims=True).conj()
    gap = np.maximum(90., np.diff(loc, axis=1)).astype('f')
    slope = (np.angle(p).clip(-1.35, 1.35)/gap[:, :, None])
    w = abs(p)
    slope = .8*(w*slope).sum(1)/np.maximum(.05, w.sum(1))
    slope = slope.clip(-.005, .005)
    a *= np.exp(-1j*loc.astype('f')[:, :, None]*slope[:, None, :])
    # Three iterations on the empirical spatial covariance.
    r = a[np.arange(len(z)), peak[b, loc].argmax(1)]
    for _ in range(3):
        h = (a.conj()*r[:, None, :]).sum(2)
        r = (a*h[:, :, None]).sum(1)
        r = r/_norm(r)
    return r, slope


def _peaks(v):
    good = v*(v == maximum_filter1d(v, 89, axis=2))
    t = np.sort(np.partition(good, -5, axis=2)[:, :, -5:], axis=2)
    return [t[:, :, j].max(1) for j in (0, 1, 2)] + [
        t[:, :, 1:].mean(2).max(1), t[:, :, 1:4].mean(2).max(1)]


def extra(x, tau):
    """Return 19 features. Inputs are waveforms and commanded delays only."""
    if x.shape[1:] != (4, 4096) or tau.shape != (len(x), 4):
        raise ValueError('Expected four channels and four commanded delays.')
    z = _waves(x, tau)
    e = (abs(z)**2).sum(2)
    r, slope = _nuisance(z, e)
    z *= np.exp(-1j*slope[:, :, None]*np.arange(1024, dtype='f'))[:, None, :, :]
    direct = z.sum(2)*.5
    rival = np.einsum('bfct,bc->bft', z, r.conj())
    cross = .5*r.sum(1)
    span = np.maximum(1.-abs(cross)**2, .15)
    null = (direct-cross[:, None, None]*rival)/np.sqrt(span[:, None, None])
    rms = .5*np.sqrt(np.median(e.reshape(len(x), 4, 64, 16).mean(3), axis=2))
    scale = np.maximum(rms[:, :, None], 1.e-6)
    other = np.sqrt(np.maximum(0., e-abs(direct)**2))
    rest = np.sqrt(np.maximum(0., e-abs(rival)**2-abs(null)**2))
    features = [abs(cross), np.linalg.norm(slope, axis=1),
                (abs(direct)/scale).max((1, 2)), (abs(rival)/scale).max((1, 2))]
    for score in [abs(direct)-.45*other, abs(null)-.45*rest, abs(null)-.45*abs(rival)]:
        features.extend(_peaks(np.maximum(score/scale, 0.)))
    return np.column_stack(features)
