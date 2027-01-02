"""Verify the spectrum test by convolving in time and correlating directly."""
import itertools
from pathlib import Path
import runpy
import sys

import numpy as np

score = runpy.run_path(str(Path(__file__).with_name("score.py")))


def alternate(x, y, pairs, local):
    size = x.shape[1]
    ms, ps, direct = [], [], []
    for a, b in zip(x.transpose(2,0,1), y.transpose(2,0,1)):
        for i,j in pairs:
            # Time domain linear convolution. Transform the entire result.
            u = np.fft.fft(np.convolve(a[i], b[j]), 2*size)[1:size]
            v = np.fft.fft(np.convolve(a[j], b[i]), 2*size)[1:size]
            z = u.conj()*v
            num = np.abs(np.correlate(z,z,"full")[len(z):]).sum()
            den = np.correlate(abs(z),abs(z),"full")[len(z):].sum()
            if not den or not np.linalg.norm(u)*np.linalg.norm(v):
                return None
            ps.append(num/den)
            ms.append(np.sum(abs(u)*abs(v))/np.linalg.norm(u)/np.linalg.norm(v))
        for k in local:
            direct.append(abs(np.convolve(a[k], b[k,::-1])).max()
                          /np.linalg.norm(a[k])/np.linalg.norm(b[k]))
    return np.array([np.mean(np.multiply(ms,ps)), np.mean(ms), np.mean(ps), np.mean(direct)])


def ideal():
    rng = np.random.default_rng(603)
    def filtered(x, taps, delay, gain):
        y = np.zeros((len(x), 128, 1))
        for i, v in enumerate(x):
            z = np.convolve(v, taps)*gain[i]
            y[i, delay[i]:delay[i]+len(z), 0] = z
        return y

    true = rng.normal(size=(3,64))
    x = filtered(true, [1,.1,-.8,.2], [3,8,2], [1,-2,.25])
    y = filtered(true, [-1,0,.7], [10,0,21], [-.6,1,.5])
    # Unrelated repeated templates admit every matching.
    left = filtered(np.tile(true[0],(3,1)), [1], [1,2,3], [1,2,-1])
    right = filtered(np.tile(true[1],(3,1)), [1], [3,1,5], [1,4,-2])
    links = [(0,1), (1,2), (0,2)]
    for f in (score["features"], alternate):
        a = f(x, y, links, range(3))
        np.testing.assert_allclose(a[:3], 1, rtol=0, atol=1e-10)
        reverse = y.copy()
        reverse[1] = reverse[1,::-1]
        b = f(x, reverse, links, range(3))
        assert abs(b[1]-1)<1e-10 and b[2]<.99
        for order in itertools.permutations(range(3)):
            assert abs(f(left, right[list(order)], links, range(3))[0]-1) < 1e-10
    print("ideal images, reversal and all six false pairings checked")


if __name__ == "__main__":
    ideal()
    if sys.argv[1] != "-":
        root = Path(sys.argv[1])
        first = score["synthetic"](root)
        second = score["synthetic"](root, alternate)
        for mode in ["fixed", "drift"]:
            assert first[mode].keys() == second[mode].keys()
            for item, values in first[mode].items():
                np.testing.assert_allclose(values, second[mode][item], rtol=0, atol=1e-10)
            print(mode, len(first[mode]), "pairs agree on all four scenarios and scores")
    if sys.argv[2] != "-":
        records, invalid = score["field_rows"](Path(sys.argv[2]))
        expected = score["field"](records, invalid.copy())
        for case in expected:
            for role, kind in enumerate("ED"):
                for sensor, station in enumerate(["384", "705"]):
                    x, y = np.split(records[case,kind,station], 2)
                    for rev, source in enumerate([y, y[:,::-1]]):
                        for order, rows in enumerate(itertools.permutations(source)):
                            v = alternate(x, np.stack(rows), [(1,0),(2,0),(2,1)], [0,1,2])
                            np.testing.assert_allclose(v, expected[case][role,sensor,rev,order],
                                                       rtol=0, atol=1e-10)
        print(len(expected), "field comparisons agree on all six orders and both readings")
