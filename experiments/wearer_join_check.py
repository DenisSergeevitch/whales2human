#!/usr/bin/env python3
"""Independent checker for experiments/wearer-join-plan.md (written from the plan only).

Usage: python3 -I experiments/wearer_join_check.py "$D" [--rotations N] [--procs 3] [--cases PATH]
Standard library only. Times are exact integers in units of 1e-28 s (so that the
rotation offset k/1e6 * L stays an exact integer; 1e-22 s units * 1e6).
"""
import argparse
import bisect
import collections
import csv
import hashlib
import math
import os
import random
import statistics
import sys
from fractions import Fraction

D = None  # input directory, set from the command line
SHAFILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'wearer-join.sha256')
S19A = 'S19A/dswp-2014-2016-retagged-maor-2025.csv'
S01 = 'S01/DominicaCodas.csv'

UNIT = 10 ** 28          # integer time units per second
SEC = UNIT
MS = UNIT // 1000
LAM = 1.0


def tint(s):
    """exact decimal string -> integer number of 1e-28 s units"""
    q = Fraction(s) * UNIT
    assert q.denominator == 1, s
    return q.numerator


def fsec(v):
    f = Fraction(v, UNIT)
    return str(f)


# ---------------------------------------------------------------- hashes

def check_hashes():
    want = {}
    with open(SHAFILE, encoding='utf-8') as fh:
        for ln in fh:
            ln = ln.strip()
            if not ln:
                continue
            h, p = ln.split(None, 1)
            want[p.strip().lstrip('*')] = h.lower()
    for p in (S19A, S01):
        h = hashlib.sha256()
        with open(os.path.join(D, p), 'rb') as fh:
            for chunk in iter(lambda: fh.read(1 << 20), b''):
                h.update(chunk)
        assert h.hexdigest() == want[p], ('hash mismatch', p)
    print('hashes OK:', S19A, S01)


# ---------------------------------------------------------------- data

class Row:
    __slots__ = ('line', 'tag', 'role', 'n', 'clicks', 'complete', 'start', 'end',
                 'reach', 'icis', 'ipi', 'flag', 'cl', 'code')


def load():
    with open(os.path.join(D, S01), newline='', encoding='utf-8-sig') as fh:
        rd = csv.DictReader(fh)
        s01 = {}
        for r in rd:
            ds = r['Date'].strip()
            sep = '/' if '/' in ds else '-'
            dd, mm, yy = ds.split(sep)
            s01[r['codaNUM2018'].strip()] = (int(yy), int(mm), int(dd))
    rows = []
    with open(os.path.join(D, S19A), newline='', encoding='utf-8') as fh:
        rd = csv.reader(fh)
        hdr = next(rd)
        ix = {h: i for i, h in enumerate(hdr)}
        for lineno, rec in enumerate(rd, start=2):
            r = Row()
            r.line = lineno
            r.tag = rec[ix['Tag']].strip()
            fo = rec[ix['Focal']].strip()
            if fo == '':
                r.role = None
            elif Fraction(fo) == 1:
                r.role = 'W'
            elif Fraction(fo) == 0:
                r.role = 'O'
            else:
                raise ValueError(fo)
            r.n = int(rec[ix['nClicks']])
            r.code = rec[ix['codaNUM2018']].strip()
            ts = tint(rec[ix['TsTo']])
            r.icis = []
            for k in range(1, 41):
                s = rec[ix['ICI%d' % k]].strip()
                r.icis.append(Fraction(s) if s != '' else None)
            clicks = [ts]
            cur = ts
            for v in r.icis:
                if v is None or v <= 0:
                    break
                q = v * UNIT
                assert q.denominator == 1
                cur += q.numerator
                clicks.append(cur)
            r.clicks = clicks
            r.start = ts
            r.reach = clicks[-1]
            r.complete = (r.n <= 40 and len(clicks) >= r.n)
            if r.complete:
                r.clicks = clicks[:r.n]
                r.end = r.clicks[-1]
                r.reach = r.end
            else:
                r.end = None
            vals = []
            for k in range(1, 41):
                s = rec[ix['IPI%d' % k]].strip()
                if s == '':
                    continue
                v = Fraction(s)
                if 0 < v < 20:
                    vals.append(v)
            r.ipi = statistics.median(vals) if vals else None
            r.flag = False
            rows.append(r)
    # tag dates
    cnt = collections.defaultdict(collections.Counter)
    for r in rows:
        if r.code in s01:
            cnt[r.tag][s01[r.code]] += 1
    tagdate = {}
    for t in sorted({r.tag for r in rows}):
        mc = cnt[t].most_common()
        assert mc, t
        top = [d for d, c in mc if c == mc[0][1]]
        assert len(top) == 1, ('date tie', t, top)
        y, m, d = top[0]
        tagdate[t] = '%04d-%02d-%02d' % (y, m, d)
    for t in ('sw115b', 'sw133b', 'sw134a'):
        assert tagdate[t].startswith('2016'), (t, tagdate[t])
    return rows, tagdate


