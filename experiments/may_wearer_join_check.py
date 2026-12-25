"""Independent checker for experiments/may-wearer-join-plan.md.

Written from the plan only. Standard library + xlrd 2.0.2.

Usage: python -I experiments/may_wearer_join_check.py D [--rotations N] [--cases FILE]
"""
import sys
import os
import csv
import math
import random
import hashlib
import datetime
import argparse
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from fractions import Fraction

import xlrd

HERE = os.path.dirname(os.path.abspath(__file__))
LAM = 1.0
SEED = 20261221
F = Fraction
DATES = {"sw140": datetime.date(2018, 5, 20), "sw143": datetime.date(2018, 5, 23)}


def fmt(x):
    if x is None:
        return "None"
    if isinstance(x, bool):
        return str(x)
    if isinstance(x, int):
        return str(x)
    return "%.8f" % float(x)


def out(*parts):
    print(" ".join(p if isinstance(p, str) else fmt(p) for p in parts), flush=True)


def amb(msg):
    print("AMBIGUITY: " + msg, flush=True)


# ---------------------------------------------------------------- inputs
def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def read_hashes():
    res = []
    with open(os.path.join(HERE, "inputs.sha256")) as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            sha, name = line.split(None, 1)
            res.append((sha, name.strip()))
    return res


def check_inputs(D):
    hashes = read_hashes()
    s04 = [(s, n) for s, n in hashes if n.startswith("S04/")]
    for s, n in s04:
        got = sha256(os.path.join(D, n))
        if got != s:
            sys.exit("SHA mismatch: %s" % n)
    out("sha256 S04 files checked:", len(s04))
    # date-check inputs
    d01 = dict((n, s) for s, n in hashes)
    p01 = os.path.join(D, "S01", "DominicaCodas.csv")
    if sha256(p01) != d01["S01/DominicaCodas.csv"]:
        sys.exit("SHA mismatch: S01/DominicaCodas.csv")
    p19 = os.path.join(D, "S19A", "dswp-2014-2016-retagged-maor-2025.csv")
    want19 = [s for s, n in hashes if os.path.basename(n) == os.path.basename(p19)]
    if want19 and sha256(p19) != want19[0]:
        sys.exit("SHA mismatch: S19A csv")
    amb("S19A csv is listed in inputs.sha256 as retagged/<name>, not S19A/<name>; "
        "checked by basename (match required). S01/DominicaCodas.csv also checked.")
    out("sha256 S01/S19A date-check files checked: 2")
    return [n for s, n in s04]


def date_check(D):
    dates = {}
    with open(os.path.join(D, "S01", "DominicaCodas.csv"), encoding="utf-8-sig", newline="") as fh:
        for r in csv.DictReader(fh):
            dates[int(r["codaNUM2018"])] = r["Date"].strip()
    per_tag = defaultdict(Counter)
    with open(os.path.join(D, "S19A", "dswp-2014-2016-retagged-maor-2025.csv"),
              encoding="utf-8-sig", newline="") as fh:
        for r in csv.DictReader(fh):
            v = (r.get("codaNUM2018") or "").strip()
            if not v:
                continue
            n = int(float(v))
            if n in dates:
                per_tag[r["Tag"].strip()][dates[n]] += 1
    years = {}
    nbad = 0
    nties = 0
    for tag in sorted(per_tag):
        c = per_tag[tag]
        top = c.most_common()
        if len(top) > 1 and top[0][1] == top[1][1]:
            nties += 1
        dstr = top[0][0]
        dd, mm, yy = (int(x) for x in dstr.replace("-", "/").split("/"))
        d = datetime.date(yy, mm, dd)
        doy = int(tag[2:5])
        expect = datetime.date(yy, 1, 1) + datetime.timedelta(days=doy - 1)
        if d != expect:
            nbad += 1
            print("date check FAIL", tag, dstr, expect)
        years[tag] = yy
    amb("S01 Date mixes dd/mm/yyyy and dd-mm-yyyy; both parsed as day, month, year "
        "(modal Date compared as string first, then parsed)")
    amb("day-of-year date of an S19A tag uses the year of its modal S01 Date (tag names carry no year)")
    out("date check S19A tags:", len(per_tag), "mismatches:", nbad, "modal ties:", nties)
    if nbad:
        sys.exit("date convention check failed")
    for t in ("sw115b", "sw133b", "sw134a"):
        assert years.get(t) == 2016, (t, years.get(t))
    out("date check: sw115b sw133b sw134a in 2016: ok")
    for k, d in DATES.items():
        assert datetime.date(2018, 1, 1) + datetime.timedelta(days=int(k[2:]) - 1) == d
    out("S04 dates: sw140 =", str(DATES["sw140"]), "sw143 =", str(DATES["sw143"]))


