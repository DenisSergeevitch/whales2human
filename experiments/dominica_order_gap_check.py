"""Independent S01 reconstruction and Newton replay. Pass CSV and .npz path.

If the archive exists, compare it. Otherwise write a fresh independent archive.
"""
import argparse
from collections import Counter, defaultdict
from datetime import datetime
import hashlib
import math
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree
from scipy.stats import t

SEC = 1_000_000_000
TOL = 2_000_000

def source(path):
    with path.open('rb') as f:
        assert hashlib.file_digest(f, 'sha256').hexdigest() == (
            '1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2')
    rows = {}
    with path.open() as f:
        header = next(f).strip().split(',')
        assert header[:6] == ['REC', 'nClicks', 'Duration', 'ICI1', 'ICI2', 'ICI3']
        assert header[-2:] == ['Whale', 'TsTo']
        for nr, line in enumerate(f, 2):
            fields = line.strip().split(',')
            assert len(fields) == len(header) and '"' not in line
            n = 3 if fields[1] not in ('1','2','3') else int(fields[1])-1
            row = fields[0]
            tag = row[:6]
            code = int(tag[2:5])
            year = 2014 if code in (106, 114, 119) else 2016 if code in (115, 133, 134) else 2015
            date = int(datetime.strptime(f'{year}{code:03}', '%Y%j').strftime('%Y%m%d'))
            gaps = tuple(round(float(v)*SEC) for v in fields[3:3+n])
            rows[nr] = (date, tag, row, round(float(fields[-1])*SEC), int(fields[-2]), gaps)
    return rows


def reconstruct(rows, original):
    day, tag, rec, onset, role, gaps = [dict(zip(rows, col)) for col in zip(*rows.values())]
    end = {r: onset[r]+sum(gaps[r]) for r in rows}
    assembled = []
    why = ["screened"] * len(original)
    history = []
    for date in sorted(set(day.values())):
        all_ids = [r for r in rows if day[r] == date]
        freq = Counter(r[1] for r in original.values() if r[0]==date)
        chosen = sorted(freq, key=lambda v: (-freq[v], v))[0]
        focal = [r for r in all_ids if role[r] == 1 and len(gaps[r]) == 3]
        bad = set()
        if focal:
            tree = cKDTree([gaps[r] for r in focal])
            for i, j in tree.query_pairs(TOL, p=np.inf):
                if tag[focal[i]] != tag[focal[j]]:
                    bad.update((focal[i], focal[j]))
        ids = [r for r in all_ids if tag[r] == chosen]
        for r in all_ids:
            why[r-2] = "first" if tag[r]==chosen else "other_view"
        onsets = Counter(onset[r] for r in ids)
        by_rec = defaultdict(list)
        marks = []
        for r in ids:
            by_rec[rec[r]].append(r)
            marks.extend((v, r) for v in np.cumsum((onset[r], *gaps[r])))
        marks.sort()
        # The earliest competing mark determines when the row becomes disputed.
        conflict = defaultdict(lambda: math.inf)
        for k, (stamp, r) in enumerate(marks):
            j = k-1
            while j >= 0 and stamp-marks[j][0] <= TOL:
                other, q = marks[j]
                if r != q:
                    conflict[r] = min(conflict[r], other)
                    conflict[q] = min(conflict[q], stamp)
                j -= 1

        def usable(r, cutoff):
            return (len(gaps[r]) == 3 and min(gaps[r]) >= 15_000_000 and r not in bad
                    and onsets[onset[r]] == 1 and conflict[r] > cutoff)

        def lg(r):
            return [math.log(seconds/SEC/.2) for seconds in gaps[r]]

        for name in sorted(by_rec):
            seq = sorted(by_rec[name], key=lambda r: (onset[r], r))
            for k, (a,b) in enumerate(zip(seq, seq[1:])):
                lag = onset[b]-onset[a]
                if max(onsets[onset[a]], onsets[onset[b]]) != 1:
                    label = 'tied'
                elif role[a] == role[b]:
                    label = 'same'
                elif len(gaps[a])+len(gaps[b]) < 6:
                    label = 'short'
                elif min(gaps[a]+gaps[b]) < 15_000_000:
                    label = 'tiny'
                elif {a, b} & bad:
                    label = 'disputed'
                elif lag <= sum(gaps[a]):
                    label = 'overlap'
                elif not (usable(a, onset[b]) and usable(b, end[b])):
                    label = 'shared'
                elif lag > 10*SEC:
                    label = 'late'
                else:
                    label = 'eligible'
                why[b-2] = label
                if label != 'eligible':
                    continue
                assert end[a] < onset[b] and 0 < lag <= 10*SEC
                last = next((r for r in seq[k-1::-1] if role[r] == role[b]), None) if k else None
                base = lg(b) + [math.log(lag/SEC)]
                if (last and usable(last, onset[b]) and end[last] < onset[b]
                        and onset[b]-onset[last] <= 30*SEC):
                    base += [1, math.log(1+(onset[b]-onset[last])/SEC)] + lg(last)
                else:
                    base += [0]*5
                history.append(last if base[4] else 0)
                options = []
                for r in seq[:k]:
                    if (role[r] == role[a] and end[r] < onset[a] and onset[a]-onset[r] <= 30*SEC
                            and usable(r, onset[a])):
                        q, s = sum(gaps[r]), sum(gaps[a])
                        if 2*s <= 3*q and 2*q <= 3*s:
                            options.append((max(q/s, s/q), -onset[r], r))
                donor = min(options)[2] if options else 0
                rd = [0.]*3
                if donor:
                    for j, position in enumerate(sorted(range(3), key=lambda i:gaps[donor][i])):
                        rd[position] = sorted(lg(a))[j]
                assembled.append((date, name, [a,b,donor,role[a],role[b]], base, lg(a), sorted(lg(a)),
                                  lg(donor) if donor else [0.]*3, rd, bool(donor and rd!=lg(a)), bool(donor)))
    names = 'date rec ids base a sorted donor rank change matched'.split()
    data = {key:np.array(v) for key,v in zip(names,zip(*assembled))}
    data.update(reason=np.array(why), history=np.array(history))
    return data

