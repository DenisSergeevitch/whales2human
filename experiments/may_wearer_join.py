"""Does the wearer's start into other codas (#737) transfer to the May 2018 tags (S04)?

Implements experiments/may-wearer-join-plan.md (frozen before scoring).

    python -I experiments/may_wearer_join.py "$D" [--rotations 499] [--cases FILE] [--procs 2]
    python -I experiments/may_wearer_join.py --test

D holds S04/*.xls (the 27 worksheets in experiments/inputs.sha256),
S01/DominicaCodas.csv and S19A/dswp-2014-2016-retagged-maor-2025.csv (date
convention check only). Needs xlrd==2.0.2 for the worksheets; everything else
is the standard library. Times are exact Fractions of the stored doubles.
"""
import argparse
import bisect
import csv
import datetime
import hashlib
import math
import random
import sys
from collections import Counter, defaultdict
from fractions import Fraction as F
from pathlib import Path

SEED = 20261221
ROTATIONS = 499
MS = F(1, 1000)
GAP_TOL = 2 * MS          # duplicate and echo screens
SHARED_TOL = MS           # shared-click screen
JOIN = F(30)              # cluster gap
HORIZON = F(60)           # follow-up cap and history window
BLOCK = F(7)              # unknown-end row: last listed click + 7 s
ONW = F(1)                # onset cue: first click in (t - 1, t]
ENDW = F(2)               # shortage cue: last click in (t - 2, t]
ECHO_LAG = F(1)
LAM = 1.0
POWER_HR = 2.0
HR_REFUTE = 1.5
LAGBINS = ((F(0), F(1, 5)), (F(1, 5), F(1, 2)), (F(1, 2), F(1)))  # [0,.2], (.2,.5], (.5,1]
CHI2_95 = 3.8415            # plan literal (was the exact 3.841458820694124 in the first scored run)
Z95 = 1.6449                # plan literal (was 1.6448536269514722 in the first scored run)
REASONS = ("focal unknown", "unknown end", "duplicate flag", "own overlap",
           "origin blocked", "no follow-up", "retained")
EXTRA_HASHES = {
    "S01/DominicaCodas.csv":
        "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45",
    "S19A/dswp-2014-2016-retagged-maor-2025.csv":
        "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
}


# ---------------------------------------------------------------- inputs

def sha_ok(path, sha):
    if hashlib.sha256(path.read_bytes()).hexdigest() != sha:
        raise SystemExit(f"checksum mismatch: {path.name}")


def doy_date(tag, year):
    return datetime.date(year, 1, 1) + datetime.timedelta(int(tag[2:5]) - 1)


