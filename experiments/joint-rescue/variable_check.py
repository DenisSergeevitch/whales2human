"""T-4992. Reconstruct the two exclusion searches from already tested waves and paths."""
from pathlib import Path
import sys
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import run  # fix worker thread counts before NumPy
import numpy as np
from echo_free import _paths
from freefield import draw
from steer import _waves
import trim
import variable


def local_max(row, radius):
    # Explicit neighborhoods. At either edge use only samples inside the window.
    ext = np.pad(row, radius, constant_values=-np.inf)
    windows = np.lib.stride_tricks.sliding_window_view(ext, 2*radius+1)
    return np.where(row >= windows.max(axis=1), row, 0.)


def summarize(scores, centers):
    # Remove by bounded slices, avoiding wrap at either edge.
    p = np.clip(scores, 0., None)
    for k in centers:
        p[:, max(0, k-6):min(1024, k+7)] = 0.
    strongest = np.array([sorted(local_max(band, 20))[-4:] for band in p])
    result = list(strongest.max(axis=0)) + [max(sum(row)/4 for row in strongest)]
    bins = np.stack([p[:, i:i+4].max(axis=1) for i in range(32, 944, 4)], axis=1)
    for limits in [(30, 34), (23, 51)]:
        result.extend(_paths(bins[None], *limits)[0])
    return result


def reference(z):
    # One window. Normalize by the median power over 64 blocks per frequency.
    z = z.astype(np.complex128)
    energy = np.linalg.norm(z, axis=1)**2
    blocks = np.array([m.mean(axis=1) for m in np.split(energy, 64, axis=1)])
    scale = np.maximum(1e-6, np.sqrt(np.median(blocks, axis=0)/4))
    z = z / scale[:, None, None]
    amp = np.linalg.norm(z, axis=1)
    forward = abs(z.mean(axis=1))*2
    residual = np.linalg.norm(z-z.mean(axis=1, keepdims=True), axis=1)
    contrast = forward - .45*residual
    height = amp.max(axis=0)
    # The five strongest trim peaks must be distinct from the rest on this sample.
    candidates = sorted(enumerate(local_max(height, 32)), key=lambda a: -a[1])
    assert candidates[4][1] > candidates[5][1]
    fixed = [i for i, _ in candidates[:5]]
    first = []
    for score in [amp, forward, contrast]:
        first.extend(summarize(score, fixed))
    peaks = local_max(height, 20)
    second = sorted(peaks)[-12:]
    for cutoff in [4.8, 6., float('inf')]:
        centers = [i for i, v in enumerate(peaks) if v > cutoff]
        for score in [amp, contrast]:
            second.extend(summarize(score, centers))
    return np.r_[first, second]


def trial(x, tau):
    a = trim.extra(x, tau)
    b = variable.extra(x, tau)
    assert a.shape == (len(x), 39) and b.shape == (len(x), 90)
    result = np.column_stack((a, b))
    assert np.isfinite(result).all()
    return result


def windows():
    count = 0
    for tag in 'NV':
        for arm in ['free', 'linked', 'side', 'same', 'double', 'silent']:
            x, d, _ = zip(*(draw(tag, i, arm) for i in [0, 1, 1000, 1001]))
            x = np.concatenate(x)
            d = np.repeat(d, 2, axis=0)
            batch = trial(x, d)
            ref = np.stack([reference(z) for z in _waves(x, d)])
            np.testing.assert_allclose(batch, ref, rtol=0, atol=4e-5)
            for i, row in enumerate(batch):
                np.testing.assert_array_equal(row, trial(x[i:i+1], d[i:i+1])[0])
            count += len(x)
    print(count, 'windows matched all 129 features and individual calls')


def injected(module, events, dtype=np.complex128):
    # Coherent samples give exactly the specified envelope. The floor is two.
    z = np.ones((1, 4, 4, 1024), dtype=dtype)
    for position, height in events:
        z[:, :, :, position] = height/2
    with patch.object(module, '_waves', return_value=z):
        return module.extra(np.empty((1, 4, 4096)), np.zeros((1, 4)))[0]


def edges():
    for k, sign in [(0, 1), (1023, -1)]:
        for index, threshold in enumerate([4.8, 6.]):
            for h in [np.nextafter(threshold, 0.), threshold, np.nextafter(threshold, np.inf)]:
                for gap in (6, 7):
                    y = injected(variable, [(k, h), (k+sign*gap, 3.)])
                    # The fourth statistic in each 26-column block is its highest amplitude.
                    expected = h if h <= threshold else (2. if gap == 6 else 3.)
                    assert y[12+26*index+3] == expected
                    assert y[12+26*2+3] == h
        for gap in (20, 21):
            y = injected(variable, [(k, 9.), (k+sign*gap, 7.)])
            assert y[15] == (7. if gap == 20 else 2.)
        fixed = [(k, 12.), (170, 11.), (340, 10.), (510, 9.), (680, 8.)]
        for gap in (6, 7):
            y = injected(trim, fixed+[(k+sign*gap, 3.)])
            assert y[3] == (2. if gap == 6 else 3.)
        for gap in (32, 33):
            y = injected(trim, fixed[:-1]+[(k+sign*gap, 7.), (680, 4.)])
            assert y[3] == (7. if gap == 32 else 4.)
    # A plateau masks both shoulders. The thirteenth peak also triggers removal.
    assert injected(variable, [(494, 3.), (500, 7.), (501, 7.), (507, 3.)])[15] == 2.
    assert injected(variable, [(60*i, 20.-i) for i in range(13)])[15] == 2.
    for index, value in enumerate([4.8, 6.]):
        cutoff = np.float32(value)
        for h in [np.nextafter(cutoff, np.float32(0.)), cutoff, np.nextafter(cutoff, np.float32(9.))]:
            y = injected(variable, [(500, h)], np.complex64)
            assert y[12+26*index+3] == (h if h <= cutoff else 2.)
    # First three-bin path sum in the unmasked block. The floor contributes two per bin.
    for k in [31, 32, 943, 944]:
        y = injected(variable, [(k, 8.)])
        assert y[12+26*2+5] == (12. if k in (32, 943) else 6.)
    assert not trial(np.zeros((1, 4, 4096)), np.zeros((1, 4))).any()
    print('Strict cutoffs, radii, ties, grid limits, both edges and silence passed')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Assertions must be enabled')
    edges()
    windows()
