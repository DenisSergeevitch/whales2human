#!/usr/bin/env python3
"""Independent checker for experiments/prolong-plan.md (blind reimplementation).

Written from the plan alone; experiments/prolong.py was not read.
Standard library only. Run:  python3 -I experiments/prolong_check.py "$D" --steps OUT.csv

Times are exact integers in units of 1e-28 s (the plan's 1e-22 s ticks times 10^6, so
that the rotation shift u = j*L/10^6 is also an exact integer).  All window edges and the
1 ms / 2 ms / 5 ms / 2 s / 30 s / 60 s / 120 s comparisons are integer comparisons.

Interpretations made where the plan is not explicit (most literal reading chosen):

 1. S01 `Date` strings appear as both dd/mm/yyyy and dd-mm-yyyy; they are normalised to
    one calendar date (separator ignored) before taking the most common date per tag.
    S19A rows whose codaNUM2018 does not occur in S01 do not vote.  A tie in the mode
    would abort (none occurs).
 2. Click times: TsTo + cumulative ICI1..ICI40, stopping at the first ICI <= 0; ICIs after
    a zero are ignored.  A row with n <= 40 keeps at most n clicks.  "Positive gaps
    present" for rule 2 = the leading run of positive ICIs (accumulated gaps).  A row is
    complete iff n <= 40 and that run has >= n-1 gaps.  Last known click = last
    accumulated click (for every row, complete or not).
 3. Duplicate flag: compared pairs are (wearer row on tag A, any row of any Focal value,
    including sw133b's blank-Focal rows, on a different tag B with the same date).
    Equal nClicks is required and every one of the n-1 gaps must be present (accumulated)
    in BOTH rows; a row lacking any of those gaps cannot be flagged by that pair.
    "Within 2 ms" is |difference| <= 2 ms (inclusive).  All "within" tolerances in the
    plan are treated as inclusive (<=).
 4. Rule 3 compares with the immediately preceding wearer row on the tag in (start,line)
    order, whatever its own status (flagged, incomplete, ...): its last known click >
    this row's start.  (Known end and unknown end both reduce to its last known click.)
 5. Rule 4 uses any flagged row on the tag (wearer or other voice).
 6. Rule 5 uses any Focal=0 row on the tag, flagged or not (the plan says "an
    other-voice row", without "unflagged"), and any of its clicks, before or after c_1,
    with |click - c_1| <= 1 ms.
 7. Steps k = 2..K with K = n (complete) or K = 40 (n > 40), and never beyond the last
    known click (the single n>40 row has 40 known clicks, so this does not bind).
 8. "flag after onset" uses any flagged row on the tag (any Focal value) whose start
    lies in (c_1, t_k].
 9. Echo test (ii): X's gaps between consecutive X clicks <= t_k are compared position
    by position with W's gaps c_{i+1}-c_i, using only W gaps whose both clicks are
    <= t_k.  If X has more gaps up to t_k than W has (k-1), the comparison cannot be made
    with marks up to t_k and the echo condition is false.
10. Own history m: the most recent (by start, then line) wearer row on the tag that is
    not duplicate-flagged and whose start < c_1 (strict); m is its stored nClicks
    (even if that row is incomplete or n > 40).  "within 120 s" = c_1 - start <= 120 s.
    Rows excluded as candidates for other reasons may still serve as history.
11. a: unflagged Focal=0 click in the half-open window (c_1 - 2 s, c_1]; act counts
    unflagged Focal=0 row onsets (first clicks) in (c_1 - 60 s, c_1].  The z, a, act
    "other voice" sets exclude blank-Focal rows (only sw133b, which has no wearer).
12. Feature layout: indicators k=2..8 (7) and k>=9 (1), kl, lg, lr, eq, gt, mm, a, act
    (16 base), plus z (17 full).  lg and lr are natural logs of the exact gaps in
    seconds, computed in floating point after exact subtraction.
13. Newton starts at beta = 0 (observed fits) or at the observed full-model beta (warm
    start for rotations); no line search; stop when max|step| < 1e-10 after the update.
    Linear solve by my own Cholesky decomposition.
14. Held-out gain is pooled: mean over all steps of all held-out dates.  Per-date gain
    = mean over that date's steps.  "Gain > 0 on at least half of the scored dates"
    = 2 * #(scored dates with gain > 0) >= #scored dates (vacuously true if there are
    no scored dates).
15. Jackknife SE = sqrt((G-1)/G * sum_i (beta_(i) - mean beta_(.))^2) over the G dates
    with retained steps; interval exp(beta_z +- 1.96 SE) around the full-data beta_z.
16. Dominant date: most cue steps; a tie would be broken by the earliest date (none
    expected).  Its refit uses all steps of the other dates; the gain on the remaining
    dates is the pooled leave-one-date-out gain computed among them only.
17. Rotation clusters are formed for every tag in the file (sorted by name, including
    sw133b and sw114a), from all rows of the tag (any Focal value, flagged or not),
    sorted by (start, line).  A row joins the current cluster iff its start <= largest
    last-known click so far in that cluster + 30 s.  Cluster start = first row's start,
    cluster end = that largest last known click, L = end - start.  One randrange(10**6)
    draw per cluster with L > 0, in tag/cluster order, all draws of rotation r before
    those of rotation r+1.  Only Focal=0 rows are shifted (flagged ones too, but they stay
    excluded from z, a, act).  Wrap test: start + u >= cluster end -> shift u - L.
    Per rotation only the full model is refit (the base model does not depend on the
    rotation) and beta_z recorded.
18. Retained codas = candidates under reason `retained`; "codas with a cue step" counts
    retained codas with at least one retained step having z = 1.
19. Sensitivity (not used for the verdict) reports beta_z and pooled LODO gain:
    without sw061b; z requiring >= 2 entering-row clicks <= t_k; z limited to first
    click in (max(c_1, t_k - 1 s), t_k]; absorption: drop codas for which some
    unflagged Focal=0 row with first click in (c_1, t_K] (t_K = last retained step of the
    coda), i.e. an entering row, has any click (full row) within 5 ms of any click of W
    (all of W's known clicks).
20. In the per-step CSV, `date` is ISO yyyy-mm-dd and `line` is the physical CSV line
    of the row (header = line 1; no field contains a newline, which is asserted).
"""
import argparse
import csv
import hashlib
import math
import multiprocessing
import os
import random
import sys
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from fractions import Fraction

