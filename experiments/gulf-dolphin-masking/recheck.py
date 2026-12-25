"""Second reader's count for T-2833, written from the text of plan.md (commit 2516def44)
before opening gulf.py, masking.py, after.py or check.py, but with the committed outputs already seen.
The attacks at the end were chosen after the score; 5 and 6 were added after a first run and after reading the programs. Standard library and NumPy.
usage: python3 -I recheck.py gulf-5min.csv.xz
"""
import sys, lzma, csv, datetime as dt
import numpy as np

EPOCH = dt.date(2010, 5, 1).toordinal()
DAYS = dt.date(2017, 12, 31).toordinal() - EPOCH + 1
N = DAYS * 288

def load(path):
    out = {}
    with lzma.open(path, 'rt') as f:
        rows = csv.reader(f); next(rows)
        for r in rows:
            a = out.setdefault(r[0], {}).setdefault(r[2], np.full(N, np.nan))
            d = (dt.date.fromisoformat(r[1]).toordinal() - EPOCH) * 288
            a[d:d + 288] = [float(x) if x else np.nan for x in r[3:291]]
    return out

def visits(data, tie):
    """One record per scored visit: per dolphin piece the whale count, clicks, usual share; and the sides."""
    tally = dict(visits=0, cut=0, long=0, few=0, scored=0); recs = []
    for site in ('MC', 'GC', 'DT'):
        kinds = data[site]; whale = kinds['sperm']
        dol = np.zeros(N); rec = ~np.isnan(whale)
        for k, v in kinds.items():
            if k != 'sperm':
                rec &= ~np.isnan(v); dol += np.nan_to_num(v)
        at = np.flatnonzero(dol > 0)
        for g in np.split(at, np.flatnonzero(np.diff(at) > 12) + 1):
            tally['visits'] += 1
            a, b = g[0], g[-1]
            if a < 12 or b + 12 >= N or not rec[a-12:b+13].all(): tally['cut'] += 1; continue
            if b - a + 1 > 36: tally['long'] += 1; continue
            days = []
            for k in range(1, 31):
                for s in ((-1, 1) if tie == 'earlier' else (1, -1)):
                    lo, hi = a - 12 + s*k*288, b + 13 + s*k*288
                    if len(days) < 10 and lo >= 0 and hi <= N and rec[lo:hi].all() and not (dol[lo:hi] > 0).any():
                        days.append(s*k*288)
            if len(days) < 3: tally['few'] += 1; continue
            tally['scored'] += 1
            side = np.r_[a-7:a-1, b+2:b+8]; off = np.array(days)[:, None]
            gaps = np.setdiff1d(np.arange(a, b+1), g)
            recs.append(dict(site=site, week=(a//288)//7, start=a, g=g, gaps=gaps, dol=dol[g], w=whale[g], wg=whale[gaps],
                 sw=whale[side], uw=whale[g+off], ug=whale[gaps+off], us=whale[side+off],
                 kinds={k: np.nan_to_num(v[g]) for k, v in kinds.items() if k != 'sperm'}))
    return recs, tally

def terms(recs, pick=None, least=1, gaps=False):
    """seen, expected from sides, usual seen, usual expected from sides, for each visit"""
    T = np.zeros((len(recs), 4))
    for i, r in enumerate(recs):
        w, u = (r['wg'], r['ug']) if gaps else (r['w'], r['uw'])
        m = np.ones(len(w), bool) if pick is None else pick(r)
        n = m.sum()
        if n: T[i] = ((w[m] >= least).sum(), n*(r['sw'] >= least).mean(),
                      (u[:, m] >= least).sum()/len(u), n*(r['us'] >= least).mean())
    return T

def loss(s): return 1 - (s[..., 0]/s[..., 1])/(s[..., 2]/s[..., 3])

def show(name, recs, T, seed=2833, B=4000):
    wk = np.array([r['week'] for r in recs]); u, j = np.unique(wk, return_inverse=True)
    W = np.zeros((len(u), 4)); np.add.at(W, j, T)
    s = T.sum(0)
    rng = np.random.default_rng(seed)
    b = loss(rng.multinomial(len(u), np.full(len(u), 1/len(u)), B) @ W)
    lo, hi = np.nanpercentile(b, [2.5, 97.5])
    print(f'{name:58s}{loss(s):+.3f}  {lo:+.3f} to {hi:+.3f}   seen {s[0]:6.0f}, expected {s[1]*s[2]/s[3]:7.0f}')
    return loss(s), b

def main(path):
    data = load(path)
    for tie in ('earlier', 'later'):
        recs, tally = visits(data, tie)
        print('equal distance: the', tie, 'day first', tally, 'weeks', len({r['week'] for r in recs}), 'dolphin pieces', sum(len(r['g']) for r in recs))
        show('all dolphin pieces', recs, terms(recs))
    recs, tally = visits(data, 'earlier')
    print()
    bins = (('under 200', 1, 200), ('200 to 999', 200, 1000), ('1,000 or more', 1000, 1e12))
    for n, a, b in bins:
        show(n, recs, terms(recs, lambda r: (r['dol'] >= a) & (r['dol'] < b)))
    show('quiet pieces inside visits', recs, terms(recs, gaps=True))
    for s in ('MC', 'GC', 'DT'):
        q = [r for r in recs if r['site'] == s]; show(s, q, terms(q))
        for n, a, b in bins: show(f'  {s} {n}', q, terms(q, lambda r: (r['dol'] >= a) & (r['dol'] < b)))
    q = [r for r in recs if r['site'] != 'MC']; show('without MC', q, terms(q))
    for k in ('stenella', 'risso', 'pilot'):
        for s in ('MC', 'GC', 'DT'):
            if k == 'pilot' and s != 'MC': continue
            q = [r for r in recs if r['site'] == s]
            show(f'only {k}, {s}', q, terms(q, lambda r: (r['kinds'][k] > 0) & (r['dol'] == r['kinds'][k])))
    print('\nAttack 1: could false whale entries made by dolphins fill the holes? Raise the least number of whale clicks')
    for least in (2, 5, 10, 20, 50, 100, 200):
        show(f'all, {least} or more whale clicks', recs, terms(recs, least=least))
    for least in (10, 50, 100):
        show(f'1,000 or more dolphin clicks, {least} or more whale clicks', recs, terms(recs, lambda r: r['dol'] >= 1000, least))
    print('\nAttack 2: one date or season carrying it')
    T = terms(recs); yr = np.array([(dt.date.fromordinal(EPOCH + int(r['start'])//288)).year for r in recs])
    for y in sorted(set(yr)): q = [r for r, k in zip(recs, yr) if k == y]; show(str(y), q, T[yr == y])
    wk = np.array([r['week'] for r in recs]); lv = []
    for w in np.unique(wk): lv.append(loss(T[wk != w].sum(0)))
    print('leaving out one week moves the loss between %+.3f and %+.3f' % (min(lv), max(lv)))
    print('\nAttack 3: recorders weighted equally; and against each other')
    ls = {s: show('x'+s, q, terms(q)) for s in ('MC', 'GC', 'DT') for q in [[r for r in recs if r['site'] == s]]}
    print('mean of the three recorders %+.3f' % np.mean([v[0] for v in ls.values()]),
          ' MC minus DT %+.3f, range %+.3f to %+.3f' % (ls['MC'][0]-ls['DT'][0], *np.percentile(ls['MC'][1]-np.random.default_rng(1).permutation(ls['DT'][1]), [2.5, 97.5])))
    print('\nAttack 4: only visits with a whale on both sides (first and last piece beside), dolphin pieces that hold one')
    for s in ('MC', 'GC', 'DT', 'all'):
        q = [r for r in recs if s in (r['site'], 'all')]
        a = b = c = d = 0
        for r in q:
            if (r['sw'][:6] > 0).any() and (r['sw'][6:] > 0).any(): a += (r['w'] > 0).sum(); b += len(r['w'])
            for x, y in zip(r['uw'], r['us']):
                if (y[:6] > 0).any() and (y[6:] > 0).any(): c += (x > 0).sum()/len(r['us']); d += len(x)/len(r['us'])
        print(f'{s:4s} real {a}/{b} = {a/b:.3f}   usual days {c:.0f}/{d:.0f} = {c/d:.3f}   loss {1-(a/b)/(c/d):+.3f}')

    print('\nAttack 5: a usual day put in place of each visit, 300 sets. Real loss, scatter of the made-up losses, share of sets at least as far out')
    rng = np.random.default_rng(3); site = np.array([r['site'] for r in recs]); out = {}
    every = (('all', 1, 1e12),) + bins
    pick = lambda a, b: (lambda r: (r['dol'] >= a) & (r['dol'] < b))
    for k in range(301):
        now = recs
        if k:
            now = []
            for r in recs:
                i = rng.integers(len(r['uw'])); o = np.arange(len(r['uw'])) != i
                now.append(dict(r, w=r['uw'][i], sw=r['us'][i], uw=r['uw'][o], us=r['us'][o]))
        for n, a, b in every:
            T = terms(now, pick(a, b))
            for s in ('MC', 'GC', 'DT'): out.setdefault((s, n), []).append(loss(T[site == s].sum(0)))
    for (s, n), v in out.items():
        v = np.array(v); m = v[1:].mean()
        print(f'{s} {n:15s}{v[0]:+.3f}   scatter {v[1:].std():.3f}   share {(abs(v[1:]-m) >= abs(v[0]-m)).mean():.3f}')
    print('\nAttack 6: Mississippi Canyon by dolphin clicks and by least number of whale clicks')
    q = [r for r in recs if r['site'] == 'MC']
    for least in (1, 10, 50):
        for n, a, b in bins: show(f'MC, dolphin clicks {n}, whale clicks {least} or more', q, terms(q, pick(a, b), least))
    q = [r for r in recs if r['site'] == 'DT' and r['start']//288 >= 245]; show('DT without 2010', q, terms(q))

if __name__ == '__main__': main(sys.argv[1])
