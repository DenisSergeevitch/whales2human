"""T-4992. Crossed synthetic replay. Generate feature sets in separate processes."""
import argparse
import os
import sys
from pathlib import Path
from hashlib import sha256
from multiprocessing import Pool

sys.path.insert(0, str(Path(__file__).resolve().parent))
import run  # fixes thread counts before importing NumPy
import numpy as np
from model import train, FEATURES
from checks import REFERENCE

MASK = dict(N=('38c3dd67d6cb024c', 'f9b420bc59e93d7e'),
            V=('c60c34889248d555', 'e2b569908ac930a1'))


def digest(a):
    return sha256(np.ascontiguousarray(a).tobytes()).hexdigest()[:16]


def features(task):
    tag, i = task
    waves = np.concatenate([run.synth(tag, 8, j)[0] for j in range(i, i + 10)])
    return run.features(waves)


def generate(directory, jobs):
    directory.mkdir(exist_ok=False, parents=True)
    with Pool(jobs) as pool:
        run.train_arrays(pool, directory, ['T'])
        for tag in 'NV':
            a = np.concatenate(pool.map(features, [(tag, i) for i in range(18000, 23000, 10)]))
            assert a.shape == (10000, 12) and np.isfinite(a).all()
            np.save(directory / (tag+'.npy'), a)
            print(tag, digest(a.astype('<f8')), flush=True)


def read(directory, tag):
    a = np.load(directory / (tag+'.npy'), allow_pickle=False)
    assert a.shape == (27000 if tag=='T' else 10000, 12) and np.isfinite(a).all()
    return a


def decisions(models, x):
    s, z = [models[k][0].predict_proba(x[:, FEATURES[k]])[:, 1] >= 0.5 for k in ('S','X')]
    return np.stack((s, z, s | z))


def compare(work):
    assert not os.environ.get('NPY_DISABLE_CPU_FEATURES')
    assert sha256((work/'A'/'T.npy').read_bytes()).hexdigest() == REFERENCE['T.npy']
    fitted = {c: train(work/c) for c in 'AB'}
    counts = dict(AA=0, AB=0, BA=0, BB=0)
    for tag in 'TNV':
        pages = {c: read(work/c, tag) for c in 'AB'}
        a,b = pages.values()
        print(tag, 'changed cells', (a!=b).sum(), 'max abs', format(abs(a-b).max(), '.9g'))
        if tag=='T':
            continue
        masks = {c+d: decisions(fitted[c], pages[d]) for c in 'AB' for d in 'AB'}
        ref = masks['AA']
        assert tuple(digest(a.astype('u1')) for a in ref[:2]) == MASK[tag]
        for key,z in masks.items():
            flips = (ref!=z).sum(axis=1)
            for x,y,num in zip(ref,z,flips):
                table = np.bincount(2*x.astype(int)+y, minlength=4)
                assert table[1]+table[2] == num and table.sum()==10000
                assert y.sum()-x.sum() == table[1]-table[2]
            counts[key] += int(flips[-1])
            print(tag, key, 'S X union changes', *flips, 'union FP misses',
                  z[-1,::2].sum(), (~z[-1,1::2]).sum())
    print('union changes over both panels', counts)
    print('more after refit than after changing scoring inputs', counts['BA']>counts['AB'])


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', choices=['A','B','compare'])
    parser.add_argument('--work', type=Path, required=True)
    parser.add_argument('--jobs', type=int, default=2)
    args=parser.parse_args()
    restricted='AVX512_ICL,AVX512_CNL,AVX512_CLX,AVX512_SKX,AVX512F,AVX512CD,AVX2,FMA3,AVX,F16C'
    if args.stage=='compare':
        compare(args.work)
    else:
        assert os.environ.get('NPY_DISABLE_CPU_FEATURES','') == (restricted if args.stage=='B' else '')
        generate(args.work / args.stage, args.jobs)
