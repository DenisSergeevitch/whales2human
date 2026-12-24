"""Exploratory paired-delay check for the seven positions on one date."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
import runpy

import numpy as np


STUDY = 'b1978dd1fb93065d4194762ba378e301a8435ae24cb01dc3843f85692199a378'
EPS = 1e-12


def shapes(audio, centers, offset):
    """Average two separately normalized log power spectra per position."""
    out = []
    for x, peaks in zip(audio, centers):
        ticks = peaks[..., None] + offset + np.arange(240)
        assert ticks.min() >= 0 and ticks.max() < len(x)
        z = np.fft.rfft(x[ticks] * np.hanning(240), n=256)[..., 9:69]
        power = abs(z)**2
        assert np.all(power > 0)
        v = np.log(power)
        v -= v.mean(axis=-1, keepdims=True)
        out.append(v / np.linalg.norm(v, axis=-1, keepdims=True))
    assert len(out) == 2 and np.isfinite(out).all()
    return np.mean(out, axis=0)


def ranks(values):
    # Rank 1 is best. Count ties against the candidate.
    return len(values) - np.searchsorted(np.sort(values), values - EPS)


def test(audio, early, delays, e, orders, offset=180):
    # l[i,j] is measured at early position i using paired delay j.
    i = np.arange(7)
    l = shapes(audio, early[:, :, None] + delays[:, None, :], offset)
    fixed = e @ l[i, i].T
    scores = fixed[i, orders].mean(axis=1)
    centered = ((e - e.mean(axis=0))[:, None, :] * l).sum(axis=2)
    gains = centered[i, orders].mean(axis=1)
    assert abs(gains[0] - scores[0] + scores.mean()) < EPS
    # Directly score every recut to check the centered formula.
    matrices = np.einsum('af,bjf->abj', e, l)[:, i, orders].transpose(1, 0, 2)
    direct = matrices.trace(axis1=1, axis2=2)/7 - matrices.mean(axis=(1, 2))
    assert np.max(abs(gains - direct)) < EPS
    return (int(ranks(scores)[0]), int(ranks(gains)[0]),
            float(gains[0]), float(gains[0] - gains.mean()))


def substitutes(audio, early, peak):
    # At 60 kHz a millisecond is 60 samples. All searches begin at
    # sample 420 or later. Every reassigned four-ms cut ends by 2940.
    seen = set()
    for radius, linked in [(120, False), (750, False), (750, True)]:
        reach = radius + (120 if linked else 0)
        for k in range(420 + reach, 2520 - reach + 1):
            delta = np.empty_like(early)
            for tag in [1, 0]:
                r = radius if tag else 120
                for j, t in enumerate(early[tag]):
                    aim = t + (delta[1, j] if linked and not tag else k)
                    delta[tag, j] = peak(audio[tag], aim-r, aim+r)[0] - t
            assert delta.min() >= 420 and delta.max() + 420 <= 2940
            key = tuple(delta.ravel())
            if key not in seen:
                seen.add(key)
                yield delta


def main():
    parser = ArgumentParser()
    parser.add_argument('data', type=Path)
    parser.add_argument('--decoder', type=Path, required=True)
    opt = parser.parse_args()
    path = Path(__file__).with_name('seven_repetition.py')
    if not __debug__ or path.is_symlink() or sha256(path.read_bytes()).hexdigest() != STUDY:
        raise ValueError('Check study revision and enable assertions')
    study = runpy.run_path(str(path))
    audio, times = study['access'](opt.data, opt.decoder)
    audio, early = audio[:2], times[:2]
    delays = times[2:] - early
    orders = study['SORTS']
    assert orders.shape == (5040, 7) and np.array_equal(orders[0], np.arange(7))
    assert delays.min() > 2940
    e = shapes(audio, early, 180)
    fixed = e @ shapes(audio, times[2:], 180).T
    best = orders[fixed[np.arange(7), orders].mean(axis=1).argmax()]
    print("best order", best + 1, "mutual", study["metrics"](fixed)[3])
    print('L start ms, order rank, delay rank, gain, excess')
    for ms in (1, 2, 3, 4, 5):
        a, b, g, h = test(audio, early, delays, e, orders, 60*ms)
        print(ms, a, b, round(g, 8), round(h, 8))
    # For each possible order, allow the same choice among common offsets.
    i = np.arange(7)
    for starts in [(-21, -1, 3, 24), range(-21, 25)]:
        best = np.full(len(orders), len(orders))
        for ms in starts:
            m = shapes(audio, early, 60*ms) @ shapes(audio, times[2:], 60*ms).T
            best = np.minimum(best, ranks(m[i, orders].mean(axis=1)))
        print('starts, best order rank, as favorable',
              len(starts), best[0], np.sum(best <= best[0]))
    rows = [test(audio, early, d, e, orders)
            for d in substitutes(audio, early, study['center'])]
    order, timing, _, excess = np.array(rows).T
    print('distinct earlier peak sets, order rank <=2', len(rows), np.sum(order <= 2))
    print('delay rank <=50, best delay rank, max excess',
          np.sum(timing <= 50), int(timing.min()), round(float(excess.max()), 8))


if __name__ == '__main__':
    main()
