"""Plant right whale calls after other calls and count how many the finder loses.
  python3 -I plant.py names                         the test files, one per line
  python3 -I plant.py gate OUT TUNE                 lone calls on a tuning day: is the finder good enough?
  python3 -I plant.py sound OUT SOUND TRIALS        fetch, plant, delete each test file; one line a trial -> TRIALS
  python3 -I plant.py made-up OUT TUNE TRIALS N q   the same on made-up sound, with a finder made deaf in a share q of cases
  python3 -I plant.py table TRIALS [seed]           loss by delay and verdict
  python3 -I plant.py halves TRIALS [n]             the verdict on random halves of the days
"""
import sys, os, json, datetime, zlib, hashlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from finder import *
BINS = [(0, 2), (2, 5), (5, 10), (10, 20), (20, 30), (30, 60)]
LINE = .20
def testfiles():
    d = datetime.date(2019, 3, 1); out = []
    while d <= datetime.date(2019, 5, 20):
        s = d.strftime('%Y%m%d')
        if s not in TUNE + ['20190411']: out += ['%s_%02d3000' % (s, h) for h in range(1, 24, 3)]
        d += datetime.timedelta(2)
    return out

class Bank:
    def __init__(s, OUT, M, TH):
        z = np.load(os.path.join(OUT, 'bank.npz')); s.snr = z['snr'][:, 0]; s.C = []
        for w, (c, d, v) in zip(z['clips'], z['meta']):
            y = np.concatenate([np.zeros(N, 'f'), w.astype('f'), np.zeros(N, 'f')]); X = stft(y); b = bandpow(X); i = int(np.nanargmax(b)); S = db(X); f = np.arange(PAD, len(X) - PAD, STEP)
            # a clip that holds a second call is left out: more than one entry of the finder on it (picture against its own quiet level)
            if len(f): e = peaks(f, score(M['file'], feat(S - np.percentile(S, 60), f)), TH['file'])
            if len(f) and len(e) > 1: continue
            s.C.append((X, i, b[i], int(c), v))
    def draw(s, rng, ch, level, i):
        """a call from another recorder at a loudness drawn from the list, its middle at frame i"""
        while True:
            X, m, p, c, v = s.C[rng.integers(len(s.C))]
            if c != ch: break
        q = min(rng.choice(s.snr), v); return (i - m, X * np.float32(np.sqrt(10 ** (q / 10) * level / p))), q

def one(C, M, TH, bank, rng, ch, tb, ta=None, plantA=False, deaf=0.):
    """plant a call at frame tb (after or before the call at ta). None if an entry stands within 1 s already, else {rule: found}"""
    lo, hi = tb - int(2.5 / DT), tb + int(2.5 / DT)
    if lo < PAD or hi > C.n - PAD: return None
    lev = noise(C.bp, tb); B, q = bank.draw(rng, ch, lev, tb); P = [B]; plus = []
    if plantA: A, qa = bank.draw(rng, ch, lev, ta); plus = [A]
    old = C.entries(M, TH, [], lo, hi)
    if any(abs(e - tb) * DT < 1 for b in old for e in old[b]): return None
    def found(e, a): return any(abs(j - tb) * DT <= .5 and (a is None or abs(j - tb) < abs(j - ta)) for j in e)
    r = {'q': round(float(q), 1)}; E = C.entries(M, TH, P + plus, lo, hi)
    for b in M: r[b] = int(found(E[b], ta))
    if plantA:
        r['qa'] = round(float(qa), 1); E = C.entries(M, TH, P, lo, hi)
        for b in M: r[b + '0'] = int(found(E[b], None))
    if deaf and ta is not None and 0 < (tb - ta) * DT < 15 and rng.random() < deaf: r['file'] = 0     # the planted fault
    return r