def newton(x, test, y):
    x0 = x[~test]
    mean = np.average(x0, axis=0)
    sd = np.sqrt(np.average((x0-mean)**2, axis=0))
    z = np.c_[(x-mean)/np.where(sd >= 1e-10, sd, 1), np.ones(len(y))]
    X = z[~test]
    penalty = np.eye(X.shape[1])
    penalty[-1,-1] = 0
    w = np.zeros(len(penalty))
    for _ in range(60):
        prob = 1/(1+np.exp(-(X@w)))
        g = X.T@(y[~test]-prob)-penalty@w
        curvature = (X.T*(prob*(1-prob)))@X + penalty
        delta = np.linalg.solve(curvature,g)
        w += delta
        if np.linalg.norm(delta) < 1e-11:
            return z[test]@w
    raise ArithmeticError('Newton convergence')


def aggregate(d, label, index, losses):
    calendar = d['date'][index]
    days = np.array(sorted(set(calendar)))
    counts, scores = [], []
    for day in days:
        where = np.flatnonzero(calendar == day)
        counts.append([len(where), sum(d['y'][index[where]]), len(set(d['rec'][index[where]]))])
        scores.append(np.sum(losses[where], axis=0)/len(where))
    scores = np.array(scores)
    diff = scores.transpose(1,0,2) - scores[:,2]
    n = len(days)
    mean = np.average(diff,axis=1)
    margin = t.isf(.025,n-1)*np.sqrt(np.sum((diff-mean[:,None])**2,axis=1)/(n*(n-1)))
    pool = np.average(scores,axis=0,weights=np.array(counts)[:,0])
    deletes = np.array([np.delete(diff,i,axis=1).mean(1) for i in range(n)])
    values = dict(days=days, counts=counts, scores=scores, gains=diff.transpose(1,0,2),
                  mean=np.average(scores,axis=0), pooled=pool, poolgain=pool-pool[2], gain=mean,
                  ci=[mean-margin,mean+margin], deletion=deletes)
    for k,v in values.items():
        d[label+'_'+k] = np.asarray(v)


