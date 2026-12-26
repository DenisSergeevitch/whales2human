"""Post hoc after review (2026-12-25; written after all planned results were scored).

1. Grid edge: the planned tracker grid stopped at its chosen C = 0.6 s. Re-choose r and C on dev from a wider
   grid (r 1.25-8, C 0.2-1.5 s) and score the test groups once.
2. Exclusions: itemise why interleaved pairs were not eligible for the audio audit.
3. Looser exclusion: drop only clicks shared within 0.5 ms (not every click within 3 ms of another row).
4. Size-matched chance: for every eligible pair (and control row) relabel its own clicks at random into two
   sets of the same sizes 500 times; the mean share separated is that unit's chance rate. Compare observed
   counts with the summed chance rates.
Usage: python3 -I posthoc_review.py <S62R folder>
"""
import os, sys, math, glob
import numpy as np

D = sys.argv[1]
sys.argv = [sys.argv[0], D]
here = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(here, 'split.py')).read().replace('\nmain()\n', '\n')
ns = {'__file__': os.path.join(here, 'split.py'), '__name__': 'sp'}
exec(compile(src, 'split.py', 'exec'), ns)
import soundfile as sf
from scipy.signal import butter, sosfiltfilt

files = sorted(os.path.basename(f)[:-4] for f in glob.glob(os.path.join(D, '*.xls')))
gl = ns['groups'](files)
gid = {n: i for i, g in enumerate(gl) for n in g}
split = {n: ('dev' if gid[n] % 2 == 0 else 'test') for n in files}
data = {}
for n in files:
    rows = ns['read_rows'](os.path.join(D, n + '.xls'))
    t, rs, shared = ns['dedup'](rows)
    data[n] = dict(rows=rows, t=t, rs=rs, pairs=ns['interleaved_pairs'](rows))

# 1. wider grid
def recall(rule, sel):
    a = b = 0
    for n in files:
        if split[n] != sel:
            continue
        r, _, _ = ns['score'](rule(data[n]['t']), data[n]['rs']); a += sum(r); b += len(r)
    return a, b
best = None
for r in (1.25, 1.5, 2, 3, 4, 6, 8):
    for C in (0.2, 0.3, 0.4, 0.5, 0.6, 0.8, 1.0, 1.2, 1.5):
        a, b = recall(lambda t: ns['rule_track'](t, r, C), 'dev')
        if best is None or a > best[0]:
            best = (a, b, r, C)
print(f'1. wider grid: dev choice r={best[2]} C={best[3]} dev {best[0]}/{best[1]} = {best[0] / best[1]:.3f} (R0 dev 131/259 = 0.506)')
r, C = best[2], best[3]
gv = {}
for n in files:
    if split[n] != 'test':
        continue
    d = data[n]
    r0, _, _ = ns['score'](ns['rule_gap'](d['t'], 0.55), d['rs'])
    r1, _, _ = ns['score'](ns['rule_track'](d['t'], r, C), d['rs'])
    v = gv.setdefault(gid[n], [0, 0, 0]); v[0] += sum(r0); v[1] += sum(r1); v[2] += len(r0)
vals = list(gv.values())
diff = lambda vs: (sum(v[1] for v in vs) - sum(v[0] for v in vs)) / sum(v[2] for v in vs)
lo, hi = ns['boot'](vals, diff, 1)
print(f'   test R0 {sum(v[0] for v in vals)} R1 {sum(v[1] for v in vals)} of {sum(v[2] for v in vals)}; diff {diff(vals):+.4f} [{lo:+.4f}, {hi:+.4f}]')

# audio
sos = butter(4, [2000, 24000], btype='bandpass', fs=96000, output='sos')
auc = ns['auc']
rng = np.random.default_rng(3)


def sepf(A, B):
    return 2 * max(abs(auc(A[:, 0], B[:, 0]) - .5), abs(auc(A[:, 1], B[:, 1]) - .5))


def chance(A, B, k=500):
    X = np.vstack([A, B]); na = len(A); h = 0
    for _ in range(k):
        p = rng.permutation(len(X)); h += sepf(X[p[:na]], X[p[na:]]) >= .8
    return h / k

