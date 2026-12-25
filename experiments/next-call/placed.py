"""The authors' own list, nothing planted, and the step that joins recorders.
  python3 -I placed.py fetch LISTS          the lists of all days, 330 MB
  python3 -I placed.py missed LISTS OUT     real calls placed by four recorders: did the fifth list them?
  python3 -I placed.py made-up N            the same count on made-up lists with a known fault
  python3 -I placed.py join LISTS           two real calls laid over each other: does the joining step keep the second?
"""
import sys, os, glob, itertools, datetime
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from finder import np, csv, fetch, TUNE
LA = np.array([41.9337, 41.9466, 41.8413, 41.8397, 41.8949]); LO = np.array([-70.2286, -70.4002, -70.4693, -70.3148, -70.3592])
XY = np.c_[(LO - LO.mean()) * 111.32 * np.cos(np.radians(41.89)), (LA - LA.mean()) * 111.13]; C = 1.470                 # km, km/s (the authors' speed)
G = np.stack(np.meshgrid(np.arange(-20, 20.1, .4), np.arange(-18, 22.1, .4)), -1).reshape(-1, 2)
T = np.hypot(G[:, None, 0] - XY[None, :, 0], G[:, None, 1] - XY[None, :, 1]) / C                                          # seconds from place to recorder
DM = np.hypot(XY[:, None, 0] - XY[None, :, 0], XY[:, None, 1] - XY[None, :, 1]) / C
BINS = [(1, 2), (2, 5), (5, 10), (10, 20), (20, 30), (30, 60)]; LINE, TOTAL = .20, .50; FIT, NEAR = .3, 1.0

def days(LISTS):
    return [os.path.basename(p)[:8] for p in sorted(glob.glob(os.path.join(LISTS, '*.selections.txt'))) if os.path.basename(p)[:8] not in TUNE]

def entries(p):
    E = [[] for _ in range(5)]
    for r in csv.DictReader(open(p), delimiter='\t'):
        if float(r['Score']) >= .75: E[int(r['Channel']) - 1].append((float(r['Begin Time (s)']) + float(r['End Time (s)'])) / 2)
    return [np.sort(e) for e in E]

def sets(E, x):
    """one entry on each recorder but x, all within FIT s of one place: (times, time due at x, misfit). An entry is used once, best fit first"""
    o = [r for r in range(5) if r != x]; A = []
    for t0 in E[o[0]]:
        c = [E[r][np.searchsorted(E[r], t0 - DM[o[0], r] - FIT):np.searchsorted(E[r], t0 + DM[o[0], r] + FIT, 'right')] for r in o[1:]]
        if min(map(len, c)) == 0 or np.prod([len(q) for q in c]) > 200: continue
        K = np.array([(t0,) + q for q in itertools.product(*c)]); R = K[:, None, :] - T[None][:, :, o]; sp = R.max(2) - R.min(2)
        for k in np.where(sp.min(1) < FIT)[0]:
            ok = sp[k] < FIT + .1; p = R[k][ok].mean(1) + T[ok, x]
            if np.ptp(p) < 1.2: A.append((sp[k].min(), p[np.argmin(sp[k][ok])], tuple(K[k])))
    A.sort(); used = set(); out = []
    for s, p, k in A:
        if any((i, t) in used for i, t in enumerate(k)): continue
        used |= set(enumerate(k)); out.append(p)
    return np.array(out)

def rows(E):
    """for every placed call and fifth recorder: seconds since the last other entry there, seconds to the next, listed or not"""
    out = []
    for x in range(5):
        p = sets(E, x); e = E[x]
        if len(p) < 20 or len(e) < 20: continue
        m = (e[None] - p[:, None]).ravel(); m = m[np.abs(m) < 2.5]                        # the clocks drift: the common shift of this recorder on this day
        if len(m) < 10: continue
        g = np.arange(-2, 2.01, .1); s = g[np.argmax([np.sum(np.abs(m - q) < .5) for q in g])]; p = p + s
        a = np.searchsorted(e, p - NEAR); b = np.searchsorted(e, p + NEAR, 'right')
        last = np.where(a > 0, p - e[np.maximum(a - 1, 0)], 1e9); nxt = np.where(b < len(e), e[np.minimum(b, len(e) - 1)] - p, 1e9)
        # chance: is an entry within the same reach of moments 100 to 400 s off?
        ch = np.mean([np.searchsorted(e, p + q + NEAR, 'right') > np.searchsorted(e, p + q - NEAR) for q in (-400, -250, -100, 100, 250, 400)], 0)
        out += [(x, l, n, int(v > u), c) for l, n, u, v, c in zip(last, nxt, a, b, ch)]
    return np.array(out).reshape(-1, 5)