class Row:
    __slots__ = ("stem", "tag", "date", "line", "size", "focal", "times", "known",
                 "first", "last", "flag", "flag0711", "cl", "shared", "echo")


def read_sheets(D, names):
    sheets = {}
    for n in names:
        stem = os.path.splitext(os.path.basename(n))[0]
        tag = stem.split("_")[0]
        date = DATES[tag[:5]]
        sh = xlrd.open_workbook(os.path.join(D, n)).sheet_by_index(0)
        rows = []
        role = True
        for ri in range(1, sh.nrows):
            vals = sh.row_values(ri)
            r = Row()
            r.stem, r.tag, r.date, r.line = stem, tag, date, ri + 1
            r.size = vals[0]
            fv = vals[1]
            if isinstance(fv, float) and fv in (0.0, 1.0):
                r.focal = int(fv)
            else:
                r.focal = None
                role = False
            r.times = [F(v) for v in vals[4:] if not (isinstance(v, str) and v == "")]
            r.known = (isinstance(r.size, float) and r.size == len(r.times) and len(r.times) >= 2)
            r.first = r.times[0] if r.times else None
            r.last = r.times[-1] if r.times else None
            r.flag = r.flag0711 = False
            r.shared = r.echo = False
            r.cl = None
            rows.append(r)
        sheets[stem] = {"stem": stem, "tag": tag, "date": date, "rows": rows, "role": role}
    return sheets


# ---------------------------------------------------------------- flags, clusters, screens
def gaps(ts):
    return [ts[i + 1] - ts[i] for i in range(len(ts) - 1)]


def same_shape(a, b, tol=F(2, 1000)):
    if len(a.times) != len(b.times):
        return False
    return all(abs(x - y) <= tol for x, y in zip(gaps(a.times), gaps(b.times)))


def flag_duplicates(sheets):
    allrows = [r for s in sheets.values() for r in s["rows"]]
    wear = [r for s in sheets.values() if s["role"] for r in s["rows"] if r.focal == 1]
    for w in wear:
        for o in allrows:
            if o.date != w.date or o.tag == w.tag or not o.times or not w.times:
                continue
            if same_shape(w, o):
                w.flag = o.flag = True
                if o.focal == 1:
                    w.flag0711 = o.flag0711 = True


def clusters(sheets):
    for s in sheets.values():
        rows = sorted([r for r in s["rows"] if r.times], key=lambda r: (r.first, r.line))
        cls = []
        for r in rows:
            if cls and r.first <= cls[-1]["end"] + 30:
                c = cls[-1]
                c["rows"].append(r)
                if r.last > c["end"]:
                    c["end"] = r.last
            else:
                cls.append({"start": r.first, "end": r.last, "rows": [r]})
            r.cl = len(cls) - 1
        s["clusters"] = cls


def screens(sheets):
    ms = F(1, 1000)
    for s in sheets.values():
        if not s["role"]:
            continue
        wear = [r for r in s["rows"] if r.focal == 1 and r.times]
        wclicks = sorted(c for w in wear for c in w.times)
        for r in s["rows"]:
            if r.focal != 0 or not r.times:
                continue
            sh = False
            for w in wear:
                n = sum(1 for c in r.times if any(abs(c - x) <= ms for x in w.times))
                if n >= 2:
                    sh = True
                    break
            if not sh:
                i = bisect_left(wclicks, r.first - ms)
                if i < len(wclicks) and wclicks[i] <= r.first + ms:
                    sh = True
            r.shared = sh
            for w in wear:
                if same_shape(r, w) and 0 <= r.first - w.first <= 1:
                    r.echo = True
                    break


