"""Post hoc after the second review (2026-12-26; every result here was computed after both verdicts were known).

Nothing here changes a planned rule, constant or verdict. split.py is loaded for its sheet reader, rules and AUC.
1. Dates. 12 of the 33 recordings are dated in experiments/reply-profile-plan.md (names and dates from S120).
   Resample blocks that keep known shared days together, and tune without the days that dev shares with test.
   File numbers rise with the known dates. If that holds for the undated files too, 213 (dev) lies on 13 March, between
   205 and 221, and 093 (dev) on 2 or 3 March, between 086 and 104 (both test). Repeat both steps under that reading.
2. Which feature separates the pairs: level, centroid, both or either.
3. Harder controls on single rows of 6+ usable clicks, same features and same 0.8 rule:
   first half against second half; the click order of a random eligible pair laid on the row (200 draws per row);
   the eligible pairs themselves thinned to the control rows' click counts (200 draws per pair);
   and neighbouring listed rows that do not overlap and lie less than 5 s apart (these may be two whales).
4. What the interleaved pairs look like, and whether the tracker opens a second track.
5. A looser echo screen that allows missing clicks.
6. The two channels of CETI22-027 at whole-sample lags.
Prints counts only, no click times.
Usage: python3 -I posthoc_controls.py <S62R folder>
"""
import glob, math, os, re, sys
import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfiltfilt

D = sys.argv[1]
sys.argv = [sys.argv[0], D]
here = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(here, 'split.py')).read().replace('\nmain()\n', '\n')
ns = {'__file__': os.path.join(here, 'split.py'), '__name__': 'sp'}
exec(compile(src, 'split.py', 'exec'), ns)
auc = ns['auc']
boot = lambda vs, f, seed: ns['boot'](vs, f, seed, 20000)  # 2,000 draws in the plan; with few blocks the limits still move by a point

files = sorted(os.path.basename(f)[:-4] for f in glob.glob(os.path.join(D, '*.xls')))
number = lambda n: int(re.search(r'-(\d+)', n).group(1))
plan_groups = ns['groups'](files)
gid = {n: i for i, g in enumerate(plan_groups) for n in g}
is_test = {n: gid[n] % 2 == 1 for n in files}
DAY = {70: 1, 86: 2, 104: 3, 109: 4, 116: 4, 157: 7, 184: 10, 192: 10, 205: 13, 221: 13, 225: 13, 232: 15}  # March 2023


def blocks(step):
    """Chain file numbers no more than `step` apart in one year, then join chains that hold the same known day."""
    order = sorted(files, key=lambda n: (n[:6], number(n), n))
    lab = {}; k = -1; prev = None
    for n in order:
        if prev is None or n[:6] != prev[:6] or number(n) - number(prev) > step:
            k += 1
        lab[n] = k; prev = n
    for day in set(DAY.values()):
        hit = sorted({lab[n] for n in files if n.startswith('CETI23') and DAY.get(number(n)) == day})
        for n in files:
            if lab[n] in hit:
                lab[n] = hit[0]
    return lab


by3, by5 = blocks(3), blocks(5)
data = {}
for n in files:
    rows = ns['read_rows'](os.path.join(D, n + '.xls'))
    t, rs, shared = ns['dedup'](rows)
    pairs = ns['interleaved_pairs'](rows)
    data[n] = dict(rows=rows, t=t, rs=rs, pairs=pairs, ov={i for p in pairs for i in p})

# ---------------- 1. dates
dated = [n for n in files if n.startswith('CETI23') and number(n) in DAY and re.search(r'\d$', n)]
print(f'1. dated recordings {len(dated)} of {len(files)}; blocks: plan {len(plan_groups)}, plan + known days {len(set(by3.values()))}, '
      f'numbers up to 5 apart + known days {len(set(by5.values()))}')
for day in sorted(set(DAY.values())):
    fs_ = [n for n in dated if DAY[number(n)] == day]
    parts = {('test' if is_test[n] else 'dev') for n in fs_}
    if len({gid[n] for n in fs_}) > 1:
        print(f'   March {day:02d} is in more than one plan group: {", ".join(n[7:] + (" test" if is_test[n] else " dev") for n in fs_)}')


def counts(n, g, r, C):
    d = data[n]
    a, _, _ = ns['score'](ns['rule_gap'](d['t'], g), d['rs']); b, _, _ = ns['score'](ns['rule_track'](d['t'], r, C), d['rs'])
    return sum(a), sum(b), len(a)


def dA(vs):
    return (sum(v[1] for v in vs) - sum(v[0] for v in vs)) / sum(v[2] for v in vs)


