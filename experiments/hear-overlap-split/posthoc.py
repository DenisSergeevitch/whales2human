"""Post hoc checks (written 2026-12-25 after (A) and (B) were scored; not part of the plan).

1. Duplicate rows: rows whose de-duplicated click sets are identical are the same listed call twice.
   Recount (A) recall and (B) shares with each distinct click set counted once.
2. Echo-like pairs: an interleaved pair whose rows have the same number of clicks and every aligned
   inter-click gap within 5 ms (a delayed copy keeps the gaps). Recount (B) without them.
Usage: python3 -I posthoc.py <S62R folder>
"""
import os, sys
import numpy as np

D = sys.argv[1]
sys.argv = [sys.argv[0], D]
here = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(here, 'split.py')).read().replace('\nmain()\n', '\n')
ns = {'__file__': os.path.join(here, 'split.py'), '__name__': 'sp'}
exec(compile(src, 'split.py', 'exec'), ns)
import glob, math
import soundfile as sf
from scipy.signal import butter, sosfiltfilt

files = sorted(os.path.basename(f)[:-4] for f in glob.glob(os.path.join(D, '*.xls')))
gl = ns['groups'](files)
gid = {n: i for i, g in enumerate(gl) for n in g}
split = {n: ('dev' if gid[n] % 2 == 0 else 'test') for n in files}
G_, R_, C_ = 0.55, 3, 0.6  # constants chosen on dev by split.py

ndup = 0; nrows = 0; ndist = 0; pair_dist = 0; pair_all = 0
A0 = {'dev': [0, 0], 'test': [0, 0]}; A1 = {'dev': [0, 0], 'test': [0, 0]}
gv = {}
data = {}
for n in files:
    rows = ns['read_rows'](os.path.join(D, n + '.xls'))
    t, rs, shared = ns['dedup'](rows)
    prs = ns['interleaved_pairs'](rows)
    nrows += len(rows)
    first = {}
    keep = []
    for i, s in enumerate(rs):
        if s in first:
            ndup += 1
        else:
            first[s] = i; keep.append(i)
    ndist += len(keep)
    rep0, _, _ = ns['score'](ns['rule_gap'](t, G_), rs)
    rep1, _, _ = ns['score'](ns['rule_track'](t, R_, C_), rs)
    p = split[n]
    for i in keep:
        A0[p][0] += rep0[i]; A0[p][1] += 1; A1[p][0] += rep1[i]; A1[p][1] += 1
    if p == 'test':
        v = gv.setdefault(gid[n], [0, 0, 0])
        v[0] += sum(rep0[i] for i in keep); v[1] += sum(rep1[i] for i in keep); v[2] += len(keep)
    # distinct pairs: by click-set identity, unordered
    dp = set()
    for a, b in prs:
        if rs[a] != rs[b]:
            dp.add(frozenset((rs[a], rs[b])))
    pair_all += len(prs); pair_dist += len(dp)
    data[n] = (rows, rs, prs)
print(f'rows {nrows}; exact duplicate rows {ndup}; distinct listed calls {ndist}')
print(f'interleaved pairs {pair_all}; distinct pairs of distinct calls {pair_dist}')
for p in ('dev', 'test'):
    print(f'(A, distinct calls) {p}: R0 {A0[p][0]}/{A0[p][1]} = {A0[p][0] / A0[p][1]:.3f}  R1 {A1[p][0]}/{A1[p][1]} = {A1[p][0] / A1[p][1]:.3f}')
vals = list(gv.values())
diff = lambda vs: (sum(v[1] for v in vs) - sum(v[0] for v in vs)) / sum(v[2] for v in vs)
lo, hi = ns['boot'](vals, diff, 1)
print(f'(A, distinct calls) test diff {diff(vals):+.4f} [{lo:+.4f}, {hi:+.4f}]')

