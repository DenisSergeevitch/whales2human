"""Fit on SAV and score filtered raw timing picks on BLE only."""
from pathlib import Path
import sys
import numpy as np
from scipy.special import expit
from scipy.optimize import minimize

sys.path.insert(0, str(Path(__file__).resolve().parent))
from id_peakquality_trials import trials


def train(src, root):
    files = []
    for s in listener.HOLDOUT_MANIFEST:
        if s.site != 'SAV':
            continue
        with np.load(root/'quality1622'/(Path(s.filename).stem+'.npz')) as f:
            files.append((f['x'], f['y']))
    assert len(files) == 13
    x, y = [np.concatenate(part) for part in zip(*files)]
    print('training peaks positive', len(y), y.sum())
    mu, sd = x.mean(axis=0), x.std(axis=0)
    assert np.all(sd > 0) and np.isfinite(mu).all()
    z = (x-mu)/sd
    weights = .5/np.where(y, y.mean(), 1-y.mean())

    def fit(cols):
        a = np.c_[np.ones(len(y)), z[:, :cols]]

        def loss(w):
            logits = a@w
            objective = weights@(np.logaddexp(0, logits)-y*logits) + .5*w[1:]@w[1:]
            gradient = a.T@(weights*(expit(logits)-y))
            gradient[1:] += w[1:]
            return objective, gradient

        opt = minimize(loss, np.zeros(cols+1), method='L-BFGS-B', jac=True,
                       options={'ftol':1e-14, 'maxiter':2000, 'maxls':100})
        if not opt.success:
            raise RuntimeError(opt.message)
        return opt.x
    return mu, sd, fit(17), fit(1)


def collect(src, root, model):
    mu, sd, full, level = model
    cache = {}
    for direction, stamp, j, ka, kb, q, target, others, offset, name, first in trials(src,root):
        if name not in cache:
            with np.load(root/'quality1622'/(Path(name).stem+'.npz')) as f:
                stream = f['times']-offset
                z = (f['x']-mu)/sd
            flags = np.stack([np.ones(len(z), bool), z[:,0]*level[1]+level[0] >= 0,
                              z@full[1:]+full[0] >= 0])
            cache[name] = stream, flags
        stream, flags = cache[name]
        reversed_q = [t[0]+t[-1]-t[::-1] for t in q]
        results = np.zeros((3,8), int)
        for k in range(9):
            pools = [raw.cut(stream, k, lo, hi) for lo,hi in [(0,10),(9.01,19)]]
            for i, marks in enumerate((q, reversed_q) if k == j else (q,)):
                picks = repeat.search(marks, pools)
                indices = np.searchsorted(stream, picks+20*k)
                assert np.allclose(stream[indices]-20*k, picks, atol=1e-9, rtol=0)
                for m, keep in enumerate(flags[:,indices]):
                    filtered = picks[keep]
                    if len(filtered) < 4:
                        filtered = np.empty(0)
                    if k != j:
                        results[m,7] += int(len(filtered)>0)
                    elif i:
                        results[m,6] = raw.evaluate(filtered,target,others)[-1]
                    else:
                        results[m,:6] = raw.evaluate(filtered,target,others)
        yield direction, stamp, first, results


def report(tag, rows):
    counts = sum(r[-1] for r in rows)
    for method, result in zip(('raw','level','full'),counts):
        lost = sum(bool(r[-1][0,5] and not r[-1][METHODS.index(method),5]) for r in rows)
        print(tag, method, len(rows), *result, lost)


METHODS = ('raw','level','full')
if __name__ == '__main__':
    src, mono, root = map(Path, sys.argv[1:])
    sys.path[:0] = [str(src.resolve()), str(mono.resolve())]
    import adeon_listener as listener
    import id_crossmono as raw
    import id_crossmono_repeat as repeat
    model = train(src, root)
    rows = list(collect(src, root, model))
    print('subset model n issued picks hits other total recovered reversed shifted lost')
    for group in ('forward','reverse','screen'):
        subset = [r for r in rows if r[0]==group]
        print('files',len(set(r[1] for r in subset)))
        report(group,subset)
        report('first',[r for r in subset if r[2]])
        for day in sorted(set(r[1][:8] for r in subset)):
            report(day,[r for r in subset if r[1][:8]==day])
            rest = [r[-1] for r in subset if r[1][:8]!=day]
            if rest:
                full = sum(rest)[2]
                print('omit',day,(full[5]-full[6])/len(rest))
