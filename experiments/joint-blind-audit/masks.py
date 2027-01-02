"""T-5582 check split. Recount from TSV and NumPy alone or export from scores."""
import argparse
from hashlib import sha256
from pathlib import Path
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
HEADER = 'panel\tindex\tarm\tlabel\tmask20'
START = 15400000
ARMS = ('free', 'double')


def export(folder):
    """Rebuild the integer votes in verify.py on pinned inputs only."""
    sys.path.insert(0, str(HERE))
    import design
    import verify

    pins = (HERE / 'training.txt').read_text().splitlines()
    for split in ('cal', 'check'):
        expected, = [row.split()[-1] for row in pins if row.startswith(split + ' ')]
        with np.load(folder / (split + '-scores.npz'), allow_pickle=False) as data:
            if (not np.array_equal(data['keys'], design.keys(split))
                    or sha256(data['p'].tobytes()).hexdigest() != expected):
                raise ValueError(f'{split} keys or scores differ from the original run')
    cut = verify.view_cut(verify.blocks(folder, 'cal'))
    lines = (HERE / 'audit.txt').read_text().splitlines()
    if cut != [float(v) for line in lines[1:5] for v in line.split()[1:]]:
        raise ValueError('calibration cut mismatch')
    check = verify.blocks(folder, 'check')
    print(HEADER)
    for panel in 'NV':
        for i in range(START, START + 1000):
            for arm in ARMS:
                pair, _ = check[panel + arm[0].upper(), i]
                labels = ('background', 'weak' if i % 2 == 0 else 'strong')
                for label, scores in zip(labels, pair, strict=True):
                    mask = sum(1 << j for j, (s, t) in enumerate(zip(scores, cut, strict=True))
                               if s > t)
                    print(panel, i, arm, label, format(mask, '020b'), sep='\t')


def read(path):
    # Use the paired keys, regardless of the order of the rows.
    data = np.zeros((2, 1000, 2, 2), dtype=np.uint32)
    seen = np.zeros(data.shape, dtype=bool)
    with path.open(encoding='ascii') as f:
        if next(f, '').rstrip('\n') != HEADER:
            raise ValueError('wrong header')
        for number, line in enumerate(f, 2):
            panel, index, arm, label, bits = line.rstrip('\n').split('\t')
            i = int(index) - START
            if (not 0 <= i < 1000 or panel not in ('N', 'V') or arm not in ARMS
                    or label not in ('background', 'weak' if i % 2 == 0 else 'strong')
                    or len(bits) != 20 or set(bits) - {'0', '1'}):
                raise ValueError(f'invalid check row {number}')
            key = ('NV'.index(panel), i, ARMS.index(arm), int(label != 'background'))
            if seen[key]:
                raise ValueError(f'duplicate check row {number}')
            data[key] = int(bits, 2)
            seen[key] = True
    if not seen.all():
        raise ValueError('incomplete check set')
    return data


def gap(x):
    # shape (..., 500 paired indices, 2 arms, 20 votes)
    observed = (~x.any(axis=-1)).mean(axis=-2)
    product = (~x).mean(axis=-3).prod(axis=-1)
    return observed - product


def recount(masks):
    bg = masks[:, :, :, 0]
    weak = masks[:, ::2, :, 1]
    votes = (weak[..., None] & (1 << np.arange(20))) != 0
    delta = gap(votes)
    print('misses NF ND VF VD', *(weak == 0).sum(axis=1).ravel())
    print('all weak misses', (weak == 0).sum(), 'of', weak.size)
    print('background alarms union', (bg > 0).sum(), 'F0-0', (bg & 1).sum())
    rng = np.random.default_rng(151009)
    draws = np.zeros(2000)
    for panel in votes:  # N, then V. The same index selects both arms.
        indices = rng.integers(500, size=(2000, 500))
        for start in range(0, 2000, 50):
            block = slice(start, start + 50)
            draws[block] += gap(panel[indices[block]]).sum(axis=1) / 4
    lo, hi = np.quantile(draws, [.025, .975], method='linear')
    print(f'weak excess {delta.mean():.8f}')
    passed = delta.mean() > .05 and delta.min() > 0 and lo > 0
    print(f'bootstrap {lo:.8f} {hi:.8f} material {bool(passed)}')


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    mode = cli.add_mutually_exclusive_group()
    mode.add_argument('--export', type=Path, metavar='D', help='write TSV from replay caches')
    mode.add_argument('--table', type=Path, default=HERE / 'check_masks.tsv')
    args = cli.parse_args()
    if args.export:
        export(args.export)
    else:
        recount(read(args.table))
