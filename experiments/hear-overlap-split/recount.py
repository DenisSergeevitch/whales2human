"""Independent recount of hear-overlap-split verdicts (A) and (B), written separately from split.py.

Reads every sheet and WAV again, rebuilds rows, pairs, both rules (constants re-chosen on the dev groups)
and the audio separation, and prints the two verdicts.
Usage: python3 -I recount.py <S62R folder>
"""
import os, sys, re, glob, math
import numpy as np
import pandas as pd
import xlrd, soundfile as sf
from scipy.signal import butter, sosfiltfilt
from scipy.stats import mannwhitneyu

D = sys.argv[1]


def sheet(path):
    sh = xlrd.open_workbook(path).sheet_by_index(0)
    out = []
    for r in range(sh.nrows):
        vals = [c.value for c in sh.row(r) if c.ctype == xlrd.XL_CELL_NUMBER]
        if len(vals) > 1:
            out.append(tuple(sorted(vals)))
    return sorted(out)


names = sorted(os.path.splitext(os.path.basename(p))[0] for p in glob.glob(os.path.join(D, '*.xls')))
num = {n: int(n.split('-')[1].rstrip('bc')) for n in names}
# groups: run of numbers with step <= 3 within the same year prefix
order = sorted(names, key=lambda n: (n[:6], num[n], n))
grp = {}; g = -1; prev = None
for n in order:
    if prev is None or n[:6] != prev[:6] or num[n] - num[prev] > 3:
        g += 1
    grp[n] = g; prev = n
part = {n: ('dev' if grp[n] % 2 == 0 else 'test') for n in names}

F = {}
for n in names:
    rows = sheet(os.path.join(D, n + '.xls'))
    # pooled clicks: merge clicks < 0.5 ms apart (chain from the previous kept click)
    flat = sorted((t, i) for i, r in enumerate(rows) for t in r)
    clicks = []; member = []
    for t, i in flat:
        if clicks and t - clicks[-1] < 0.0005:
            member[-1].append(i)
        else:
            clicks.append(t); member.append([i])
    rowset = [frozenset(k for k, m in enumerate(member) if i in m) for i in range(len(rows))]
    pairs = [(i, j) for i in range(len(rows)) for j in range(i + 1, len(rows)) if rows[i][0] < rows[j][0] < rows[i][-1]]
    F[n] = dict(rows=rows, clicks=np.array(clicks), rowset=rowset, pairs=pairs)
print('rows', sum(len(f['rows']) for f in F.values()), 'pairs', sum(len(f['pairs']) for f in F.values()))


def gap_rule(c, g):
    cut = np.flatnonzero(np.diff(c) > g) + 1
    return [frozenset(range(a, b)) for a, b in zip(np.r_[0, cut], np.r_[cut, len(c)])]


def track_rule(c, r, C):
    tr = []
    for k, t in enumerate(c):
        best = None; bestkey = None
        for idx, x in enumerate(tr):
            if t - c[x[-1]] > C or x[-1] < 0:
                continue
            if len(x) == 1:
                cost = math.log(r)
            else:
                cost = abs(math.log((t - c[x[-1]]) / (c[x[-1]] - c[x[-2]])))
                if cost > math.log(r):
                    continue
            key = (cost, -c[x[-1]])
            if bestkey is None or key < bestkey:
                best, bestkey = idx, key
        if best is None:
            tr.append([k])
        else:
            tr[best].append(k)
    return [frozenset(x) for x in tr]


def hits(rule, n):
    out = set(rule(F[n]['clicks']))
    return [rs in out for rs in F[n]['rowset']]


def rec(rule, ns):
    h = [x for n in ns for x in hits(rule, n)]
    return sum(h) / len(h)