# ---------------------------------------------------------------- cases
def build_cases(sheets, flagattr="flag"):
    cases = []
    excl = Counter()
    stops = Counter()
    ties = Counter()
    for stem in sorted(sheets):
        s = sheets[stem]
        rows = s["rows"]
        if not s["role"]:
            excl["focal unknown"] += len(rows)
            continue
        wear = sorted([r for r in rows if r.focal == 1],
                      key=lambda r: (r.first if r.first is not None else F(10 ** 9), r.line))
        flagged = [r for r in rows if getattr(r, flagattr) and r.times]
        blocked = [(r.first, r.last + 7) for r in rows if not r.known and r.times]
        cls = s["clusters"]
        for k, W in enumerate(wear):
            if not W.known:
                excl["unknown end"] += 1
                continue
            E = W.last
            Wn = wear[k + 1] if k + 1 < len(wear) else None
            if getattr(W, flagattr) or any(f.first <= E and f.last >= E - 60 for f in flagged):
                excl["duplicate flag"] += 1
                continue
            if Wn is not None and Wn.first is not None and Wn.first <= E:
                excl["own overlap"] += 1
                continue
            if any(a <= E <= b for a, b in blocked):
                excl["origin blocked"] += 1
                continue
            cand = [(E + 60, "60 s"), (cls[W.cl]["end"], "cluster end")]
            fl = [f.first for f in flagged if f.first > E]
            if fl:
                cand.append((min(fl), "duplicate flag"))
            bl = [a for a, b in blocked if a > E]
            if bl:
                cand.append((min(bl), "blocked"))
            stop = min(c[0] for c in cand)
            reason = [c[1] for c in cand if c[0] == stop][0]
            if len([c for c in cand if c[0] == stop]) > 1:
                ties["censor reasons tie"] += 1
            event = False
            if (Wn is not None and Wn.first is not None and Wn.cl == W.cl
                    and not getattr(Wn, flagattr) and Wn.first - E <= 60 and Wn.first <= stop):
                if Wn.first == stop and reason != "60 s" and reason != "cluster end":
                    ties["event ties censor"] += 1
                event = True
                stop = Wn.first
                reason = "event"
            L = stop - E
            if L <= 0:
                excl["no follow-up"] += 1
                continue
            excl["retained"] += 1
            stops[reason] += 1
            cases.append({"stem": stem, "tag": s["tag"], "date": s["date"], "line": W.line,
                          "E": E, "L": L, "event": event})
    return cases, excl, stops, ties


# ---------------------------------------------------------------- covariates
def sheet_arrays(sheets, use=lambda r: True, conv=lambda x: x):
    arr = {}
    for stem, s in sheets.items():
        if not s["role"]:
            continue
        nw = [r for r in s["rows"] if r.focal == 0 and r.times and use(r)]
        arr[stem] = {
            "firsts": sorted(conv(r.first) for r in nw),
            "lasts": sorted(conv(r.last) for r in nw if r.known),
            "wlasts": sorted(conv(r.last) for r in s["rows"] if r.focal == 1 and r.known),
        }
    return arr


def cov_key(a, t, one, two, sixty, lo_cut=None, b02=None, b05=None):
    """Integer-count key (z_on, z_end, n_end, n_on, m) and lag bin of t."""
    f, l, w = a["firsts"], a["lasts"], a["wlasts"]
    r_t = bisect_right(f, t)
    r_t1 = bisect_right(f, t - one)
    if lo_cut is None:
        z_on = 1 if r_t > r_t1 else 0
    else:  # cue window: first click in (t-1, t-0.2)
        z_on = 1 if bisect_left(f, t - lo_cut) > r_t1 else 0
    n_on = r_t1 - bisect_right(f, t - sixty)
    lt = bisect_right(l, t)
    lt2 = bisect_right(l, t - two)
    z_end = 1 if lt > lt2 else 0
    n_end = lt2 - bisect_right(l, t - sixty)
    m = bisect_right(w, t) - bisect_right(w, t - sixty)
    lag = None
    if b02 is not None and r_t > r_t1:
        g = t - f[r_t - 1]
        lag = 0 if g <= b02 else (1 if g <= b05 else 2)
    return (z_on, z_end, n_end, n_on, m), lag


def key_to_x(k):
    return (float(k[0]), float(k[1]), math.log1p(k[2]), math.log1p(k[3]), math.log1p(k[4]))


def risk_structure(cases):
    """For every event: (event case index, e, member case indices)."""
    by_tag = defaultdict(list)
    for i, c in enumerate(cases):
        by_tag[c["tag"]].append(i)
    res = []
    for tag in sorted(by_tag):
        idx = by_tag[tag]
        for i in idx:
            if cases[i]["event"]:
                e = cases[i]["L"]
                mem = [j for j in idx if cases[j]["L"] >= e]
                res.append((i, e, mem))
    return res


