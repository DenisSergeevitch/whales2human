#!/usr/bin/env python3
"""Independent check of experiments/click-vowel-plan.md (written from the plan alone).

Usage: python3 -I experiments/click_vowel_check.py <D> [--rotations R] [--steps OUT.csv]
                                                   [--workers N]
       python3 -I experiments/click_vowel_check.py --test

AMBIGUITIES IN THE PLAN AND THE CHOICES MADE HERE (most literal reading)
------------------------------------------------------------------------
A1  Stored clicks: ICIs are accumulated from ICI1 up to ICI_{min(nClicks-1, 40)} and stop at
    the first missing (blank) or non-positive value. ICI columns beyond nClicks-1 are ignored
    even when positive (a few malformed S19A rows have them). A row is complete iff
    nClicks <= 40 and all nClicks-1 gaps were accumulated.
A2  Exact times: decimal strings are parsed with Fraction and then rescaled to integer ticks
    (common denominator of all parsed values times 10^6, so that u = j*L/10^6 is also an
    integer). This is exact rational arithmetic, equivalent to Fraction comparisons.
A3  Cross-view duplicate: pairs are (wearer row on tag A, row of any role -- wearer, other or
    blank Focal -- on tag B != A with the same tag date). "Every stored gap" = the stored-gap
    lists of A1; they must have equal length and each pair of gaps must differ by <= 2 ms.
    Both rows of a matching pair are flagged (so rule 1 can flag other-voice / blank rows).
A4  Same-tag shared clicks: count the clicks of the other-voice row (Focal 0.0) that lie within
    1 ms (inclusive) of at least one stored click of any wearer row (Focal 1.0, flagged or not)
    on the same tag; flagged if the count >= 2. Blank-Focal rows are neither side.
A5  History block uses the stored clicks of every flagged row (any rule, any role) on the tag.
A6  "Previous S58B-valid coda used for own": among codasp codas passing coda reasons 1-4 on the
    same tag whose last click lies in [t_1 - 60 s, t_1], the one with the latest last click
    (ties: later start, then later file line). own = (#label changes)/(nClicks-1) of its
    string. If that coda is flagged, every transition of the target is history-blocked.
A7  "Unknown other clicks" is applied literally, only when observed z == 0, to unflagged
    other-voice rows that are not complete; "a stored click at or before t_k - W" = its first
    stored click <= t_k - W.
A8  Tag date: S01 Date parsed as day/month/year with '/' or '-' separators; mode over the
    tag's rows that have an S01 match (rows without a match ignored); ties -> earliest date.
A9  Held-out gain (overall) = mean of ll_full - ll_base over ALL retained transitions (every
    date, scored or not). Per-date gain is shown for every date; "scored" = >= 10 label changes
    among that date's retained transitions. "Gain > 0 on at least half of the scored dates" is
    2*#positive >= #scored (vacuously true if no date is scored).
A10 Jackknife: G = dates with retained transitions; SE^2 = (G-1)/G * sum (b_(-g) - mean)^2,
    b_(-g) = raw beta_z of the full model refitted without date g (same fits as the LODO
    full fits).
A11 Dominant date ties -> earliest date. "Its tag" = the tag on that date with the most cue
    transitions (all tags on the date are listed with their cue counts).
A12 Rotation: tags = every tag in S19A in sorted order (including tags with no cases);
    clusters built from all rows of the tag (any role, flagged or not) sorted by
    (TsTo, file line); reach = last stored click; a row joins if start <= latest reach + 30 s;
    end = max reach; L = end - start; one randrange(1000000) for every cluster with L > 0
    whether or not it holds wearer rows. Each wearer row in the cluster shifts by u, or u - L if
    start + u >= end. The retained set, labels and wearer-only features stay fixed; z, cprev,
    proj, act (and a, for the audit) are recomputed; standardization is recomputed per fit.
    Post hoc correction after review (#565, not in the plan): the recomputed features are
    looked up on the cluster circle (CircleIdx), so a window past the cluster end continues
    at the cluster start. --noncircular gives the first version.
A13 Sensitivities: (i) the 100 ms cue window replaces z only (W = 20 ms elsewhere, retained
    set unchanged); (ii) W = 10 ms reruns the whole selection and features (flags do not
    depend on W), without rotations.
A14 Placebo: retained transitions with k < nClicks only; model base + z + z_next fitted on that
    subset with its own standardization.
A15 Newton: start at 0; a step is halved only if the objective would increase; stop when the
    max |applied step| (standardized coordinates) < 1e-10.
A16 Focal parsed as float ("1.0" wearer, "0.0" other, blank -> no role). codanum is joined on
    the integer value of codaNUM2018. The codasp `focal` column is not used (reported only).
A17 proj: for each other-voice row, take its stored clicks <= t_k - W; if >= 2, c = last such,
    g = c minus the one before; projected coincidence if t_k - W <= c + g <= t_k + W.
A18 The steps CSV lists every candidate transition (status column: retained /
    history blocked / unknown other clicks); features are computed for all of them.
A19 Audit change-rate tables: by (z, a) pooled, and by date x (z, a).
"""
import argparse
import bisect
import collections
import csv
import hashlib
import math
import os
import random
import re
import sys
from fractions import Fraction
from math import gcd

BASE = ['k2', 'logk', 'lgap', 'prev_i', 'sw', 'own', 'own_na', 'cprev', 'proj', 'act']
FULL = BASE + ['z']
LAM = 1.0
SEED = 20261221
CIRCULAR = [True]   # post hoc correction: rotated windows on the cluster circle


# ----------------------------------------------------------------------------- parsing
def parse_frac(s):
    s = (s or '').strip()
    if s == '':
        return None
    return Fraction(s)


def role_of(focal):
    s = (focal or '').strip()
    if s == '':
        return 'blank'
    v = float(s)
    if v == 1.0:
        return 'w'
    if v == 0.0:
        return 'o'
    return 'blank'


def parse_date(s):
    p = re.split(r'[/\-]', s.strip())
    d, m, y = int(p[0]), int(p[1]), int(p[2])
    return (y, m, d)


def fmt_date(t):
    return '%04d-%02d-%02d' % t


def dec_str(fr):
    """Exact decimal string of a Fraction with a 2^a5^b denominator."""
    if fr.denominator == 1:
        return str(fr.numerator)
    for d in range(1, 80):
        v = fr * 10 ** d
        if v.denominator == 1:
            n = v.numerator
            sign = '-' if n < 0 else ''
            n = abs(n)
            s = str(n).rjust(d + 1, '0')
            return sign + s[:-d] + '.' + s[-d:]
    return repr(float(fr))


class Row:
    __slots__ = ('line', 'tag', 'role', 'codanum', 'n', 'fstart', 'fgaps', 'start', 'gaps',
                 'clicks', 'complete', 'last', 'flag1', 'flag2')


def parse_rows(raw):
    rows = []
    for line, r in enumerate(raw, start=2):
        o = Row()
        o.line = line
        o.tag = r['Tag']
        o.role = role_of(r['Focal'])
        cn = (r['codaNUM2018'] or '').strip()
        o.codanum = int(float(cn)) if cn else None
        o.n = int(float(r['nClicks']))
        o.fstart = parse_frac(r['TsTo'])
        gaps = []
        for i in range(1, min(o.n - 1, 40) + 1):
            g = parse_frac(r.get('ICI%d' % i, ''))
            if g is None or g <= 0:
                break
            gaps.append(g)
        o.fgaps = gaps
        o.complete = (o.n <= 40 and len(gaps) == o.n - 1)
        o.flag1 = o.flag2 = False
        rows.append(o)
    D = 1
    for o in rows:
        D = D * o.fstart.denominator // gcd(D, o.fstart.denominator)
        for g in o.fgaps:
            D = D * g.denominator // gcd(D, g.denominator)
    S = D * 10 ** 6
    for o in rows:
        st = o.fstart * S
        assert st.denominator == 1
        o.start = st.numerator
        o.gaps = []
        c = [o.start]
        for g in o.fgaps:
            gi = g * S
            assert gi.denominator == 1
            o.gaps.append(gi.numerator)
            c.append(c[-1] + gi.numerator)
        o.clicks = c
        o.last = c[-1]
    return rows, S


