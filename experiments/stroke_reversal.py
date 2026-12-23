"""T-414. Frozen S160W forecast. Pass the S160W directory and an external audit path."""
import argparse
import gzip
import hashlib
import io
from datetime import UTC, datetime
from pathlib import Path

import numpy as np
from scipy.optimize import minimize
from scipy.special import expit
from scipy.stats import binom, t

PAIRS = [('241a', '241b'), ('244a', '245a'), ('255b', '255c'), ('259a', '259b')]
MODELS = ('Simple', 'Simple+X', 'Strong', 'Full')
SHIFTS = 499


def read_source(folder):
    """Read the XDR subset used by this exact R workspace. No R code runs."""
    manifest = Path(__file__).with_name('stroke-reversal.sha256')
    for line in manifest.read_text().splitlines():
        digest, name = line.split()
        if hashlib.sha256((folder / name).read_bytes()).hexdigest() != digest:
            raise ValueError(f'Wrong release of {name}')
    f = io.BytesIO(gzip.decompress((folder / 'Supplementary_data.Rdata').read_bytes()))
    if f.read(7) != b'RDX3\nX\n':
        raise ValueError('Expected R XDR v3')
    symbols = [None]

    def integer():
        return int.from_bytes(f.read(4), 'big')

    def item():
        flags = integer()
        kind = flags & 255
        if kind == 254:  # end of a tagged pair list
            return {}
        if kind == 255:
            return symbols[flags >> 8]
        if kind == 1:
            symbols.append(item())
            return symbols[-1]
        if kind == 2:
            name, value = item(), item()
            return {name: value, **item()}
        n = integer()
        if kind == 9:
            return f.read(n).decode()
        if kind in (10, 13, 14):
            size = 8 if kind == 14 else 4
            values = np.frombuffer(f.read(n * size), '>f8' if size == 8 else '>i4')
        elif kind in (16, 19):
            values = [item() for _ in range(n)]
        else:
            raise ValueError(f'Unrecognized R type {kind}')
        attrs = item() if flags & 512 else {}
        if 'levels' in attrs:
            return np.array(attrs['levels'])[values - 1]
        if 'names' in attrs:
            return dict(zip(attrs['names'], values, strict=True))
        return values

    f.read(12)  # serialization and writer/reader versions
    f.read(integer())  # encoding
    obj = item()
    m = obj['mtab']
    ticks = np.rint(m['datetime'] * 10).astype(np.int64)
    s, d, b = m['fluken'], m['depth_first'], m['BUZZ_pres']
    valid = (obj['fitBool_baseline'] == 1) & np.isfinite(s) & np.isfinite(d) & np.isin(b, [0, 1])
    result = {}
    for pair in PAIRS:
        for name in pair:
            tag = m['ind'] == 'sw19_' + name
            assert tag.any() and np.all(np.diff(ticks[tag]) == 600)
            result[name] = tuple(v[tag] for v in (ticks, s, d, b, valid))
    return result


def design(tags):
    """Join on interval ends, keep the full clocks until after rotating cues."""
    rows, controls, counts, runs = [], [], [], []
    for pair, names in enumerate(PAIRS):
        for direction, (a, b) in enumerate((names, names[::-1])):
            at, ast, ad, az, av = tags[a]
            bt, bst, bd, bz, bv = tags[b]
            j = np.searchsorted(at, bt - 1200, side='right') - 1
            i = np.flatnonzero((j >= 2) & (j + 3 < len(at)) & (np.arange(len(bt)) >= 2))
            j = j[i]
            ok = (bt[i] - at[j] < 1800) & (at[j+3] > bt[i])
            for k in range(-2, 4):
                ok &= av[j+k]
                if k <= 0:
                    ok &= bv[i+k]
            i, j = i[ok], j[ok]
            runs.extend(len(r) for r in np.split(i, np.flatnonzero(np.diff(i) != 1) + 1))
            delta = bst[i-1] - bst[i-2]
            y = delta * (bst[i] - bst[i-1]) < 0
            counts.append([len(bt), len(i), np.count_nonzero(delta)])
            rows.append(np.column_stack((
                np.full(len(i), pair), np.full(len(i), 2*pair + direction),
                bt[i], at[j], bst[i], y,
                bst[i-2], bst[i-1], delta, abs(delta), np.sign(delta),
                bd[i-1], bd[i-1] - bd[i-2], bz[i-2], bz[i-1],
                ast[j-2], ast[j-1], ast[j-1] > 0, ad[j-1], ad[j-1] - ad[j-2],
                az[j-2], az[j-1], (bt[i] - at[j] - 600) / 10)))
            controls.append(np.array([az[j], az[j+1], az[j+3]]))
    data = np.vstack(rows)
    cues = np.hstack(controls)
    rng = np.random.Generator(np.random.PCG64(20261221))
    rotated = np.empty((SHIFTS, len(data)))
    assert min(runs) > 1
    segments = np.split(cues[0], np.cumsum(runs)[:-1])
    for draw in rotated:
        draw[:] = np.concatenate([np.roll(x, rng.integers(1, len(x))) for x in segments])
    take = data[:, 8] != 0
    return data[take], np.vstack([cues, rotated])[:, take], np.array(counts), np.array(runs)