def check_date_convention(root):
    """Day-of-year tag naming checked against S01 Date (joined via codaNUM2018)."""
    root = Path(root)
    for name, sha in EXTRA_HASHES.items():
        sha_ok(root / name, sha)
    dates = {}
    with (root / "S01/DominicaCodas.csv").open(encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            d, m, y = r["Date"].strip().replace("/", "-").split("-")
            dates[r["codaNUM2018"]] = datetime.date(int(y), int(m), int(d))
    per = defaultdict(Counter)
    with (root / "S19A/dswp-2014-2016-retagged-maor-2025.csv").open(
            encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            if r["codaNUM2018"] in dates:
                per[r["Tag"]][dates[r["codaNUM2018"]]] += 1
    for tag, c in per.items():
        d = c.most_common(1)[0][0]
        if d != doy_date(tag, d.year):
            raise SystemExit(f"date convention fails on {tag}: {d}")
    for t in ("sw115b", "sw133b", "sw134a"):
        if t in per and per[t].most_common(1)[0][0].year != 2016:
            raise SystemExit(f"{t} not in 2016")
    return len(per)


def load_s04(root):
    import xlrd
    root = Path(root)
    sheets = []
    for line in Path(__file__).with_name("inputs.sha256").read_text().splitlines():
        if not line.strip():
            continue
        sha, name = line.split()
        if not name.startswith("S04/"):
            continue
        path = root / name
        sha_ok(path, sha)
        sh = xlrd.open_workbook(str(path)).sheet_by_index(0)
        rows = []
        for j in range(1, sh.nrows):
            v = sh.row_values(j)
            rows.append(dict(line=j + 1, size=v[0], focal=v[1],
                             times=[F(t) for t in v[4:] if t != ""]))
        tag = path.stem.split("_")[0]
        sheets.append(dict(stem=path.stem, tag=tag,
                           date=doy_date(tag, 2018).isoformat(), rows=rows))
    return sheets


# ---------------------------------------------------------------- rows and screens

def gaps(times):
    return [b - a for a, b in zip(times, times[1:])]


def same_coda(r1, r2):
    t1, t2 = r1["times"], r2["times"]
    return (len(t1) == len(t2) and r1["size"] == r2["size"]
            and all(abs(a - b) <= GAP_TOL for a, b in zip(gaps(t1), gaps(t2))))


def prepare(sheets, dup_rule="any"):
    """Row records per sheet, duplicate flags and screen labels (labels only;
    the primary keeps screened rows). dup_rule 'any' (plan) or 'wearer' (0711)."""
    acc = Counter()
    out = []
    for s in sorted(sheets, key=lambda s: s["stem"]):
        roles = all(r["focal"] in (0, 1) and r["focal"] != "" for r in s["rows"])
        rows = []
        for r in s["rows"]:
            t = sorted(r["times"])
            unknown = (len(t) < 2 or r["size"] != len(t))
            rows.append(dict(line=r["line"], size=r["size"],
                             focal=(int(r["focal"]) if roles else None),
                             times=t, first=t[0] if t else None,
                             last=t[-1] if t else None, unknown=unknown,
                             flag=False, screen=""))
        out.append(dict(stem=s["stem"], tag=s["tag"], date=s["date"],
                        roles=roles, rows=rows))
        acc["rows_total"] += len(rows)
        acc["sheets"] += 1
        acc["sheets_no_roles"] += 0 if roles else 1
    for A in out:
        if not A["roles"]:
            continue
        for B in out:
            if B["date"] != A["date"] or B["tag"] == A["tag"]:
                continue
            for a in A["rows"]:
                if a["focal"] != 1 or a["unknown"]:
                    continue
                for b in B["rows"]:
                    if b["unknown"] or not b["times"]:
                        continue
                    if dup_rule == "wearer" and b["focal"] != 1:
                        continue
                    if same_coda(a, b):
                        a["flag"] = b["flag"] = True
    acc["flagged_rows"] = sum(r["flag"] for s in out for r in s["rows"])
    for s in out:
        if not s["roles"]:
            continue
        wear = [r for r in s["rows"] if r["focal"] == 1 and r["times"]]
        wclicks = [u for w in wear for u in w["times"]]
        for r in s["rows"]:
            if r["focal"] != 0 or not r["times"]:
                continue
            shared = any(sum(1 for t in r["times"]
                             if any(abs(t - u) <= SHARED_TOL for u in w["times"])) >= 2
                         for w in wear)
            if shared or any(abs(r["first"] - u) <= SHARED_TOL for u in wclicks):
                r["screen"] = "shared"
            elif any(same_coda(r, w) and 0 < r["first"] - w["first"] <= ECHO_LAG
                     for w in wear if not w["unknown"]):
                r["screen"] = "echo"
            acc["other_" + (r["screen"] or "kept")] += 1
    return out, acc


def clusters(rows):
    """[(start, end, [rows])] by (first click, line); join if first <= max last + 30 s."""
    cl = []
    for r in sorted((r for r in rows if r["times"]), key=lambda r: (r["first"], r["line"])):
        if cl and r["first"] <= cl[-1][1] + JOIN:
            cl[-1][1] = max(cl[-1][1], r["last"])
            cl[-1][2].append(r)
        else:
            cl.append([r["first"], r["last"], [r]])
    return [tuple(c) for c in cl]


SCREENS = {"none": (), "shared": ("shared",), "shared+echo": ("shared", "echo")}


def other_rows(s, screen="none"):
    drop = SCREENS[screen]
    return [r for r in s["rows"] if r["focal"] == 0 and r["times"] and r["screen"] not in drop]


def build(prep):
    """Cases (intervals), exclusion Counter, per-sheet context."""
    ivs, why, ctx = [], Counter(), {}
    dup_censored = 0
    for s in prep:
        cls = clusters(s["rows"])
        cl_of = {}
        for ci, (_, _, members) in enumerate(cls):
            for r in members:
                cl_of[r["line"]] = ci
        ctx[s["stem"]] = dict(sheet=s, clusters=cls)
        if not s["roles"]:
            why["focal unknown"] += len(s["rows"])
            continue
        blocks = [(r["first"], r["last"] + BLOCK) for r in s["rows"]
                  if r["unknown"] and r["times"]]
        flags = [(r["first"], r["last"]) for r in s["rows"] if r["flag"]]
        wear = sorted((r for r in s["rows"] if r["focal"] == 1 and r["times"]),
                      key=lambda r: (r["first"], r["line"]))
        why["_wearer_no_times"] += sum(1 for r in s["rows"] if r["focal"] == 1 and not r["times"])
        for k, W in enumerate(wear):
            nxt = wear[k + 1] if k + 1 < len(wear) else None
            if W["unknown"]:
                why["unknown end"] += 1
                continue
            E = W["last"]
            if W["flag"] or any(fs <= E and fe >= E - HORIZON for fs, fe in flags):
                why["duplicate flag"] += 1
                continue
            if nxt is not None and nxt["first"] <= E:
                why["own overlap"] += 1
                continue
            if any(a <= E < b for a, b in blocks):
                why["origin blocked"] += 1
                continue
            cend = cls[cl_of[W["line"]]][1]
            stop = min(E + HORIZON, cend)
            censors = [fs for fs, _ in flags if fs > E] + [a for a, _ in blocks if a > E]
            first_c = min(censors) if censors else None
            event = False
            reason = "60 s" if stop == E + HORIZON else "cluster end"
            if (nxt is not None and nxt["first"] <= stop
                    and (first_c is None or nxt["first"] < first_c)):
                stop, event, reason = nxt["first"], True, "event"
            elif first_c is not None and first_c < stop:
                stop = first_c
                reason = "blocked span"
                if any(fs == first_c for fs, _ in flags):
                    dup_censored += 1
                    reason = "flagged row"
            if stop <= E:
                why["no follow-up"] += 1
                continue
            why["retained"] += 1
            ivs.append(dict(stem=s["stem"], tag=s["tag"], date=s["date"], line=W["line"],
                            E=E, L=stop - E, event=event, stop=reason,
                            target=nxt["line"] if event else None))
    why["_dup_censored"] = dup_censored
    return ivs, why, ctx


def lists_for(c, screen="none", offs=None):
    """Sorted (onsets, known ends) of non-wearer rows and known wearer ends for one
    sheet context. offs: per-cluster offset (None = not rotated)."""
    s = c["sheet"]
    keep = {r["line"] for r in other_rows(s, screen)}
    on, end = [], []
    for ci, (a, b, members) in enumerate(c["clusters"]):
        u = offs[ci] if offs is not None else None
        for r in members:
            if r["line"] not in keep:
                continue
            f, l = r["first"], r["last"]
            if u is not None:
                back = (b - a) if f + u >= b else 0
                f, l = f + u - back, l + u - back
            on.append(f)
            if not r["unknown"]:
                end.append(l)
    own = [r["last"] for r in s["rows"] if r["focal"] == 1 and r["times"] and not r["unknown"]]
    return sorted(on), sorted(end), sorted(own)


# ---------------------------------------------------------------- covariates

def count_in(xs, lo, hi):
    """Number of x with lo < x <= hi."""
    return bisect.bisect_right(xs, hi) - bisect.bisect_right(xs, lo)


def covariates(t, on, end, own, lo_cue=F(0)):
    z_on = 1 if count_in(on, t - ONW, t - lo_cue) > 0 else 0
    z_end = 1 if count_in(end, t - ENDW, t) > 0 else 0
    a = math.log1p(count_in(end, t - HORIZON, t - ENDW))
    b = math.log1p(count_in(on, t - HORIZON, t - ONW))
    w = math.log1p(count_in(own, t - HORIZON, t))
    return (z_on, z_end, a, b, w)


def lag_bin(t, on):
    """Bin of t minus the latest onset in (t - 1, t], or None."""
    k = bisect.bisect_right(on, t)
    if k == 0 or on[k - 1] <= t - ONW:
        return None
    lag = t - on[k - 1]
    for i, (lo, hi) in enumerate(LAGBINS):
        if (lo <= lag if i == 0 else lo < lag) and lag <= hi:
            return i
    return None


def risk_sets(ivs):
    by_tag = defaultdict(list)
    for i, v in enumerate(ivs):
        by_tag[v["tag"]].append(i)
    out = []
    for tag in sorted(by_tag):
        idx = by_tag[tag]
        for i in idx:
            if ivs[i]["event"]:
                e = ivs[i]["L"]
                out.append((i, [j for j in idx if ivs[j]["L"] >= e], e))
    return out


def design(ivs, rs, L, lo_cue=F(0), lags=False):
    """Compressed risk sets: dict(date, tag, xs, ms, n, xe[, lagm, lage])."""
    out = []
    for i, R, e in rs:
        cnt = Counter()
        lb = [0, 0, 0]
        xe = lge = None
        for j in R:
            t = ivs[j]["E"] + e
            on, end, own = L[ivs[j]["stem"]]
            x = covariates(t, on, end, own, lo_cue)
            cnt[x] += 1
            if lags:
                g = lag_bin(t, on)
                if g is not None:
                    lb[g] += 1
                if j == i:
                    lge = g
            if j == i:
                xe = x
        xs = list(cnt)
        d = dict(date=ivs[i]["date"], tag=ivs[i]["tag"], xs=xs, ms=[cnt[x] for x in xs],
                 n=len(R), xe=xe)
        if lags:
            d["lagm"] = [v / len(R) for v in lb]
            d["lage"] = lge
        out.append(d)
    return out


# ---------------------------------------------------------------- Cox fit (as #737)

FULL, BASE = (0, 1, 2, 3, 4), (1, 2, 3, 4)


def _lp(d, which, beta):
    eta = [sum(beta[k] * x[c] for k, c in enumerate(which)) for x in d["xs"]]
    m = max(eta)
    lse = m + math.log(sum(mm * math.exp(h - m) for h, mm in zip(eta, d["ms"])))
    return sum(beta[k] * d["xe"][c] for k, c in enumerate(which)) - lse


def pen_loglik(D, which, beta, lam=LAM):
    return sum(_lp(d, which, beta) for d in D) - lam / 2 * sum(b * b for b in beta)


def grad_hess(D, which, beta, lam=LAM):
    p = len(which)
    g = [-lam * b for b in beta]
    H = [[(lam if r == c else 0.0) for c in range(p)] for r in range(p)]
    for d in D:
        Xs = [tuple(x[c] for c in which) for x in d["xs"]]
        eta = [sum(b * v for b, v in zip(beta, x)) for x in Xs]
        m = max(eta)
        wts = [mm * math.exp(h - m) for h, mm in zip(eta, d["ms"])]
        S = sum(wts)
        mu = [sum(wt * x[k] for wt, x in zip(wts, Xs)) / S for k in range(p)]
        for k in range(p):
            g[k] += d["xe"][which[k]] - mu[k]
        for r in range(p):
            for c in range(r, p):
                v = sum(wt * x[r] * x[c] for wt, x in zip(wts, Xs)) / S - mu[r] * mu[c]
                H[r][c] += v
                if c != r:
                    H[c][r] += v
    return g, H


def solve(A, b):
    n = len(b)
    M = [row[:] + [b[i]] for i, row in enumerate(A)]
    for c in range(n):
        piv = max(range(c, n), key=lambda r: abs(M[r][c]))
        M[c], M[piv] = M[piv], M[c]
        for r in range(n):
            if r != c:
                f = M[r][c] / M[c][c]
                for k in range(c, n + 1):
                    M[r][k] -= f * M[c][k]
    return [M[i][n] / M[i][i] for i in range(n)]


def fit(D, which, lam=LAM, fixed=None):
    """Newton-Raphson from 0. fixed=(k, value) holds coefficient k (position in which)."""
    p = len(which)
    beta = [0.0] * p
    if fixed is not None:
        beta[fixed[0]] = fixed[1]
    free = [k for k in range(p) if fixed is None or k != fixed[0]]
    cur = pen_loglik(D, which, beta, lam)
    for _ in range(100):
        g, H = grad_hess(D, which, beta, lam)
        step = solve([[H[r][c] for c in free] for r in free], [g[r] for r in free])
        # step halving (a safeguard only: a full Newton step is taken whenever it
        # does not lower the objective, so the optimum is unchanged)
        for _h in range(30):
            trial = beta[:]
            for k, s in zip(free, step):
                trial[k] += s
            new = pen_loglik(D, which, trial, lam)
            if new >= cur - 1e-12:
                break
            step = [s / 2 for s in step]
        beta, cur = trial, new
        if max(abs(s) for s in step) < 1e-10:
            break
    return beta


def heldout(D, full=FULL, base=BASE):
    dates = sorted({d["date"] for d in D})
    per, allg = {}, []
    for dt in dates:
        tr = [d for d in D if d["date"] != dt]
        te = [d for d in D if d["date"] == dt]
        if not tr or not te:
            continue
        bf, bb = fit(tr, full), fit(tr, base)
        g = [_lp(d, full, bf) - _lp(d, base, bb) for d in te]
        per[dt] = (len(te), sum(g) / len(g))
        allg += g
    return (sum(allg) / len(allg) if allg else None), per


def profile_ci(D, beta_hat):
    lmax = pen_loglik(D, FULL, beta_hat)

    def dev(b):
        bb = fit(D, FULL, fixed=(0, b))
        return 2 * (lmax - pen_loglik(D, FULL, bb)) - CHI2_95

    out = []
    for sgn in (-1, 1):
        lo, step = beta_hat[0], 0.5
        hi = lo + sgn * step
        while dev(hi) < 0:
            lo, hi = hi, hi + sgn * step
            if abs(hi) > 50:
                return None
        while abs(hi - lo) > 1e-6:
            mid = (lo + hi) / 2
            if dev(mid) < 0:
                lo = mid
            else:
                hi = mid
        out.append((lo + hi) / 2)
    return out[0], out[1]


def approx_power(D, beta_hat):
    _, H = grad_hess(D, FULL, beta_hat)
    e0 = solve(H, [1.0] + [0.0] * (len(FULL) - 1))
    se = math.sqrt(e0[0])
    pw = 0.5 * (1 + math.erf((math.log(POWER_HR) / se - Z95) / math.sqrt(2)))
    return se, pw


def e_own(D):
    return sum(sum(m * x[0] for x, m in zip(d["xs"], d["ms"])) / d["n"] for d in D)


def observed(D):
    return sum(d["xe"][0] for d in D)


# ---------------------------------------------------------------- rotation

def rotation_offsets(ctx, R, seed=SEED):
    """Per rotation: {stem: [offset or None per cluster]}."""
    rng = random.Random(seed)
    out = []
    stems = sorted(s for s in ctx if ctx[s]["sheet"]["roles"])
    for _ in range(R):
        rot = {}
        for stem in stems:
            offs = []
            for a, b, _ in ctx[stem]["clusters"]:
                L = b - a
                offs.append(F(rng.randrange(1000000), 1000000) * L if L > 0 else None)
            rot[stem] = offs
        out.append(rot)
    return out


_G = {}


def _rot_one(rot):
    ivs, rs, ctx = _G["ivs"], _G["rs"], _G["ctx"]
    L = {s: lists_for(ctx[s], "none", rot.get(s)) for s in ctx}
    Dr = design(ivs, rs, L)
    return fit(Dr, FULL)[0], observed(Dr)


def run_rotations(ivs, ctx, R, procs=1):
    _G.update(ivs=ivs, rs=risk_sets(ivs), ctx=ctx)
    offs = rotation_offsets(ctx, R)
    if procs > 1:
        import multiprocessing as mp
        with mp.get_context("fork").Pool(procs) as pool:
            res = pool.map(_rot_one, offs, chunksize=4)
    else:
        res = [_rot_one(o) for o in offs]
    return [r[0] for r in res], [r[1] for r in res]


# ---------------------------------------------------------------- verdict

def verdict(n_ev, eown, beta, p_lower, p_upper, gain, per_date_beta, beta_screen, ci_hi_hr):
    if n_ev < 100 or eown < 15:
        return "evidence gap"
    if (beta > 0 and p_upper is not None and p_upper <= 0.05 and gain is not None
            and gain > 0 and per_date_beta and all(b > 0 for b in per_date_beta.values())
            and beta_screen is not None and beta_screen > 0):
        return "supported (transferred, exploratory)"
    if ((beta <= 0 and ci_hi_hr is not None and ci_hi_hr < HR_REFUTE)
            or (beta < 0 and p_lower is not None and p_lower <= 0.05)):
        return "failed transfer"
    return "inconclusive"


# ---------------------------------------------------------------- analysis

def make_design(ivs, ctx, lo_cue=F(0), screen="none", lags=False):
    L = {s: lists_for(ctx[s], screen) for s in ctx}
    return design(ivs, risk_sets(ivs), L, lo_cue, lags)


def strat(D, ivs, key):
    rows = defaultdict(lambda: [0, 0, 0, 0.0])
    for v in ivs:
        rows[v[key]][0] += 1
        rows[v[key]][1] += v["event"]
    for d in D:
        rows[d[key]][2] += d["xe"][0]
        rows[d[key]][3] += sum(m * x[0] for x, m in zip(d["xs"], d["ms"])) / d["n"]
    return dict(rows)


def fmt(b):
    return ", ".join(f"{x:.8f}" for x in b)


def analyse(sheets, R=ROTATIONS, out=print, cases=None, procs=1):
    prep, acc = prepare(sheets)
    ivs, why, ctx = build(prep)
    n_wear_rows = sum(1 for s in prep if s["roles"] for r in s["rows"]
                      if r["focal"] == 1 and r["times"])
    n_nr = sum(len(s["rows"]) for s in prep if not s["roles"])
    out(f"sheets {acc['sheets']}, without roles {acc['sheets_no_roles']} "
        f"({n_nr} rows; their rows count only for duplicate flags)")
    out(f"rows {acc['rows_total']}; unknown-end rows "
        f"{sum(r['unknown'] for s in prep for r in s['rows'])}; flagged rows {acc['flagged_rows']} "
        f"(lines: {', '.join(s['stem'] + ':' + str(r['line']) for s in prep for r in s['rows'] if r['flag'])})")
    out(f"wearer rows without click times: {why['_wearer_no_times']}")
    out(f"non-wearer rows in role sheets (labels; primary keeps all): unscreened {acc['other_kept']}, "
        f"shared {acc['other_shared']}, echo {acc['other_echo']}")
    tot = sum(why[r] for r in REASONS)
    out("candidates (wearer rows with times in role sheets + all rows of sheets without roles): "
        + ", ".join(f"{r} {why[r]}" for r in REASONS)
        + f"; total {tot} = {n_wear_rows} + {n_nr}: "
        + ("OK" if tot == n_wear_rows + n_nr else "MISMATCH"))
    out(f"duplicate rule: excluded {why['duplicate flag']} cases, censored {why['_dup_censored']}")
    if cases:
        with open(cases, "w") as f:
            f.write("sheet\tline\tE\tL\tevent\n")
            for v in ivs:
                f.write(f"{v['stem']}\t{v['line']}\t{float(v['E']):.9f}\t"
                        f"{float(v['L']):.9f}\t{int(v['event'])}\n")
    D = make_design(ivs, ctx, lags=True)
    n_ev = len(D)
    O, Eo = observed(D), e_own(D)
    out(f"intervals {len(ivs)}, events {n_ev}, O {O}, E_own {Eo:.8f}, O/E_own {O / Eo:.8f}")
    out("follow-up stops: " + ", ".join(f"{k} {c}" for k, c in sorted(Counter(v["stop"] for v in ivs).items())))
    for key in ("date", "tag"):
        for k, (ni, ne, o, eo) in sorted(strat(D, ivs, key).items()):
            out(f"  {key} {k}: intervals {ni}, events {ne}, O {o}, E_own {eo:.8f}")
    for g, (lo, hi) in enumerate(LAGBINS):
        og = sum(1 for d in D if d["lage"] == g)
        eg = sum(d["lagm"][g] for d in D)
        out(f"  lag bin {'[' if g == 0 else '('}{float(lo)}, {float(hi)}]: O {og}, "
            f"E_own {eg:.8f}, O/E_own {og / eg if eg else float('nan'):.8f}")
    b_full, b_base = fit(D, FULL), fit(D, BASE)
    out(f"full beta (z_on, z_end, a, b, w) = {fmt(b_full)}; HR {math.exp(b_full[0]):.8f}")
    out(f"base beta (z_end, a, b, w) = {fmt(b_base)}")
    gain, per = heldout(D)
    out(f"held-out gain {gain:.8f} nats/event; " + "; ".join(
        f"{d}: n {n}, {g:.8f}" for d, (n, g) in sorted(per.items())))
    per_date = {}
    for dt in sorted({d["date"] for d in D}):
        Dd = [d for d in D if d["date"] == dt]
        per_date[dt] = fit(Dd, FULL)[0]
        out(f"  beta_on on {dt} alone {per_date[dt]:.8f} (HR {math.exp(per_date[dt]):.8f}); "
            f"events {len(Dd)}, O {observed(Dd)}, E_own {e_own(Dd):.8f}")
    ev_tag = Counter(d["tag"] for d in D)
    dom = ev_tag.most_common(1)[0][0]
    D_nodom = [d for d in D if d["tag"] != dom]
    b_nodom = fit(D_nodom, FULL)[0]
    out(f"dominant tag {dom}: {ev_tag[dom]} of {n_ev} events, "
        f"{sum(d['xe'][0] for d in D if d['tag'] == dom)} of {O} cue events; "
        f"beta_on without it {b_nodom:.8f} (HR {math.exp(b_nodom):.8f}), events {len(D_nodom)}, "
        f"O {observed(D_nodom)}, E_own {e_own(D_nodom):.8f}")
    ci = profile_ci(D, b_full)
    ci_hr = (math.exp(ci[0]), math.exp(ci[1])) if ci else None
    out(f"profile 95% interval for HR: {ci_hr[0]:.8f} to {ci_hr[1]:.8f}" if ci_hr
        else "profile CI: none")
    se, pw = approx_power(D, b_full)
    out(f"approx SE(beta_on) {se:.8f}; approx power at HR {POWER_HR}: {pw:.8f}")
    Ds = make_design(ivs, ctx, screen="shared")
    b_s = fit(Ds, FULL)
    out(f"shared-click screen (gate): O {observed(Ds)}, E_own {e_own(Ds):.8f}, "
        f"beta_on {b_s[0]:.8f} (HR {math.exp(b_s[0]):.8f})")
    p_lower = p_upper = None
    if R > 0:
        bs, Os = run_rotations(ivs, ctx, R, procs)
        Erot = sum(Os) / R
        p_lower = (1 + sum(b <= b_full[0] for b in bs)) / (R + 1)
        p_upper = (1 + sum(b >= b_full[0] for b in bs)) / (R + 1)
        out(f"rotations {R}: E_rot {Erot:.8f}, O/E_rot {O / Erot if Erot else float('nan'):.8f}, "
            f"mean beta_r {sum(bs) / R:.8f}, p_upper {p_upper:.6f}, p_lower {p_lower:.6f}")
    else:
        out("rotations 0: p unknown")
    v = verdict(n_ev, Eo, b_full[0], p_lower, p_upper, gain, per_date, b_s[0],
                ci_hr[1] if ci_hr else None)
    out(f"VERDICT: {v}" + (" (approximate power < 0.5: underpowered)"
                           if pw < 0.5 and not v.startswith("supported") else ""))
    out("sensitivity (no gate):")
    D2 = make_design(ivs, ctx, lo_cue=F(1, 5))
    b2 = fit(D2, FULL)
    g2, _ = heldout(D2)
    out(f"  cue (0.2, 1]: O {observed(D2)}, E_own {e_own(D2):.8f}, beta_on {b2[0]:.8f} "
        f"(HR {math.exp(b2[0]):.8f}), gain {g2:.8f}")
    gs, _ = heldout(Ds)
    out(f"  shared-click screen: gain {gs:.8f}")
    De = make_design(ivs, ctx, screen="shared+echo")
    be = fit(De, FULL)
    out(f"  shared+echo screens: O {observed(De)}, E_own {e_own(De):.8f}, beta_on {be[0]:.8f} "
        f"(HR {math.exp(be[0]):.8f})")
    g_nd, per_nd = heldout(D_nodom)
    out(f"  without {dom} (refitted): beta_on {b_nodom:.8f}; held-out gain {g_nd:.8f}; "
        + "; ".join(f"{d}: n {n}, {g:.8f}" for d, (n, g) in sorted(per_nd.items())))
    prep2, acc2 = prepare(sheets, dup_rule="wearer")
    ivs2, why2, ctx2 = build(prep2)
    Dw = make_design(ivs2, ctx2)
    bw = fit(Dw, FULL)
    out(f"  0711 duplicate rule (wearer-wearer): flagged rows {acc2['flagged_rows']}, "
        f"excluded {why2['duplicate flag']}, intervals {len(ivs2)}, events {len(Dw)}, "
        f"O {observed(Dw)}, E_own {e_own(Dw):.8f}, beta_on {bw[0]:.8f} (HR {math.exp(bw[0]):.8f})")
    return dict(ivs=ivs, why=why, D=D, beta=b_full, gain=gain, per=per, per_date=per_date,
                O=O, Eown=Eo, p_lower=p_lower, p_upper=p_upper, verdict=v, ci_hr=ci_hr,
                power=pw, ctx=ctx)


def posthoc(sheets, out=print):
    """Post hoc (added after the frozen run): the pre-registered lag split by date
    and by tag, plus lag bins 1-2 s and 2-3 s (onset ages beyond the cue window)."""
    prep, _ = prepare(sheets)
    ivs, _, ctx = build(prep)
    rs = risk_sets(ivs)
    L = {s: lists_for(ctx[s]) for s in ctx}
    bins = list(LAGBINS) + [(F(1), F(2)), (F(2), F(3))]

    def latest_age(t, on):
        k = bisect.bisect_right(on, t)
        return None if k == 0 else t - on[k - 1]

    def b_of(age):
        if age is None:
            return None
        for i, (lo, hi) in enumerate(bins):
            if (lo <= age if i == 0 else lo < age) and age <= hi:
                return i
        return None
    tab = defaultdict(lambda: [[0, 0.0] for _ in bins])
    for i, R, e in rs:
        v = ivs[i]
        cnt = [0] * len(bins)
        for j in R:
            g = b_of(latest_age(ivs[j]["E"] + e, L[ivs[j]["stem"]][0]))
            if g is not None:
                cnt[g] += 1
        ge = b_of(latest_age(v["E"] + e, L[v["stem"]][0]))
        for key in ("all", v["date"], v["tag"]):
            for g in range(len(bins)):
                tab[key][g][1] += cnt[g] / len(R)
            if ge is not None:
                tab[key][ge][0] += 1
    best = None
    for sh in prep:
        if not sh["roles"]:
            continue
        wc = sorted(u for r in sh["rows"] if r["focal"] == 1 for u in r["times"])
        for r in sh["rows"]:
            if r["focal"] != 0:
                continue
            for t in r["times"]:
                k = bisect.bisect_left(wc, t)
                for u in wc[max(0, k - 1):k + 1]:
                    d = abs(t - u)
                    if best is None or d < best[0]:
                        best = (d, sh["stem"], r["line"])
    if best:
        out(f"POST HOC: closest non-wearer click to any wearer click in the same sheet: "
            f"{float(best[0]) * 1000:.3f} ms ({best[1]} line {best[2]})")
    out("POST HOC: age of the latest non-wearer first click at the event (O / E_own)")
    out("  unit        " + "  ".join(f"{'[' if g == 0 else '('}{float(lo)}, {float(hi)}]"
                                     for g, (lo, hi) in enumerate(bins)))
    for key in ["all"] + sorted(k for k in tab if k != "all"):
        out(f"  {key:11s} " + "  ".join(f"{o} / {e:.2f}" for o, e in tab[key]))


# ---------------------------------------------------------------- self-tests

def srow(line, focal, t0, n=5, gap="0.2", size=None):
    g = F(gap)
    times = [F(t0) + k * g for k in range(n)]
    return dict(line=line, size=float(n if size is None else size), focal=float(focal),
                times=times)


def synth(mode, seed, tag="sw900a", date="2030-01-01", n=200):
    """Wearer with an own cycle; non-wearer onsets at random. mode 'join': the
    wearer starts 0.1-0.9 s after a non-wearer onset when one falls in its gap;
    'reverse': the wearer never starts within 1 s after a non-wearer onset."""
    rng = random.Random(seed)
    rows, line = [], 2
    others, tt = [], F(0)
    while tt < n * 7:
        tt += F(rng.randrange(2000, 9000), 1000)
        others.append(tt)
    for o in others:
        rows.append(srow(line, 0, o, n=4, gap="0.15"))
        line += 1
    t = F(0)
    for _ in range(n):
        start = t + F(rng.randrange(1500, 9000), 1000)
        if mode == "join":
            nxt = [o for o in others if t < o < start]
            if nxt and rng.random() < 0.8:
                start = nxt[0] + F(rng.randrange(100, 900), 1000)
        elif mode == "reverse":
            while any(o <= start < o + 1 for o in others):
                start += F(1, 4)
        rows.append(srow(line, 1, start, n=5, gap="0.2"))
        line += 1
        t = start + F("0.8")
    return dict(stem=f"{tag}_Coda_1", tag=tag, date=date, rows=rows)


def self_test():
    ok = True

    def check(cond, msg):
        nonlocal ok
        print(("PASS " if cond else "FAIL ") + msg)
        ok = ok and cond

    on = [F(10)]
    check(covariates(F(10), on, [], [])[0] == 1, "onset exactly at t sets z_on")
    check(covariates(F(10) - F(1, 10**9), on, [], [])[0] == 0, "onset after t never sets z_on")
    check(covariates(F(11), on, [], [])[0] == 0, "onset exactly at t - 1 is outside (t-1, t]")
    check(covariates(F(10) - F(1, 10**9), [], [F(10)], [])[1] == 0, "end after t never sets z_end")
    check(covariates(F(10), [], [F(10)], [])[1] == 1, "end exactly at t sets z_end")
    # clicks after t cannot enter: a cue row whose later clicks run past t
    t = F(20)
    r_short = dict(line=3, size=4.0, focal=0.0, times=[F("19.5") + k * F("0.1") for k in range(4)])
    r_long = dict(line=3, size=4.0, focal=0.0, times=[F("19.5") + k * F("0.4") for k in range(4)])
    W = srow(2, 1, "0")
    xs = []
    for r in (r_short, r_long):
        prep, _ = prepare([dict(stem="sw900a_Coda_1", tag="sw900a", date="2030-01-01",
                                rows=[W, r])])
        _, _, ctx = build(prep)
        xs.append(covariates(t, *lists_for(ctx["sw900a_Coda_1"])))
    check(xs[0][0] == xs[1][0] == 1 and xs[0][3] == xs[1][3] and xs[0][4] == xs[1][4],
          "moving a cue row's later clicks past t leaves z_on, b, w unchanged")
    check(xs[0][1] == 1 and xs[1][1] == 0, "a cue row ending after t leaves z_end")
    check(lag_bin(F(10), [F("9.9")]) == 0 and lag_bin(F(10), [F("9.7")]) == 1
          and lag_bin(F(10), [F("9.3")]) == 2 and lag_bin(F(10), [F(9)]) is None,
          "lag bins")

    def one(rows, dup_rows=None):
        sh = [dict(stem="sw900a_Coda_1", tag="sw900a", date="2030-01-01", rows=rows)]
        if dup_rows:
            sh.append(dict(stem="sw900b_Coda_1", tag="sw900b", date="2030-01-01", rows=dup_rows))
        prep, _ = prepare(sh)
        return build(prep)

    ivs, why, _ = one([srow(2, 1, "0"), srow(3, 1, "10")], [srow(2, 0, "50", gap="0.2")])
    check(why["duplicate flag"] == 2, "flagged W excludes (both wearer rows match the other tag)")
    W1, W2 = srow(2, 1, "0"), srow(3, 1, "20")
    F1 = srow(4, 0, "10", n=3, gap="0.3")
    ivs, why, _ = one([W1, W2, F1], [srow(2, 1, "100", n=3, gap="0.3")])
    r0 = [v for v in ivs if v["line"] == 2]
    check(len(r0) == 1 and not r0[0]["event"] and r0[0]["L"] == F(10) - F("0.8"),
          "flagged row starting inside follow-up censors at its first click")
    check(why["duplicate flag"] == 2, "flagged row in [E-60, E] excludes the later origin")
    ivs, why, _ = one([srow(2, 1, "0"), srow(3, 1, "5", n=6, gap="0.11")],
                      [srow(2, 1, "300", n=6, gap="0.11")])
    r0 = [v for v in ivs if v["line"] == 2]
    check(len(r0) == 1 and not r0[0]["event"] and r0[0]["L"] == F(5) - F("0.8")
          and why["duplicate flag"] == 2, "flagged W' censors at its start, never an event")
    ivs, why, _ = one([srow(2, 1, "0", size=6), srow(3, 1, "10")])
    check(why["unknown end"] == 1, "unknown-end W excluded")
    ivs, why, ctx = one([srow(2, 0, "0", size=7), srow(3, 1, "1"), srow(4, 1, "20")])
    check(why["origin blocked"] == 1, "origin inside a blocked span excluded")
    on_, end_, _ = lists_for(ctx["sw900a_Coda_1"])
    check(on_ == [F(0)] and end_ == [], "unknown-end other row gives an onset but no end")
    ivs, why, _ = one([srow(2, 1, "0"), srow(3, 1, "0.5")])
    check(why["own overlap"] == 1, "own overlap excluded")
    ivs, why, _ = one([srow(2, 1, "0"), srow(3, 0, "5", size=9), srow(4, 1, "9")])
    r0 = [v for v in ivs if v["line"] == 2]
    check(len(r0) == 1 and not r0[0]["event"] and r0[0]["L"] == F(5) - F("0.8"),
          "unknown-end other row censors follow-up at its first click (blocked span)")
    rows = [srow(2, 1, "0"), srow(3, 0, "2.0005", n=5, gap="0.2"), srow(4, 1, "2")]
    prep, acc = prepare([dict(stem="sw900a_Coda_1", tag="sw900a", date="2030-01-01", rows=rows)])
    ivs, why, ctx = build(prep)
    c = ctx["sw900a_Coda_1"]
    check(acc["other_shared"] == 1 and lists_for(c, "shared")[0] == []
          and lists_for(c, "none")[0] == [F("2.0005")],
          "shared-click row kept in primary, removed by the screen")
    prep, _ = prepare([synth("join", 1)])
    ivs, why, _ = build(prep)
    nw = sum(1 for r in prep[0]["rows"] if r["focal"] == 1)
    check(sum(why[r] for r in REASONS) == nw, "accounting reconciles")

    def beta_of(mode):
        shs = [synth(mode, 11, tag="sw900a", date="2030-01-01"),
               synth(mode, 12, tag="sw901a", date="2030-01-02")]
        prep, _ = prepare(shs)
        ivs, _, ctx = build(prep)
        D = make_design(ivs, ctx)
        return D, fit(D, FULL)
    D, b = beta_of("join")
    check(b[0] > 0, f"planted join gives beta_on > 0 ({b[0]:.3f})")
    D, b = beta_of("reverse")
    check(b[0] < 0, f"planted reverse effect gives beta_on < 0 ({b[0]:.3f})")
    pd = {d: fit([x for x in D if x["date"] == d], FULL)[0] for d in {x["date"] for x in D}}
    g, _ = heldout(D)
    v = verdict(len(D), e_own(D), b[0], 0.002, 0.99, g, pd, b[0], 0.9)
    check(not v.startswith("supported"), f"reverse effect never 'supported' ({v})")
    check(not verdict(500, 50, 0.5, None, None, 0.1, {"x": 1}, 0.5, 3).startswith("supported"),
          "rotations = 0 (p None) cannot be supported")
    check(verdict(500, 50, 0.5, 0.99, 0.01, 0.1, {"x": 1, "y": 0.2}, 0.5, 3).startswith("supported"),
          "all gates met gives supported")
    check(not verdict(500, 50, 0.5, 0.99, 0.01, 0.1, {"x": 1, "y": 0.2}, -0.1, 3).startswith("supported"),
          "failing shared-click gate blocks supported")
    check(not verdict(500, 50, 0.5, 0.99, 0.01, 0.1, {"x": 1, "y": -0.2}, 0.5, 3).startswith("supported"),
          "a negative date blocks supported")
    check(verdict(500, 10, 0.5, 0.99, 0.01, 0.1, {"x": 1}, 0.5, 3) == "evidence gap",
          "E_own < 15 is an evidence gap")
    check(verdict(500, 50, -0.1, 0.4, 0.6, -0.01, {"x": -1}, -0.1, 1.4) == "failed transfer",
          "beta <= 0 with HR upper < 1.5 fails")
    # Newton vs grid on a small example
    D, _ = beta_of("join")
    Ds = D[:40]
    bn = fit(Ds, FULL)
    best = [0.0] * 5
    grid = [k / 10 for k in range(-40, 41)]
    for _ in range(4):
        for k in range(5):
            best[k] = max(grid, key=lambda gg: pen_loglik(
                Ds, FULL, [gg if q == k else best[q] for q in range(5)]))
    check(pen_loglik(Ds, FULL, bn) >= pen_loglik(Ds, FULL, best) - 1e-9,
          "Newton optimum at least as good as the coordinate grid")
    gN, _ = grad_hess(Ds, FULL, bn)
    check(max(abs(x) for x in gN) < 1e-8, "penalised score is zero at the Newton optimum")
    # compressed and uncompressed designs give the same objective
    Du = [dict(d, xs=[x for x, m in zip(d["xs"], d["ms"]) for _ in range(m)],
               ms=[1] * d["n"]) for d in Ds]
    check(abs(pen_loglik(Ds, FULL, bn) - pen_loglik(Du, FULL, bn)) < 1e-9,
          "compressed and uncompressed designs agree")
    # rotation keeps every row and moves rows as blocks within the cluster span
    prep, _ = prepare([synth("join", 3)])
    _, _, ctx = build(prep)
    rot = rotation_offsets(ctx, 2, seed=5)
    s = prep[0]["stem"]
    on0, end0, _ = lists_for(ctx[s])
    on1, end1, _ = lists_for(ctx[s], "none", rot[0][s])
    cl = ctx[s]["clusters"]
    check(len(on1) == len(on0) and len(end1) == len(end0), "rotation keeps every non-wearer row")
    check(all(any(a <= x < b for a, b, _ in cl) for x in on1),
          "rotated onsets stay inside their cluster span")
    print("SELF-TEST", "OK" if ok else "FAILED")
    return ok


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("root", nargs="?")
    ap.add_argument("--rotations", type=int, default=ROTATIONS)
    ap.add_argument("--procs", type=int, default=1)
    ap.add_argument("--cases")
    ap.add_argument("--test", action="store_true")
    ap.add_argument("--posthoc", action="store_true")
    a = ap.parse_args()
    if a.test or not a.root:
        sys.exit(0 if self_test() else 1)
    n = check_date_convention(a.root)
    print(f"date convention checked on {n} S19A tags against S01 Date: OK")
    sheets = load_s04(a.root)
    if a.posthoc:
        posthoc(sheets)
        return
    analyse(sheets, R=a.rotations, cases=a.cases, procs=a.procs)


if __name__ == "__main__":
    main()
