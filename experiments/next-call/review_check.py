"""Second check, by another agent. Written from plan.md; it imports nothing from finder.py, plant.py or placed.py.
  python3 -I review_check.py recount TRIALS BANK     tables, ranges and verdicts of part 1 from the raw trials; loudness of what was planted
  python3 -I review_check.py missed LISTS            part 2 with an own search for places
  python3 -I review_check.py fetch SOUND             24 test files (3 days), 110 MB
  python3 -I review_check.py plant OUT LISTS SOUND   part 1 again: calls added to the SOUND, every background from the start of the file
Only the network's weights and limits, and the clips, are taken from the first agent's files (OUT/model.npz, OUT/bank.npz).
"""
import sys, os, json, csv, glob, subprocess, urllib.request
from collections import defaultdict
import numpy as np
B = [(0, 2), (2, 5), (5, 10), (10, 20), (20, 30), (30, 60)]
RULES = ('file', 'run', 'gpl')
head = '  '.join('%d-%d s' % b for b in B)

def recount(trials, bank):
    R = [json.loads(l) for l in open(trials)]; days = sorted({r['day'] for r in R}); ix = {d: i for i, d in enumerate(days)}
    print('planted', sum(r['kind'] != 'skip' for r in R), '| days', len(days), '| files', len({r['sound'] for r in R}), '| delays:', head)
    rng = np.random.default_rng(404); pick = rng.integers(0, len(days), (4000, len(days)))
    for rule in RULES:
        lone = defaultdict(list)
        for r in R:
            if r['kind'] == 'lone': lone[r['day'], r['rec']].append(r[rule])
        a = [v for q in lone.values() for v in q]; print(rule, 'lone found %d of %d = %.3f' % (sum(a), len(a), np.mean(a))); keep = {}
        for kind in ('both', 'after', 'before', 'other after', 'other before'):
            got = np.zeros((len(days), 6)); due = np.zeros((len(days), 6))
            for r in R:
                if r['kind'] != kind: continue
                q = lone[r['day'], r['rec']]
                if kind != 'both' and len(q) < 10: continue
                got[ix[r['day']], r['bin']] += r[rule]; due[ix[r['day']], r['bin']] += r[rule + '0'] if kind == 'both' else np.mean(q)
            L = 100 * (1 - got.sum(0) / due.sum(0)); W = 100 * (1 - got[pick].sum(1) / due[pick].sum(1)); lo, hi = np.percentile(W, [2.5, 97.5], 0); keep[kind] = lo, hi
            print('  %-13s' % kind + '  '.join('%5.1f (%5.1f, %5.1f)' % z for z in zip(L, lo, hi)))
        print('  verdict      ' + ', '.join('deaf' if keep['both'][0][k] > 20 and keep['after'][0][k] > 20 else 'not deaf' if keep['both'][1][k] < 20 and keep['after'][1][k] < 20 else 'open' for k in range(6)))
    s = np.load(bank)['snr'][:, 0]; q = np.array([r['qa'] for r in R if r['kind'] == 'both'])
    print('loudness over noise, share at or above 10, 15, 20, 25, 30 dB: listed calls (%d) ' % len(s) + ', '.join('%.2f%%' % (100 * np.mean(s >= v)) for v in (10, 15, 20, 25, 30)) + ' | first calls planted in "both" (%d) ' % len(q) + ', '.join('%.2f%%' % (100 * np.mean(q >= v)) for v in (10, 15, 20, 25, 30)))
    for kind in ('after', 'before'):
        print('passed over,', kind + ':', ', '.join('%.0f%%' % (100 * n / (n + m)) for n, m in ((sum(r['kind'] == 'skip' and r['of'] == kind and r['bin'] == k for r in R), sum(r['kind'] == kind and r['bin'] == k for r in R)) for k in range(6))))

