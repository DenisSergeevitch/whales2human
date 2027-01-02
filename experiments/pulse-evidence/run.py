"""Usage: python -B run.py /path/to/pinned/experiments --jobs 4 > trials.csv"""
import csv
from hashlib import sha256
from itertools import product
from pathlib import Path
import runpy
import sys
import numpy as np
from scipy.signal import butter, sosfiltfilt
import detector as model

BATCH = ('white', 'colour', 'stress')
FILES = {'echo-blind-pilot/synthetic.py': '49e1d197395ea27bf6e1e394cff015f837bbb16dc2a4866aa365f8be31534bf6',
         'joint-blind/inject.py': 'cb07337a1ffa6b2739d321056013439772e8e149ab7f2954388b0e8d70164988',
         'joint-blind/recount.py': '57e6bdfd416c8837a7384618047fa1f546951b8df1f3af2cbd513ed76a04b3cc'}


def pilot(folder):
    for name, expected in FILES.items():
        if sha256((folder/name).read_bytes()).hexdigest() != expected:
            raise ValueError(name)
    return runpy.run_path(str(folder/'joint-blind/inject.py'))


def assess(batch, i, cell, panel, ref, decision, key=None):
    def worst(a, b):
        return max(abs(t-u) for t, u in zip(a, b, strict=True))
    r0 = all(ref.early_ok) and all(ref.late_ok)
    raw = all(ref.early_ok) and all(ref.raw_ok)
    c = decision.call
    early = late = wide = direct_raw = -1
    if key:
        early = worst(ref.early, key['early'])
        late = worst(ref.late, key['late'])
        wide = worst(decision.wide, key['wide'])
        direct_raw = worst(ref.raw_late, key['late'])
    if panel == 'overlap':
        score = ('W' if c == 'reject' else 'A' if c != 'complete' else
                 'C' if max(early, late, wide) <= 24 else 'M')
    else:
        unsafe = (c != 'abstain' if panel == 'bare' else
                  c in ('complete', 'partial') if panel in ('double', 'single') else
                  c == 'complete')
        score = 'W' if unsafe else 'C' if c == 'reject' else 'A'
    return dict(batch=BATCH[batch], block=i, group='XYZ'[i//12], cell=cell, panel=panel,
                call=c, score=score, hits=decision.hits, six=int(decision.six),
                ref8=int(r0), raw8=int(raw), early=early, late=late, wide=wide,
                raw_error=direct_raw, mask=''.join(map(str, decision.support)))


def fixture(batch, i):
    index = batch*1000+i
    bed = np.random.default_rng(870000+index).standard_normal((4, 480000))
    if batch:
        bed = sosfiltfilt(butter(4, (15000, 35000), fs=96000,
                                 btype='bandpass', output='sos'), bed)
    bed /= np.sqrt(np.median(bed**2, axis=1, keepdims=True))
    r = np.random.default_rng(970000+index)
    row, onset, seed = int(r.integers(8)), int(r.integers(48000, 144000)), int(r.integers(2**31))
    return bed, (i, seed, row, onset)


def block(job):
    folder, batch, i = job
    src = pilot(folder)
    bed, args = fixture(batch, i)
    _, seed, row, onset = args
    a, _, w, truth = src['make'](seed, row, onset, path='E', copy=True, noise=False)
    base = np.vstack((a, w))
    gain = np.zeros_like(base)
    if batch == 2:
        for t in truth['late']:
            sl = slice(t-128, t+160)
            gain[:, sl] = .6*base[:, sl]
    single = bed + base + gain
    records = []
    def record(cell, panel, r, view, key=None):
        records.append(assess(batch, i, cell, panel, r, model.witness(r, view), key))
    for name, x in [('bare', bed), ('single', single)]:
        record('all', name, model.first(x[:3]), x[3])
    for phase, offset in product('CI', (-8, 8)):
        cell = phase+format(offset, '+d')
        x, v, d, y = src['render'](bed, *args, phase, offset, 'B')
        twin, echo, _, _ = src['render'](bed, *args, phase, offset, 'E')
        assert np.array_equal(x[0], twin[0])
        x += gain[:3]
        v += gain[3]
        d += gain[3]
        ref = model.first(x)
        other = model.first(twin+gain[:3])
        t = y['late'][i % 8]
        stripped = x.copy()
        stripped[:, t-128:t+160] = single[:3, t-128:t+160]
        # Same bed, unchanged A and first echo. No truth passed to the model.
        erased = model.first(stripped)
        record(cell, 'overlap', ref, v, y)
        record(cell, 'double', other, echo+gain[3])
        record(cell, 'delete', ref, d)
        record(cell, 'refdrop', erased, v)
    return records


if __name__ == '__main__':
    import argparse
    from concurrent.futures import ProcessPoolExecutor
    cli = argparse.ArgumentParser()
    cli.add_argument('folder', type=Path)
    cli.add_argument('--jobs', type=int, default=1)
    args = cli.parse_args()
    pilot(args.folder)
    jobs = product([args.folder], range(3), range(36))
    writer = None
    with ProcessPoolExecutor(max_workers=args.jobs) as pool:
        for data in pool.map(block, jobs):
            if not writer:
                writer = csv.DictWriter(sys.stdout, list(data[0]), lineterminator='\n')
                writer.writeheader()
            writer.writerows(data)
            sys.stdout.flush()