def count(D, show=True, nb=2000, seed=1):
    """D: rows by day. Loss after = 1 - listed after / listed when nothing stood there for 60 s; before = the mirror; after against mirror"""
    S = np.zeros((len(D), 3, 6, 2)); F = np.zeros((len(D), 2)); CH = np.zeros((len(D), 6, 2))
    for i, r in enumerate(D):
        l, n, hit = r[:, 1], r[:, 2], r[:, 3]; far = (l >= 60) & (n >= 60); F[i] = hit[far].sum(), far.sum()
        for k, (u, v) in enumerate(BINS):
            for j, q in enumerate(((l >= u) & (l < v), (n >= u) & (n < v))): S[i, j, k] = hit[q].sum(), q.sum()
            CH[i, k] = r[(l >= u) & (l < v), 4].sum(), ((l >= u) & (l < v)).sum()
    w = np.vstack([np.ones(len(D)), np.random.default_rng(seed).multinomial(len(D), [1 / len(D)] * len(D), nb)])
    s = np.einsum('bd,djkh->bjkh', w, S); f = w @ F; sh = s[..., 0] / np.maximum(s[..., 1], 1); fa = f[:, 0] / f[:, 1]
    A = 1 - sh[:, 0] / fa[:, None]; B = 1 - sh[:, 1] / fa[:, None]; M = 1 - sh[:, 0] / np.where(sh[:, 1] > 0, sh[:, 1], np.nan)
    lo, up = np.percentile(A[1:], [2.5, 97.5], 0); ml, mu = np.nanpercentile(np.vstack([M[1:], np.full((1, 6), np.nan)]), [2.5, 97.5], 0)
    ver = ['deaf' if ml[k] > LINE or lo[k] > TOTAL else 'not deaf' if up[k] < LINE and mu[k] < LINE else 'open' for k in range(6)]
    if show:
        print('days %d | placed calls with a fifth recorder %d | nothing else there within 60 s: listed %d of %d = %.3f' % (len(D), sum(map(len, D)), F[:, 0].sum(), F[:, 1].sum(), fa[0]))
        print('  %-34s' % 'seconds' + ''.join('%22s' % ('%d to %d' % b) for b in BINS))
        print('  %-34s' % 'listed after an entry' + ''.join('%22s' % ('%d of %d' % tuple(S[:, 0, k].sum(0))) for k in range(6))); print('  %-34s' % 'listed before an entry (mirror)' + ''.join('%22s' % ('%d of %d' % tuple(S[:, 1, k].sum(0))) for k in range(6)))
        for nme, q in (('loss after, %', A), ('loss before (mirror), %', B), ('after against mirror, %', M)):
            a, b = np.percentile(q[1:], [2.5, 97.5], 0); print('  %-34s' % nme + ''.join('%22s' % ('%.1f (%.1f, %.1f)' % (100 * q[0, k], 100 * a[k], 100 * b[k])) for k in range(6)))
        print('  %-34s' % 'hit by chance, share' + ''.join('%22.3f' % (CH[:, k, 0].sum() / max(1, CH[:, k, 1].sum())) for k in range(6))); print('  %-34s' % 'verdict' + ''.join('%22s' % v for v in ver))
    return ver

def fake(rng, deaf, rate=None, reach=15):
    """a made-up day of lists: placed calls in busy and quiet spells, heard by distance; a recorder is deaf for `reach` s after an entry in a share of cases"""
    E = [[] for _ in range(5)]; t = 0; n = []
    while t < 86400: r = np.exp(rng.normal(np.log(rate or 60), 1.)); d = rng.exponential(1800); n += list(rng.uniform(t, t + d, rng.poisson(r * d / 3600))); t += d
    for t in np.sort(n):
        k = rng.integers(len(G)); lev = rng.normal(0, 6) - 20 * np.log10(np.maximum(T[k] * C, .3) / 9)
        for x in range(5):
            if rng.random() < 1 / (1 + np.exp(-(lev[x] + 4) / 2)): E[x].append(t + T[k, x] + rng.normal(0, .12))
    out = []
    for x in range(5):
        k = []; e = np.sort(np.r_[E[x], rng.uniform(0, 86400, 150)])
        for t in e:
            if k and t - k[-1] < reach and rng.random() < deaf: continue
            if k and t - k[-1] < 1: continue
            k.append(t)
        out.append(np.array(k))
    return out