def design(cases, rs, arr, lo_cut=None):
    """Returns list of events: dict(key, rs Counter of keys, lag, lag bins Counter)."""
    one, two, sixty = F(1), F(2), F(60)
    b02, b05 = F(1, 5), F(1, 2)
    evs = []
    for i, e, mem in rs:
        cnt = Counter()
        lagc = Counter()
        ki = None
        lagi = None
        for j in mem:
            c = cases[j]
            k, lag = cov_key(arr[c["stem"]], c["E"] + e, one, two, sixty, lo_cut, b02, b05)
            cnt[k] += 1
            if lag is not None:
                lagc[lag] += 1
            if j == i:
                ki, lagi = k, lag
        evs.append({"i": i, "key": ki, "rs": cnt, "n": len(mem), "lag": lagi, "lagc": lagc,
                    "tag": cases[i]["tag"], "date": cases[i]["date"]})
    return evs


def model_data(evs, idx):
    data = []
    for ev in evs:
        xi = key_to_x(ev["key"])
        rsc = Counter()
        for k, m in ev["rs"].items():
            x = key_to_x(k)
            rsc[tuple(x[d] for d in idx)] += m
        data.append((tuple(xi[d] for d in idx), list(rsc.items())))
    return data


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


def inverse(A):
    n = len(A)
    cols = [solve(A, [1.0 if i == j else 0.0 for i in range(n)]) for j in range(n)]
    return [[cols[j][i] for j in range(n)] for i in range(n)]


def lgh(data, beta):
    p = len(beta)
    ll = 0.0
    g = [0.0] * p
    H = [[0.0] * p for _ in range(p)]
    for xi, rs in data:
        etas = [sum(b * v for b, v in zip(beta, x)) for x, m in rs]
        mx = max(etas)
        s0 = 0.0
        s1 = [0.0] * p
        s2 = [[0.0] * p for _ in range(p)]
        for (x, m), et in zip(rs, etas):
            w = m * math.exp(et - mx)
            s0 += w
            for a in range(p):
                wa = w * x[a]
                s1[a] += wa
                for b in range(a, p):
                    s2[a][b] += wa * x[b]
        ll += sum(b * v for b, v in zip(beta, xi)) - (mx + math.log(s0))
        mu = [v / s0 for v in s1]
        for a in range(p):
            g[a] += xi[a] - mu[a]
            for b in range(a, p):
                v = s2[a][b] / s0 - mu[a] * mu[b]
                H[a][b] -= v
    for a in range(p):
        for b in range(a):
            H[a][b] = H[b][a]
    ll -= LAM / 2 * sum(b * b for b in beta)
    for a in range(p):
        g[a] -= LAM * beta[a]
        H[a][a] -= LAM
    return ll, g, H


def fit(data, p, fixed=None, start=None):
    """Newton-Raphson from 0 (or start). fixed: {index: value}."""
    beta = list(start) if start else [0.0] * p
    fixed = fixed or {}
    for k, v in fixed.items():
        beta[k] = v
    free = [k for k in range(p) if k not in fixed]
    it = 0
    for it in range(1, 101):
        ll, g, H = lgh(data, beta)
        A = [[-H[a][b] for b in free] for a in free]
        step = solve(A, [g[a] for a in free])
        for a, s in zip(free, step):
            beta[a] += s
        if max(abs(s) for s in step) < 1e-10:
            break
    ll, g, H = lgh(data, beta)
    return beta, ll, H, it


def logp(data, beta):
    res = []
    for xi, rs in data:
        etas = [sum(b * v for b, v in zip(beta, x)) for x, m in rs]
        mx = max(etas)
        s0 = sum(m * math.exp(et - mx) for (x, m), et in zip(rs, etas))
        res.append(sum(b * v for b, v in zip(beta, xi)) - mx - math.log(s0))
    return res


def profile_ci(data, beta, llmax, crit=3.8415, tol=1e-6):
    def drop(c):
        b, ll, _, _ = fit(data, len(beta), fixed={0: c}, start=beta)
        return 2 * (llmax - ll)

    bounds = []
    for sign in (-1, 1):
        inner = beta[0]
        d = 1.0
        outer = beta[0] + sign * d
        while drop(outer) <= crit:
            inner = outer
            d *= 2
            outer = beta[0] + sign * d
        lo, hi = inner, outer
        while abs(hi - lo) > tol:
            mid = (lo + hi) / 2
            if drop(mid) <= crit:
                lo = mid
            else:
                hi = mid
        bounds.append((lo + hi) / 2)
    return bounds