def set_flags(rows, tagdate):
    two = Fraction(2, 1000)
    by = collections.defaultdict(list)
    for r in rows:
        by[(tagdate[r.tag], r.n)].append(r)
    for r in rows:
        if r.role != 'W':
            continue
        for o in by[(tagdate[r.tag], r.n)]:
            if o.tag == r.tag:
                continue
            ok = True
            for a, b in zip(r.icis, o.icis):
                if a is None or b is None:
                    if not (a is None and b is None):
                        ok = False
                        break
                elif abs(a - b) > two:
                    ok = False
                    break
            if ok:
                r.flag = True
                o.flag = True


def clusters(rows):
    """returns per tag: sorted rows, list of clusters (start, end, [rows])"""
    by = collections.defaultdict(list)
    for r in rows:
        by[r.tag].append(r)
    out = {}
    for t, rs in by.items():
        rs.sort(key=lambda r: (r.start, r.line))
        cls = []
        cur = None
        for r in rs:
            if cur is not None and r.start <= cur[1] + 30 * SEC:
                cur[2].append(r)
                cur[1] = max(cur[1], r.reach)
            else:
                cur = [r.start, r.reach, [r]]
                cls.append(cur)
            r.cl = len(cls) - 1
        out[t] = (rs, cls)
    return out


# ---------------------------------------------------------------- cases

def build_cases(rows, tagdate, cl):
    recon = collections.Counter()
    cases = []
    cens_reason = collections.Counter()
    for t in sorted(cl):
        rs, cls = cl[t]
        if not any(r.role is not None for r in rs):
            recon['focal unknown'] += sum(1 for r in rs if r.role is None)
            continue
        assert all(r.role is not None for r in rs)
        wear = [r for r in rs if r.role == 'W']
        spans = [(r.reach, r.reach + 7 * SEC) for r in rs if r.role == 'O' and not r.complete]
        flagged = [r for r in rs if r.flag]
        for k, W in enumerate(wear):
            Wn = wear[k + 1] if k + 1 < len(wear) else None
            if not W.complete:
                recon['unknown end'] += 1
                continue
            E = W.end
            if W.flag or any(f.start <= E and f.reach >= E - 60 * SEC for f in flagged):
                recon['duplicate flag'] += 1
                continue
            if Wn is not None and Wn.start <= E:
                recon['own overlap'] += 1
                continue
            if any(a <= E <= b for a, b in spans):
                recon['origin blocked'] += 1
                continue
            cands = [(60 * SEC, '60s'), (cls[W.cl][1] - E, 'cluster end')]
            for a, b in spans:
                if a > E:
                    cands.append((a - E, 'blocked span'))
            for f in flagged:
                if f.start > E:
                    cands.append((f.start - E, 'flagged row start'))
            cmin = min(c[0] for c in cands)
            event = 0
            fu = cmin
            reason = [c[1] for c in cands if c[0] == cmin]
            if Wn is not None and Wn.cl == W.cl and Wn.start - E <= 60 * SEC:
                e = Wn.start - E
                if e <= cmin:
                    fu = e
                    if Wn.flag:
                        reason = ['flagged target']
                    else:
                        event = 1
                        reason = ['event']
            if fu <= 0:
                recon['no follow-up'] += 1
                continue
            recon['retained'] += 1
            for x in set(reason):
                cens_reason[x] += 1
            cases.append(dict(tag=t, date=tagdate[t], line=W.line, E=E, fu=fu, event=event,
                              target=(Wn.line if Wn is not None else None),
                              reason=tuple(sorted(set(reason)))))
    return cases, recon, cens_reason