# ---- part 2
LAT = np.array([41.9337, 41.9466, 41.8413, 41.8397, 41.8949]); LON = np.array([-70.2286, -70.4002, -70.4693, -70.3148, -70.3592])
def missed(folder):
    """places on a 0.5 km net, 25 km round the middle; four times fit when some place leaves all of them within 0.3 s of a common start"""
    x = (LON - LON.mean()) * 111.32 * np.cos(np.radians(LAT.mean())); y = (LAT - LAT.mean()) * 111.2; g = np.arange(-25, 25.01, .5); P = np.array([(a, b) for a in g for b in g if a * a + b * b <= 625])
    T = np.hypot(P[:, :1] - x, P[:, 1:] - y) / 1.47; D = np.hypot(x[:, None] - x, y[:, None] - y) / 1.47; Z = []; n = 0
    for f in sorted(glob.glob(os.path.join(folder, '*.selections.txt'))):
        if os.path.basename(f)[:8] in ('20190228', '20190328', '20190425'): continue
        E = [[] for _ in range(5)]; day = np.zeros((2, 6, 2)); far = np.zeros(2); used = 0
        for r in csv.DictReader(open(f), delimiter='\t'):
            if float(r['Score']) >= .75: E[int(r['Channel']) - 1].append(.5 * (float(r['Begin Time (s)']) + float(r['End Time (s)'])))
        E = [np.sort(e) for e in E]
        for m in range(5):
            o = [c for c in range(5) if c != m]; cand = []
            if min(len(E[c]) for c in o) == 0: continue
            To = T[:, o]
            for t in E[o[0]]:
                w = [E[c][(E[c] > t - D[o[0], c] - .3) & (E[c] < t + D[o[0], c] + .3)] for c in o[1:]]
                if min(map(len, w)) == 0 or len(w[0]) * len(w[1]) * len(w[2]) > 200: continue
                for a in w[0]:
                    for b in w[1]:
                        for c in w[2]:
                            s = np.array([t, a, b, c]) - To; e = s.max(1) - s.min(1); i = e.argmin()
                            if e[i] < .3: cand.append((e[i], s[i].mean() + T[i, m], t, a, b, c))
            cand.sort(); taken = [set(), set(), set(), set()]; due = []
            for z in cand:
                if any(z[2 + j] in taken[j] for j in range(4)): continue
                for j in range(4): taken[j].add(z[2 + j])
                due.append(z[1])
            if len(due) < 20 or len(E[m]) < 20: continue
            due = np.array(due); e = E[m]; i = np.searchsorted(e, due); near = np.concatenate([e[np.clip(i, 0, len(e) - 1)] - due, e[np.clip(i - 1, 0, len(e) - 1)] - due]); near = near[np.abs(near) < 2.5]
            if len(near) < 10: continue
            s = max(np.arange(-20, 21) / 10, key=lambda v: np.sum(np.abs(near - v) < .5)); used += len(due)
            for p in due + s:
                k = np.abs(e - p) <= 1; hit = k.any(); u = p - e[(e < p) & ~k]; v = e[(e > p) & ~k] - p; u = u.min() if len(u) else 1e9; v = v.min() if len(v) else 1e9
                if u >= 60 and v >= 60: far += hit, 1
                for j, q in enumerate((u, v)):
                    for h, (lo, hi) in enumerate(B):
                        if max(lo, 1) <= q < hi: day[j, h] += hit, 1
        if used: Z.append((day, far)); n += used
    S = np.array([z[0] for z in Z]); F = np.array([z[1] for z in Z]); pick = np.random.default_rng(5).integers(0, len(Z), (3000, len(Z)))
    print('part 2: days %d, placed calls %d, nothing within 60 s: listed %.3f of %d' % (len(Z), n, F[:, 0].sum() / F[:, 1].sum(), F[:, 1].sum()), '| delays (the first is 1-2 s):', head)
    r = lambda A, j: A[..., j, :, 0] / A[..., j, :, 1]; s = S.sum(0); W = S[pick].sum(1); f = F[pick].sum(1); f = (f[:, 0] / f[:, 1])[:, None]
    for nm, j in (('after', 0), ('before', 1)): print('  listed %-7s' % nm + '  '.join('%.3f of %d' % (a, b) for a, b in zip(r(s, j), s[j, :, 1])))
    for nm, a, b in (('loss after, %', 1 - r(s, 0) / (F[:, 0].sum() / F[:, 1].sum()), 1 - r(W, 0) / f), ('after against before, %', 1 - r(s, 0) / r(s, 1), 1 - r(W, 0) / r(W, 1))):
        lo, hi = np.percentile(b, [2.5, 97.5], 0); print('  %-24s' % nm + '  '.join('%.1f (%.1f, %.1f)' % z for z in zip(100 * a, 100 * lo, 100 * hi)))

