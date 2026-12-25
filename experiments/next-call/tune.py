"""Build the finder and the bank of calls to plant, on days kept apart.
  python3 -I tune.py fetch TUNE            80 sound files and 4 lists, 370 MB
  python3 -I tune.py bank TUNE OUT         calls to plant and the spread of loudness   -> OUT/bank.npz
  python3 -I tune.py train TUNE OUT        three networks                              -> OUT/model.npz
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from finder import *

def do_fetch(T):
    os.makedirs(T, exist_ok=True)
    for d in TUNE + ['20190530']:
        fetch(T, d)
        for h in (range(24) if d in TUNE else range(1, 24, 3)): fetch(T, '%s_%02d1500' % (d, h))

def do_bank(T, OUT):
    snr = []; clips = []; meta = []
    for d in TUNE:
        L = readlist(os.path.join(T, d + '.selections.txt'))
        for p in tunefiles(T, d):
            s = os.path.basename(p)[:15]; x = load(p)
            for c in range(5):
                q = [z for z in L.get(s, []) if z[0] == c]
                al = np.array(sorted((a + b) / 2 for _, a, b, k in q if k >= .3))
                X = stft(x[:, c]); bp = bandpow(X)
                for _, a, b, k in sorted(q, key=lambda z: z[1] + z[2]):
                    if k < .75: continue
                    t = (a + b) / 2; i = frame(t)
                    if i < 60 or i > len(X) - 90: continue
                    v = 10 * np.log10(max(np.nanmax(bp[i - 5:i + 6]) / noise(bp, i) - 1, .03)); snr.append((v, c, int(d)))
                    if v > 14 and k >= .95 and np.sum(np.abs(al - t) < 4) == 1:
                        i = i - 5 + int(np.nanargmax(bp[i - 5:i + 6])); o = int(i * H + N / 2 - 1.2 * FS); w = x[o:o + int(3.2 * FS), c].copy()
                        if len(w) < int(3.2 * FS): continue
                        r = np.hanning(int(.4 * FS)); n = len(r) // 2; w -= w.mean(); w[:n] *= r[:n]; w[-n:] *= r[-n:]
                        clips.append(w); meta.append((c, int(d), v))
    snr = np.array(snr); print('listed calls', len(snr), '| loudness over noise in dB, 5 25 50 75 95%:', np.percentile(snr[:, 0], [5, 25, 50, 75, 95]).round(1))
    print('clean loud calls to plant:', len(clips))
    np.savez(os.path.join(OUT, 'bank.npz'), snr=snr, clips=np.array(clips), meta=np.array(meta))

def examples(T, d, rng):
    out = {b: [] for b in BGS}; Y = []; L = readlist(os.path.join(T, d + '.selections.txt'))
    for p in tunefiles(T, d):
        s = os.path.basename(p)[:15]; x = load(p)
        for c in range(5):
            C = Chan(x[:, c]); n = C.n; e = [z for z in L.get(s, []) if z[0] == c]
            pos = np.array([frame((a + b) / 2) for _, a, b, q in e if q >= .75 and b - a < 2.2], int)
            occ = np.zeros(n, bool)
            for _, a, b, q in e: occ[max(0, frame(a - 1.6)):max(0, frame(b + 1.6))] = 1
            neg = rng.choice(np.where(~occ)[0], 60) if (~occ).sum() > 100 else np.zeros(0, int)
            weak = rng.permutation(np.array([frame((a + b) / 2) for _, a, b, q in e if q < .12], int))[:15]
            side = np.array([m + int(rng.choice([-1, 1]) * rng.uniform(.9, 1.5) / DT) for m in pos[::4]], int)   # beside a call: teaches the middle
            f = np.concatenate([pos, pos + rng.integers(-4, 5, len(pos)), neg, weak, side]).astype(int); y = np.r_[np.ones(2 * len(pos)), np.zeros(len(neg) + len(weak) + len(side))]
            k = (f > PAD) & (f < n - PAD); _, V = C.view([], 0, n)
            for b in BGS: out[b].append(feat(V[b], f[k]).astype(np.float16))
            Y.append(y[k])
    return {b: np.concatenate(out[b]) for b in BGS}, np.concatenate(Y)

def fit(X, y, h=48, ep=14, lr=1e-3, l2=1e-4):
    r = np.random.default_rng(0); mu = X.mean(0); sd = X.std(0) + .1; X = (X - mu) / sd
    P = [r.normal(0, 1 / np.sqrt(X.shape[1]), (X.shape[1], h)).astype('f'), np.zeros(h, 'f'), r.normal(0, .1, h).astype('f'), np.zeros(1, 'f')]
    M = [np.zeros_like(p) for p in P]; V = [np.zeros_like(p) for p in P]; t = 0
    for e in range(ep):
        o = r.permutation(len(y))
        for i in range(0, len(y), 128):
            b = o[i:i + 128]; x = X[b] * (r.random(X[b].shape) > .2).astype('f') / .8; z = x @ P[0] + P[1]; dm = (r.random(z.shape) > .3).astype('f') / .7; a = np.maximum(z, 0) * dm
            g = (1 / (1 + np.exp(-(a @ P[2] + P[3]))) - y[b]) / len(b); ga = (g[:, None] * P[2]) * dm * (z > 0)
            G = [x.T @ ga + l2 * P[0], ga.sum(0), a.T @ g + l2 * P[2], g.sum(keepdims=True)]; t += 1
            for k in range(4):
                M[k] = .9 * M[k] + .1 * G[k]; V[k] = .999 * V[k] + .001 * G[k] ** 2
                P[k] = (P[k] - lr * (M[k] / (1 - .9 ** t)) / (np.sqrt(V[k] / (1 - .999 ** t)) + 1e-8)).astype('f')
    return [mu.astype('f'), sd.astype('f')] + P

def do_train(T, OUT, limit=10.):
    rng = np.random.default_rng(1); A, Y = [], []
    for d in ('20190228', '20190425'):
        a, y = examples(T, d, rng); A.append(a); Y.append(y)
    Y = np.concatenate(Y).astype('f'); print('pieces to learn from:', len(Y), 'calls', int(Y.sum()), flush=True)
    M = {b: fit(np.concatenate([a[b] for a in A]).astype('f'), Y) for b in BGS}; del A
    # the limit: 10 entries an hour and recorder that touch nothing in the authors' list, on 28 March
    ths = np.arange(-3, 12, .1); FA = {b: {d: np.zeros(len(ths)) for d in ('20190328', '20190530')} for b in BGS}; HI = {b: np.zeros(len(ths)) for b in BGS}; hrs = {'20190328': 0, '20190530': 0}; NH = 0
    for d in hrs:
        L = readlist(os.path.join(T, d + '.selections.txt'))
        for p in tunefiles(T, d):
            s = os.path.basename(p)[:15]; x = load(p)
            for c in range(5):
                C = Chan(x[:, c]); f, S = C.whole(M); hrs[d] += len(x) / FS / 3600; q = [z for z in L.get(s, []) if z[0] == c]
                al = np.array([(a, b) for _, a, b, k in q]).reshape(-1, 2); hi = np.array([frame((a + b) / 2) for _, a, b, k in q if k >= .75], int); hi = hi[(hi > 60) & (hi < C.n - 60)]
                if d == '20190328': NH += len(hi)
                for b in BGS:
                    e = np.array(peaks(f, S[b], ths[0]), int); v = S[b][(e - PAD) // STEP]; t = e * DT + N / 2 / FS
                    near = np.array([np.any((u > al[:, 0] - 1.1) & (u < al[:, 1] + 1.1)) for u in t], bool)
                    FA[b][d] += [(v[~near] > h).sum() for h in ths]
                    if d == '20190328' and len(e): m = np.array([v[np.abs(e - h) * DT < .6].max(initial=-99) for h in hi]); HI[b] += [(m > h).sum() for h in ths]
    z = {}
    for b in BGS:
        i = int(np.argmax(FA[b]['20190328'] / hrs['20190328'] <= limit)); z['th_' + b] = ths[i]
        print('%-5s limit %.1f | entries an hour and recorder that touch nothing in the list: 28 March %.1f, 30 May %.1f | listed calls of 28 March found %.3f of %d' % (b, ths[i], FA[b]['20190328'][i] / hrs['20190328'], FA[b]['20190530'][i] / hrs['20190530'], HI[b][i] / NH, NH))
        for k, a in enumerate(M[b]): z[b + str(k)] = a
    np.savez(os.path.join(OUT, 'model.npz'), **z)

if __name__ == '__main__':
    {'fetch': do_fetch, 'bank': do_bank, 'train': do_train}[sys.argv[1]](*sys.argv[2:])
