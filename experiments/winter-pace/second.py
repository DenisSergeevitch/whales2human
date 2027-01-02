"""Second program for the same table, written by another agent of the same model from plan.md before it read winter.py.

  python3 second.py
"""
import csv, gzip, collections, datetime as dt, pathlib
import numpy as np
D = str(pathlib.Path(__file__).resolve().parent.parent / 'pace-hours-canada') + '/'
T0 = dt.datetime(2015, 1, 1)
LON = {'AMAR384': -53.27441, 'AMAR510': -53.27477}


def load(name, season='winter', stn='stn16'):
    """recordings: dict of arrays; one row per (deployment, hour)."""
    rec = collections.defaultdict(list)
    for r in csv.DictReader(gzip.open(D + name, 'rt')):
        if not r['recorder'].endswith('_' + stn):
            continue
        h = float(r['hour'])
        md = (T0 + dt.timedelta(hours=h)).strftime('%m%d')
        win = md >= '1115' or md <= '0516'
        if season == 'winter' and not win or season == 'summer' and win:
            continue
        s = float(r['spacing']) if r.get('spacing') else np.nan
        rec[r['recorder'], h].append((np.log(float(r['pace'])), np.log(s)))
    k = sorted(rec)
    dep = np.array([a for a, _ in k]); h = np.array([b for _, b in k])
    p = np.array([np.mean([x[0] for x in rec[q]]) for q in k])
    s = np.array([np.mean([x[1] for x in rec[q]]) for q in k])
    s2 = np.array([np.mean([x[1] ** 2 for x in rec[q]]) for q in k])
    n = np.array([len(rec[q]) for q in k])
    return dict(dep=dep, h=h, p=p, s=s, s2=s2, n=n)


def less(d, v, days=7.5, need=5):
    out = np.full(len(v), np.nan)
    for i in range(len(v)):
        m = (d['dep'] == d['dep'][i]) & (np.abs(d['h'] - d['h'][i]) <= days * 24 + 1e-9)
        m[i] = False
        if m.sum() >= need:
            out[i] = v[i] - v[m].mean()
    return out


def solar(d):
    lon = np.array([LON.get(x.split('_')[0], -53.2745) for x in d['dep']])
    return (d['h'] + lon / 15) % 24


def prep(d, **kw):
    y = less(d, d['p'], **kw)
    sol = solar(d)
    day = (sol >= 6) & (sol < 15); eve = sol >= 18
    ok = ~np.isnan(y)
    wk = np.array([f'{a}:{int(b // 168)}' for a, b in zip(d['dep'], d['h'])])
    return y, day & ok, eve & ok, wk, ok, sol


def boot(y, day, eve, wk, X=None, draws=4000, seed=0, allweeks=None):
    use = day | eve
    pool = np.unique(wk[use]) if allweeks is None else np.unique(wk[allweeks])
    ix = {w: i for i, w in enumerate(pool)}
    g = np.array([ix[w] for w in wk[use]])
    yy, dd = y[use], day[use].astype(float)
    cols = [np.ones(len(yy)), dd] + ([] if X is None else [x[use] for x in X])
    A = np.stack(cols, 1)
    k = A.shape[1]
    XX = np.zeros((len(pool), k, k)); XY = np.zeros((len(pool), k))
    np.add.at(XX, g, A[:, :, None] * A[:, None, :]); np.add.at(XY, g, A * yy[:, None])
    est = np.linalg.solve(XX.sum(0), XY.sum(0))[1]
    rng = np.random.default_rng(seed)
    w = rng.integers(0, len(pool), (draws, len(pool)))
    b = np.array([np.linalg.lstsq(XX[q].sum(0), XY[q].sum(0), rcond=None)[0][1] for q in w])
    return est, b


def pct(est, b):
    lo, hi = np.percentile(b, [2.5, 97.5])
    f = lambda x: 100 * (np.exp(x) - 1)
    return f'{f(est):+.1f}% ({f(lo):+.1f} to {f(hi):+.1f})'


if __name__ == '__main__':
    for nm in ('clean-trains.csv.gz', 'clear-trains.csv.gz'):
        d = load(nm)
        y, day, eve, wk, ok, sol = prep(d)
        print(nm, 'recordings', len(y), 'trains', d['n'].sum(), 'kept', ok.sum(), dict(collections.Counter(d['dep'])))
        print(' day', day.sum(), 'weeks', len(set(wk[day])), 'eve', eve.sum(), 'weeks', len(set(wk[eve])), 'sd', round(y[ok].std(), 3))
        e, b = boot(y, day, eve, wk); print(' plain', pct(e, b))
        e2, b2 = boot(y, day, eve, wk, allweeks=ok); print(' plain, drawing all kept weeks', pct(e2, b2))
        if 'clear' in nm:
            s = less(d, d['s'])
            for lab, q in (('mean of squares', d['s2']), ('square of mean', d['s'] ** 2)):
                e3, b3 = boot(y, day, eve, wk, X=[s, less(d, q)])
                print(' spacing fixed,', lab, pct(e3, b3), 'move', pct(e3 - e, b3 - b))
        for dep in np.unique(d['dep']):
            m = d['dep'] == dep
            if (eve & m).sum() > 2:
                print('  ', dep, (day & m).sum(), (eve & m).sum(), pct(*boot(y, day & m, eve & m, wk)))