# ---- part 1 again in the sound itself
DAYS = ('20190317', '20190418', '20190508'); FILES = ['%s_%02d3000' % (d, h) for d in DAYS for h in range(1, 24, 3)]
WEB = 'https://storage.googleapis.com/noaa-passive-bioacoustic/dclde/2027/dclde2027_acoustic_monitoring_in_cape_cod_bay/audio/85941ORSUCCB01_002K_M05_multi_%sZ.flac'
def fetch(folder):
    os.makedirs(folder, exist_ok=True)
    for f in FILES:
        p = os.path.join(folder, f + '.flac')
        if not os.path.exists(p): b = urllib.request.urlopen(WEB % f, timeout=120).read(); open(p, 'wb').write(b)
WIN = .5 - .5 * np.cos(2 * np.pi * np.arange(256) / 256); DT = .032
def spec(x):
    n = (len(x) - 256) // 64 + 1; i = np.arange(256)[None] + 64 * np.arange(n)[:, None]
    return np.abs(np.fft.rfft(x[i] * WIN, axis=1)[:, 6:40])
def second(A):
    p = (A[:, 3:26] ** 2).sum(1); c = np.concatenate([[0], np.cumsum(p)]); o = np.full(len(p), np.nan); o[16:len(p) - 16] = (c[33:] - c[:-33]) / 33; return o
def ema(S, a, m):
    out = np.empty_like(S)
    for i in range(len(S)): out[i] = m; m = m + a * (S[i] - m)
    return out