dev = [n for n in names if part[n] == 'dev']; test = [n for n in names if part[n] == 'test']
g = max(((rec(lambda c: gap_rule(c, gg), dev), -gg) for gg in [round(0.10 + 0.05 * i, 2) for i in range(29)]))
gg = -g[1]
t = max(((rec(lambda c: track_rule(c, r, C), dev), -r, -C) for r in (1.5, 2, 3, 4, 6) for C in (0.6, 0.8, 1.0, 1.2, 1.5)))
rr, CC = -t[1], -t[2]
print('chosen g', gg, 'r', rr, 'C', CC)
tab = pd.DataFrame([dict(n=n, g=grp[n], h0=a, h1=b) for n in test for a, b in zip(hits(lambda c: gap_rule(c, gg), n), hits(lambda c: track_rule(c, rr, CC), n))])
by = tab.groupby('g')[['h0', 'h1']].agg(['sum', 'count'])
obs = (tab.h1.sum() - tab.h0.sum()) / len(tab)
rng = np.random.default_rng(1); G = by.index.values; bs = []
for _ in range(2000):
    s = by.loc[rng.choice(G, len(G))]
    bs.append((s[('h1', 'sum')].sum() - s[('h0', 'sum')].sum()) / s[('h0', 'count')].sum())
lo, hi = np.percentile(bs, [2.5, 97.5])
print(f'(A) test R0 {tab.h0.sum()}/{len(tab)} R1 {tab.h1.sum()}/{len(tab)} diff {obs:+.4f} [{lo:+.4f}, {hi:+.4f}] ->', 'PASS' if lo > 0 else 'FAIL')

sos = butter(4, [2000, 24000], 'bandpass', fs=96000, output='sos')
recs = []
for n in names:
    a, fs = sf.read(os.path.join(D, 'wav', n + '.WAV'))
    if a.ndim > 1:
        a = a[:, 0]
    y = sosfiltfilt(sos, a); rows = F[n]['rows']
    marks = np.array([(t, i) for i, r in enumerate(rows) for t in r])
    feat = []
    for i, r in enumerate(rows):
        f = []
        for t in r:
            other = marks[(marks[:, 1] != i)]
            if len(other) and np.min(np.abs(other[:, 0] - t)) < 0.003:
                continue
            c = round(t * fs); w = y[c - 144:c + 145]
            p = c - 144 + int(np.argmax(np.abs(w)))
            seg = y[p - 48:p + 144]
            if len(seg) < 192:
                continue
            sp = np.abs(np.fft.rfft(seg * np.hanning(192))); fr = np.fft.rfftfreq(192, 1 / fs)
            sel = (fr >= 2000) & (fr <= 24000)
            f.append((20 * np.log10(abs(y[p]) + 1e-12), (sp[sel] * fr[sel]).sum() / sp[sel].sum()))
        feat.append(np.array(f))
    ovr = {x for p in F[n]['pairs'] for x in p}

    def sep(A, B):
        s = 0
        for k in (0, 1):
            u = mannwhitneyu(A[:, k], B[:, k], alternative='two-sided').statistic / (len(A) * len(B))
            s = max(s, 2 * abs(u - .5))
        return s
    for i, j in F[n]['pairs']:
        if len(feat[i]) >= 3 and len(feat[j]) >= 3:
            recs.append(dict(g=grp[n], kind='pair', s=sep(feat[i], feat[j])))
    for i in range(len(rows)):
        if i not in ovr and len(rows[i]) >= 6 and len(feat[i]) >= 6:
            recs.append(dict(g=grp[n], kind='ctrl', s=sep(feat[i][0::2], feat[i][1::2])))
A = pd.DataFrame(recs); A['hit'] = A.s >= 0.8
P = A[A.kind == 'pair']; Cc = A[A.kind == 'ctrl']
d = P.hit.mean() - Cc.hit.mean()
rng = np.random.default_rng(2); G = np.array(sorted(set(grp.values()))); bs = []
for _ in range(2000):
    pick = rng.choice(G, len(G))
    s = pd.concat([A[A.g == x] for x in pick])
    sp, sc = s[s.kind == 'pair'], s[s.kind == 'ctrl']
    bs.append(sp.hit.mean() - sc.hit.mean() if len(sp) and len(sc) else 0.0)
lo, hi = np.percentile(bs, [2.5, 97.5])
print(f'(B) pairs {P.hit.sum()}/{len(P)} ctrl {Cc.hit.sum()}/{len(Cc)} diff {d:+.4f} [{lo:+.4f}, {hi:+.4f}] ->', 'PASS' if lo > 0 else 'FAIL')
