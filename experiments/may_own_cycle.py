"""Does the own-cycle reply shortage transfer to the May 2018 tags (S04)?

Implements experiments/may-own-cycle-plan.md (frozen before scoring).

    python -I experiments/may_own_cycle.py "$D" [--rotations 499] [--cases FILE]
    python -I experiments/may_own_cycle.py --test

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
CUE = F(2)                # cue window (t - 2, t]
ECHO_LAG = F(1)
LAM = 1.0
S19A_HR = 0.78
CHI2_95 = 3.841458820694124
Z95 = 1.6448536269514722
REASONS = ("focal unknown", "unknown end", "duplicate flag", "own overlap",
           "origin blocked", "no follow-up", "retained")
EXTRA_HASHES = {
    "S01/DominicaCodas.csv":
        "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45",
    "S19A/dswp-2014-2016-retagged-maor-2025.csv":
        "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
}
# Implementation correction (review finding 1, after the first scored run): the
# overlapping sw140b views omitted from scoring are still read, for the cross-view
# duplicate screen only (repository rule: a study crediting calls to wearers must
# exclude disputed credits). They supply no case, covariate or rotation draw.
# Hashes as recorded in experiments/sensor-shape.sha256.
SCREEN_ONLY = {
    "sw140b_Coda_19": "899236241eaf8ebbba5df1648f170f94a2526aa5f1d841ba1b4874f18fd08aa6",
    "sw140b_Coda_21": "c46ecc57ed14c8db3d431ca5daae0f24ffbe02e5961b6ce598ac75f64a693905",
    "sw140b_Coda_26": "a72d80f5bac98c06c2448113b9089054c76db4dd2186da975b06e4679fd272ea",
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


def load_s04(root, screen_views=True):
    import xlrd
    root = Path(root)
    sheets = []
    listed = []
    for line in Path(__file__).with_name("inputs.sha256").read_text().splitlines():
        if not line.strip():
            continue
        sha, name = line.split()
        if name.startswith("S04/"):
            listed.append((sha, name, False))
    if screen_views:
        listed += [(sha, f"S04/{stem}.xls", True) for stem, sha in sorted(SCREEN_ONLY.items())]
    for sha, name, screen_only in listed:
        path = root / name
        sha_ok(path, sha)
        sh = xlrd.open_workbook(str(path)).sheet_by_index(0)
        rows = []
        for j in range(1, sh.nrows):
            v = sh.row_values(j)
            rows.append(dict(line=j + 1, size=v[0], focal=v[1],
                             ipi=(F(round(v[3] * 100), 100) if v[3] != "" else None),
                             times=[F(t) for t in v[4:] if t != ""]))
        tag = path.stem.split("_")[0]
        sheets.append(dict(stem=path.stem, tag=tag, screen_only=screen_only,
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
    """Annotate rows in place-free copies. Returns list of sheet records and an
    accounting Counter. dup_rule 'any' (plan) or 'wearer' (0711 sensitivity)."""
    acc = Counter()
    out = []
    for s in sorted(sheets, key=lambda s: s["stem"]):
        roles = all(r["focal"] in (0, 1) and r["focal"] != "" for r in s["rows"])
        rows = []
        for r in s["rows"]:
            t = sorted(r["times"])
            unknown = (len(t) < 2 or r["size"] != len(t))
            rows.append(dict(line=r["line"], size=r["size"], ipi=r.get("ipi"),
                             focal=(int(r["focal"]) if roles else None),
                             times=t, first=t[0] if t else None,
                             last=t[-1] if t else None, unknown=unknown,
                             flag=False, screen=""))
        so = s.get("screen_only", False)
        out.append(dict(stem=s["stem"], tag=s["tag"], date=s["date"],
                        roles=roles, rows=rows, screen_only=so))
        if so:
            acc["screen_sheets"] += 1
            acc["screen_rows"] += len(rows)
            continue
        acc["rows_total"] += len(rows)
        acc["sheets"] += 1
        acc["sheets_no_roles"] += 0 if roles else 1
    # cross-view duplicates: wearer row vs a row of any role on another tag, same date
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
    acc["flagged_rows"] = sum(r["flag"] for s in out if not s["screen_only"] for r in s["rows"])
    acc["flagged_screen_rows"] = sum(r["flag"] for s in out if s["screen_only"] for r in s["rows"])
    # non-wearer screens
    for s in out:
        if not s["roles"] or s["screen_only"]:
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


def cov_rows(s):
    """Retained non-wearer rows (covariates and rotation) and usable wearer rows."""
    oth = [r for r in s["rows"] if r["focal"] == 0 and not r["unknown"] and not r["screen"]]
    own = [r for r in s["rows"] if r["focal"] == 1 and not r["unknown"]]
    return oth, own


def build(prep):
    """Cases (intervals), exclusion Counter, per-sheet context."""
    ivs, why, ctx = [], Counter(), {}
    dup_censored = 0
    for s in prep:
        if s.get("screen_only"):
            continue                      # duplicate screen only: no case, covariate or draw
        cls = clusters(s["rows"])
        cl_of = {}
        for ci, (_, _, members) in enumerate(cls):
            for r in members:
                cl_of[r["line"]] = ci
        oth, own = cov_rows(s)
        ctx[s["stem"]] = dict(sheet=s, clusters=cls,
                              oth=sorted(r["last"] for r in oth),
                              own=sorted(r["last"] for r in own))
        if not s["roles"]:
            why["focal unknown"] += len(s["rows"])  # roles unknown: every row a possible wearer row
            continue
        blocks = [(r["first"], r["last"] + BLOCK) for r in s["rows"]
                  if r["unknown"] and r["times"]]
        flags = [(r["first"], r["last"]) for r in s["rows"] if r["flag"]]
        wear = sorted((r for r in s["rows"] if r["focal"] == 1 and r["times"]),
                      key=lambda r: (r["first"], r["line"]))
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
            if any(a <= E <= b for a, b in blocks):
                why["origin blocked"] += 1
                continue
            cend = cls[cl_of[W["line"]]][1]
            stop = min(E + HORIZON, cend)
            censors = [fs for fs, _ in flags if fs > E] + [a for a, _ in blocks if a > E]
            first_c = min(censors) if censors else None
            event = False
            if nxt is not None and nxt["first"] <= stop and (first_c is None or nxt["first"] < first_c):
                stop, event = nxt["first"], True
            elif first_c is not None and first_c < stop:
                stop = first_c
                if any(fs == first_c for fs, _ in flags):
                    dup_censored += 1
            if stop <= E:
                why["no follow-up"] += 1
                continue
            why["retained"] += 1
            ivs.append(dict(stem=s["stem"], tag=s["tag"], date=s["date"], line=W["line"],
                            E=E, L=stop - E, event=event,
                            target=nxt["line"] if event else None))
    why["_dup_censored"] = dup_censored
    return ivs, why, ctx


# ---------------------------------------------------------------- covariates

def count_in(xs, lo, hi):
    """Number of x with lo < x <= hi."""
    return bisect.bisect_right(xs, hi) - bisect.bisect_right(xs, lo)


def covariates(t, oth, own, lo_cue=F(0)):
    z = 1 if count_in(oth, t - CUE, t - lo_cue) > 0 else 0
    a = math.log1p(count_in(oth, t - HORIZON, t - CUE))
    w = math.log1p(count_in(own, t - HORIZON, t))
    return z, a, w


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


def design(ivs, rs, oth_of, own_of, lo_cue=F(0)):
    out = []
    for i, R, e in rs:
        X = [covariates(ivs[j]["E"] + e, oth_of[ivs[j]["stem"]], own_of[ivs[j]["stem"]], lo_cue)
             for j in R]
        out.append((ivs[i]["date"], ivs[i]["tag"], X, R.index(i)))
    return out


# ---------------------------------------------------------------- Cox fit (as #465)

def cols(X, which):
    return [tuple(x[k] for k in which) for x in X]


def pen_loglik(D, which, beta, lam=LAM):
    tot = 0.0
    for _, _, X, pos in D:
        eta = [sum(b * v for b, v in zip(beta, x)) for x in cols(X, which)]
        m = max(eta)
        tot += eta[pos] - (m + math.log(sum(math.exp(h - m) for h in eta)))
    return tot - lam / 2 * sum(b * b for b in beta)


def grad_hess(D, which, beta, lam=LAM):
    p = len(which)
    g = [-lam * b for b in beta]
    H = [[(lam if r == c else 0.0) for c in range(p)] for r in range(p)]
    for _, _, X, pos in D:
        Xs = cols(X, which)
        eta = [sum(b * v for b, v in zip(beta, x)) for x in Xs]
        m = max(eta)
        wts = [math.exp(h - m) for h in eta]
        S = sum(wts)
        mu = [sum(wt * x[k] for wt, x in zip(wts, Xs)) / S for k in range(p)]
        for k in range(p):
            g[k] += Xs[pos][k] - mu[k]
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
    """Newton-Raphson. fixed=(k, value) holds coefficient k (position in which) fixed."""
    p = len(which)
    beta = [0.0] * p
    if fixed is not None:
        beta[fixed[0]] = fixed[1]
    free = [k for k in range(p) if fixed is None or k != fixed[0]]
    for _ in range(100):
        g, H = grad_hess(D, which, beta, lam)
        step = solve([[H[r][c] for c in free] for r in free], [g[r] for r in free])
        for k, s in zip(free, step):
            beta[k] += s
        if max(abs(s) for s in step) < 1e-10:
            break
    return beta


def logp(D, which, beta):
    out = []
    for date, _, X, pos in D:
        eta = [sum(b * v for b, v in zip(beta, x)) for x in cols(X, which)]
        m = max(eta)
        out.append((date, eta[pos] - (m + math.log(sum(math.exp(h - m) for h in eta)))))
    return out


FULL, BASE, NOW = (0, 1, 2), (1, 2), (0, 1)


def heldout(D, full=FULL, base=BASE):
    dates = sorted({x[0] for x in D})
    per, allg = {}, []
    for d in dates:
        tr = [x for x in D if x[0] != d]
        te = [x for x in D if x[0] == d]
        if not tr or not te:
            continue
        bf, bb = fit(tr, full), fit(tr, base)
        g = [a[1] - b[1] for a, b in zip(logp(te, full, bf), logp(te, base, bb))]
        per[d] = (len(te), sum(g) / len(g))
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
    e0 = solve(H, [1.0, 0.0, 0.0])
    se = math.sqrt(e0[0])
    phi = 0.5 * (1 + math.erf((abs(math.log(S19A_HR)) / se - Z95) / math.sqrt(2)))
    return se, phi


def e_own(D):
    return sum(sum(x[0] for x in X) / len(X) for _, _, X, _ in D)


def observed(D):
    return sum(X[pos][0] for _, _, X, pos in D)


# ---------------------------------------------------------------- rotation

def shift_row(first, last, u, a, b, wrap_last=False):
    """Shifted last click of one row in cluster [a, b] (L = b - a > 0) by offset u.
    Plan rule: the row moves as a block, moved back by L when its shifted first
    click is >= b; a last click can then land beyond b, where no follow-up exists.
    wrap_last (post hoc sensitivity, review finding 2): the shifted last click is
    also moved back by L when it is >= b, so every rotated end stays in [a, b)."""
    L = b - a
    if first + u >= b or (wrap_last and last + u >= b):
        return last + u - L
    return last + u


def rotation_offsets(ctx, R, seed=SEED, rotate_flagged=False, wrap_last=False):
    """For each rotation: {stem: sorted rotated last clicks of retained non-wearer rows}.

    Implementation correction (review finding 1, after the scored run): flagged
    (cross-view duplicate) non-wearer rows are held at their observed positions,
    as the plan keeps flags as observed. Observed follow-up can never see such a row
    as a cue (its history excludes the origin, its first click censors), so rotating
    it created null exposure that the observed data cannot have. rotate_flagged=True
    reproduces the earlier version. The random draws are unchanged."""
    rng = random.Random(seed)
    out = []
    stems = sorted(s for s in ctx if ctx[s]["sheet"]["roles"])
    for _ in range(R):
        rot = {}
        for stem in stems:
            sheet = ctx[stem]["sheet"]
            keep = {r["line"] for r in cov_rows(sheet)[0]}
            lasts = []
            for a, b, members in ctx[stem]["clusters"]:
                L = b - a
                mine = [r for r in members if r["line"] in keep]
                if L <= 0:
                    lasts += [r["last"] for r in mine]
                    continue
                u = F(rng.randrange(1000000), 1000000) * L
                for r in mine:
                    if r["flag"] and not rotate_flagged:
                        lasts.append(r["last"])
                    else:
                        lasts.append(shift_row(r["first"], r["last"], u, a, b, wrap_last))
            rot[stem] = sorted(lasts)
        out.append(rot)
    return out


# ---------------------------------------------------------------- verdict

def verdict(n_ev, eown, oe_rot, beta, p_lower, p_upper, gain, per_date_beta, ci_lo_hr):
    if n_ev < 100 or eown < 20:
        return "evidence gap"
    if oe_rot is None:
        return "inconclusive"
    if oe_rot >= 1:
        return "failed transfer (premise)"
    if (beta < 0 and p_lower is not None and p_lower <= 0.05 and gain is not None
            and gain > 0 and per_date_beta and all(b < 0 for b in per_date_beta.values())):
        return "supported (transferred, exploratory)"
    if ((beta >= 0 and ci_lo_hr is not None and ci_lo_hr > S19A_HR)
            or (beta > 0 and p_upper is not None and p_upper <= 0.05)):
        return "failed transfer"
    return "inconclusive"


# ---------------------------------------------------------------- post hoc sensitivities (review)

UNCERTAIN = ("sw140b_Coda_27", "sw143a_Coda_8")   # omitted in #42 / #88 for uncertain assignments
IPI_NEAR = F(1, 10)                                 # #71 / T-403 band, ms
RANDOM_DRAWS = 200


def ipi_near(prep):
    """{(stem, line)} of retained non-wearer rows whose IPI lies within 0.10 ms of the
    wearer signature: median IPI of the wearer's latest five finished codas
    (last click <= this row's last click) in the same sheet. No earlier wearer
    coda: not classified (never near)."""
    near = set()
    for s in prep:
        if not s["roles"] or s["screen_only"]:
            continue
        wear = sorted((r for r in s["rows"] if r["focal"] == 1 and not r["unknown"]
                       and r["ipi"] is not None), key=lambda r: (r["last"], r["line"]))
        oth, _ = cov_rows(s)
        for r in oth:
            prev = [w["ipi"] for w in wear if w["last"] <= r["last"]][-5:]
            if not prev or r["ipi"] is None:
                continue
            v = sorted(prev)
            k = len(v)
            med = v[k // 2] if k % 2 else (v[k // 2 - 1] + v[k // 2]) / 2
            if abs(r["ipi"] - med) <= IPI_NEAR:
                near.add((s["stem"], r["line"]))
    return near


def variant(sheets, label, R, out=print, drop=(), remove=None):
    """Refit the primary with sheets in drop made screen-only (duplicate screen kept)
    and/or the retained non-wearer rows in remove taken out of covariates and the
    rotation. Prints all four gate statistics and the verdict the frozen rule would give."""
    sh = [dict(s, screen_only=s.get("screen_only", False) or s["stem"] in drop) for s in sheets]
    prep, _ = prepare(sh)
    if remove:
        for s in prep:
            for r in s["rows"]:
                if (s["stem"], r["line"]) in remove and r["focal"] == 0 and not r["screen"]:
                    r["screen"] = "post hoc"
    ivs, why, ctx = build(prep)
    D = make_design(ivs, ctx)
    O, Eo = observed(D), e_own(D)
    b = fit(D, FULL)
    gain, per = heldout(D)
    pd = {d: fit([x for x in D if x[0] == d], FULL)[0] for d in sorted({x[0] for x in D})}
    ci = profile_ci(D, b)
    ci_hr = (math.exp(ci[0]), math.exp(ci[1])) if ci else None
    _, pw = approx_power(D, b)
    p_lower = p_upper = oe_rot = Erot = None
    if R > 0:
        bs, Os = [], []
        for rot in rotation_offsets(ctx, R):
            Dr = make_design(ivs, ctx, rot=rot)
            bs.append(fit(Dr, FULL)[0])
            Os.append(observed(Dr))
        Erot = sum(Os) / R
        oe_rot = O / Erot if Erot > 0 else None
        p_lower = (1 + sum(x <= b[0] for x in bs)) / (R + 1)
        p_upper = (1 + sum(x >= b[0] for x in bs)) / (R + 1)
    v = verdict(len(D), Eo, oe_rot, b[0], p_lower, p_upper, gain, pd, ci_hr[0] if ci_hr else None)
    n_oth = sum(len(c["oth"]) for c in ctx.values())
    out(f"  {label}: intervals {len(ivs)}, events {len(D)}, non-wearer rows {n_oth}, O {O}, "
        f"E_own {Eo:.8f}, beta_cue {b[0]:.8f} (HR {math.exp(b[0]):.8f}), "
        + (f"profile HR {ci_hr[0]:.8f}-{ci_hr[1]:.8f}, " if ci_hr else "profile none, ")
        + f"gain {gain:.8f} (" + ", ".join(f"{d} {g:.8f}" for d, (_, g) in sorted(per.items()))
        + "), " + ", ".join(f"{d} alone HR {math.exp(x):.8f}" for d, x in pd.items())
        + f", power {pw:.8f}"
        + (f", E_rot {Erot:.8f}, O/E_rot {oe_rot:.8f}, p_lower {p_lower:.6f}, p_upper {p_upper:.6f}"
           if R > 0 else ", rotations 0") + f"; frozen rule would give: {v}")
    return dict(beta=b[0], O=O, Eown=Eo, gain=gain, per_date=pd, verdict=v, n_oth=n_oth,
                p_lower=p_lower)


def random_removal(sheets, near, draws=RANDOM_DRAWS, seed=SEED, out=print):
    """Matched comparison for the IPI-near removal: in each sheet remove as many
    retained non-wearer rows as were IPI-near there, chosen at random among all its
    retained non-wearer rows. Point estimates only (no rotation)."""
    prep, _ = prepare(sheets)
    pool = {}
    for s in prep:
        if s["roles"] and not s["screen_only"]:
            pool[s["stem"]] = sorted(r["line"] for r in cov_rows(s)[0])
    k = Counter(stem for stem, _ in near)
    rng = random.Random(seed)
    hrs, Os = [], []
    for _ in range(draws):
        rem = {(stem, ln) for stem in sorted(k) for ln in rng.sample(pool[stem], k[stem])}
        p2, _ = prepare(sheets)
        for s in p2:
            for r in s["rows"]:
                if (s["stem"], r["line"]) in rem:
                    r["screen"] = "random"
        ivs, _, ctx = build(p2)
        D = make_design(ivs, ctx)
        hrs.append(math.exp(fit(D, FULL)[0]))
        Os.append(observed(D))
    hs = sorted(hrs)
    return hs, Os


# ---------------------------------------------------------------- analysis

def make_design(ivs, ctx, lo_cue=F(0), rot=None):
    rs = risk_sets(ivs)
    oth = {s: (rot[s] if rot is not None and s in rot else ctx[s]["oth"]) for s in ctx}
    own = {s: ctx[s]["own"] for s in ctx}
    return design(ivs, rs, oth, own, lo_cue)


def strat(D, ivs, key):
    rows = defaultdict(lambda: [0, 0, 0, 0.0])
    for v in ivs:
        rows[v[key]][0] += 1
        rows[v[key]][1] += v["event"]
    k = 0 if key == "date" else 1
    for x in D:
        X, pos = x[2], x[3]
        rows[x[k]][2] += X[pos][0]
        rows[x[k]][3] += sum(y[0] for y in X) / len(X)
    return dict(rows)


def analyse(sheets, R=ROTATIONS, out=print, cases=None, sens_rot=None, rotate_flagged=False):
    prep, acc = prepare(sheets)
    ivs, why, ctx = build(prep)
    n_wear_rows = sum(1 for s in prep if s["roles"] and not s["screen_only"]
                      for r in s["rows"] if r["focal"] == 1)
    n_nr = sum(len(s["rows"]) for s in prep if not s["roles"] and not s["screen_only"])
    out(f"sheets {acc['sheets']}, without roles {acc['sheets_no_roles']} "
        f"({n_nr} rows; their rows count only for duplicate flags)")
    out(f"rows {acc['rows_total']}; unknown-end rows "
        f"{sum(r['unknown'] for s in prep if not s['screen_only'] for r in s['rows'])}; "
        f"flagged rows {acc['flagged_rows']}")
    out(f"screen-only views (duplicate screen only): {acc['screen_sheets']} sheets, "
        f"{acc['screen_rows']} rows, flagged rows there {acc['flagged_screen_rows']}")
    out(f"non-wearer rows in role sheets: kept {acc['other_kept']}, shared {acc['other_shared']}, "
        f"echo {acc['other_echo']}")
    tot = sum(why[r] for r in REASONS)
    out("candidates (wearer rows in role sheets + all rows of sheets without roles): "
        + ", ".join(f"{r} {why[r]}" for r in REASONS)
        + f"; total {tot} = {n_wear_rows} + {n_nr}: {'OK' if tot == n_wear_rows + n_nr else 'MISMATCH'}")
    out(f"duplicate rule: excluded {why['duplicate flag']} cases, censored {why['_dup_censored']}")
    out("flagged rows: " + ", ".join(
        f"{s['stem']}:{r['line']}({'wearer' if r['focal'] == 1 else 'other' if r['focal'] == 0 else 'no role'})"
        for s in prep for r in s["rows"] if r["flag"]))
    if cases:
        with open(cases, "w") as f:
            f.write("sheet\tline\tE\tL\tevent\n")
            for v in ivs:
                f.write(f"{v['stem']}\t{v['line']}\t{float(v['E']):.9f}\t{float(v['L']):.9f}\t{int(v['event'])}\n")
    D = make_design(ivs, ctx)
    n_ev = len(D)
    O, Eo = observed(D), e_own(D)
    out(f"intervals {len(ivs)}, events {n_ev}, O {O}, E_own {Eo:.8f}, O/E_own {O / Eo:.8f}")
    for key in ("date", "tag"):
        for k, (ni, ne, o, eo) in sorted(strat(D, ivs, key).items()):
            out(f"  {key} {k}: intervals {ni}, events {ne}, O {o}, E_own {eo:.8f}")
    b_full, b_base = fit(D, FULL), fit(D, BASE)
    out(f"full beta (z, a, w) = {', '.join(f'{b:.8f}' for b in b_full)}; HR {math.exp(b_full[0]):.8f}")
    out(f"base beta (a, w) = {', '.join(f'{b:.8f}' for b in b_base)}")
    gain, per = heldout(D)
    out(f"held-out gain {gain:.8f} nats/event; " + "; ".join(
        f"{d}: n {n}, {g:.8f}" for d, (n, g) in sorted(per.items())))
    per_date = {}
    for d in sorted({x[0] for x in D}):
        per_date[d] = fit([x for x in D if x[0] == d], FULL)[0]
        out(f"  beta_cue on {d} alone {per_date[d]:.8f} (HR {math.exp(per_date[d]):.8f})")
    ev_tag = Counter(x[1] for x in D)
    dom = ev_tag.most_common(1)[0][0]
    D_nodom = [x for x in D if x[1] != dom]
    b_nodom = fit(D_nodom, FULL)[0]
    out(f"dominant tag {dom}: {ev_tag[dom]} of {n_ev} events, "
        f"{sum(X[p][0] for _, t, X, p in D if t == dom)} of {O} cue events; "
        f"beta_cue without it {b_nodom:.8f} (HR {math.exp(b_nodom):.8f})")
    ci = profile_ci(D, b_full)
    ci_hr = (math.exp(ci[0]), math.exp(ci[1])) if ci else None
    out(f"profile 95% interval for HR: {ci_hr[0]:.8f} to {ci_hr[1]:.8f}" if ci_hr else "profile CI: none")
    se, pw = approx_power(D, b_full)
    out(f"approx SE(beta_cue) {se:.8f}; approx power at HR {S19A_HR}: {pw:.8f}")
    # rotation
    p_lower = p_upper = oe_rot = None
    if R > 0:
        bs, Os = [], []
        for rot in rotation_offsets(ctx, R, rotate_flagged=rotate_flagged):
            Dr = make_design(ivs, ctx, rot=rot)
            bs.append(fit(Dr, FULL)[0])
            Os.append(observed(Dr))
        Erot = sum(Os) / R
        oe_rot = O / Erot if Erot > 0 else None
        p_lower = (1 + sum(b <= b_full[0] for b in bs)) / (R + 1)
        p_upper = (1 + sum(b >= b_full[0] for b in bs)) / (R + 1)
        out(("earlier version (flagged rows rotated) " if rotate_flagged else "")
            + f"rotations {R}: E_rot {Erot:.8f}, O/E_rot {oe_rot:.8f}, mean beta_r "
            f"{sum(bs) / R:.8f}, p_lower {p_lower:.6f}, p_upper {p_upper:.6f}")
    else:
        out("rotations 0: p unknown")
    if sens_rot:
        # post hoc (review finding 2): last clicks wrapped into the cluster as well
        bs2, Os2 = [], []
        for rot in rotation_offsets(ctx, sens_rot, rotate_flagged=rotate_flagged, wrap_last=True):
            Dr = make_design(ivs, ctx, rot=rot)
            bs2.append(fit(Dr, FULL)[0])
            Os2.append(observed(Dr))
        Er2 = sum(Os2) / sens_rot
        pl2 = (1 + sum(b <= b_full[0] for b in bs2)) / (sens_rot + 1)
        pu2 = (1 + sum(b >= b_full[0] for b in bs2)) / (sens_rot + 1)
        v2 = verdict(n_ev, Eo, O / Er2 if Er2 > 0 else None, b_full[0], pl2, pu2, gain, per_date,
                     ci_hr[0] if ci_hr else None)
        out(f"post hoc (review finding 2, no gate) last clicks wrapped, rotations {sens_rot}: "
            f"E_rot {Er2:.8f}, O/E_rot {O / Er2:.8f}, mean beta_r {sum(bs2) / sens_rot:.8f}, "
            f"p_lower {pl2:.6f}, p_upper {pu2:.6f}; frozen rule would give: {v2}")
    v = verdict(n_ev, Eo, oe_rot, b_full[0], p_lower, p_upper, gain, per_date,
                ci_hr[0] if ci_hr else None)
    out(f"VERDICT: {v}" + (" (approximate power < 0.5: underpowered)" if pw < 0.5 and not v.startswith("supported") else ""))
    # sensitivities
    out("sensitivity (no gate):")
    D25 = make_design(ivs, ctx, lo_cue=F(1, 4))
    b25 = fit(D25, FULL)
    g25, _ = heldout(D25)
    out(f"  cue (0.25, 2]: O {observed(D25)}, E_own {e_own(D25):.8f}, beta_cue {b25[0]:.8f} "
        f"(HR {math.exp(b25[0]):.8f}), gain {g25:.8f}")
    bnw = fit(D, NOW)
    gnw, _ = heldout(D, full=NOW, base=(1,))
    out(f"  without w: beta_cue {bnw[0]:.8f} (HR {math.exp(bnw[0]):.8f}), gain vs (a) {gnw:.8f}")
    out(f"  without {dom} (refitted): beta_cue {b_nodom:.8f}, events {len(D_nodom)}, "
        f"O {observed(D_nodom)}, E_own {e_own(D_nodom):.8f}")
    g_nd, per_nd = heldout(D_nodom)
    out(f"  post hoc (added after the first scored run): held-out gain without {dom} {g_nd:.8f}; "
        + "; ".join(f"{d}: n {n}, {g:.8f}" for d, (n, g) in sorted(per_nd.items())))
    prep2, acc2 = prepare(sheets, dup_rule="wearer")
    ivs2, why2, ctx2 = build(prep2)
    D2 = make_design(ivs2, ctx2)
    b2 = fit(D2, FULL)
    out(f"  0711 duplicate rule (wearer-wearer): flagged rows {acc2['flagged_rows']}, "
        f"excluded {why2['duplicate flag']}, intervals {len(ivs2)}, events {len(D2)}, "
        f"O {observed(D2)}, E_own {e_own(D2):.8f}, beta_cue {b2[0]:.8f} (HR {math.exp(b2[0]):.8f})")
    if sens_rot is not None:
        out("post hoc sensitivities after review (labelled, no gate; same four gate statistics):")
        out(f"  review finding 2: sheets {', '.join(UNCERTAIN)} left out of cases and covariates "
            "(still read for the duplicate screen)")
        variant(sheets, "without uncertain-assignment sheets", sens_rot, out, drop=UNCERTAIN)
        prep0, _ = prepare(sheets)
        near = ipi_near(prep0)
        oth_all = {(s["stem"], r["line"]) for s in prep0 if s["roles"] and not s["screen_only"]
                   for r in cov_rows(s)[0]}
        out(f"  IPI-near (#71 rule, within 0.10 ms of the wearer's latest-five median IPI): "
            f"{len(near)} of {len(oth_all)} retained non-wearer rows; by sheet "
            + ", ".join(f"{k} {v}" for k, v in sorted(Counter(st for st, _ in near).items())))
        r_rm = variant(sheets, "IPI-near rows removed as cues", sens_rot, out, remove=near)
        variant(sheets, "IPI-near rows alone as cues", sens_rot, out, remove=oth_all - near)
        hs, Os = random_removal(sheets, near, out=out)
        q = lambda f: hs[min(len(hs) - 1, int(f * len(hs)))]
        hr_rm = math.exp(r_rm["beta"])
        out(f"  matched random removal ({len(hs)} draws, same count per sheet): HR median {q(0.5):.8f}, "
            f"2.5% {q(0.025):.8f}, 97.5% {q(0.975):.8f}, mean O {sum(Os) / len(Os):.4f}; "
            f"share of draws with HR >= IPI-near-removed HR {hr_rm:.8f}: "
            f"{sum(h >= hr_rm for h in hs) / len(hs):.4f}")
    if any(s.get("screen_only") for s in sheets):
        old = [s for s in sheets if not s.get("screen_only")]
        po, _ = prepare(old)
        io, wo, co = build(po)
        Do = make_design(io, co)
        bo = fit(Do, FULL)
        go, pgo = heldout(Do)
        pdo = {d: fit([x for x in Do if x[0] == d], FULL)[0] for d in sorted({x[0] for x in Do})}
        out(f"  earlier version (omitted views not screened): intervals {len(io)}, events {len(Do)}, "
            f"O {observed(Do)}, E_own {e_own(Do):.8f}, beta_cue {bo[0]:.8f} (HR {math.exp(bo[0]):.8f}), "
            f"gain {go:.8f}; " + "; ".join(f"{d} alone HR {math.exp(b):.8f}" for d, b in pdo.items()))
    return dict(ivs=ivs, why=why, D=D, beta=b_full, gain=gain, per=per, per_date=per_date,
                O=O, Eown=Eo, oe_rot=oe_rot, p_lower=p_lower, p_upper=p_upper,
                verdict=v, ci_hr=ci_hr, power=pw)


# ---------------------------------------------------------------- self-tests

def srow(line, focal, t0, n=5, gap="0.2", size=None):
    g = F(gap)
    times = [F(t0) + k * g for k in range(n)]
    return dict(line=line, size=float(n if size is None else size), focal=float(focal),
                times=times)


def synth(mode, seed, tag="sw900a", date="2030-01-01", n=200):
    """Wearer calls with an own cycle; others end codas at random. mode 'short':
    wearer never starts within 2 s after another end; 'reverse': wearer starts
    right after other ends when possible."""
    rng = random.Random(seed)
    rows, line, t = [], 2, F(0)
    others = []
    tt = F(0)
    while tt < n * 6:
        tt += F(rng.randrange(2000, 9000), 1000)
        others.append(tt)
    for o in others:
        rows.append(srow(line, 0, o, n=4, gap="0.15"))
        line += 1
    oth_ends = sorted(o + F("0.45") for o in others)
    for _ in range(n):
        gap = F(rng.randrange(1500, 9000), 1000)
        start = t + gap
        if mode == "short":
            while any(e < start <= e + 2 for e in oth_ends):
                start += F(1, 4)
        elif mode == "reverse":
            nxt = [e for e in oth_ends if t < e < start]
            if nxt and rng.random() < 0.8:
                start = nxt[0] + F(rng.randrange(50, 1500), 1000)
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

    # no look-ahead in the cue
    oth = [F(10)]
    check(covariates(F(10), oth, [])[0] == 1, "other end exactly at t sets z")
    check(covariates(F(10) - F(1, 10**6), oth, [])[0] == 0,
          "other end after t never sets z")
    check(covariates(F(12), oth, [])[0] == 0, "other end exactly t-2 is outside (t-2, t]")

    def one(rows, dup_rows=None):
        sh = [dict(stem="sw900a_Coda_1", tag="sw900a", date="2030-01-01", rows=rows)]
        if dup_rows:
            sh.append(dict(stem="sw900b_Coda_1", tag="sw900b", date="2030-01-01", rows=dup_rows))
        prep, _ = prepare(sh)
        return build(prep)

    # flagged W
    ivs, why, _ = one([srow(2, 1, "0"), srow(3, 1, "10")], [srow(2, 0, "50", gap="0.2")])
    check(why["duplicate flag"] == 2, "flagged W excludes (both wearer rows match the other tag)")
    # flagged row in history [E-60, E] excludes; flagged row inside follow-up censors
    W1 = srow(2, 1, "0")
    W2 = srow(3, 1, "20")
    F1 = srow(4, 0, "10", n=3, gap="0.3")            # flagged via other tag's wearer copy
    copyF1 = dict(srow(2, 1, "100", n=3, gap="0.3"))  # other tag wearer, same gaps
    ivs, why, _ = one([W1, W2, F1], [copyF1])
    r0 = [v for v in ivs if v["line"] == 2]
    check(len(r0) == 1 and not r0[0]["event"] and r0[0]["L"] == F(10) - F("0.8"),
          "flagged row starting inside follow-up censors at its first click")
    # W2 (history touches F1) and the other tag's wearer copy are excluded
    check(why["duplicate flag"] == 2, "flagged row in [E-60, E] excludes the later origin")
    # flagged W' censors at its start
    Wa, Wb = srow(2, 1, "0"), srow(3, 1, "5", n=6, gap="0.11")
    ivs, why, _ = one([Wa, Wb], [srow(2, 1, "300", n=6, gap="0.11")])
    r0 = [v for v in ivs if v["line"] == 2]
    check(len(r0) == 1 and not r0[0]["event"] and r0[0]["L"] == F(5) - F("0.8")
          and why["duplicate flag"] == 2, "flagged W' censors at its start, never an event")
    # review finding 1: a screen-only view flags a double wearer credit, supplies nothing else
    sh = [dict(stem="sw900a_Coda_1", tag="sw900a", date="2030-01-01",
               rows=[srow(2, 1, "0"), srow(3, 1, "10", n=6, gap="0.13"), srow(4, 0, "12")]),
          dict(stem="sw900b_Coda_9", tag="sw900b", date="2030-01-01", screen_only=True,
               rows=[srow(2, 1, "40", n=6, gap="0.13"), srow(3, 1, "80", n=3, gap="0.4"),
                     srow(4, 0, "90", n=4, gap="0.31")])]
    prep, acc = prepare(sh)
    ivs, why, ctx = build(prep)
    check(acc["flagged_rows"] == 1 and acc["flagged_screen_rows"] == 1
          and prep[0]["rows"][1]["flag"], "screen-only view flags the matching wearer row")
    check("sw900b_Coda_9" not in ctx and all(v["stem"] == "sw900a_Coda_1" for v in ivs)
          and sum(why[r] for r in REASONS) == 2 and acc["rows_total"] == 3,
          "screen-only view supplies no case, covariate, draw or candidate")
    prep, acc = prepare([dict(s, screen_only=False) for s in sh[:1]])
    check(acc["flagged_rows"] == 0, "without the screen-only view the conflict is invisible")
    # post hoc IPI-near classifier: latest five finished wearer codas, 0.10 ms inclusive
    def irow(line, focal, t0, ipi, n=5, gap="0.2"):
        r = srow(line, focal, t0, n=n, gap=gap)
        r["ipi"] = F(ipi)
        return r
    rows = [irow(2, 0, "0", "3.20", n=4, gap="0.3")]                 # before any wearer coda
    rows += [irow(3 + k, 1, str(10 * k + 5), ipi) for k, ipi in
             enumerate(["9.00", "3.10", "3.20", "3.30", "3.20", "3.40"])]
    rows += [irow(20, 0, "70", "3.29", n=4, gap="0.3"),                # latest-five median 3.20 -> near
             irow(21, 0, "75", "3.31", n=4, gap="0.3"),                # 0.11 away -> not near
             irow(22, 0, "33", "3.30", n=4, gap="0.3")]                # 3 finished, median 3.20, edge
    prep, _ = prepare([dict(stem="sw900a_Coda_1", tag="sw900a", date="2030-01-01", rows=rows)])
    near = ipi_near(prep)
    check(near == {("sw900a_Coda_1", 20), ("sw900a_Coda_1", 22)},
          f"IPI-near uses only finished wearer codas and the 0.10 ms band ({sorted(near)})")
    # unknown-end W, origin blocked, own overlap
    ivs, why, _ = one([srow(2, 1, "0", size=6), srow(3, 1, "10")])
    check(why["unknown end"] == 1, "unknown-end W excluded")
    ivs, why, _ = one([srow(2, 0, "0", size=7), srow(3, 1, "1"), srow(4, 1, "20")])
    check(why["origin blocked"] == 1, "origin inside a blocked span excluded")
    ivs, why, _ = one([srow(2, 1, "0"), srow(3, 1, "0.5")])
    check(why["own overlap"] == 1, "own overlap excluded")
    # screened non-wearer row never enters z
    rows = [srow(2, 1, "0"), srow(3, 0, "0.0005", n=5, gap="0.2"), srow(4, 1, "2")]
    prep, acc = prepare([dict(stem="sw900a_Coda_1", tag="sw900a", date="2030-01-01", rows=rows)])
    ivs, why, ctx = build(prep)
    check(acc["other_shared"] == 1 and ctx["sw900a_Coda_1"]["oth"] == [],
          "shared-click non-wearer row is screened out of covariates")
    # accounting reconciles on synthetic data
    sh = [synth("short", 1)]
    prep, _ = prepare(sh)
    ivs, why, _ = build(prep)
    nw = sum(1 for r in prep[0]["rows"] if r["focal"] == 1)
    check(sum(why[r] for r in REASONS) == nw, "accounting reconciles")
    # planted shortage and reverse
    def beta_of(mode):
        shs = [synth(mode, 11, tag="sw900a", date="2030-01-01"),
               synth(mode, 12, tag="sw901a", date="2030-01-02")]
        prep, _ = prepare(shs)
        ivs, _, ctx = build(prep)
        D = make_design(ivs, ctx)
        return D, fit(D, FULL)
    D, b = beta_of("short")
    check(b[0] < 0, f"planted shortage gives beta_cue < 0 ({b[0]:.3f})")
    D, b = beta_of("reverse")
    check(b[0] > 0, f"planted reverse effect gives beta_cue > 0 ({b[0]:.3f})")
    pd = {d: fit([x for x in D if x[0] == d], FULL)[0] for d in {x[0] for x in D}}
    v = verdict(len(D), e_own(D), 0.5, b[0], 0.01, 0.002, 0.1, pd, 0.9)
    check(not v.startswith("supported"), f"reverse effect never 'supported' ({v})")
    check(not verdict(500, 50, 0.5, -0.5, None, None, 0.1, {"x": -1}, 0.4).startswith("supported"),
          "rotations = 0 (p None) cannot be supported")
    check(verdict(500, 50, 0.5, -0.5, 0.01, 0.99, 0.1, {"x": -1, "y": -0.2}, 0.4).startswith("supported"),
          "all gates met gives supported")
    check(verdict(500, 10, 0.5, -0.5, 0.01, 0.99, 0.1, {"x": -1}, 0.4) == "evidence gap",
          "E_own < 20 is an evidence gap")
    # Newton vs grid
    D, b = beta_of("short")
    Ds = D[:40]
    bn = fit(Ds, FULL)
    grid = [k / 10 for k in range(-30, 31)]
    best = [0.0, 0.0, 0.0]
    for _ in range(3):                      # coordinate-wise grid search, then a local grid
        for k in range(3):
            best[k] = max(grid, key=lambda g: pen_loglik(
                Ds, FULL, [g if q == k else best[q] for q in range(3)]))
    loc = [(best[0] + i / 20, best[1] + j / 20, best[2] + m / 20)
           for i in (-1, 0, 1) for j in (-1, 0, 1) for m in (-1, 0, 1)]
    best = max(loc, key=lambda bb: pen_loglik(Ds, FULL, bb))
    check(all(abs(p - q) <= 0.11 for p, q in zip(bn, best)), f"Newton {bn} near grid {best}")
    check(pen_loglik(Ds, FULL, bn) >= pen_loglik(Ds, FULL, best) - 1e-9, "Newton beats grid")
    # rotation stays inside clusters and keeps row count
    prep, _ = prepare([synth("short", 3)])
    _, _, ctx = build(prep)
    rot = rotation_offsets(ctx, 2, seed=5)
    s = prep[0]["stem"]
    cl = ctx[s]["clusters"]
    check(len(rot[0][s]) == len(ctx[s]["oth"]), "rotation keeps every retained non-wearer row")
    check(all(any(a <= x <= b + 1 for a, b, _ in cl) for x in rot[0][s]),
          "rotated ends stay inside their cluster span (plus coda length)")
    # review finding 1: a flagged non-wearer row is held in place by the rotation null
    wr = [srow(2 + k, 1, str(6 * k)) for k in range(30)]          # wearer every 6 s, 0..174 s
    fl = srow(40, 0, "100.5", n=4, gap="0.3")                       # sole non-wearer coda, flagged
    cp = srow(2, 1, "500", n=4, gap="0.3")                          # its copy as a wearer row, other tag
    prep, _ = prepare([dict(stem="sw900a_Coda_1", tag="sw900a", date="2030-01-01", rows=wr + [fl]),
                       dict(stem="sw900b_Coda_1", tag="sw900b", date="2030-01-01", rows=[cp])])
    ivs, _, ctx = build(prep)
    D0 = make_design(ivs, ctx)
    Or_new = [observed(make_design(ivs, ctx, rot=r)) for r in rotation_offsets(ctx, 199)]
    Or_old = [observed(make_design(ivs, ctx, rot=r))
              for r in rotation_offsets(ctx, 199, rotate_flagged=True)]
    check(prep[0]["rows"][-1]["flag"] and observed(D0) == 0 and all(o == 0 for o in Or_new),
          "flagged non-wearer row is not rotated: O_r = O = 0 in every draw")
    check(any(o > 0 for o in Or_old),
          f"earlier version (flagged row rotated) creates null cues ({sum(o > 0 for o in Or_old)}/199 draws)")
    # review finding 2: plan rule lets a last click leave the cluster; wrap_last keeps it in
    a0, b0, u0 = F(0), F(10), F("8.8544")
    check(shift_row(F(1), F(5), u0, a0, b0) == F("13.8544"),
          "plan rule: coda 1-5 s in [0, 10] shifted 8.8544 s ends at 13.8544 (outside)")
    check(shift_row(F(1), F(5), u0, a0, b0, wrap_last=True) == F("3.8544"),
          "wrap_last: the same end wraps to 3.8544")
    check(shift_row(F(3), F(5), u0, a0, b0, wrap_last=True) == shift_row(F(3), F(5), u0, a0, b0),
          "wrap_last equals the plan rule when the first click wraps")
    W = srow(2, 1, "0")
    rows = [W, srow(3, 0, "1", n=5, gap="1"), srow(4, 1, "10", n=2, gap="0.01")]   # cluster [0, 10.01]
    prep, _ = prepare([dict(stem="sw900a_Coda_1", tag="sw900a", date="2030-01-01", rows=rows)])
    ivs, _, ctx = build(prep)
    rots = rotation_offsets(ctx, 50, seed=7, wrap_last=True)
    cl = ctx["sw900a_Coda_1"]["clusters"][0]
    check(all(cl[0] <= x < cl[1] for r in rots for x in r["sw900a_Coda_1"]),
          "wrap_last keeps every rotated end inside its cluster")
    print("SELF-TEST", "OK" if ok else "FAILED")
    return ok


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("root", nargs="?")
    ap.add_argument("--rotations", type=int, default=ROTATIONS)
    ap.add_argument("--cases")
    ap.add_argument("--sensitivity-rotations", type=int, default=None,
                    help="rotations for the post hoc review sensitivities (default: same as --rotations)")
    ap.add_argument("--rotate-flagged", action="store_true",
                    help="earlier version of the null (before review finding 1): flagged rows rotated")
    ap.add_argument("--test", action="store_true")
    a = ap.parse_args()
    if a.test or not a.root:
        sys.exit(0 if self_test() else 1)
    n = check_date_convention(a.root)
    print(f"date convention checked on {n} S19A tags against S01 Date: OK")
    sheets = load_s04(a.root)
    sr = a.rotations if a.sensitivity_rotations is None else a.sensitivity_rotations
    analyse(sheets, R=a.rotations, cases=a.cases, sens_rot=sr, rotate_flagged=a.rotate_flagged)


if __name__ == "__main__":
    main()
