"""S01 cross-role opening order. Run with the S01 CSV and a local .npz output."""
import argparse
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from decimal import Decimal
import hashlib
from itertools import accumulate
from pathlib import Path

import numpy as np
from scipy.optimize import minimize
from scipy.special import expit
from scipy.stats import t

SHA = '1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2'
GROUPS = ('all13', 'dev7', 'omit12', 'omit6')
PAIRS = ((4, 2), (3, 2), (3, 4), (0, 2), (0, 4), (0, 3), (0, 1))
# Suspected release seconds from experiments/dive.py. Used only for sensitivity.
FLAGS = {'sw061b': 26830, 'sw078a': 35600, 'sw085a': 34260, 'sw090b': 32485,
         'sw106a': 30655, 'sw106b': 32175, 'sw114b': 23390,
         'sw119a': 33470, 'sw119b': 31620}

# Deployment day codes in experiments/README.md. Year is not in the CSV.
calendar = dict(zip(
    "106 114 119 061 078 085 090 091 097 100 115 133 134".split(),
    "2014-04-16 2014-04-24 2014-04-29 2015-03-02 2015-03-19 2015-03-26 "
    "2015-03-31 2015-04-01 2015-04-07 2015-04-10 2016-04-24 2016-05-12 2016-05-13".split()))
U = 10**9
EPS = 2_000_000


def tick(value):
    return int((Decimal(value)*U).to_integral_value())


@dataclass(frozen=True)
class Mark:
    nr: int
    rec: str
    role: int
    t: int
    gaps: tuple

    @property
    def view(self):
        return self.rec[:6]

    @property
    def end(self):
        return self.t + sum(self.gaps)

    @property
    def four(self):
        return len(self.gaps) == 3

    @property
    def quality(self):
        return self.four and min(self.gaps) >= 15_000_000

    def logg(self):
        return np.log(np.array(self.gaps)/(.2*U)).tolist()


def disputes(rows):
    flagged = set()
    prior = []
    for a in rows:
        if a.four and a.role == 1:
            for b in prior:
                if a.view != b.view and all(abs(u-v) <= EPS for u,v in zip(a.gaps,b.gaps)):
                    flagged.update([a,b])
            prior.append(a)
    return flagged


def get(day, rows, view, reasons):
    flagged = disputes(rows)
    chosen = [r for r in rows if r.view == view]
    recs = defaultdict(list)
    for r in rows:
        if r.view == view:
            recs[r.rec].append(r)
        else:
            reasons[r.nr] = 'other_view'
    times = Counter(r.t for r in chosen)
    marks = sorted((t,r.nr) for r in chosen for t in accumulate(r.gaps, initial=r.t))
    ts = [v[0] for v in marks]

    def collision(r, until):
        for t in accumulate(r.gaps, initial=r.t):
            i = bisect_left(ts, t-EPS)
            j = bisect_right(ts, min(t+EPS, until))
            if any(k != r.nr for _,k in marks[i:j]):
                return True
        return False

    def clean(r, cut):
        return (r.quality and times[r.t] == 1 and r not in flagged
                and r.end < cut and not collision(r,cut))

    def disposition(a, b):
        if times[a.t] > 1 or times[b.t] > 1:
            return 'tied'
        if a.role == b.role:
            return 'same'
        if not (a.four and b.four):
            return 'short'
        if not (a.quality and b.quality):
            return 'tiny'
        if a in flagged or b in flagged:
            return 'disputed'
        if a.end >= b.t:
            return 'overlap'
        if collision(a,b.t) or collision(b,b.end):
            return 'shared'
        return 'late' if b.t-a.t > 10*U else 'eligible'

    candidates = []
    for rec, seq in sorted(recs.items()):
        seq.sort(key=lambda r: (r.t,r.nr))
        reasons[seq[0].nr] = 'first'
        for idx in range(1, len(seq)):
            # Establish adjacency on the full sequence, including ineligible marks.
            a, b = seq[idx-1:idx+1]
            reasons[b.nr] = disposition(a,b)
            if reasons[b.nr] != 'eligible':
                continue
            lag = (b.t-a.t)/U
            assert a.end < b.t and 0 < lag <= 10
            history = seq[:idx-1]
            donors = [r for r in history if r.role == a.role and a.t-r.t <= 30*U
                      and clean(r,a.t) and 2/3 <= sum(r.gaps)/sum(a.gaps) <= 1.5]
            donor = min(donors, default=None,
                        key=lambda r: (abs(np.log(sum(r.gaps)/sum(a.gaps))), -r.t))
            prior = next((r for r in reversed(history) if r.role == b.role), None)
            has = prior is not None and b.t-prior.t <= 30*U and clean(prior,b.t)
            base = b.logg() + [np.log(lag), float(has), np.log1p((b.t-prior.t)/U) if has else 0]
            base += prior.logg() if has else [0]*3
            if donor:
                assert donor.rec == rec and donor.role == a.role and donor.end < a.t < b.t
            candidates.append(dict(day=day, rec=rec, src=a.nr, target=b.nr,
                                   history=prior.nr if has else 0, role_a=a.role, role_b=b.role,
                                   base=base, ga=a.logg(), donor=donor.nr if donor else 0,
                                   replacement=donor.logg() if donor else None))
    return candidates