def reportA(label, names, lab, g=0.55, r=3, C=0.6):
    acc = {}
    for n in names:
        v = acc.setdefault(lab[n], [0, 0, 0])
        for k, c in enumerate(counts(n, g, r, C)):
            v[k] += c
    vs = [acc[k] for k in sorted(acc)]
    lo, hi = boot(vs, dA, 1)
    print(f'   (A) {label}: R0 {sum(v[0] for v in vs)} R1 {sum(v[1] for v in vs)} of {sum(v[2] for v in vs)}; {dA(vs):+.4f} [{lo:+.4f}, {hi:+.4f}] over {len(vs)} blocks')


test = [n for n in files if is_test[n]]; dev = [n for n in files if not is_test[n]]
reportA('plan groups', test, gid)
reportA('known days joined', test, by3)
reportA('numbers up to 5 apart + known days', test, by5)
devdays = {by3[n] for n in dev}
reportA('known days joined, test groups on a dev day left out', [n for n in test if by3[n] not in devdays], by3)
testdays = {by3[n] for n in test}


def tune(names):
    def hits(rule):
        return sum(sum(ns['score'](rule(data[n]['t']), data[n]['rs'])[0]) for n in names)
    g = max(np.round(np.arange(0.10, 1.5001, 0.05), 2), key=lambda q: (hits(lambda t: ns['rule_gap'](t, q)), -q))
    r, C = max(((r, C) for r in (1.5, 2, 3, 4, 6) for C in (0.6, 0.8, 1.0, 1.2, 1.5)),
               key=lambda q: (hits(lambda t: ns['rule_track'](t, *q)), -q[0], -q[1]))
    rows = sum(len(data[n]['rows']) for n in names)
    print(f'      {len(names)} files, {rows} rows: g {g} r {r} C {C}; listed rows reproduced by the tracker at C 0.6: '
          + ', '.join(f'r {q} {hits(lambda t: ns["rule_track"](t, q, 0.6))}' for q in (2, 3, 4, 6)))
    return g, r, C


print('   tuned without the dev groups on a documented test day (109, 190, 192)')
clean = [n for n in dev if by3[n] not in testdays]
reportA('those constants, known days joined', test, by3, *tune(clean))
rising = [DAY[k] for k in sorted(DAY)]
print(f'   file numbers rise with the {len(rising)} known dates: {rising == sorted(rising)}')
print('   tuned also without 213 and 213b (13 March by number)')
clean = [n for n in clean if number(n) != 213]
k213 = tune(clean)
reportA('those constants, plan groups', test, gid, *k213)
reportA('those constants, known days joined', test, by3, *k213)
print('   tuned also without 093 and 093b (2 or 3 March by number)')
k093 = tune([n for n in clean if number(n) != 93])
reportA('those constants, plan groups', test, gid, *k093)
reportA('those constants, known days joined', test, by3, *k093)
late = [n for n in test if DAY.get(number(n)) not in (4, 10, 13) and number(n) not in (181, 222, 223, 224)]
reportA('planned constants, without test files of 4, 10 and 13 March (181 and 222 to 224 by number)', late, by3)
reportA('planned constants, also without 086 and 104', [n for n in late if number(n) not in (86, 104)], by3)
by5n = dict(by5)
for n in files:
    if number(n) == 213:
        by5n[n] = by5['CETI23-221']

# ---------------- features, as in split.py
sos = butter(4, [2000, 24000], btype='bandpass', fs=96000, output='sos')
stereo = None
for n in files:
    d = data[n]; rows = d['rows']
    x, fs = sf.read(os.path.join(D, 'wav', n + '.WAV'), dtype='float64')
    if x.ndim == 2:
        stereo = (n, sosfiltfilt(sos, x, axis=0)); x = x[:, 0]
    y = sosfiltfilt(sos, x)
    times = np.array([t for q in rows for t in q]); owner = np.array([i for i, q in enumerate(rows) for t in q])
    fr = np.fft.rfftfreq(192, 1 / fs); band = (fr >= 2000) & (fr <= 24000)
    d['F'] = []
    for i, row in enumerate(rows):
        f = []
        for t in row:
            if ((np.abs(times - t) < 0.003) & (owner != i)).any():
                continue
            c = int(round(t * fs)); a = max(c - 144, 0); pk = a + int(np.argmax(np.abs(y[a:c + 145])))
            w = y[max(pk - 48, 0):pk + 144]
            if pk < 48 or len(w) < 192:
                continue
            S = np.abs(np.fft.rfft(w * np.hanning(192)))
            f.append((t, 20 * math.log10(abs(y[pk]) + 1e-12), float((S[band] * fr[band]).sum() / S[band].sum())))
        d['F'].append(np.array(f).reshape(-1, 3))