def replay(d):
    for key, dev, remove in [('all13',0,0),('dev7',1,0),('omit12',0,1),('omit6',1,1)]:
        for require in [True,False]:
            sub = key + ('_match' if require else '')
            index = np.array([i for i,date in enumerate(d['date'])
                              if (not dev or date < 20150401) and (not remove or date != 20150302)
                              and (not require or d['matched'][i])])
            dates, y, B = (d[k][index] for k in ['date','y','base'])
            estimates = []
            for m in (['base','sorted','a','donor','rank'] if require else ['base','sorted','a']):
                design = B if m=='base' else np.column_stack((B,d[m][index]))
                logit = np.full(len(index), np.nan)
                for day in sorted(set(dates)):
                    test = dates==day
                    logit[test] = newton(design,test,y)
                estimates.append(logit)
            scores = np.array(estimates).T
            p = 1/(1+np.exp(-scores))
            signed = np.where(y[:,None] == 1,-scores,scores)
            nll = np.maximum(0,signed) + np.log1p(np.exp(-abs(signed)))
            losses = np.stack(((p-y[:,None])**2,nll),axis=2)
            d[sub+'_rows'],d[sub+'_pred'],d[sub+'_loss'] = index,p,losses
            aggregate(d,sub,index,losses)
            if require:
                for name,changed in [('_changed',1),('_preserved',0)]:
                    take = np.where(d['change'][index]==changed)[0]
                    aggregate(d,sub+name,index[take],losses[take])
        lesser = min(d[key+'_gain'][:2,0])
        d[key+'_tests'] = np.array([lesser>=.003, d[key+'_deletion'][:,:2,0].min()>0,
                                   d[key+'_match_gain'][3,0]>0, lesser>=.005])
    d['misses'] = np.array(sorted(range(len(d['y'])),key=lambda i:
                           (-abs(d['all13_pred'][i,2]-d['y'][i]),d['ids'][i,1]))[:3])

def restrictions(path, raw, d):
    """Independent screen on absolute click times and decision times."""
    flags = dict(sw061b=26830, sw078a=35600, sw085a=34260, sw090b=32485,
                 sw106a=30655, sw106b=32175, sw114b=23390, sw119a=33470, sw119b=31620)
    screens = [('106', np.flatnonzero([not r.startswith('sw106a') for r in d['rec']]))]
    for gap in [0, 30]:
        removed = []
        with path.open() as stream:
            next(stream)
            for i, line in enumerate(stream, 2):
                fields = line.strip().split(',')
                _, tag, _, start, _, prefix = raw[i]
                if tag not in flags:
                    continue
                end = start+sum(round(float(z)*SEC) for z in fields[3:2+int(fields[1])])
                limit = (flags[tag]-gap)*SEC
                assert (end >= limit) == (start+sum(prefix) >= limit)
                if end >= limit:
                    removed.append(i)
        subset = reconstruct({i: v for i,v in raw.items() if i not in removed}, raw)
        # B4 decision only versus end-of-coda exclusions on both selected rows.
        take = np.array([j for j, (a,b,*_) in enumerate(d['ids']) if b not in removed])
        assert all(a not in removed for a in d['ids'][take, 0])
        for name in subset:
            if name != 'reason':
                np.testing.assert_array_equal(d[name][take], subset[name])
        d['raw'+str(gap)] = np.asarray(removed)
        screens.append(('flag'+str(gap), take))
    return screens


def solve(designs, dates, labels, rows):
    z = np.full((len(rows), len(designs)), np.nan)
    for col, design in enumerate(designs):
        for day in sorted(set(dates[rows])):
            test = dates[rows] == day
            assert not set(dates[rows[~test]]) & set(dates[rows[test]])
            z[test,col] = newton(design[rows], test, labels[rows])
    assert np.isfinite(z).all()
    return z


def differences(scores):
    b, o, s, d, t = scores
    return np.array([t-s, d-s, d-t, b-s, b-t, b-d, b-o])


def view(out, number, rows, probabilities):
    dates, labels = out['dates'][rows], out['y'][rows]
    days = np.unique(dates)
    p = probabilities
    q = np.clip(p, 1e-15, 1-1e-15)
    loss = np.stack([(p-labels[:,None])**2,
                     -np.log(np.where(labels[:,None], q, 1-q))], axis=-1)
    parts = [np.where(dates == day)[0] for day in days]
    counts = np.array([(len(a), sum(labels[a])) for a in parts])
    scores = np.array([np.average(loss[a], axis=0) for a in parts])
    delta = np.stack([differences(s) for s in scores])
    equal = np.average(scores, axis=0)
    pooled = np.average(scores, axis=0, weights=counts[:,0])
    gain, poolgain = differences(equal), differences(pooled)
    n = len(days)
    half = t.isf(.025, n-1)*np.sqrt(((delta-gain)**2).sum(0)/(n*(n-1)))
    deletion = np.array([np.delete(delta, i, axis=0).mean(0) for i in range(n)])
    residual = max(np.max(abs(z[...,1,:]-z[...,0,:]-z[...,2,:]))
                   for z in [delta, gain, poolgain, deletion])
    assert residual < 1e-14
    result = dict(rows=rows, pred=p, days=days, counts=counts, scores=scores,
                  loss=loss, delta=delta, equal=equal, pooled=pooled, gain=gain,
                  poolgain=poolgain, ci=np.array([gain-half,gain+half]),
                  wins=np.count_nonzero(delta>0,axis=0), deletion=deletion, residual=residual)
    for k, v in result.items():
        out[f'v{number}_{k}'] = np.asarray(v)


