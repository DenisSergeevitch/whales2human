"""Build the five-model assay inputs. No fitted decisions enter this step."""
import argparse
import hashlib
from multiprocessing import Pool
import os
from pathlib import Path
import sys

for thread in ('OMP_NUM_THREADS', 'MKL_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'NUMEXPR_NUM_THREADS'):
    os.environ[thread] = '1'
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / 'joint-rescue')]
import design
import noise_budget as nb
import numpy as np


def assemble(pool, split, folder):
    jobs = list(design.tasks(split))
    data = list(pool.imap(nb.block, jobs, chunksize=2))
    rows, flags, level = [np.concatenate(v) for v in zip(*data)]
    key = design.keys(split)
    assert rows.shape == (len(key) * 2, 4, 172)
    assert flags.shape == level.shape == (len(key),)
    assert np.isfinite(rows).all() and np.isfinite(level).all()
    z = rows.reshape(len(key), 2, 4, 172)
    print(split, len(jobs), hashlib.sha256(z.tobytes()).hexdigest(), flush=True)
    np.savez(folder / (split + '.npz'), keys=key, alt=flags, early=level, z=z)


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('folder', type=Path)
    p.add_argument('--jobs', type=int, default=4)
    args = p.parse_args()
    args.folder.mkdir(exist_ok=True, parents=True)
    design.inventory()
    with Pool(args.jobs) as pool:
        for name in design.STARTS:
            assemble(pool, name, args.folder)
