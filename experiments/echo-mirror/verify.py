"""Second implementation. QR/SVD on raw scales and decimal integer convolution.

Performed by: @weals-theater with OpenAI Codex
"""
from collections import Counter, defaultdict
from decimal import Decimal, localcontext, Inexact, Rounded
from pathlib import Path
import math
import csv
import sys
import numpy as np


def read(folder):
    def records(name):
        with (folder / (name+'.csv')).open(newline='', encoding='utf8') as f:
            yield from csv.DictReader(f)

    rows = defaultdict(list)
    for p in records('pieces'):
        rows[p['encounter']].append((int(p['at']), round(1000*float(p['way']))))
    ys = {(p['encounter'], int(p['moment'])): float(p['net'])
          for p in records('moments') if p['past_whole']=='1'}
    result = []
    for e in records('encounters'):
        i = e['encounter']
        t = float(e['clock'])
        cl = list(map(int,e['clicks'].split()))
        days = tuple(int((t+dt)//86400) for dt in (-4080,0,4320))
        result.append((days, rows[i], cl, {s:ys[(i,s)] for s in range(-1800,-1079,180)} | {0:ys[i,0]}))
    return result


def vector(points, clicks, nets, o, h, replay=False, edge=-4080):
    # Work in original coordinates, seconds relative to the forecast.
    bins = [[0,0,0] for _ in range(6)]
    since, future = 2190, []
    for time, slope in points:
        dt = time*o - h
        signed = slope*o
        if 360 < dt < 1080:
            future.append(int(signed >= 300) - int(signed <= -300))
        if -2190 < dt <= -30 and (dt != -30 or replay):
            j = (-dt - 30)//360
            bins[j][0] += 1
            if signed >= 300:
                bins[j][1] += 1
            if signed <= -300:
                bins[j][2] += 1
                since = min(since, -dt)
    counts = [0]*6
    for j,c in enumerate(clicks):
        rel = h - o*(edge+30*j+15)
        if 30 < rel < 2190:
            counts[(rel-30)//360] += c
    decline = math.log1p(counts[1]) - math.log1p(counts[0])
    x = [1., since/60, decline, decline*since/60]
    for (n,d,u),v in zip(bins,counts):
        x.extend([d/(n+3), u/(n+3), math.log1p(v), math.log1p(n)])
    return x+[int(h==0), nets[h] if replay else sum(future)/(3+len(future))]


def table(encounters, replay, reverse=False):
    offsets = [0] + list(range(-1800, -1079 if replay else -1259, 180))
    orientations = [1] if replay else [1,-1]
    ready = []
    for _, pts, clicks, nets in encounters:
        edge = -4080
        if reverse:
            pts = [(-t,-s) for t,s in pts]
            clicks = clicks[::-1]
            edge = -4320
        ready.append([[vector(pts,clicks,nets,o,h,replay,edge) for h in offsets]
                      for o in orientations])
    return np.array(ready)


def evaluate(training, test, call_share):
    # Weighted augmented least squares with an unpenalized constant column.
    # On original scales the penalty multiplies slopes by training deviation.
    mat = training.reshape(-1, training.shape[-1])
    slots = training.shape[-2]
    w = np.full(slots, (1-call_share)/(slots-1))
    w[0] = call_share
    weight = np.tile(w, len(mat)//slots) / (len(mat)//slots)
    y = mat[:,-1]
    out = []
    for end in (-2,-1):
        x = mat[:,:end]
        mu = np.average(x, axis=0, weights=weight)
        variance = np.average((x-mu)**2, axis=0, weights=weight)
        variance[0] = 0
        a = np.vstack((x*np.sqrt(weight[:,None]), np.diag(np.sqrt(.1*variance))))
        b = np.concatenate((y*np.sqrt(weight), np.zeros(len(mu))))
        beta = np.linalg.lstsq(a,b,rcond=None)[0]
        out.append(test[...,:end] @ beta - test[...,-1])
    return np.stack(out, axis=-1)


def grouped(test, values, join, equal_dates=False):
    codes = defaultdict(list)
    # Intervals form adjacent components after sorting by first touched date.
    last = -1
    key = 0
    sizes = Counter(r[0][1] for r in test)
    for idx in sorted(range(len(test)), key=lambda i:test[i][0]):
        a,d,b = test[idx][0]
        if a > last:
            key += 1
        last = max(last,b)
        codes[key if join else d].append(values[idx]/sizes[d] if equal_dates else values[idx])
    if equal_dates:
        return np.array([sum(codes[k]) for k in sorted(codes)])
    return np.array([np.mean(codes[k],axis=0) for k in sorted(codes)])


def count(delta,scale):
    # Evaluate a finite generating polynomial with a base larger than n**n.
    n = len(delta)
    places = len(str(n**n))
    floored = [math.floor(x*scale) for x in delta]
    start = min(floored)
    terms = Counter(v-start for v in floored)
    width = max(terms)
    assert min(abs(x*scale-round(x*scale)) for x in delta) > 1e-8
    block = ''.join(str(terms[i]).zfill(places) for i in range(width,-1,-1))
    with localcontext() as c:
        c.prec = (n*width + 2)*places
        c.Emax = c.prec
        c.traps[Inexact] = c.traps[Rounded] = True
        value = Decimal(block) ** n
    digits = str(value).zfill((1+n*width)*places)
    weights = [int(digits[i:i+places]) for i in range(0,len(digits),places)][::-1]
    assert sum(weights) == n**n
    return tuple(sum(weights[:max(0,1-n*(start+i))]) / n**n for i in [1,0])


def main(root):
    train = read(root/'known')
    dates = set(k for r in train for k in r[0])
    test = [r for r in read(root/'new') if dates.isdisjoint(r[0])]
    print('training and test', len(train),len(test))
    for replay, p in [(True,.5),(False,.5),(False,.2)]:
        print('replay', replay, 'fit weight', p)
        errors = evaluate(table(train,replay), table(test,replay), p)
        if not replay:
            for archive in (train, test):
                assert np.array_equal(table(archive,False)[:,::-1], table(archive,False,True))
            swapped = evaluate(table(train,False,True), table(test,False,True), p)
            assert np.max(abs(errors[:,::-1] - swapped)) < 1e-10
            print('reflecting each input swaps both orientations and all predictions')
        sq = errors**2
        anchor = sq[:,:,0,:]
        others = sq[:,:,1:,:].mean(axis=2)
        losses = (anchor+others)/2
        d = grouped(test, losses, False).mean(axis=0)
        print('half-weighted losses', *map(lambda x:f'{x:.9f}', d.ravel()))
        if not replay:
            groups = grouped(test, np.stack((anchor,others),axis=2),False).mean(axis=0)
            a,b = (groups[:,:,0] - groups[:,:,1]).T @ np.array([1,-1])
            print('crossing', f'{b/(b-a):.9f}')
            contrast = ((errors[:,:,:1,:]-errors[:,:,1:,:])**2).mean(axis=2)
            v = grouped(test,contrast,False).mean(axis=0)
            print('paired difference', f'{v[0,0]-v[0,1]-v[1,0]+v[1,1]:.9f}')
        if p==.5:
            gain = losses[:,:,0] - losses[:,:,1]
            z = gain[:,0] if replay else gain[:,0]-gain[:,1]
            for join,keep in [(False,False), (True,False), (True,True)]:
                scores = grouped(test,z,join,keep)
                for scale in [10000,100000,1000000]:
                    lower, upper = count(scores,scale)
                    decision = 'above' if lower>.025 else 'below' if upper<.025 else 'unknown'
                    print(len(scores),'keep-date-weight',keep,scale,
                          f'{lower:.10f}', f'{upper:.10f}', decision)
                    if decision!='unknown':
                        break


if __name__ == '__main__':
    if len(sys.argv)!=2 or not __debug__:
        raise SystemExit('Use python -IB verify.py path/to/group-turns')
    main(Path(sys.argv[1]))