# ---------------------------------------------------------------- covariates

def cnt(L, lo, hi):
    """number of values v in L (sorted) with lo < v <= hi"""
    return bisect.bisect_right(L, hi) - bisect.bisect_right(L, lo)


LOG = [math.log(1 + n) for n in range(5000)]


def sources(cl, shift=None):
    """per tag base lists. shift: dict row-id -> integer shift (rotation)."""
    src = {}
    for t, (rs, cls) in cl.items():
        ons, ends, wends = [], [], []
        for r in rs:
            if r.role == 'O':
                d = shift.get(id(r), 0) if shift else 0
                ons.append(r.start + d)
                if r.complete:
                    ends.append(r.end + d)
            elif r.role == 'W' and r.complete and not r.flag:
                wends.append(r.end)
        ons.sort(); ends.sort(); wends.sort()
        src[t] = dict(ons=ons, ends=ends, wends=wends)
    return src


def xvec(s, cues, t):
    """cues: list of (sorted list, lo_off, hi_off): indicator of a value in (t-lo_off, t-hi_off]"""
    x = []
    for L, lo, hi in cues:
        x.append(1.0 if cnt(L, t - lo, t - hi) > 0 else 0.0)
    x.append(1.0 if cnt(s['ends'], t - 2 * SEC, t) > 0 else 0.0)
    x.append(LOG[cnt(s['ends'], t - 60 * SEC, t - 2 * SEC)])
    x.append(LOG[cnt(s['ons'], t - 60 * SEC, t - SEC)])
    x.append(LOG[cnt(s['wends'], t - 60 * SEC, t)])
    return tuple(x)


def risksets(cases):
    """list of events: (case index, [risk set case indices]) - brute force"""
    evs = []
    by = collections.defaultdict(list)
    for j, c in enumerate(cases):
        by[c['tag']].append(j)
    for i, c in enumerate(cases):
        if not c['event']:
            continue
        e = c['fu']
        R = [j for j in by[c['tag']] if cases[j]['fu'] >= e]
        assert i in R
        evs.append((i, R))
    return evs


def design(cases, evs, src, cuefn):
    """returns list of (tag, date, x_i, [(x_j, mult)], cuevals_i, mean cue over R)"""
    out = []
    for i, R in evs:
        c = cases[i]
        e = c['fu']
        s = src[c['tag']]
        cues = cuefn(c['tag'])
        xi = xvec(s, cues, c['E'] + e)
        comp = collections.Counter()
        for j in R:
            comp[xvec(s, cues, cases[j]['E'] + e)] += 1
        out.append((c['tag'], c['date'], xi, list(comp.items()), len(R)))
    return out


# ---------------------------------------------------------------- Cox

def solve(A, b):
    n = len(b)
    M = [list(A[i]) + [b[i]] for i in range(n)]
    for c in range(n):
        p = max(range(c, n), key=lambda r: abs(M[r][c]))
        M[c], M[p] = M[p], M[c]
        for r in range(n):
            if r != c:
                f = M[r][c] / M[c][c]
                if f:
                    for k in range(c, n + 1):
                        M[r][k] -= f * M[c][k]
    return [M[i][n] / M[i][i] for i in range(n)]


def sel(x, cols):
    return tuple(x[k] for k in cols)


def project(des, cols):
    out = []
    for tag, date, xi, rs, nR in des:
        comp = collections.Counter()
        for xj, m in rs:
            comp[sel(xj, cols)] += m
        out.append((sel(xi, cols), list(comp.items())))
    return out