def diagnostics(d, screens):
    base = d['base']
    matrices = [base, np.column_stack((base,d['sorted'])), np.column_stack((base,d['a']))]
    for name, rows in screens:
        z = solve(matrices, d['date'], d['y'], rows)
        pred = 1/(1+np.exp(-z))
        y = d['y'][rows,None]
        loss = np.stack([(y-pred)**2, np.logaddexp(0, np.where(y, -z, z))], axis=2)
        for key,p,ell in [('refit'+name,pred,loss),
                          ('eval'+name,d['all13_pred'][rows],d['all13_loss'][rows])]:
            d[key+'_rows'],d[key+'_pred'],d[key+'_loss'] = rows,p,ell
            aggregate(d,key,rows,ell)

    ix = np.where(d['ids'][:,2]>0)[0]
    x = [m[ix] for m in (matrices[0],matrices[2],matrices[1])]
    x.extend(np.column_stack((base[ix], v)) for v in
             (d['donor'][ix], np.array([sorted(a) for a in d['donor'][ix]])))
    date, labels = d['date'][ix], d['y'][ix]
    out = dict(ix=ix, ids=d['ids'][ix], dates=date, y=labels)
    out.update({f'x{i}': a for i,a in enumerate(x)})
    reduced = np.array([v not in {20150401,20150407,20160424} for v in date])
    sets = [np.arange(len(ix))]+[np.flatnonzero(np.isin(ix, r)) for _,r in screens]
    for j, rows in enumerate(sets):
        sub = rows[reduced[rows]]
        for k, member in enumerate([rows, sub, sub]):
            if k < 2:
                p = 1/(1+np.exp(-solve(x, date, labels, member)))
            else:
                p = full[reduced[rows]]
            if k == 0:
                full = p
            if j > 0:
                baseline = out[f'v{k}_rows']
                mask = np.isin(baseline, member)
                assert np.array_equal(baseline[mask], member)
                view(out, 6*j-3+k, member, out[f'v{k}_pred'][mask])
            view(out, 6*j+k, member, p)
    out['fresh'] = out['v0_pred']
    out['archive_diff'] = abs(out['fresh'][:,:4]-d['all13_match_pred'][:,[0,2,1,3]]).max(0)
    d.update({'app_'+k: v for k,v in out.items()})

def compare(d, file):
    with np.load(file, allow_pickle=False) as saved:
        assert set(d) == set(saved.files)
        for k, v in d.items():
            if v.dtype.kind != 'f':
                np.testing.assert_array_equal(v, saved[k], err_msg=k)
        for k in ['a', 'donor', 'rank']:
            np.testing.assert_array_equal(np.argsort(d[k], kind='stable'), np.argsort(saved[k], kind='stable'))
        errors = {}
        for k,v in d.items():
            if v.dtype.kind == 'f':
                w = saved[k]
                assert v.shape == w.shape and np.isfinite(w).all()
                errors[k] = abs(w-v).max()
                if not errors[k] <= 1e-6:
                    raise ArithmeticError((k, errors[k]))
    print('Independent replay passed', len(d), 'arrays, maximum difference', max(errors.values()))


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('csv', type=Path)
    cli.add_argument('archive', type=Path)
    args = cli.parse_args()
    if not __debug__ or args.archive.suffix != '.npz':
        cli.error('Use assertions and an .npz path')
    raw = source(args.csv)
    d = reconstruct(raw, raw)
    screens = restrictions(args.csv, raw, d)
    with args.csv.open() as f:
        next(f)
        labels = {i: int(line.split(',')[1]) >= 7 for i,line in enumerate(f,2)}
    d['y'] = np.array([int(labels[row]) for row in d['ids'][:,1]])
    assert sum(d['matched']) == 799 and len(d['ids']) == 964
    assert np.count_nonzero(d['date'] < 20150401) == 783
    replay(d)
    diagnostics(d, screens)
    for k, v in d.items():
        if v.dtype.kind == 'f' and not np.isfinite(v).all():
            raise ArithmeticError(k)
    if args.archive.exists():
        compare(d, args.archive)
    else:
        with args.archive.open('xb') as stream:
            np.savez_compressed(stream, **d)
        print('Independent archive written', len(d), 'arrays')


if __name__ == '__main__':
    main()