def ticks(fr, S):
    v = Fraction(fr) * S
    assert v.denominator == 1
    return v.numerator


# ----------------------------------------------------------------------------- indexes
class OtherIdx:
    """Unflagged other-voice rows on one tag."""

    def __init__(self, rows):
        self.rows = sorted(rows, key=lambda o: (o.clicks[0], o.line))
        self.firsts = [o.clicks[0] for o in self.rows]
        self.allc = sorted(c for o in self.rows for c in o.clicks)
        self.maxdur = max([o.last - o.clicks[0] for o in self.rows] or [0])
        self.maxgap = max([g for o in self.rows for g in o.gaps] or [0])
        self.unknown = [o for o in self.rows if not o.complete]

    def any_in(self, lo, lo_incl, hi, hi_incl):
        a = self.allc
        i = bisect.bisect_left(a, lo) if lo_incl else bisect.bisect_right(a, lo)
        if i >= len(a):
            return False
        return a[i] <= hi if hi_incl else a[i] < hi


def features_at(idx, tkm1, tk, W, S):
    """z, cprev, proj, act, a for one transition (fast path)."""
    z = 1 if idx.any_in(tkm1 + W, False, tk - W, True) else 0
    cprev = 1 if idx.any_in(tkm1 - W, True, min(tkm1 + W, tk - W), True) else 0
    a = 1 if idx.any_in(tk - W, True, tk + W, True) else 0
    cut = tk - W
    lo10 = tk - 10 * S
    lower = tk - max(10 * S, W + idx.maxgap) - idx.maxdur - 1
    i0 = bisect.bisect_left(idx.firsts, lower)
    i1 = bisect.bisect_right(idx.firsts, cut)
    nact = 0
    proj = 0
    for i in range(i0, i1):
        cl = idx.rows[i].clicks
        m = bisect.bisect_right(cl, cut)
        if m >= 1 and cl[m - 1] > lo10:
            nact += 1
        if not proj and m >= 2:
            c = cl[m - 1]
            p = c + (c - cl[m - 2])
            if tk - W <= p <= tk + W:
                proj = 1
    return z, cprev, proj, math.log(1 + nact), a


class CircleIdx:
    """Unflagged other-voice rows of one activity cluster [start, end] on its circle.

    Post hoc correction after review of #565 (not in the plan): a rotated wearer row may
    start before the cluster end but have later clicks past it. Such times continue at the
    cluster start. Clicks are stored relative to the cluster start, c - start in [0, L],
    repeated at +m*L for m = 0..M. A query interval is moved by a whole number of periods so
    that its lower edge lies in [0, L) and answered on that list. act counts distinct rows.
    """

    def __init__(self, rows, start, L, S):
        self.a, self.L = start, L
        self.rows = rows
        self.M = (12 * S) // L + 3
        ent = []
        for ri, o in enumerate(rows):
            for c in o.clicks:
                for m in range(self.M + 1):
                    ent.append((c - start + m * L, ri, m))
        ent.sort()
        self.pos = [e[0] for e in ent]
        self.ent = ent
        self.maxgap = max([g for o in rows for g in o.gaps] or [0])

    def hits(self, lo, lo_incl, hi, hi_incl):
        """Entries in the window; yields (row index, whole periods to add to its clicks)."""
        n = (lo - self.a) // self.L
        lo_r, hi_r = lo - self.a - n * self.L, hi - self.a - n * self.L
        assert hi_r <= self.M * self.L
        i = bisect.bisect_left(self.pos, lo_r) if lo_incl else bisect.bisect_right(self.pos, lo_r)
        j = bisect.bisect_right(self.pos, hi_r) if hi_incl else bisect.bisect_left(self.pos, hi_r)
        for e in self.ent[i:j]:
            yield e[1], e[2] + n

    def any_in(self, lo, lo_incl, hi, hi_incl):
        return next(self.hits(lo, lo_incl, hi, hi_incl), None) is not None


def features_circ(ci, tkm1, tk, W, S):
    """z, cprev, proj, act, a for a rotated transition, queried on the cluster circle."""
    z = 1 if ci.any_in(tkm1 + W, False, tk - W, True) else 0
    cprev = 1 if ci.any_in(tkm1 - W, True, min(tkm1 + W, tk - W), True) else 0
    a = 1 if ci.any_in(tk - W, True, tk + W, True) else 0
    cut = tk - W
    nact = len({ri for ri, _ in ci.hits(tk - 10 * S, False, cut, True)})
    proj = 0
    for ri, m in set(ci.hits(tk - W - ci.maxgap, True, cut, True)):
        past = [c + m * ci.L for c in ci.rows[ri].clicks if c + m * ci.L <= cut]
        if len(past) >= 2 and tk - W <= past[-1] + (past[-1] - past[-2]) <= tk + W:
            proj = 1
            break
    return z, cprev, proj, math.log(1 + nact), a


def features_brute(rows, tkm1, tk, W, S):
    clicks = [c for o in rows for c in o.clicks]
    z = int(any(tkm1 + W < c <= tk - W for c in clicks))
    cprev = int(any(tkm1 - W <= c <= min(tkm1 + W, tk - W) for c in clicks))
    a = int(any(tk - W <= c <= tk + W for c in clicks))
    nact = sum(1 for o in rows if any(tk - 10 * S < c <= tk - W for c in o.clicks))
    proj = 0
    for o in rows:
        past = [c for c in o.clicks if c <= tk - W]
        if len(past) >= 2 and tk - W <= past[-1] + (past[-1] - past[-2]) <= tk + W:
            proj = 1
    return z, cprev, proj, math.log(1 + nact), a


def in_window(sorted_list, lo_excl, hi_incl):
    i = bisect.bisect_right(sorted_list, lo_excl)
    return i < len(sorted_list) and sorted_list[i] <= hi_incl


# ----------------------------------------------------------------------------- selection
CODA_REASONS = ['no S19A match', 'not wearer', 'unknown end', 'string length', 'flagged target',
                'candidate']
TR_REASONS = ['history blocked', 'unknown other clicks', 'retained']


def changes_of(s):
    return sum(1 for i in range(1, len(s)) if s[i] != s[i - 1])