def run(C5, L, day, name, M, TH, bank, rng, out, deaf=0.):
    """all trials of one file. L: entries of the authors' list (recorder, begin, end, score)"""
    n = C5[0].n; hi = [np.array(sorted(frame((a + b) / 2) for q, a, b, k in L if q == c and k >= .75), int) for c in range(5)]; al = [np.array(sorted(frame((a + b) / 2) for q, a, b, k in L if q == c and k >= .3), int) for c in range(5)]
    def put(kind, k, c, r):
        if r is None: out.write(json.dumps(dict(kind='skip', of=kind, bin=k, day=day, sound=name, rec=c + 1)) + '\n')     # too near the end of the file, or an entry stands within 1 s already
        else: out.write(json.dumps(dict(kind=kind, bin=k, day=day, sound=name, rec=c + 1, **r)) + '\n')
    s60 = int(60 / DT); s5 = int(5 / DT)
    for c in range(5):
        C = C5[c]; free = np.ones(n, bool); free[:s60] = False; free[n - s5:] = False
        for a in al[c]: free[max(0, a - s5):a + s60] = False        # lone: nothing listed at 0.3 or more in the 60 s before and 5 s after
        spots = np.where(free)[0]
        for k in range(8):
            if len(spots): put('lone', -1, c, one(C, M, TH, bank, rng, c, int(rng.choice(spots))))
        for k, (u, v) in enumerate(BINS):
            for j in range(2):                                       # both calls planted, in a lone spot
                if len(spots): tb = int(rng.choice(spots)); put('both', k, c, one(C, M, TH, bank, rng, c, tb, tb - int(round(rng.uniform(u, v) / DT)), True, deaf))
            for sign, kind in ((1, 'after'), (-1, 'before')):        # beside a listed call of this recorder, no other listed call between
                for j in range(3):
                    if len(hi[c]) == 0: break
                    ta = int(rng.choice(hi[c])); tb = ta + sign * int(round(rng.uniform(u, v) / DT)); w = hi[c]
                    if np.any((w > min(ta, tb)) & (w < max(ta, tb))): continue
                    put(kind, k, c, one(C, M, TH, bank, rng, c, tb, ta, False, deaf))
            y = int(rng.choice([q for q in range(5) if q != c]))     # beside a listed call of another recorder
            for sign, kind in ((1, 'other after'), (-1, 'other before')):
                if len(hi[y]): put(kind, k, c, one(C, M, TH, bank, rng, c, int(rng.choice(hi[y])) + sign * int(round(rng.uniform(u, v) / DT))))

def sound(OUT, SOUND, TR):
    M, TH = models(os.path.join(OUT, 'model.npz')); bank = Bank(OUT, M, TH); print('calls to plant', len(bank.C), flush=True); os.makedirs(SOUND, exist_ok=True)
    done = {json.loads(l)['sound'] for l in open(TR)} if os.path.exists(TR) else set(); lists = {}
    for name in testfiles():
        if name in done: continue
        d = name[:8]
        if d not in lists: lists = {d: readlist(fetch(SOUND, d))}
        p = fetch(SOUND, name); open(TR + '.sha256', 'a').write('%s  sound/%s.flac\n' % (hashlib.sha256(open(p, 'rb').read()).hexdigest(), name)); x = load(p); rng = np.random.default_rng(zlib.crc32(name.encode()))
        if len(x) < 890 * FS: print('short file', name); continue
        with open(TR, 'a') as f: run([Chan(x[:, c]) for c in range(5)], lists[d].get(name, []), d, name, M, TH, bank, rng, f)
        os.remove(p)