# audio with distinct pairs and echo flag
sos = butter(4, [2000, 24000], btype='bandpass', fs=96000, output='sos')
auc = ns['auc']
P = []; Cn = []
for n in files:
    rows, rs, prs = data[n]
    x, fs = sf.read(os.path.join(D, 'wav', n + '.WAV'), dtype='float64')
    if x.ndim == 2:
        x = x[:, 0]
    y = sosfiltfilt(sos, x)
    allc = sorted((tt, ri) for ri, rr in enumerate(rows) for tt in rr)
    times = np.array([a for a, _ in allc]); owners = np.array([b for _, b in allc])

    def feats(ri):
        out = []
        for tt in rows[ri]:
            # same exclusion as split.py, but duplicates of the same call do not exclude each other
            near = (np.abs(times - tt) < 0.003) & np.array([rs[o] != rs[ri] for o in owners])
            if near.any():
                continue
            c = int(round(tt * fs)); h = int(round(0.0015 * fs))
            seg = y[c - h:c + h + 1]; pk = c - h + int(np.argmax(np.abs(seg)))
            lvl = 20 * math.log10(abs(y[pk]) + 1e-12)
            s0 = pk - 48; w = y[s0:s0 + 192] * np.hanning(192)
            Fm = np.abs(np.fft.rfft(w)); fr = np.fft.rfftfreq(192, 1 / fs); m = (fr >= 2000) & (fr <= 24000)
            out.append((lvl, float((Fm[m] * fr[m]).sum() / Fm[m].sum())))
        return np.array(out)
    F = [feats(i) for i in range(len(rows))]
    seen = set()
    for a, b in prs:
        key = frozenset((rs[a], rs[b]))
        if rs[a] == rs[b] or key in seen:
            continue
        seen.add(key)
        if len(F[a]) >= 3 and len(F[b]) >= 3:
            s = 2 * max(abs(auc(F[a][:, 0], F[b][:, 0]) - .5), abs(auc(F[a][:, 1], F[b][:, 1]) - .5))
            echo = len(rows[a]) == len(rows[b]) and np.max(np.abs(np.diff(rows[a]) - np.diff(rows[b]))) < 0.005
            dlev = float(np.median(F[b][:, 0]) - np.median(F[a][:, 0]))
            P.append((n, gid[n], s, echo, dlev))
    ov = set(i for pr in prs for i in pr); seenc = set()
    for i in range(len(rows)):
        if i not in ov and len(rows[i]) >= 6 and len(F[i]) >= 6 and rs[i] not in seenc:
            seenc.add(rs[i])
            s = 2 * max(abs(auc(F[i][0::2, 0], F[i][1::2, 0]) - .5), abs(auc(F[i][0::2, 1], F[i][1::2, 1]) - .5))
            Cn.append((n, gid[n], s))
sp = sum(p[2] >= .8 for p in P); sc = sum(c[2] >= .8 for c in Cn)
ne = sum(p[3] for p in P)
print(f'(B, distinct) separated pairs {sp}/{len(P)} = {sp / len(P):.3f}; control {sc}/{len(Cn)} = {sc / len(Cn):.3f}')
print(f'echo-like distinct pairs (same count, all gaps within 5 ms): {ne}; of them separated {sum(p[2] >= .8 for p in P if p[3])}')
Pn = [p for p in P if not p[3]]
print(f'(B, distinct, no echo-like) separated {sum(p[2] >= .8 for p in Pn)}/{len(Pn)} = {sum(p[2] >= .8 for p in Pn) / len(Pn):.3f}')
for lab, sel in (('test', 'test'), ('dev', 'dev')):
    Q = [p for p in Pn if split[p[0]] == sel]; Cq = [c for c in Cn if split[c[0]] == sel]
    print(f'   {lab}: pairs {sum(p[2] >= .8 for p in Q)}/{len(Q)}  control {sum(c[2] >= .8 for c in Cq)}/{len(Cq)}')
Gs = sorted(set(gid.values()))
gvals = [(sum(p[2] >= .8 for p in Pn if p[1] == g), sum(1 for p in Pn if p[1] == g),
          sum(c[2] >= .8 for c in Cn if c[1] == g), sum(1 for c in Cn if c[1] == g)) for g in Gs]
def dshare(vs):
    a = sum(v[1] for v in vs); b = sum(v[3] for v in vs)
    return 0.0 if a == 0 or b == 0 else sum(v[0] for v in vs) / a - sum(v[2] for v in vs) / b
lo, hi = ns['boot'](gvals, dshare, 2)
print(f'(B, distinct, no echo-like) diff {dshare(gvals):+.4f} [{lo:+.4f}, {hi:+.4f}]')
dl = np.array([p[4] for p in Pn])
print(f'later row quieter than earlier in {int((dl < 0).sum())}/{len(dl)} distinct pairs; median level difference {np.median(dl):+.1f} dB')
print('not separated (file, group):', [(p[0], round(p[2], 2)) for p in Pn if p[2] < .8])
