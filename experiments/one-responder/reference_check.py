"""Direct sums and sorted controls for the additional sensitivity."""
import argparse
from pathlib import Path
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).parent.resolve()))

import numpy as np
from check import raw_pairs, independent_score, ranks_by_sort


def raw(clicks, primary, refs, grouped=True):
    errors = []
    seed = 8
    for d, side, x, y, keep_x, keep_y, center, a, b in raw_pairs(clicks, primary, seed, grouped):
        trials = [(x, y, refs["planted"][d, seed, side])]
        if side == 0:
            trials.append((a, b, refs["moved"][d, seed]))
        for side0, side1, correct in trials:
            for index, delta in [(0, 120), (1, -120), (214, 1190), (215, -1190)]:
                shift = center + delta
                one = independent_score(side0, side1, keep_x, keep_y, shift)
                two = independent_score(side1, side0, keep_y, keep_x, -shift)
                errors.extend(np.abs(correct[:, index] - [one, two]))
    print(len(errors), "raw reference scores, max absolute error", f"{max(errors):.3g}")
    assert np.isfinite(errors).all() and max(errors) < 1e-7


def audit(primary, values, controls, original):
    bins = primary["groups"]
    ids = [np.flatnonzero(bins == g)[0] for g in range(8) if np.sum(bins == g) == 1]
    four = primary['new'][bins[ids]]
    n_checked = 0

    def test(name, x, reference, k=None):
        nonlocal n_checked
        ranks = ranks_by_sort(x, reference, four)
        expect = values[name] if k is None else values[name][k]
        assert np.array_equal(ranks, expect), (name, k)
        n_checked += ranks.size

    ref_f = primary['reference'][ids].copy()
    ref_f[:, 1, :] = ref_f[:, 1, :].reshape(7, 108, 2)[:, :, ::-1].reshape(7, 216)
    ref_f = np.repeat(ref_f[:, None], 40, axis=1)
    moved, planted = controls['moved'], controls['planted']
    for label, series in [('F', ref_f), ('C', moved), ('P', planted)]:
        raw = primary['one']
        with np.errstate(divide='ignore', invalid='ignore'):
            mu, sd = series.mean(axis=-1), series.std(axis=-1)
            ref = (series - mu[..., None]) / sd[..., None]
            if label != 'P':
                z = (raw - mu[:, :, None, :]) / sd[:, :, None, :]
                blank = (primary['null'][:, :40] - mu) / sd
                h = np.stack((ref, ref), axis=2)
                for key, op in (('mean', np.sum), ('max', np.max)):
                    suffix = label + '_' + key
                    test('null_' + suffix, op(blank, axis=2), op(ref, axis=2),
                         None if label == 'F' else 0)
                    if label == 'C':
                        assert np.all(values['null_' + suffix] == values['null_' + suffix][0])
            else:
                h = ref
                z = (raw - mu) / sd
        test(label + '_two', z[:, :, 0, 0] + z[:, :, 1, 1],
             h[:, :, 0, 0] + h[:, :, 1, 1])
        for k in range(128):
            active = list(map(int, f"{k:07b}"))
            ys = np.array([z[i, :, bit] for i, bit in enumerate(active)])
            refs = np.array([h[i, :, bit] for i, bit in enumerate(active)])
            for key, op in (('mean', np.sum), ('max', np.max)):
                test(label + '_' + key, op(ys, axis=2), op(refs, axis=2), k)
            direction = np.array([ys[i, :, bit] for i, bit in enumerate(active)])
            only = np.array([refs[i, :, bit] for i, bit in enumerate(active)])
            test(label + '_known', direction, only, k)
            if label != 'P':
                placebo = np.array([blank[i, :, bit] for i, bit in enumerate(active)])
                test('null_' + label + '_known', placebo, only, k)
    for k in ('mean', 'known'):
        assert np.array_equal(original['re_' + k], values['P_' + k][:, :8])
    print("ranks sorted independently", n_checked, "disagreements 0")
    result = []
    for key in ('F_mean', 'C_mean', 'P_mean'):
        arr = values[key][:, 8:]
        complete = (arr[:, :, 0] <= 2) & (arr[:, :, 1:].max(axis=-1) <= 10)
        result.append(complete.sum(axis=0))
    diffs = np.array(result).T @ np.array([[1, 0, 1, 1], [-1, 1, 0, -2], [0, -1, -1, 1]])
    samples = np.random.default_rng(4228).integers(0, 32, size=(10000, 32))
    means = np.sort(diffs[samples].sum(axis=1), axis=0)
    for j in range(4):
        scale = 100. / (128 * 32)
        lower = (means[249, j] * .025 + means[250, j] * .975) * scale
        upper = (means[9749, j] * .975 + means[9750, j] * .025) * scale
        print(f"contrast {j+1}: {diffs[:, j].sum()*scale:+.4f} [{lower:+.4f}, {upper:+.4f}]")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('clicks', type=Path)
    cli.add_argument('private', type=Path)
    opt = cli.parse_args()
    p = np.load(opt.private / 'primary.npz')
    r = np.load(opt.private / 'controls.npz')
    raw(opt.clicks, p, r)
    print("Roundoff diagnostic, same subtraction order in the generator")
    raw(opt.clicks, p, r, grouped=False)
    audit(p, np.load(opt.private / 'extended.npz'), r, np.load(opt.private / 'ranks.npz'))