def ridge(features, y, train):
    x = features[train]
    scale = x.std(axis=0)
    z = (features - x.mean(axis=0)) / np.where(scale == 0, 1., scale)
    z = np.column_stack([np.ones(len(z)), z])
    design, target = z[train], y[train]

    def objective(w):
        score = design @ w
        cost = np.logaddexp(0, score * (1 - 2*target)).sum() + .5 * (w[1:] @ w[1:])
        grad = design.T @ (expit(score) - target)
        grad[1:] += w[1:]
        return cost, grad

    fit = minimize(objective, np.zeros(z.shape[1]), jac=True, method='BFGS',
                   options={'gtol': 1e-8, 'maxiter': 250})
    if not np.isfinite(fit.fun) or np.max(abs(fit.jac)) > 1e-4:
        raise ArithmeticError(fit.message)
    return expit(z[~train] @ fit.x)


def forecast(data, cue):
    y, features = data[:, 5], data[:, 6:]
    sign = (features[:, 4] > 0).astype(int)
    group = 2*sign + cue.astype(int)
    predictions = np.empty((4, len(y)))
    for pair in range(4):
        train = data[:, 0] != pair

        def frequencies(key, default):
            hits = np.bincount(key[train], y[train], minlength=len(default))
            n = np.bincount(key[train], minlength=len(default))
            return np.divide(hits, n, out=default, where=n > 0)

        simple = frequencies(sign, np.full(2, np.nan))
        extra = frequencies(group, np.repeat(simple, 2))
        predictions[:, ~train] = [simple[sign[~train]], extra[group[~train]],
                                  ridge(features, y, train),
                                  ridge(np.column_stack([features, cue]), y, train)]
    return predictions


def evaluate(data, cues):
    y = data[:, 5]
    groups = [data[:, 0] == i for i in range(4)] + [data[:, 1] == j for j in range(8)]
    groups.append(np.ones(len(y), bool))
    rates = []
    for g in groups:
        positive, negative = (y[g & (cues[0] == x)] for x in (1, 0))
        rates.append([g.sum(), len(positive), positive.mean(), len(negative), negative.mean()])
    pred = np.array([forecast(data, cue) for cue in cues])
    scores = np.empty((len(cues), len(groups), 4, 2))
    for k, g in enumerate(groups):
        p = pred[:, :, g]
        scores[:, k, :, 0] = ((p - y[g])**2).mean(axis=-1)
        p = np.clip(p, 1e-12, 1 - 1e-12)
        scores[:, k, :, 1] = -np.log(np.where(y[g], p, 1-p)).mean(axis=-1)
    gains = scores[:, :, [0, 2], :] - scores[:, :, 3:4, :]
    avg = gains[:, :4].mean(axis=1)
    loo = (avg[:, None]*4 - gains[:, :4]) / 3
    half = t.ppf(.975, 3) * gains[0, :4].std(axis=0, ddof=1) / 2
    ci = np.stack([avg[0] - half, avg[0] + half])
    sign = binom.sf((gains[0, :4] > 0).sum(axis=0) - 1, 4, .5)
    null = avg[3:, :, 0]
    control = np.array([np.quantile(null, .95, axis=0),
                        (1 + (null >= avg[0, :, 0]).sum(axis=0)) / (SHIFTS + 1)])
    cued = np.flatnonzero(cues[0])
    misses = cued[np.argsort(-((pred[0, 3, cued] - y[cued])**2), kind='stable')[:3]]
    return dict(rates=np.array(rates), pred=pred, scores=scores, gains=gains, avg=avg,
                loo=loo, ci=ci, sign=sign, control=control, misses=misses)


def report(data, cues, counts, runs, result):
    np.set_printoptions(precision=9, suppress=True, linewidth=180)
    print('By direction: all, joint coverage, changed', counts, 'runs', runs)
    print('N n1 rate1 n0 rate0 | Brier/log loss for', *MODELS, '| gains vs Simple and Strong')
    labels = ['/'.join(p) for p in PAIRS] + ['->'.join(d) for p in PAIRS for d in (p, p[::-1])]
    for i, name in enumerate(labels + ['pooled']):
        print(name, result['rates'][i], result['scores'][0, i].ravel(), result['gains'][0, i].ravel())
    print('Rows Simple, Strong. Columns Brier, log loss.')
    for i, name in enumerate(['equal', 'later', 'future']):
        print(name, result['avg'][i])
    print('95% CI bounds', result['ci'], 'sign p', result['sign'])
    print('deletions', result['loo'][0], 'other three', result['loo'][0, 0])
    print('shift p95 and upper p, columns Simple and Strong', result['control'])
    for i in result['misses']:
        row = data[i]
        print('miss', labels[4 + int(row[1])], datetime.fromtimestamp(row[2]/10, UTC).isoformat(),
              'strokes', row[[6, 7, 4]], 'X/Y', cues[0, i], row[5], 'p', result['pred'][0, :, i],
              'error²', (result['pred'][0, 3, i] - row[5])**2)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('audit', type=Path)
    args = parser.parse_args()
    data, cues, counts, runs = design(read_source(args.source))
    results = evaluate(data, cues)
    np.savez(args.audit, data=data, cues=cues, counts=counts, runs=runs, **results)
    report(data, cues, counts, runs, results)
