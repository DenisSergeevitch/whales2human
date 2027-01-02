"""Reproduce the T-4992 normal-draw witness. Synthetic data only, no downloads."""
import argparse
from fractions import Fraction
from hashlib import sha256
import math
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import run  # match the original thread limits before importing NumPy
import numpy as np
import legacy
from model import train
from dispatch import MASK, decisions, features

MODE, PAIR, INDEX = 5, 458, 12365  # zero based
PATHS = ('fused', 'separate')


def digest(x):
    return sha256(x.tobytes(order='C')).hexdigest()[:16]


def rounded(q):
    """Check binary32 nearest rounding with the even significand winning ties."""
    a = np.float32(float(q))
    for toward in (np.float32(0), np.float32(2)):
        neighbor = np.nextafter(a, toward)
        here = abs(q - Fraction(float(a)))
        there = abs(q - Fraction(float(neighbor)))
        assert here < there or (here == there and int(a.view(np.uint32)) % 2 == 0)
    return Fraction(float(a))


def proposal(word, extra):
    # NumPy 2.3.5, distributions.c:random_standard_normal_f, strip 44.
    # wi_float[44], fi_float[43:45] expressed as exact binary fractions.
    assert word & 255 == 44 and not (word & 256) and word >> 9 >= 0x7ecee8
    width, upper, lower = (Fraction(float.fromhex(h)) for h in
                           ('0x1.df73aap-24', '0x1.4cf3f4p-1', '0x1.4a4218p-1'))
    candidate = rounded((word >> 9) * width)
    product = rounded(upper - lower) * Fraction(extra >> 8, 2**24)
    fused = rounded(product + lower)
    separate = rounded(rounded(product) + lower)
    limit = math.exp(-0.5 * float(candidate)**2)
    assert rounded(product) + lower == (separate + fused) / 2
    assert separate < limit < fused
    return float(candidate), float(fused), float(separate), limit


class Replay(np.random.Generator):
    """Split the one noise call, preserving the cursor for all later draws."""
    def standard_normal(self, size, dtype):
        assert size == (4, 4096) and dtype == np.float32
        head = super().standard_normal(INDEX, dtype)
        words = tuple(map(int, self.integers(2**32, size=2, dtype=np.uint32)))
        assert words == (4263667244, 3362183047)
        x, fused, separate, limit = proposal(*words)
        accept = (fused if self.path == 'fused' else separate) < limit
        here = np.array([x] if accept else [], dtype)
        rest = super().standard_normal(math.prod(size) - INDEX - len(here), dtype)
        return np.concatenate([head, here, rest]).reshape(size)


def replay(path):
    def factory(seed):
        assert seed == [11291226, ord('T'), MODE, PAIR]
        rng = Replay(np.random.PCG64(seed))
        rng.path = path
        return rng
    with patch.object(np.random, 'default_rng', factory):
        return legacy.scene('T', MODE, PAIR)


def witness():
    native = legacy.scene('T', MODE, PAIR)
    alternatives = {k: replay(k) for k in PATHS}
    matches = [k for k, pair in alternatives.items()
               if all(a.tobytes() == b.tobytes() for a, b in zip(pair, native))]
    assert len(matches) == 1
    print('candidate, fused, separate, limit', *proposal(4263667244, 3362183047))
    print('native agrees with', matches[0], 'including the two trailing draws')
    a, b = [alternatives[k][0] for k in PATHS]
    print('changed samples', np.count_nonzero(a != b), 'of', a.size)
    return {k: alternatives[k][0] for k in PATHS}, matches[0]


def tables(waves):
    # Keep run.py's batch layout. Evaluate identical batches only once.
    rows = {k: [] for k in PATHS}
    for m in range(9):
        hashes = {k: sha256() for k in PATHS}
        for start in range(0, 1500, 40):
            ix = range(start, min(start + 40, 1500))
            block = np.concatenate([legacy.scene('T', m, i)[0] for i in ix])
            changed = m == MODE and PAIR in ix
            for k in PATHS:
                if changed:
                    j = 2 * (PAIR - start)
                    block[j:j+2] = waves[k]
                if changed or k == 'fused':
                    values = legacy.features(block)
                if m == MODE or k == 'fused':
                    hashes[k].update(memoryview(block.astype('<f4', copy=False)))
                rows[k].append(values)
        if m != MODE:
            hashes['separate'] = hashes['fused']
        print('wave', m, *(hashes[k].hexdigest()[:16] for k in PATHS), flush=True)
    return {k: np.concatenate(rows[k]) for k in PATHS}