def fit(evs, p):
    beta = [0.0] * p
    for it in range(100):
        g = [-LAM * b for b in beta]
        I = [[(LAM if a == b else 0.0) for b in range(p)] for a in range(p)]
        for xi, rs in evs:
            etas = [sum(b * v for b, v in zip(beta, xj)) for xj, m in rs]
            mx = max(etas)
            S0 = 0.0
            S1 = [0.0] * p
            S2 = [[0.0] * p for _ in range(p)]
            for (xj, m), et in zip(rs, etas):
                w = m * math.exp(et - mx)
                S0 += w
                for a in range(p):
                    wa = w * xj[a]
                    S1[a] += wa
                    row = S2[a]
                    for b in range(a, p):
                        row[b] += wa * xj[b]
            mu = [v / S0 for v in S1]
            for a in range(p):
                g[a] += xi[a] - mu[a]
                for b in range(a, p):
                    v = S2[a][b] / S0 - mu[a] * mu[b]
                    I[a][b] += v
                    if b != a:
                        I[b][a] += v
        step = solve(I, g)
        beta = [b + s for b, s in zip(beta, step)]
        if max(abs(s) for s in step) < 1e-10:
            return beta, it + 1
    raise RuntimeError('Newton did not converge')


def logp(beta, xi, rs):
    etas = [sum(b * v for b, v in zip(beta, xj)) for xj, m in rs]
    mx = max(etas)
    lse = mx + math.log(sum(m * math.exp(et - mx) for (xj, m), et in zip(rs, etas)))
    return sum(b * v for b, v in zip(beta, xi)) - lse


def objective(beta, evs):
    return sum(logp(beta, xi, rs) for xi, rs in evs) - LAM / 2 * sum(b * b for b in beta)


def O_E(des, col=0):
    O = sum(1 for d in des if d[2][col] == 1.0)
    E = sum(sum(m for xj, m in d[3] if xj[col] == 1.0) / d[4] for d in des)
    return O, E


def Phi(z):
    return 0.5 * (1 + math.erf(z / math.sqrt(2)))


# ---------------------------------------------------------------- rotation worker

_G = {}


def rot_worker(args):
    r, shift = args
    cl, cases, evs = _G['cl'], _G['cases'], _G['evs']
    src = sources(cl, shift)
    des = design(cases, evs, src, lambda t: [(src[t]['ons'], SEC, 0)])
    b, _ = fit(project(des, (0, 1, 2, 3, 4)), 5)
    O = sum(1 for d in des if d[2][0] == 1.0)
    return r, b[0], O


def verdict(nev, Eown, beta_on, p_upper, p_lower, gain, dgains_scored, beta_dom, hr_hi):
    if nev < 100 or Eown < 15:
        return 'evidence gap'
    if (beta_on > 0 and p_upper is not None and p_upper <= 0.05 and gain > 0
            and len(dgains_scored) > 0
            and sum(1 for g in dgains_scored if g > 0) * 2 >= len(dgains_scored)
            and beta_dom > 0):
        return 'supported'
    if (beta_on <= 0 and hr_hi < 1.5) or (beta_on < 0 and p_lower is not None and p_lower <= 0.05):
        return 'refuted'
    return 'inconclusive'


