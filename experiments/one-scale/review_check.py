"""Reviewer's own count, written from plan.md, no code taken from scale.py.   python3 -I review_check.py [STUDIES]
A second agent of the same model wrote it. Needs numpy and whales.csv only.
1. How many of the 45 tests had enough, dates as in whales.csv and spread evenly.
2. The same with the REAL cases by date of the six tests for which whales.csv has none or only sums, and T-362 as it stands now. Where they come from:
   T-131   experiments/continuation.py INPUTS                      (prints match and mismatch by date)
   T-1280  experiments/repeat_dose.py S19A-table                   (prints repeated and changed by tag)
   T01     experiments/t01-listener.py                             (its event table, overlap 0 and no copy on another tag)
   T-80    experiments/recipient_latency.py S01-table              (prints fast/slow by date)
   T-1832  experiments/coda-boundary/results/local-score.txt       (committed: cases and changes by date)
   T-512   experiments/repeat_emphasis.py INPUTS                   (its selected rows, cue above zero or not, by date)
   T-362   theories/current/deep-rise.md, its present count on 19 tags, 12/346 against 0/409. whales.csv has the count its page
           calls earlier, 0/148 against 0/236
3. Other published sizes for olive baboons: x1.73 and x2.89 (T-2763 after review), and x2.88, one over .3468, Silk et al. 2018:
   the OTHER female attacks or makes the caller submit less often after a grunt."""
import csv, math, os, sys
import numpy as np
N = int(sys.argv[1]) if len(sys.argv) > 1 else 2000
rng = np.random.default_rng(777)
BIG = 17 * 27 / 30
SIZE = [BIG, math.sqrt(BIG), 1.59, BIG ** .1, 1.73, 2.88]
TT = {2: 2.920, 3: 2.353, 4: 2.132, 5: 2.015, 6: 1.943, 7: 1.895, 8: 1.860, 9: 1.833, 10: 1.812, 11: 1.796, 12: 1.782, 13: 1.771}
REAL = {'T-131': [(3, 14), (8, 0), (1, 5), (149, 169), (21, 14), (39, 15), (22, 6)],
        'T-1280': [(11, 13), (1, 1), (7, 6), (335, 142), (22, 16), (54, 27), (37, 18)],
        'T01': [(2, 6), (0, 14), (12, 100), (14, 52), (13, 15), (17, 74)],
        'T-80': [(3, 1), (0, 3), (0, 1), (11, 50), (0, 11), (8, 25), (2, 12)],
        'T-1832': [(4, 2), (0, 4), (0, 5), (10, 82), (3, 12), (1, 19), (0, 11)],
        'T-512': [(3, 2), (0, 2), (43, 43), (3, 2), (7, 9), (10, 6)],
        'T-362': [(19, 32), (9, 41), (54, 93), (32, 38), (34, 32), (145, 84), (8, 47), (5, 20), (19, 13), (21, 9)]}
USUAL = ['140416', '140424', '140429', '150302', '150319', '150326', '150331']


def deal(n, w):
    """n cases by the shares w, largest remainders"""
    x = np.array(w, float); x = n * x / x.sum(); k = np.floor(x).astype(int)
    k[np.argsort(-(x - k), kind='stable')[:n - k.sum()]] += 1; return k


def flat(n, k, rev=False):
    x = np.full(k, n // k); x[:n % k] += 1; return x[::-1] if rev else x


def turned(E):
    """share of the ways to turn the signs of whole dates that give as much; E: studies x dates"""
    k = E.shape[1]
    if k == 0: return np.ones(len(E))
    if k <= 12: S = np.array(np.meshgrid(*[[1, -1]] * k, indexing='ij'), float).reshape(k, -1)
    else: S = rng.choice([-1., 1.], (k, 4000)); S[:, 0] = 1
    return np.concatenate([(E[i:i + 200] @ S >= E[i:i + 200].sum(1)[:, None] - 1e-9).mean(1) for i in range(0, len(E), 200)])


def tee(E, w):
    """excess over the scatter between dates, each residual divided by one minus the date's share of the weight"""
    k = E.shape[1]
    if k < 3: return np.zeros(len(E), bool)
    h = w / w.sum(); r = (E - np.outer(E.sum(1) / w.sum(), w)) / (1 - h); se = np.sqrt((r ** 2).sum(1))
    return (se > 0) & (E.sum(1) > TT[k - 1] * se)


def share_found(a, b, p, odds):
    """four date tests, then every case by itself (Mantel-Haenszel, one-sided 5%)"""
    a, b = np.array(a), np.array(b); z = math.log(p / (1 - p)) + rng.normal(0, .5, (N, len(a))); P = lambda v: 1 / (1 + np.exp(-v))
    x, y = rng.binomial(a, P(z + math.log(odds))), rng.binomial(b, P(z)); m = (a > 0) & (b > 0); a, b, x, y = a[m], b[m], x[:, m], y[:, m]
    n = a + b; E = x - a * (x + y) / n; w = a * b / n; t = x + y; V = (a * b * t * (n - t) / (n ** 2 * np.maximum(n - 1, 1))).sum(1)
    q = [np.mean(turned(E) <= .05), np.mean(turned(E / w) <= .05), np.mean(tee(E, w)), np.mean(tee(E / w, np.ones(len(a))))]
    return max(q), q[0], np.mean(E.sum(1) > 1.645 * np.sqrt(np.maximum(V, 1e-12)))


T = []
for r in csv.DictReader(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'whales.csv'), encoding='utf-8')):
    (_, n1), (y0, n0) = (map(int, r[c].split('/')) for c in ('with_cue', 'without_cue')); d = [v.split() for v in r['by_date'].split(';') if v]
    T.append(dict(id=r['test'], page=r['page'], act=r['act'], k=int(r['dates']), n1=n1, n0=n0, p=y0 / n0 if y0 else .5 / (n0 + 1), d=d))