reasons = {'duplicate row in pair': 0, 'a row has <3 clicks after 3 ms rule': 0}
res = {'strict': [[], []], 'loose': [[], []]}
for n in files:
    d = data[n]; rows = d['rows']; rs = d['rs']
    x, fs = sf.read(os.path.join(D, 'wav', n + '.WAV'), dtype='float64')
    if x.ndim == 2:
        x = x[:, 0]
    y = sosfiltfilt(sos, x)
    allc = sorted((tt, ri) for ri, rr in enumerate(rows) for tt in rr)
    times = np.array([a for a, _ in allc]); owners = np.array([b for _, b in allc])

    def feats(ri, tol):
        out = []
        for tt in rows[ri]:
            if ((np.abs(times - tt) < tol) & (owners != ri)).any():
                continue
            c = int(round(tt * fs)); h = int(round(0.0015 * fs))
            a0 = max(c - h, 0); seg = y[a0:c + h + 1]; pk = a0 + int(np.argmax(np.abs(seg)))
            s0 = pk - 48
            if s0 < 0 or s0 + 192 > len(y):
                continue
            Fm = np.abs(np.fft.rfft(y[s0:s0 + 192] * np.hanning(192))); fr = np.fft.rfftfreq(192, 1 / fs)
            m = (fr >= 2000) & (fr <= 24000)
            out.append((20 * math.log10(abs(y[pk]) + 1e-12), float((Fm[m] * fr[m]).sum() / Fm[m].sum())))
        return np.array(out).reshape(-1, 2)
    ov = set(i for p in d['pairs'] for i in p)
    for mode, tol in (('strict', 0.003), ('loose', 0.0005)):
        F = [feats(i, tol) for i in range(len(rows))]
        for a, b in d['pairs']:
            ok = len(F[a]) >= 3 and len(F[b]) >= 3
            if mode == 'strict' and not ok:
                dup = any(sum(1 for s in rs if s == rs[i]) > 1 for i in (a, b))
                reasons['duplicate row in pair' if dup else 'a row has <3 clicks after 3 ms rule'] += 1
            if ok:
                res[mode][0].append((gid[n], sepf(F[a], F[b]) >= .8, chance(F[a], F[b]), len(F[a]) + len(F[b])))
        for i in range(len(rows)):
            if i not in ov and len(rows[i]) >= 6 and len(F[i]) >= 6:
                res[mode][1].append((gid[n], sepf(F[i][0::2], F[i][1::2]) >= .8, chance(F[i][0::2], F[i][1::2]), len(F[i])))
print('2. pairs not eligible (plan rule):', reasons)
for mode in ('strict', 'loose'):
    P, Cn = res[mode]
    op = sum(p[1] for p in P); ep = sum(p[2] for p in P)
    oc = sum(c[1] for c in Cn); ec = sum(c[2] for c in Cn)
    print(f'{"3/4" if mode == "loose" else "4"}. {mode} exclusion: pairs {op}/{len(P)} separated, size-matched chance {ep:.1f} ({ep / len(P):.3f}); '
          f'controls {oc}/{len(Cn)}, chance {ec:.1f} ({ec / len(Cn):.3f}); median clicks per pair {np.median([p[3] for p in P]):.0f}, per control {np.median([c[3] for c in Cn]):.0f}')
    G = sorted(set(gid.values()))
    gvals = [(sum(p[1] for p in P if p[0] == g), sum(p[2] for p in P if p[0] == g), sum(1 for p in P if p[0] == g)) for g in G]
    gvals = [v for v in gvals if v[2]]
    f = lambda vs: (sum(v[0] for v in vs) - sum(v[1] for v in vs)) / sum(v[2] for v in vs)
    lo, hi = ns['boot'](gvals, f, 4)
    print(f'   pairs: observed minus size-matched chance share {f(gvals):+.4f} [{lo:+.4f}, {hi:+.4f}] over {len(gvals)} groups')