def prepare(raw_rows, sp_rows, tag_date, W_sec=Fraction(1, 50)):
    rows, S = parse_rows(raw_rows)
    W = ticks(W_sec, S)
    ms2, ms1 = ticks(Fraction(2, 1000), S), ticks(Fraction(1, 1000), S)
    H60, J30, A10, U3, C100 = 60 * S, 30 * S, 10 * S, 3 * S, ticks(Fraction(1, 10), S)
    tags = sorted(set(o.tag for o in rows))
    bytag = collections.defaultdict(list)
    for o in rows:
        bytag[o.tag].append(o)

    # ---- flag 1: cross-view duplicates
    pairs1 = 0
    by_date_n = collections.defaultdict(list)
    for o in rows:
        by_date_n[(tag_date[o.tag], o.n, len(o.gaps))].append(o)
    for key, grp in by_date_n.items():
        for a in grp:
            if a.role != 'w':
                continue
            for b in grp:
                if b is a or b.tag == a.tag:
                    continue
                if all(abs(x - y) <= ms2 for x, y in zip(a.gaps, b.gaps)):
                    if b.role == 'w' and b.line < a.line:
                        continue  # wearer-wearer pair counted once
                    a.flag1 = True
                    b.flag1 = True
                    pairs1 += 1
    # ---- flag 2: same-tag shared clicks
    for t in tags:
        wc = sorted(c for o in bytag[t] if o.role == 'w' for c in o.clicks)
        for o in bytag[t]:
            if o.role != 'o':
                continue
            cnt = 0
            for c in o.clicks:
                i = bisect.bisect_left(wc, c - ms1)
                if i < len(wc) and wc[i] <= c + ms1:
                    cnt += 1
            if cnt >= 2:
                o.flag2 = True

    other_idx = {t: OtherIdx([o for o in bytag[t] if o.role == 'o' and not (o.flag1 or o.flag2)])
                 for t in tags}
    f1clicks = {t: sorted(c for o in bytag[t] if o.flag1 for c in o.clicks) for t in tags}
    f2clicks = {t: sorted(c for o in bytag[t] if o.flag2 for c in o.clicks) for t in tags}

    # ---- codas
    by_cn = collections.defaultdict(list)
    for o in rows:
        if o.codanum is not None:
            by_cn[o.codanum].append(o)
    coda_reason = collections.Counter()
    valid = collections.defaultdict(list)  # tag -> list of (row, string) passing 1-4
    cands = []
    sp_focal = collections.Counter()
    ft_trans = 0
    for spr in sp_rows:
        sp_focal[spr.get('focal', '')] += 1
        cn = int(float(spr['codanum']))
        s = spr['autovpkcodastr'].strip()
        m = by_cn.get(cn, [])
        if len(m) != 1:
            coda_reason['no S19A match'] += 1
            continue
        o = m[0]
        if o.role != 'w':
            coda_reason['not wearer'] += 1
            continue
        if not o.complete:
            coda_reason['unknown end'] += 1
            continue
        if len(s) != o.n or any(ch not in 'ai' for ch in s):
            coda_reason['string length'] += 1
            continue
        valid[o.tag].append((o, s))
        if o.flag1 or o.flag2:
            coda_reason['flagged target'] += 1
            ft_trans += o.n - 1
            continue
        coda_reason['candidate'] += 1
        cands.append((o, s))
    for t in valid:
        valid[t].sort(key=lambda v: (v[0].last, v[0].start, v[0].line))

    # ---- transitions
    trs = []
    tr_reason = collections.Counter()
    block_causes = collections.Counter()
    block_exclusive = collections.Counter()
    for o, s in cands:
        t = o.tag
        idx = other_idx[t]
        t1 = o.clicks[0]
        prev = None
        for (po, ps) in reversed(valid[t]):
            if t1 - H60 <= po.last <= t1 and po is not o:
                prev = (po, ps)
                break
        if prev is None:
            own, own_na, prevflag = 0.0, 1, False
        else:
            own = changes_of(prev[1]) / (prev[0].n - 1)
            own_na, prevflag = 0, (prev[0].flag1 or prev[0].flag2)
        for k in range(2, o.n + 1):
            tk, tkm1 = o.clicks[k - 1], o.clicks[k - 2]
            tk1 = o.clicks[k] if k < o.n else None
            y = 1 if s[k - 1] != s[k - 2] else 0
            z, cprev, proj, act, a = features_at(idx, tkm1, tk, W, S)
            causes = set()
            if in_window(f1clicks[t], tk - H60, tk):
                causes.add('rule1 history')
            if in_window(f2clicks[t], tk - H60, tk):
                causes.add('rule2 history')
            if prevflag:
                causes.add('flagged prev coda')
            if causes:
                status = 'history blocked'
                for c in causes:
                    block_causes[c] += 1
                block_exclusive[' + '.join(sorted(causes))] += 1
            elif z == 0 and any(u.clicks[0] <= tk - W and u.last >= tkm1 + W - U3
                                for u in idx.unknown):
                status = 'unknown other clicks'
            else:
                status = 'retained'
            tr_reason[status] += 1
            z_next = None
            if tk1 is not None:
                z_next = 1 if idx.any_in(tk + W, False, tk1 - W, True) else 0
            z100 = 1 if idx.any_in(tkm1 + W, False, tk - C100, True) else 0
            trs.append(dict(
                tag=t, codanum=o.codanum, row=o, k=k, n=o.n, tk=tk, tkm1=tkm1, y=y,
                k2=1 if k == 2 else 0, logk=math.log(k),
                lgap=math.log(float(Fraction(tk - tkm1, S))),
                prev_i=1 if s[k - 2] == 'i' else 0,
                sw=math.log(1 + changes_of(s[:k - 1])),
                own=own, own_na=own_na, cprev=cprev, proj=proj, act=act, z=z, a=a,
                z_next=z_next, z100=z100, date=tag_date[t], status=status))

    # ---- rotation clusters
    clusters = {}
    for t in tags:
        rs = sorted(bytag[t], key=lambda o: (o.start, o.line))
        cl = []
        for o in rs:
            if cl and o.start <= cl[-1]['end'] + J30:
                cl[-1]['end'] = max(cl[-1]['end'], o.last)
                cl[-1]['rows'].append(o)
            else:
                cl.append(dict(start=o.start, end=o.last, rows=[o]))
        clusters[t] = cl
    row_cluster = {}
    for t in tags:
        for ci, c in enumerate(clusters[t]):
            for o in c['rows']:
                row_cluster[id(o)] = (t, ci)

    return dict(rows=rows, S=S, W=W, tags=tags, bytag=bytag, other_idx=other_idx,
                coda_reason=coda_reason, tr_reason=tr_reason, trs=trs, pairs1=pairs1,
                block_causes=block_causes, block_exclusive=block_exclusive,
                clusters=clusters, row_cluster=row_cluster, n_sp=len(sp_rows),
                sp_focal=sp_focal, ft_trans=ft_trans, tag_date=tag_date, cands=cands)


# ----------------------------------------------------------------------------- model
def cholesky_solve(A, b):
    n = len(A)
    L = [[0.0] * n for _ in range(n)]
    for i in range(n):
        for j in range(i + 1):
            s = A[i][j] - sum(L[i][k] * L[j][k] for k in range(j))
            if i == j:
                if s <= 0:
                    raise ValueError('matrix not positive definite')
                L[i][i] = math.sqrt(s)
            else:
                L[i][j] = s / L[j][j]
    yv = [0.0] * n
    for i in range(n):
        yv[i] = (b[i] - sum(L[i][k] * yv[k] for k in range(i))) / L[i][i]
    x = [0.0] * n
    for i in reversed(range(n)):
        x[i] = (yv[i] - sum(L[k][i] * x[k] for k in range(i + 1, n))) / L[i][i]
    return x


def log1pexp(e):
    return e + math.log1p(math.exp(-e)) if e > 0 else math.log1p(math.exp(e))


def standardize(X):
    N = len(X)
    p = len(X[0]) if N else 0
    means, sds = [], []
    for j in range(p):
        col = [r[j] for r in X]
        m = math.fsum(col) / N
        v = math.fsum((x - m) ** 2 for x in col) / N
        means.append(m)
        sds.append(math.sqrt(v))
    return means, sds


def apply_std(X, means, sds):
    out = []
    for r in X:
        out.append([1.0] + [((x - m) / s if s > 0 else 0.0) for x, m, s in zip(r, means, sds)])
    return out


def objective(Z, y, th, lam):
    f = 0.0
    for zi, yi in zip(Z, y):
        e = sum(a * b for a, b in zip(th, zi))
        f += log1pexp(e) - yi * e
    return f + 0.5 * lam * sum(t * t for t in th[1:])


