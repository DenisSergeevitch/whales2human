"""Bound simultaneous changes in relative channel lag and gain."""
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import recordings
import score


STEP = .125
BETWEEN = STEP/2 * (np.pi*score.FREQ.max()*1e-6/2 + np.log(10)/80)
GRID = np.array([(lag, gain) for lag in np.arange(-2, 2+STEP, STEP)
                 for gain in np.arange(-1, 1+STEP, STEP)])
Z = GRID[:, 1, None]*np.log(10)/20 + 2j*np.pi*score.FREQ*GRID[:, 0, None]*1e-6
FACTOR = np.exp(Z[..., None]*np.array([-.25, .25]))


def levels(x, y):
    return score.distance(score.normalized(x*FACTOR), score.normalized(y/FACTOR))


def bounds(uv):
    low, high, nominal = [], [], []
    for order in score.CHOICES:
        values = [levels(uv[i], uv[j]) for i, j in order]
        low.append(max(x.min() for x in values))
        high.append(max(x.max() for x in values))
        nominal.append(max(x[len(x)//2] for x in values))
    return np.array(low), np.array(high), np.array(nominal)


def constructed():
    # The same two transfer curves, with opposite 2 microsecond shifts.
    theta = 2*np.pi*score.FREQ*2e-6
    ripple = .045*np.sin(np.arange(len(theta))*np.pi/2)
    def pulse(arg):
        return np.stack((np.ones_like(theta), np.exp(1j*arg)), axis=-1)
    first, second = pulse(np.zeros_like(theta)), pulse(theta+ripple)
    fixed = np.stack((first, second, first, second))
    shifted = np.stack((first, second, pulse(theta), pulse(ripple)))
    _, _, before = bounds(fixed)
    low, _, nominal = bounds(shifted)
    assert before[0] < score.EPS < before[1]
    assert nominal[0] > nominal[1] and low[0] < score.EPS < low[1]-BETWEEN
    print('synthetic fixed, shifted, shift allowed',
          *(f'{x:.7f}' for x in np.r_[before, nominal, low]))


def results(keep, limits, values):
    print('grid points', len(GRID), 'between-grid bound', f'{BETWEEN:.9f}')
    eps, tol = score.EPS, 1e-7
    # In order of the annotation key followed by its reverse.
    cases = []
    for entry, (low, high, nominal) in zip(keep, values):
        cut = limits[entry.group]
        if cut is not None:
            cols = [entry.answers[0], 1-entry.answers[0]]
            cases.append((low[cols]-cut, high[cols]-cut, nominal[cols]-cut))
    if not cases:
        print('no calibrated examples')
        return
    low, high, nominal = np.array(cases).transpose(1, 0, 2)
    assert np.all(low <= nominal + tol) and np.all(high >= nominal - tol)
    print('calibrated', len(cases))
    def counts(a, b):
        return (a & b[:, ::-1]).sum(axis=0)
    # A cheap grid point proves existence. Exclusion needs a lower bound.
    ok = low+tol < -eps
    excluded = low-BETWEEN-tol > eps
    uncertain = ~(ok | excluded)
    print('best grid decisions listed reversed both neither edge',
          *counts(low < -eps, low > eps), (low.max(axis=1) < -eps).sum(),
          (low.min(axis=1) > eps).sum(), (abs(low).min(axis=1) <= eps).sum())
    print('assignments admitted excluded unresolved', ok.sum(), excluded.sum(), uncertain.sum())
    print('unique listed/reversed lower', *counts(ok, excluded),
          'upper', *counts(~excluded, ~ok))
    print('both admitted', ok.all(axis=1).sum(), 'both excluded', excluded.all(axis=1).sum())
    print('unique even under every correction, lower',
          *counts(high+BETWEEN+tol < -eps, excluded),
          'upper', *counts(high-tol < -eps, ~ok))
    print('unique for some separately chosen corrections, lower',
          *counts(ok, high-tol > eps),
          'upper', *counts(~excluded, high+BETWEEN+tol > eps))


def main():
    constructed()
    if len(sys.argv) == 1:
        return
    keep, refs, allowed = recordings.assemble(recordings.arguments())
    limits = score.thresholds(refs, allowed)
    values = []
    for entry in keep:
        raw = np.array([score.spectrum(cut) for cut in entry.cuts])
        v = bounds(raw)
        assert np.allclose(v[2], score.scores(raw)['stereo'], atol=1e-9, rtol=0)
        values.append(v)
    results(keep, limits, values)


if __name__ == '__main__':
    main()
