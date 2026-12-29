#!/usr/bin/env python3
"""Second count of experiments/onset-shared-state/plan.md.

Written from the text of that plan, the text of experiments/onset-bench/plan.md
and the nine tables only, by a second agent of the same model as the first
program (Claude Code, Fable 5.2).  No person recounted.  The first program
(tools/onset_bench.py, experiments/onset-shared-state/state.py), its tests and
every output of it were not opened.  The loader, the tables of one listener and
the two ranges of weeks are taken from the second program of the earlier plan,
experiments/onset-bench/recount.py; everything of this plan is written here.

    python3 -I experiments/onset-shared-state/recount.py asis
    python3 -I experiments/onset-shared-state/recount.py measure
    python3 -I experiments/onset-shared-state/recount.py cells          # test set
    python3 -I experiments/onset-shared-state/recount.py cells dev

Standard library only.  The studies use seeds from 500,000 upward, not the
seeds of the plan, so that agreement with the first program is statistical.
The draws of weeks of a range are those of the plan (random.Random(0)).
RECOUNT_PROCS sets the number of processes; the output does not depend on it.
RECOUNT_STUDIES sets the studies of a cell (2,000 unless given).
"""
import bisect
import csv
import hashlib
import importlib.util
import itertools
import math
import os
import random
import sys
import time
from multiprocessing import Pool

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
TABLES = os.path.join(ROOT, 'experiments', 'slow-listeners')


