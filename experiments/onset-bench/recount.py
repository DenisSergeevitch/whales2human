#!/usr/bin/env python3
"""Second count of experiments/onset-bench/plan.md, written from the plan
text and the nine tables only, by a second agent of the same model as the
first program (Claude Code, Fable 5.2).  No person recounted.
Standard library only.

    python3 -I recount.py asis                       # step 1, both sets
    python3 -I recount.py null test redrawn 2000     # set, world, studies
    python3 -I recount.py plant test silence 500
    python3 -I recount.py plant test exchange 500

Run with the repository root as working directory.  Results are printed and
also written as JSON next to this file.

Added on 28 December 2026, after review and after the program was frozen.
Without these options every study is drawn as before:

    --plan-seeds      the seeds of the plan: studies from 0 (10000 with a
                      response), Random(0) for the draws of weeks
    --first-seed N    the first seed of the studies, in place of the above

The tables are now checked by SHA-256 before anything runs.
"""
import calendar
import csv
import hashlib
import json
import math
import os
import random
import sys
import time
from multiprocessing import Pool

HERE = os.path.dirname(os.path.abspath(__file__))
TABLES = os.path.join(os.getcwd(), 'experiments', 'slow-listeners')
SETS = {'test': (2022, 2024), 'dev': (2023,)}
NBOOT = 1000
NSETS = 200
SEED_BASE = {'null': 7_000_000, 'silence': 8_000_000, 'exchange': 9_000_000}
BOOT_SEED = 424242
PLAN_BASE = {'null': 0, 'silence': 10_000, 'exchange': 10_000}
PLAN_SEEDS = False          # --plan-seeds: Random(0) for the draws of weeks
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


# ---------------------------------------------------------------- records
class Lis:
    """One listener row; derived tables are built lazily."""
    __slots__ = ('bearing', 'c', 'n', 'length', 'P', 'Q', 'dA', 'gate', 'out',
                 'ev', 'W4', 'cB', 'cAc')

    def __init__(self, bearing, clicks, length):
        self.bearing = bearing
        self.c = clicks
        self.n = len(clicks)
        self.length = length
        self.P = None

    def derive(self):
        c, n = self.c, self.n
        P = [0] * (n + 1)          # active steps before step k
        Q = [0] * (n + 1)          # clicks before step k
        for k, v in enumerate(c):
            P[k + 1] = P[k] + (1 if v >= 2 else 0)
            Q[k + 1] = Q[k] + v
        self.P, self.Q = P, Q
        # A: after (i..i+11) minus before (i-12..i-1), in active steps (x12)
        dA = [None] * (n + 1)
        for i in range(12, n - 12 + 1):
            dA[i] = (P[i + 12] - P[i]) - (P[i] - P[i - 12])
        self.dA = dA
        # D: gate = at least two of i-3..i-1 active; outcome = any of i..i+2
        gate = [False] * (n + 1)
        out = [0] * (n + 1)
        for i in range(3, n - 3 + 1):
            gate[i] = (P[i] - P[i - 3]) >= 2
            out[i] = 1 if (P[i + 3] - P[i]) >= 1 else 0
        self.gate, self.out = gate, out
        # E: |a-b| - |b-e|
        ev = [None] * (n + 1)
        for i in range(25, n - 13 + 1):
            e = P[i - 13] - P[i - 25]
            b = P[i] - P[i - 12]
            a = P[i + 13] - P[i + 1]
            ev[i] = abs(a - b) - abs(b - e)
        self.ev = ev
        # C: clicks in four steps from k
        self.W4 = [Q[min(k + 4, n)] - Q[k] for k in range(n + 1)]
        # cB: mean over u in [60, L-60] of clicks in steps floor(u/5)-4 .. -1
        lo, hi = 6000, 100 * (self.length - 60)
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
            v = tot / (100 * (self.length - 120))
            self.cAc[g100] = v
        return v


_WCACHE = {}