D = None  # input root, set from the command line
HERE = os.path.dirname(os.path.abspath(__file__))
S19A = 'S19A/dswp-2014-2016-retagged-maor-2025.csv'
S01 = 'S01/DominicaCodas.csv'

SCALE = 10 ** 28          # ticks per second
MS = SCALE // 1000
SEC = SCALE
LAM = 1.0
SEED = 20261221

NAMES = ['k2', 'k3', 'k4', 'k5', 'k6', 'k7', 'k8', 'k9+', 'kl', 'lg', 'lr',
         'eq', 'gt', 'mm', 'a', 'act', 'z']
NB = 16
NF = 17


# ---------------------------------------------------------------- input -----

def sha256(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


def verify_hashes():
    want = {}
    with open(os.path.join(HERE, 'prolong.sha256')) as f:
        for ln in f:
            ln = ln.strip()
            if ln:
                h, p = ln.split(None, 1)
                want[p.strip()] = h
    for p in (S19A, S01):
        got = sha256(os.path.join(D, p))
        if want.get(p) != got:
            sys.exit('hash mismatch for %s: %s vs %s' % (p, got, want.get(p)))


def ticks(s):
    v = Fraction(s.strip()) * SCALE
    assert v.denominator == 1, s
    return v.numerator


def norm_date(s):
    s = s.strip().replace('/', '-')
    d, m, y = s.split('-')
    return '%04d-%02d-%02d' % (int(y), int(m), int(d))


def read_rows():
    path = os.path.join(D, S19A)
    with open(path, newline='', encoding='utf-8') as f:
        text = f.read()
    # line numbers: assert no embedded newlines so record i is physical line i+2
    with open(path, newline='', encoding='utf-8') as f:
        recs = list(csv.reader(f))
    nphys = text.count('\n') + (0 if text.endswith('\n') else 1)
    assert len(recs) == nphys, (len(recs), nphys)
    hdr = recs[0]
    ix = {h: i for i, h in enumerate(hdr)}
    rows = []
    for i, r in enumerate(recs[1:]):
        line = i + 2
        fv = r[ix['Focal']].strip()
        if fv == '':
            focal = None
        else:
            focal = 1 if float(fv) == 1.0 else (0 if float(fv) == 0.0 else None)
        n = int(float(r[ix['nClicks']]))
        t0 = ticks(r[ix['TsTo']])
        ic = [ticks(r[ix['ICI%d' % j]]) for j in range(1, 41)]
        clicks = [t0]
        for g in ic:
            if g <= 0:
                break
            if n <= 40 and len(clicks) >= n:
                break
            clicks.append(clicks[-1] + g)
        ngaps = len(clicks) - 1
        complete = n <= 40 and ngaps >= n - 1
        rows.append(dict(tag=r[ix['Tag']].strip(), line=line, focal=focal,
                         rec=r[ix['REC']].strip(), whale=r[ix['Whale']].strip(),
                         n=n, clicks=clicks, complete=complete,
                         start=clicks[0], last=clicks[-1],
                         num=r[ix['codaNUM2018']].strip(), flag=False))
    return rows


def read_s01_dates():
    with open(os.path.join(D, S01), newline='', encoding='utf-8-sig') as f:
        recs = list(csv.reader(f))
    ix = {h.strip(): i for i, h in enumerate(recs[0])}
    out = {}
    for r in recs[1:]:
        out[r[ix['codaNUM2018']].strip()] = norm_date(r[ix['Date']])
    return out


def tag_dates(rows, s01):
    votes = defaultdict(Counter)
    for r in rows:
        d = s01.get(r['num'])
        if d is not None:
            votes[r['tag']][d] += 1
    out = {}
    for t, c in votes.items():
        mc = c.most_common()
        assert len(mc) == 1 or mc[0][1] > mc[1][1], ('date tie', t, mc)
        out[t] = mc[0][0]
    return out


# --------------------------------------------------------- selection --------

def gaps(r):
    c = r['clicks']
    return [c[i + 1] - c[i] for i in range(len(c) - 1)]


def apply_flags(rows, date):
    """Flag wearer rows and same-date other-tag rows with equal n and all gaps <= 2 ms."""
    tol = 2 * MS
    byn = defaultdict(list)
    for r in rows:
        if len(r['clicks']) - 1 >= r['n'] - 1:
            byn[(date.get(r['tag']), r['n'])].append(r)
    for w in rows:
        if w['focal'] != 1:
            continue
        if len(w['clicks']) - 1 < w['n'] - 1:
            continue
        gw = gaps(w)[:w['n'] - 1]
        for o in byn[(date.get(w['tag']), w['n'])]:
            if o['tag'] == w['tag'] or date.get(w['tag']) is None:
                continue
            go = gaps(o)[:o['n'] - 1]
            if all(abs(a - b) <= tol for a, b in zip(gw, go)):
                w['flag'] = True
                o['flag'] = True


REASONS = ['duplicate flag (target)', 'missing gaps', 'wearer self-overlap',
           'duplicate flag (history)', 'ambiguous at onset', 'retained']
ABST = ['flag after onset', 'ambiguous overlap']


def build(rows, date):
    """Return (reason counts, abstention counts, list of coda dicts with steps)."""
    bytag = defaultdict(list)
    for r in rows:
        bytag[r['tag']].append(r)
    reasons = Counter()
    abst = Counter()
    nstep_total = 0
    codas = []
    for tag in sorted(bytag):
        trs = sorted(bytag[tag], key=lambda r: (r['start'], r['line']))
        wear = [r for r in trs if r['focal'] == 1]
        if not wear:
            continue
        others = [r for r in trs if r['focal'] == 0]
        oth_unf = [r for r in others if not r['flag']]
        flagged = [r for r in trs if r['flag']]
        for wi, w in enumerate(wear):
            c = w['clicks']
            c1 = c[0]
            if w['flag']:
                reasons[REASONS[0]] += 1
                continue
            if w['n'] <= 40 and len(c) - 1 < w['n'] - 1:
                reasons[REASONS[1]] += 1
                continue
            if wi > 0 and wear[wi - 1]['last'] > c1:
                reasons[REASONS[2]] += 1
                continue
            if any(f['start'] <= c1 and f['last'] >= c1 - 60 * SEC for f in flagged):
                reasons[REASONS[3]] += 1
                continue
            if any(abs(x - c1) <= MS for o in others for x in o['clicks']):
                reasons[REASONS[4]] += 1
                continue
            reasons[REASONS[5]] += 1
            # own history
            hist = None
            for h in wear:
                if h['flag'] or h['start'] >= c1:
                    continue
                if hist is None or (h['start'], h['line']) > (hist['start'], hist['line']):
                    hist = h
            m = None
            if hist is not None and c1 - hist['start'] <= 120 * SEC:
                m = hist['n']
            K = w['n'] if w['n'] <= 40 else 40
            K = min(K, len(c))
            steps = []
            stopped = None
            wg = gaps(w)
            for k in range(2, K + 1):
                nstep_total += 1
                if stopped is not None:
                    abst[stopped] += 1
                    continue
                t = c[k - 1]
                if any(c1 < f['start'] <= t for f in flagged):
                    stopped = ABST[0]
                    abst[stopped] += 1
                    continue
                amb = False
                wc = c[:k]
                for x in oth_unf:
                    if not (c1 < x['start'] <= t):
                        continue
                    xc = [v for v in x['clicks'] if v <= t]
                    if any(abs(a - b) <= MS for a in xc for b in wc):
                        amb = True
                        break
                    if len(xc) >= 2:
                        xg = [xc[i + 1] - xc[i] for i in range(len(xc) - 1)]
                        if len(xg) <= k - 1 and all(
                                abs(xg[i] - wg[i]) <= 2 * MS for i in range(len(xg))):
                            amb = True
                            break
                if amb:
                    stopped = ABST[1]
                    abst[stopped] += 1
                    continue
                steps.append(k)
            codas.append(dict(tag=tag, date=date[tag], line=w['line'], row=w,
                              m=m, steps=steps))
    return reasons, abst, nstep_total, codas


class OtherIndex:
    """Sorted onsets and clicks of the unflagged Focal=0 rows of one tag."""

    def __init__(self, rowlist, shift=None):
        on = []
        cl = []
        rowsx = []
        for r in rowlist:
            s = shift.get(id(r), 0) if shift else 0
            cs = [v + s for v in r['clicks']]
            on.append(cs[0])
            cl.extend(cs)
            rowsx.append(cs)
        self.on = sorted(on)
        self.cl = sorted(cl)
        self.rows = sorted(rowsx)

    def n_on(self, lo, hi):          # onsets in (lo, hi]
        return bisect_right(self.on, hi) - bisect_right(self.on, lo)

    def n_cl(self, lo, hi):
        return bisect_right(self.cl, hi) - bisect_right(self.cl, lo)


def cue(oi, c1, t, mode='main'):
    if mode == 'main':
        return 1 if oi.n_on(c1, t) > 0 else 0
    if mode == 'last1s':
        return 1 if oi.n_on(max(c1, t - SEC), t) > 0 else 0
    if mode == 'two':
        for cs in oi.rows:
            if c1 < cs[0] <= t and len(cs) >= 2 and cs[1] <= t:
                return 1
        return 0
    raise ValueError(mode)


def design(codas, oidx, mode='main'):
    """Rows of (x list, y, coda index). oidx: tag -> OtherIndex."""
    X = []
    for ci, cd in enumerate(codas):
        w = cd['row']
        c = w['clicks']
        c1 = c[0]
        oi = oidx[cd['tag']]
        a = 1.0 if oi.n_cl(c1 - 2 * SEC, c1) > 0 else 0.0
        act = math.log(1 + oi.n_on(c1 - 60 * SEC, c1))
        m = cd['m']
        g1 = c[1] - c[0]
        for k in cd['steps']:
            t = c[k - 1]
            g = c[k - 1] - c[k - 2]
            x = [0.0] * NF
            x[min(k, 9) - 2] = 1.0
            x[8] = float(max(0, k - 9))
            x[9] = math.log(float(Fraction(g, SCALE)))
            x[10] = math.log(float(Fraction(g, g1)))
            if m is None:
                x[13] = 1.0
            else:
                x[11] = 1.0 if k == m else 0.0
                x[12] = 1.0 if k > m else 0.0
            x[14] = a
            x[15] = act
            x[16] = float(cue(oi, c1, t, mode))
            y = 1 if k == w['n'] else 0
            X.append((x, y, ci))
    return X


# ------------------------------------------------------------- model --------

def softplus(e):
    return e + math.log1p(math.exp(-e)) if e > 0 else math.log1p(math.exp(e))


def cholesky_solve(A, b):
    n = len(b)
    L = [[0.0] * n for _ in range(n)]
    for i in range(n):
        for j in range(i + 1):
            s = A[i][j] - sum(L[i][p] * L[j][p] for p in range(j))
            if i == j:
                assert s > 0, 'matrix not positive definite'
                L[i][i] = math.sqrt(s)
            else:
                L[i][j] = s / L[j][j]
    yv = [0.0] * n
    for i in range(n):
        yv[i] = (b[i] - sum(L[i][p] * yv[p] for p in range(i))) / L[i][i]
    xv = [0.0] * n
    for i in reversed(range(n)):
        xv[i] = (yv[i] - sum(L[p][i] * xv[p] for p in range(i + 1, n))) / L[i][i]
    return xv


def fit(data, d, beta0=None, lam=LAM, maxit=200):
    """Ridge logistic by Newton. data: list of (x, y); uses x[:d]."""
    beta = list(beta0[:d]) if beta0 is not None else [0.0] * d
    xs = [(x[:d], [i for i in range(d) if x[i] != 0.0], y) for x, y in data]
    for _ in range(maxit):
        g = [lam * b for b in beta]
        H = [[0.0] * d for _ in range(d)]
        for i in range(d):
            H[i][i] = lam
        for x, nz, y in xs:
            e = 0.0
            for i in nz:
                e += x[i] * beta[i]
            p = 1.0 / (1.0 + math.exp(-e)) if e >= 0 else math.exp(e) / (1.0 + math.exp(e))
            r = p - y
            w = p * (1.0 - p)
            for ii, i in enumerate(nz):
                xi = x[i]
                g[i] += r * xi
                wxi = w * xi
                Hi = H[i]
                for j in nz[ii:]:
                    Hi[j] += wxi * x[j]
        for i in range(d):
            for j in range(i):
                H[i][j] = H[j][i]
        step = cholesky_solve(H, g)
        beta = [b - s for b, s in zip(beta, step)]
        if max(abs(s) for s in step) < 1e-10:
            return beta
    raise RuntimeError('Newton did not converge')


def objective(data, d, beta, lam=LAM):
    s = 0.5 * lam * sum(b * b for b in beta)
    for x, y in data:
        e = sum(x[i] * beta[i] for i in range(d))
        s += softplus(e) - y * e
    return s


def loss(x, y, beta):
    e = sum(x[i] * beta[i] for i in range(len(beta)))
    return softplus(e) - y * e


def coordinate_search(data, d, lam=LAM, sweeps=3000):
    beta = [0.0] * d
    h = 0.5
    f = objective(data, d, beta, lam)
    while h > 1e-9:
        moved = False
        for i in range(d):
            for s in (h, -h):
                b2 = list(beta)
                b2[i] += s
                f2 = objective(data, d, b2, lam)
                if f2 < f:
                    beta, f, moved = b2, f2, True
                    break
        if not moved:
            h /= 2
        sweeps -= 1
        if sweeps <= 0:
            break
    return beta, f


# ---------------------------------------------------------- analyses --------

def lodo_gain(X, dates_of_rows, use_dates):
    """Pooled and per-date held-out gain over use_dates."""
    tot = 0.0
    cnt = 0
    per = {}
    for dd in use_dates:
        tr = [(x, y) for (x, y, _), dr in zip(X, dates_of_rows) if dr in use_dates and dr != dd]
        te = [(x, y) for (x, y, _), dr in zip(X, dates_of_rows) if dr == dd]
        if not te:
            continue
        bb = fit(tr, NB)
        bf = fit(tr, NF)
        s = sum(loss(x, y, bb) - loss(x, y, bf) for x, y in te)
        per[dd] = s / len(te)
        tot += s
        cnt += len(te)
    return (tot / cnt if cnt else float('nan')), per


def clusters_for(rows_by_tag):
    out = []   # list of (tag, [rows], start, end)
    for tag in sorted(rows_by_tag):
        trs = sorted(rows_by_tag[tag], key=lambda r: (r['start'], r['line']))
        cur = None
        for r in trs:
            if cur is not None and r['start'] <= cur[3] + 30 * SEC:
                cur[1].append(r)
                cur[3] = max(cur[3], r['last'])
            else:
                cur = [tag, [r], r['start'], r['last']]
                out.append(cur)
    return out


G = {}


def rot_worker(args):
    ridx, draws = args
    rows_by_tag = G['rows_by_tag']
    shift = {}
    di = 0
    for cl in G['clusters']:
        L = cl[3] - cl[2]
        if L <= 0:
            continue
        j = draws[di]
        di += 1
        u = j * L
        assert u % 10 ** 6 == 0
        u //= 10 ** 6
        for r in cl[1]:
            if r['focal'] != 0:
                continue
            s = u if r['start'] + u < cl[3] else u - L
            shift[id(r)] = s
    assert di == len(draws)
    oidx = {t: OtherIndex([r for r in rows_by_tag[t] if r['focal'] == 0 and not r['flag']],
                          shift) for t in rows_by_tag}
    X = design(G['codas'], oidx)
    b = fit([(x, y) for x, y, _ in X], NF, beta0=G['beta_full'])
    return ridx, b[16]


# ------------------------------------------------------------ verdict -------

def verdict(n_cue, n_cue_codas, bz, p_pred, p_rev, gain, scored_pos, n_scored,
            bz_dom, or_lo):
    if n_cue < 100 or n_cue_codas < 50:
        return 'evidence gap'
    if (bz < 0 and p_pred is not None and p_pred <= 0.05 and gain > 0
            and 2 * scored_pos >= n_scored and bz_dom < 0):
        return 'supported'
    if bz >= 0 and or_lo > 0.75:
        return 'refuted'
    if bz > 0 and p_rev is not None and p_rev <= 0.05:
        return 'refuted (reverse direction: earlier stop)'
    return 'inconclusive'


# ---------------------------------------------------------- self-tests ------

def mkrow(tag, line, focal, t0s, gaps_s, n=None):
    t0 = ticks(t0s)
    cl = [t0]
    for g in gaps_s:
        cl.append(cl[-1] + ticks(g))
    if n is None:
        n = len(cl)
    complete = n <= 40 and len(cl) - 1 >= n - 1
    return dict(tag=tag, line=line, focal=focal, rec='r', whale=str(focal), n=n,
                clicks=cl, complete=complete, start=cl[0], last=cl[-1], num='', flag=False)


def self_tests():
    # selection path and no look-ahead
    T, Dd = 'tA', {'tA': '2000-01-01', 'tB': '2000-01-01'}
    g4 = ['0.2', '0.2', '0.2', '0.2']
    rows = [
        mkrow('tA', 2, 1, '0', g4),                       # history for row 3
        mkrow('tA', 3, 1, '10', g4),                      # retained, entered at click 3
        mkrow('tA', 4, 0, '10.45', ['0.3', '0.3']),       # cue, first click 10.45
        mkrow('tA', 5, 1, '20', ['0.2', '0.2'], n=5),          # missing gaps (n=5, 2 gaps)
        mkrow('tA', 5, 1, '20.1', g4),                    # self-overlap with prev
        mkrow('tA', 6, 1, '200', ['0.1', '0.1', '0.1']),  # duplicate of tB row -> flagged
        mkrow('tB', 7, 0, '500', ['0.1005', '0.101', '0.1']),
        mkrow('tA', 8, 1, '230', g4),                     # history flag (flag 200 within 60 s)
        mkrow('tA', 9, 1, '400', g4),                     # ambiguous at onset
        mkrow('tA', 10, 0, '400.0009', ['0.5']),
        mkrow('tA', 11, 1, '600', g4),                    # flag after onset at k=3
        mkrow('tA', 12, 1, '600.3', ['0.1', '0.1', '0.1']),
        mkrow('tB', 13, 0, '900', ['0.1', '0.1', '0.1']),
        mkrow('tA', 14, 1, '800', g4),                    # ambiguous overlap at k=4
        mkrow('tA', 15, 0, '800.5', ['0.1001']),          # click 800.6001 within 1 ms of 800.6
        mkrow('tA', 16, 1, '1000', ['0.1'] * 44, n=54),   # n>40: no stop
        mkrow('tA', 17, 0, '1000.85', ['5']),             # second click far later: no look-ahead
    ]
    apply_flags(rows, Dd)
    reasons, abst, ntot, codas = build(rows, Dd)
    assert reasons['duplicate flag (target)'] == 2, reasons      # lines 6 and 12
    assert reasons['missing gaps'] == 1, reasons
    assert reasons['wearer self-overlap'] == 1, reasons
    assert reasons['duplicate flag (history)'] == 1, reasons
    assert reasons['ambiguous at onset'] == 1, reasons
    by = {c['line']: c for c in codas}
    assert by[11]['steps'] == [2], by[11]['steps']
    assert by[14]['steps'] == [2, 3, 4], by[14]['steps']
    assert abst['flag after onset'] == 3 and abst['ambiguous overlap'] == 1, abst
    oidx = {t: OtherIndex([r for r in rows if r['tag'] == t and r['focal'] == 0
                           and not r['flag']]) for t in ('tA', 'tB')}
    X = design(codas, oidx)
    zs = {(codas[ci]['line'], k): x for (x, y, ci), k in
          zip(X, [k for cd in codas for k in cd['steps']])}
    assert [zs[(3, k)][16] for k in (2, 3, 4, 5)] == [0, 0, 1, 1]
    assert zs[(3, 2)][11] == 0 and zs[(3, 5)][11] == 1 and zs[(3, 5)][13] == 0
    assert zs[(2, 2)][13] == 1          # later wearer rows never enter m
    assert zs[(16, 10)][16] == 1 and zs[(16, 9)][16] == 0
    assert all(y == 0 for x, y, ci in X if codas[ci]['line'] == 16)
    assert max(k for cd in codas if cd['line'] == 16 for k in cd['steps']) == 40
    # Newton vs coordinate search
    rng = random.Random(1)
    data = []
    for _ in range(300):
        x = [rng.gauss(0, 1), rng.gauss(0, 1), 1.0, float(rng.random() < 0.3)]
        e = 0.5 * x[0] - x[1] + 0.3 * x[2] - 0.8 * x[3]
        data.append((x, 1 if rng.random() < 1 / (1 + math.exp(-e)) else 0))
    bn = fit(data, 4)
    bc, fc = coordinate_search(data, 4)
    assert abs(objective(data, 4, bn) - fc) < 1e-6 and max(abs(a - b) for a, b in zip(bn, bc)) < 1e-3
    # planted effects
    for mult, sign in ((0.5, -1), (2.0, 1)):
        data = []
        for _ in range(6000):
            k = rng.randint(2, 9)
            z = 1.0 if rng.random() < 0.4 else 0.0
            x = [0.0] * NF
            x[min(k, 9) - 2] = 1.0
            x[13] = 1.0
            x[16] = z
            e = -1.0 + (math.log(mult) if z else 0.0)
            data.append((x, 1 if rng.random() < 1 / (1 + math.exp(-e)) else 0))
        b = fit(data, NF)
        assert (b[16] < 0) == (sign < 0), (mult, b[16])
        if sign > 0:
            v = verdict(1000, 1000, b[16], 0.001, 0.001, 1.0, 5, 5, b[16], 2.0)
            assert v != 'supported'
    assert verdict(1000, 1000, -1.0, None, None, 1.0, 5, 5, -1.0, 0.1) != 'supported'
    print('self-tests passed')


# --------------------------------------------------------------- main -------

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('root', help='input root holding S01/ and S19A/')
    ap.add_argument('--steps', required=True)
    ap.add_argument('--rotations', type=int, default=199)
    ap.add_argument('--procs', type=int, default=4)
    ap.add_argument('--skip-selftest', action='store_true')
    args = ap.parse_args()
    global D
    D = args.root

    if not args.skip_selftest:
        self_tests()
    verify_hashes()
    rows = read_rows()
    s01 = read_s01_dates()
    date = tag_dates(rows, s01)
    for t in ('sw115b', 'sw133b', 'sw134a'):
        assert date[t].startswith('2016'), (t, date[t])
    apply_flags(rows, date)
    nflag = sum(r['flag'] for r in rows)
    reasons, abst, ntot, codas = build(rows, date)

    rows_by_tag = defaultdict(list)
    for r in rows:
        rows_by_tag[r['tag']].append(r)
    oidx = {t: OtherIndex([r for r in rows_by_tag[t] if r['focal'] == 0 and not r['flag']])
            for t in rows_by_tag}
    X = design(codas, oidx)
    dates_rows = [codas[ci]['date'] for _, _, ci in X]
    stepk = [k for cd in codas for k in cd['steps']]

    ncand = sum(1 for r in rows if r['focal'] == 1)
    print('== cases ==')
    print('wearer rows (candidates): %d' % ncand)
    for k in REASONS:
        print('  %-26s %d' % (k, reasons[k]))
    print('  sum of reasons            %d  (reconciles: %s)' % (sum(reasons.values()),
                                                                sum(reasons.values()) == ncand))
    nret = len(X)
    print('steps of retained codas: %d' % ntot)
    print('  retained steps            %d' % nret)
    for k in ABST:
        print('  %-26s %d' % (k, abst[k]))
    print('  retained + abstentions    %d  (reconciles: %s)' % (nret + sum(abst.values()),
                                                                nret + sum(abst.values()) == ntot))
    nstop = sum(y for _, y, _ in X)
    ncue = sum(1 for x, _, _ in X if x[16] == 1)
    cue_codas = {ci for x, _, ci in X if x[16] == 1}
    print('duplicate-flagged rows: %d' % nflag)
    print('  codas removed by flags: target %d, history %d; steps removed (flag after onset) %d'
          % (reasons[REASONS[0]], reasons[REASONS[3]], abst[ABST[0]]))
    print('stops: %d   cue steps: %d   codas with a cue step: %d   retained codas: %d'
          % (nstop, ncue, len(cue_codas), reasons['retained']))

    with open(args.steps, 'w', newline='') as f:
        wr = csv.writer(f)
        wr.writerow(['tag', 'date', 'line', 'k', 'y', 'z'])
        for (x, y, ci), k in zip(X, stepk):
            cd = codas[ci]
            wr.writerow([cd['tag'], cd['date'], cd['line'], k, y, int(x[16])])

    # descriptives
    def desc(key):
        agg = defaultdict(lambda: [set(), set(), 0, 0, 0, 0, 0])
        for cd in codas:
            agg[cd[key]][0].add(cd['line'])
        for x, y, ci in X:
            a = agg[codas[ci][key]]
            a[2] += 1
            if x[16] == 1:
                a[3] += 1
                a[1].add(ci)
                a[4] += y
            else:
                a[5] += 1
                a[6] += y
        return agg
    for key in ('date', 'tag'):
        print('== descriptives by %s: codas, steps, cue steps, cue codas, stop rate cue / non-cue ==' % key)
        for kk, a in sorted(desc(key).items()):
            print('  %-11s %4d %5d %4d %4d  %s / %s' % (
                kk, len(a[0]), a[2], a[3], len(a[1]),
                ('%.3f' % (a[4] / a[3])) if a[3] else 'NA',
                ('%.3f' % (a[6] / a[5])) if a[5] else 'NA'))
    tagcue = Counter(codas[ci]['tag'] for x, _, ci in X if x[16] == 1)
    domtag = tagcue.most_common(1)[0] if tagcue else ('none', 0)
    print('dominant tag by cue steps: %s with %d of %d cue steps' % (domtag[0], domtag[1], ncue))

    # main fit
    data = [(x, y) for x, y, _ in X]
    bfull = fit(data, NF)
    bz = bfull[16]
    print('== model ==')
    print('full-model coefficients: ' + ', '.join('%s=%.6f' % (n_, b) for n_, b in zip(NAMES, bfull)))
    print('beta_z = %.8f   OR = %.6f' % (bz, math.exp(bz)))

    alld = sorted(set(dates_rows))
    gain, per = lodo_gain(X, dates_rows, set(alld))
    cue_by_date = Counter(d for (x, _, _), d in zip(X, dates_rows) if x[16] == 1)
    scored = [d for d in alld if cue_by_date[d] >= 20]
    print('held-out gain = %.8f nats/step' % gain)
    for d in alld:
        print('  %s gain %.8f  cue steps %d%s' % (d, per[d], cue_by_date[d],
                                                 '  (scored)' if d in scored else ''))
    spos = sum(1 for d in scored if per[d] > 0)
    print('scored dates with gain > 0: %d of %d' % (spos, len(scored)))

    # jackknife
    jb = []
    for d in alld:
        jb.append(fit([(x, y) for (x, y, _), dr in zip(X, dates_rows) if dr != d], NF,
                      beta0=bfull)[16])
    G_ = len(jb)
    mj = sum(jb) / G_
    se = math.sqrt((G_ - 1) / G_ * sum((b - mj) ** 2 for b in jb))
    or_lo, or_hi = math.exp(bz - 1.96 * se), math.exp(bz + 1.96 * se)
    print('jackknife SE = %.8f   OR 95%% interval [%.6f, %.6f]' % (se, or_lo, or_hi))

    # dominant date
    mx = max(cue_by_date[d] for d in alld)
    dom = [d for d in alld if cue_by_date[d] == mx][0]
    bdom = fit([(x, y) for (x, y, _), dr in zip(X, dates_rows) if dr != dom], NF, beta0=bfull)[16]
    rest = set(alld) - {dom}
    gdom, _ = lodo_gain(X, dates_rows, rest)
    print('dominant date %s (%d cue steps): refit beta_z = %.8f; LODO gain on other dates = %.8f'
          % (dom, mx, bdom, gdom))

    # sensitivity
    print('== sensitivity (not used for verdict) ==')
    keep = [i for i, (_, _, ci) in enumerate(X) if codas[ci]['tag'] != 'sw061b']
    Xs = [X[i] for i in keep]
    ds = [dates_rows[i] for i in keep]
    b_ = fit([(x, y) for x, y, _ in Xs], NF)[16]
    g_, _ = lodo_gain(Xs, ds, set(ds))
    print('  without sw061b: beta_z %.8f gain %.8f cue steps %d' % (
        b_, g_, sum(1 for x, _, _ in Xs if x[16] == 1)))
    for mode in ('two', 'last1s'):
        Xm = design(codas, oidx, mode)
        b_ = fit([(x, y) for x, y, _ in Xm], NF)[16]
        g_, _ = lodo_gain(Xm, dates_rows, set(alld))
        print('  cue=%s: beta_z %.8f gain %.8f cue steps %d' % (
            mode, b_, g_, sum(1 for x, _, _ in Xm if x[16] == 1)))
    drop = set()
    for ci, cd in enumerate(codas):
        if not cd['steps']:
            continue
        w = cd['row']
        c1, tK = w['clicks'][0], w['clicks'][cd['steps'][-1] - 1]
        for r in rows_by_tag[cd['tag']]:
            if r['focal'] == 0 and not r['flag'] and c1 < r['start'] <= tK:
                if any(abs(a - b) <= 5 * MS for a in r['clicks'] for b in w['clicks']):
                    drop.add(ci)
                    break
    Xa = [t for t in X if t[2] not in drop]
    da = [codas[t[2]]['date'] for t in Xa]
    b_ = fit([(x, y) for x, y, _ in Xa], NF)[16]
    g_, _ = lodo_gain(Xa, da, set(da))
    print('  absorption check: dropped %d codas; beta_z %.8f gain %.8f cue steps %d' % (
        len(drop), b_, g_, sum(1 for x, _, _ in Xa if x[16] == 1)))

    # rotations
    R = args.rotations
    p_pred = p_rev = None
    if R > 0:
        clusters = clusters_for(rows_by_tag)
        rng = random.Random(SEED)
        alldraws = []
        for _ in range(R):
            alldraws.append([rng.randrange(1000000) for cl in clusters if cl[3] - cl[2] > 0])
        G['rows_by_tag'] = rows_by_tag
        G['clusters'] = clusters
        G['codas'] = codas
        G['beta_full'] = bfull
        ctx = multiprocessing.get_context('fork')
        with ctx.Pool(args.procs) as pool:
            res = dict(pool.map(rot_worker, list(enumerate(alldraws)), chunksize=1))
        brot = [res[i] for i in range(R)]
        p_pred = (1 + sum(1 for b in brot if b <= bz)) / (1 + R)
        p_rev = (1 + sum(1 for b in brot if b >= bz)) / (1 + R)
        srt = sorted(brot)
        print('== rotation null: R=%d, %d clusters (%d with L>0) ==' % (
            R, len(clusters), len(alldraws[0])))
        print('  rotation beta_z: min %.6f median %.6f max %.6f' % (
            srt[0], srt[len(srt) // 2], srt[-1]))
        print('  p_pred = %.6f   p_rev = %.6f' % (p_pred, p_rev))
    else:
        print('== rotation null: R=0, p_pred and p_rev unknown ==')

    v = verdict(ncue, len(cue_codas), bz, p_pred, p_rev, gain, spos, len(scored), bdom, or_lo)
    print('VERDICT (H_prolong): %s' % v)


if __name__ == '__main__':
    main()