def _earlier():
    path = os.path.join(ROOT, 'experiments', 'onset-bench', 'recount.py')
    spec = importlib.util.spec_from_file_location('onset_bench_recount', path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules['onset_bench_recount'] = mod
    spec.loader.exec_module(mod)
    mod.TABLES = TABLES
    mod.PLAN_SEEDS = True          # Random(0) for the draws of weeks
    return mod


rc = _earlier()
SETS = rc.SETS
NSETS = 200
FIRST_SEED = 500_000
PARTS = ('noise', 'company', 'hour', 'day')
SETNAME = {'test': 'test set (2022 with 2024)', 'dev': 'development set (2023)'}


def verify():
    """Stop unless all nine tables are the files of the plan."""
    for name, want in sorted(rc.SHA.items()):
        with open(os.path.join(TABLES, name), 'rb') as f:
            if hashlib.sha256(f.read()).hexdigest() != want:
                sys.exit('%s is not the file of the plan. Nothing was run.' % name)


# ------------------------------------------------------ tables of a recording
class RX:
    """Sums over the listeners of one recording, by step."""
    __slots__ = ('name', 'length', 'nL', 'n', 'SA', 'GN', 'GK', 'SE', 'SE2',
                 'NE2', 'ACT', 'X12', 'X3', 'X24', 'SW4', 'SB4', 'cB', 'cAc',
                 'lis', 'secsteps', 'c12', 'c3', 'bucket', 'tilts')

    def __init__(self, r):
        lis = r.lis
        self.name, self.length, self.lis = r.name, r.length, lis
        self.nL = len(lis)
        n = self.n = lis[0].n
        assert all(L.n == n for L in lis), r.name
        self.secsteps = [round(u / 5) for u in range(60, r.length - 60 + 1)]
        assert self.secsteps[0] >= 12 and self.secsteps[-1] <= n - 12, r.name
        z = [0] * (n + 1)
        SA, GN, GK, SE, SE2, NE2 = z[:], z[:], z[:], z[:], z[:], z[:]
        ACT, X12, X3, X24, SW4, SB4 = z[:], z[:], z[:], z[:], z[:], z[:]
        for L in lis:
            P, Q = L.P, L.Q
            for i in range(12, n - 11):
                SA[i] += L.dA[i]
                X24[i] += P[i + 12] - P[i - 12]
            for i in range(3, n - 2):
                if L.gate[i]:
                    GN[i] += 1
                    GK[i] += L.out[i]
            for i in range(25, n - 12):
                SE[i] += L.ev[i]
                if Q[i] >= 30:
                    SE2[i] += L.ev[i]
                    NE2[i] += 1
            for i in range(n):
                ACT[i] += P[i + 1] - P[i]
            for i in range(12, n + 1):
                X12[i] += P[i] - P[i - 12]
            for i in range(3, n + 1):
                X3[i] += P[i] - P[i - 3]
            for k in range(n + 1):
                SW4[k] += L.W4[k]
            for f in range(4, n + 1):
                SB4[f] += Q[f] - Q[f - 4]
        self.SA, self.GN, self.GK, self.SE, self.SE2, self.NE2 = SA, GN, GK, SE, SE2, NE2
        self.ACT, self.X12, self.X3, self.X24, self.SW4, self.SB4 = ACT, X12, X3, X24, SW4, SB4
        self.cB = sum(L.cB for L in lis)
        self.cAc = {}
        ns = len(self.secsteps)
        self.c12 = sum(X12[j] for j in self.secsteps) / ns     # summed over listeners
        self.c3 = sum(X3[j] for j in self.secsteps) / ns
        self.bucket = {}                       # G: k -> score of A at each second with that k
        for j in self.secsteps:
            self.bucket.setdefault(X12[j], []).append(SA[j])
        self.tilts = {}

    def cA(self, g100):
        v = self.cAc.get(g100)
        if v is None:
            v = self.cAc[g100] = sum(L.cA(g100) for L in self.lis)
        return v

    def z(self, window):
        """(sum of active steps of the window by step, its number of steps x listeners)."""
        if window == 'minute':
            return self.X12, 12 * self.nL
        if window == 'quarter':
            return self.X3, 3 * self.nL
        if window == 'around':
            return self.X24, 24 * self.nL
        raise ValueError(window)

    def weights(self, window, beta):
        t, den = self.z(window)
        return [math.exp(beta * t[j] / den) for j in self.secsteps]

    def tilt(self, window, beta):
        key = (window, beta)
        c = self.tilts.get(key)
        if c is None:
            c = self.tilts[key] = list(itertools.accumulate(self.weights(window, beta)))
        return c


def c_steps(b, g):
    """The two steps of comparison C and the gap in hundredths with the 2.7 s."""
    return math.ceil((b + g + 2.7) / 5), math.floor(b / 5), rc.gap100(g)


def profile2(placed, length):
    """Beginnings of bouts (begin, end, gap) laid on a recording of this length,
    in the order of begin; two with the same begin stay in the order given.
    Returns (begs, iA, iE)."""
    if len(placed) == 1:
        bs = placed
    else:
        bs = sorted(placed, key=lambda t: t[0])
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


# ------------------------------------------------------------------ the set
class Set:
    def __init__(self, setname):
        verify()
        self.setname = setname
        W = self.W = rc.World(setname)
        recs = W.recs
        self.noise = {}
        for year in SETS[setname]:
            with open(os.path.join(TABLES, '%d-recordings.csv' % year), newline='') as f:
                for row in csv.DictReader(f):
                    self.noise[row['recording']] = row['noise']
        # recordings with a bout, numbered in the order of (group, name)
        self.brecs = []
        self.bidx = {}
        for g in W.groups:
            for nm in g:
                self.bidx[nm] = len(self.brecs)
                self.brecs.append(recs[nm])
        for r in self.brecs:
            assert r.length in (293, 533)
        self.cinfo = [[c_steps(b, g) for (b, e, g) in r.begs] for r in self.brecs]
        # rings: for each kind the lists to shuffle, in the order of the plan
        self.rings = {'group': [[self.bidx[nm] for nm in g] for g in W.groups]}
        for kind in PARTS:
            self.rings[kind] = []
            for g in W.groups:
                for part in self.parts(kind, g):
                    self.rings[kind].append([self.bidx[nm] for nm in sorted(part)])
        self.ring_of = {}
        for kind, rings in self.rings.items():
            ro = [None] * len(self.brecs)
            for ri, ring in enumerate(rings):
                for idx in ring:
                    assert ro[idx] is None
                    ro[idx] = ri
            assert None not in ro
            self.ring_of[kind] = ro
        # listeners
        self.rx = {r.name: RX(r) for r in recs.values() if r.lis and r.name in self.bidx}
        self.lweeks = W.lweeks
        self.by_week = {w: [(self.rx.get(nm), self.bidx.get(nm, -1)) for nm in names]
                        for w, names in W.by_week.items()}

    def parts(self, kind, group):
        """The parts of one group (names sorted), in their order."""
        recs = self.W.recs
        if kind == 'noise':
            order = sorted(group, key=lambda nm: (float(self.noise[nm]), nm))
            n = len(order)
            out = [[], [], []]
            for k, nm in enumerate(order):
                out[(3 * k) // n].append(nm)
            return out
        if kind == 'company':
            out = [[], [], [], []]
            for nm in group:
                out[min(len(recs[nm].lis), 3)].append(nm)
            return out
        if kind == 'hour':
            out = [[], [], [], []]
            for nm in group:
                out[int(nm.split('.')[1][9:11]) // 6].append(nm)
            return out
        if kind == 'day':
            d = {}
            for nm in group:
                d.setdefault(nm.split('.')[1][0:8], []).append(nm)
            return [d[k] for k in sorted(d)]
        raise ValueError(kind)


# ---------------------------------------------------------------- p-values
def range_simple(rows):
    """rows: per-week sums of a score whose sign is the sign of the sum.
    Returns p and the draws at or above 0."""
    n = len(rows)
    if n == 0:
        return 1.0, 0
    get = rows.__getitem__
    le = ge = 0
    for d in rc.boot_draws(n):
        s = sum(map(get, d))
        if s <= 0:
            le += 1
        if s >= 0:
            ge += 1
    return min(1.0, 2 * min(le, ge) / 1000), ge


def range_c(rows):
    """rows: per-week (A, B, cA, cB).  The score is <= 0 where A*cB <= B*cA."""
    n = len(rows)
    if n == 0:
        return 1.0, 0
    ga = [r[0] for r in rows].__getitem__
    gb = [r[1] for r in rows].__getitem__
    gca = [r[2] for r in rows].__getitem__
    gcb = [r[3] for r in rows].__getitem__
    le = ge = 0
    for d in rc.boot_draws(n):
        x = sum(map(ga, d)) * sum(map(gcb, d))
        y = sum(map(gb, d)) * sum(map(gca, d))
        if x <= y:
            le += 1
        if x >= y:
            ge += 1
    return min(1.0, 2 * min(le, ge) / 1000), ge


def band(score, sets):
    """p with the score as one more set, p as the earlier plan counted it.
    A set without a case counts on both sides."""
    if score is None:
        return 1.0, 1.0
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
    m = min(le, ge)
    return min(1.0, 2 * (m + 1) / (len(sets) + 1)), min(1.0, 2 * m / len(sets))


def mean_sets(sets):
    v = [s for s in sets if s is not None]
    return sum(v) / len(v) if v else None


# ------------------------------------------------------------------ scoring
def score_units(units):
    """units: (pos, rx, begs, iA, iE, cinfo).  Returns per-week sums and totals."""
    wk = {}
    tot = [0, 0, 0.0, 0.0, 0]      # D listeners, D with the outcome, excess 12, excess 3, beginnings
    for (pos, x, begs, iA, iE, cinfo) in units:
        if not begs:
            continue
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
    nA = sum(r[1] for r in rA)
    res['A_cases'], res['A_weeks'] = nA, len(rA)
    res['A_sum'] = sum(r[0] for r in rA)
    res['A_score'] = res['A_sum'] / (12 * nA) if nA else None
    res['pA'] = range_simple([r[0] for r in rA])[0]
    sA, sB = sum(r[2] for r in rA), sum(r[3] for r in rA)
    scA, scB = sum(r[4] for r in rA), sum(r[5] for r in rA)
    res['C_score'] = (sA / sB) / (scA / scB) - 1 if sB and scA and scB else None
    pC, ge = range_c([(r[2], r[3], r[4], r[5]) for r in rA])
    res['pC'] = pC
    res['C_rule'] = bool(res['C_score'] is not None and ge <= 25 and res['C_score'] <= -0.094)
    res['D_n'] = tot[0]
    res['D_score'] = tot[1] / tot[0] if tot[0] else None
    rE = [r for r in rows if r[7] > 0]
    nE = sum(r[7] for r in rE)
    res['E_cases'], res['E_weeks'] = nE, len(rE)
    res['E_sum'] = sum(r[6] for r in rE)
    res['E_score'] = res['E_sum'] / (12 * nE) if nE else None
    res['pE'] = range_simple([r[6] for r in rE])[0]
    rE2 = [r for r in rows if r[9] > 0]
    nE2 = sum(r[9] for r in rE2)
    res['E2_cases'] = nE2
    res['E2_sum'] = sum(r[8] for r in rE2)
    res['E2_score'] = res['E2_sum'] / (12 * nE2) if nE2 else None
    res['pE2'] = range_simple([r[8] for r in rE2])[0]
    res['ex12'] = tot[2] / (12 * nA) if nA else None
    res['ex3'] = tot[3] / (3 * nA) if nA else None
    res['beginnings'] = tot[4]
    return res


# ------------------------------------------------------------------ as is
def as_is(S, own_profile):
    """The tables as they are.  own_profile: the beginnings by profile2 of this
    file, else those of the earlier second program."""
    recs = S.W.recs
    weeks = sorted({r.week for r in recs.values()})
    pos_of = {w: k for k, w in enumerate(weeks)}
    units = []
    nbeg = nE_all = nE_case = 0
    for idx, r in enumerate(S.brecs):
        if own_profile:
            begs, iA, iE = profile2(list(r.bouts), r.length)
            cinfo = [c_steps(b, g) for (b, e, g) in begs]
        else:
            begs, iA, iE, cinfo = r.begs, r.iA, r.iE, S.cinfo[idx]
        nbeg += len(begs)
        nE_all += len(iE)
        x = S.rx.get(r.name)
        if x is not None:
            nE_case += len(iE)
            units.append((pos_of[r.week], x, begs, iA, iE, cinfo))
    wk, tot = score_units(units)
    res = summarize(wk, tot)
    res['beginnings_all'] = nbeg
    res['E_beginnings_all'] = nE_all
    res['E_beginnings_with_case'] = nE_case
    return res


def cmd_asis():
    want = ('test set, the first failing check of the plan: A 1,047 cases at 512 beginnings in '
            '54 weeks, -0.010; C -0.103; D 275 listeners, 0.713; E 611 cases at 246 beginnings '
            'in 47 weeks, -0.0124; E2 514 cases, -0.0292')
    print('== asis: the tables as they are, every bout in its own recording')
    print('   expected by the plan for the ' + want)
    ok = True
    for setname in ('test', 'dev'):
        S = Set(setname)
        for own in (False, True):
            r = as_is(S, own)
            print('   %s, beginnings by %s' % (SETNAME[setname], 'the rules written in this file'
                                                if own else 'the earlier second program'))
            print('      A  %d cases at %d beginnings (%d of them with a listener) in %d weeks, '
                  'score %+.4f, p %.3f' % (r['A_cases'], r['beginnings_all'], r['beginnings'],
                                           r['A_weeks'], r['A_score'], r['pA']))
            print('      C  %+.4f, p %.3f, rule "a drop is seen": %s'
                  % (r['C_score'], r['pC'], 'yes' if r['C_rule'] else 'no'))
            print('      D  %d listeners, %.4f' % (r['D_n'], r['D_score']))
            print('      E  %d cases at %d beginnings in %d weeks, score %+.4f, p %.3f'
                  % (r['E_cases'], r['E_beginnings_with_case'], r['E_weeks'], r['E_score'], r['pE']))
            print('      E2 %d cases, score %+.4f, p %.3f' % (r['E2_cases'], r['E2_score'], r['pE2']))
            if setname == 'test':
                got = (r['A_cases'], r['beginnings_all'], r['A_weeks'], round(r['A_score'], 3),
                       round(r['C_score'], 3), r['D_n'], round(r['D_score'], 3), r['E_cases'],
                       r['E_beginnings_with_case'], r['E_weeks'], round(r['E_score'], 4),
                       r['E2_cases'], round(r['E2_score'], 4))
                if got != (1047, 512, 54, -0.010, -0.103, 275, 0.713, 611, 246, 47, -0.0124,
                           514, -0.0292):
                    ok = False
    print('   the first check %s' % ('came out' if ok else 'DID NOT COME OUT'))
    if not ok:
        sys.exit(1)


# ---------------------------------------------------------------- measure
def measure(setname):
    S = Set(setname)
    print('== measure: %s, the tables as they are, every bout in its own recording'
          % SETNAME[setname])
    per_week = {}
    recs_used = []                      # (rx, number of beginnings)
    for r in S.brecs:
        x = S.rx.get(r.name)
        if x is None or not r.begs:
            continue
        recs_used.append((x, len(r.begs)))
        ns = len(x.secsteps)
        cstep = [sum(x.ACT[j - k] for j in x.secsteps) / ns for k in range(1, 13)]
        acc = per_week.setdefault(r.week, [0.0, 0.0, 0] + [0.0] * 12 + [0] * 12 + [0.0] * 12)
        for i in r.iA:
            acc[0] += x.X12[i] - x.c12
            acc[1] += x.X3[i] - x.c3
            acc[2] += x.nL
            for k in range(1, 13):
                acc[2 + k] += x.ACT[i - k] - cstep[k - 1]
                acc[14 + k] += x.ACT[i - k]
                acc[26 + k] += cstep[k - 1]
    weeks = sorted(per_week)
    rows = [per_week[w] for w in weeks]
    n = len(rows)
    cases = sum(r[2] for r in rows)
    nbeg = sum(nb for (_x, nb) in recs_used)
    draws = rc.boot_draws(n)
    gcase = [r[2] for r in rows].__getitem__
    dcases = [sum(map(gcase, d)) for d in draws]

    def stat(col, per):
        v = sum(r[col] for r in rows) / (per * cases)
        g = [r[col] for r in rows].__getitem__
        ds = sorted(sum(map(g, d)) / (per * dc) for d, dc in zip(draws, dcases))
        return v, ds[25], ds[974]

    print('   %d cases at %d beginnings in %d recordings and %d weeks with a case'
          % (cases, nbeg, len(recs_used), n))
    print('   ranges: the 26th to the 975th of 1,000 draws of %d whole weeks, random.Random(0),'
          ' weeks in the order of their number' % n)
    m12 = stat(0, 12)
    m3 = stat(1, 3)
    print('   excess of the minute before   %+.4f   95%% range %+.4f to %+.4f%s'
          % (m12 + ('   (holds zero)' if m12[1] <= 0 <= m12[2] else '   (leaves out zero)',)))
    print('   excess of the quarter before  %+.4f   95%% range %+.4f to %+.4f%s'
          % (m3 + ('   (holds zero)' if m3[1] <= 0 <= m3[2] else '   (leaves out zero)',)))
    print('   the twelve single steps before the onset step i: share of cases active in the step,')
    print('   the same by chance (mean over the whole seconds of the recording), their difference'
          ' with its range')
    for k in range(12, 0, -1):
        v, lo, hi = stat(2 + k, 1)
        at = sum(r[14 + k] for r in rows) / cases
        ch = sum(r[26 + k] for r in rows) / cases
        print('      step i-%-2d  at onsets %.4f   by chance %.4f   excess %+.4f   (%+.4f to %+.4f)'
              % (k, at, ch, v, lo, hi))

    # the fitted strength
    def expect(window, beta):
        tot = 0.0
        for (x, nb) in recs_used:
            w = x.weights(window, beta)
            X12 = x.X12
            tot += nb * (sum(wi * X12[j] for wi, j in zip(w, x.secsteps)) / sum(w) - x.c12)
        return tot / (12 * cases)

    print('   fitted strength: the beta at which a window gives the excess of the minute before;')
    print('   halving -8 to +8 sixty times')
    for window in ('minute', 'quarter', 'around'):
        f_lo, f_hi = expect(window, -8.0), expect(window, 8.0)
        print('   %-7s  at beta -8 the excess is %+.4f, at beta +8 %+.4f' % (window, f_lo, f_hi))
        for label, target in (('the measured excess', m12[0]), ('the lower end', m12[1]),
                              ('the upper end', m12[2])):
            if not (f_lo <= target <= f_hi):
                print('            %-20s %+.4f  lies outside what -8 to +8 can give: no cell'
                      % (label, target))
                continue
            lo, hi = -8.0, 8.0
            for _ in range(60):
                mid = (lo + hi) / 2
                if expect(window, mid) < target:
                    lo = mid
                else:
                    hi = mid
            b = (lo + hi) / 2
            print('            %-20s %+.4f  beta* = %+.3f' % (label, target, b))


# ------------------------------------------------------------------ a study
def study(S, seed, cell):
    """cell: (kind, window, beta).  kind is 'ref', one of PARTS, or 'state'."""
    kind, window, beta = cell
    rng = random.Random(seed)
    rkind = kind if kind in PARTS else 'group'
    rings, ring_of, brecs = S.rings[rkind], S.ring_of[rkind], S.brecs
    posn = [0] * len(brecs)
    orders = []
    for ring in rings:
        o = ring[:]
        rng.shuffle(o)
        orders.append(o)
        for k, idx in enumerate(o):
            posn[idx] = k
    nw = len(S.lweeks)
    drawn = [S.lweeks[rng.randrange(nw)] for _ in range(nw)]
    seen = {}
    slots = []                              # (pos, rx, idx, m): recordings in a group, with a listener
    for pos, w in enumerate(drawn):
        m = seen.get(w, 0) + 1
        seen[w] = m
        for (x, idx) in S.by_week[w]:
            if idx >= 0:
                slots.append((pos, x, idx, m))
    units = []
    for (pos, x, idx, m) in slots:
        o = orders[ring_of[idx]]
        n = len(o)
        if m % n == 0:
            continue                        # a part of one, or m a multiple of the ring: no bouts
        d = o[(posn[idx] + m) % n]
        assert d != idx
        r = brecs[d]
        if not r.begs:
            continue
        if kind == 'state':
            cum = x.tilt(window, beta)
            last = len(cum) - 1
            total = cum[last]
            placed = []
            for (b, e, g) in r.begs:
                u = 60 + min(bisect.bisect_right(cum, rng.random() * total), last)
                placed.append((u, u + e - b, g))
            begs, iA, iE = profile2(placed, x.length)
            units.append((pos, x, begs, iA, iE, [c_steps(b, g) for (b, e, g) in begs]))
        else:
            units.append((pos, x, r.begs, r.iA, r.iE, S.cinfo[d]))
    wk, tot = score_units(units)
    res = summarize(wk, tot)
    nA = res['A_cases']

    # B and D: 200 sets of random moments, one time for each beginning
    live = [(x.length - 120, x.SA, x.GN, x.GK, len(iA)) for (pos, x, begs, iA, iE, ci) in units]
    rnd = rng.random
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
    res['pB'], res['pB_old'] = band(res['A_sum'] if nA else None, setsB)
    res['pD'], res['pD_old'] = band(res['D_score'], setsD)
    res['B_sets'] = sum(setsB) / NSETS / (12 * nA) if nA else None
    res['D_sets'] = mean_sets(setsD)
    res['rule_reaction'] = bool(res['pA'] <= 0.05 and res['pB_old'] <= 0.05)

    # F: the bouts of the whole set moved anew in the way of the reference, weeks kept
    grings, gof = S.rings['group'], S.ring_of['group']
    posn2 = [0] * len(brecs)
    setsFA, setsFE, setsFE2 = [], [], []
    for _ in range(NSETS):
        orders2 = []
        for ring in grings:
            o = ring[:]
            rng.shuffle(o)
            orders2.append(o)
            for k, idx in enumerate(o):
                posn2[idx] = k
        sa = na = se = ne = s2 = n2 = 0
        for (pos, x, idx, m) in slots:
            o = orders2[gof[idx]]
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
    res['pFA'], res['pFA_old'] = band(res['A_sum'] / nA if nA else None, setsFA)
    res['pFE'], res['pFE_old'] = band(res['E_sum'] / res['E_cases'] if res['E_cases'] else None,
                                      setsFE)
    res['pFE2'], res['pFE2_old'] = band(res['E2_sum'] / res['E2_cases'] if res['E2_cases'] else None,
                                        setsFE2)
    for key, sets in (('FA_sets', setsFA), ('FE_sets', setsFE), ('FE2_sets', setsFE2)):
        v = mean_sets(sets)
        res[key] = v / 12 if v is not None else None

    # G: the score of A at moments that the listeners left equally busy
    gl = []
    for (pos, x, begs, iA, iE, ci) in units:
        for i in iA:
            gl.append(x.bucket[x.X12[i]])
    setsG = []
    for _ in range(NSETS):
        s = 0
        for vals in gl:
            s += vals[int(rnd() * len(vals))]
        setsG.append(s)
    res['pG'], res['pG_old'] = band(res['A_sum'] if nA else None, setsG)
    res['G_sets'] = sum(setsG) / NSETS / (12 * nA) if nA else None
    return res


# ------------------------------------------------------------------ running
_S = None


def _init(setname):
    global _S
    rc.PLAN_SEEDS = True
    _S = Set(setname)


def _run(task):
    cell, seed = task
    return study(_S, seed, cell)


# name, key of p, key of the p of the earlier plan, key of the mean score, key of the mean of sets
ROWS = [('A', 'pA', None, 'A_score', None),
        ('B', 'pB', 'pB_old', 'A_score', 'B_sets'),
        ('C', 'pC', None, 'C_score', None),
        ('D', 'pD', 'pD_old', 'D_score', 'D_sets'),
        ('E', 'pE', None, 'E_score', None),
        ('E2', 'pE2', None, 'E2_score', None),
        ('F score of A', 'pFA', 'pFA_old', 'A_score', 'FA_sets'),
        ('F score of E', 'pFE', 'pFE_old', 'E_score', 'FE_sets'),
        ('F score of E2', 'pFE2', 'pFE2_old', 'E2_score', 'FE2_sets'),
        ('G', 'pG', 'pG_old', 'A_score', 'G_sets'),
        ('rule "a reaction"', 'rule_reaction', None, None, None),
        ('rule "a drop is seen"', 'C_rule', None, None, None)]


def cell_name(cell):
    kind, window, beta = cell
    if kind == 'ref':
        return 'reference'
    if kind in PARTS:
        return 'part 1 ' + kind
    if beta == 0:
        return 'part 2 beta 0'
    return 'part 2 %s %+g' % (window, beta)


def avg(results, key):
    v = [r[key] for r in results if r[key] is not None]
    return sum(v) / len(v) if v else float('nan')


def found(results, key):
    if key in ('rule_reaction', 'C_rule'):
        return sum(1 for r in results if r[key])
    return sum(1 for r in results if r[key] <= 0.05)


def report(setname, cell, results, seeds):
    n = len(results)
    print('== cells: %s, %s; %d studies, weeks redrawn, seeds %d to %d'
          % (SETNAME[setname], cell_name(cell), n, seeds[0], seeds[-1]))
    print('   mean cases of A %.1f at %.1f beginnings in %.1f weeks; cases of E %.1f, of E2 %.1f;'
          ' listeners of D %.1f' % tuple(avg(results, k) for k in
                                         ('A_cases', 'beginnings', 'A_weeks', 'E_cases',
                                          'E2_cases', 'D_n')))
    print('   excess that the world produced, mean of the studies: minute before %+.4f,'
          ' quarter before %+.4f' % (avg(results, 'ex12'), avg(results, 'ex3')))
    print('   %-22s %10s %7s %-15s %-13s %11s %12s' % ('', 'found', 'share', 'Wilson 95%',
                                                      'earlier plan', 'mean score', 'mean of sets'))
    out = {}
    for (name, key, old, sc, st) in ROWS:
        k = found(results, key)
        out[name] = k
        lo, hi = rc.wilson(k, n)
        line = '   %-22s %5d/%d %6.2f%% (%5.2f to %5.2f)' % (name, k, n, 100 * k / n,
                                                           100 * lo, 100 * hi)
        line += ' %-13s' % (('%d' % found(results, old)) if old else '')
        line += ' %11s' % (('%+.4f' % avg(results, sc)) if sc else '')
        line += ' %12s' % (('%+.4f' % avg(results, st)) if st else '')
        limit = 2.5 if key == 'C_rule' else 5.0
        if 100 * lo > limit:
            line += '   too generous'
        print(line.rstrip())
    sys.stdout.flush()
    return out


def verdicts(setname, cells, counts, n):
    print('== cells: %s; studies found of %d, and "moved" against the reference cell'
          % (SETNAME[setname], n))
    print('   (reference world for part 1, beta 0 for part 2; * = differs by more than three'
          ' standard errors; g = too generous)')
    names = [r[0] for r in ROWS]
    short = ['A', 'B', 'C', 'D', 'E', 'E2', 'F:A', 'F:E', 'F:E2', 'G', 'react', 'drop']
    print('   %-20s' % '' + ''.join('%8s' % s for s in short))
    ref = {c: None for c in cells}
    for c in cells:
        if c[0] in PARTS:
            ref[c] = ('ref', None, None)
        elif c[0] == 'state' and c[2] != 0:
            ref[c] = ('state', None, 0.0)
    for c in cells:
        line = '   %-20s' % cell_name(c)
        for name in names:
            k = counts[c][name]
            mark = ''
            lo, _hi = rc.wilson(k, n)
            if 100 * lo > (2.5 if name == 'rule "a drop is seen"' else 5.0):
                mark += 'g'
            if ref[c] is not None and ref[c] in counts:
                p1, p2 = k / n, counts[ref[c]][name] / n
                if abs(p1 - p2) > 3 * math.sqrt(p1 * (1 - p1) / n + p2 * (1 - p2) / n):
                    mark += '*'
            line += '%8s' % ('%d%s' % (k, mark))
        print(line)


def cells_for(setname):
    cells = [('ref', None, None)] + [(k, None, None) for k in PARTS] + [('state', None, 0.0)]
    cells += [('state', 'minute', 1.0), ('state', 'minute', -1.0)]
    if setname == 'test':
        cells += [('state', 'quarter', 1.0), ('state', 'quarter', -1.0),
                  ('state', 'around', 1.0), ('state', 'around', -1.0)]
    return cells


def cmd_cells(setname):
    nstud = int(os.environ.get('RECOUNT_STUDIES', '2000'))
    procs = int(os.environ.get('RECOUNT_PROCS', '6'))
    seeds = [FIRST_SEED + k for k in range(nstud)]
    cells = cells_for(setname)
    only = os.environ.get('RECOUNT_ONLY')
    if only:
        cells = [c for c in cells if cell_name(c) in only.split(',')]
    S = Set(setname)
    W = S.W
    print('== cells: %s; %d recordings with a bout in groups of %s; %d of them with a listener;'
          ' %d weeks hold a recording with a listener'
          % (SETNAME[setname], len(S.brecs), ', '.join(str(len(g)) for g in W.groups),
             len(S.rx), len(S.lweeks)))
    for kind in PARTS:
        sizes = [len(r) for r in S.rings[kind] if r]
        print('   part 1 %-8s %d parts, %d of them of one recording, the largest of %d'
              % (kind + ':', len(sizes), sum(1 for s in sizes if s == 1), max(sizes)))
    sys.stdout.flush()
    counts = {}
    t0 = time.time()
    with Pool(procs, initializer=_init, initargs=(setname,)) as pool:
        for cell in cells:
            # the window of beta 0 is not used; any name serves
            task_cell = (cell[0], cell[1] or 'minute', cell[2])
            results = pool.map(_run, [(task_cell, s) for s in seeds], chunksize=8)
            counts[cell] = report(setname, cell, results, seeds)
            print('%s done at %.0f s' % (cell_name(cell), time.time() - t0), file=sys.stderr)
    verdicts(setname, cells, counts, nstud)


def main():
    a = sys.argv[1:]
    if not a or a[0] not in ('asis', 'measure', 'cells') or len(a) > 2:
        sys.exit('Commands: asis, measure, cells, cells dev. Nothing was run.')
    verify()
    if a[0] == 'asis':
        cmd_asis()
    elif a[0] == 'measure':
        measure('test')
        measure('dev')
    else:
        if len(a) == 2 and a[1] not in ('test', 'dev'):
            sys.exit('Commands: asis, measure, cells, cells dev. Nothing was run.')
        cmd_cells(a[1] if len(a) == 2 else 'test')


if __name__ == '__main__':
    main()