def build(raw, exclude=()):
    groups = defaultdict(list)
    reasons = {i: 'screened' for i in exclude}
    for n, row in raw.items():
        gaps = tuple(tick(v) for v in row[3:3+min(3, int(row[1])-1)])
        groups[calendar[row[0][2:5]]].append(Mark(n, row[0], int(row[-2]), tick(row[-1]), gaps))
    rows = []
    for day, marks in sorted(groups.items()):
        # Hold the original recorder fixed even in retrospective W02 checks.
        freq = Counter(m.view for m in marks)
        view = min(freq, key=lambda v: (-freq[v], v))
        rows.extend(get(day, [m for m in marks if m.nr not in exclude], view, reasons))
    reason = np.array([reasons[i] for i in raw])

    date = np.array([int(r['day'].replace('-', '')) for r in rows])
    rec = np.array([r['rec'] for r in rows])
    ids = np.array([[r['src'], r['target'], r['donor'] or 0, r['role_a'], r['role_b']]
                    for r in rows], dtype=np.int64)
    base = np.array([r['base'] for r in rows])
    a = np.array([r['ga'] for r in rows])
    donor = np.array([r['replacement'] or [0.]*3 for r in rows])
    matched = ids[:, 2] != 0
    ranks = np.argsort(np.argsort(donor, kind='stable'), kind='stable')
    rank = np.take_along_axis(np.sort(a), ranks, axis=1)
    rank[~matched] = 0.
    change = matched & np.any(rank != a, axis=1)
    assert np.array_equal(np.sort(rank[matched]), np.sort(a[matched]))
    return dict(reason=reason, history=np.array([r["history"] for r in rows]), date=date, rec=rec, ids=ids, base=base, a=a, sorted=np.sort(a), donor=donor,
                rank=rank, change=change, matched=matched)

