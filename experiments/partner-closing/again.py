"""Written after the review of #4414. What changes with other rules? Uses the trials, weights and scores of grow.py as they are.
S19A=TABLE uv run --no-project --with pandas --with scipy --with numpy python experiments/partner-closing/again.py observed | made-up [N]
observed: signs by date, calls in several exchanges, caller numbers by Bout, other samples. made-up: five ways to break the true pairs, N studies each (400)."""
import inspect, itertools, os, sys
from collections import Counter
from grow import *
q = dominica(DAY); T = Test(q); o = T.o; L, Sh = feats(q); MEASURES = ('tempo', L, CLIP), ('shape', Sh, 2.)
S = {k: np.array(list(itertools.product((1, -1), repeat=k))) for k in range(5, 13)}
def by_date(T, y, k):
    """share of all sign assignments, one sign for each date, that reach the observed closing"""
    c = pd.Series(T.W[k][0][0] * y).groupby(T.o.Tag.to_numpy()).sum().to_numpy(); return (S[len(c)] @ c >= c.sum() - 1e-12).mean()
class On(Test):
    """the same test on another list of pairs"""
    def __init__(s, o):
        s.q = q; s.o = o = o.reset_index(drop=True); s.j, s.i, s.own = o.j.to_numpy(), o.i.to_numpy(), o.own.to_numpy(); s.hown = s.own >= 0; m = list(o.moved); s.hmov = np.array([len(v) > 0 for v in m])
        s.mj = np.repeat(np.arange(len(o)), [len(v) for v in m]); s.mi = np.concatenate(m).astype(int); s.mn = np.maximum(1, np.bincount(s.mj, minlength=len(o)))
        s.W = [weights(o, k) for k in (np.ones(len(o), bool), s.hown, s.hmov, s.hown & s.hmov)]; s.ex = o.ex.to_numpy(); s.F = np.random.default_rng(7).choice([-1., 1.], (4000, s.ex.max() + 1))
def show(T, title):
    print(f'\n{title}: {len(T.o)} pairs, {T.o.ex.nunique()} exchanges, {T.o.Tag.nunique()} days; number 3 has {T.hmov.sum()} pairs')
    for name, X, clip in MEASURES:
        ok, r = T.verdict(X, clip); y = T.ys(X, clip)[3]
        for k in range(3): print(f'  {name} {k + 1}  {r[k]["v"]:+.4f} ({r[k]["lo"]:+.3f} to {r[k]["hi"]:+.3f})  p, a sign for each exchange {r[k]["p"]:.3f}, for each date {by_date(T, y[k], k):.4f}' + ('' if r[k]['stays'] else '  sign changes without one day'))
        print(f'  {name}: ' + ('passes' if ok else 'does not pass'))
def observed():
    show(T, 'As planned')
    n = Counter(k for _, g in o.groupby('ex') for k in set(g.j) | set(g.i)); d = -T.ys(L)[0]; sl = np.array([np.polyfit(g.u, d[g.index], 1)[0] for _, g in o.groupby('ex')])
    print(f'\ncalls in more than one exchange {sum(v > 1 for v in n.values())} of {len(n)}, repeats as second call {o.j.duplicated().sum()}')
    print('tempo distance falls, rises, stays in', (sl > 1e-9).sum(), (sl < -1e-9).sum(), (abs(sl) <= 1e-9).sum(), 'exchanges')
    x = pd.read_csv(os.environ['S19A'], encoding='utf-8-sig', low_memory=False).drop_duplicates(['Tag', 'TsTo']); x['s'] = x.TsTo.astype(float)
    B = q[['Tag', 's']].merge(x[['Tag', 's', 'Bout']], on=['Tag', 's'], how='left').Bout.to_numpy().astype(int); first = (o.Tag == 'sw061b').to_numpy()
    other = np.array([(B[m] != B[i]).mean() if len(m) else np.nan for m, i in zip(o.moved, o.i)])
    print(f'sw061b, number 3: comparison calls from another Bout {np.nanmean(other[first]):.1%} (mean over pairs), {sum((B[m] != B[i]).sum() for m, i, f in zip(o.moved, o.i, first) if f) / sum(len(m) for m, f in zip(o.moved, first) if f):.1%} (all calls), in {(other[first] > 0).sum()} of {T.hmov[first].sum()} pairs')
    for title, use in (('Number 3 inside one Bout on sw061b', first), ('Number 3 inside one Bout on every tag', first | True)):
        z = o.copy(); z['moved'] = [m if not f else m[B[m] == B[i]] if (B[m] == B[i]).sum() > 2 else m[:0] for m, i, f in zip(o.moved, o.i, use)]; show(On(z), title)
    w = q.who.to_numpy().astype(int)
    for title, use in (('Caller numbers from 2 up renewed in each Bout of sw061b', (q.Tag == 'sw061b').to_numpy()), ('Caller numbers from 2 up renewed in each Bout of every tag', w > 0)):
        z = q.copy(); z['who'] = np.where(use & (w != 1), w * 1000 + B, w); show(Test(z), title)
    j, i = o.j.to_numpy(), o.i.to_numpy(); gap = q.s.to_numpy()[j] - q.e.to_numpy()[i]
    show(On(o[gap >= .5]), 'Without calls that start less than .5 s after the other ended'); show(On(o[(w[j] == 1) | (w[i] == 1)]), 'Only pairs with whale 1, the wearer')
    print('\nOther readings of the plan')
    def read(old, new):
        code = inspect.getsource(trials); assert old in code; space = dict(globals(), TALK=talks()); exec(code.replace(old, new), space); return space['trials'](q)
    z = read('S-S[r.i]', 'S-S[r.j]'); print('  number 3, 1 to 10 minutes counted from the scored call and not from the call before it: list used or not changes in', sum((len(a) > 0) != (len(b) > 0) for a, b in zip(z.moved, o.moved)), 'pairs')
    z = read('np.cumsum(np.r_[True,s[1:]-np.maximum.accumulate(e)[:-1]>GAP])', 'TALK[ix]'); print('  20 s of silence of the whole tag and not of the two whales:', len(z), 'pairs', z.ex.nunique(), 'exchanges')
    n = np.minimum(o.Tag.value_counts(), CAP)
    for name, X, clip in MEASURES:
        for k in (1, 2):
            D = T.one(T.ys(X, clip)[3][k], k); use = np.minimum(o.Tag[(T.hown, T.hmov)[k - 1]].value_counts(), CAP); c = pd.Series(T.W[k][0][0] * T.ys(X, clip)[3][k]).groupby(o.Tag.to_numpy()).sum().reindex(T.W[k][1]); use = use[c.index]; c = c * use.sum() / use; w = n[c.index]
            print(f'  {name} {k + 1}, days weighted by all their pairs: {(c * w).sum() / w.sum():+.4f}, without one day at least {min((c * w).drop(t).sum() / w.drop(t).sum() for t in c.index):+.4f}')
