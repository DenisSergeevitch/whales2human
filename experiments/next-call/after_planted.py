"""Chosen after the score, on sound of 28 March, a tuning day. Both calls planted in lone places, as in the row "both".
  python3 -I after_planted.py OUT TUNE
1. How loud must the first call be before a background rule hides the second?
2. The running mean taken of power and not of decibels, fading to 37% in 10.7 s: the memory T-2751 quotes for the finder used
   off Kauai (999 parts old, 1 part new, every 1,024 samples at 96 kHz). A loud call weighs far more in power than in decibels.
3. The same planting done in the sound itself, whole file, from the start: does the short cut in the picture agree?"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from finder import *
from plant import Bank, BINS
NAMES = BGS + ['run, power', 'run, size']
EP = DT / 10.67
def smooth_run(X, h):
    """h = 2: running mean of power; h = 1: of size (amplitude). The added decibels make plain noise read as in the rule "run"."""
    P = (np.abs(X) + 1.).astype(float) ** h; m0 = np.median(P[:300], 0) * (1.44 if h == 2 else 1.06); m, _ = lfilter([EP], [1, -(1 - EP)], P, axis=0, zi=((1 - EP) * m0)[None])
    return (20 / h) * (np.log10(P) - np.log10(np.vstack([m0[None], m[:-1]]))) + (2.5 if h == 2 else 1.5)
def look(C, M, TH, plants, tb, ta):
    lo, hi = tb - int(2.5 / DT), tb + int(2.5 / DT); E = C.entries(M, TH, plants, lo, hi)
    a = max(0, min([lo - PAD] + [f for f, _ in plants]) - int(60 / DT)); X = C.X[a:hi + PAD].copy()
    for f, Y in plants: j0 = max(0, a - f); j1 = min(len(Y), a + len(X) - f); X[f - a + j0:f - a + j1] += Y[j0:j1]
    c = np.arange(lo, hi, STEP)
    for nm, h in (('run, power', 2), ('run, size', 1)): E[nm] = peaks(c, score(M['run'], feat(smooth_run(X, h), c - a)), TH['run'])
    return {b: any(abs(j - tb) * DT <= .5 and (ta is None or abs(j - tb) < abs(j - ta)) for j in E[b]) for b in NAMES}
def main(OUT, T, nf=99):
    M, TH = models(os.path.join(OUT, 'model.npz')); bank = Bank(OUT, M, TH); rng = np.random.default_rng(11); d = '20190328'; L = readlist(os.path.join(T, d + '.selections.txt')); R = {}
    LOUD = [None, 10, 20, 30, 40]; same = diff = 0; W0 = np.load(os.path.join(OUT, 'bank.npz'))['clips'].astype('f')
    for p in tunefiles(T, d)[:int(nf)]:
        x = load(p); s = os.path.basename(p)[:15]
        for c in range(5):
            C = Chan(x[:, c]); free = np.ones(C.n, bool); free[:int(60 / DT)] = False; free[C.n - int(5 / DT):] = False
            for q, a, b, k in L.get(s, []):
                if q == c and k >= .3: i = frame((a + b) / 2); free[max(0, i - int(5 / DT)):i + int(60 / DT)] = False
            sp = np.where(free)[0]
            if not len(sp): continue
            for k, (u, v) in enumerate(BINS):
                for l in LOUD * 3:
                    tb = int(rng.choice(sp)); ta = tb - int(round(rng.uniform(u, v) / DT)); lev = noise(C.bp, tb); B, _ = bank.draw(rng, c, lev, tb); A, qa = bank.draw(rng, c, lev, ta)
                    if l is not None: A = (A[0], A[1] * np.float32(10 ** ((l - qa) / 20)))
                    if any(C.entries(M, TH, [], tb - int(1 / DT), tb + int(1 / DT)).values()): continue
                    f0 = look(C, M, TH, [B], tb, None); f1 = look(C, M, TH, [A, B], tb, ta)
                    for b in NAMES: z = R.setdefault((b, l, k), [0, 0]); z[0] += f1[b]; z[1] += f0[b]
            # 3: one couple a recorder in the sound itself
            w1, w2 = W0[rng.integers(len(W0))], W0[rng.integers(len(W0))]; g = 30 / max(1, np.abs(w1).max()) * x[:, c].std() / 10
            tb = int(rng.choice(sp)); dl = int(rng.uniform(2, 40) / DT); o2 = tb * H; o1 = o2 - dl * H; y = x[:, c].copy(); P = []
            if o1 < N or o2 + 6400 + N > len(y): continue
            for o, w in ((o1, w1 * g * 2), (o2, w2 * g)): y[o:o + 6400] += w; P.append(((o - N) // H, stft(np.concatenate([np.zeros(N, 'f'), w, np.zeros(N, 'f')]))))
            # whole new sound through the finder, against the short cut with the old file's middle values
            f, S = Chan(y).whole(M); Q = C.entries(M, TH, P, tb - 80, tb + 160); mid = o2 / H + 1.2 * FS / H
            for b in BGS:
                g1, g2 = (any(abs(j - mid) * DT <= .6 for j in e) for e in (peaks(f, S[b], TH[b]), Q[b])); same += g1 == g2; diff += g1 != g2
    q = np.random.default_rng(1).choice(bank.snr, 100000); print('first calls in the list at 10, 15, 20, 25 dB or more over noise: ' + ', '.join('%.1f%%' % (100 * (q >= v).mean()) for v in (10, 15, 20, 25)))
    print('loss of the second call in %, and calls found when alone; delays ' + ', '.join('%d to %d' % b for b in BINS))
    for b in NAMES:
        for l in LOUD: print('%-11s first call %-14s' % (b, 'as in the list' if l is None else '%d dB over noise' % l) + ''.join('%8.1f of %3d' % (100 * (1 - R[b, l, k][0] / max(1, R[b, l, k][1])), R[b, l, k][1]) for k in range(6)))
    print('planted in the sound itself against the short cut in the picture: the same answer for the second call in %d of %d' % (same, same + diff))
main(*sys.argv[1:])
