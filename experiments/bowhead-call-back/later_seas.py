"""Written AFTER the review: how much does a true answer raise the plain count, seen / due, if wrong places thin it out?
The seas of bowheads.py, unchanged, but the same sea is made with and without answers, so chance does not blur the difference.
  python3 -I later_seas.py KIND    base, 'bad places' or 'placed twice'; 98 made-up weeks at three sites, about 10 min a kind"""
import datetime as D, os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, bowheads as b
KIND = {'base': {}, 'bad places': dict(wide=.10, mid=.40, ghost=.14), 'placed twice': dict(doubles=.02)}; SHARE = (0, .10, .15, .20, .30); M = list(b.WINS).index('main'); L = list(b.WINS).index('long')
def seas(k, seed=5, years=14):
    """share of answers -> three sites of day counts. Every day has its own random numbers, the same for every share up to the step that adds the answers"""
    rng = np.random.default_rng([seed, 0]); dates = np.concatenate([D.date(2001 + a, 8, 18).toordinal() - 719163 + np.arange(49) for a in range(years)]); common = np.repeat(rng.normal(0, .5, years), 49) + rng.normal(0, .9, len(dates)); out = {f: [] for f in SHARE}
    for s in range(3):
        n = np.minimum(9000, 650 * np.exp(common + rng.normal(0, .7, len(dates))))
        for f in SHARE:
            R, N, B = [], [], []
            for d, m in zip(dates, n): a = b.made_day(m, {**b.BASE, **k, 'answers': f}, np.random.default_rng([seed, s, int(d)])); t = a[:, 0] + d * 86400.; R.append(b.day_counts(t, t - np.hypot(a[:, 1], a[:, 2]) / b.C, a[:, 1], a[:, 2])); N.append(len(t)); B.append(b.beat(t))
            out[f].append({**{q: np.array([z[q] for z in R]) for q in b.SHAPE}, 'day': dates, 'calls': np.array(N), 'beat': np.array(B)})
    return out
if __name__ == '__main__':
    S = seas(KIND[sys.argv[1]]); Q = {}
    for f in SHARE: Q[f] = b.combine([b.evaluate(r, W) for r, W in zip(S[f], b.draws(S[f], 500, np.random.default_rng(4)))])      # the same weeks are drawn for every share
    for f in SHARE: print(f'{sys.argv[1]:13s}+{f:4.0%}  seen/due 10-30 s {Q[f][0][0, M]:.3f}, 30-90 s {Q[f][0][0, L]:.3f} | rise at 10-30 s', b.ci(Q[f][0][:, M] - Q[0][0][:, M]), '| X', b.ci(Q[f][2][:, M]), flush=True)