def fit(x, y, train):
    center = x[train].mean(0)
    sd = x[train].std(0)
    # This release has no constant columns in the training folds.
    assert (sd >= 1e-10).all()
    z = np.column_stack([np.ones(len(x)), (x-center)/sd])
    X = z[train]
    response = y[train]

    def objective(w):
        score = X @ w
        cost = np.logaddexp(0, score*(1-2*response)).sum(dtype=np.longdouble)
        cost += .5 * np.dot(w[1:], w[1:])
        grad = X.T @ (expit(score) - response)
        grad[1:] += w[1:]
        return cost, grad

    fit = minimize(objective, np.zeros(z.shape[1]), jac=True, method='BFGS',
                   options={'gtol': 1e-9, 'maxiter': 400})
    if fit.status == 2 and np.linalg.norm(fit.jac, np.inf) <= 1e-5:
        # Certify the original first-order criterion without another parameter update.
        repeat = minimize(objective, fit.x, jac=True, method='BFGS',
                          options={'gtol': 1e-5, 'maxiter': 1})
        if repeat.nit or not np.array_equal(repeat.x, fit.x):
            raise ArithmeticError('Uncertified stationary point')
        fit = repeat
    if (not fit.success or not np.isfinite(fit.fun)
            or not np.all(np.isfinite(fit.jac)) or np.linalg.norm(fit.jac, np.inf) > 1e-5):
        raise ArithmeticError(fit.message)
    # Accept first-order convergence even if the BFGS line search hit roundoff.
    return z[~train] @ fit.x


def summarize(out, key, rows, loss):
    date, y = out['date'][rows], out['y'][rows]
    days = np.unique(date)
    groups = [date == day for day in days]
    counts = np.array([[g.sum(), y[g].sum(), len(set(out['rec'][rows][g]))] for g in groups])
    scores = np.stack([loss[g].mean(0) for g in groups])
    gains = scores - scores[:, 2:3]
    avg = gains.mean(0)
    pooled = loss.mean(0)
    width = t.ppf(.975, len(days)-1) * gains.std(axis=0, ddof=1) / np.sqrt(len(days))
    fields = dict(days=days, counts=counts, scores=scores, gains=gains,
                  mean=scores.mean(0), pooled=pooled, poolgain=pooled-pooled[2],
                  gain=avg, ci=np.stack([avg-width, avg+width]),
                  deletion=(gains.sum(0)-gains)/(len(days)-1))
    out.update({key+'_'+name: v for name, v in fields.items()})

def evaluate(d):
    date = d['date']
    keep = [date > 0, date <= 20150331, date != 20150302, (date <= 20150331) & (date != 20150302)]
    models = [d['base']] + [np.c_[d['base'], d[name]] for name in ('sorted', 'a', 'donor', 'rank')]
    for group, selection in zip(GROUPS, keep):
        for matched in [False, True]:
            rows = np.flatnonzero(selection & d['matched'] if matched else selection)
            key = group + ('_match' if matched else '')
            y = d['y'][rows]
            logits = np.full((len(rows), 5 if matched else 3), np.nan)
            for test in np.unique(date[rows]):
                train = date[rows] != test
                for m in range(logits.shape[1]):
                    logits[~train, m] = fit(models[m][rows], y, train)
            pred = expit(logits)
            loss = np.stack([(pred-y[:, None])**2, np.logaddexp(0, logits*(1-2*y[:, None]))], axis=-1)
            d[key+'_rows'], d[key+'_pred'], d[key+'_loss'] = rows, pred, loss
            summarize(d, key, rows, loss)
            if matched:
                for value, tag in ((True, '_changed'), (False, '_preserved')):
                    part = d['change'][rows] == value
                    summarize(d, key+tag, rows[part], loss[part])
        d[group+'_tests'] = np.array([
            np.all(d[group+'_gain'][:2, 0] >= .003),
            np.all(d[group+'_deletion'][:, :2, 0] > 0),
            d[group+'_match_gain'][3, 0] > 0,
            np.all(d[group+'_gain'][:2, 0] >= .005)])
    d['misses'] = np.lexsort((d['ids'][:, 1], -d['all13_loss'][:, 2, 0]))[:3]

def contrast(scores):
    return np.stack([scores[..., i, :] - scores[..., j, :] for i, j in PAIRS], axis=-2)