def seps(X, m):
    """(level separates, centroid separates) for the clicks X split by the boolean mask m."""
    return tuple(2 * abs(auc(X[m, k], X[~m, k]) - .5) >= .8 for k in (1, 2))


P, ctrl = [], []
for n in files:
    d = data[n]
    for a, b in d['pairs']:
        if len(d['F'][a]) >= 3 and len(d['F'][b]) >= 3:
            X = np.vstack([d['F'][a], d['F'][b]]); m = np.r_[np.ones(len(d['F'][a]), bool), np.zeros(len(d['F'][b]), bool)]
            o = np.argsort(X[:, 0], kind='stable'); P.append((n, X[o], m[o], a, b))
    for i, row in enumerate(d['rows']):
        if i not in d['ov'] and len(row) >= 6 and len(d['F'][i]) >= 6:
            ctrl.append((n, d['F'][i]))


def line(label, hits):
    """hits: per unit, mean over draws of (level, centroid, both, either)."""
    h = np.array(hits, float); k = len(h)
    f = lambda v: f'{v.sum():.0f} ({v.mean():.3f})' if np.allclose(h, np.round(h)) else f'{v.mean():.3f}'
    print(f'   {label} [{k}]: level {f(h[:, 0])}, centroid {f(h[:, 1])}, both {f(h[:, 2])}, either {f(h[:, 3])}')


