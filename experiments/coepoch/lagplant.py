"""Fixed-delay positives, missing and additional clicks, and a shuffled-gap foil."""
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
import csv
import runpy
import sys
import numpy as np

HERE = Path(__file__).resolve().parent
ARMS = ('exact','jitter2','jitter10','thin','mixed','foil')


def plants(a,b):
    seed = int.from_bytes(sha256(','.join(map(str,a)).encode('ascii')).digest()[:8], 'big')
    rng = np.random.default_rng(seed)
    x = np.asarray(a,dtype=np.int64)
    delayed = x+250000
    z = rng.standard_normal(len(a))
    quiet = delayed+np.rint(2000*z).astype(np.int64)
    loud = delayed+np.rint(10000*z).astype(np.int64)
    thin = quiet[rng.random(len(a))<.6]
    mixed = np.union1d(thin,b)
    foil = np.r_[delayed[0],delayed[0]+np.cumsum(rng.permutation(np.diff(x)))]
    assert np.array_equal(np.sort(np.diff(foil)),np.sort(np.diff(x)))
    for arm,times in zip(ARMS,(delayed,quiet,loud,thin,mixed,foil)):
        yield arm,np.unique(times).tolist()


def run(root, folder):
    sys.path.insert(0,str(folder))
    lag = runpy.run_path(str(folder/'lag.py'))
    stats = defaultdict(Counter)
    for group,kind,a,b in lag['panels'](root):
        if kind not in ('positive','shared'):
            continue
        levels = [(group,kind),('development' if group=='2022' else 'test',kind)]
        ok = lag['test'](a,b) is not None
        for level in levels:
            for arm in ARMS:
                stats[*level,arm].update(original=1,attempts=int(ok))
        if not ok:
            continue
        for arm,y in plants(a,b):
            # Reproduce panels' clipping once, before test uses the outer endpoints.
            x = a
            if y:
                start, stop = max(x[0],y[0]), min(x[-1],y[-1])
                x,y = [[v for v in seq if start<=v<=stop] for seq in (x,y)]
            outcome = lag['test'](x,y)
            flag = outcome is not None and bool(outcome['flag'])
            correct = flag and abs(outcome['lag']-250)<=5
            for level in levels:
                stats[*level,arm].update(eligible=int(outcome is not None),
                                         flags=int(flag),hits=int(correct))
    for (group,kind,arm),c in stats.items():
        yield dict(group=group,kind=kind,arm=arm,original=c['original'],attempts=c['attempts'],
                   eligible=c['eligible'],flags=c['flags'],hits=c['hits'] if arm!='foil' else '',
                   misses=c['attempts']-c['hits'] if arm!='foil' else '')


if __name__ == '__main__':
    root = Path(sys.argv[1]).resolve()
    results = list(run(root,Path(sys.argv[2]).resolve() if len(sys.argv)>2 else HERE))
    with (HERE/'lagplant.csv').open('w',newline='') as f:
        out = csv.DictWriter(f, fieldnames=results[0],lineterminator='\n')
        out.writeheader()
        out.writerows(results)
