#!/usr/bin/env python3
"""Second count of experiments/onset-planted-state/plan.md (T-5027).

Written from the text of that plan, of experiments/onset-bench/plan.md and of
experiments/onset-shared-state/plan.md, and from the nine tables, by a second
agent of the same model as the first program (Claude Code, Fable 5.2).  No
person recounted.  The first program (tools/onset_bench.py and
experiments/onset-planted-state/planted.py), its tests, the first programs of
the two earlier plans and any output of the first program of this plan were
not opened.  The loader, the tables of one listener, the sums of a recording
and the ranges of weeks are copied from the two earlier second programs,
experiments/onset-bench/recount.py and experiments/onset-shared-state/recount.py,
and changed where this plan needs it.  The responses in a world with a state,
the fit of `quarter`, a true 5% in every world, the count study by study and
the verdicts are written here.

    python3 -I experiments/onset-planted-state/recount.py --plan-seeds --jobs 8
    python3 -I experiments/onset-planted-state/recount.py --jobs 8
    python3 -I experiments/onset-planted-state/recount.py --probe 200

These three commands gave recount.txt.

--plan-seeds   the seeds of the plan: 0 onward without a response, 10,000
               onward with one.  Without it: 500,000 onward and 600,000 onward.
--jobs N       processes.  The output does not depend on N.
--worlds       some of R,U,M-,M+,Q-,Q+,M-1,M+1 (all unless given)
--responses    some of silence10,silence5,exchange (all unless given)
--null N, --planted N   studies of a cell (2,000 and 5,000 unless given)
--dump FILE    also write the numbers of every study to FILE (JSON); the
               output does not change
--probe N      run no cell; after the first check and the fit, print what the
               moments of G are, with N studies a line (one process)

Standard library only.  The order of random numbers in a study is that of the
plan in both modes; only the seeds differ.  The draws of weeks of a range are
random.Random(0) in both modes, as the plan of T-4217 fixes them.  Where the
plans do not name the call that takes a random number, the call is named at
its place below and in second-count.md.
"""
import argparse
import bisect
import calendar
import csv
import hashlib
import itertools
import json
import math
import os
import random
import sys
import time
from multiprocessing import Pool
from operator import add

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
TABLES = os.path.join(ROOT, 'experiments', 'slow-listeners')
KEPT_STATE = os.path.join(ROOT, 'experiments', 'onset-shared-state', 'output.txt')
KEPT_EXTRA = os.path.join(ROOT, 'experiments', 'onset-shared-state', 'extra.txt')
KEPT_BENCH = os.path.join(ROOT, 'experiments', 'onset-bench', 'output.txt')
YEARS = (2022, 2024)                 # the test set; 2023 is not run
NBOOT = 1000
NSETS = 200
NONE = 10 ** 6                       # stands for p = 1 where a score has no case
SHA = {
    '2022-bouts.csv': '878f60ef1afe452a83ef5816ed780e85558904712715928db47b3d4b824498c4',
    '2022-listeners.csv': '01e179d55243d1827a63ee76e056ce7fdfdd1058361b3facabc45f975d35ddc4',
    '2022-recordings.csv': '22ec33ad9579764df90b7f5d3177e659757175592b4c7417262e843241182fa0',
    '2023-bouts.csv': '173ab1419467840f841c5035e98b006350da9f2a594736bb25e9c401c1a4456b',
    '2023-listeners.csv': '43efac6587e6ae61284d1f19120b24bb905b542831c3fabddf20fc2ed9d9a919',
    '2023-recordings.csv': 'fdcc87b1291b2166dc0f486262f3da84774782bb155b7d290681914793d95c4d',
    '2024-bouts.csv': '65db8ffbea482673b53457f2f982d5a8b177654b8b3011293566818ab83c1c31',
    '2024-listeners.csv': '9c61016fb902dd0abf1f399e08a63284492d5b171a97932cc2da00efd3ee6e40',
    '2024-recordings.csv': '62cef8f0a606af10ee9e07f8a38aafa64662bd86eb1b370f0af50131019fa5e9',
}
WORLD_NAMES = ('R', 'U', 'M-', 'M+', 'Q-', 'Q+', 'M-1', 'M+1')
STATE_WORLDS = ('M-', 'M+', 'Q-', 'Q+', 'M-1', 'M+1')
RESPONSES = {'silence10': ('silence', 0.10), 'silence5': ('silence', 0.05),
             'exchange': ('exchange', 0.30)}
RESP_TEXT = {'silence10': 'silence at 10%', 'silence5': 'silence at 5%',
             'exchange': 'exchange at 30%'}
PLAN_STRENGTHS = {'M-': '-0.596', 'M+': '+0.511', 'Q-': '-0.396', 'Q+': '+0.411'}


def verify():
    """Stop unless all nine tables are the files of the plan."""
    for name, want in sorted(SHA.items()):
        with open(os.path.join(TABLES, name), 'rb') as f:
            if hashlib.sha256(f.read()).hexdigest() != want:
                sys.exit('%s is not the file of the plan. Nothing was run.' % name)


# ------------------------------------------------------------------ records
class Lis:
    """One listener: its clicks by step and what the comparisons read of them."""
    __slots__ = ('bearing', 'c', 'n', 'length', 'Q', 'dA', 'gate', 'gk', 'ev', 'ev2',
                 'ne2', 'x12', 'x3', 'W4', 'b4', 'cB', 'cAc')

    def __init__(self, bearing, clicks, length):
        self.bearing, self.c, self.length = bearing, clicks, length
        n = self.n = len(clicks)
        P = [0]
        P.extend(itertools.accumulate([1 if v >= 2 else 0 for v in clicks]))  # active before step k
        Q = [0]
        Q.extend(itertools.accumulate(clicks))                               # clicks before step k
        self.Q = Q
        # A: active steps among i..i+11 minus among i-12..i-1
        self.dA = ([0] * 12 + [P[i + 12] - 2 * P[i] + P[i - 12] for i in range(12, n - 11)]
                   + [0] * 12)
        self.x12 = [0] * 12 + [P[i] - P[i - 12] for i in range(12, n + 1)]
        x3 = self.x3 = [0] * 3 + [P[i] - P[i - 3] for i in range(3, n + 1)]
        # D: gate = two of i-3..i-1 active; outcome = one of i..i+2 active
        gate = self.gate = [0] * (n + 1)
        gk = self.gk = [0] * (n + 1)
        for i in range(3, n - 2):
            if x3[i] >= 2:
                gate[i] = 1
                if P[i + 3] > P[i]:
                    gk[i] = 1
        # E: |a - b| - |b - e|; E2: the same where 30 clicks or more lie before step i
        ev = self.ev = [0] * (n + 1)
        ev2 = self.ev2 = [0] * (n + 1)
        ne2 = self.ne2 = [0] * (n + 1)
        for i in range(25, n - 12):
            b = P[i] - P[i - 12]
            v = abs(P[i + 13] - P[i + 1] - b) - abs(b - P[i - 13] + P[i - 25])
            ev[i] = v
            if Q[i] >= 30:
                ev2[i] = v
                ne2[i] = 1
        # C: clicks in the four steps from k; clicks in the four steps that end before f
        self.W4 = [Q[min(k + 4, n)] - Q[k] for k in range(n + 1)]
        self.b4 = [0] * 4 + [Q[f] - Q[f - 4] for f in range(4, n + 1)]
        # cB: mean over u in [60, length-60] of the clicks in steps floor(u/5)-4 .. -1
        lo, hi = 6000, 100 * (length - 60)
        tot = 0
        k = lo // 500
        while 500 * k < hi:
            w = min(500 * k + 500, hi) - max(500 * k, lo)
            if w > 0:
                tot += w * (Q[k] - Q[k - 4])
            k += 1
        self.cB = tot / (hi - lo)
        self.cAc = {}

    def cA(self, g100):
        v = self.cAc.get(g100)
        if v is None:
            k0, ws = weights_after(g100, self.length)
            W4 = self.W4
            tot = 0
            for j, w in enumerate(ws):
                tot += w * W4[k0 + j]
            v = self.cAc[g100] = tot / (100 * (self.length - 120))
        return v


_WCACHE = {}


