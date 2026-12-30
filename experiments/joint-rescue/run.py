"""Generate paired synthetic scenes, score them and reproduce the analyses offline."""
import argparse
import os
import sys
from multiprocessing import Pool
from pathlib import Path

for variable in ('OMP_NUM_THREADS', 'MKL_NUM_THREADS', 'OPENBLAS_NUM_THREADS'):
    os.environ[variable] = '1'
sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np

from instrument import synth
from beam import detector, local
from legacy import features, scene


def batch(key):
    tag, mode, start, stop, layout, angle = key
    if tag == 'T':
        x = np.concatenate([scene(tag, mode, j)[0] for j in range(start, stop)])
        return features(x), None
    wave, delay, meta = zip(*(synth(tag, mode, j, angle) for j in range(start, stop)))
    x = np.concatenate(wave)
    tau = np.repeat(np.array(delay), 2, axis=0)
    r, aligned = detector(x, tau)
    if layout == 'full':
        block = np.column_stack((features(x), features(aligned), r))
    else:
        block = np.column_stack((features(x), r, local(x, tau)))
    return block, np.array(meta)


def build(pool, tasks, shape):
    blocks, aux = zip(*pool.map(batch, tasks, chunksize=1))
    value = np.concatenate(blocks)
    assert value.shape == shape and np.isfinite(value).all()
    return value, np.concatenate(aux) if aux[0] is not None else None


def train_arrays(pool, work, tags):
    for tag in tags:
        n, width, step = (1500, 12, 40) if tag == 'T' else (1250, 74, 16)
        tasks = [(tag, m, i, min(i + step, n), 'full', None)
                 for m in range(9) for i in range(0, n, step)]
        values, meta = build(pool, tasks, (18 * n, width))
        if tag == 'T':
            assert np.array_equal(values[::2, 5:7], values[1::2, 5:7])
            np.save(work / 'T.npy', values)
        else:
            assert meta.shape == (9 * n, 5)
            np.save(work / (tag + '_features.npy'), values)
            np.save(work / (tag + '_meta.npy'), meta)
        print(tag, values.shape, flush=True)


def local_arrays(pool, work):
    tasks = [(tag, 8, i, i + 10, 'local', None) for tag in 'NV'
             for i in [*range(0, 1250, 10), *range(5000, 8000, 10)]]
    x, _ = build(pool, tasks, (17000, 206))
    np.save(work / 'fit_local.npy', x)
    print('fit_local', x.shape, flush=True)


# Pair IDs are half-open. The two panels have separate random seed roots.
TRIALS = {'neighbor': (12000, 15000), 'add': (18000, 23000),
          'angle': (25000, 26000), 'strict': (30000, 34000)}


def predict_trials(pool, work):
    from model import fit, specialist

    baseline = fit(work)
    m = specialist(work)
    for name, (start, stop) in TRIALS.items():
        angles = (None, 90, 45) if name == 'angle' else (None,)
        for tag in 'NV':
            reference = None
            scores = []
            for angle in angles:
                tasks = [(tag, 8, i, i + 10, 'local', angle) for i in range(start, stop, 10)]
                x, meta = build(pool, tasks, (2 * (stop - start), 206))
                if reference is None:
                    reference = meta
                else:
                    assert np.array_equal(reference, meta)
                # Compact local layout: legacy (12), R (50), local (144).
                output = [baseline[k][0].predict_proba(x[:, baseline[k][1]])[:, 1]
                          for k in ('S', 'X')]
                if name == 'neighbor':
                    output.append(baseline['R'][0].predict_proba(x[:, 12:62])[:, 1])
                output.append(m.predict_proba(x[:, 12:])[:, 1])
                scores.append(np.column_stack(output))
            a = np.stack(scores) if name == 'angle' else scores[0]
            np.save(work / f'{name}_{tag}.npy', a)
            print(name, tag, a.shape, flush=True)


def main():
    if not __debug__:
        raise RuntimeError('Assertions must be enabled')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', choices=['all', 'train', 'panels', 'trial', 'evaluate', 'check'],
                        help='all runs train + trial + evaluate + check. '
                             'panels builds N and V for the optional analyses.')
    parser.add_argument('--work', type=Path, required=True,
                        help='Directory for generated arrays and results. Repeated stages overwrite outputs.')
    parser.add_argument('--jobs', type=int, default=4, help='Parallel scene generators')
    args = parser.parse_args()
    if args.jobs < 1:
        parser.error('--jobs must be positive')
    work = args.work.resolve()
    work.mkdir(parents=True, exist_ok=True)
    if args.stage in ('train', 'panels', 'trial', 'all'):
        with Pool(args.jobs) as pool:
            if args.stage in ('train', 'all'):
                train_arrays(pool, work, ['T', 'D2'])
            if args.stage == 'panels':
                train_arrays(pool, work, ['N', 'V'])
            if args.stage in ('trial', 'all'):
                local_arrays(pool, work)
                predict_trials(pool, work)
    if args.stage in ('all', 'evaluate'):
        from analysis import evaluate
        evaluate(work)
    if args.stage in ('all', 'check'):
        from checks import check
        check(work)


if __name__ == '__main__':
    main()
