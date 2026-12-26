"""Equal budgets and within-query ranking on the same dense picks."""
from pathlib import Path
import sys
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
import id_peakquality as main


def compare(src, root, model):
    mu, sd, full, level = model
    cache = {}
    for direction, stamp, j, ka, kb, q, target, others, offset, name, first in main.trials(src,root):
        if name not in cache:
            with np.load(root/'quality1622'/(Path(name).stem+'.npz')) as f:
                stream = f['times']-offset
                z = (f['x']-mu)/sd
            cache[name] = stream, np.c_[z[:,0]*level[1]+level[0],z@full[1:]+full[0]]
        stream, logits = cache[name]
        pools = [raw.cut(stream,j,lo,hi) for lo,hi in [(0,10),(9.01,19)]]
        times = repeat.search(q,pools)
        scores = logits[np.searchsorted(stream,times+20*j)]
        correct = (abs(times[:,None]-target) <= .001+raw.EPS).any(1)
        assert correct.sum() == raw.evaluate(times,target,others)[2]
        n = (scores >= 0).sum(axis=0).min()
        if n < 4:
            n = 0
        keep = np.zeros_like(scores, dtype=bool)
        for col in range(2):
            keep[np.argsort(-scores[:,col], kind='stable')[:n],col] = True
        hits = keep & correct[:,None]
        nhit = hits.sum(0)
        good = (nhit >= 4) & (5*nhit >= 4*n)
        exclusive = (hits & ~hits[:,::-1]).sum(0)
        if correct.any() and (~correct).any():
            d = scores[correct,None,:]-scores[None,~correct,:]
            auc = ((d>0)+.5*(d==0)).mean(axis=(0,1))
        else:
            auc = None
        yield direction, stamp[:8], np.r_[n,nhit,exclusive,good.astype(int)], auc


def report(tag, rows):
    counts = sum(r[2] for r in rows)
    mixed = [r[3] for r in rows if r[3] is not None]
    print(tag, *counts, len(mixed), *(np.mean(mixed, axis=0) if mixed else []))


if __name__ == '__main__':
    src, mono, root = map(Path, sys.argv[1:])
    sys.path[:0] = [str(src.resolve()), str(mono.resolve())]
    import adeon_listener as listener
    import id_crossmono as raw
    import id_crossmono_repeat as repeat
    main.listener = listener
    rows = list(compare(src, root, main.train(src, root)))
    print('sample budget hitL hitF onlyL onlyF recoveredL recoveredF mixed aucL aucF')
    for direction in ('forward','reverse','screen'):
        subset = [r for r in rows if r[0]==direction]
        report(direction, subset)
        for day in sorted({r[1] for r in subset}):
            report(day, [r for r in subset if r[1]==day])