four = lambda s: (s[0], s[1], s[0] and s[1], s[0] or s[1])
print('2-3. separated at 0.8, by feature')
hp = [four(seps(X, m)) for _, X, m, _, _ in P]
line('interleaved pairs', hp)
print(f'   pairs separated by centroid only {sum(1 for h in hp if h[1] and not h[0])}, by level only {sum(1 for h in hp if h[0] and not h[1])}')
alt = lambda k: np.arange(k) % 2 == 0
he = [four(seps(X, alt(len(X)))) for _, X in ctrl]
line('single rows, odd/even clicks (planned control)', he)
hh = [four(seps(X, np.arange(len(X)) < (len(X) + 1) // 2)) for _, X in ctrl]
line('single rows, first/second half', hh)
rng = np.random.default_rng(5); DRAWS = 200


def thin(m, k):
    """k clicks of a pair in time order with at least 3 from each row."""
    while True:
        idx = np.sort(rng.choice(len(m), k, replace=False))
        if 3 <= m[idx].sum() <= k - 3:
            return idx


ho = []
for _, X in ctrl:
    acc = []
    for _ in range(DRAWS):
        m = P[rng.integers(len(P))][2]
        while len(m) < len(X):  # a pair with fewer usable clicks than the row: draw another
            m = P[rng.integers(len(P))][2]
        acc.append(four(seps(X, m[thin(m, len(X))])))
    ho.append(np.mean(acc, 0))
line('single rows, click order of a random pair', ho)
sizes = [len(X) for _, X in ctrl]
ht = []
for _, X, m, _, _ in P:
    acc = []
    for _ in range(DRAWS):
        idx = thin(m, min(sizes[rng.integers(len(sizes))], len(m)))
        acc.append(four(seps(X[idx], m[idx])))
    ht.append(np.mean(acc, 0))
line('interleaved pairs thinned to the control sizes', ht)
nb = []
for n in files:
    d = data[n]
    for i in range(len(d['rows']) - 1):
        a, b = d['F'][i], d['F'][i + 1]
        if i in d['ov'] or i + 1 in d['ov'] or len(a) < 3 or len(b) < 3 or not 0 < d['rows'][i + 1][0] - d['rows'][i][-1] < 5:
            continue
        nb.append(four(seps(np.vstack([a, b]), np.r_[np.ones(len(a), bool), np.zeros(len(b), bool)])))
line('neighbouring rows, no overlap, under 5 s apart', nb)


def reportB(label, hits, ctl, lab, col=3):
    acc = {k: [0, 0, 0, 0] for k in sorted(set(lab.values()))}
    for (n, *_), h in zip(P, hits):
        acc[lab[n]][0] += h[col]; acc[lab[n]][1] += 1
    for (n, _), h in zip(ctrl, ctl):
        acc[lab[n]][2] += h[col]; acc[lab[n]][3] += 1
    f = lambda vs: (sum(v[0] for v in vs) / sum(v[1] for v in vs) - sum(v[2] for v in vs) / sum(v[3] for v in vs)
                    if sum(v[1] for v in vs) and sum(v[3] for v in vs) else 0.0)
    vs = list(acc.values()); lo, hi = boot(vs, f, 2)
    print(f'   (B) {label}: {f(vs):+.4f} [{lo:+.4f}, {hi:+.4f}] over {len(vs)} blocks')


reportB('odd/even, plan groups', hp, he, gid)
reportB('odd/even, known days joined', hp, he, by3)
reportB('odd/even, numbers up to 5 apart + known days', hp, he, by5)
reportB('odd/even, the same with 213 on 13 March', hp, he, by5n)
reportB('first/second half, numbers up to 5 apart + known days', hp, hh, by5)
reportB('pair click order, plan groups', hp, ho, gid)
reportB('pair click order, numbers up to 5 apart + known days', hp, ho, by5)
reportB('pair click order, the same with 213 on 13 March', hp, ho, by5n)
reportB('pair click order, pairs thinned, numbers up to 5 apart + known days', ht, ho, by5)
reportB('pair click order, centroid alone, numbers up to 5 apart + known days', hp, ho, by5, 1)
ta = np.array([auc(X[~m, 0], X[m, 0]) for _, X, m, _, _ in P]); he_ = np.array([h[3] for h in hp])
print(f'   chance that a click of the later row comes after one of the earlier row: median {np.median(ta):.2f}; '
      f'below 0.6 in {int((ta < .6).sum())} pairs, {int(he_[ta < .6].sum())} of them separated')

# ---------------- 4. shape of the pairs, behaviour of the tracker
c = dict.fromkeys(('pairs', 'same count', 'both five clicks', 'same count and all gaps within 20%', 'same count and all gaps within a factor of 1.5',
                   'median gap within 20%', 'later row starts 0.1 to 0.6 s after the earlier', "later row's first click opens its own track"), 0)
share = dup = nov = 0
for n in files:
    d = data[n]; t = d['t']; tr = ns['rule_track'](t, 3, 0.6); first = {x[0] for x in tr}
    for a, b in d['pairs']:
        A, B = np.array(d['rows'][a]), np.array(d['rows'][b]); ga, gb = np.maximum(np.diff(A), 1e-3), np.maximum(np.diff(B), 1e-3)
        c['pairs'] += 1; c['same count'] += len(A) == len(B); c['both five clicks'] += len(A) == len(B) == 5
        if len(A) == len(B):
            w = np.max(np.abs(np.log(ga / gb)))
            c['same count and all gaps within 20%'] += w < math.log(1.2); c['same count and all gaps within a factor of 1.5'] += w < math.log(1.5)
        c['median gap within 20%'] += abs(math.log(np.median(ga) / np.median(gb))) < math.log(1.2)
        c['later row starts 0.1 to 0.6 s after the earlier'] += .1 <= B[0] - A[0] <= .6
        c["later row's first click opens its own track"] += int(np.argmin(np.abs(t - B[0]))) in first
    if is_test[n]:
        for i in d['ov']:
            nov += 1
            others = [s for j, s in enumerate(d['rs']) if j != i]
            dup += any(s == d['rs'][i] for s in others); share += any(s != d['rs'][i] and s & d['rs'][i] for s in others)
print('4. interleaved pairs, development and test together')
for k, v in c.items():
    print(f'   {k}: {v}')
print(f'   test rows in an interleaved pair {nov}: {dup} repeat another row exactly, {share} share a click with a different row')

# ---------------- 5. echo screen that allows missing clicks
strict = every = four_ = 0; left = []
for (n, X, m, a, b), h in zip(P, hp):
    A, B = np.array(data[n]['rows'][a]), np.array(data[n]['rows'][b]); best = 0
    for lag in (B[:, None] - A[None, :]).ravel():
        if lag > 0:
            best = max(best, int((np.min(np.abs(A[None, :] + lag - B[:, None]), axis=1) < .005).sum()))
    s = len(A) == len(B) and np.max(np.abs(np.diff(A) - np.diff(B))) < .005
    e = best >= min(len(A), len(B)); q = best >= 4
    strict += s; every += e; four_ += q
    if not (s or e or q):
        left.append(h[3])
print(f'5. echo-like among {len(P)} eligible pairs: same count and all gaps within 5 ms {strict}; every click of the shorter row at one lag {every}; '
      f'at least 4 clicks at one lag {four_}')
print(f'   without any of these: {int(sum(left))} of {len(left)} separated')

# ---------------- 6. stereo file
n, y = stereo
print(f'6. {n}: correlation of channel 2 with channel 1 at lags -2 to +2 samples: '
      + ', '.join(f'{np.corrcoef(y[10:-10, 0], y[10 + L:len(y) - 10 + L, 1])[0, 1]:.3f}' for L in (-2, -1, 0, 1, 2))
      + f'; channel 2 minus channel 1 {20 * math.log10(y[:, 1].std() / y[:, 0].std()):+.1f} dB')