# the joining step, written anew from section 2.2.2 of Garcia and others 2025
WIN, TAU = 15.3, .5
def join(ev):
    """ev: sorted (time, recorder, owner). Sets of 5, then 4, 3, 2 entries on different recorders that fit a place in the bay; the rest stay single"""
    left = sorted(ev); done = []
    for size in (5, 4, 3, 2):
        i = 0
        while i < len(left):
            t0, r0, _ = left[i]; near = [e for e in left[i + 1:] if e[0] - t0 <= WIN and e[1] != r0]; hit = None
            for K in itertools.combinations(near, size - 1):
                if len({e[1] for e in K}) < size - 1: continue
                S = [left[i]] + list(K); ok = np.ones(len(G), bool)
                for a, b in itertools.combinations(S, 2): ok &= np.abs(T[:, b[1]] - T[:, a[1]] - (b[0] - a[0])) < TAU
                if not ok.any(): continue
                for m in set(range(5)) - {e[1] for e in S}:
                    for a in S: ok &= T[:, a[1]] < T[:, m]
                if ok.any(): hit = S; break
            if hit: done.append(hit); left = [e for e in left if e not in hit]
            else: i += 1
    return done + [[e] for e in left]
def window(ev):
    """a cruder rule, as a planted fault: everything within 15.3 s of a call's first entry is that call"""
    out = []
    for e in sorted(ev):
        if out and e[0] - out[-1][0][0] <= WIN: out[-1].append(e)
        else: out.append([e])
    return out

def lone_calls(LISTS):
    """entries of one call and no other within 40 s on any recorder, on three or more recorders"""
    out = []
    for d in days(LISTS):
        ev = sorted((t, x, d) for x, e in enumerate(entries(os.path.join(LISTS, d + '.selections.txt'))) for t in e); g = []
        for e in ev + [(1e9, 0, d)]:
            if g and e[0] - g[-1][0] > 40:
                if len({q[1] for q in g}) == len(g) >= 3 and g[-1][0] - g[0][0] <= WIN: out.append((d, [(q[0] - g[0][0], q[1]) for q in g]))
                g = []
            g.append(e)
    return out
def do_join(LISTS, n=1000):
    P = [p for p in lone_calls(LISTS) if len(max(join([(t, x, 'B') for t, x in p[1]]), key=len)) == len(p[1])]; rng = np.random.default_rng(5)
    print('lone real calls on three or more recorders that the joining step keeps whole:', len(P), 'on', len({p[0] for p in P}), 'days')
    print('  %-52s' % 'first entry of the second call after the first call' + ''.join('%14s' % ('%d to %d s' % b) for b in [(0, 2)] + BINS[1:]))
    for nm, f in (('place-checked joining (Garcia 2025, rewritten)', join), ('PLANTED FAULT: all within 15.3 s is one call', window)):
        o = []; o2 = []
        for u, v in [(0, 2)] + BINS[1:]:
            whole = kept = 0
            for _ in range(n):
                a, b = rng.choice(len(P), 2, False); d = rng.uniform(u, v); S = f([(t, x, 'A') for t, x in P[a][1]] + [(t + d, x, 'B') for t, x in P[b][1]])
                own = [s for s in S if s[0][2] == 'B' and all(e[2] == 'B' for e in s)]; first = min((t + d, x) for t, x in P[b][1])
                kept += any((s[0][0], s[0][1]) == first for s in own); whole += any(len(s) == len(P[b][1]) for s in own)
            o.append(1 - kept / n); o2.append(1 - whole / n)
        print('  %-52s' % nm + ''.join('%13.1f%%' % (100 * q) for q in o)); print('  %-52s' % '   ... second call not kept whole' + ''.join('%13.1f%%' % (100 * q) for q in o2))

if __name__ == '__main__':
    c = sys.argv[1]
    if c == 'fetch':
        os.makedirs(sys.argv[2], exist_ok=True); d = datetime.date(2019, 2, 18)
        while d <= datetime.date(2019, 6, 11): fetch(sys.argv[2], d.strftime('%Y%m%d')); d += datetime.timedelta(1)
    elif c == 'missed':
        D = [rows(entries(os.path.join(sys.argv[2], d + '.selections.txt'))) for d in days(sys.argv[2])]; D = [r for r in D if len(r)]; np.savez(sys.argv[3], *D); count(D)
    elif c == 'made-up':
        for deaf in (0., .1, .3, .5, 1.):
            V = []
            for s in range(int(sys.argv[2])): rng = np.random.default_rng([s, int(100 * deaf)]); V.append(count([rows(fake(rng, deaf)) for _ in range(20)], show=s == 0, nb=300))
            print('deaf for 15 s in a share %.1f of cases: verdicts by delay' % deaf, [{q: sum(v[k] == q for v in V) for q in ('deaf', 'not deaf', 'open')} for k in range(6)], flush=True)
    elif c == 'join': do_join(sys.argv[2])
