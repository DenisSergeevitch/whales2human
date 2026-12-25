"""Check by a second agent, written from the words of plan.md, sharing no code with penguin.py or check.py.
python3 -I check_second.py TABLE          (numpy and scipy, a few seconds)
"""
import csv, math, sys
from collections import Counter
from itertools import product
import numpy as np
from scipy.optimize import minimize, brentq
from scipy.stats import fisher_exact

with open(sys.argv[1], encoding='latin1', newline='') as fh:
    G = [r for r in csv.DictReader(fh) if r['Type'] == 'call']
INF = math.inf
for r in G:
    r['answer'] = float(r['VocalLatency']) if r['VocalYesNo'] == '1' else INF
    r['come'] = float(r['ApproachLatency']) if r['ApproachYesNo'] == '1' else INF
    r['head'] = float(r['HeadsUpLatency']) if r['HeadsUpYesNo'] == '1' else INF


def held(g):
    cols = [[r['CallType'] == 'tv' for r in g], [r['CallType'] == 'mod' for r in g],
            [r['Context'] == 'searching' for r in g], [r['Context'] == 'after' for r in g],
            [math.log(float(r['Npenguins'])) for r in g], [math.log(float(r['Distance'])) for r in g],
            [float(r['VocalNcallsBefore']) > 0 for r in g]]
    out = []
    for c in cols:
        c = np.array(c, float); s = c.std(); out.append((c - c.mean()) / s if s > 0 else c * 0)
    return np.array(out).T


def test(name, g, sign='answer', lead=1., extra=None, stratum=None, quiet=False):
    """Cox model, soft limit 1 on what is held equal. Excess of comers that had the sign, by date; all signs of the dates."""
    Z = held(g)
    if extra is not None:
        e = np.array(extra, float); Z = np.c_[Z, (e - e.mean()) / e.std()]
    ev = []
    for i, r in enumerate(g):
        if r['come'] == INF: continue
        w = [j for j, s in enumerate(g) if s['come'] >= r['come'] and (stratum is None or stratum(s, r['come']) == stratum(r, r['come']))]
        ev.append((w.index(i), np.array(w), np.array([g[j][sign] <= r['come'] - lead for j in w], float), r['Date']))

    def nuisance(b):
        def f(v):
            val = .5 * v @ v; gr = v.copy()
            for i, w, x, _ in ev:
                s = Z[w] @ v + b * x; m = s.max(); p = np.exp(s - m); t = p.sum(); p /= t
                val -= s[i] - m - math.log(t); gr -= Z[w][i] - p @ Z[w]
            return val, gr
        return minimize(f, np.zeros(Z.shape[1]), jac=True, method='BFGS', options=dict(gtol=1e-7)).x

    def excess(b):
        v = nuisance(b); by = Counter()
        for i, w, x, d in ev:
            s = Z[w] @ v + b * x; p = np.exp(s - s.max()); p /= p.sum(); by[d] += x[i] - p @ x
        return by
    def signs(by):
        v = np.array(list(by.values())); S = np.array(list(product((1, -1), repeat=len(v))))
        return np.mean(np.abs(S @ v) >= abs(v.sum()) - 1e-9)
    by = excess(0.); T = sum(by.values()); p = signs(by)
    had = int(sum(x[i] for i, w, x, d in ev)); due = sum(x.mean() for i, w, x, d in ev)
    tot = lambda b: sum(excess(b).values())
    try: link = brentq(tot, -4, 8, xtol=.005)
    except ValueError: link = math.nan
    print(f'{name:58s} {had:2d} of {len(ev)}, waiting {due:4.1f} | excess {T:+.2f} | link {link:+.2f} ({math.exp(link):.1f} times) | p {p:.4f} | dates up {sum(v > 0 for v in by.values())} of {len(by)}')
    return excess, signs


def table(name, a, b):
    f = lambda q: (sum(r['come'] < INF for r in q), len(q))
    (x, n), (y, m) = f(a), f(b)
    print(f'   {name:56s} answered {x} of {n} came ({x/n:.0%}) | silent {y} of {m} ({y/m:.0%}) | Fisher p {fisher_exact([[x, n-x], [y, m-y]])[1]:.3f}')


A = [r for r in G if r['answer'] < INF]; S = [r for r in G if r['answer'] == INF]
print('groups', len(G), 'dates', len({r['Date'] for r in G}), 'answered', len(A), 'came', sum(r['come'] < INF for r in G), 'heads', sum(r['head'] < INF for r in G))
table('all', A, S)
print('\n1. the planned test and its neighbours')
excess, signs = test('PLANNED: answer at least 1 s before', G)
b = excess(1.5); print(f'   link 1.5 put in: excess {sum(b.values()):+.2f}, p {signs(b):.4f} (refused from above only if below 0 and p < .05)')
for lead in (0., 2., 3.): test(f'answer at least {lead:.0f} s before', G, lead=lead)
test('head in place of the answer', G, sign='head')
test('head (at any time) held equal', G, extra=[r['head'] < INF for r in G])