def madeup(OUT, T, TR, nd, q):
    """days of made-up sound: noise with the pitch balance of a tuning file and slow swells, calls of the bank at random times"""
    M, TH = models(os.path.join(OUT, 'model.npz')); bank = Bank(OUT, M, TH); nd = int(nd); q = float(q); base = load(tunefiles(T, '20190530')[0])
    f = open(TR, 'w'); rng = np.random.default_rng(int(1000 * q) + 7)
    spec = [np.sqrt(np.median(np.abs(np.fft.rfft(base[:200 * 8192, c].reshape(-1, 8192) * np.hanning(8192), axis=1)) ** 2, 0) / .69 / (8192 * .375)) for c in range(5)]
    for d in range(nd):
        for g in range(4):
            C5 = []; L = []; rate = rng.choice([5, 20, 60, 100])
            for c in range(5):
                m = 900 * FS; X = np.fft.rfft(rng.normal(size=m)); X *= np.interp(np.linspace(0, 1, len(X)), np.linspace(0, 1, len(spec[c])), spec[c]); x = np.fft.irfft(X, m)
                x *= 10 ** (np.interp(np.arange(m), np.linspace(0, m, 16), rng.normal(0, 2, 16)) / 20); C = Chan(x.astype('f'))
                for t in np.sort(rng.uniform(5, 890, rng.poisson(rate / 4))):
                    i = frame(t); (a, Y), _ = bank.draw(rng, c, noise(C.bp, i), i); j0 = max(0, -a); j1 = min(len(Y), C.n - a); C.X[a + j0:a + j1] += Y[j0:j1]; L.append((c, t - .5, t + .5, 1.))
                S = db(C.X); C.med = np.median(S, 0); C.m0 = np.median(S[:300], 0); C.m = bg_run(C.X, C.m0)[1]; C.bp = bandpow(C.X); C5.append(C)
            run(C5, L, 'd%03d' % d, 'd%03d_%d' % (d, g), M, TH, bank, rng, f, q)
    f.close()

def gate(OUT, T, d='20190328'):
    """lone planted calls only, on the tuning day the networks did not learn from: is at least 80% found?"""
    M, TH = models(os.path.join(OUT, 'model.npz')); bank = Bank(OUT, M, TH); rng = np.random.default_rng(3); L = readlist(os.path.join(T, d + '.selections.txt')); R = []; empty = {b: 0 for b in M}; ne = 0
    for p in tunefiles(T, d):
        x = load(p); name = os.path.basename(p)[:15]
        for c in range(5):
            C = Chan(x[:, c]); free = np.ones(C.n, bool); free[:int(60 / DT)] = False; free[C.n - int(5 / DT):] = False
            for q, a, b, k in L.get(name, []):
                if q == c and k >= .3: i = frame((a + b) / 2); free[max(0, i - int(5 / DT)):i + int(60 / DT)] = False
            sp = np.where(free)[0]
            for j in range(20 if len(sp) else 0):
                r = one(C, M, TH, bank, rng, c, int(rng.choice(sp)))
                if r: R.append(r)
    q = np.array([r['q'] for r in R]); print('calls in the bank', len(bank.C), '| lone calls planted on', d, len(R))
    for b in M:
        h = np.array([r[b] for r in R]); print('%-5s found %.3f | by loudness, dB: ' % (b, h.mean()) + ', '.join('%s to %s: %.2f of %d' % (u, v, h[(q >= u) & (q < v)].mean(), ((q >= u) & (q < v)).sum()) for u, v in ((-16, -6), (-6, 0), (0, 5), (5, 10), (10, 40))))

def load_trials(TR): return [json.loads(l) for l in open(TR)]