def talks():
    """number of the conversation: a new one after 20 s in which no whale of the tag is heard"""
    s, e, tag = q.s.to_numpy(), q.e.to_numpy(), q.Tag.to_numpy(); return np.cumsum([True] + [tag[k] != tag[k - 1] or s[k] - e[:k][tag[:k] == tag[k]].max() > GAP for k in range(1, len(q))])
def made_up(N):
    talk = talks()
    key = [q.Tag, q.who, q.type, q.nClicks]; day = list(q.groupby(key).indices.values()); inside = list(q.groupby(key + [talk]).indices.values()); true = set(zip(o.i, o.j)); real = {n: [r['v'] for r in T.verdict(X, c)[1][:3]] for n, X, c in MEASURES}
    def moved(way, rng):
        P = np.arange(len(q))
        for ix in inside if way == 'round inside the conversation' else day:
            n = len(ix)
            if way == 'round inside the conversation': P[ix] = np.roll(ix, rng.integers(1, n)) if n > 1 else ix
            elif n > 6:
                k = rng.integers(3, n - 2) if way == 'round by any number of calls' else rng.integers(3, max(4, min(9, n - 2)))
                P[ix] = np.roll(ix, {'3 to 8 calls earlier, as planned': 1, '3 to 8 calls later': -1, '3 to 8 calls, either way': rng.choice((-1, 1))}.get(way, 1) * k)
            elif n > 1: P[ix] = rng.permutation(ix)
        return P
    for way in ('3 to 8 calls earlier, as planned', '3 to 8 calls later', '3 to 8 calls, either way', 'round by any number of calls', 'round inside the conversation'):
        for c in (0, .33, .5, .7):
            rng = np.random.default_rng(1); K = []; R = {'tempo': [], 'shape': []}
            for _ in range(N):
                P = moved(way, rng); K.append(sum((P[i], P[j]) in true for i, j in zip(o.i, o.j)))
                for name, X, clip in MEASURES:
                    Y = grow(T, X[P], c, rng) if c else X[P]; ok, r = T.verdict(Y, clip); y = T.ys(Y, clip)[3]; g = [by_date(T, y[k], k) for k in range(3)]
                    R[name].append([ok, all(v < .05 for v in g) and all(z['v'] > 0 and z['stays'] for z in r[:3])] + [z['p'] < .05 for z in r[:3]] + [z['v'] for z in r[:3]])
            if not c: print(f'\n{way}: true pairs still together in a study, fewest {min(K)}, middle {np.median(K):.0f}, most {max(K)} of {len(o)}')
            for name, A in R.items():
                A = np.array(A, float); m = A.mean(0); f = lambda v: ' '.join(f'{x:+.3f}' for x in v)
                print(f'  {name}, closing by {c}: ' + (f'middle of the three numbers {f(np.median(A[:, 5:], 0))}, p < .05 alone {m[2]:.1%} {m[3]:.1%} {m[4]:.1%}, as large as observed {" ".join(f"{(A[:, 5 + k] >= real[name][k]).mean():.1%}" for k in range(3))}, ' if not c else '') + f'all three pass {m[0]:.1%}, with signs by date {m[1]:.1%}', flush=True)
if __name__ == '__main__': observed() if sys.argv[1] == 'observed' else made_up(int(sys.argv[2]) if len(sys.argv) > 2 else 400)