def newton(Z, y, lam=LAM, tol=1e-10, maxit=200):
    P = len(Z[0])
    th = [0.0] * P
    tri = [(i, j) for i in range(P) for j in range(i, P)]
    fcur = objective(Z, y, th, lam)
    for it in range(maxit):
        g = [0.0] * P
        H = [[0.0] * P for _ in range(P)]
        hflat = [0.0] * len(tri)
        for zi, yi in zip(Z, y):
            e = 0.0
            for a, b in zip(th, zi):
                e += a * b
            if e >= 0:
                q = math.exp(-e)
                pr = 1.0 / (1.0 + q)
            else:
                q = math.exp(e)
                pr = q / (1.0 + q)
            r = pr - yi
            w = pr * (1.0 - pr)
            for j in range(P):
                g[j] += r * zi[j]
            for t, (i, j) in enumerate(tri):
                hflat[t] += w * zi[i] * zi[j]
        for t, (i, j) in enumerate(tri):
            H[i][j] = H[j][i] = hflat[t]
        for j in range(1, P):
            g[j] += lam * th[j]
            H[j][j] += lam
        step = cholesky_solve(H, g)
        sc = 1.0
        while True:
            new = [a - sc * b for a, b in zip(th, step)]
            fnew = objective(Z, y, new, lam)
            if fnew <= fcur + 1e-12 * max(1.0, abs(fcur)) or sc < 1e-8:
                break
            sc *= 0.5
        th, fcur = new, fnew
        if max(abs(sc * b) for b in step) < tol:
            return th, it + 1
    raise RuntimeError('Newton did not converge')


class Fit:
    def __init__(self, X, y, names):
        self.names = names
        self.means, self.sds = standardize(X)
        Z = apply_std(X, self.means, self.sds)
        self.th, self.iters = newton(Z, y)

    def beta_raw(self, name):
        j = self.names.index(name)
        sd = self.sds[j]
        return self.th[j + 1] / sd if sd > 0 else float('nan')

    def ll(self, X, y):
        Z = apply_std(X, self.means, self.sds)
        out = []
        for zi, yi in zip(Z, y):
            e = sum(a * b for a, b in zip(self.th, zi))
            out.append(-log1pexp(-e) if yi else -log1pexp(e))
        return out


def mat(trs, names):
    return [[float(t[n]) for n in names] for t in trs], [t['y'] for t in trs]


def fit_beta(trs, names, which='z'):
    X, y = mat(trs, names)
    return Fit(X, y, names).beta_raw(which)


def Phi(x):
    return 0.5 * (1 + math.erf(x / math.sqrt(2)))


def verdict(n_ret, n_cue, n_cue_ch, beta, p_up, p_lo, gain, n_pos, n_scored, b_dom, b_guard,
            or_hi):
    if n_ret < 500 or n_cue < 100 or n_cue_ch < 20:
        return 'evidence gap'
    if (beta > 0 and p_up is not None and p_up <= 0.05 and gain > 0 and 2 * n_pos >= n_scored
            and b_dom > 0 and b_guard > 0):
        return 'supported'
    if (beta <= 0 and or_hi < 1.5) or (beta < 0 and p_lo is not None and p_lo <= 0.05):
        return 'refuted'
    return 'inconclusive'


# ----------------------------------------------------------------------------- rotations
_CTX = {}


def draw_rotations(data, R):
    rng = random.Random(SEED)
    draws = []
    for _ in range(R):
        d = {}
        for t in data['tags']:
            for ci, c in enumerate(data['clusters'][t]):
                L = c['end'] - c['start']
                if L > 0:
                    j = rng.randrange(1000000)
                    assert (j * L) % 10 ** 6 == 0
                    d[(t, ci)] = j * L // 10 ** 6
        draws.append(d)
    return draws


def circle_idx(data):
    """{(tag, cluster index): CircleIdx} for clusters with L > 0 (post hoc correction)."""
    out = {}
    for t in data['tags']:
        keep = {id(o) for o in data['other_idx'][t].rows}
        for ci, c in enumerate(data['clusters'][t]):
            L = c['end'] - c['start']
            if L > 0:
                out[(t, ci)] = CircleIdx([o for o in c['rows'] if id(o) in keep],
                                         c['start'], L, data['S'])
    return out


def rotated_trs(data, ret, d, circ=None):
    """circ=None: first published version (shifted times on the tag's flat index)."""
    out = []
    S, W = data['S'], data['W']
    for t in ret:
        o = t['row']
        key = data['row_cluster'][id(o)]
        c = data['clusters'][key[0]][key[1]]
        u = d.get(key, 0)
        sh = u - (c['end'] - c['start']) if o.start + u >= c['end'] else u
        if circ is not None and key in circ:
            z, cprev, proj, act, a = features_circ(circ[key], t['tkm1'] + sh, t['tk'] + sh, W, S)
        else:
            z, cprev, proj, act, a = features_at(data['other_idx'][t['tag']], t['tkm1'] + sh,
                                                 t['tk'] + sh, W, S)
        nt = dict(t)
        nt.update(z=z, cprev=cprev, proj=proj, act=act, a=a)
        out.append(nt)
    return out


def _rot_worker(d):
    data, ret = _CTX['data'], _CTX['ret']
    rt = rotated_trs(data, ret, d, _CTX['circ'])
    bz = fit_beta(rt, FULL, 'z')
    ba = fit_beta(rt, FULL + ['a'], 'a')
    # post hoc (review of #565): this rotation refitted without each date, for the paired
    # leave-date-out jackknife of beta_z minus the rotation mean
    lo = {d: fit_beta([t for t in rt if t['date'] != d], FULL, 'z')
          for d in _CTX['lodo_dates']}
    return bz, ba, lo


def run_rotations(data, ret, R, workers, circular=True, centred=False):
    draws = draw_rotations(data, R)
    _CTX['data'], _CTX['ret'] = data, ret
    _CTX['lodo_dates'] = sorted(set(t['date'] for t in ret)) if centred else []
    _CTX['circ'] = circle_idx(data) if circular else None
    if R == 0:
        return []
    if workers > 1:
        import multiprocessing as mp
        with mp.get_context('fork').Pool(workers) as pool:
            return pool.map(_rot_worker, draws, chunksize=1)
    return [_rot_worker(d) for d in draws]


# ----------------------------------------------------------------------------- analysis
def lodo(ret, dates):
    """LODO fits: returns per-date gains, overall gain, jackknife betas."""
    tot = []
    per = {}
    jk = {}
    for d in dates:
        tr = [t for t in ret if t['date'] != d]
        te = [t for t in ret if t['date'] == d]
        Xf, y = mat(tr, FULL)
        Xb, _ = mat(tr, BASE)
        ff, fb = Fit(Xf, y, FULL), Fit(Xb, y, BASE)
        jk[d] = ff.beta_raw('z')
        Xtf, yt = mat(te, FULL)
        Xtb, _ = mat(te, BASE)
        diff = [a - b for a, b in zip(ff.ll(Xtf, yt), fb.ll(Xtb, yt))]
        per[d] = math.fsum(diff) / len(diff)
        tot.extend(diff)
    return per, math.fsum(tot) / len(tot), jk