full = [t for t in T if t['d'] and len(t['d'][0]) == 3]; share = []
for t in full:
    g = {v[0]: sum(int(c.split('/')[1]) for c in v[1:]) for v in t['d']}
    if '150302' in g and '150326' in g: s = np.array([g.get(u, 0) for u in USUAL], float); share.append(s / s.sum())
share = np.mean(share, 0); pages, real, even = {}, {}, {}
for t in T:
    if t in full: c = [[int(v[i].split('/')[1]) for v in t['d']] for i in (1, 2)]
    else:
        w = [int(v[1]) for v in t['d']] if t['d'] else {'T-131': [40, 8, 20, 318, 20, 40, 20], 'T-1280': [40, 20, 13, 477, 40, 60, 40]}.get(t['id'], share)
        c = [deal(t['n1'], w), deal(t['n0'], w)]
    pages[t['id']] = c; real[t['id']] = list(zip(*REAL[t['id']])) if t['id'] in REAL else c; even[t['id']] = [flat(t['n1'], t['k']), flat(t['n0'], t['k'], True)]
    assert t['id'] == 'T-362' or sum(real[t['id']][0]) == t['n1'] and sum(real[t['id']][1]) == t['n0'], t['id']
R = {nm: {t['id']: [share_found(*S[t['id']], t['p'], o) for o in SIZE] for t in T} for nm, S in (('whales.csv', pages), ('real', real), ('even', even))}
print('%d tests, %d with cases by date on the page, %d made-up studies each' % (len(T), len(full), N))
print('tests with enough (80%): best of four date tests / signs of dates, cases alike / every case by itself')
for j, o in enumerate(SIZE):
    print('  x%-5.2f ' % o + ' | '.join('%s %d / %d / %d' % ((nm,) + tuple(sum(R[nm][t['id']][j][m] >= .8 for t in T) for m in (0, 1, 2))) for nm in R))
print('about movements, x3.91, real dates: %d of %d' % (sum(R['real'][t['id']][1][0] >= .8 for t in T if t['act'] == 'moves'), sum(t['act'] == 'moves' for t in T)))
print('middle test, x3.91: ' + ', '.join('%s %.0f%%' % (nm, 100 * np.median([R[nm][t['id']][1][0] for t in T])) for nm in R))
print('the six tests whose cases by date whales.csv deals out, and T-362 with its present count, x15.3 and x3.91:')
for t in T:
    if t['id'] in REAL:
        b = lambda S: int(sum(1 for a, c in zip(*S[t['id']]) if a and c))
        print('  %-7s %-20s dates with both kinds: whales.csv %d, real %d | whales.csv %3.0f%% %3.0f%% | real %3.0f%% %3.0f%%' % (t['id'], t['page'], b(pages), b(real), *(100 * R[nm][t['id']][j][0] for nm in ('whales.csv', 'real') for j in (0, 1))))
print('enough for x3.91, real dates: ' + ' '.join(t['id'] for t in T if R['real'][t['id']][1][0] >= .8))
print('within 5 points of the 80% line, x3.91: ' + ', '.join('%s %s %.0f%%' % (nm, t['id'], 100 * R[nm][t['id']][1][0]) for nm in ('real', 'even') for t in T if abs(R[nm][t['id']][1][0] - .8) < .05))
print('dates needed, 10 cases a date, half with a call, 30 of 100 act without one:')
for o in (1.59, 1.73, 2.88, 3.91):
    for k in (4, 5, 6, 7, 8, 10, 12, 15, 20, 25, 30, 40, 50, 70, 100):
        TT.setdefault(k - 1, 1.645 + 1.6 / (k - 1))
        if share_found([5] * k, [5] * k, .3, o)[0] >= .8: print('  x%.2f: %d' % (o, k)); break
