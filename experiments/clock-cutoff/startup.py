"""Post hoc attribution of time with a label only after fitting the whole train."""
import argparse
from collections import defaultdict
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
from model import reader, fitted
from run import cached
from availability import pieces


def exposure(h,a,p):
    raw = a.raw
    k,n = h.follow(raw)
    if not len(k):
        return (0.,0.)
    full = fitted(a,'kept')
    np.testing.assert_array_equal(raw[k],full.anchor)
    # For each kept mark, first raw position used to start its current run.
    start = np.maximum.accumulate(np.where(n==0,k,0))
    fourth = raw[start+3]
    # On [left,right) both K and P expire at most once, neither can start later.
    left,right = raw[:-1], raw[1:]
    j = full.anchor.searchsorted(left,'right')-1
    k_end = np.fmax(left,np.minimum(right,full.anchor[j]+full.period[j]))
    k_end[j < 0] = left[j < 0]
    p_end = np.fmax(left,np.minimum(right,p.anchor[:-1]+p.period[:-1]))
    full_only = np.maximum(k_end-p_end,0.).sum()
    early = np.maximum(np.minimum(k_end,fourth[j])-p_end,0.).sum()
    np.testing.assert_allclose(full_only,pieces(full,p)[1],rtol=1e-10,atol=1e-9)
    return full_only,early


def main():
    arg = argparse.ArgumentParser(description=__doc__)
    arg.add_argument('folder',type=Path)
    arg.add_argument('--cache',type=Path)
    args = arg.parse_args()
    if args.cache:
        args.cache.mkdir(exist_ok=True,parents=True)
    h,sample = reader().inputs(args.folder)
    times = defaultdict(lambda:np.zeros(2))
    for site,_,tracks in sample:
        for a in tracks.values():
            times[site] += exposure(h,a,cached(h,a.raw,args.cache))
    print('deployment  K-only seconds  before fourth raw mark  percent')
    times['all'] = sum(times.values())
    for label,(total,first) in times.items():
        print(label, f'{total:.4f} {first:.4f} {100*first/total:.4f}')


if __name__ == '__main__':
    main()