def core_stats(ret, R=None, workers=1, data=None, centred=False):
    """Fit, gain, jackknife, dominant date, guard, rotations, verdict. Returns dict."""
    out = {}
    X, y = mat(ret, FULL)
    f = Fit(X, y, FULL)
    bz = f.beta_raw('z')
    out['fit'] = f
    out['beta'] = bz
    dates = sorted(set(t['date'] for t in ret))
    out['dates'] = dates
    per, gain, jk = lodo(ret, dates)
    out['per_gain'], out['gain'], out['jk'] = per, gain, jk
    G = len(dates)
    mb = math.fsum(jk.values()) / G
    se = math.sqrt((G - 1) / G * math.fsum((b - mb) ** 2 for b in jk.values()))
    out['se'] = se
    out['or_ci'] = (math.exp(bz - 1.96 * se), math.exp(bz + 1.96 * se))
    out['power'] = Phi(math.log(1.5) / se - 1.96) if se > 0 else float('nan')
    chg = collections.Counter(t['date'] for t in ret if t['y'])
    out['scored'] = [d for d in dates if chg[d] >= 10]
    out['n_pos'] = sum(1 for d in out['scored'] if per[d] > 0)
    cue = collections.Counter(t['date'] for t in ret if t['z'])
    ncue = sum(cue.values())
    dom = sorted(dates, key=lambda d: (-cue[d], d))[0]
    out['dom'] = dom
    out['dom_share'] = cue[dom] / ncue if ncue else float('nan')
    out['dom_tags'] = collections.Counter(t['tag'] for t in ret if t['z'] and t['date'] == dom)
    out['b_dom'] = fit_beta([t for t in ret if t['date'] != dom], FULL)
    guard = [t for t in ret if not t['a']]
    out['n_guard'] = len(guard)
    out['b_guard'] = fit_beta(guard, FULL)
    out['n_ret'] = len(ret)
    out['n_cue'] = ncue
    out['n_cue_ch'] = sum(1 for t in ret if t['z'] and t['y'])
    if R is not None:
        Xa, _ = mat(ret, FULL + ['a'])
        fa = Fit(Xa, y, FULL + ['a'])
        out['beta_a'] = fa.beta_raw('a')
        out['beta_z_audit'] = fa.beta_raw('z')
        rot = run_rotations(data, ret, R, workers, CIRCULAR[0], centred)
        out['rot'] = rot
        if R > 0:
            out['p_up'] = (1 + sum(1 for b, _, _ in rot if b >= bz)) / (1 + R)
            out['p_lo'] = (1 + sum(1 for b, _, _ in rot if b <= bz)) / (1 + R)
            out['p_a_up'] = (1 + sum(1 for _, b, _ in rot if b >= out['beta_a'])) / (1 + R)
            if centred:
                # centred effect c = beta_z - mean(rotated beta_z); jackknife over dates of
                # c_(-g) = b_(-g) - mean over rotations of the rotation refitted without g
                mrot = math.fsum(b for b, _, _ in rot) / R
                cg = {g: jk[g] - math.fsum(lo[g] for _, _, lo in rot) / R for g in dates}
                mc = math.fsum(cg.values()) / G
                out['centred'] = bz - mrot
                out['centred_se'] = math.sqrt((G - 1) / G * math.fsum((v - mc) ** 2
                                                                    for v in cg.values()))
                out['centred_g'] = cg
        else:
            out['p_up'] = out['p_lo'] = out['p_a_up'] = None
        out['verdict'] = verdict(out['n_ret'], ncue, out['n_cue_ch'], bz, out['p_up'],
                                 out['p_lo'], gain, out['n_pos'], len(out['scored']),
                                 out['b_dom'], out['b_guard'], out['or_ci'][1])
    return out


def fmtp(p):
    return 'unknown' if p is None else '%.6f' % p