def appendix(days, y, rows, pred):
    date = days[rows]
    labels = y[rows, None]
    clipped = np.clip(pred, 1e-15, 1-1e-15)
    ll = -np.where(labels == 1, np.log(clipped), np.log1p(-clipped))
    loss = np.stack(((labels-pred)**2, ll), axis=2)
    unique = np.unique(date)
    masks = [date == d for d in unique]
    counts = np.array([[m.sum(), labels[m].sum()] for m in masks])
    scores = np.stack([loss[m].mean(0) for m in masks])
    delta = contrast(scores)
    equal, pooled = scores.mean(0), loss.mean(0)
    gain, poolgain = delta.mean(0), contrast(pooled)
    k = len(masks)
    half = t.ppf(.975, k-1)*delta.std(0, ddof=1)/np.sqrt(k)
    deletion = (delta.sum(0)-delta)/(k-1)
    residual = np.max([np.max(abs(c[..., 1, :] - (c[..., 2, :] + c[..., 0, :])))
                       for c in (delta, gain, poolgain, deletion)])
    assert residual <= 64*np.finfo(float).eps
    return dict(rows=rows, pred=pred, days=unique, counts=counts, loss=loss, scores=scores,
                delta=delta, equal=equal, pooled=pooled, gain=gain, poolgain=poolgain,
                ci=np.stack([gain-half, gain+half]), wins=(delta>0).sum(0),
                deletion=deletion, residual=residual)

def refit(days, y, designs):
    logits = np.full((len(days), len(designs)), np.nan)
    for day in np.unique(days):
        test = days == day
        for j, x in enumerate(designs):
            logits[test, j] = fit(x, y, ~test)
    if not np.isfinite(logits).all():
        raise ArithmeticError('Incomplete fold')
    return logits


def release(d, raw):
    """The end-of-row check is retrospective, never a predictor."""
    keep = d['date'] != 20140416
    assert np.array_equal(~keep, np.char.startswith(d['rec'], 'sw106a'))
    screens = {'106': keep}
    for margin in [0, 30]:
        def rejected(cap):
            result = set()
            for i, row in raw.items():
                tag = row[0][:6]
                if tag in FLAGS:
                    end = tick(row[-1])+sum(map(tick, row[3:3+min(cap, int(row[1])-1)]))
                    if end >= (FLAGS[tag]-margin)*U:
                        result.add(i)
            return result

        exclude = rejected(28)
        assert exclude == rejected(3)
        assert {raw[n][0][:6] for n in exclude} == {'sw106a'}
        rebuilt = build(raw, exclude)
        mask = ~np.isin(d['ids'][:, :2], list(exclude)).any(axis=1)
        for k in rebuilt:
            if k != 'reason':
                np.testing.assert_array_equal(rebuilt[k], d[k][mask])
        screens['flag'+str(margin)] = mask
        d['raw'+str(margin)] = np.array(sorted(exclude))
    return screens