def Phi(x):
    return 0.5 * math.erfc(-x / math.sqrt(2))


# ---------------------------------------------------------------- rotations (scaled ints)
G = {}


def rot_worker(r_offsets):
    r, offs = r_offsets
    cases, rs, sheets_nw, base_arr, SC = G["cases"], G["rs"], G["nw"], G["iarr"], G["SC"]
    arr = {}
    for stem, a in base_arr.items():
        firsts, lasts = [], []
        for (f, l, cl) in sheets_nw[stem]:
            u, cs, ce, Lc = offs.get((stem, cl), (0, 0, 0, 0))
            nf = f + u
            nl = None if l is None else l + u
            if u and nf >= ce:
                nf -= Lc
                if nl is not None:
                    nl -= Lc
            firsts.append(nf)
            if nl is not None:
                lasts.append(nl)
        firsts.sort()
        lasts.sort()
        arr[stem] = {"firsts": firsts, "lasts": lasts, "wlasts": a["wlasts"]}
    one, two, sixty = SC, 2 * SC, 60 * SC
    data = []
    O = 0
    for i, e, mem in rs:
        cnt = Counter()
        ki = None
        for j in mem:
            c = G["icases"][j]
            k, _ = cov_key(arr[c[0]], c[1] + e, one, two, sixty)
            cnt[k] += 1
            if j == i:
                ki = k
        O += ki[0]
        xi = key_to_x(ki)
        data.append((xi, [(key_to_x(k), m) for k, m in cnt.items()]))
    beta, ll, H, it = fit(data, 5)
    return r, beta[0], O


def run_rotations(sheets, cases, rs, R, nproc=2):
    dens = set()
    for s in sheets.values():
        for r in s["rows"]:
            for t in r.times:
                dens.add(t.denominator)
    lcm = 1
    for d in dens:
        lcm = lcm * d // math.gcd(lcm, d)
    SC = lcm * 10 ** 6

    def conv(x):
        q = x * SC
        assert q.denominator == 1
        return int(q)

    iarr = sheet_arrays(sheets, conv=conv)
    nw = {}
    for stem, s in sheets.items():
        if s["role"]:
            nw[stem] = [(conv(r.first), conv(r.last) if r.known else None, r.cl)
                        for r in s["rows"] if r.focal == 0 and r.times]
    icases = [(c["stem"], conv(c["E"])) for c in cases]
    irs = [(i, conv(e), mem) for i, e, mem in rs]
    G.update(cases=cases, rs=irs, nw=nw, iarr=iarr, SC=SC, icases=icases)
    rng = random.Random(SEED)
    jobs = []
    role_stems = sorted(st for st, s in sheets.items() if s["role"])
    for r in range(1, R + 1):
        offs = {}
        for stem in role_stems:
            for ci, c in enumerate(sheets[stem]["clusters"]):
                Lc = c["end"] - c["start"]
                if Lc == 0:
                    continue
                k = rng.randrange(1000000)
                u = F(k, 1000000) * Lc
                offs[(stem, ci)] = (conv(u), conv(c["start"]), conv(c["end"]), conv(Lc))
        jobs.append((r, offs))
    # u = 0 consistency check
    r0 = rot_worker((0, {}))
    if R == 0:
        return [], r0
    if nproc > 1:
        import multiprocessing as mp
        with mp.get_context("fork").Pool(nproc) as pool:
            res = pool.map(rot_worker, jobs, chunksize=8)
    else:
        res = [rot_worker(j) for j in jobs]
    res.sort()
    return res, r0


# ---------------------------------------------------------------- analysis helpers
FULL = [0, 1, 2, 3, 4]
BASE = [1, 2, 3, 4]
NAMES = ["z_on", "z_end", "a", "b", "w"]


def fit_full(evs):
    d = model_data(evs, FULL)
    beta, ll, H, it = fit(d, 5)
    return beta, ll, H, it, d


