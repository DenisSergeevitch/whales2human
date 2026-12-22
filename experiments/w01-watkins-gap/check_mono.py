"""Separate recount of the front end: mono eligible openings per date, written from the detector
text (40 kHz read, band-pass 2-15 kHz, Teager-Kaiser, 0.5 ms average, K = 20 MAD per 2 s block,
10 ms spacing, reference = channel with the best median peak-to-median envelope ratio, trains
split at 0.6 s) and the opening rule of discoveries/closing.md, importing nothing from this
folder. Written separately by an internal reviewer of this PR (a separate Claude session for the
same owner, not independent of us). It checks the shared front end that check.py takes from
sep.py; the delay-based separation itself is checked only by the injection control.
usage: python3 -I check_mono.py D groups.txt O   (compares with O/by_date.csv; prints per-date counts only)"""
import sys, os, collections
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfiltfilt

FS = 40000

def envelope(x):
    sos = butter(4, [2000, 15000], btype='bandpass', fs=FS, output='sos')
    y = sosfiltfilt(sos, x)
    t = np.zeros_like(y); t[1:-1] = y[1:-1] * y[1:-1] - y[:-2] * y[2:]
    t = np.sqrt(np.maximum(t, 0.0))
    w = 20                                  # 0.5 ms
    c = np.concatenate([[0.0], np.cumsum(t)])
    i = np.arange(len(t)); lo = np.clip(i - w // 2, 0, len(t)); hi = np.clip(i - w // 2 + w, 0, len(t))
    return (c[hi] - c[lo]) / w

def peaks(e, k=20.0):
    nb = 2 * FS; thr = np.empty_like(e)
    for s in range(0, len(e), nb):
        b = e[s:s + nb]; m = np.median(b); thr[s:s + nb] = m + k * (np.median(np.abs(b - m)) + 1e-12)
    # local maxima (plateaus: middle sample), above threshold
    d = np.diff(e); cand = []
    i = 1; n = len(e)
    up = np.where((d[:-1] > 0) & (d[1:] <= 0))[0] + 1
    for p in up:
        q = p
        while q + 1 < n and e[q + 1] == e[p]:
            q += 1
        if q + 1 < n and e[q + 1] < e[p]:
            cand.append((p + q) // 2)
    cand = np.array(sorted(set(cand)), int)
    cand = cand[e[cand] >= thr[cand]]
    # greedy: highest first, suppress others within 10 ms
    keep = np.ones(len(cand), bool); order = np.argsort(-e[cand], kind='stable')
    for j in order:
        if not keep[j]:
            continue
        p = cand[j]
        lo = np.searchsorted(cand, p - 400 + 1); hi = np.searchsorted(cand, p + 400 - 1, side='right')
        for m in range(lo, hi):
            if m != j:
                keep[m] = False
    return cand[keep]

def opening(g):
    if len(g) < 8: return False
    q = list(g[:8])
    if min(q) < 0.015 - 1e-8 or q[0] > 0.23 + 1e-7 or q[1] > 0.23 + 1e-7: return False
    j = 0 if q[0] >= q[1] else 1
    six = sorted(q[j + 1:j + 7] if q[j] >= 0.1 - 1e-10 else q[:6])
    p = 0.5 * (six[2] + six[3])
    return 0.03 <= p <= 0.06

def mono(D, cuts):
    xs = [sf.read(os.path.join(D, c + '.flac'), always_2d=True)[0][:, 0] for c in cuts]
    n = min(len(x) for x in xs); best = None
    for x in xs:
        e = envelope(x[:n]); p = peaks(e)
        r = float(np.median(e[p]) / np.median(e)) if len(p) else 0.0
        if best is None or r > best[0]:
            best = (r, p)
    t = best[1] / FS
    el = 0; start = 0
    for i in range(1, len(t) + 1):
        if i == len(t) or t[i] - t[i - 1] >= 0.6:
            tr = t[start:i]
            if len(tr) >= 9 and opening(np.diff(tr[:9])): el += 1
            start = i
    return el, n / FS / 60

D, G, O = sys.argv[1], sys.argv[2], sys.argv[3]
per = collections.OrderedDict()
for line in open(G):
    f = line.split()
    if not f: continue
    e, m = mono(D, f[4:8]); a = per.setdefault(f[1], [0, 0.0]); a[0] += e; a[1] += m
    print('group', f[0], 'done', flush=True)
import csv
ref = {r['date']: r for r in csv.DictReader(open(os.path.join(O, 'by_date.csv')))}
same = 0
for d, (e, m) in per.items():
    ok = e == int(ref[d]['mono_elig']) and abs(m - float(ref[d]['minutes'])) < 0.006
    same += ok
    print(d, 'mono eligible', e, 'minutes', round(m, 2), '| main:', ref[d]['mono_elig'], ref[d]['minutes'], 'agree' if ok else 'DIFFER')
print('mono agreement with the main scripts:', same, 'of', len(per), 'dates')
sys.exit(0 if same == len(per) else 1)