def sensitivity(d, screens):
    # Cycle 2 columns B,S,O. Reset the scaler in each refitted fold.
    B = d['base']
    models = [B, np.c_[B, d['sorted']], np.c_[B, d['a']]]
    for label, mask in screens.items():
        rows = np.flatnonzero(mask)
        y = d['y'][rows]
        for mode in ['eval', 'refit']:
            key = mode+label
            p, loss = d['all13_pred'][mask], d['all13_loss'][mask]
            if mode == 'refit':
                z = refit(d['date'][rows], y, [x[rows] for x in models])
                p = expit(z)
                loss = np.stack(((p-y[:, None])**2, np.logaddexp(0, z*(1-2*y[:, None]))), axis=2)
            d[key+'_rows'], d[key+'_pred'], d[key+'_loss'] = rows, p, loss
            summarize(d, key, rows, loss)

    # 5B columns B,O,S,D,T. Only t0-available donor data change representation.
    ix = np.flatnonzero(d['matched'])
    days, y = d['date'][ix], d['y'][ix]
    x = [B[ix]] + [np.c_[B[ix], z[ix]] for z in
                   (d['a'], d['sorted'], d['donor'], np.sort(d['donor']))]
    fresh = expit(refit(days, y, x))
    ref = d['all13_match_pred'][:, [0, 2, 1, 3]]
    diff = np.max(abs(fresh[:, :4]-ref), 0)
    assert diff.max() <= 1e-6
    a = dict(ix=ix, ids=d['ids'][ix], dates=days, y=y, fresh=fresh, archive_diff=diff)
    a.update({f'x{i}': v for i, v in enumerate(x)})
    drop = np.isin(days, [20150401, 20150407, 20160424])

    def views(mask, offset, frozen=None):
        all_rows = np.flatnonzero(mask)
        reduced = np.flatnonzero(mask & ~drop)

        def predict(rows, v):
            if frozen is not None:
                return frozen[v][1][mask[frozen[v][0]]]
            if offset == 0 and v == 0:
                return np.c_[ref, fresh[:, 4]]
            return expit(refit(days[rows], y[rows], [z[rows] for z in x]))

        p = predict(all_rows, 0)
        trio = [(all_rows, p), (reduced, predict(reduced, 1)), (reduced, p[~drop[all_rows]])]
        for j, (rows, pred) in enumerate(trio):
            result = appendix(days, y, rows, pred)
            a.update({f'v{offset+j}_{k}': val for k, val in result.items()})
        return trio

    initial = views(np.ones(len(ix), bool), 0)
    for j, mask in enumerate(screens.values()):
        views(mask[ix], 3+6*j, initial)
        views(mask[ix], 6+6*j)
    for i in range(3):
        np.testing.assert_allclose(a[f'v{i+3}_gain'], a[f'v{i}_deletion'][0], atol=1e-14, rtol=0)
    d.update({'app_'+k: val for k, val in a.items()})

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('csv', type=Path)
    parser.add_argument('out', type=Path)
    args = parser.parse_args()
    if not __debug__ or args.out.suffix != '.npz':
        parser.error('Use assertions and an .npz output')
    if hashlib.sha256(args.csv.read_bytes()).hexdigest() != SHA:
        raise ValueError('Wrong S01 release')
    with args.csv.open(newline='') as stream:
        reader = csv.reader(stream)
        next(reader)
        raw = dict(enumerate(reader, 2))
    d = build(raw)
    hidden = {i: [r[0], str(min(4, int(r[1]))), '', *r[3:6], *(['']*(len(r)-8)), *r[-2:]]
              for i, r in raw.items()}
    for k, v in build(hidden).items():
        np.testing.assert_array_equal(v, d[k])
    masks = release(d, raw)
    d['y'] = np.array([int(int(raw[i][1]) >= 7) for i in d['ids'][:, 1]])
    dev = d['date'] <= 20150331
    assert (len(dev), dev.sum(), len(set(d['rec'])), len(set(d['date']))) == (964, 783, 81, 13)
    assert (d['matched'].sum(), d['matched'][dev].sum(), d['change'].sum()) == (799, 655, 280)
    assert d['change'][dev].sum() == 227
    evaluate(d)
    sensitivity(d, masks)
    for k, value in d.items():
        if np.asarray(value).dtype.kind == 'f' and not np.isfinite(value).all():
            raise ArithmeticError(k)
    with args.out.open('xb') as stream:
        np.savez_compressed(stream, **d)
    print('Prefix masking passed. Source dispositions', Counter(d['reason'].tolist()))
    print('Shared A/B codas', len(set(d['ids'][:, 0]) & set(d['ids'][:, 1])))
    print('Donor multiplicities', Counter(Counter(d['app_ids'][:, 2]).values()))
    print('Rank changes', d['change'].sum(), 'of', d['matched'].sum())
    for key in (*GROUPS, 'eval106', 'refit106', 'refitflag0', 'refitflag30'):
        print(key, 'N, Y and B-O, S-O Brier', d[key+'_counts'].sum(0)[:2], d[key+'_gain'][:2, 0])
    for v in range(21):
        print('5B', v, 'N, Y and T-S Brier, log', d[f'app_v{v}_counts'].sum(0), d[f'app_v{v}_gain'][0])


if __name__ == '__main__':
    main()
