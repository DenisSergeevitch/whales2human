"""Synthetic diagnostic for T-4992 at f060a6a. Place beside variable_test.py."""
from pathlib import Path
from multiprocessing import Pool
from unittest.mock import patch
import argparse
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
import variable_test as vt
import steer
import echo_free
from scipy.fft import rfft
import numpy as np

CUT = .71574856522715535
COUNT = 2000
START = 90000


def phase(x, tau, k):
    """Choose the origin of sampling on the already filtered signals.
    Fourier shift is applied before folding the positive-frequency bins.
    All filters are linear at this stage. Output samples are k+4*j, j=0..1023.
    """
    if not k:
        return vt.variable.search(x, tau)
    phase_factor = np.exp(2j*np.pi*np.arange(2113)*k/4224).astype('complex64')

    def shifted(a, **kwargs):
        assert kwargs['n'] == 4224 and a.shape[-1] == 4096
        return rfft(a, **kwargs)*phase_factor

    with patch.object(steer, 'rfft', shifted), patch.object(echo_free, 'rfft', shifted):
        return vt.variable.search(x, tau)


def build(task):
    x, tau, _ = vt.ff.data(*task)
    keep = x.copy()
    z = np.stack([phase(x, tau, k) for k in range(4)], axis=1)
    assert np.array_equal(x, keep) and z.shape == (20, 4, 172)
    return z


def verify():
    # Compare the phase multiplier to a direct time-domain shift in padded space.
    x, tau, _ = vt.ff.data('N', 'free', 0)
    for k in range(4):
        def shifted(a, **kwargs):
            padded = np.pad(a, [(0,0), (0,0), (0,128)])
            return rfft(np.roll(padded, -k, axis=-1), **kwargs)
        z = phase(x, tau, k)
        with patch.object(steer, 'rfft', shifted), patch.object(echo_free, 'rfft', shifted):
            ref = vt.variable.search(x, tau)
        np.testing.assert_allclose(z, ref, rtol=2.e-5, atol=5.e-5)


def run(pool, model, cache=None):
    verify()
    print("Panel arm group n calls0 calls1 calls2 calls3 both01 lost01 new01 all4 any4 mixed")
    for t in 'NV':
        for arm in ('free','double'):
            z = np.concatenate(pool.map(build, [(t,arm,i) for i in range(START,START+COUNT,10)], chunksize=1))
            if cache is not None:
                ref = np.load(cache/f'final_{t}_{arm}.npz',allow_pickle=False)['features'][:2*COUNT,226:]
                np.testing.assert_array_equal(z[:,0], ref)
            p = model.predict_proba(z.reshape(-1,172))[:,1].reshape(-1,4)
            pred = p > CUT
            for name, a in [('weak',pred[1::4]),('strong',pred[3::4]),('background',pred[::2])]:
                both = int((a[:,0]&a[:,1]).sum())
                lost = int((a[:,0]&~a[:,1]).sum())
                new = int((~a[:,0]&a[:,1]).sum())
                all4, any4 = int(a.all(1).sum()), int(a.any(1).sum())
                assert both+lost == a[:,0].sum() and both+new == a[:,1].sum()
                assert any4-all4 >= lost+new
                print(t, arm, name, len(a), *a.sum(0), both, lost, new, all4, any4, any4-all4, flush=True)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError("Enable assertions")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--jobs', type=int, default=4)
    parser.add_argument('--cache', type=Path, help='Optional original synthetic feature cache')
    args = parser.parse_args()
    with Pool(args.jobs) as pool:
        def get(t, a, i, n):
            if args.cache is None:
                return vt.compute(pool,t,a,i,n)
            data = np.load(args.cache/f'var_{t}_{a}_{i}.npz',allow_pickle=False)
            return data['features'], data['flags']
        fits, thresholds = vt.train(get)
        np.testing.assert_allclose(thresholds[1], CUT, rtol=0, atol=1e-12)
        run(pool, fits[1], args.cache)
