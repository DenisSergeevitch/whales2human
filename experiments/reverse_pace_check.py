"""Independent recount of reverse-pace-plan.md, written without reading reverse_pace.py.

Excludes one-click recipient codas (zero duration) and runs 200 seeded shuffles.
Compare with reverse_pace.py --drop-one-click.
Post hoc (after review): by default a case whose previous recipient coda b_{k-1} has not
ended by tau (end = start + sum of gaps) is excluded as prev_open, after dup_block, as the
plan requires every feature coda to end by tau. --as-scored restores the earlier version.
"""
import csv, hashlib, math, random, sys
from collections import defaultdict, Counter

PATH = sys.argv[1] if len(sys.argv) > 1 else sys.exit('usage: python3 -I experiments/reverse_pace_check.py "$D/S01/sperm-whale-dialogues.csv"')
SHA = '1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2'
h = hashlib.sha256(open(PATH, 'rb').read()).hexdigest()
assert h == SHA, h
DEV = {'106a': '20140416', '114b': '20140424', '119b': '20140429', '061b': '20150302',
       '078a': '20150319', '085a': '20150326', '090b': '20150331'}
SIB = {'106b': '106a', '114a': '114b', '119a': '119b', '078b': '078a', '078c': '078a', '090a': '090b'}
NS = 10**9
LO, HI, WIN = NS // 2, 30 * NS, 10 * NS
TOL = 2_000_000
END_CHECK = '--as-scored' not in sys.argv[2:]

def ns(x): return int(round(float(x) * 1e9))

rows = []
with open(PATH, newline='') as f:
    rd = csv.reader(f)
    hdr = next(rd)
    ix = {k: i for i, k in enumerate(hdr)}
    for ln, r in enumerate(rd, start=2):
        n = int(r[ix['nClicks']])
        gaps = [ns(r[ix['ICI%d' % i]]) for i in range(1, n)]
        s = ns(r[ix['TsTo']])
        rows.append(dict(row=ln, rec=r[ix['REC']], tag=r[ix['REC']][2:6], role=int(r[ix['Whale']]),
                         n=n, gaps=gaps, s=s, e=s + sum(gaps)))
print('total rows', len(rows))
print('rows dev', sum(r['tag'] in DEV for r in rows), 'sibling', sum(r['tag'] in SIB for r in rows),
      'other', sum(r['tag'] not in DEV and r['tag'] not in SIB for r in rows))

# ---- duplicates
def same(a, b):
    return len(a['gaps']) == len(b['gaps']) > 0 and all(abs(x - y) <= TOL for x, y in zip(a['gaps'], b['gaps']))
prim, anyr = set(), set()
for d in rows:
    if d['tag'] not in DEV or d['role'] != 1: continue
    for o in rows:
        if SIB.get(o['tag']) != d['tag']: continue
        if same(d, o):
            anyr.update((d['row'], o['row']))
            if o['role'] == 1: prim.update((d['row'], o['row']))
tagof = {r['row']: r['tag'] for r in rows}
alltags = sorted(set(DEV) | set(SIB))
print('flagged rows per tag (primary / any-role):')
for t in alltags:
    print('  %s  %d / %d' % (t, sum(tagof[x] == t for x in prim), sum(tagof[x] == t for x in anyr)))
print('  total %d / %d' % (len(prim), len(anyr)))

