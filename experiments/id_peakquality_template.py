"""Diagnostic ranking using templates from timing alone."""
from pathlib import Path
import sys
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
import id_peakquality as main

NAMES = ['template', 'relative', 'full', 'level', 'timing', 'cycled']


def residual(q, pools, picks):
    early, late = [repeat.votes(t, p) for t, p in zip(q, pools)]
    scores = early+late
    centers = np.flatnonzero(scores == scores.max())
    center = centers[np.argmin(abs(repeat.L[centers]))]
    grid = np.flatnonzero(abs(repeat.L-repeat.L[center]) <= 10)
    choices = grid[late[grid] == late[grid].max()]
    lag = repeat.L[choices[np.argmin(abs(choices-center))]]/1000
    anchors = np.argmin(abs(picks[:,None]-lag-q[1]), axis=1)
    delays = picks-q[1][anchors]
    assert np.max(abs(delays-lag)) <= .0025000001
    return -abs(delays-np.median(delays))


def collect(src, root, model):
    mu, sd, full, level = model
    cache, groups = {}, {}
    for direction, stamp, j, ka, kb, q, target, others, offset, name, first in main.trials(src,root):
        group = groups.setdefault((direction, stamp[:8]), [])
        if name not in cache:
            with np.load(root/'quality1622'/(Path(name).stem+'.npz')) as file:
                cache[name] = file['times']-offset, file['x']
        stream, x = cache[name]
        pools = [raw.cut(stream,j,lo,hi) for lo,hi in [(0,10),(9.01,19)]]
        times = repeat.search(q,pools)
        if not len(times):
            continue
        early = repeat.search(q[::-1], pools[::-1])
        assert len(early) >= 4
        template = np.median(x[np.searchsorted(stream,early+20*j)], axis=0)
        later = x[np.searchsorted(stream,times+20*j)]
        z = (later-mu)/sd
        correct = (abs(times[:,None]-target) <= .001+raw.EPS).any(1)
        assert correct.sum() == raw.evaluate(times,target,others)[2]
        scores = [-np.linalg.norm(later[:,5:]-template[5:], axis=1),
                  -abs(later[:,0]-template[0]), z@full[1:]+full[0],
                  z[:,0]*level[1]+level[0], residual(q, pools, times)]
        group.append((template, later, correct, scores, first))
    for (direction, day), group in groups.items():
        for i, (_, later, correct, scores, first) in enumerate(group):
            other = group[(i+1)%len(group)][0]
            scores.append(-np.linalg.norm(later[:,5:]-other[5:], axis=1))
            ranks = np.column_stack(scores)
            n = max(4,3*len(correct)//4)
            chosen = np.argsort(-ranks,axis=0,kind='stable')[:n]
            hits = correct[chosen].sum(0)
            recovered = (hits>=4) & (5*hits>=4*n)
            auc = None
            if correct.any() and (~correct).any():
                d = ranks[correct,None,:]-ranks[None,~correct,:]
                auc = ((d>0)+.5*(d==0)).mean(axis=(0,1))
            yield direction, day, first, n, hits, recovered, auc


def report(label, rows):
    mixed = [r[-1] for r in rows if r[-1] is not None]
    print(label, 'issued', len(rows), 'mixed', len(mixed), 'budget', sum(r[3] for r in rows))
    if mixed:
        print('auc', *np.mean(mixed, axis=0).round(6))
    print('hits', *np.sum([r[4] for r in rows], axis=0))
    print('recovered', *np.sum([r[5] for r in rows], axis=0))


if __name__ == '__main__':
    src, mono, root = map(Path, sys.argv[1:])
    sys.path[:0] = [str(src.resolve()), str(mono.resolve())]
    import adeon_listener as listener
    import id_crossmono as raw
    import id_crossmono_repeat as repeat
    main.listener = listener
    rows = list(collect(src, root, main.train(src,root)))
    print('metric', *NAMES)
    for group in ('forward','reverse','screen'):
        subset = [r for r in rows if r[0]==group]
        report(group, subset)
        report('first', [r for r in subset if r[2]])
        for day in sorted({r[1] for r in subset}):
            report(day, [r for r in subset if r[1]==day])
            rest = [r[-1] for r in subset if r[1]!=day and r[-1] is not None]
            if rest:
                print('omit', day, 'auc', *np.mean(rest,axis=0).round(6))