def verdict(n_ev, eown, beta_on, p_upper, p_lower, gain, per_date_pos, gate_pos, ub_hr, power):
    if n_ev < 100 or eown < 15:
        v = "evidence gap"
    elif (beta_on > 0 and p_upper is not None and p_upper <= 0.05 and gain > 0
          and per_date_pos and gate_pos):
        v = "supported (transferred, exploratory)"
    elif (beta_on <= 0 and ub_hr < 1.5) or (beta_on < 0 and p_lower is not None and p_lower <= 0.05):
        v = "failed transfer"
    else:
        v = "inconclusive"
    under = (v == "inconclusive" and power < 0.5)
    return v, under


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("D")
    ap.add_argument("--rotations", type=int, default=499)
    ap.add_argument("--cases")
    args = ap.parse_args()
    D = args.D

    names = check_inputs(D)
    date_check(D)
    sheets = read_sheets(D, names)
    out("sheets:", len(sheets), "role sheets:", sum(1 for s in sheets.values() if s["role"]),
        "focal-unknown sheets:", sum(1 for s in sheets.values() if not s["role"]))
    nrows = sum(len(s["rows"]) for s in sheets.values())
    nunk = sum(1 for s in sheets.values() for r in s["rows"] if not r.known)
    out("rows:", nrows, "unknown-end rows:", nunk)
    flag_duplicates(sheets)
    clusters(sheets)
    screens(sheets)
    fl = [r for s in sheets.values() for r in s["rows"] if r.flag]
    fl7 = [r for s in sheets.values() for r in s["rows"] if r.flag0711]
    out("duplicate flags (any-role rule):", len(fl), " ".join("%s:%d" % (r.stem, r.line) for r in fl))
    out("duplicate flags (0711 wearer-wearer rule):", len(fl7),
        " ".join("%s:%d" % (r.stem, r.line) for r in fl7))
    ncl = sum(len(s["clusters"]) for s in sheets.values())
    ncl_role = sum(len(s["clusters"]) for s in sheets.values() if s["role"])
    ncl_rot = sum(1 for s in sheets.values() if s["role"] for c in s["clusters"] if c["end"] > c["start"])
    out("clusters:", ncl, "in role sheets:", ncl_role, "rotatable (L>0):", ncl_rot)
    nsh = sum(1 for s in sheets.values() if s["role"] for r in s["rows"] if r.focal == 0 and r.shared)
    nec = sum(1 for s in sheets.values() if s["role"] for r in s["rows"] if r.focal == 0 and r.echo)
    nse = sum(1 for s in sheets.values() if s["role"] for r in s["rows"]
              if r.focal == 0 and (r.echo or r.shared))
    nnw = sum(1 for s in sheets.values() if s["role"] for r in s["rows"] if r.focal == 0)
    out("non-wearer rows (role sheets):", nnw, "shared-click:", nsh, "echo-copy:", nec,
        "shared or echo:", nse)
    amb("shared-click 'ge 2 clicks within 1 ms of the clicks of one wearer row' = number of "
        "non-wearer clicks having some click of that single wearer row within <= 1 ms is >= 2")
    amb("'within 2 ms' / 'within 1 ms' read as |difference| <= bound (closed); echo onset 0-1 s "
        "read as 0 <= onset_nw - onset_w <= 1; click count = number of listed times")

    cases, excl, stops, ties = build_cases(sheets, "flag")
    ncand = sum(len(s["rows"]) for s in sheets.values() if not s["role"]) + \
        sum(1 for s in sheets.values() if s["role"] for r in s["rows"] if r.focal == 1)
    out("candidate wearer rows (incl. every focal-unknown row):", ncand)
    for k in ["focal unknown", "unknown end", "duplicate flag", "own overlap", "origin blocked",
              "no follow-up", "retained"]:
        out("  exclusion", k + ":", excl[k])
    out("  reconciled total:", sum(excl.values()), "==", ncand, sum(excl.values()) == ncand)
    assert sum(excl.values()) == ncand
    nev = sum(1 for c in cases if c["event"])
    out("retained intervals:", len(cases), "events:", nev, "censored:", len(cases) - nev)
    for k in ["event", "60 s", "cluster end", "duplicate flag", "blocked"]:
        out("  stop", k + ":", stops[k])
    out("duplicate rule: excluded", excl["duplicate flag"], "censored", stops["duplicate flag"])
    amb("ties at the stop time: an event (W' start) wins over a censoring at the same time "
        "(plan lists the event first) unless W' itself is flagged; observed ties: %s"
        % (dict(ties) or "none"))
    amb("no-follow-up means stop - E <= 0; own overlap tests W' first click <= E")

    if args.cases:
        with open(args.cases, "w") as fh:
            fh.write("sheet\tline\tE\tL\tevent\n")
            for c in cases:
                fh.write("%s\t%d\t%.9f\t%.9f\t%d\n" % (c["stem"], c["line"], float(c["E"]),
                                                       float(c["L"]), int(c["event"])))

    rs = risk_structure(cases)
    arr = sheet_arrays(sheets)
    evs = design(cases, rs, arr)

    # ---- descriptive
    O = sum(ev["key"][0] for ev in evs)
    Eown = sum(sum(m for k, m in ev["rs"].items() if k[0] == 1) / ev["n"] for ev in evs)
    out("O:", O, "E_own:", Eown, "O/E_own:", O / Eown if Eown else None)
    ev_by_tag = Counter(ev["tag"] for ev in evs)
    dom = max(sorted(ev_by_tag), key=lambda t: ev_by_tag[t])
    for label, keyf in (("date", lambda c: str(c["date"])), ("tag", lambda c: c["tag"])):
        groups = sorted(set(keyf(c) for c in cases))
        for g in groups:
            ni = sum(1 for c in cases if keyf(c) == g)
            ge = [ev for ev in evs if keyf(cases[ev["i"]]) == g]
            o = sum(ev["key"][0] for ev in ge)
            eo = sum(sum(m for k, m in ev["rs"].items() if k[0] == 1) / ev["n"] for ev in ge)
            out("by %s %s: intervals" % (label, g), ni, "events", len(ge), "O", o, "E_own", eo)
    out("dominant tag:", dom, "share of events:", ev_by_tag[dom] / len(evs),
        "share of cue events:", sum(ev["key"][0] for ev in evs if ev["tag"] == dom) / O if O else None)
    bins = ["[0, 0.2]", "(0.2, 0.5]", "(0.5, 1]"]
    for b in range(3):
        ob = sum(1 for ev in evs if ev["lag"] == b)
        eb = sum(ev["lagc"][b] / ev["n"] for ev in evs)
        out("lag bin %s: O" % bins[b], ob, "E_own", eb)

    # ---- full and base fits
    beta, ll, H, it, dfull = fit_full(evs)
    out("full model iterations:", it, "penalised loglik:", ll)
    for n, b in zip(NAMES, beta):
        out("  beta", n + ":", b, "HR", math.exp(b))
    dbase = model_data(evs, BASE)
    bb, llb, Hb, itb = fit(dbase, 4)
    out("base model iterations:", itb, "penalised loglik:", llb)
    for n, b in zip(NAMES[1:], bb):
        out("  base beta", n + ":", b)
    beta_on = beta[0]
    out("beta_on:", beta_on, "HR:", math.exp(beta_on))
    inv = inverse([[-v for v in row] for row in H])
    se = math.sqrt(inv[0][0])
    power = Phi(math.log(2) / se - 1.6449)
    out("SE(beta_on) (inverse penalised information):", se, "approx power at HR 2.0:", power)
    lo, hi = profile_ci(dfull, beta, ll)
    out("profile 95% CI beta_on (model-based, independent risk-set contributions):", lo, hi,
        "HR:", math.exp(lo), math.exp(hi))
    amb("profile bisection stops when bracket width <= 1e-6 and reports the bracket midpoint; "
        "penalty term for the fixed beta_on is kept in the profiled objective")

    # ---- held-out gain by date
    dates = sorted(set(ev["date"] for ev in evs))
    allg = []
    for d in dates:
        tr = [ev for ev in evs if ev["date"] != d]
        te = [ev for ev in evs if ev["date"] == d]
        bf, _, _, _ = fit(model_data(tr, FULL), 5)
        bB, _, _, _ = fit(model_data(tr, BASE), 4)
        lf = logp(model_data(te, FULL), bf)
        lb = logp(model_data(te, BASE), bB)
        g = [x - y for x, y in zip(lf, lb)]
        allg += g
        out("held-out date %s: events" % d, len(te), "gain (nats/event):", sum(g) / len(g),
            "train beta_on:", bf[0])
    gain = sum(allg) / len(allg)
    out("pooled held-out gain (nats/event):", gain)

    # ---- per-date fits and without dominant tag
    per_date_pos = True
    for d in dates:
        b1, _, _, _ = fit(model_data([ev for ev in evs if ev["date"] == d], FULL), 5)
        out("date-alone fit %s: beta_on" % d, b1[0], "HR", math.exp(b1[0]))
        per_date_pos = per_date_pos and b1[0] > 0
    bnd, _, _, _ = fit(model_data([ev for ev in evs if ev["tag"] != dom], FULL), 5)
    out("without dominant tag %s: events" % dom, sum(1 for ev in evs if ev["tag"] != dom),
        "beta_on", bnd[0], "HR", math.exp(bnd[0]))
    amb("'without the tag with the most events' drops that tag's strata (its intervals) only; "
        "other tags' risk sets are unaffected since strata are tags")

    # ---- sensitivities
    evs_c = design(cases, rs, arr, lo_cut=F(1, 5))
    bc, _, _, _ = fit(model_data(evs_c, FULL), 5)
    Oc = sum(ev["key"][0] for ev in evs_c)
    Ec = sum(sum(m for k, m in ev["rs"].items() if k[0] == 1) / ev["n"] for ev in evs_c)
    out("sensitivity cue window lag (0.2, 1): beta_on", bc[0], "HR", math.exp(bc[0]), "O", Oc, "E_own", Ec)
    amb("cue window '(0.2, 1]' implemented as a non-wearer first click in (t-1, t-0.2), i.e. lag in "
        "(0.2, 1) intersected with the primary (t-1, t]; b unchanged at (t-60, t-1]")
    arr_s = sheet_arrays(sheets, use=lambda r: not r.shared)
    evs_s = design(cases, rs, arr_s)
    bs, _, _, _ = fit(model_data(evs_s, FULL), 5)
    Os = sum(ev["key"][0] for ev in evs_s)
    Es = sum(sum(m for k, m in ev["rs"].items() if k[0] == 1) / ev["n"] for ev in evs_s)
    out("sensitivity shared-click screen (gate): beta_on", bs[0], "HR", math.exp(bs[0]), "O", Os, "E_own", Es)
    gate_pos = bs[0] > 0
    arr_se = sheet_arrays(sheets, use=lambda r: not (r.shared or r.echo))
    evs_se = design(cases, rs, arr_se)
    bse, _, _, _ = fit(model_data(evs_se, FULL), 5)
    Ose = sum(ev["key"][0] for ev in evs_se)
    Ese = sum(sum(m for k, m in ev["rs"].items() if k[0] == 1) / ev["n"] for ev in evs_se)
    out("sensitivity shared-click + echo-copy screens: beta_on", bse[0], "HR", math.exp(bse[0]),
        "O", Ose, "E_own", Ese)
    out("sensitivity without dominant tag %s: beta_on" % dom, bnd[0], "HR", math.exp(bnd[0]))
    c7, ex7, st7, _ = build_cases(sheets, "flag0711")
    rs7 = risk_structure(c7)
    evs7 = design(c7, rs7, arr)
    b7, _, _, _ = fit(model_data(evs7, FULL), 5)
    out("sensitivity 0711 duplicate rule: retained", ex7["retained"], "events",
        sum(1 for c in c7 if c["event"]), "dup excluded", ex7["duplicate flag"], "dup censored",
        st7["duplicate flag"], "beta_on", b7[0], "HR", math.exp(b7[0]),
        "O", sum(ev["key"][0] for ev in evs7))

    # ---- rotations
    res, r0 = run_rotations(sheets, cases, rs, args.rotations)
    assert abs(r0[1] - beta_on) < 1e-12 and r0[2] == O, ("integer path mismatch", r0, beta_on, O)
    out("rotation path check (u = 0 reproduces primary): ok")
    p_upper = p_lower = None
    if res:
        bets = [b for _, b, _ in res]
        Os_ = [o for _, _, o in res]
        R = len(res)
        p_upper = (1 + sum(1 for b in bets if b >= beta_on)) / (R + 1)
        p_lower = (1 + sum(1 for b in bets if b <= beta_on)) / (R + 1)
        out("rotations:", R, "E_rot (mean O_r):", sum(Os_) / R, "mean beta_on,r:", sum(bets) / R)
        out("p_upper:", p_upper, "p_lower:", p_lower)
        out("O / E_rot:", O / (sum(Os_) / R))
        out("first rotations (r, beta_on,r, O_r):",
            " ".join("(%d %.8f %d)" % x for x in res[:5]))
    else:
        out("rotations: 0, p_upper: None, p_lower: None, E_rot: None")

    v, under = verdict(len(evs), Eown, beta_on, p_upper, p_lower, gain, per_date_pos, gate_pos,
                       math.exp(hi), power)
    out("gates: beta_on>0", beta_on > 0, "p_upper<=0.05", p_upper is not None and p_upper <= 0.05,
        "gain>0", gain > 0, "each date beta_on>0", per_date_pos, "shared-click beta_on>0", gate_pos)
    out("VERDICT:", v + (" (underpowered: approximate power < 0.5)" if under else ""))


if __name__ == "__main__":
    main()