def weights_after(g100, length):
    """Seconds (x100) of u in [60, L-60] for which ceil((u+gap+2.7)/5) == k."""
    key = (g100, length)
    r = _WCACHE.get(key)
    if r is None:
        lo, hi = 6000, 100 * (length - 60)
        k0 = -((-(lo + g100)) // 500)          # ceil
        k1 = -((-(hi + g100)) // 500)
        ws = []
        for k in range(k0, k1 + 1):
            a = max(500 * (k - 1) - g100, lo)
            b = min(500 * k - g100, hi)
            ws.append(max(0, b - a))
        r = (k0, ws)
        _WCACHE[key] = r
    return r


class Rec:
    __slots__ = ('name', 'table', 'length', 'week', 'bouts', 'lis', 'begs',
                 'iA', 'iE', 'nbouts')


def week_of(name):
    stamp = name.split('.')[1]                 # 20220202T010110Z
    t = calendar.timegm((int(stamp[0:4]), int(stamp[4:6]), int(stamp[6:8]),
                         int(stamp[9:11]), int(stamp[11:13]), int(stamp[13:15])))
    return (t // 60) // 10080


def profile(bouts, length):
    """Beginnings of a list of bouts (begin, end, gap) laid on a recording of
    this length.  Returns (begs, iA, iE): begs = [(begin, gap100)], iA = the
    rounded steps, iE = the floor steps of beginnings that count for E."""
    bs = sorted(bouts)
    begs = []
    prev = None
    for (b, e, g) in bs:
        ok = (prev is None or b - prev > 90) and 60 <= b <= length - 60
        prev = b
        if ok:
            begs.append((b, e, g))
    iA = [round(b / 5) for (b, e, g) in begs]
    iE = []
    for (b, e, g) in begs:
        i = math.floor(b / 5)
        if i < 37 or (i + 13) * 5 > length:
            continue
        clash = False
        for (b2, e2, g2) in bs:
            if b2 == b and e2 == e:
                continue
            f1, f2 = math.floor(b2 / 5), math.floor(e2 / 5)
            if f1 <= i - 1 and f2 >= i - 37:
                clash = True
                break
        if not clash:
            iE.append(i)
    return begs, iA, iE


def checked(setname):
    """Stop unless the tables of the set are the files of the plan."""
    for year in SETS[setname]:
        for kind in ('recordings', 'bouts', 'listeners'):
            name = '%d-%s.csv' % (year, kind)
            with open(os.path.join(TABLES, name), 'rb') as f:
                if hashlib.sha256(f.read()).hexdigest() != SHA[name]:
                    sys.exit('%s is not the file of the plan. Nothing was run.' % name)


def load(setname):
    checked(setname)
    recs = {}
    for year in SETS[setname]:
        with open(os.path.join(TABLES, '%d-recordings.csv' % year), newline='') as f:
            for row in csv.DictReader(f):
                r = Rec()
                r.name = row['recording']
                r.table = year
                r.length = int(row['seconds'])
                r.week = week_of(r.name)
                r.bouts = []
                r.lis = []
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
                clicks = [int(ch, 36) for ch in row['clicks_in_5s']]
                r.lis.append(Lis(float(row['bearing']), clicks, r.length))
    for r in recs.values():
        r.nbouts = len(r.bouts)
        if r.bouts:
            assert r.length in (293, 533), r.name
            r.begs, r.iA, r.iE = profile(r.bouts, r.length)
        for L in r.lis:
            L.derive()
    return recs


class World:
    def __init__(self, setname):
        self.setname = setname
        self.recs = load(setname)
        # groups: table, short before long; each sorted by name
        self.groups = []
        for year in SETS[setname]:
            for short in (True, False):
                g = sorted(r.name for r in self.recs.values()
                           if r.table == year and r.bouts and (r.length < 400) == short)
                self.groups.append(g)
        self.group_of = {}
        for gi, g in enumerate(self.groups):
            for nm in g:
                self.group_of[nm] = gi
        self.lweeks = sorted({r.week for r in self.recs.values() if r.lis})
        self.by_week = {}
        for r in self.recs.values():
            if r.lis:
                self.by_week.setdefault(r.week, []).append(r.name)
        for w in self.by_week:
            self.by_week[w].sort()


# ---------------------------------------------------------------- scoring
def gap100(g):
    return int(round(g * 100)) + 270


def c_case(L, b, g):
    """A, B, cA, cB of comparison C for one case."""
    s = math.ceil((b + g + 2.7) / 5)
    f = math.floor(b / 5)
    A = L.W4[s]
    B = L.Q[f] - L.Q[f - 4]
    return A, B, L.cA(gap100(g)), L.cB


def score_all(units):
    """units: list of (pos, length, listeners, donor Rec or None).
    Returns per-week sums for A, C, E, E2 and the totals of D."""
    wk = {}
    dn = dk = 0
    for (pos, length, lis, donor) in units:
        if donor is None or not lis:
            continue
        acc = wk.get(pos)
        if acc is None:
            # A: sum, n ; C: A,B,cA,cB,n ; E: sum, n ; E2: sum, n
            acc = wk[pos] = [0, 0, 0, 0, 0.0, 0.0, 0, 0, 0, 0, 0]
        for idx, (b, e, g) in enumerate(donor.begs):
            i = donor.iA[idx]
            for L in lis:
                acc[0] += L.dA[i]
                acc[1] += 1
                A, B, cA, cB = c_case(L, b, g)
                acc[2] += A
                acc[3] += B
                acc[4] += cA
                acc[5] += cB
                acc[6] += 1
                if L.gate[i]:
                    dn += 1
                    dk += L.out[i]
        for i in donor.iE:
            for L in lis:
                v = L.ev[i]
                acc[7] += v
                acc[8] += 1
                if L.Q[i] >= 30:
                    acc[9] += v
                    acc[10] += 1
    return wk, dn, dk


_BOOT = {}


def boot_draws(n):
    d = _BOOT.get(n)
    if d is None:
        rng = random.Random(0 if PLAN_SEEDS else BOOT_SEED + n)
        d = [[rng.randrange(n) for _ in range(n)] for _ in range(NBOOT)]
        _BOOT[n] = d
    return d


def range_p_simple(rows):
    """rows: per-week (sum, n) with n > 0.  Sign of the ratio = sign of sum."""
    n = len(rows)
    if n == 0:
        return 1.0, 0, 0
    sums = [r[0] for r in rows]
    le = ge = 0
    for d in boot_draws(n):
        s = 0
        for k in d:
            s += sums[k]
        if s <= 0:
            le += 1
        if s >= 0:
            ge += 1
    return min(1.0, 2 * min(le, ge) / NBOOT), le, ge


def range_p_c(rows):
    """rows: per-week (A, B, cA, cB).  E <= 0 iff A*cB <= B*cA."""
    n = len(rows)
    if n == 0:
        return 1.0, 0, 0
    le = ge = 0
    for d in boot_draws(n):
        a = b = 0
        ca = cb = 0.0
        for k in d:
            r = rows[k]
            a += r[0]
            b += r[1]
            ca += r[2]
            cb += r[3]
        x = a * cb
        y = b * ca
        if x <= y:
            le += 1
        if x >= y:
            ge += 1
    return min(1.0, 2 * min(le, ge) / NBOOT), le, ge


def band_p(score, sets):
    """sets: list of scores, None for a set without a case (both sides)."""
    if score is None:
        return 1.0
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
    return min(1.0, 2 * min(le, ge) / len(sets))


def summarize(wk, dn, dk):
    rows = [wk[p] for p in sorted(wk)]
    res = {}
    rA = [(r[0], r[1]) for r in rows if r[1] > 0]
    nA = sum(r[1] for r in rA)
    res['A_cases'] = nA
    res['A_weeks'] = len(rA)
    res['A_sum'] = sum(r[0] for r in rA)
    res['A_score'] = res['A_sum'] / (12 * nA) if nA else None
    res['pA'] = range_p_simple(rA)[0]
    rC = [(r[2], r[3], r[4], r[5]) for r in rows if r[6] > 0]
    sA = sum(r[0] for r in rC)
    sB = sum(r[1] for r in rC)
    scA = sum(r[2] for r in rC)
    scB = sum(r[3] for r in rC)
    res['C_cases'] = sum(r[6] for r in rows)
    res['C_score'] = (sA / sB) / (scA / scB) - 1 if sB and scA and scB else None
    pC, le, ge = range_p_c(rC)
    res['pC'] = pC
    res['C_rule'] = bool(res['C_score'] is not None and ge <= 25
                         and res['C_score'] <= -0.094)
    res['D_n'] = dn
    res['D_score'] = dk / dn if dn else None
    rE = [(r[7], r[8]) for r in rows if r[8] > 0]
    nE = sum(r[1] for r in rE)
    res['E_cases'] = nE
    res['E_weeks'] = len(rE)
    res['E_sum'] = sum(r[0] for r in rE)
    res['E_score'] = res['E_sum'] / (12 * nE) if nE else None
    res['pE'] = range_p_simple(rE)[0]
    rE2 = [(r[9], r[10]) for r in rows if r[10] > 0]
    nE2 = sum(r[1] for r in rE2)
    res['E2_cases'] = nE2
    res['E2_weeks'] = len(rE2)
    res['E2_score'] = sum(r[0] for r in rE2) / (12 * nE2) if nE2 else None
    res['pE2'] = range_p_simple(rE2)[0]
    return res


# ---------------------------------------------------------------- step 1
def as_is(setname):
    W = World(setname)
    recs = W.recs
    weeks = sorted({r.week for r in recs.values()})
    pos_of = {w: k for k, w in enumerate(weeks)}
    units = [(pos_of[r.week], r.length, r.lis, r) for r in recs.values() if r.bouts]
    wk, dn, dk = score_all(units)
    res = summarize(wk, dn, dk)
    res['beginnings_all'] = sum(len(r.begs) for r in recs.values() if r.bouts)
    res['beginnings_with_listener'] = sum(len(r.begs) for r in recs.values()
                                          if r.bouts and r.lis)
    res['E_beginnings_all'] = sum(len(r.iE) for r in recs.values() if r.bouts)
    res['E_beginnings_with_case'] = sum(len(r.iE) for r in recs.values()
                                        if r.bouts and r.lis)
    res['weeks_with_listener'] = len(W.lweeks)
    res['groups'] = [len(g) for g in W.groups]
    # sensitivity of the case's own step of C to float against exact arithmetic
    diff = 0
    for r in recs.values():
        if r.bouts and r.lis:
            for (b, e, g) in r.begs:
                s1 = math.ceil((b + g + 2.7) / 5)
                s2 = -((-(int(round(b * 100)) + gap100(g))) // 500)
                if s1 != s2:
                    diff += 1
    res['C_float_vs_exact_steps_differ'] = diff
    return res


# ---------------------------------------------------------------- a study
def shuffled_rings(W, rng):
    orders = []
    posn = {}
    for g in W.groups:
        o = list(g)
        rng.shuffle(o)
        orders.append(o)
        for k, nm in enumerate(o):
            posn[nm] = k
    return orders, posn


def donor_of(W, orders, posn, name, m):
    gi = W.group_of.get(name)
    if gi is None:
        return None
    o = orders[gi]
    n = len(o)
    if n < 2:
        return None
    step = m % n
    if step == 0:
        step = 1          # plan: nobody keeps its own bouts (never reached here)
    return W.recs[o[(posn[name] + step) % n]]


def one_study(W, seed, world, plant=None):
    rng = random.Random(seed)
    recs = W.recs
    orders, posn = shuffled_rings(W, rng)
    if world == 'redrawn':
        nw = len(W.lweeks)
        drawn = [W.lweeks[rng.randrange(nw)] for _ in range(nw)]
    else:
        drawn = list(W.lweeks)
    seen = {}
    slots = []                       # (pos, rec, m)
    for pos, w in enumerate(drawn):
        m = seen.get(w, 0) + 1
        seen[w] = m
        for nm in W.by_week[w]:
            slots.append((pos, recs[nm], m))
    keep_own = 0
    units = []
    for (pos, r, m) in slots:
        d = donor_of(W, orders, posn, r.name, m)
        if d is not None and d.name == r.name:
            keep_own += 1
        lis = r.lis
        if plant is not None:
            lis = [Lis(L.bearing, list(L.c), L.length) for L in r.lis]
        units.append((pos, r.length, lis, d))
    if plant is not None:
        for (pos, length, lis, d) in units:
            if d is None:
                continue
            pairs = None
            if plant == 'exchange':
                pairs = []
                for x in range(len(lis)):
                    for y in range(x + 1, len(lis)):
                        sep = abs(lis[x].bearing - lis[y].bearing) % 360.0
                        if sep > 180.0:
                            sep = 360.0 - sep
                        if sep >= 30.0:
                            pairs.append((x, y))
            for (b, e, g) in d.begs:
                f = math.floor(b / 5)
                if plant == 'silence':
                    for L in lis:
                        if rng.random() < 0.10:
                            for k in range(f, min(f + 13, L.n)):
                                L.c[k] = 0
                else:
                    if pairs:
                        u = rng.random()
                        x, y = pairs[rng.randrange(len(pairs))]
                        if u < 0.30:
                            cx, cy = lis[x].c, lis[y].c
                            for k in range(f, min(f + 13, len(cx), len(cy))):
                                cx[k], cy[k] = cy[k], cx[k]
        for (pos, length, lis, d) in units:
            for L in lis:
                L.derive()
    wk, dn, dk = score_all(units)
    res = summarize(wk, dn, dk)
    res['keep_own'] = keep_own
    res['max_m'] = max(seen.values())

    # B and D: 200 sets of random moments, one time for each beginning
    live = [(length - 60, [(L.dA, L.gate, L.out) for L in lis], len(d.begs))
            for (pos, length, lis, d) in units if d is not None and lis and d.begs]
    setsB = []
    setsD = []
    for _ in range(NSETS):
        sB = 0
        n_ = k_ = 0
        for (hi, tabs, nb) in live:
            for _b in range(nb):
                i = round(rng.uniform(60, hi) / 5)
                for (dA, gate, out) in tabs:
                    sB += dA[i]
                    if gate[i]:
                        n_ += 1
                        k_ += out[i]
        setsB.append(sB)
        setsD.append(k_ / n_ if n_ else None)
    res['pB'] = band_p(res['A_sum'] if res['A_cases'] else None, setsB)
    res['pD'] = band_p(res['D_score'], setsD)
    res['B_mean_sets'] = (sum(setsB) / NSETS) / (12 * res['A_cases']) if res['A_cases'] else None
    res['rule_reaction'] = bool(res['pA'] <= 0.05 and res['pB'] <= 0.05)

    # F: bouts of the whole set moved anew, weeks of the study kept
    funits = [(r.name, m, [L.dA for L in lis], [(L.ev) for L in lis])
              for ((pos, r, m), (p2, length, lis, d)) in zip(slots, units) if lis]
    setsFA = []
    setsFE = []
    for _ in range(NSETS):
        o2, p2 = shuffled_rings(W, rng)
        sa = na = se = ne = 0
        for (nm, m, dAs, evs) in funits:
            d = donor_of(W, o2, p2, nm, m)
            if d is None:
                continue
            for i in d.iA:
                for dA in dAs:
                    sa += dA[i]
                    na += 1
            for i in d.iE:
                for ev in evs:
                    se += ev[i]
                    ne += 1
        setsFA.append(sa / na if na else None)
        setsFE.append(se / ne if ne else None)
    res['pFA'] = band_p(res['A_sum'] / res['A_cases'] if res['A_cases'] else None, setsFA)
    res['pFE'] = band_p(res['E_sum'] / res['E_cases'] if res['E_cases'] else None, setsFE)
    return res


# ---------------------------------------------------------------- running
_W = None
_ARGS = None


def _init(setname, world, plant, plan_seeds=False):
    global _W, _ARGS, PLAN_SEEDS
    PLAN_SEEDS = plan_seeds
    _W = World(setname)
    _ARGS = (world, plant)


def _run(seed):
    return seed, one_study(_W, seed, _ARGS[0], _ARGS[1])


def wilson(k, n, z=1.959963984540054):
    if n == 0:
        return (0.0, 1.0)
    p = k / n
    den = 1 + z * z / n
    mid = (p + z * z / (2 * n)) / den
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return (mid - half, mid + half)


PKEYS = [('A', 'pA'), ('B', 'pB'), ('C', 'pC'), ('D', 'pD'), ('E', 'pE'),
         ('E2', 'pE2'), ('F score A', 'pFA'), ('F score E', 'pFE')]


def run(setname, world, plant, nstud, procs, plan_seeds=False, first_seed=None):
    base = (PLAN_BASE if plan_seeds else SEED_BASE)[plant or 'null']
    if first_seed is not None:
        base = first_seed
    seeds = [base + k for k in range(nstud)]
    t0 = time.time()
    with Pool(procs, initializer=_init, initargs=(setname, world, plant, plan_seeds)) as pool:
        out = pool.map(_run, seeds, chunksize=4)
    out.sort()
    results = [r for (_s, r) in out]
    tag = '%s-%s-%s-%d' % (setname, world, plant or 'null', nstud)
    if plan_seeds:
        tag += '-planseeds'
    if first_seed is not None:
        tag += '-from%d' % first_seed
    with open(os.path.join(HERE, 'out-%s.json' % tag), 'w') as f:
        json.dump(results, f)
    report(tag, results, time.time() - t0)
    return results


def report(tag, results, secs=None):
    n = len(results)
    print('== %s: %d studies%s' % (tag, n, '' if secs is None else ' in %.0f s' % secs))
    print('   mean cases A %.1f, weeks A %.1f, cases E %.1f, cases E2 %.1f, D listeners %.1f'
          % tuple(sum(r[k] for r in results) / n for k in
                  ('A_cases', 'A_weeks', 'E_cases', 'E2_cases', 'D_n')))
    print('   recordings that kept their own bouts: %d; largest m: %d'
          % (sum(r['keep_own'] for r in results), max(r['max_m'] for r in results)))
    for name, key in PKEYS:
        k5 = sum(1 for r in results if r[key] <= 0.05)
        k10 = sum(1 for r in results if r[key] <= 0.10)
        lo, hi = wilson(k5, n)
        lo2, hi2 = wilson(k10, n)
        print('   %-10s p<=.05: %4d/%d = %5.1f%% (%.1f to %.1f)   p<=.10: %5.1f%% (%.1f to %.1f)'
              % (name, k5, n, 100 * k5 / n, 100 * lo, 100 * hi,
                 100 * k10 / n, 100 * lo2, 100 * hi2))
    for name, key in (('rule "a reaction" (A and B)', 'rule_reaction'),
                      ('rule "a drop is seen" (C)', 'C_rule')):
        k = sum(1 for r in results if r[key])
        lo, hi = wilson(k, n)
        print('   %-28s %4d/%d = %5.1f%% (%.1f to %.1f)' % (name, k, n, 100 * k / n, 100 * lo, 100 * hi))
    for nm, key in (('A', 'A_score'), ('C', 'C_score'), ('D', 'D_score'),
                    ('E', 'E_score'), ('E2', 'E2_score')):
        v = [r[key] for r in results if r[key] is not None]
        print('   mean score %-3s %+.4f (n=%d)' % (nm, sum(v) / len(v), len(v)))


def true5(nulls, planted):
    """Note 9: the largest p among the null studies at which at most 5% of
    them are found; share of planted studies at or below it."""
    print('== held to a true 5% (cut-off from the null studies of the same world)')
    n0 = len(nulls)
    for name, key in PKEYS:
        ps = sorted(r[key] for r in nulls)
        cut = None
        for c in sorted(set(ps)):
            if sum(1 for p in ps if p <= c) <= 0.05 * n0:
                cut = c
        if cut is None:
            print('   %-10s no cut-off (the smallest p already holds more than 5%%)' % name)
            continue
        k = sum(1 for r in planted if r[key] <= cut)
        print('   %-10s cut-off p<=%.3f: %4d/%d = %5.1f%%'
              % (name, cut, k, len(planted), 100 * k / len(planted)))


def main():
    a = sys.argv[1:]
    plan_seeds, first_seed = '--plan-seeds' in a, None
    if plan_seeds:
        a.remove('--plan-seeds')
    if '--first-seed' in a:
        at = a.index('--first-seed')
        first_seed = int(a[at + 1])
        del a[at:at + 2]
    if any(x.startswith('--') for x in a):
        sys.exit('Unknown option. Nothing was run.')
    procs = int(os.environ.get('RECOUNT_PROCS', '12'))
    if not a or a[0] == 'asis':
        for s in ('test', 'dev'):
            res = as_is(s)
            print('== as is, %s' % s)
            for k in sorted(res):
                print('   %-32s %s' % (k, res[k]))
    elif a[0] == 'null':
        run(a[1], a[2], None, int(a[3]), procs, plan_seeds, first_seed)
    elif a[0] == 'plant':
        res = run(a[1], 'redrawn', a[2], int(a[3]), procs, plan_seeds, first_seed)
        if len(a) > 4:
            with open(os.path.join(HERE, a[4])) as f:
                true5(json.load(f), res)
    elif a[0] == 'report':
        with open(os.path.join(HERE, a[1])) as f:
            report(a[1], json.load(f))


if __name__ == '__main__':
    main()
