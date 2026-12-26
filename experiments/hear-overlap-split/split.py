"""Split interleaved S62R codas: rhythm tracker (R1) vs gap threshold (R0), plus audio audit.

Usage: python3 -I split.py <S62R folder with *.xls and wav/*.WAV>
Method and constants: plan.md in this folder.
"""
import glob, hashlib, math, os, re, sys
import numpy as np
import xlrd
import soundfile as sf
from scipy.signal import butter, sosfiltfilt

HERE = os.path.dirname(os.path.abspath(__file__))
D = sys.argv[1]
SHA = os.path.join(HERE, '..', 'paired-opening.sha256')


def check_inputs():
    want = {}
    for line in open(SHA):
        h, p = line.split()
        want[os.path.basename(p)] = h
    bad = 0; n = 0
    for f in sorted(glob.glob(os.path.join(D, '*.xls')) + glob.glob(os.path.join(D, 'wav', '*.WAV'))):
        b = os.path.basename(f)
        h = hashlib.sha256(open(f, 'rb').read()).hexdigest()
        n += 1
        if want.get(b) != h:
            bad += 1; print('CHECKSUM MISMATCH', b)
    print(f'inputs checked: {n - bad}/{n} match paired-opening.sha256')
    assert bad == 0 and n == 66


def read_rows(f):
    s = xlrd.open_workbook(f).sheet_by_index(0)
    rows = []
    for i in range(s.nrows):
        v = sorted(x for x in s.row_values(i) if isinstance(x, float))
        if len(v) >= 2:
            rows.append(v)
    rows.sort(key=lambda r: r[0])
    return rows


def dedup(rows, tol=0.0005):
    """Pooled click list with clicks closer than tol merged; rows mapped to pooled indices."""
    allc = sorted((t, ri) for ri, r in enumerate(rows) for t in r)
    pooled = []; owner = []
    for t, ri in allc:
        if pooled and t - pooled[-1] < tol:
            owner[-1].add(ri)
        else:
            pooled.append(t); owner.append({ri})
    rowsets = [set() for _ in rows]
    for k, o in enumerate(owner):
        for ri in o:
            rowsets[ri].add(k)
    shared = [k for k, o in enumerate(owner) if len(o) > 1]
    return np.array(pooled), [frozenset(s) for s in rowsets], shared


WIDE = '--wide' in sys.argv  # dated note 1: the 348-pair reading


def interleaved_pairs(rows):
    out = []
    for a in range(len(rows)):
        for b in range(a + 1, len(rows)):
            if WIDE:
                hit = rows[b][0] < rows[a][-1] and any(rows[a][0] < t < rows[a][-1] for t in rows[b])
            else:
                hit = rows[a][0] < rows[b][0] < rows[a][-1]
            if hit:
                out.append((a, b))
    return out


def rule_gap(t, g):
    calls = [[0]]
    for k in range(1, len(t)):
        if t[k] - t[k - 1] > g:
            calls.append([k])
        else:
            calls[-1].append(k)
    return calls


def rule_track(t, r, C):
    lnr = math.log(r)
    tracks = []  # list of lists of indices
    open_ = []
    for k in range(len(t)):
        open_ = [tr for tr in open_ if t[k] - t[tr[-1]] <= C]
        best = None
        for tr in open_:
            if len(tr) >= 2:
                prev = t[tr[-1]] - t[tr[-2]]
                gap = t[k] - t[tr[-1]]
                if prev <= 0 or gap <= 0:
                    continue
                cost = abs(math.log(gap / prev))
                if cost > lnr:
                    continue
            else:
                cost = lnr
            key = (cost, -t[tr[-1]])
            if best is None or key < best[0]:
                best = (key, tr)
        if best is None:
            tr = [k]; tracks.append(tr); open_.append(tr)
        else:
            best[1].append(k)
    return tracks


def score(calls, rowsets):
    cs = set(frozenset(c) for c in calls)
    rep = [rs in cs for rs in rowsets]
    multi = [frozenset(c) for c in calls if len(c) >= 2]
    rsset = set(rowsets)
    match = sum(1 for c in multi if c in rsset)
    return rep, match, len(multi)