print('\n2. the forecast at 5 s, each date from the others')
g = [r for r in G if r['come'] > 5]; Z = held(G)[[r['come'] > 5 for r in G]]; y = np.array([r['come'] < INF for r in g], float); x = np.array([r['answer'] <= 5 for r in g], float); D = np.array([r['Date'] for r in g]); err = [0., 0.]
for q in sorted(set(D)):
    for k, M in enumerate((np.c_[np.ones(len(g)), Z], np.c_[np.ones(len(g)), Z, x])):
        c = np.linalg.pinv(M[D != q]) @ y[D != q]; err[k] += np.sum((np.clip(M[D == q] @ c, 0, 1) - y[D == q]) ** 2)
print(f'   groups {len(g)}, came later {int(y.sum())}, answered by then {int(x.sum())} | error taken off {1 - err[1] / err[0]:+.1%}')

print('\n3. only groups that had shown they noticed the sound (chosen by the reviewer, after the score)')
H = [r for r in G if r['head'] < INF]; N = [r for r in G if r['head'] == INF]
table('lifted a head at some time', [r for r in H if r['answer'] < INF], [r for r in H if r['answer'] == INF])
table('never lifted a head', [r for r in N if r['answer'] < INF], [r for r in N if r['answer'] == INF])
test('only groups that lifted a head at some time', H)
test('only groups that never lifted a head', N)
test('like with like: head up by then or not', G, stratum=lambda r, t: r['head'] <= t)
ev = [r for r in G if r['come'] < INF]
k = n = 0; due = 0.
for r in ev:
    if r['head'] > r['come']: continue
    w = [s for s in G if s['come'] >= r['come'] and s['head'] <= r['come']]; f = lambda s: s['answer'] <= r['come'] - 1
    n += 1; k += f(r); due += sum(map(f, w)) / len(w)
print(f'   comers whose group had a head up by then: {k} of {n} had answered, waiting groups with a head up {due:.1f}')

print('\n4. the sound itself lasted 7 to 10 s (three calls): what began while it still played')
for t in (7, 10): print(f'   by {t} s: approaches {sum(r["come"] <= t for r in G)} of 23, answers {sum(r["answer"] <= t for r in G)} of 76')
late = [r for r in ev if r['come'] > 10]; test('approaches after 10 s only', [r for r in G if r['come'] > 10])
test('approaches within 10 s only', [dict(r, come=r['come'] if r['come'] <= 10 else INF) for r in G])

print('\n5. played tracks')
c = Counter(r['PlaybackTrack'] for r in G); q = Counter(r['PlaybackTrack'] for r in ev); print('   tracks', len(c), '| with an approach', len(q), '| most approaches on one track', max(q.values()))

print('\n6. rows of the table that contradict themselves (call played)')
some = lambda v: v not in ('', 'NA')
P = [r for r in G if r['ApproachYesNo'] == '0' and some(r['ApproachLatency'])]; Q = [r for r in G if r['VocalYesNo'] == '0' and some(r['VocalLatency'])]
print('   "did not come" but with an approach time (duration 0):', ', '.join(f"group {r['expID']} at {r['ApproachLatency']} s, {'answered' if r['answer'] < INF else 'silent'}" for r in P))
print('   "no answer" but with an answer time:', ', '.join(f"group {r['expID']} at {r['VocalLatency']} s, {r['VocalNcalls']} calls, {r['VocalNcallsBefore']} in the minute before, {'came' if r['come'] < INF else 'stayed'}" for r in Q))
came = [dict(r, come=float(r['ApproachLatency']) if some(r['ApproachLatency']) else INF) for r in G]
said = lambda g: [dict(r, answer=float(r['VocalLatency']) if some(r['VocalLatency']) else INF) for r in g]
split = lambda g: ([r for r in g if r['answer'] < INF], [r for r in g if r['answer'] == INF])
table('those approach times count as coming', *split(came)); test('those approach times count as coming', came)
table('those answer times count as answers', *split(said(G))); test('those answer times count as answers', said(G))
table('both', *split(said(came))); test('both', said(came)); test('both, answer at least 3 s before', said(came), lead=3.)

print('\n7. where the 15 that came after 5 s stood at 5 s')
z = [r for r in G if 5 < r['come'] < INF]; print('   answered by 5 s:', sum(r['answer'] <= 5 for r in z), '| answered later, then came:', sum(5 < r['answer'] < r['come'] for r in z), '| came first, answered later:', sum(r['come'] <= r['answer'] < INF for r in z), '| never answered:', sum(r['answer'] == INF for r in z))