# ---------------------------------------------------------------- main

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--rotations', type=int, default=499)
    ap.add_argument('--procs', type=int, default=3)
    ap.add_argument('root', help='input directory D')
    ap.add_argument('--cases', dest='tsv', default='cases_check.tsv')
    A = ap.parse_args()
    global D
    D = A.root

    check_hashes()
    rows, tagdate = load()
    print('tag dates:')
    for t in sorted(tagdate):
        print('  %s %s' % (t, tagdate[t]))
    set_flags(rows, tagdate)
    print('flagged rows: %d (wearer %d, other %d, unknown-role %d)' % (
        sum(r.flag for r in rows), sum(r.flag for r in rows if r.role == 'W'),
        sum(r.flag for r in rows if r.role == 'O'), sum(r.flag for r in rows if r.role is None)))
    cl = clusters(rows)
    cases, recon, cens = build_cases(rows, tagdate, cl)
    order = ['focal unknown', 'unknown end', 'duplicate flag', 'own overlap', 'origin blocked',
             'no follow-up', 'retained']
    print('candidate wearer-row reconciliation:')
    for k in order:
        print('  %-15s %d' % (k, recon[k]))
    print('  %-15s %d  (wearer rows %d + unlabelled rows %d = %d)' % (
        'sum', sum(recon.values()), sum(1 for r in rows if r.role == 'W'),
        sum(1 for r in rows if r.role is None),
        sum(1 for r in rows if r.role in ('W', None))))
    assert sum(recon.values()) == sum(1 for r in rows if r.role in ('W', None))
    nflag_cens = sum(1 for c in cases if not c['event'] and
                     ('flagged target' in c['reason'] or 'flagged row start' in c['reason']))
    print('duplicate rule: intervals excluded = %d; retained intervals censored at a flagged row = %d'
          ' (flagged target %d, flagged row start %d)' % (
              recon['duplicate flag'], nflag_cens,
              sum(1 for c in cases if 'flagged target' in c['reason']),
              sum(1 for c in cases if not c['event'] and 'flagged row start' in c['reason'])))
    print('end reasons of retained intervals (ties counted under each):',
          dict(sorted(cens.items())))
    nev = sum(c['event'] for c in cases)
    print('retained intervals: %d, events: %d' % (len(cases), nev))

    with open(A.tsv, 'w', encoding='utf-8') as fh:
        fh.write('tag\tdate\tW_line\tE_s\tfollowup_s\tevent\ttarget_line\n')
        for c in cases:
            fh.write('%s\t%s\t%d\t%s\t%s\t%d\t%s\n' % (c['tag'], c['date'], c['line'], fsec(c['E']),
                                                       fsec(c['fu']), c['event'], c['target']))

    evs = risksets(cases)
    npairs = sum(len(R) for i, R in evs)
    print('risk-set pairs (uncompressed): %d' % npairs)
    src = sources(cl)
    maincue = lambda t: [(src[t]['ons'], SEC, 0)]
    des = design(cases, evs, src, maincue)
    FULL, BASE = (0, 1, 2, 3, 4), (1, 2, 3, 4)
    O, Eown = O_E(des)

    # per date / tag
    def strat(keyf):
        agg = collections.defaultdict(lambda: [0, 0, 0, 0.0])
        for c in cases:
            agg[keyf(c['tag'], c['date'])][0] += 1
        for d in des:
            a = agg[keyf(d[0], d[1])]
            a[1] += 1
            a[2] += int(d[2][0] == 1.0)
            a[3] += sum(m for xj, m in d[3] if xj[0] == 1.0) / d[4]
        return agg
    print('per date: intervals events O E_own')
    bydate = strat(lambda t, d: d)
    for k in sorted(bydate):
        a = bydate[k]
        print('  %s %4d %4d %4d %9.4f' % (k, a[0], a[1], a[2], a[3]))
    print('per tag: intervals events O E_own')
    bytag = strat(lambda t, d: t)
    for k in sorted(bytag):
        a = bytag[k]
        print('  %s %4d %4d %4d %9.4f' % (k, a[0], a[1], a[2], a[3]))
    domtag = max(sorted(bytag), key=lambda k: bytag[k][1])
    print('dominant tag: %s events %d of %d, cue events %d of %d' % (
        domtag, bytag[domtag][1], nev, bytag[domtag][2], O))

    # self-check: compressed vs uncompressed log-likelihood at a test beta
    tb = [0.3, -0.2, 0.1, 0.05, -0.1]
    unc = []
    for i, R in evs[:50]:
        c = cases[i]; s = src[c['tag']]; cu = maincue(c['tag'])
        unc.append((xvec(s, cu, c['E'] + c['fu']),
                    [(xvec(s, cu, cases[j]['E'] + c['fu']), 1) for j in R]))
    pf = project(des[:50], FULL)
    assert abs(objective(tb, unc) - objective(tb, pf)) < 1e-9

    PF, PB = project(des, FULL), project(des, BASE)
    bF, itF = fit(PF, 5)
    bB, itB = fit(PB, 4)
    print('full model beta (z_on, z_end, a, b, w): ' + ' '.join('%.10f' % v for v in bF) +
          '  [%d iterations, objective %.10f]' % (itF, objective(bF, PF)))
    print('base model beta (z_end, a, b, w):       ' + ' '.join('%.10f' % v for v in bB) +
          '  [%d iterations, objective %.10f]' % (itB, objective(bB, PB)))
    beta_on = bF[0]
    print('HR = exp(beta_on) = %.6f' % math.exp(beta_on))

    # leave-one-date-out
    dates = sorted({c['date'] for c in cases})
    tot = 0.0
    dg = {}
    jk = {}
    for d in dates:
        trF = [x for x, dd in zip(PF, des) if dd[1] != d]
        trB = [x for x, dd in zip(PB, des) if dd[1] != d]
        bf, _ = fit(trF, 5)
        bb, _ = fit(trB, 4)
        jk[d] = bf
        diffs = [logp(bf, *x) - logp(bb, *y) for x, y, dd in zip(PF, PB, des) if dd[1] == d]
        tot += sum(diffs)
        dg[d] = (sum(diffs) / len(diffs) if diffs else None, len(diffs))
    gain = tot / nev
    print('held-out gain (nats/event): %.8f' % gain)
    print('per-date gains:')
    for d in dates:
        g, n = dg[d]
        print('  %s events %3d gain %s%s' % (d, n, 'None' if g is None else '%.8f' % g,
                                             '  scored' if n >= 10 else ''))
    scored = [dg[d][0] for d in dates if dg[d][1] >= 10]
    print('scored dates: %d, with gain > 0: %d' % (len(scored), sum(1 for g in scored if g > 0)))
    Dn = len(dates)
    bj = [jk[d][0] for d in dates]
    mj = sum(bj) / Dn
    SE = math.sqrt((Dn - 1) / Dn * sum((b - mj) ** 2 for b in bj))
    lo, hi = beta_on - 1.96 * SE, beta_on + 1.96 * SE
    print('jackknife over %d dates: SE = %.8f, HR 95%% CI = (%.6f, %.6f)' % (
        Dn, SE, math.exp(lo), math.exp(hi)))
    power = Phi(math.log(2) / SE - 1.645)
    print('approximate power at HR 2.0: %.6f' % power)
    domdate = max(dates, key=lambda d: (dg[d][1], [-ord(ch) for ch in d]))
    print('dominant date %s (events %d): beta_on without it = %.10f (HR %.6f)' % (
        domdate, dg[domdate][1], jk[domdate][0], math.exp(jk[domdate][0])))
    dev_dates = [d for d in dates if dg[d][1] > 0]
    if len(dev_dates) != Dn:
        bj2 = [jk[d][0] for d in dev_dates]
        m2 = sum(bj2) / len(bj2)
        se2 = math.sqrt((len(bj2) - 1) / len(bj2) * sum((b - m2) ** 2 for b in bj2))
        print('  (jackknife over the %d dates with events only: SE %.8f)' % (len(bj2), se2))

    # rotation null
    R = A.rotations
    p_upper = p_lower = None
    Erot = None
    if R > 0:
        rng = random.Random(20261221)
        shifts = []
        for r in range(1, R + 1):
            sh = {}
            for t in sorted(cl):
                rs, cls = cl[t]
                for cs, ce, members in cls:
                    L = ce - cs
                    if L <= 0:
                        continue
                    k = rng.randrange(1000000)
                    assert (k * L) % 1000000 == 0
                    u = k * L // 1000000
                    for m in members:
                        if m.role == 'O':
                            s2 = m.start + u
                            sh[id(m)] = u - L if s2 >= ce else u
            shifts.append((r, sh))
        _G.update(cl=cl, cases=cases, evs=evs)
        if A.procs > 1:
            import multiprocessing as mp
            with mp.get_context('fork').Pool(A.procs) as pool:
                res = pool.map(rot_worker, shifts, chunksize=4)
        else:
            res = [rot_worker(s) for s in shifts]
        res.sort()
        br = [b for _, b, _ in res]
        Os = [o for _, _, o in res]
        Erot = sum(Os) / R
        p_upper = (1 + sum(1 for b in br if b >= beta_on)) / (R + 1)
        p_lower = (1 + sum(1 for b in br if b <= beta_on)) / (R + 1)
        print('rotations: %d; E_rot = %.6f; mean rotated beta_on = %.8f; median = %.8f' % (
            R, Erot, sum(br) / R, statistics.median(br)))
        print('first rotated beta_on values:', ' '.join('%.8f' % b for b in br[:5]))
        print('p_upper = %.6f, p_lower = %.6f' % (p_upper, p_lower))
    else:
        print('rotations: 0; p unknown')
    print('O = %d, E_own = %.8f, O/E_own = %.6f%s' % (
        O, Eown, O / Eown, '' if Erot is None else ', E_rot = %.6f, O/E_rot = %.6f' % (Erot, O / Erot)))

    # sensitivity
    print('sensitivity analyses (not used for the verdict):')
    d2 = design(cases, evs, src, lambda t: [(src[t]['ons'], SEC, SEC // 5)])
    b2, _ = fit(project(d2, FULL), 5)
    o2, e2 = O_E(d2)
    print('  cue window (t-1, t-0.2]: beta_on %.8f HR %.6f O %d E_own %.6f' % (b2[0], math.exp(b2[0]), o2, e2))
    keep = [k for k, d in enumerate(des) if d[0] != 'sw061b']
    b3, _ = fit([PF[k] for k in keep], 5)
    o3, e3 = O_E([des[k] for k in keep])
    print('  without sw061b: events %d beta_on %.8f HR %.6f O %d E_own %.6f' % (
        len(keep), b3[0], math.exp(b3[0]), o3, e3))
    scr = {}
    for t, (rs, cls) in cl.items():
        wc = sorted(c for r in rs if r.role == 'W' for c in r.clicks)
        L = []
        for r in rs:
            if r.role != 'O':
                continue
            shared = any(cnt(wc, c - MS - 1, c + MS) > 0 for c in r.clicks)
            if not shared:
                L.append(r.start)
        scr[t] = sorted(L)
    d4 = design(cases, evs, src, lambda t: [(scr[t], SEC, 0)])
    b4, _ = fit(project(d4, FULL), 5)
    o4, e4 = O_E(d4)
    print('  shared-click screen: beta_on %.8f HR %.6f O %d E_own %.6f' % (b4[0], math.exp(b4[0]), o4, e4))
    like, unlike, refs = {}, {}, {}
    for t, (rs, cls) in cl.items():
        wm = [r.ipi for r in rs if r.role == 'W' and r.complete and not r.flag and r.ipi is not None]
        ref = statistics.median(wm) if wm else None
        refs[t] = ref
        lk, ul = [], []
        for r in rs:
            if r.role != 'O':
                continue
            if ref is not None and r.ipi is not None and abs(r.ipi - ref) <= Fraction(1, 10):
                lk.append(r.start)
            else:
                ul.append(r.start)
        like[t], unlike[t] = sorted(lk), sorted(ul)
    d5 = design(cases, evs, src, lambda t: [(like[t], SEC, 0), (unlike[t], SEC, 0)])
    b5, _ = fit(project(d5, (0, 1, 2, 3, 4, 5)), 6)
    o5a, e5a = O_E(d5, 0)
    o5b, e5b = O_E(d5, 1)
    print('  IPI split: wearer-like HR %.6f (beta %.8f) O %d E_own %.6f; unlike/unknown HR %.6f (beta %.8f) O %d E_own %.6f' % (
        math.exp(b5[0]), b5[0], o5a, e5a, math.exp(b5[1]), b5[1], o5b, e5b))

    v = verdict(nev, Eown, beta_on, p_upper, p_lower, gain, scored, jk[domdate][0], math.exp(hi))
    print('VERDICT: %s' % v)


if __name__ == '__main__':
    main()
