"""Descriptive challenges specified after the primary forecast."""
import sys
from statistics import mean
from fractions import Fraction
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import run


def blend(label, own, reply, target, weights):
    slope = reply-own
    nonzero = slope!=0
    crossings = ((target-own)[nonzero]/slope[nonzero]).clip(0, 1)
    cuts = np.unique(np.r_[0, crossings, 1])
    errors = [np.average(abs(own+w*slope-target).mean(axis=1), weights=weights)/1000 for w in cuts]
    best = np.argmin(errors)
    print('blend', label, 'weight', cuts[best], 'gain', errors[0]-errors[best])


def sensitivity(rows, train, donors):
    counts = Counter(r.q.a.group for r in rows)
    weights = [1/counts[r.q.a.group] for r in rows]
    grid = np.arange(101)/100
    guesses, broad, fits = [], [], {}
    for r in rows:
        q = r.q
        g = q.a.group
        if g not in fits:
            fits[g] = (run.Fit([v for v in train if v.a.group!=g]),
                       run.Fit([v for v in donors if v.a.group!=g]))
        model, other = fits[g]
        sq = (model.x-q.x)**2
        distances = sq[:, :3].sum(axis=1)+grid[:, None]*sq[:, 3]
        ix = np.argsort(distances, axis=1, kind='stable')[:, :15]
        pred = np.median(model.y[ix], axis=1)
        assert np.allclose(abs(pred[[0,-1]]-q.y)/1000, r.error[[1,2]])
        guesses.append(pred)
        broad.append(other.predict(q.x, 2)[0])
    guesses = np.array(guesses)
    y = np.array([r.q.y for r in rows])
    errors = np.average(abs(guesses-y[:,None,:]).mean(axis=2), axis=0, weights=weights)/1000
    best = np.argmin(errors)
    print('feature weight', grid[best], 'gain', errors[0]-errors[best])
    blend('entry', guesses[:,0], guesses[:,-1], y, weights)
    blend('all A', np.array(broad), guesses[:,-1], y, weights)


def geometry(label, panel):
    positions = defaultdict(list)
    for r in panel:
        q = r.q
        slack = q.t-q.a.start-q.b.gaps[0]
        positions[q.key].append((q, Fraction(q.b.start-q.a.start, slack)))
    parts, slides, substitutions = defaultdict(list), defaultdict(list), defaultdict(list)
    for r in panel:
        q = r.q
        first, second = q.a.gaps[:2]
        gap = q.b.gaps[0]
        slack = first+second-gap
        lo, hi = max(0, first-gap), min(first, slack)
        p = Fraction(hi-lo, slack)
        hit = int(q.b.start<q.a.times[1]<q.b.times[1])
        slides[q.a.group].append((hit, p))
        parts['forced' if p==1 else 'optional' if hit else 'outside'].append(r)
        others = [lo<slack*f<hi for row, f in positions[q.key] if row!=q]
        if others:
            substitutions[q.a.group].append((hit, Fraction(sum(others), len(others))))
    for kind, by in [('slide', slides), ('swap', substitutions)]:
        pooled = [v for vals in by.values() for v in vals]
        dif = [float(mean(h-p for h,p in vals)) for vals in by.values()]
        print(label, kind, len(pooled), len(by), sum(h for h,p in pooled),
              float(sum(p for h,p in pooled)), 'mean difference', mean(dif),
              'omit', (min((sum(dif)-v)/(len(dif)-1) for v in dif),
                       max((sum(dif)-v)/(len(dif)-1) for v in dif)) if len(dif)>1 else '-')
    for name in ('forced', 'optional', 'outside'):
        run.report(label+' '+name, parts[name])


def analyze(name, strict, prefix, train, donors):
    print(name)
    geometry("strict", strict)
    geometry("prefix", prefix)
    gain = lambda r: r.error[1].mean()-r.error[2].mean()
    print('signs', Counter(int(np.sign(gain(r))) for r in strict))
    counts = Counter(r.q.a.group for r in strict)
    run.report('five or more', [r for r in strict if counts[r.q.a.group]>=5])
    for margin in (0, 10000):
        by = defaultdict(list)
        for r in strict:
            t = r.q.a.times[1]
            x, y = r.q.b.times[:2]
            label = 'tie or close'
            if y<t and t-y>=margin:
                label = 'B2 before A2'
            elif x>t and x-t>=margin:
                label = 'B1 after A2'
            elif x<t<y and min(t-x, y-t)>=margin:
                label = 'straddles A2'
            by[label].append(r)
        for label, rows in sorted(by.items()):
            run.report(str(margin)+' '+label, rows)
    for r in sorted(strict, key=gain):
        a,b = r.q.a, r.q.b
        print('delta', a.block[0], a.line, b.line, gain(r), 'B1/2 minus A2',
              b.start-a.times[1], b.times[1]-a.times[1])
    s, p = {r.q for r in strict}, {r.q for r in prefix}
    print('strict only, prefix only', len(s-p), len(p-s))
    run.report('common strict', [r for r in strict if r.q in p])
    run.report('common prefix', [r for r in prefix if r.q in s])
    run.report('added', [r for r in prefix if r.q not in s])
    sensitivity(strict, train, donors)


if __name__ == '__main__':
    root = Path(sys.argv[1])
    blocks = run.dominica(root)
    sheets, flags = run.worksheets(root)
    bad = run.screen(blocks)[0]
    may_bad = run.screen(sheets, flags)[0]
    donors, _, train = run.collect(blocks, bad)
    own, _, prefix = run.collect(blocks, None)
    for name, old, new in [
            ('S19A', train, prefix),
            ('May', run.collect(sheets, may_bad, run.may.DISPUTED)[2],
             run.collect(sheets, None, run.may.DISPUTED)[2])]:
        analyze(name, run.evaluate(old, train, donors),
                run.evaluate(new, prefix, own), train, donors)