# ---- events
def build(flag):
    byrec = defaultdict(list)
    for r in rows:
        if r['tag'] in DEV: byrec[r['rec']].append(r)
    reasons = Counter(); events = []; nB = 0; zero_dur = 0
    for rec in sorted(byrec):
        cs = sorted(byrec[rec], key=lambda r: (r['s'], r['row']))
        W = [c for c in cs if c['role'] == 1]
        for B in sorted({c['role'] for c in cs if c['role'] >= 2}):
            bs = [c for c in cs if c['role'] == B]
            for k, b in enumerate(bs):
                nB += 1
                tau = b['e']
                if k == 0: reasons['first'] += 1; continue
                P = b['s'] - bs[k-1]['s']
                if not (LO <= P <= HI): reasons['prev_range'] += 1; continue
                if k + 1 >= len(bs): reasons['no_next'] += 1; continue
                nx = bs[k+1]
                if nx['s'] < tau: reasons['next_early'] += 1; continue
                T = nx['s'] - b['s']
                if T > HI: reasons['next_far'] += 1; continue
                fin = sorted([w for w in W if w['e'] <= tau], key=lambda w: (w['e'], w['s'], w['row']))
                if len(fin) < 2 or fin[-1]['e'] <= tau - WIN: reasons['no_cue'] += 1; continue
                w1, w2 = fin[-2], fin[-1]
                Q = w2['s'] - w1['s']
                if not (LO <= Q <= HI): reasons['cue_range'] += 1; continue
                act = [c for c in cs if c['role'] != B and tau - WIN < c['e'] <= tau]
                used = [bs[k-1], b, nx, w1, w2] + act
                if any(c['row'] in flag for c in used): reasons['dup_block'] += 1; continue
                if END_CHECK and bs[k-1]['e'] > tau:
                    print('previous coda still running at tau: row', bs[k-1]['row'], 'for row', b['row'], rec); reasons['prev_open'] += 1; continue
                dur = b['e'] - b['s']
                if dur <= 0:
                    print('zero-duration b_k excluded: row', b['row'], rec, 'role', B); reasons['zero_duration(not in plan)'] += 1; continue
                fut = [w for w in W if w['s'] > tau][:2]
                plc = None
                if len(fut) == 2:
                    Pf = fut[1]['s'] - fut[0]['s']
                    if LO <= Pf <= HI and not any(w['row'] in flag for w in fut):
                        plc = math.log(Pf / NS)
                events.append(dict(rec=rec, date=DEV[rec[2:6]], role=B,
                                   base=[math.log(P / NS), math.log(1 + len(act)), math.log(dur / NS)],
                                   z=math.log(Q / NS), y=math.log(T / NS), lnP=math.log(P / NS), plc=plc))
    return events, reasons, nB

# ---- ridge
def solve(A, b):
    n = len(A); M = [row[:] + [b[i]] for i, row in enumerate(A)]
    for c in range(n):
        p = max(range(c, n), key=lambda r: abs(M[r][c])); M[c], M[p] = M[p], M[c]
        for r in range(n):
            if r != c:
                f = M[r][c] / M[c][c]
                for j in range(c, n + 1): M[r][j] -= f * M[c][j]
    return [M[i][n] / M[i][i] for i in range(n)]

def fit_pred(Xtr, ytr, Xte):
    N, p = len(Xtr), len(Xtr[0])
    mu = [sum(x[j] for x in Xtr) / N for j in range(p)]
    sd = [math.sqrt(sum((x[j] - mu[j])**2 for x in Xtr) / N) for j in range(p)]
    Z = [[(x[j] - mu[j]) / sd[j] for j in range(p)] for x in Xtr]
    yb = sum(ytr) / N
    A = [[sum(z[i] * z[j] for z in Z) + (1.0 if i == j else 0.0) for j in range(p)] for i in range(p)]
    bv = [sum(z[i] * (y - yb) for z, y in zip(Z, ytr)) for i in range(p)]
    beta = solve(A, bv)
    pred = [yb + sum(beta[j] * (x[j] - mu[j]) / sd[j] for j in range(p)) for x in Xte]
    return pred, beta