def halves(TR, n=100):
    """verdicts on random halves of the days: how often does the rule speak wrongly?"""
    R = load_trials(TR); days = sorted({r['day'] for r in R}); rng = np.random.default_rng(9); c = {b: [{} for _ in range(6)] for b in BGS}
    for i in range(int(n)):
        h = set(rng.choice(days, len(days) // 2, False)); V = table([r for r in R if r['day'] in h], i, 200, False)
        for b in BGS:
            for k in range(6): c[b][k][V[b][k]] = c[b][k].get(V[b][k], 0) + 1
    for b in BGS: print(b, 'verdicts in %d random halves of the days, by delay:' % int(n), c[b])

def table(TR, seed=20261225, nb=1000, show=True):
    R = load_trials(TR) if isinstance(TR, str) else TR; days = sorted({r['day'] for r in R}); rng = np.random.default_rng(int(seed)); V = {}
    D = {d: [r for r in R if r['day'] == d] for d in days}
    # sums by day, so that days can be drawn quickly
    kinds = ['both', 'after', 'before', 'other after', 'other before']
    skip = [r for r in R if r['kind'] == 'skip']; R = [r for r in R if r['kind'] != 'skip']; D = {d: [r for r in D[d] if r['kind'] != 'skip'] for d in days}
    if show: print('trials', len(R), '| places passed over because an entry stood there already or the file ended', len(skip), '| days', len(days), '| files', len({r['sound'] for r in R}))
    for rule in BGS:
        S = np.zeros((len(days), 5, 6)); E = np.zeros_like(S); Nn = np.zeros((5, 6), int); LF = np.zeros((len(days), 2))
        for i, d in enumerate(days):
            lone = {}
            for r in D[d]:
                if r['kind'] == 'lone': a = lone.setdefault(r['rec'], [0, 0]); a[0] += r[rule]; a[1] += 1; LF[i] += (r[rule], 1)
            for r in D[d]:
                if r['kind'] == 'lone': continue
                j = kinds.index(r['kind']); k = r['bin']
                if j == 0: S[i, j, k] += r[rule]; E[i, j, k] += r[rule + '0']; Nn[j, k] += 1
                elif r['rec'] in lone and lone[r['rec']][1] >= 10: a = lone[r['rec']]; S[i, j, k] += r[rule]; E[i, j, k] += a[0] / a[1]; Nn[j, k] += 1
        w = rng.multinomial(len(days), [1 / len(days)] * len(days), nb); est = 1 - S.sum(0) / np.maximum(E.sum(0), 1e-9); bs = 1 - np.einsum('bd,djk->bjk', w, S) / np.maximum(np.einsum('bd,djk->bjk', w, E), 1e-9)
        lo, up = np.percentile(bs, [2.5, 97.5], axis=0); lf = LF.sum(0)
        if show: print('\n%s: lone planted calls found %d of %d = %.3f' % (rule, *lf, lf[0] / lf[1])); print('  seconds after    ' + ''.join('%22s' % ('%d to %d' % b) for b in BINS))
        for j, kd in enumerate(kinds):
            if show: print('  %-14s' % kd + ''.join('  %5.1f (%5.1f,%5.1f) %4d' % (100 * est[j, k], 100 * lo[j, k], 100 * up[j, k], Nn[j, k]) for k in range(6)))
        ver = []
        for k in range(6):
            a = [lo[0, k] > LINE, lo[1, k] > LINE]; b = [up[0, k] < LINE, up[1, k] < LINE]
            ver.append('deaf' if all(a) else 'not deaf' if all(b) else 'open')
        V[rule] = ver
        if show:
            print('  %-14s' % 'verdict' + ''.join('%22s' % v for v in ver)); B = [r for r in R if r['kind'] == 'both']
            for nm, f in (('both, first call 10 dB or more louder', lambda r: r['qa'] - r['q'] >= 10), ('both, second call below 0 dB', lambda r: r['q'] < 0)):
                c = [(sum(r[rule] for r in B if r['bin'] == k and f(r)), sum(r[rule + '0'] for r in B if r['bin'] == k and f(r))) for k in range(6)]; print('  %s: ' % nm + ', '.join('%.1f%% (%d of %d)' % (100 * (1 - a / max(b, 1)), a, b) for a, b in c))
        V[rule + ' lone'] = lf[0] / lf[1]
    return V

if __name__ == '__main__':
    if sys.argv[1] == 'names': print('\n'.join(testfiles()))
    elif sys.argv[1] == 'sound': sound(*sys.argv[2:])
    elif sys.argv[1] == 'gate': gate(*sys.argv[2:])
    elif sys.argv[1] == 'made-up': madeup(*sys.argv[2:])
    elif sys.argv[1] == 'halves': halves(*sys.argv[2:])
    else: table(*sys.argv[2:])