def report(data, R, workers, steps_path):
    P = print
    trs = data['trs']
    ret = [t for t in trs if t['status'] == 'retained']
    P('== Rows ==')
    rows = data['rows']
    P('S19A rows: %d  (wearer %d, other %d, blank Focal %d)' % (
        len(rows), sum(o.role == 'w' for o in rows), sum(o.role == 'o' for o in rows),
        sum(o.role == 'blank' for o in rows)))
    P('incomplete (unknown end) rows: wearer %d, other %d, blank %d' % tuple(
        sum(1 for o in rows if o.role == r and not o.complete) for r in ('w', 'o', 'blank')))
    P('tag dates:')
    for t in data['tags']:
        P('  %s %s' % (t, fmt_date(data['tag_date'][t])))
    P()
    P('== Flags ==')
    for rule, attr in (('rule 1 cross-view duplicate', 'flag1'), ('rule 2 same-tag shared clicks',
                                                                  'flag2')):
        c = collections.Counter(o.role for o in rows if getattr(o, attr))
        P('%s: %d rows flagged (wearer %d, other %d, blank %d)' % (
            rule, sum(c.values()), c['w'], c['o'], c['blank']))
    P('rule 1 matching pairs: %d' % data['pairs1'])
    P('rows flagged by both rules: %d; by either: %d' % (
        sum(1 for o in rows if o.flag1 and o.flag2), sum(1 for o in rows if o.flag1 or o.flag2)))
    P('flagged rows by tag: ' + ', '.join('%s=%d' % (t, n) for t, n in sorted(collections.Counter(
        o.tag for o in rows if o.flag1 or o.flag2).items())))
    P()
    P('== Codas (codasp.csv rows: %d; focal column values %s) ==' % (
        data['n_sp'], dict(data['sp_focal'])))
    cr = data['coda_reason']
    for r in CODA_REASONS:
        P('  %-16s %d' % (r, cr[r]))
    P('  total            %d  (reconciles: %s)' % (sum(cr.values()),
                                                   sum(cr.values()) == data['n_sp']))
    ft = [o for o, s in data['cands']]
    P('  flagged target codas: rule 1 %d, rule 2 %d (rule 2 marks only other-voice rows)' % (
        cr['flagged target'], 0))
    ncand_tr = sum(o.n - 1 for o in ft)
    P()
    P('== Transitions (candidate: %d) ==' % ncand_tr)
    tr = data['tr_reason']
    for r in TR_REASONS:
        P('  %-22s %d' % (r, tr[r]))
    P('  total                  %d  (reconciles: %s)' % (sum(tr.values()),
                                                         sum(tr.values()) == ncand_tr))
    P('  history-blocked transitions per cause (non-exclusive):')
    for c in ('rule1 history', 'rule2 history', 'flagged prev coda'):
        P('    %-20s %d' % (c, data['block_causes'][c]))
    P('  history-blocked by exact cause combination:')
    for c, n in sorted(data['block_exclusive'].items()):
        P('    %-50s %d' % (c, n))
    P('  coda-level removals by flags: flagged target codas %d (their would-be transitions %d)'
      % (cr['flagged target'], data['ft_trans']))
    nret = len(ret)
    P('retained %d; label changes %d (%.4f); cue transitions %d; changes among cue %d' % (
        nret, sum(t['y'] for t in ret), sum(t['y'] for t in ret) / nret,
        sum(t['z'] for t in ret), sum(1 for t in ret if t['z'] and t['y'])))
    P()

    cs = core_stats(ret, R=R, workers=workers, data=data, centred=True)
    P('== Main model (full = base + z, lambda=1) ==')
    f = cs['fit']
    for nm in FULL:
        P('  %-7s beta_std %+.10f  beta_raw %+.10f  mean %.6f sd %.6f' % (
            nm, f.th[FULL.index(nm) + 1], f.beta_raw(nm), f.means[FULL.index(nm)],
            f.sds[FULL.index(nm)]))
    P('  intercept %+.10f ; Newton iterations %d' % (f.th[0], f.iters))
    P('beta_z (raw) = %.10f' % cs['beta'])
    P('OR = %.10f' % math.exp(cs['beta']))
    P('held-out gain (LODO, nats/transition) = %.10f' % cs['gain'])
    P()
    P('== Per date ==')
    P('  %-10s %-16s %6s %6s %5s %7s %6s %14s %14s' % (
        'date', 'tags', 'n', 'chg', 'cue', 'cuechg', 'scored', 'gain', 'beta_z(-date)'))
    for d in cs['dates']:
        sub = [t for t in ret if t['date'] == d]
        tg = ','.join(sorted(set(t['tag'] for t in sub)))
        P('  %-10s %-16s %6d %6d %5d %7d %6s %+14.10f %+14.10f' % (
            fmt_date(d), tg, len(sub), sum(t['y'] for t in sub), sum(t['z'] for t in sub),
            sum(1 for t in sub if t['z'] and t['y']), 'yes' if d in cs['scored'] else 'no',
            cs['per_gain'][d], cs['jk'][d]))
    P('scored dates %d; with gain > 0: %d' % (len(cs['scored']), cs['n_pos']))
    P()
    P('== Uncertainty ==')
    P('jackknife SE(beta_z) = %.10f' % cs['se'])
    P('OR 95%% CI = [%.6f, %.6f]' % cs['or_ci'])
    P('power at OR 1.5 = %.6f' % cs['power'])
    P('dominant date %s: share of cue transitions %.6f; tags %s' % (
        fmt_date(cs['dom']), cs['dom_share'], dict(cs['dom_tags'].most_common())))
    P('dominant tag (on that date) %s' % cs['dom_tags'].most_common(1)[0][0])
    tagcue = collections.Counter(t['tag'] for t in ret if t['z'])
    tt, tn = tagcue.most_common(1)[0]
    P('dominant tag overall %s: share of cue transitions %.6f' % (tt, tn / cs['n_cue']))
    P('dominant-date-removed refit beta_z = %.10f' % cs['b_dom'])
    P('contamination-guard refit (n=%d) beta_z = %.10f' % (cs['n_guard'], cs['b_guard']))
    P()
    P('== Rotation null (R=%d, seed %d) ==' % (R, SEED))
    P('p_upper = %s ; p_lower = %s' % (fmtp(cs['p_up']), fmtp(cs['p_lo'])))
    if cs['rot']:
        bs = sorted(b for b, _, _ in cs['rot'])
        P('rotation beta_z: min %.6f median %.6f max %.6f' % (bs[0], bs[len(bs) // 2], bs[-1]))
        c, sc = cs['centred'], cs['centred_se']
        P('post hoc: beta_z - rotation mean %.10f (OR %.6f); paired leave-date-out jackknife'
          ' SE %.6f; OR 95%% %.6f-%.6f' % (c, math.exp(c), sc, math.exp(c - 1.96 * sc),
                                           math.exp(c + 1.96 * sc)))
    P()
    P('== VERDICT (H_react): %s ==' % cs['verdict'].upper())
    P()
    P('== Contamination audit ==')
    cells = collections.defaultdict(lambda: [0, 0])
    for t in ret:
        cells[(t['z'], t['a'])][0] += 1
        cells[(t['z'], t['a'])][1] += t['y']
    for za in sorted(cells):
        n, c = cells[za]
        P('  z=%d a=%d: n=%5d changes=%4d rate=%.4f' % (za[0], za[1], n, c, c / n))
    P('  by date (z,a): n/changes')
    for d in cs['dates']:
        cc = collections.defaultdict(lambda: [0, 0])
        for t in ret:
            if t['date'] == d:
                cc[(t['z'], t['a'])][0] += 1
                cc[(t['z'], t['a'])][1] += t['y']
        P('    %s ' % fmt_date(d) + '  '.join('(%d,%d):%d/%d' % (k[0], k[1], v[0], v[1])
                                             for k, v in sorted(cc.items())))
    P('base+z+a: beta_a = %.10f OR_a = %.10f (beta_z in this model %.10f, OR %.6f)' % (
        cs['beta_a'], math.exp(cs['beta_a']), cs['beta_z_audit'], math.exp(cs['beta_z_audit'])))
    P('OR_a rotation p_upper = %s' % fmtp(cs['p_a_up']))
    P()
    P('== Future-gap placebo ==')
    pl = [t for t in ret if t['k'] < t['n']]
    Xp, yp = mat(pl, FULL + ['z_next'])
    fp = Fit(Xp, yp, FULL + ['z_next'])
    P('n=%d; z_next=1: %d; beta_z_next=%.10f OR_z_next=%.10f ; beta_z=%.10f OR_z=%.10f' % (
        len(pl), sum(t['z_next'] for t in pl), fp.beta_raw('z_next'),
        math.exp(fp.beta_raw('z_next')), fp.beta_raw('z'), math.exp(fp.beta_raw('z'))))
    P()
    P('== Sensitivity ==')
    s100 = [dict(t, z=t['z100']) for t in ret]
    b100 = fit_beta(s100, FULL)
    P('cue window ending 100 ms before t_k: cue n=%d, beta_z=%.10f OR=%.10f' % (
        sum(t['z'] for t in s100), b100, math.exp(b100)))
    P('per-tag change rates:')
    for tg in data['tags']:
        sub = [t for t in ret if t['tag'] == tg]
        if not sub:
            continue
        c1 = [t['y'] for t in sub if t['z']]
        c0 = [t['y'] for t in sub if not t['z']]
        P('  %s n=%5d changes=%4d rate=%.4f | z=1 n=%4d rate=%s | z=0 n=%5d rate=%s' % (
            tg, len(sub), sum(t['y'] for t in sub), sum(t['y'] for t in sub) / len(sub),
            len(c1), '%.4f' % (sum(c1) / len(c1)) if c1 else 'NA', len(c0),
            '%.4f' % (sum(c0) / len(c0)) if c0 else 'NA'))
    if steps_path:
        write_steps(data, steps_path)
        P()
        P('steps CSV written: %s (%d rows)' % (steps_path, len(trs)))
    return cs


def report_w10(data10):
    ret = [t for t in data10['trs'] if t['status'] == 'retained']
    tr = data10['tr_reason']
    cs = core_stats(ret)
    print('W = 10 ms: transitions %s; retained %d, cue %d, cue changes %d; beta_z=%.10f '
          'OR=%.10f gain=%.10f; jackknife OR CI [%.6f, %.6f]; guard beta_z=%.10f' % (
              dict(tr), len(ret), cs['n_cue'], cs['n_cue_ch'], cs['beta'],
              math.exp(cs['beta']), cs['gain'], cs['or_ci'][0], cs['or_ci'][1],
              cs['b_guard']))


def write_steps(data, path):
    S = data['S']
    cols = ['tag', 'codanum', 'k', 't_k', 'y', 'z', 'k2', 'logk', 'lgap', 'prev_i', 'sw', 'own',
            'own_na', 'cprev', 'proj', 'act', 'a', 'z_next', 'z100', 'date', 'status']
    with open(path, 'w', newline='') as fh:
        w = csv.writer(fh)
        w.writerow(cols)
        for t in data['trs']:
            w.writerow([t['tag'], t['codanum'], t['k'], dec_str(Fraction(t['tk'], S)), t['y'],
                        t['z'], t['k2'], repr(t['logk']), repr(t['lgap']), t['prev_i'],
                        repr(t['sw']), repr(t['own']), t['own_na'], t['cprev'], t['proj'],
                        repr(t['act']), t['a'], '' if t['z_next'] is None else t['z_next'],
                        t['z100'], fmt_date(t['date']), t['status']])


# ----------------------------------------------------------------------------- inputs
FILES = {'S19A': 'S19A/dswp-2014-2016-retagged-maor-2025.csv', 'SP': 'S58B/codasp.csv',
         'S01': 'S01/DominicaCodas.csv'}


def verify_hashes(D):
    here = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(here, 'click-vowel.sha256')) as fh:
        for line in fh:
            if not line.strip():
                continue
            h, name = line.split()
            with open(os.path.join(D, name), 'rb') as f2:
                got = hashlib.sha256(f2.read()).hexdigest()
            if got != h:
                sys.exit('hash mismatch for %s' % name)
            print('hash OK %s' % name)


def load(D):
    with open(os.path.join(D, FILES['S19A']), newline='', encoding='utf-8-sig') as fh:
        raw = list(csv.DictReader(fh))
    with open(os.path.join(D, FILES['SP']), newline='', encoding='utf-8-sig') as fh:
        sp = list(csv.DictReader(fh))
    with open(os.path.join(D, FILES['S01']), newline='', encoding='utf-8-sig') as fh:
        s01 = {int(float(r['codaNUM2018'])): parse_date(r['Date']) for r in csv.DictReader(fh)}
    cnt = collections.defaultdict(collections.Counter)
    for r in raw:
        cn = (r['codaNUM2018'] or '').strip()
        if cn and int(float(cn)) in s01:
            cnt[r['Tag']][s01[int(float(cn))]] += 1
    tag_date = {}
    for t in set(r['Tag'] for r in raw):
        c = cnt[t]
        top = max(c.values())
        tag_date[t] = min(d for d, n in c.items() if n == top)
    for t in ('sw115b', 'sw133b', 'sw134a'):
        assert tag_date[t][0] == 2016, (t, tag_date[t])
    return raw, sp, tag_date


# ----------------------------------------------------------------------------- self-tests
def mkrow(tag, focal, cn, start, gaps, n=None):
    r = {'Tag': tag, 'Focal': focal, 'codaNUM2018': str(cn) if cn is not None else '',
         'TsTo': start, 'nClicks': str(n if n is not None else len(gaps) + 1)}
    for i in range(1, 41):
        r['ICI%d' % i] = gaps[i - 1] if i <= len(gaps) else '0.0'
    return r


def synth(seed, effect, ndates=8):
    """Random synthetic deployment; effect = (p_change if z=0, p_change if z=1)."""
    rng = random.Random(seed)
    raw = []
    tag_date = {}
    cn = 1
    wear = []
    for d in range(ndates):
        for ti in range(2):
            tag = 't%02d%s' % (d, 'ab'[ti])
            tag_date[tag] = (2015, 1 + d % 12, 1 + ti)  # two tags never share a date
            nck = 5 + ti
            T = Fraction(10)
            for c in range(60):
                gaps = ['%.4f' % rng.uniform(0.12, 0.3) for _ in range(nck - 1)]
                raw.append(mkrow(tag, '1.0', cn, '%.4f' % T, gaps))
                wear.append(cn)
                cn += 1
                if rng.random() < 0.7:
                    os_ = T + Fraction(rng.randint(-400, 900), 1000)
                    og = ['%.4f' % rng.uniform(0.05, 0.2) for _ in range(nck - 1)]
                    raw.append(mkrow(tag, '0.0', cn, '%.4f' % os_, og))
                    cn += 1
                T += Fraction(rng.randint(8000, 25000), 1000)
    # labels need z: compute from the pipeline itself on a dummy label set
    sp0 = [{'codanum': str(c), 'autovpkcodastr': 'a' * 0, 'focal': 'True'} for c in []]
    data = prepare(raw, sp0, tag_date)
    rows = {o.codanum: o for o in data['rows']}
    sp = []
    for c in wear:
        o = rows[c]
        idx = data['other_idx'][o.tag]
        lab = [rng.choice('ai')]
        for k in range(2, o.n + 1):
            z = features_at(idx, o.clicks[k - 2], o.clicks[k - 1], data['W'], data['S'])[0]
            pchg = effect[z]
            lab.append(lab[-1] if rng.random() >= pchg else ('a' if lab[-1] == 'i' else 'i'))
        sp.append({'codanum': str(c), 'autovpkcodastr': ''.join(lab), 'focal': 'True'})
    return raw, sp, tag_date


def selftest():
    ok = True

    def check(cond, msg):
        nonlocal ok
        print(('PASS ' if cond else 'FAIL ') + msg)
        ok = ok and cond

    S = None
    # --- rotated windows on the cluster circle (post hoc correction after review)
    rows, S = parse_rows([mkrow('A', '1.0', 1, '10.0', ['0.38', '0.38']),
                          mkrow('A', '0.0', None, '10.1', ['0.4'])])
    W = S // 50
    L = rows[0].last - rows[0].start
    ci = CircleIdx([rows[1]], rows[0].start, L, S)
    u = S * 38 // 100
    tkm1, tk = rows[0].clicks[1] + u, rows[0].clicks[2] + u
    check(features_at(OtherIdx([rows[1]]), tkm1, tk, W, S)[0] == 0,
          'circle: flat index misses the wrapped other click (first version)')
    check(features_circ(ci, tkm1, tk, W, S)[0] == 1,
          'circle: window past the cluster end wraps to 10.02-10.36 and sees 10.1')
    check(features_circ(ci, tkm1 - L, tk - L, W, S) == features_circ(ci, tkm1, tk, W, S)
          and features_circ(ci, tkm1 + 3 * L, tk + 3 * L, W, S) == features_circ(ci, tkm1, tk, W, S),
          'circle: features are periodic in L')
    rng = random.Random(11)
    raw = [mkrow('A', '0.0', None, '%d.%03d' % (10, rng.randrange(900)), ['0.11', '0.07', '0.2'])
           for _ in range(4)]
    rs, S2 = parse_rows(raw)
    a0, e0 = min(o.start for o in rs), max(o.last for o in rs)
    ci2 = CircleIdx(rs, a0, e0 - a0, S2)
    good = True
    for _ in range(300):
        t0 = a0 + rng.randrange(3 * (e0 - a0))
        g0 = S2 // 20 + rng.randrange(S2 // 3)
        reps = [(o, m) for o in rs for m in range(-40, 41)]
        cl = [c + m * (e0 - a0) for o, m in reps for c in o.clicks]
        W2 = S2 // 50
        zb = int(any(t0 + W2 < c <= t0 + g0 - W2 for c in cl))
        ab = int(any(t0 + g0 - W2 <= c <= t0 + g0 + W2 for c in cl))
        nb = len({id(o) for o, m in reps
                  if any(t0 + g0 - 10 * S2 < c + m * (e0 - a0) <= t0 + g0 - W2 for c in o.clicks)})
        f = features_circ(ci2, t0, t0 + g0, W2, S2)
        good = good and f[0] == zb and f[4] == ab and f[3] == math.log(1 + nb)
    check(good, 'circle: z, a and act match a brute force over explicit periodic copies')
    S = None
    # --- no look-ahead (exact edges)
    raw = [mkrow('A', '1.0', 1, '100.0', ['0.2', '0.2']),
           mkrow('A', '0.0', 2, '100.38', ['0.5']),          # 100.38 = t_3 - W exactly
           mkrow('A', '0.0', 3, '100.3800001', ['0.5'])]     # t_3 - W + eps
    rows, S = parse_rows(raw)
    W = ticks(Fraction(1, 50), S)
    w = rows[0]
    z_on = features_at(OtherIdx([rows[1]]), w.clicks[1], w.clicks[2], W, S)[0]
    z_eps = features_at(OtherIdx([rows[2]]), w.clicks[1], w.clicks[2], W, S)[0]
    check(z_on == 1 and z_eps == 0, 'click at t_k - W enters z; click at t_k - W + eps does not')
    # random: adding clicks after t_k - W never changes z, cprev, proj, act; fast == brute
    rng = random.Random(1)
    allok = True
    bruteok = True
    for trial in range(300):
        tkm1 = rng.randint(0, 10 ** 6) * 1000
        tk = tkm1 + rng.randint(1, 600) * ticks(Fraction(1, 1000), S) // 1
        orows = []
        for _ in range(rng.randint(0, 6)):
            o = Row()
            st = tk + rng.randint(-15 * S, S // 2)
            gs = [rng.randint(1, S // 3) for _ in range(rng.randint(0, 5))]
            cl = [st]
            for g in gs:
                cl.append(cl[-1] + g)
            o.clicks, o.gaps, o.last, o.line, o.complete = cl, gs, cl[-1], _, True
            orows.append(o)
        f0 = features_at(OtherIdx(orows), tkm1, tk, W, S)
        if f0 != features_brute(orows, tkm1, tk, W, S):
            bruteok = False
        # future additions: extend rows and add new rows strictly after t_k - W
        frows = []
        for o in orows:
            o2 = Row()
            extra = [max(o.last, tk - W) + rng.randint(1, S) for _ in range(2)]
            extra.sort()
            o2.clicks = o.clicks + extra
            o2.gaps = [b - a for a, b in zip(o2.clicks, o2.clicks[1:])]
            o2.last, o2.line, o2.complete = o2.clicks[-1], o.line, True
            frows.append(o2)
        nr = Row()
        nr.clicks = [tk - W + 1, tk - W + 2]
        nr.gaps, nr.last, nr.line, nr.complete = [1], nr.clicks[-1], 99, True
        frows.append(nr)
        f1 = features_at(OtherIdx(frows), tkm1, tk, W, S)
        if f0[:4] != f1[:4]:
            allok = False
    check(allok, 'no click after t_k - W changes z, cprev, proj or act (300 random cases)')
    check(bruteok, 'fast feature path equals brute force (300 random cases)')

    # --- selection path
    td = {'A': (2015, 1, 1), 'B': (2015, 1, 1), 'C': (2015, 2, 2)}
    raw = [
        mkrow('A', '1.0', 10, '1000.0', ['0.2', '0.2', '0.2', '0.2']),   # clean
        mkrow('A', '1.0', 11, '1100.0', ['0.2', '0.2']),                 # dup codanum
        mkrow('A', '1.0', 11, '1200.0', ['0.2', '0.2']),
        mkrow('A', '0.0', 12, '1300.0', ['0.2', '0.2']),                 # not wearer
        mkrow('A', '1.0', 13, '1400.0', ['0.2', ''], n=3),               # unknown end
        mkrow('A', '1.0', 14, '1500.0', ['0.2', '0.2']),                 # string length
        mkrow('A', '1.0', 15, '1600.0', ['0.31', '0.27', '0.25']),       # flagged target
        mkrow('B', '0.0', 16, '50.0', ['0.311', '0.269', '0.251']),      # its duplicate on B
        mkrow('A', '1.0', 17, '1660.0', ['0.2', '0.2']),                 # blocked: flagged in 60 s
        mkrow('A', '1.0', 18, '2000.0', ['0.33', '0.21', '0.29']),       # flagged prev coda
        mkrow('B', '1.0', 19, '90.0', ['0.331', '0.211', '0.289']),
        mkrow('A', '1.0', 20, '2059.95', ['0.03', '0.5', '0.5']),        # prev = 18 (ends 2000.83)
        mkrow('A', '1.0', 21, '3000.0', ['0.3', '0.3']),                 # unknown other clicks
        mkrow('A', '0.0', 22, '2998.5', ['0.1', ''], n=4),
        mkrow('C', '1.0', 23, '5000.0', ['0.2', '0.2']),                 # shared click on C
        mkrow('C', '0.0', 24, '5000.0005', ['0.2', '0.5']),
        mkrow('C', '1.0', 25, '5030.0', ['0.2', '0.2']),                 # blocked by rule 2
    ]
    sp = [{'codanum': str(c), 'autovpkcodastr': s, 'focal': 'True'} for c, s in [
        (99, 'aaa'), (10, 'aaiia'), (11, 'aaa'), (12, 'aaa'), (13, 'aaa'), (14, 'aa'),
        (15, 'aaaa'), (17, 'aai'), (18, 'aaaa'), (20, 'aiaa'), (21, 'aia'), (23, 'aaa'),
        (25, 'aia')]]
    d = prepare(raw, sp, td)
    cr, tr = d['coda_reason'], d['tr_reason']
    check(cr['no S19A match'] == 2 and cr['not wearer'] == 1 and cr['unknown end'] == 1 and
          cr['string length'] == 1 and cr['flagged target'] == 2 and cr['candidate'] == 6,
          'coda reasons %s' % dict(cr))
    rows = {o.codanum: o for o in d['rows']}
    check(rows[15].flag1 and rows[16].flag1 and rows[18].flag1 and rows[19].flag1,
          'cross-view flags mark both sides (wearer-other and wearer-wearer)')
    check(rows[24].flag2 and not rows[24].flag1, 'same-tag shared-click flag')
    st = {(t['codanum'], t['k']): t['status'] for t in d['trs']}
    cause = d['block_causes']
    check(st[(17, 2)] == 'history blocked' and st[(25, 3)] == 'history blocked' and
          cause['rule1 history'] >= 1 and cause['rule2 history'] >= 1,
          'flagged row within 60 s blocks (rule 1 and rule 2 history)')
    check(all(st[(20, k)] == 'history blocked' for k in (2, 3, 4)) and
          d['block_exclusive'].get('flagged prev coda', 0) >= 1,
          'flagged previous coda blocks even outside 60 s click history')
    check(st[(21, 2)] == 'unknown other clicks', 'unknown other clicks')
    check(st[(10, 2)] == 'retained' and sum(tr.values()) == sum(
        rows[c].n - 1 for c in (10, 17, 20, 21, 23, 25)), 'transition totals reconcile')
    t20 = [t for t in d['trs'] if t['codanum'] == 20][0]
    check(t20['own_na'] == 0 and t20['own'] == 0.0, 'own taken from previous coda within 60 s')

    # --- planted effects and verdicts
    raw, sp, td = synth(7, (0.1, 0.45))
    dd = prepare(raw, sp, td)
    ret = [t for t in dd['trs'] if t['status'] == 'retained']
    cs = core_stats(ret, R=19, workers=1, data=dd)
    print('    planted reaction: n=%d cue=%d beta_z=%.4f p_up=%s verdict=%s' % (
        len(ret), cs['n_cue'], cs['beta'], fmtp(cs['p_up']), cs['verdict']))
    check(cs['beta'] > 0, 'planted reaction gives beta_z > 0')
    cs0 = core_stats(ret, R=0, workers=1, data=dd)
    check(cs0['p_up'] is None and cs0['p_lo'] is None and cs0['verdict'] != 'supported',
          'zero rotations: p unknown, not supported (verdict %s)' % cs0['verdict'])
    raw, sp, td = synth(8, (0.45, 0.1))
    dd = prepare(raw, sp, td)
    ret = [t for t in dd['trs'] if t['status'] == 'retained']
    cs = core_stats(ret, R=19, workers=1, data=dd)
    print('    planted reverse: n=%d cue=%d beta_z=%.4f p_lo=%s verdict=%s' % (
        len(ret), cs['n_cue'], cs['beta'], fmtp(cs['p_lo']), cs['verdict']))
    check(cs['beta'] < 0 and cs['verdict'] != 'supported', 'planted reverse: beta_z < 0, '
                                                           'not supported')

    # --- Newton vs coarse grid
    rng = random.Random(3)
    X = [[rng.gauss(0, 1)] for _ in range(200)]
    y = [1 if rng.random() < 1 / (1 + math.exp(-(0.3 + 0.8 * x[0]))) else 0 for x in X]
    m, s = standardize(X)
    Z = apply_std(X, m, s)
    th, _ = newton(Z, y)
    best = None
    for i in range(-60, 61):
        for j in range(-60, 61):
            cand = [0.3 + i * 0.01, 0.6 + j * 0.01]
            f = objective(Z, y, cand, LAM)
            if best is None or f < best[0]:
                best = (f, cand)
    fn = objective(Z, y, th, LAM)
    check(fn <= best[0] + 1e-9 and all(abs(a - b) <= 0.011 for a, b in zip(th, best[1])),
          'Newton optimum %s matches grid optimum %s' % (
              ['%.4f' % v for v in th], ['%.2f' % v for v in best[1]]))
    print('ALL SELF-TESTS PASSED' if ok else 'SELF-TESTS FAILED')
    return ok


# ----------------------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('D', nargs='?')
    ap.add_argument('--rotations', type=int, default=199)
    ap.add_argument('--steps')
    ap.add_argument('--workers', type=int, default=os.cpu_count() or 1)
    ap.add_argument('--test', action='store_true')
    ap.add_argument('--noncircular', action='store_true',
                    help='earlier version: rotated windows not wrapped on the cluster circle')
    a = ap.parse_args()
    CIRCULAR[0] = not a.noncircular
    if a.test:
        sys.exit(0 if selftest() else 1)
    if not a.D:
        ap.error('input directory required')
    verify_hashes(a.D)
    raw, sp, tag_date = load(a.D)
    data = prepare(raw, sp, tag_date)
    report(data, a.rotations, a.workers, a.steps)
    print()
    print('== Sensitivity: W = 10 ms throughout ==')
    report_w10(prepare(raw, sp, tag_date, Fraction(1, 100)))


if __name__ == '__main__':
    main()