def groups(names):
    nums = sorted(set(names), key=lambda n: (int(re.search(r'-(\d+)', n).group(1)), n))
    gs = []
    for n in nums:
        v = int(re.search(r'-(\d+)', n).group(1))
        if gs and v - gs[-1][1] <= 3 and n.startswith(gs[-1][0][0][:6]):
            gs[-1][0].append(n); gs[-1] = (gs[-1][0], v)
        else:
            gs.append(([n], v))
    return [g for g, _ in gs]


def boot(groups_vals, fn, seed, n=2000):
    rng = np.random.default_rng(seed)
    G = len(groups_vals); out = []
    for _ in range(n):
        idx = rng.integers(0, G, G)
        out.append(fn([groups_vals[i] for i in idx]))
    return np.percentile(out, [2.5, 97.5])


def auc(x, y):
    x = np.asarray(x); y = np.asarray(y)
    gt = (x[:, None] > y[None, :]).sum(); eq = (x[:, None] == y[None, :]).sum()
    return (gt + 0.5 * eq) / (len(x) * len(y))


def main():
    check_inputs()
    files = sorted(os.path.basename(f)[:-4] for f in glob.glob(os.path.join(D, '*.xls')))
    gl = groups(files)
    print('file groups:', len(gl))
    for i, g in enumerate(gl):
        print(f'  {"dev " if i % 2 == 0 else "test"} {",".join(g)}')
    split = {n: ('dev' if i % 2 == 0 else 'test') for i, g in enumerate(gl) for n in g}
    gid = {n: i for i, g in enumerate(gl) for n in g}
    data = {}
    for n in files:
        rows = read_rows(os.path.join(D, n + '.xls'))
        t, rowsets, shared = dedup(rows)
        prs = interleaved_pairs(rows)
        ov = set(a for p in prs for a in p)
        data[n] = dict(rows=rows, t=t, rs=rowsets, shared=shared, pairs=prs, ov=ov)
    nrows = sum(len(d['rows']) for d in data.values())
    print('rows', nrows, 'interleaved pairs', sum(len(d['pairs']) for d in data.values()),
          'overlap rows', sum(len(d['ov']) for d in data.values()),
          'shared clicks', sum(len(d['shared']) for d in data.values()),
          'rows with a shared click', sum(sum(1 for rs in d['rs'] if any(k in rs for k in d['shared'])) for d in data.values()))
    for part in ('dev', 'test'):
        ns = [n for n in files if split[n] == part]
        print(f'  {part}: files {len(ns)} rows {sum(len(data[n]["rows"]) for n in ns)} pairs {sum(len(data[n]["pairs"]) for n in ns)} overlap rows {sum(len(data[n]["ov"]) for n in ns)}')

    def recall(rule, ns):
        rep = 0; tot = 0
        for n in ns:
            d = data[n]; r, _, _ = score(rule(d['t']), d['rs']); rep += sum(r); tot += len(r)
        return rep / tot

    dev = [n for n in files if split[n] == 'dev']
    test = [n for n in files if split[n] == 'test']
    # choose constants on dev
    gbest = None
    for g in np.round(np.arange(0.10, 1.5001, 0.05), 2):
        v = recall(lambda t: rule_gap(t, g), dev)
        if gbest is None or v > gbest[0] + 1e-12:
            gbest = (v, g)
    tbest = None
    for r in (1.5, 2, 3, 4, 6):
        for C in (0.6, 0.8, 1.0, 1.2, 1.5):
            v = recall(lambda t: rule_track(t, r, C), dev)
            if tbest is None or v > tbest[0] + 1e-12:
                tbest = (v, r, C)
    print(f'dev choice R0: g={gbest[1]} dev recall {gbest[0]:.4f}')
    print(f'dev choice R1: r={tbest[1]} C={tbest[2]} dev recall {tbest[0]:.4f}')
    g = gbest[1]; r, C = tbest[1], tbest[2]
    R0 = lambda t: rule_gap(t, g)
    R1 = lambda t: rule_track(t, r, C)

    # per-file results
    per = {}
    for n in files:
        d = data[n]
        rep0, m0, c0 = score(R0(d['t']), d['rs'])
        rep1, m1, c1 = score(R1(d['t']), d['rs'])
        per[n] = dict(rep0=rep0, rep1=rep1, m0=m0, c0=c0, m1=m1, c1=c1)

    def summarize(ns, label):
        out = {}
        for key, sel in (('all', lambda d, i: True), ('overlap', lambda d, i: i in d['ov']), ('single', lambda d, i: i not in d['ov'])):
            a0 = a1 = tot = 0
            for n in ns:
                d = data[n]
                for i in range(len(d['rows'])):
                    if sel(d, i):
                        tot += 1; a0 += per[n]['rep0'][i]; a1 += per[n]['rep1'][i]
            out[key] = (a0, a1, tot)
            print(f'  {label} {key:8s} rows {tot:5d}  R0 {a0:5d} ({a0 / max(tot, 1):.3f})  R1 {a1:5d} ({a1 / max(tot, 1):.3f})')
        m0 = sum(per[n]['m0'] for n in ns); c0 = sum(per[n]['c0'] for n in ns)
        m1 = sum(per[n]['m1'] for n in ns); c1 = sum(per[n]['c1'] for n in ns)
        print(f'  {label} precision R0 {m0}/{c0} = {m0 / c0:.3f}   R1 {m1}/{c1} = {m1 / c1:.3f}')
        return out

    print('RESULTS (constants from dev)')
    summarize(dev, 'dev ')
    res = summarize(test, 'test')
    # bootstrap over test groups
    tg = sorted(set(gid[n] for n in test))
    gv = []
    for gi in tg:
        ns = [n for n in test if gid[n] == gi]
        a0 = sum(sum(per[n]['rep0']) for n in ns); a1 = sum(sum(per[n]['rep1']) for n in ns)
        tot = sum(len(per[n]['rep0']) for n in ns)
        gv.append((a0, a1, tot))
    diff = lambda vs: (sum(v[1] for v in vs) - sum(v[0] for v in vs)) / sum(v[2] for v in vs)
    lo, hi = boot(gv, diff, 1)
    d_obs = diff(gv)
    print(f'(A) test recall R1 - R0 = {d_obs:+.4f}  95% group bootstrap [{lo:+.4f}, {hi:+.4f}]  groups {len(tg)}')
    sd0 = res['single'][0] / res['single'][2]; sd1 = res['single'][1] / res['single'][2]
    print(f'    single-row recall change R1 - R0 = {sd1 - sd0:+.4f} (qualifier if < -0.05)')
    print('    per test group (R0, R1, rows):', [(gl[gi][0], v[0], v[1], v[2]) for gi, v in zip(tg, gv)])
    passA = lo > 0
    print('(A) verdict:', 'PASS' if passA else 'FAIL', '| qualified' if passA and sd1 - sd0 < -0.05 else '')
    # leave-one-test-group-out sensitivity
    for i in range(len(gv)):
        rest = gv[:i] + gv[i + 1:]
        print(f'    without {gl[tg[i]][0]}: {diff(rest):+.4f}')

    # ---------------- audio audit
    sos = butter(4, [2000, 24000], btype='bandpass', fs=96000, output='sos')
    pair_rows = []; ctrl_rows = []; nexcl = 0
    for n in files:
        d = data[n]
        x, fs = sf.read(os.path.join(D, 'wav', n + '.WAV'), dtype='float64')
        assert fs == 96000
        if x.ndim == 2:  # dated note 2: CETI22-027 is stereo; use channel 1
            x = x[:, 0]
        y = sosfiltfilt(sos, x)
        rows = d['rows']
        allc = sorted((tt, ri) for ri, rr in enumerate(rows) for tt in rr)
        times = np.array([a for a, _ in allc]); owners = np.array([b for _, b in allc])

        def feats(ri):
            nonlocal nexcl
            out = []
            for tt in rows[ri]:
                near = (np.abs(times - tt) < 0.003) & (owners != ri)
                if near.any():
                    nexcl += 1; continue
                c = int(round(tt * fs)); h = int(round(0.0015 * fs))
                a = max(c - h, 0); b = min(c + h + 1, len(y))
                if b - a < 3:
                    continue
                seg = y[a:b]; p = a + int(np.argmax(np.abs(seg)))
                lvl = 20 * math.log10(np.abs(y[p]) + 1e-12)
                s0 = p - int(round(0.0005 * fs)); s1 = s0 + 192
                if s0 < 0 or s1 > len(y):
                    continue
                w = y[s0:s1] * np.hanning(192)
                F = np.abs(np.fft.rfft(w)); fr = np.fft.rfftfreq(192, 1 / fs)
                m = (fr >= 2000) & (fr <= 24000)
                cen = float((F[m] * fr[m]).sum() / max(F[m].sum(), 1e-20))
                out.append((lvl, cen))
            return out

        F = [None] * len(rows)
        for ri in range(len(rows)):
            F[ri] = feats(ri)

        def sep(A, B):
            A = np.array(A); B = np.array(B)
            al = auc(A[:, 0], B[:, 0]); ac = auc(A[:, 1], B[:, 1])
            return 2 * max(abs(al - .5), abs(ac - .5))

        for a, b in d['pairs']:
            if len(F[a]) >= 3 and len(F[b]) >= 3:
                s = sep(F[a], F[b])
                pair_rows.append((n, gid[n], a, b, s, len(F[a]), len(F[b])))
        for ri in range(len(rows)):
            if ri not in d['ov'] and len(rows[ri]) >= 6 and len(F[ri]) >= 6:
                s = sep(F[ri][0::2], F[ri][1::2])
                ctrl_rows.append((n, gid[n], ri, s, len(F[ri])))
    print('AUDIO AUDIT')
    print(f'  clicks left out (within 3 ms of another row\'s click): {nexcl}')
    total_pairs = sum(len(d['pairs']) for d in data.values())
    print(f'  eligible interleaved pairs {len(pair_rows)} of {total_pairs}; control single rows {len(ctrl_rows)}')

    def shares(sel):
        P = [p for p in pair_rows if sel(p[0])]; Cr = [c for c in ctrl_rows if sel(c[0])]
        sp = sum(p[4] >= 0.8 for p in P); sc = sum(c[3] >= 0.8 for c in Cr)
        return sp, len(P), sc, len(Cr)

    for label, sel in (('all', lambda n: True), ('test', lambda n: split[n] == 'test'), ('dev', lambda n: split[n] == 'dev')):
        sp, np_, sc, nc = shares(sel)
        print(f'  {label}: separated pairs {sp}/{np_} = {sp / max(np_, 1):.3f}; separated control rows {sc}/{nc} = {sc / max(nc, 1):.3f}')
    G = sorted(set(gid.values()))
    gvals = []
    for gi in G:
        P = [p for p in pair_rows if p[1] == gi]; Cr = [c for c in ctrl_rows if c[1] == gi]
        gvals.append((sum(p[4] >= 0.8 for p in P), len(P), sum(c[3] >= 0.8 for c in Cr), len(Cr)))

    def dshare(vs):
        np_ = sum(v[1] for v in vs); nc = sum(v[3] for v in vs)
        if np_ == 0 or nc == 0:
            return 0.0
        return sum(v[0] for v in vs) / np_ - sum(v[2] for v in vs) / nc
    lo, hi = boot(gvals, dshare, 2)
    print(f'(B) share difference {dshare(gvals):+.4f}  95% group bootstrap [{lo:+.4f}, {hi:+.4f}]  groups {len(G)}')
    print('(B) verdict:', 'PASS' if lo > 0 else 'FAIL')
    print('    per group (sep pairs, pairs, sep ctrl, ctrl):', [(gl[gi][0], *v) for gi, v in zip(G, gvals)])
    for i in range(len(gvals)):
        if gvals[i][1]:
            print(f'    without {gl[G[i]][0]}: {dshare(gvals[:i] + gvals[i + 1:]):+.4f}')
    # audio vs splitting: of eligible pairs, how many did R1 reproduce both rows?
    both = sum(1 for p in pair_rows if per[p[0]]['rep1'][p[2]] and per[p[0]]['rep1'][p[3]])
    bs = sum(1 for p in pair_rows if per[p[0]]['rep1'][p[2]] and per[p[0]]['rep1'][p[3]] and p[4] >= 0.8)
    print(f'  eligible pairs with both rows reproduced by R1: {both}; of those audio-separated: {bs}')


main()