def lodo(ev, extra='z', yfun=None, verbose=False, label=''):
    ys = [yfun(e) if yfun else e['y'] for e in ev]
    dates = sorted({e['date'] for e in ev})
    gains, coefs, out = [], [], []
    for d in dates:
        tr = [i for i, e in enumerate(ev) if e['date'] != d]
        te = [i for i, e in enumerate(ev) if e['date'] == d]
        Xb = lambda idx: [ev[i]['base'] for i in idx]
        Xu = lambda idx: [ev[i]['base'] + [ev[i][extra]] for i in idx]
        yt = [ys[i] for i in tr]; yv = [ys[i] for i in te]
        pb, _ = fit_pred(Xb(tr), yt, Xb(te))
        pu, beta = fit_pred(Xu(tr), yt, Xu(te))
        mb = sum((a - b)**2 for a, b in zip(pb, yv)) / len(te)
        mu_ = sum((a - b)**2 for a, b in zip(pu, yv)) / len(te)
        gains.append(mb - mu_); coefs.append(beta[-1]); out.append((d, len(te), mb, mu_, mb - mu_, beta[-1]))
    avg = sum(gains) / len(gains)
    if verbose:
        print('%s  date      n   MSE_base   MSE_upd    gain       coef' % label)
        for d, n, mb, mu_, g, c in out:
            print('  %s %4d  %.6f  %.6f  %+.6f  %+.6f' % (d, n, mb, mu_, g, c))
        print('  date-averaged gain %+.6f ; positive dates %d/%d ; positive coefs %d/%d' %
              (avg, sum(g > 0 for g in gains), len(gains), sum(c > 0 for c in coefs), len(coefs)))
    return avg, gains, coefs

ev, reasons, nB = build(prim)
print('\nrecipient (role>=2) codas on dev tags:', nB)
order = ['first', 'prev_range', 'no_next', 'next_early', 'next_far', 'no_cue', 'cue_range', 'dup_block', 'prev_open', 'zero_duration(not in plan)']
for k in order:
    if k in reasons or k not in order[-2:]: print('  %-12s %d' % (k, reasons[k]))
print('  retained     %d' % len(ev))
print('  check: %d = %d' % (nB, len(ev) + sum(reasons.values())))
cnt = Counter(e['date'] for e in ev)
print('retained by date:', ', '.join('%s:%d' % (d, cnt[d]) for d in sorted(cnt)))
print('retained by date/role:', sorted(Counter((e['date'], e['role']) for e in ev).items()))

print('\n== Main LODO ==')
avg, gains, coefs = lodo(ev, verbose=True, label='main')

dom = max(cnt, key=lambda d: cnt[d])
print('\n== Drop dominant date %s (n=%d) ==' % (dom, cnt[dom]))
lodo([e for e in ev if e['date'] != dom], verbose=True, label='drop')

sub = [e for e in ev if e['plc'] is not None]
print('\n== Future placebo subset n=%d ==' % len(sub))
lodo(sub, 'z', verbose=True, label='cue z')
lodo(sub, 'plc', verbose=True, label='placebo')

print('\n== Power check y\' = y + 0.25(z - lnP) ==')
lodo(ev, yfun=lambda e: e['y'] + 0.25 * (e['z'] - e['lnP']), verbose=True, label='power')

ev_a, reasons_a, _ = build(anyr)
print('\n== Sensitivity: any-role flags ==  dup_block %d retained %d' % (reasons_a['dup_block'], len(ev_a)))
lodo(ev_a, verbose=True, label='anyrole')

print('\n== 200 within-REC shuffles of z (seed 12345) ==')
rng = random.Random(12345)
byrec = defaultdict(list)
for i, e in enumerate(ev): byrec[e['rec']].append(i)
null = []
for it in range(200):
    zs = [e['z'] for e in ev]
    for rec, idx in byrec.items():
        v = [zs[i] for i in idx]; rng.shuffle(v)
        for i, x in zip(idx, v): zs[i] = x
    ev2 = [dict(e, z=zs[i]) for i, e in enumerate(ev)]
    null.append(lodo(ev2)[0])
null.sort()
p95 = null[int(math.ceil(0.95 * len(null))) - 1]
print('observed %+.6f ; frac null >= obs %.6f ; null 95th pct %+.6f ; null mean %+.6f' %
      (avg, sum(x >= avg for x in null) / len(null), p95, sum(null) / len(null)))