def fit_table(t):
    with TemporaryDirectory() as work:
        np.save(Path(work) / 'T.npy', t, allow_pickle=False)
        return train(Path(work))


def compare(t, native):
    a, b = (t[k] for k in PATHS)
    assert a.shape == b.shape == (27000, 12) and np.isfinite([a, b]).all()
    print('raw changes', np.count_nonzero(a != b), 'rows', np.flatnonzero((a != b).any(axis=1)))
    print('column  raw fused, separate  integer fused, separate')
    for j in range(12):
        print(j, *(digest(y[:, j].astype('<f8')) for y in (a, b)),
              *(digest(np.rint(y[:, j]).astype('<i4')) for y in (a, b)))
    for i, j in np.argwhere(np.rint(a) != np.rint(b)):
        print('different integer at', i, j, 'from', float(a[i, j]), float(b[i, j]))
    models = {k: fit_table(t[k]) for k in PATHS}
    other = next(k for k in PATHS if k != native)
    print('fit, score, detector, mask, lost, gained vs native / 27000')
    for fit, score in [(native, native), (other, native), (native, other), (other, other)]:
        alerts = decisions(models[fit], t[score])
        if fit == score == native:
            base = alerts
        for k, ref, arr in zip(('S', 'X', 'union'), base, alerts, strict=True):
            print(fit, score, k, digest(arr.astype('u1')),
                  np.count_nonzero(ref & ~arr), np.count_nonzero(~ref & arr))
    return models


def published(models, native):
    panels, original = {}, {}
    print('panel, fit, detector, mask, reference match, lost, gained, FP, misses')
    for tag in 'NV':
        x = np.concatenate([features((tag, i)) for i in range(18000, 23000, 10)])
        assert x.shape == (10000, 12) and np.isfinite(x).all()
        panels[tag] = x
        print('score inputs', tag, digest(x.astype('<f8')))
        masks = {k: decisions(models[k], x) for k in PATHS}
        original[tag] = masks
        for fit, alerts in masks.items():
            for name, a, b, ref in zip(('S', 'X', 'union'), masks[native], alerts,
                                       (*MASK[tag], None), strict=True):
                key = digest(b.astype('u1'))
                lost, gained = np.count_nonzero(a & ~b), np.count_nonzero(~a & b)
                assert lost + gained == np.count_nonzero(a != b)
                assert b.sum() - a.sum() == gained - lost
                print(tag, fit, name, key, key == ref if ref else '-', lost, gained,
                      b[::2].sum(), (~b[1::2]).sum(), flush=True)
    return panels, original


def joint(t, panels, original):
    # The two reported B-to-A increments from cross.txt, always applied separately.
    refs = dict(T=('2476d63efa54a616', '40540ba1bdc7718c'), **MASK)
    increments = {4576: 2**-22, 26719: 2**-21}
    for i in increments:
        print('row, neighbor, difference before adding', i, i ^ 1,
              t['fused'][i, 3] - t['fused'][i ^ 1, 3])
    print('path, row, tag, S, X, matches, union FP, misses, flips vs same path, flips vs fused')
    for path in PATHS:
        for i, inc in increments.items():
            changed = t[path].copy()
            changed[i, 3] += inc
            fit = fit_table(changed)
            for tag, x in dict(T=changed, **panels).items():
                s, z, union = decisions(fit, x)
                keys = tuple(digest(a.astype('u1')) for a in (s, z))
                same = [a == b for a, b in zip(keys, refs[tag], strict=True)]
                if tag == 'T':
                    print(path, i, tag, *keys, *same, '-', '-', '-', '-')
                else:
                    flips = [np.count_nonzero(union != original[tag][k][2])
                             for k in (path, 'fused')]
                    print(path, i, tag, *keys, *same, union[::2].sum(),
                          (~union[1::2]).sum(), *flips)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Assertions are required')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--full', action='store_true', help='also rebuild T and refit')
    parser.add_argument('--published', action='store_true', help='also score published N and V')
    args = parser.parse_args()
    waves, native = witness()
    if args.full or args.published:
        t = tables(waves)
        models = compare(t, native)
        if args.published:
            panels, original = published(models, native)
            joint(t, panels, original)