def weights_after(g100, length):
    """Hundredths of a second of u in [60, length-60] for which
    ceil((u + gap + 2.7) / 5) is k, for k from k0 on."""
    key = (g100, length)
    r = _WCACHE.get(key)
    if r is None:
        lo, hi = 6000, 100 * (length - 60)
        k0 = -((-(lo + g100)) // 500)
        k1 = -((-(hi + g100)) // 500)
        ws = []
        for k in range(k0, k1 + 1):
            a = max(500 * (k - 1) - g100, lo)
            b = min(500 * k - g100, hi)
            ws.append(max(0, b - a))
        r = _WCACHE[key] = (k0, ws)
    return r


def gap100(g):
    return int(round(g * 100)) + 270


def c_steps(b, g):
    """The two steps of comparison C and the gap in hundredths with the 2.7 s."""
    return math.ceil((b + g + 2.7) / 5), math.floor(b / 5), gap100(g)


def week_of(name):
    stamp = name.split('.')[1]                 # 20220202T010110Z
    t = calendar.timegm((int(stamp[0:4]), int(stamp[4:6]), int(stamp[6:8]),
                         int(stamp[9:11]), int(stamp[11:13]), int(stamp[13:15])))
    return (t // 60) // 10080


def profile2(placed, length):
    """Beginnings of bouts (begin, end, gap) laid on a recording of this length,
    in the order of begin; two with the same begin stay in the order given.
    Returns (begs, iA, iE): the beginnings, their steps round(begin / 5), and
    the steps floor(begin / 5) of those that count for E."""
    bs = placed if len(placed) == 1 else sorted(placed, key=lambda t: t[0])
    counted = []
    prev = None
    for k, t in enumerate(bs):
        b = t[0]
        if (prev is None or b - prev > 90) and 60 <= b <= length - 60:
            counted.append(k)
        prev = b
    begs = [bs[k] for k in counted]
    iA = [round(t[0] / 5) for t in begs]
    iE = []
    for k in counted:
        i = math.floor(bs[k][0] / 5)
        if i < 37 or (i + 13) * 5 > length:
            continue
        for k2, (b2, e2, _g) in enumerate(bs):
            if k2 != k and math.floor(b2 / 5) <= i - 1 and math.floor(e2 / 5) >= i - 37:
                break
        else:
            iE.append(i)
    return begs, iA, iE


def vsum(cols):
    acc = cols[0]
    for c in cols[1:]:
        acc = list(map(add, acc, c))
    return acc


_SECSTEPS = {}


def secsteps(length):
    s = _SECSTEPS.get(length)
    if s is None:
        s = _SECSTEPS[length] = [round(u / 5) for u in range(60, length - 60 + 1)]
    return s


class RX:
    """Sums over the listeners of one recording, by step."""
    __slots__ = ('name', 'length', 'lis', 'nL', 'n', 'secsteps', 'SA', 'GN', 'GK', 'SE',
                 'SE2', 'NE2', 'X12', 'X3', 'SW4', 'SB4', 'cB', 'cAc', 'bucket', 'pairs',
                 'c12', 'c3', 'tkey', 'tcum')

    def __init__(self, name, length, lis):
        self.name, self.length, self.lis = name, length, lis
        self.nL = len(lis)
        self.n = lis[0].n
        self.secsteps = secsteps(length)
        self.SA = vsum([L.dA for L in lis])
        self.GN = vsum([L.gate for L in lis])
        self.GK = vsum([L.gk for L in lis])
        self.SE = vsum([L.ev for L in lis])
        self.SE2 = vsum([L.ev2 for L in lis])
        self.NE2 = vsum([L.ne2 for L in lis])
        self.X12 = vsum([L.x12 for L in lis])
        self.X3 = vsum([L.x3 for L in lis])
        self.SW4 = vsum([L.W4 for L in lis])
        self.SB4 = vsum([L.b4 for L in lis])
        self.cB = sum(L.cB for L in lis)
        self.cAc = {}
        self.bucket = None
        self.tkey = None

    def cA(self, g100):
        v = self.cAc.get(g100)
        if v is None:
            v = self.cAc[g100] = sum(L.cA(g100) for L in self.lis)
        return v

    def buckets(self):
        """G: for each sum of active steps in the minute before, the score of A
        at every whole second of the recording that has that sum."""
        b = self.bucket
        if b is None:
            b = self.bucket = {}
            X12, SA = self.X12, self.SA
            for j in self.secsteps:
                v = b.get(X12[j])
                if v is None:
                    b[X12[j]] = [SA[j]]
                else:
                    v.append(SA[j])
        return b

    def window(self, name):
        """(sum of active steps of the window by step, its steps x listeners)."""
        if name == 'minute':
            return self.X12, 12 * self.nL
        if name == 'quarter':
            return self.X3, 3 * self.nL
        raise ValueError(name)

    def weights(self, name, beta):
        t, den = self.window(name)
        return [math.exp(beta * (t[j] / den)) for j in self.secsteps]

    def tilt(self, name, beta):
        """Running sums of the chances of the whole seconds 60 .. length-60."""
        key = (name, beta)
        if self.tkey != key:
            self.tcum = list(itertools.accumulate(self.weights(name, beta)))
            self.tkey = key
        return self.tcum


class Rec:
    __slots__ = ('name', 'table', 'length', 'week', 'bouts', 'lis', 'begs', 'iA', 'iE')


class Set:
    """The test set: 2022 with 2024."""

    def __init__(self):
        verify()
        recs = self.recs = {}
        for year in YEARS:
            with open(os.path.join(TABLES, '%d-recordings.csv' % year), newline='') as f:
                for row in csv.DictReader(f):
                    r = Rec()
                    r.name, r.table, r.length = row['recording'], year, int(row['seconds'])
                    r.week = week_of(r.name)
                    r.bouts, r.lis = [], []
                    assert r.name not in recs
                    recs[r.name] = r
            with open(os.path.join(TABLES, '%d-bouts.csv' % year), newline='') as f:
                for row in csv.DictReader(f):
                    recs[row['recording']].bouts.append(
                        (float(row['begin']), float(row['end']), float(row['gap'])))
            with open(os.path.join(TABLES, '%d-listeners.csv' % year), newline='') as f:
                for row in csv.DictReader(f):
                    if row['who'] != 'listener':
                        continue
                    r = recs[row['recording']]
                    r.lis.append(Lis(float(row['bearing']),
                                     [int(ch, 36) for ch in row['clicks_in_5s']], r.length))
        for r in recs.values():
            if r.bouts:
                assert r.length in (293, 533), r.name
                r.begs, r.iA, r.iE = profile2(sorted(r.bouts), r.length)
        # groups: table, short before long; each sorted by name
        self.groups = []
        for year in YEARS:
            for short in (True, False):
                self.groups.append(sorted(r.name for r in recs.values() if r.table == year
                                          and r.bouts and (r.length < 400) == short))
        self.brecs, self.bidx = [], {}
        for g in self.groups:
            for nm in g:
                self.bidx[nm] = len(self.brecs)
                self.brecs.append(recs[nm])
        self.cinfo = [[c_steps(b, g) for (b, e, g) in r.begs] for r in self.brecs]
        self.rings = [[self.bidx[nm] for nm in g] for g in self.groups]
        self.ring_of = [None] * len(self.brecs)
        for ri, ring in enumerate(self.rings):
            for idx in ring:
                self.ring_of[idx] = ri
        self.rx = {}
        for r in recs.values():
            if r.lis and r.name in self.bidx:
                x = self.rx[r.name] = RX(r.name, r.length, r.lis)
                n = x.n
                assert all(L.n == n for L in r.lis), r.name
                assert x.secsteps[0] >= 12 and x.secsteps[-1] <= n - 12, r.name
                ns = len(x.secsteps)
                x.c12 = sum(x.X12[j] for j in x.secsteps) / ns      # summed over listeners
                x.c3 = sum(x.X3[j] for j in x.secsteps) / ns
                x.pairs = []
                for a in range(x.nL):
                    for b in range(a + 1, x.nL):
                        sep = abs(r.lis[a].bearing - r.lis[b].bearing) % 360.0
                        if sep > 180.0:
                            sep = 360.0 - sep
                        if sep >= 30.0:
                            x.pairs.append((a, b))
        self.lweeks = sorted({r.week for r in recs.values() if r.lis})
        by_week = {}
        for r in recs.values():
            if r.lis:
                by_week.setdefault(r.week, []).append(r.name)
        self.by_week = {w: [(self.rx.get(nm), self.bidx.get(nm, -1)) for nm in sorted(names)]
                        for w, names in by_week.items()}


# ----------------------------------------------------------------- p-values
_BOOT = {}


def boot_draws(n):
    """The plan of T-4217: random.Random(0), 1,000 lists of n numbers from randrange(n)."""
    d = _BOOT.get(n)
    if d is None:
        rng = random.Random(0)
        d = _BOOT[n] = [[rng.randrange(n) for _ in range(n)] for _ in range(NBOOT)]
    return d


def range_simple(rows):
    """rows: per-week sums of a score whose sign is the sign of the sum.
    Returns (draws at or below 0, draws at or above 0), None without a week."""
    n = len(rows)
    if n == 0:
        return None
    get = rows.__getitem__
    le = ge = 0
    for d in boot_draws(n):
        s = sum(map(get, d))
        if s <= 0:
            le += 1
        if s >= 0:
            ge += 1
    return le, ge


def range_c(rows):
    """rows: per-week (A, B, cA, cB).  The score is <= 0 where A*cB <= B*cA."""
    n = len(rows)
    if n == 0:
        return None
    ga = [r[0] for r in rows].__getitem__
    gb = [r[1] for r in rows].__getitem__
    gca = [r[2] for r in rows].__getitem__
    gcb = [r[3] for r in rows].__getitem__
    le = ge = 0
    for d in boot_draws(n):
        x = sum(map(ga, d)) * sum(map(gcb, d))
        y = sum(map(gb, d)) * sum(map(gca, d))
        if x <= y:
            le += 1
        if x >= y:
            ge += 1
    return le, ge


def band(score, sets):
    """The smaller of (sets at or below the score, sets at or above it).
    A set without a case counts on both sides (note 4 of T-4217)."""
    if score is None:
        return NONE
    le = ge = 0
    for s in sets:
        if s is None:
            le += 1
            ge += 1
        else:
            if s <= score:
                le += 1
            if s >= score:
                ge += 1
    return min(le, ge)


def wilson(k, n, z=1.959963984540054):
    if n == 0:
        return (0.0, 1.0)
    p = k / n
    den = 1 + z * z / n
    mid = (p + z * z / (2 * n)) / den
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return (mid - half, mid + half)


# ------------------------------------------------------------------ scoring
def score_units(units, excess):
    """units: [pos, rx, begs, iA, iE, cinfo, slot].  Per-week sums and totals."""
    wk = {}
    tot = [0, 0, 0.0, 0.0, 0]      # D listeners, D with the outcome, excess 12, excess 3, beginnings
    for un in units:
        pos, x, iA, iE, cinfo = un[0], un[1], un[3], un[4], un[5]
        acc = wk.get(pos)
        if acc is None:
            # 0 A sum, 1 A cases, 2 C A, 3 C B, 4 C cA, 5 C cB, 6 E sum, 7 E cases,
            # 8 E2 sum, 9 E2 cases
            acc = wk[pos] = [0, 0, 0, 0, 0.0, 0.0, 0, 0, 0, 0]
        nL = x.nL
        for k, i in enumerate(iA):
            s, f, g100 = cinfo[k]
            acc[0] += x.SA[i]
            acc[1] += nL
            acc[2] += x.SW4[s]
            acc[3] += x.SB4[f]
            acc[4] += x.cA(g100)
            acc[5] += x.cB
            tot[0] += x.GN[i]
            tot[1] += x.GK[i]
            if excess:
                tot[2] += x.X12[i] - x.c12
                tot[3] += x.X3[i] - x.c3
            tot[4] += 1
        for i in iE:
            acc[6] += x.SE[i]
            acc[7] += nL
            acc[8] += x.SE2[i]
            acc[9] += x.NE2[i]
    return wk, tot


def summarize(wk, tot):
    rows = [wk[p] for p in sorted(wk)]
    res = {}
    rA = [r for r in rows if r[1] > 0]
    nA = res['A_cases'] = sum(r[1] for r in rA)
    res['A_weeks'] = len(rA)
    res['A_sum'] = sum(r[0] for r in rA)
    res['A_score'] = res['A_sum'] / (12 * nA) if nA else None
    res['rA'] = range_simple([r[0] for r in rA])
    sA, sB = sum(r[2] for r in rA), sum(r[3] for r in rA)
    scA, scB = sum(r[4] for r in rA), sum(r[5] for r in rA)
    res['C_score'] = (sA / sB) / (scA / scB) - 1 if sB and scA and scB else None
    res['rC'] = range_c([(r[2], r[3], r[4], r[5]) for r in rA])
    res['D_n'] = tot[0]
    res['D_score'] = tot[1] / tot[0] if tot[0] else None
    rE = [r for r in rows if r[7] > 0]
    nE = res['E_cases'] = sum(r[7] for r in rE)
    res['E_weeks'] = len(rE)
    res['E_sum'] = sum(r[6] for r in rE)
    res['E_score'] = res['E_sum'] / (12 * nE) if nE else None
    res['rE'] = range_simple([r[6] for r in rE])
    rE2 = [r for r in rows if r[9] > 0]
    nE2 = res['E2_cases'] = sum(r[9] for r in rE2)
    res['E2_sum'] = sum(r[8] for r in rE2)
    res['E2_score'] = res['E2_sum'] / (12 * nE2) if nE2 else None
    res['rE2'] = range_simple([r[8] for r in rE2])
    res['ex12'] = tot[2] / (12 * nA) if nA else None
    res['ex3'] = tot[3] / (3 * nA) if nA else None
    res['beginnings'] = tot[4]
    return res


# ------------------------------------------------------- the tables as they are
def as_is(S):
    recs = S.recs
    weeks = sorted({r.week for r in recs.values()})
    pos_of = {w: k for k, w in enumerate(weeks)}
    units = []
    nbeg = nE_case = 0
    for idx, r in enumerate(S.brecs):
        nbeg += len(r.begs)
        x = S.rx.get(r.name)
        if x is not None:
            nE_case += len(r.iE)
            units.append([pos_of[r.week], x, r.begs, r.iA, r.iE, S.cinfo[idx], None])
    res = summarize(*score_units(units, True))
    res['beginnings_all'] = nbeg
    res['E_beginnings'] = nE_case
    return res


def measure(S):
    """The excess of the minute and of the quarter before, their ranges and the
    four fitted strengths.  Returns (lines to print, {world: beta})."""
    per_week = {}
    used = []                               # (rx, number of beginnings)
    for r in S.brecs:
        x = S.rx.get(r.name)
        if x is None or not r.begs:
            continue
        used.append((x, len(r.begs)))
        acc = per_week.setdefault(r.week, [0.0, 0.0, 0])
        for i in r.iA:
            acc[0] += x.X12[i] - x.c12
            acc[1] += x.X3[i] - x.c3
            acc[2] += x.nL
    rows = [per_week[w] for w in sorted(per_week)]
    n = len(rows)
    cases = sum(r[2] for r in rows)
    draws = boot_draws(n)
    gcase = [r[2] for r in rows].__getitem__
    dcases = [sum(map(gcase, d)) for d in draws]

    def stat(col, per):
        v = sum(r[col] for r in rows) / (per * cases)
        g = [r[col] for r in rows].__getitem__
        ds = sorted(sum(map(g, d)) / (per * dc) for d, dc in zip(draws, dcases))
        return v, ds[25], ds[974]

    def expect(name, width, beta):
        tot = 0.0
        for (x, nb) in used:
            w = x.weights(name, beta)
            t = x.X12 if width == 12 else x.X3
            c = x.c12 if width == 12 else x.c3
            tot += nb * (sum(wi * t[j] for wi, j in zip(w, x.secsteps)) / sum(w) - c)
        return tot / (width * cases)

    def fit(name, width, target):
        f_lo, f_hi = expect(name, width, -8.0), expect(name, width, 8.0)
        if not (f_lo <= target <= f_hi):
            sys.exit('An end of a range lies outside what -8 to +8 can give. Nothing was run.')
        lo, hi = -8.0, 8.0
        for _ in range(60):
            mid = (lo + hi) / 2
            if expect(name, width, mid) < target:
                lo = mid
            else:
                hi = mid
        return (lo + hi) / 2

    m12, m3 = stat(0, 12), stat(1, 3)
    betas = {'M-': fit('minute', 12, m12[1]), 'M+': fit('minute', 12, m12[2]),
             'Q-': fit('quarter', 3, m3[1]), 'Q+': fit('quarter', 3, m3[2])}
    out = ['   %d cases at %d beginnings in %d recordings and %d weeks with a case'
           % (cases, sum(nb for (_x, nb) in used), len(used), n),
           '   excess of the minute before   %+.4f   95%% range %+.4f to %+.4f' % m12,
           '   excess of the quarter before  %+.4f   95%% range %+.4f to %+.4f' % m3]
    return out, betas


# ------------------------------------------------------------------ a study
def shuffle(x, getrandbits):
    """random.shuffle of Python 3.13 written out: the same numbers, the same order."""
    for i in range(len(x) - 1, 0, -1):
        n = i + 1
        k = n.bit_length()
        j = getrandbits(k)
        while j >= n:
            j = getrandbits(k)
        x[i], x[j] = x[j], x[i]


def same_as_library():
    """Stop unless shuffle() above and the draw of G below take the numbers
    that random.shuffle and random.randrange take."""
    for size in (1, 2, 3, 60, 281):
        a, b = random.Random(size), random.Random(size)
        x, y = list(range(size)), list(range(size))
        a.shuffle(x)
        shuffle(y, b.getrandbits)
        if x != y or a.random() != b.random():
            sys.exit('shuffle() is not random.shuffle on this Python. Nothing was run.')
    a, b = random.Random(7), random.Random(7)
    for n in list(range(1, 420)) * 3:
        k = n.bit_length()
        j = b.getrandbits(k)
        while j >= n:
            j = b.getrandbits(k)
        if a.randrange(n) != j:
            sys.exit('The draw of G is not random.randrange on this Python. Nothing was run.')


def study(S, seed, world, resp, probe=False):
    """world: ('R', None, None) or ('state', window, beta).
    resp: None, ('silence', share) or ('exchange', share).
    probe: return the score of A and the sets of B and of G in place of the result.
    One random.Random(seed): the shuffle of every group, the weeks, one random()
    for each beginning that gets a new time, the response, 200 sets of random
    moments for B and D, 200 moves for F, 200 sets for G."""
    kind, window, beta = world
    rng = random.Random(seed)
    rnd = rng.random
    grb = rng.getrandbits
    rings, ring_of, brecs = S.rings, S.ring_of, S.brecs
    posn = [0] * len(brecs)
    orders = []
    for ring in rings:
        o = ring[:]
        shuffle(o, grb)
        orders.append(o)
        for k, idx in enumerate(o):
            posn[idx] = k
    nw = len(S.lweeks)
    drawn = [S.lweeks[rng.randrange(nw)] for _ in range(nw)]
    seen = {}
    slots = []                              # [pos, rx, idx, m]: recordings with a listener, in a group
    for pos, w in enumerate(drawn):
        m = seen.get(w, 0) + 1
        seen[w] = m
        for (x, idx) in S.by_week[w]:
            if idx >= 0:
                slots.append([pos, x, idx, m])
    units = []
    for sl in slots:
        pos, x, idx, m = sl
        o = orders[ring_of[idx]]
        n = len(o)
        if m % n == 0:
            continue                        # a ring of one, or m a multiple of the ring: no bouts
        d = o[(posn[idx] + m) % n]
        r = brecs[d]
        if not r.begs:
            continue
        if kind == 'state':
            cum = x.tilt(window, beta)
            last = len(cum) - 1
            total = cum[last]
            placed = []
            for (b, e, g) in r.begs:
                u = 60 + min(bisect.bisect_right(cum, rnd() * total), last)
                placed.append((u, u + e - b, g))
            begs, iA, iE = profile2(placed, x.length)
            units.append([pos, x, begs, iA, iE, [c_steps(b, g) for (b, e, g) in begs], sl])
        else:
            units.append([pos, x, r.begs, r.iA, r.iE, S.cinfo[d], sl])

    # the response: the state was read before it, every comparison reads after it
    if resp is not None:
        rkind, share = resp
        for un in units:
            x = un[1]
            lis = x.lis
            n = x.n
            new = None
            if rkind == 'silence':
                for (b, e, g) in un[2]:
                    f = math.floor(b / 5)
                    hi = min(f + 13, n)
                    for li in range(x.nL):
                        if rnd() < share:
                            if new is None:
                                new = [None] * x.nL
                            c = new[li]
                            if c is None:
                                c = new[li] = lis[li].c[:]
                            for k in range(f, hi):
                                c[k] = 0
            elif x.pairs:
                pairs = x.pairs
                for (b, e, g) in un[2]:
                    f = math.floor(b / 5)
                    hi = min(f + 13, n)
                    v = rnd()
                    pa, pb = pairs[rng.randrange(len(pairs))]
                    if v < share:
                        if new is None:
                            new = [None] * x.nL
                        if new[pa] is None:
                            new[pa] = lis[pa].c[:]
                        if new[pb] is None:
                            new[pb] = lis[pb].c[:]
                        ca, cb = new[pa], new[pb]
                        ca[f:hi], cb[f:hi] = cb[f:hi], ca[f:hi]
            if new is not None:
                px = RX(x.name, x.length,
                        [lis[li] if new[li] is None else Lis(lis[li].bearing, new[li], x.length)
                         for li in range(x.nL)])
                un[1] = px
                un[6][1] = px               # F reads the same records

    res = summarize(*score_units(units, resp is None))
    nA = res['A_cases']

    # B and D: 200 sets of random moments, one time for each beginning
    live = [(un[1].length - 120, un[1].SA, un[1].GN, un[1].GK, len(un[3])) for un in units]
    setsB, setsD = [], []
    for _ in range(NSETS):
        sB = n_ = k_ = 0
        for (span, SA, GN, GK, nb) in live:
            for _b in range(nb):
                i = round((60 + span * rnd()) / 5)
                sB += SA[i]
                n_ += GN[i]
                k_ += GK[i]
        setsB.append(sB)
        setsD.append(k_ / n_ if n_ else None)
    mB = band(res['A_sum'] if nA else None, setsB)
    mD = band(res['D_score'], setsD)

    # F: the bouts of the whole set moved anew, rings of the whole group, the
    # bouts at their own times, the weeks of the study kept
    posn2 = [0] * len(brecs)
    setsFA, setsFE, setsFE2 = [], [], []
    for _ in range(NSETS):
        orders2 = []
        for ring in rings:
            o = ring[:]
            shuffle(o, grb)
            orders2.append(o)
            for k, idx in enumerate(o):
                posn2[idx] = k
        sa = na = se = ne = s2 = n2 = 0
        for (pos, x, idx, m) in slots:
            o = orders2[ring_of[idx]]
            n = len(o)
            if m % n == 0:
                continue
            r = brecs[o[(posn2[idx] + m) % n]]
            nL = x.nL
            if r.iA:
                SA = x.SA
                for i in r.iA:
                    sa += SA[i]
                na += nL * len(r.iA)
            if r.iE:
                SE, SE2, NE2 = x.SE, x.SE2, x.NE2
                for i in r.iE:
                    se += SE[i]
                    s2 += SE2[i]
                    n2 += NE2[i]
                ne += nL * len(r.iE)
        setsFA.append(sa / na if na else None)
        setsFE.append(se / ne if ne else None)
        setsFE2.append(s2 / n2 if n2 else None)
    mFA = band(res['A_sum'] / nA if nA else None, setsFA)
    mFE = band(res['E_sum'] / res['E_cases'] if res['E_cases'] else None, setsFE)
    mFE2 = band(res['E2_sum'] / res['E2_cases'] if res['E2_cases'] else None, setsFE2)

    # G: the score of A at moments that the listeners left equally busy.  Each
    # beginning takes one randrange over its whole seconds in their order.
    gl = []
    for un in units:
        x = un[1]
        bk = x.buckets()
        X12 = x.X12
        for i in un[3]:
            vals = bk[X12[i]]
            gl.append((vals, len(vals), len(vals).bit_length()))
    setsG = []
    for _ in range(NSETS):
        s = 0
        for (vals, n, k) in gl:         # randrange(n) written out, see same_as_library
            j = grb(k)
            while j >= n:
                j = grb(k)
            s += vals[j]
        setsG.append(s)
    mG = band(res['A_sum'] if nA else None, setsG)
    if probe:
        return res['A_sum'], nA, setsB, setsG

    def mrange(r):
        return NONE if r is None else min(r)

    mA, mC = mrange(res['rA']), mrange(res['rC'])
    rule_reaction = mA <= 25 and mB <= 5              # p of A <= .05, p of B <= .05 as T-4217 counted
    rule_drop = (res['rC'] is not None and res['C_score'] is not None
                 and res['rC'][1] <= 25 and res['C_score'] <= -0.094)
    return (mA, mB, mC, mD, mrange(res['rE']), mrange(res['rE2']), mFA, mFE, mFE2, mG,
            rule_reaction, rule_drop,
            res['A_score'], res['C_score'], res['D_score'], res['E_score'], res['E2_score'],
            nA, res['beginnings'], res['E_cases'], res['ex12'], res['ex3'])


# ------------------------------------------------------------------- lines
# name, index in the result of a study, how its number becomes p, index of its mean score
#   'range': p = 2m / 1000         found at p <= .05 where m <= 25
#   'band':  p = 2(m + 1) / 201    found where m <= 4   (the score as one more set)
#   'old':   p = 2m / 200          found where m <= 5   (as the plan of T-4217 counted)
LINES = [('A', 0, 'range', 12), ('B', 1, 'band', None), ('C', 2, 'range', 13),
         ('D', 3, 'band', 14), ('E', 4, 'range', 15), ('E2', 5, 'range', 16),
         ('F score of A', 6, 'band', None), ('F score of E', 7, 'band', None),
         ('F score of E2', 8, 'band', None), ('G', 9, 'band', None),
         ('rule "a reaction"', 10, 'rule', None), ('rule "a drop is seen"', 11, 'rule', None),
         ('B, as T-4217 counted', 1, 'old', None), ('D, as T-4217 counted', 3, 'old', None),
         ('F of A, as T-4217', 6, 'old', None), ('F of E, as T-4217', 7, 'old', None),
         ('F of E2, as T-4217', 8, 'old', None), ('G, as T-4217', 9, 'old', None)]
LINE = {ln[0]: ln for ln in LINES}
AT05 = {'range': 25, 'band': 4, 'old': 5}


def p_of(how, m):
    if how == 'range':
        return min(1.0, 2 * m / 1000)
    if how == 'band':
        return min(1.0, 2 * (m + 1) / 201)
    return min(1.0, 2 * m / 200)


def found05(results, name):
    """For every study: found as a page would call it."""
    _n, idx, how, _s = LINE[name]
    if how == 'rule':
        return [bool(r[idx]) for r in results]
    lim = AT05[how]
    return [r[idx] <= lim for r in results]


def cutoff(nulls, name):
    """Note 9 of T-4217: the largest p among the studies without a response of
    the same world at which at most 5% of them are found.  As the number m
    behind p; None where the smallest p already holds more than 5%."""
    _n, idx, how, _s = LINE[name]
    if how == 'rule':
        return None
    vals = sorted(r[idx] for r in nulls)
    n0 = len(vals)
    cut = None
    for v in sorted(set(vals)):
        if 20 * bisect.bisect_right(vals, v) <= n0:
            cut = v
        else:
            break
    return cut


def found_true(results, name, cut):
    if cut is None:
        return None
    idx = LINE[name][1]
    return [r[idx] <= cut for r in results]


def mean(results, idx):
    v = [r[idx] for r in results if r[idx] is not None]
    return sum(v) / len(v) if v else float('nan')


def pct(k, n):
    return 100 * k / n


def report_null(wname, wtext, results, seeds):
    n = len(results)
    print('== %s, nothing there: %d studies, seeds %d to %d. %s'
          % (wname, n, seeds[0], seeds[-1], wtext))
    print('   mean cases of A %.1f at %.1f beginnings, cases of E %.1f; excess that the world'
          ' produced: minute before %+.4f, quarter before %+.4f'
          % (mean(results, 17), mean(results, 18), mean(results, 19), mean(results, 20),
             mean(results, 21)))
    print('   %-22s %10s %7s %-16s %-22s %-10s %s'
          % ('', 'p <= .05', 'share', 'Wilson 95%', 'cut-off of a true 5%', 'found', 'mean score'))
    for (name, idx, how, sc) in LINES:
        f = found05(results, name)
        k = sum(f)
        lo, hi = wilson(k, n)
        line = '   %-22s %5d/%d %6.2f%% (%5.2f to %5.2f)' % (name, k, n, pct(k, n), 100 * lo,
                                                            100 * hi)
        if how != 'rule':
            cut = cutoff(results, name)
            if cut is None:
                line += '  %-22s %-10s' % ('-', '-')
            else:
                kt = sum(found_true(results, name, cut))
                line += '  %-22s %-10s' % ('p <= %.4f (m <= %d)' % (p_of(how, cut), cut),
                                           '%d/%d' % (kt, n))
        else:
            line += '  %-22s %-10s' % ('', '')
        if sc is not None:
            line += ' %+.4f' % mean(results, sc)
        print(line.rstrip())
    sys.stdout.flush()


def report_planted(wname, rname, results, nulls, seeds):
    n = len(results)
    print('== %s, %s: %d studies, seeds %d to %d; cut-offs from the %d studies of %s without'
          ' a response' % (wname, RESP_TEXT[rname], n, seeds[0], seeds[-1], len(nulls), wname))
    print('   mean cases of A %.1f at %.1f beginnings, cases of E %.1f'
          % (mean(results, 17), mean(results, 18), mean(results, 19)))
    print('   %-22s %10s %7s %-16s %-22s %10s %7s  %s'
          % ('', 'p <= .05', 'share', 'Wilson 95%', 'cut-off of a true 5%', 'found', 'share',
             'mean score'))
    for (name, idx, how, sc) in LINES:
        f = found05(results, name)
        k = sum(f)
        lo, hi = wilson(k, n)
        line = '   %-22s %5d/%d %6.2f%% (%5.2f to %5.2f)' % (name, k, n, pct(k, n), 100 * lo,
                                                            100 * hi)
        if how != 'rule':
            cut = cutoff(nulls, name)
            if cut is None:
                line += '  %-22s %10s %7s ' % ('-', '-', '-')
            else:
                kt = sum(found_true(results, name, cut))
                line += '  %-22s %5d/%d %6.2f%% ' % ('p <= %.4f (m <= %d)' % (p_of(how, cut), cut),
                                                     kt, n, pct(kt, n))
        else:
            line += '  %-22s %10s %7s ' % ('', '', '')
        if sc is not None:
            line += ' %+.4f' % mean(results, sc)
        print(line.rstrip())
    sys.stdout.flush()


JUDGED = ['A', 'B', 'C', 'D', 'E', 'E2', 'F score of A', 'F score of E', 'F score of E2', 'G',
          'rule "a reaction"', 'rule "a drop is seen"']


def pairs_count(here, there):
    """Study by study: (found here, found there, gained, lost, differ, side).
    side is +1 with more found here, -1 with fewer, 0 where the two do not differ."""
    g = sum(1 for a, b in zip(here, there) if a and not b)
    l = sum(1 for a, b in zip(here, there) if b and not a)
    differ = (g + l) > 0 and abs(g - l) > 3 * math.sqrt(g + l)
    return sum(here), sum(there), g, l, differ, ((1 if g > l else -1) if differ else 0)


def against_u(data, wname, rname, name, reading):
    """None where a cell is missing or a cut-off does not exist."""
    cell, ucell = data.get((wname, rname)), data.get(('U', rname))
    if cell is None or ucell is None:
        return None
    if reading == 'p':
        return pairs_count(found05(cell, name), found05(ucell, name))
    a = found_true(cell, name, cutoff(data[(wname, None)], name))
    b = found_true(ucell, name, cutoff(data[('U', None)], name))
    if a is None or b is None:
        return None
    return pairs_count(a, b)


def report_against_u(data, wname, rname):
    n = len(data[(wname, rname)])
    print('== %s against U, %s: study by study, %d pairs of studies with the same seed'
          % (wname, RESP_TEXT[rname], n))
    print('   gained: found in %s and not in U; lost: the reverse; they differ if'
          ' |gained - lost| > 3 x sqrt(gained + lost)' % wname)
    print('   as if apart: the two shares differ by more than 3 x sqrt(p1(1-p1)/n + p2(1-p2)/n)')
    print('   %-22s %-9s %6s %6s %7s %6s %9s %-13s %-9s %s'
          % ('', 'reading', 'here', 'in U', 'gained', 'lost', '3 x sqrt', 'study by study',
             'points', 'as if apart'))
    for name in JUDGED:
        for reading in ('p', 'true'):
            if reading == 'true' and LINE[name][2] == 'rule':
                continue
            label = 'p <= .05' if reading == 'p' else 'true 5%'
            got = against_u(data, wname, rname, name, reading)
            if got is None:
                print('   %-22s %-9s %6s %6s %7s %6s %9s %-13s' % (name, label, '-', '-', '-', '-',
                                                                  '-', 'no cut-off'))
                continue
            kh, ku, g, l, differ, side = got
            p1, p2 = kh / n, ku / n
            se3 = 3 * math.sqrt(p1 * (1 - p1) / n + p2 * (1 - p2) / n)
            print('   %-22s %-9s %6d %6d %7d %6d %9.1f %-13s  %+6.2f    %s'
                  % (name, label, kh, ku, g, l, 3 * math.sqrt(g + l),
                     ('DIFFER, ' + ('more' if side > 0 else 'fewer')) if differ else 'no difference',
                     100 * (p1 - p2), 'differ' if abs(p1 - p2) > se3 else 'no difference'))
    sys.stdout.flush()


# ------------------------------------------------------------------ checks
def check_one(S):
    r = as_is(S)
    print('== check 1: the tables as they are, every bout in its own recording')
    print('   A  %d cases at %d beginnings in %d weeks, score %+.4f'
          % (r['A_cases'], r['beginnings_all'], r['A_weeks'], r['A_score']))
    print('   C  %+.4f' % r['C_score'])
    print('   D  %d listeners, %.4f' % (r['D_n'], r['D_score']))
    print('   E  %d cases at %d beginnings in %d weeks, score %+.4f'
          % (r['E_cases'], r['E_beginnings'], r['E_weeks'], r['E_score']))
    print('   E2 %d cases, score %+.4f' % (r['E2_cases'], r['E2_score']))
    got = (r['A_cases'], r['beginnings_all'], r['A_weeks'], round(r['A_score'], 3),
           round(r['C_score'], 3), r['D_n'], round(r['D_score'], 3), r['E_cases'],
           r['E_beginnings'], r['E_weeks'], round(r['E_score'], 4), r['E2_cases'],
           round(r['E2_score'], 4))
    want = (1047, 512, 54, -0.010, -0.103, 275, 0.713, 611, 246, 47, -0.0124, 514, -0.0292)
    print('   the plan: %s' % (want,))
    print('   here:     %s' % (got,))
    ok = got == want
    print('   check 1 %s' % ('came out' if ok else 'DID NOT COME OUT'))
    return ok


KEPT_ORDER = ['A', 'B', 'C', 'D', 'E', 'E2', 'F score of A', 'F score of E', 'F score of E2',
              'G', 'rule "a reaction"', 'rule "a drop is seen"', 'B, as T-4217 counted',
              'D, as T-4217 counted', 'F of A, as T-4217', 'F of E, as T-4217',
              'F of E2, as T-4217', 'G, as T-4217']
KEPT_STARTS = ['A ', 'B ', 'C ', 'D ', 'E ', 'E2 ', 'F   score of A ', 'F   score of E ',
               'F   score of E2 ', 'G ', "rule of T-2038", "rule of T-3274", 'B ', 'D ',
               'F   score of A,', 'F   score of E,', 'F   score of E2,', 'G ']


def kept_block(path, start):
    """The 18 counts of the block of a kept output of T-4582 that begins so."""
    with open(path) as f:
        lines = f.read().split('\n')
    hits = [k for k, ln in enumerate(lines) if ln.startswith(start)]
    if len(hits) != 1:
        return None
    rows = lines[hits[0] + 2:hits[0] + 20]
    out = {}
    for name, lead, ln in zip(KEPT_ORDER, KEPT_STARTS, rows):
        parts = ln.split('|')
        if len(parts) < 2 or not parts[0].strip().startswith(lead.strip()):
            return None
        out[name] = int(parts[1].split()[0])
    return out


def check_two(data, betas, full):
    print('== check 2: studies at p <= .05 without a response, against the kept outputs of'
          ' T-4582 for the same cell and the same seeds')
    if not full:
        print('   not made: it needs the seeds of the plan and 2,000 studies in a cell')
        return None
    where = {
        'R': (KEPT_STATE, 'Reference, moved bouts: test set, 2000 studies.'),
        'U': (KEPT_STATE, 'Part 2, every beginning at a second drawn evenly: test set, 2000 studies.'),
        'M-1': (KEPT_STATE, 'Part 2, state of the minute, strength -1: test set, 2000 studies.'),
        'M+1': (KEPT_STATE, 'Part 2, state of the minute, strength +1: test set, 2000 studies.'),
        'M-': (KEPT_STATE, 'Part 2, state of the minute, fitted at the low end of its range, '
                           'strength %+.3f: test set, 2000 studies.' % betas['M-']),
        'M+': (KEPT_STATE, 'Part 2, state of the minute, fitted at the high end of its range, '
                           'strength %+.3f: test set, 2000 studies.' % betas['M+']),
        'Q-': (KEPT_EXTRA, 'State of the quarter, fitted at the low end of its range, '
                           'strength %+.3f: test set, 2000 studies.' % betas['Q-']),
        'Q+': (KEPT_EXTRA, 'State of the quarter, fitted at the high end of its range, '
                           'strength %+.3f: test set, 2000 studies.' % betas['Q+']),
    }
    ok_all = True
    extra_all = True
    for wname in WORLD_NAMES:
        if (wname, None) not in data:
            print('   %-4s not run' % wname)
            ok_all = False
            continue
        path, start = where[wname]
        kept = kept_block(path, start)
        if kept is None:
            print('   %-4s no kept block begins "%s"' % (wname, start))
            ok_all = False
            continue
        mine = {name: sum(found05(data[(wname, None)], name)) for name in KEPT_ORDER}
        ok = all(mine[name] == kept[name] for name in KEPT_ORDER[:12])
        extra = all(mine[name] == kept[name] for name in KEPT_ORDER[12:])
        ok_all = ok_all and ok
        extra_all = extra_all and extra
        print('   %-4s the twelve lines: %s; the six lines "as that plan counted": %s'
              % (wname, 'the same' if ok else 'DIFFERENT', 'the same' if extra else 'DIFFERENT'))
        print('        here: ' + ' '.join('%d' % mine[name] for name in KEPT_ORDER))
        print('        kept: ' + ' '.join('%d' % kept[name] for name in KEPT_ORDER))
    print('   (order of the numbers: A B C D E E2 F:A F:E F:E2 G reaction drop, then B D F:A F:E'
          ' F:E2 G as the plan of T-4217 counted a band)')
    print('   check 2 %s%s' % ('came out' if ok_all else 'DID NOT COME OUT',
                               '' if extra_all else
                               '; the six further lines, which the check does not name, differ'))
    return ok_all


# the 16 lines that the output of T-4217 prints for 5,000 studies with a response:
# name here, reading, whether it prints a true 5%, whether it prints a mean score
BENCH_LINES = [('A', 'A', True, 12), ('B', 'B, as T-4217 counted', True, None),
               ('rule T-2038', 'rule "a reaction"', False, None), ('C', 'C', True, 13),
               ('rule T-3274', 'rule "a drop is seen"', False, None),
               ('D', 'D, as T-4217 counted', True, 14), ('E', 'E', True, 15),
               ('E2', 'E2', True, 16), ('F of A', 'F of A, as T-4217', True, None),
               ('F of E', 'F of E, as T-4217', True, None), ('B one more', 'B', True, None),
               ('D one more', 'D', True, None), ('F of A one more', 'F score of A', True, None),
               ('F of E one more', 'F score of E', True, None),
               ('F of E2', 'F of E2, as T-4217', True, None),
               ('F of E2 one more', 'F score of E2', True, None)]


def kept_bench(resp_text):
    with open(KEPT_BENCH) as f:
        lines = f.read().split('\n')
    start = 'Added after the first run. Planted, %s: test set, weeks redrawn, 5000 studies' % resp_text
    hits = [k for k, ln in enumerate(lines) if ln.startswith(start)]
    if len(hits) != 1:
        return None
    out = []
    for ln in lines[hits[0] + 2:hits[0] + 18]:
        cells = [c.replace(' ', '') for c in ln.split('|')[1:]]
        out.append((cells + ['', '', ''])[:3])
    return out


def check_three(data, full):
    print('== check 3: R with a response, 5,000 studies, against every number that the output'
          ' of T-4217 prints for the same seeds')
    if not full:
        print('   not made: it needs the seeds of the plan, 2,000 studies of R without a'
              ' response and 5,000 with the silence at 10% and with the exchange')
        return None
    ok_all = True
    nulls = data[('R', None)]
    for rname in ('silence10', 'exchange'):
        kept = kept_bench(RESP_TEXT[rname])
        if kept is None or len(kept) != 16:
            print('   %s: no kept block' % RESP_TEXT[rname])
            ok_all = False
            continue
        results = data[('R', rname)]
        n = len(results)
        print('   %s; cells: found at p <= .05 with its limits | found at a true 5%% | mean score'
              % RESP_TEXT[rname])
        for (label, name, has_true, sc), want in zip(BENCH_LINES, kept):
            k = sum(found05(results, name))
            lo, hi = wilson(k, n)
            mine = ['%.1f(%.1f-%.1f)' % (pct(k, n), 100 * lo, 100 * hi), '', '']
            if LINE[name][2] != 'rule':
                ft = found_true(results, name, cutoff(nulls, name))
                mine[1] = '-' if ft is None else '%.1f' % pct(sum(ft), n)
            if sc is not None:
                mine[2] = '%+.4f' % mean(results, sc)
            ok = mine == want
            ok_all = ok_all and ok
            print('      %-17s here %-17s %5s %8s   kept %-17s %5s %8s   %s'
                  % (label, mine[0], mine[1], mine[2], want[0], want[1], want[2],
                     'the same' if ok else 'DIFFERENT'))
    print('   check 3 %s' % ('came out' if ok_all else 'DID NOT COME OUT'))
    return ok_all


# ---------------------------------------------------------------- verdicts
def share_true(data, wname, rname, name):
    """Per cent found at a true 5%, None without a cell or a cut-off."""
    cell = data.get((wname, rname))
    if cell is None or (wname, None) not in data:
        return None
    ft = found_true(cell, name, cutoff(data[(wname, None)], name))
    return None if ft is None else pct(sum(ft), len(cell))


def fmt(v):
    return 'not a number' if v is None else '%.2f%%' % v


def verdicts(data):
    print('== the expectations of the plan, by its rules')
    print('   ("found" as a page would call it in 1, 2 and 6, at a true 5% in 3 to 5; "differs"'
          ' by the count study by study; a missing number counts against)')

    def have(worlds, resps):
        return all((w, r) in data for w in worlds for r in resps + [None])

    def direction(n, worlds, comps, title):
        """Expectations 1, 2 and 6: fewer found at the low end, more at the high end."""
        if not have(['U'] + worlds, ['silence5']):
            print('   %s: NOT JUDGED, cells not run' % n)
            return None
        ok = True
        parts = []
        for w in worlds:
            want = -1 if w.startswith(('M-', 'Q-')) else 1
            for c in comps:
                kh, ku, g, l, differ, side = against_u(data, w, 'silence5', c, 'p')
                good = side == want
                ok = ok and good
                parts.append('%s %s %d against %d, gained %d lost %d: %s%s'
                             % (w, c, kh, ku, g, l,
                                'differs, ' + ('more' if side > 0 else 'fewer') if differ
                                else 'does not differ', '' if good else ' (AGAINST)'))
        print('   %s. %s: %s' % (n, title, 'COMES OUT' if ok else 'DOES NOT COME OUT'))
        for p in parts:
            print('        ' + p)
        return ok

    four = ['A', 'B', 'C', 'F score of A']
    direction('1', ['M-', 'M+'], four,
              'silence at 5% in `minute`, A, B, C and F for A: fewer found at the low end, more'
              ' at the high end, all eight differ')
    direction('2', ['Q-', 'Q+'], ['C'],
              'silence at 5% in `quarter`, C: fewer found at the low end, more at the high end,'
              ' both differ')

    # 3
    ends = ['M-', 'M+', 'Q-', 'Q+']
    resps = ['silence10', 'silence5', 'exchange']
    if not have(['U'] + ends, resps):
        print('   3: NOT JUDGED, cells not run')
    else:
        bad = []
        for w in ends:
            for rn in resps:
                for c in ('E', 'G', 'F score of E', 'F score of E2'):
                    got = against_u(data, w, rn, c, 'true')
                    if got is None:
                        bad.append('%s, %s, %s: no cut-off' % (w, RESP_TEXT[rn], c))
                    elif got[4]:
                        bad.append('%s, %s, %s: %d against %d, gained %d lost %d'
                                   % (w, RESP_TEXT[rn], c, got[0], got[1], got[2], got[3]))
        print('   3a. E, G, F for E and F for E2 do not differ from U at a true 5%%, 48 pairs:'
              ' %s; %d of 48 differ or have no number' % ('COMES OUT' if not bad else
                                                          'DOES NOT COME OUT', len(bad)))
        for b in bad:
            print('        ' + b)
        badd = []
        rows = []
        for w in ends:
            want = -1 if w.endswith('-') else 1
            for rn in resps:
                got = against_u(data, w, rn, 'D', 'true')
                if got is None:
                    badd.append('%s, %s: no cut-off' % (w, RESP_TEXT[rn]))
                    continue
                kh, ku, g, l, differ, side = got
                n = len(data[(w, rn)])
                pts = 100 * (kh - ku) / n
                wrong = abs(pts) >= 5 or (differ and side != want)
                rows.append('%s, %s: %d against %d, %+.2f points, gained %d lost %d, %s%s'
                            % (w, RESP_TEXT[rn], kh, ku, pts, g, l,
                               'differs, ' + ('more' if side > 0 else 'fewer') if differ
                               else 'does not differ', ' (AGAINST)' if wrong else ''))
                if wrong:
                    badd.append(rows[-1])
        print('   3b. D differs by less than 5 points in each of its 12, and where it differs,'
              ' with more found after a busy state: %s; %d of 12 against'
              % ('COMES OUT' if not badd else 'DOES NOT COME OUT', len(badd)))
        for r in rows:
            print('        ' + r)
        print('   3: %s' % ('COMES OUT' if not bad and not badd else 'DOES NOT COME OUT'))

    # 4
    if not have(list(WORLD_NAMES), resps):
        print('   4: NOT JUDGED, cells not run')
        print('   5: NOT JUDGED, cells not run')
    else:
        gs = share_true(data, 'R', 'silence10', 'G')
        ge = share_true(data, 'R', 'exchange', 'G')
        a = gs is not None and 80 <= gs <= 92
        b = ge is not None and ge <= 7
        rows, c = [], True
        for w in WORLD_NAMES:
            for rn in ('silence5', 'silence10'):
                g, d = share_true(data, w, rn, 'G'), share_true(data, w, rn, 'D')
                good = g is not None and d is not None and g > d
                c = c and good
                rows.append('%s, %s: G %s, D %s%s' % (w, RESP_TEXT[rn], fmt(g), fmt(d),
                                                      '' if good else ' (AGAINST)'))
        print('   4. G at a true 5%%: %s' % ('COMES OUT' if a and b and c else 'DOES NOT COME OUT'))
        print('        in R it finds the silence at 10%% in %s, expected 80 to 92%%: %s'
              % (fmt(gs), 'so' if a else 'NOT SO'))
        print('        in R it finds the exchange in %s, expected no more than 7%%: %s'
              % (fmt(ge), 'so' if b else 'NOT SO'))
        print('        in every world it finds a silence more often than D does: %s'
              % ('so' if c else 'NOT SO'))
        for r in rows:
            print('          ' + r)
        rows, ok = [], True
        for w in WORLD_NAMES:
            e = share_true(data, w, 'exchange', 'E')
            d = share_true(data, w, 'exchange', 'D')
            f = share_true(data, w, 'exchange', 'F score of E')
            good = None not in (e, d, f) and d > e and f > e
            ok = ok and good
            rows.append('%s: D %s, F for E %s, E %s%s' % (w, fmt(d), fmt(f), fmt(e),
                                                          '' if good else ' (AGAINST)'))
        print('   5. With an exchange, D and F for the score of E each find more than E in every'
              ' world, at a true 5%%: %s' % ('COMES OUT' if ok else 'DOES NOT COME OUT'))
        for r in rows:
            print('        ' + r)

    # 6
    ok6 = direction('6a', ['M-1', 'M+1'], four,
                    'silence at 5% at strength -1 and +1, A, B, C and F for A: the directions'
                    ' of 1, all eight differ')
    if ok6 is not None and have(['U', 'M-', 'M+'], ['silence5']):
        rows, further = [], True
        for far, near in (('M-1', 'M-'), ('M+1', 'M+')):
            for c in four:
                gf = against_u(data, far, 'silence5', c, 'p')
                gn = against_u(data, near, 'silence5', c, 'p')
                df, dn = gf[0] - gf[1], gn[0] - gn[1]
                good = abs(df) > abs(dn) and (df > 0) == (far == 'M+1')
                further = further and good
                rows.append('%s %s: %+d studies against U, at the fitted end %s %+d%s'
                            % (far, c, df, near, dn, '' if good else ' (AGAINST)'))
        print('   6b. further out, read as a larger difference from U in studies found than at'
              ' the fitted end of the same side: %s' % ('COMES OUT' if further else
                                                        'DOES NOT COME OUT'))
        for r in rows:
            print('        ' + r)
        print('   6: %s' % ('COMES OUT' if ok6 and further else 'DOES NOT COME OUT'))
    elif ok6 is not None:
        print('   6b: NOT JUDGED, the fitted cells of `minute` were not run')


# --------------------------------------------------------- beside the plan
def word(differ, side):
    return ('DIFFER, ' + ('more' if side > 0 else 'fewer')) if differ else 'no difference'


def one_cutoff(data):
    """No rule of the plan.  The pairs of expectation 3 read again with one
    cut-off in both worlds, to show what the steps of a cut-off do."""
    ends = [w for w in ('M-', 'M+', 'Q-', 'Q+') if (w, None) in data]
    resps = [rn for rn in ('silence10', 'silence5', 'exchange') if ('U', rn) in data]
    if ('U', None) not in data or not ends or not resps:
        return
    print('== beside the plan, and no rule of it: the pairs of expectation 3 with one cut-off in'
          ' both worlds')
    print('   A band of 200 sets gives p in steps of 2/201, and one step holds about 1% of the'
          ' studies without a response.')
    print('   So "the largest p at which at most 5% are found" holds 3.9 to 5.0% of them, another'
          ' share in each world.')
    print('   Here the world and U are both read at the smaller of their two cut-offs. The'
          ' verdicts above do not use this.')
    print('   The last column is the same pair at p <= .05, which is one cut-off too.')
    print('   %-4s %-15s %-14s %-18s %-18s %-18s %6s %6s %7s %6s %-15s %-15s %s'
          % ('', '', '', 'own cut-off here', 'own cut-off in U', 'one cut-off', 'here', 'in U',
             'gained', 'lost', 'one cut-off', 'by the plan', 'at p <= .05'))
    total = by_plan = by_one = by_p = 0
    for w in ends:
        for rn in resps:
            if (w, rn) not in data:
                continue
            for name in ('D', 'E', 'G', 'F score of E', 'F score of E2'):
                idx = LINE[name][1]
                nw, nu = data[(w, None)], data[('U', None)]
                cw, cu = cutoff(nw, name), cutoff(nu, name)
                if cw is None or cu is None:
                    continue
                one = min(cw, cu)
                kh, ku, g, l, differ, side = pairs_count(
                    found_true(data[(w, rn)], name, one), found_true(data[('U', rn)], name, one))
                plan = against_u(data, w, rn, name, 'true')
                atp = against_u(data, w, rn, name, 'p')
                total += 1
                by_plan += plan[4]
                by_one += differ
                by_p += atp[4]
                print('   %-4s %-15s %-14s %-18s %-18s %-18s %6d %6d %7d %6d %-15s %-15s %s'
                      % (w, RESP_TEXT[rn], name,
                         'm <= %d, %d/%d' % (cw, sum(1 for r in nw if r[idx] <= cw), len(nw)),
                         'm <= %d, %d/%d' % (cu, sum(1 for r in nu if r[idx] <= cu), len(nu)),
                         'm <= %d, %d and %d' % (one, sum(1 for r in nw if r[idx] <= one),
                                                 sum(1 for r in nu if r[idx] <= one)),
                         kh, ku, g, l, word(differ, side), word(plan[4], plan[5]),
                         word(atp[4], atp[5])))
    print('   of %d pairs, %d differ by the rule of the plan, %d with one cut-off and %d at'
          ' p <= .05' % (total, by_plan, by_one, by_p))


def probe_g(S, base0, base1, nstud):
    """No rule of the plan.  What the moments of G are, and how far a silence
    moves the sets of B and of G beside the score."""
    own, near, ncand, alone = [], [], [], 0
    for r in S.brecs:
        x = S.rx.get(r.name)
        if x is None:
            continue
        for i in r.iA:
            cand = [j for j in x.secsteps if x.X12[j] == x.X12[i]]
            own.append(sum(1 for j in cand if j == i) / len(cand))
            near.append(sum(1 for j in cand if abs(j - i) <= 12) / len(cand))
            ncand.append(len(cand))
            alone += all(j == i for j in cand)
    n = len(own)
    print('== a probe beside the plan, and no rule of it: the moments that G compares with')
    print('   On the tables as they are, every bout in its own recording: %d beginnings with a'
          ' listener.' % n)
    print('   Of the whole seconds that G may draw for a beginning, %.1f%% on average lie in the'
          ' onset step itself' % (100 * sum(own) / n))
    print('   and %.1f%% within 12 steps of it, where the minute after overlaps the 65 s that a'
          ' response changes.' % (100 * sum(near) / n))
    print('   The median beginning has %d seconds to draw from, of 174 or 414. For %d beginnings'
          ' every one lies in the onset step.' % (sorted(ncand)[n // 2], alone))
    print('   Means of %d studies a line, the same seeds from %d with and without the response,'
          ' in units of the score of A:' % (nstud, base1))
    print('   %-4s %-15s %9s   %-22s %-22s' % ('', '', 'score', 'B: its sets, their sd',
                                             'G: its sets, their sd'))
    for wname, world in (('R', ('R', None, None)), ('U', ('state', 'minute', 0.0))):
        rows = []
        for rname, resp, base in (('none', None, base1), ('silence10', ('silence', 0.10), base1)):
            acc = [0.0] * 5
            for k in range(nstud):
                a_sum, nA, setsB, setsG = study(S, base + k, world, resp, probe=True)
                d = 12 * nA
                mb, mg = sum(setsB) / NSETS, sum(setsG) / NSETS
                acc[0] += a_sum / d
                acc[1] += mb / d
                acc[2] += math.sqrt(sum((v - mb) ** 2 for v in setsB) / NSETS) / d
                acc[3] += mg / d
                acc[4] += math.sqrt(sum((v - mg) ** 2 for v in setsG) / NSETS) / d
            acc = [v / nstud for v in acc]
            rows.append(acc)
            print('   %-4s %-15s %+9.4f   %+.4f  %.4f        %+.4f  %.4f'
                  % (wname, 'no response' if resp is None else RESP_TEXT[rname], acc[0], acc[1],
                     acc[2], acc[3], acc[4]))
        ds, db, dg = (rows[1][k] - rows[0][k] for k in (0, 1, 3))
        print('   %-4s the silence moves the score by %+.4f, the sets of B by %+.4f (%.0f%% of'
              ' it) and the sets of G by %+.4f (%.0f%% of it)'
              % (wname, ds, db, 100 * db / ds, dg, 100 * dg / ds))
    sys.stdout.flush()


# ------------------------------------------------------------------ running
_S = None


def _init():
    global _S
    _S = Set()


def _run(task):
    world, resp, seed = task
    return study(_S, seed, world, resp)


def main():
    ap = argparse.ArgumentParser(description='Second count of T-5027.')
    ap.add_argument('--plan-seeds', action='store_true')
    ap.add_argument('--jobs', type=int, default=8)
    ap.add_argument('--worlds', default=','.join(WORLD_NAMES))
    ap.add_argument('--responses', default='silence10,silence5,exchange')
    ap.add_argument('--null', type=int, default=2000)
    ap.add_argument('--planted', type=int, default=5000)
    ap.add_argument('--dump', default=None)
    ap.add_argument('--probe', type=int, default=0)
    a = ap.parse_args()
    worlds = [w for w in a.worlds.split(',') if w]
    resps = [r for r in a.responses.split(',') if r]
    if any(w not in WORLD_NAMES for w in worlds) or any(r not in RESPONSES for r in resps):
        sys.exit('Unknown world or response. Nothing was run.')
    worlds = [w for w in WORLD_NAMES if w in worlds]
    resps = [r for r in ('silence10', 'silence5', 'exchange') if r in resps]
    verify()
    same_as_library()
    S = Set()
    print('Second count of experiments/onset-planted-state/plan.md (T-5027)')
    print('seeds: %s; worlds %s; responses %s; %d studies without a response and %d with one'
          ' in a cell' % ('those of the plan' if a.plan_seeds else
                          'of this program (500,000 onward and 600,000 onward)',
                          ' '.join(worlds), ' '.join(resps) or 'none', a.null, a.planted))
    print('test set: %d recordings with a bout in groups of %s; %d of them with a listener;'
          ' %d weeks hold a recording with a listener'
          % (len(S.brecs), ', '.join(str(len(g)) for g in S.groups), len(S.rx), len(S.lweeks)))
    ok1 = check_one(S)
    if not ok1:
        sys.exit(1)
    lines, betas = measure(S)
    print('== the fitted strengths, on the tables as they are')
    for ln in lines:
        print(ln)
    ok_fit = True
    for w in ('M-', 'M+', 'Q-', 'Q+'):
        same = '%+.3f' % betas[w] == PLAN_STRENGTHS[w]
        ok_fit = ok_fit and same
        print('   %-3s %+.3f   the plan prints %s: %s'
              % (w, betas[w], PLAN_STRENGTHS[w], 'the same' if same else 'DIFFERENT'))
    sys.stdout.flush()
    wdef = {'R': ('R', None, None), 'U': ('state', 'minute', 0.0),
            'M-': ('state', 'minute', betas['M-']), 'M+': ('state', 'minute', betas['M+']),
            'Q-': ('state', 'quarter', betas['Q-']), 'Q+': ('state', 'quarter', betas['Q+']),
            'M-1': ('state', 'minute', -1.0), 'M+1': ('state', 'minute', 1.0)}
    wtext = {'R': 'Moved bouts at their own times.',
             'U': 'A new time for every beginning, every second as likely as any other.',
             'M-': '`minute`, low end, strength %+.3f.' % betas['M-'],
             'M+': '`minute`, high end, strength %+.3f.' % betas['M+'],
             'Q-': '`quarter`, low end, strength %+.3f.' % betas['Q-'],
             'Q+': '`quarter`, high end, strength %+.3f.' % betas['Q+'],
             'M-1': '`minute`, strength -1.', 'M+1': '`minute`, strength +1.'}
    base0, base1 = (0, 10_000) if a.plan_seeds else (500_000, 600_000)
    if a.probe:
        probe_g(S, base0, base1, a.probe)
        return
    seeds0 = [base0 + k for k in range(a.null)]
    seeds1 = [base1 + k for k in range(a.planted)]
    data = {}
    t0 = time.time()
    with Pool(a.jobs, initializer=_init) as pool:
        for w in worlds:
            data[(w, None)] = pool.map(_run, [(wdef[w], None, s) for s in seeds0], chunksize=10)
            report_null(w, wtext[w], data[(w, None)], seeds0)
            print('%s without a response done at %.0f s' % (w, time.time() - t0), file=sys.stderr)
        for rn in resps:
            for w in worlds:
                data[(w, rn)] = pool.map(_run, [(wdef[w], RESPONSES[rn], s) for s in seeds1],
                                         chunksize=10)
                report_planted(w, rn, data[(w, rn)], data[(w, None)], seeds1)
                if w in STATE_WORLDS and ('U', rn) in data:
                    report_against_u(data, w, rn)
                print('%s %s done at %.0f s' % (w, rn, time.time() - t0), file=sys.stderr)
                sys.stderr.flush()
    print('== the checks that stop the program')
    print('   check 1 came out (above)')
    full2 = a.plan_seeds and a.null == 2000
    ok2 = check_two(data, betas, full2)
    full3 = (full2 and a.planted == 5000 and ('R', 'silence10') in data
             and ('R', 'exchange') in data)
    ok3 = check_three(data, full3)
    print('   the four fitted strengths %s' % ('are those of the plan' if ok_fit
                                               else 'ARE NOT those of the plan'))
    verdicts(data)
    one_cutoff(data)
    if a.dump:
        with open(a.dump, 'w') as f:
            json.dump({'%s|%s' % (w, rn or 'none'): cell for (w, rn), cell in data.items()}, f)
    if ok2 is False or ok3 is False or not ok_fit:
        print('A check did not come out. By the plan no table is to be published from this run.')
        sys.exit(1)


if __name__ == '__main__':
    main()