def pictures(A):
    S = 20 * np.log10(A + 1); a = 1 - .15 ** (DT / 10); out = {'file': S - np.median(S, 0), 'run': S - ema(S, a, np.median(S[:300], 0))}
    n = int(60 / DT); nb = max(1, len(A) // n); G = np.empty_like(S)
    for k in range(nb):
        u, v = k * n, (k + 1) * n if k < nb - 1 else len(A); Q = np.sort(A[u:v], 0); h = len(Q) // 2; j = (Q[h:] - Q[:len(Q) - h]).argmin(0); mu = np.array([Q[j[c]:j[c] + h, c].mean() for c in range(Q.shape[1])]); G[u:v] = S[u:v] - 20 * np.log10(mu + 1)
    out['gpl'] = G; e = DT / 10.67; P = (A + 1) ** 2; out['power'] = 10 * np.log10(P) - 10 * np.log10(ema(P, e, np.median(P[:300], 0) * 1.44)) + 2.5
    return out
def net(m, V, c):
    V = np.clip(V, -5, 25); H = (V[:-1] + V[1:]) / 20; X = H[c[:, None] - 28 + np.arange(0, 56, 2)[None]].reshape(len(c), -1)
    return np.maximum((X - m[0]) / m[1] @ m[2] + m[3], 0) @ m[4] + m[5][0]
def peaks(c, s, th, gap):
    o = []
    for i in np.argsort(-s, kind='stable'):
        if s[i] <= th: break
        if all(abs(c[i] - j) * DT >= gap for j in o): o.append(c[i])
    return np.array(sorted(o), float)
def plant(OUT, LISTS, SOUND):
    z = np.load(os.path.join(OUT, 'model.npz')); M = {b: [z[b + str(i)] for i in range(6)] for b in RULES}; TH = {b: float(z['th_' + b]) for b in RULES}; M['power'] = M['run']; TH['power'] = TH['run']
    b = np.load(os.path.join(OUT, 'bank.npz')); clips = b['clips'].astype(float); rec = b['meta'][:, 0].astype(int); snr = b['snr'][:, 0]; rng = np.random.default_rng(816); own = []
    for w in clips: q = second(spec(np.concatenate([np.zeros(256), w, np.zeros(256)]))); own.append((int(np.nanargmax(q)) * 64 + 128 - 256, np.nanmax(q)))     # loudest second: its middle, in samples of the clip
    res = defaultdict(lambda: [0, 0]); fine = defaultdict(lambda: [0, 0]); extra = defaultdict(int); hours = 0; NAMES = RULES + ('power',)
    for name in FILES:
        x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', os.path.join(SOUND, name + '.flac'), '-f', 's16le', '-'], capture_output=True, check=True).stdout, '<i2').reshape(-1, 5).astype(float); L = defaultdict(list)
        for r in csv.DictReader(open(os.path.join(LISTS, name[:8] + '.selections.txt')), delimiter='\t'):
            if name in r['Begin File']: o = float(r['File Offset (s)']); L[int(r['Channel']) - 1].append((o, o + float(r['End Time (s)']) - float(r['Begin Time (s)']), float(r['Score'])))
        for ch in range(5):
            y = x[:, ch]; A = spec(y); lev = second(A); T = len(y) / 2000; V = pictures(A); c = np.arange(30, len(A) - 30, 2); hours += T / 3600
            for n in NAMES:
                t = peaks(c, net(M[n], V[n], c), TH[n], 1.) * DT + .064; extra[n] += sum(not any(a - 1.1 < u < e + 1.1 for a, e, _ in L[ch]) for u in t)
            free = np.arange(60, T - 5, .032)
            for a, e, k in L[ch]:
                if k >= .3: free = free[(free < (a + e) / 2 - 5) | (free > (a + e) / 2 + 60)]
            if not len(free): continue
            def add(w, t, q):
                i = rng.choice(np.where(rec != ch)[0]) if w is None else w; f = int(t / DT); base = np.nanmedian(lev[max(0, f - 1875):f + 1875]); s = clips[i] * np.sqrt(10 ** (q / 10) * base / own[i][1]); o = int(t * 2000) - own[i][0]; u = max(0, -o); v = min(len(s), len(y) - o)
                Y = np.zeros(len(y)); Y[o + u:o + v] = s[u:v]; return Y
            for k, (u, v) in enumerate(B):
                for loud in (None, None, None, 30):
                    tb = rng.choice(free); dl = rng.uniform(u, v); ta = tb - dl; fb = int(round((tb - .064) / DT)); w = np.arange(max(30, fb - 78), min(len(A) - 30, fb + 78), 2)
                    if any(np.any(np.abs(peaks(w, net(M[n], V[n], w), TH[n], 1.) - fb) * DT < 1) for n in RULES): continue
                    YB = add(None, tb, rng.choice(snr)); YA = add(None, ta, rng.choice(snr) if loud is None else loud); P0 = pictures(spec(y + YB)); P1 = pictures(spec(y + YB + YA)); fa = fb - dl / DT
                    for n in NAMES:
                        for gap in (1., .5):
                            e0 = peaks(w, net(M[n], P0[n], w), TH[n], gap); e1 = peaks(w, net(M[n], P1[n], w), TH[n], gap); f0 = np.any(np.abs(e0 - fb) * DT <= .5); f1 = np.any((np.abs(e1 - fb) * DT <= .5) & (np.abs(e1 - fb) < np.abs(e1 - fa)))
                            if gap == 1.: res[n, loud, k][0] += f1; res[n, loud, k][1] += f0
                            if k == 0 and loud is None: j = int(dl / .5); fine[n, gap, j][0] += f1; fine[n, gap, j][1] += f0
    print('planted in the sound itself: %d files of %s; loss of the second call in %% (found when alone); delays: %s' % (len(FILES), ', '.join(DAYS), head))
    for loud in (None, 30):
        for n in NAMES: print('  %-6s first call %-15s' % (n, 'as in the list' if loud is None else '30 dB') + '  '.join('%5.1f of %3d' % (100 * (1 - res[n, loud, k][0] / max(1, res[n, loud, k][1])), res[n, loud, k][1]) for k in range(6)))
    print('0 to 2 s in half seconds, entries at least 1.0 s apart (planned rule) / at least 0.5 s apart')
    for n in RULES: print('  %-6s' % n + '  '.join('%.1f-%.1f s: %.0f / %.0f of %d' % (j / 2, j / 2 + .5, *(100 * (1 - fine[n, g, j][0] / max(1, fine[n, g, j][1])) for g in (1., .5)), fine[n, 1., j][1]) for j in range(4)))
    print('entries an hour that touch nothing in the list, nothing planted (%.0f hours): ' % hours + ', '.join('%s %.1f' % (n, extra[n] / hours) for n in NAMES))
if __name__ == '__main__': {'recount': recount, 'missed': missed, 'fetch': fetch, 'plant': plant}[sys.argv[1]](*sys.argv[2:])
