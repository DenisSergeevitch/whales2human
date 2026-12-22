"""Does a coda with steady pulse spacing draw the tag wearer's next coda sooner?

Implements experiments/ipi-clarity-plan.md. Standard library only:

    python3 -I experiments/ipi_clarity.py "$D" [--permutations 499] [--procs 4] [--cases FILE]
    python3 -I experiments/ipi_clarity.py --test

D holds S01/DominicaCodas.csv and S19A/dswp-2014-2016-retagged-maor-2025.csv,
checked against experiments/ipi-clarity.sha256.

Times are exact integers in units of 1e-22 s (the stored decimals have at most
16 places), so every window edge is compared exactly. IPIs are compared as
exact fractions of the stored decimal strings.
"""
import argparse
import bisect
import csv
import hashlib
import math
import random
import sys
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path

S19A = "S19A/dswp-2014-2016-retagged-maor-2025.csv"
S01 = "S01/DominicaCodas.csv"
U = 10 ** 22
SEED = 20261221
PERMS = 499
TOL = 2 * U // 1000                # duplicate rule: every ICI within 2 ms
JOIN = 30 * U                      # cluster gap
HORIZON = 60 * U                   # follow-up cap and history window
BLOCK = 10 * U                     # unknown-end other row: last known click + 10 s
CUE = 5 * U                        # cue window (t - 5, t]
EDGE = Fraction(9, 100)            # steady: IPI1..IPI3 span <= 0.09 ms
MISSING_IPI = Fraction(65535)      # S19A missing-value code (#71); post hoc fix: unrated
EARLIER = False                    # --earlier: read 65535 as a real IPI (first scored version)
LAM = 1.0
REASONS = ("focal unknown", "unknown end", "duplicate flag", "own overlap",
           "origin blocked", "no follow-up", "retained")
FULL, BASE = (0, 1, 2, 3, 4), (1, 2, 3, 4)   # x = (s, z, q, a, w)


def ticks(s):
    f = Fraction(s.strip()) * U
    if f.denominator != 1:
        raise ValueError(f"time {s!r} not representable")
    return int(f)


def steadiness(n, ipi_strings, edge=EDGE):
    """True (steady), False (unsteady) or None (unrated) from IPI1..IPI3 strings."""
    if n < 3:
        return None
    vals = []
    for s in ipi_strings[:3]:
        s = (s or "").strip()
        if not s:
            return None
        v = Fraction(s)
        if v <= 0 or (v == MISSING_IPI and not EARLIER):
            return None
        vals.append(v)
    return max(vals) - min(vals) <= edge


# ---------------------------------------------------------------- inputs

def manifest():
    out = {}
    for line in Path(__file__).with_name("ipi-clarity.sha256").read_text().splitlines():
        if line.strip():
            h, name = line.split()
            out[name] = h
    return out


def checked(root, name, hashes):
    path = root / name
    with path.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != hashes[name]:
            raise ValueError(f"Unexpected input: {name}")
    return path


def iso(s):
    d, m, y = s.strip().replace("/", "-").split("-")
    return f"{int(y):04d}-{int(m):02d}-{int(d):02d}"


def make_row(line, tag, n, gap_strings, start, focal, ipis=("", "", ""), date=None,
             whale="", name=""):
    gaps = [ticks(g) for g in gap_strings[:min(n - 1, 40)]]
    start = ticks(start) if isinstance(start, str) else start
    clicks = [start]
    for g in gaps:
        if g <= 0:
            break
        clicks.append(clicks[-1] + g)
    complete = n <= 40 and len(clicks) == n
    return dict(line=line, tag=tag, n=n, gaps=gaps, start=start, clicks=clicks,
                last=clicks[-1], complete=complete,
                end=clicks[-1] if complete else None, focal=focal, date=date,
                ipis=tuple(ipis), whale=whale, name=name)


def load(root, hashes):
    dates = {}
    with checked(root, S01, hashes).open(encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            dates[r["codaNUM2018"]] = iso(r["Date"])
    rows = []
    with checked(root, S19A, hashes).open(encoding="utf-8-sig", newline="") as f:
        for line, r in enumerate(csv.DictReader(f), 2):
            focal = {"1.0": 1, "0.0": 0}.get(r["Focal"].strip())
            rows.append(make_row(line, r["Tag"], int(r["nClicks"]),
                                 [r[f"ICI{j}"] for j in range(1, 41)], r["TsTo"], focal,
                                 [r[f"IPI{j}"] for j in range(1, 4)],
                                 dates.get(r["codaNUM2018"]), r["Whale"].strip(),
                                 r["Name"].strip()))
    return rows


def tag_dates(rows):
    out = {}
    for t in sorted({r["tag"] for r in rows}):
        c = Counter(r["date"] for r in rows if r["tag"] == t and r["date"])
        out[t] = c.most_common(1)[0][0] if c else None
    return out


# ---------------------------------------------------------------- flags

def same_gaps(a, b):
    return (a["n"] == b["n"] and len(a["gaps"]) == len(b["gaps"])
            and all(abs(x - y) <= TOL for x, y in zip(a["gaps"], b["gaps"])))


def flag_duplicates(rows, tdate):
    by_date = defaultdict(list)
    for r in rows:
        if tdate.get(r["tag"]):
            by_date[tdate[r["tag"]]].append(r)
    flagged = set()
    for group in by_date.values():
        for a in group:
            if a["focal"] != 1:
                continue
            for b in group:
                if b["tag"] != a["tag"] and same_gaps(a, b):
                    flagged.add(a["line"])
                    flagged.add(b["line"])
    return flagged


# ---------------------------------------------------------------- cases

def reach(r):
    return r["end"] if r["complete"] else r["last"]


def clusters(group):
    out = []
    for r in sorted(group, key=lambda r: (r["start"], r["line"])):
        if out and r["start"] <= out[-1][1] + JOIN:
            out[-1][1] = max(out[-1][1], reach(r))
            out[-1][2].append(r)
        else:
            out.append([r["start"], reach(r), [r]])
    return [(min(x["start"] for x in c[2]), c[1], c[2]) for c in out]


def build(rows, tdate, flagged):
    """Return (cases, reasons Counter, per-tag context, flag-censor counts)."""
    by_tag = defaultdict(list)
    for r in rows:
        by_tag[r["tag"]].append(r)
    cases, why, ctx = [], Counter(), {}
    fcens = Counter()
    for tag in sorted(by_tag):
        group = by_tag[tag]
        cls = clusters(group)
        cl_of = {}
        for ci, (a, b, members) in enumerate(cls):
            for r in members:
                cl_of[r["line"]] = ci
        blocks = sorted((r["last"], r["last"] + BLOCK) for r in group
                        if r["focal"] == 0 and not r["complete"])
        flag_rows = [(r["start"], reach(r)) for r in group if r["line"] in flagged]
        wear = sorted((r for r in group if r["focal"] == 1),
                      key=lambda r: (r["start"], r["line"]))
        ctx[tag] = dict(group=group, clusters=cls, cl_of=cl_of)
        if any(r["focal"] is None for r in group) and not wear:
            why["focal unknown"] += sum(1 for r in group if r["focal"] is None)
            continue
        for k, W in enumerate(wear):
            nxt = wear[k + 1] if k + 1 < len(wear) else None
            if not W["complete"]:
                why["unknown end"] += 1
                continue
            E = W["end"]
            a, b, _ = cls[cl_of[W["line"]]]
            stop, event, cause = min(E + HORIZON, b), False, "cap/cluster"
            if (nxt is not None and nxt["start"] > E
                    and cl_of[nxt["line"]] == cl_of[W["line"]]
                    and nxt["start"] - E <= HORIZON and nxt["start"] <= stop):
                stop, event, cause = nxt["start"], True, "event"
                if nxt["line"] in flagged:          # flagged target censors at its start
                    event, cause = False, "flagged target"
            for s, e in blocks:
                if E < s < stop:
                    stop, event, cause = s, False, "blocked span"
            for fs, fe in flag_rows:                # flagged row after E censors
                if E < fs < stop:
                    stop, event, cause = fs, False, "flagged row"
            origin_blocked = any(s <= E < e for s, e in blocks)
            dup = W["line"] in flagged or any(fs <= E and fe >= E - HORIZON
                                              for fs, fe in flag_rows)
            if dup:
                why["duplicate flag"] += 1
            elif nxt is not None and nxt["start"] <= E:
                why["own overlap"] += 1
            elif origin_blocked:
                why["origin blocked"] += 1
            elif stop <= E:
                why["no follow-up"] += 1
            else:
                why["retained"] += 1
                if cause in ("flagged target", "flagged row"):
                    fcens[cause] += 1
                cases.append(dict(tag=tag, date=tdate[tag], line=W["line"], E=E,
                                  L=stop - E, event=event, cause=cause,
                                  target=nxt["line"] if event else None))
    return cases, why, ctx, fcens


# ---------------------------------------------------------------- covariates

def other_index(group, masked=None, edge=EDGE, flagged=frozenset()):
    """Complete unflagged other-voice rows sorted by end: (ends, labels, rows).

    Flagged rows never enter a feature (plan, duplicate rule). Fixed after the
    independent check: the first scored version kept them here, which changed only
    the future placebo (their ends can fall in (t, t + 5] after a censoring point)."""
    oth = sorted((r for r in group if r["focal"] == 0 and r["complete"]
                  and r["line"] not in flagged),
                 key=lambda r: (r["end"], r["line"]))
    labels = []
    for r in oth:
        lab = steadiness(r["n"], r["ipis"], edge)
        if masked is not None and r["line"] in masked:
            lab = None
        labels.append(lab)
    return [r["end"] for r in oth], labels, oth


def span(ends, lo, hi):
    """Index range of ends with lo < x <= hi."""
    return bisect.bisect_right(ends, lo), bisect.bisect_right(ends, hi)


def raw_features(t, ends, own, cue=CUE, future=False):
    """Index ranges for cue and history windows, plus z, a, w at time t."""
    if future:
        c0, c1 = span(ends, t, t + cue)
    else:
        c0, c1 = span(ends, t - cue, t)
    h0, h1 = span(ends, t - HORIZON, t - cue)
    z = 1 if c1 > c0 else 0
    a = math.log1p(h1 - h0)
    lo = bisect.bisect_right(own, t - HORIZON)
    w = math.log1p(bisect.bisect_right(own, t) - lo)
    return (c0, c1, h0, h1, z, a, w)


def finish(raw, labels):
    c0, c1, h0, h1, z, a, w = raw
    s = 1 if any(labels[k] is True for k in range(c0, c1)) else 0
    rated = [labels[k] for k in range(h0, h1) if labels[k] is not None]
    q = (sum(1 for v in rated if v) / len(rated)) if rated else 0.0
    return (s, z, q, a, w)


def risk_sets(cases, stratum=None):
    """Risk sets within a stratum (default: tag; post hoc option: wearer name)."""
    by_tag = defaultdict(list)
    for i, v in enumerate(cases):
        by_tag[v["tag"] if stratum is None else stratum[v["tag"]]].append(i)
    out = []
    for tag in sorted(by_tag):
        idx = by_tag[tag]
        for i in idx:
            if cases[i]["event"]:
                e = cases[i]["L"]
                out.append((i, [j for j in idx if cases[j]["L"] >= e], e))
    return out


def raw_design(cases, rs, idx_by_tag, own_by_tag, cue=CUE, future=False):
    out = []
    for i, R, e in rs:
        tag = cases[i]["tag"]
        out.append((cases[i]["date"], tag,
                    [(cases[j]["tag"], raw_features(cases[j]["E"] + e,
                                                    idx_by_tag[cases[j]["tag"]][0],
                                                    own_by_tag[cases[j]["tag"]], cue, future))
                     for j in R],
                    R.index(i)))
    return out


def design(raw, labels_by_tag, hist_raw=None, labels_hist=None):
    """Compressed design: list of (date, Counter{x: count}, x_event).

    hist_raw (placebo): take q, a, w from these raw features instead."""
    out = []
    for k, (date, tag, RX, pos) in enumerate(raw):
        X = [finish(r, labels_by_tag[tj]) for tj, r in RX]
        if hist_raw is not None:
            H = [finish(r, labels_hist[tj]) for tj, r in hist_raw[k][2]]
            X = [(x[0], x[1], h[2], h[3], h[4]) for x, h in zip(X, H)]
        out.append((date, Counter(X), X[pos]))
    return out


# ---------------------------------------------------------------- Cox fit

def proj(x, which):
    return tuple(x[k] for k in which)


def fit(D, which, lam=LAM):
    p = len(which)
    beta = [0.0] * p
    comp = [([(proj(x, which), n) for x, n in C.items()], proj(xe, which))
            for _, C, xe in D]
    for _ in range(100):
        g = [-lam * b for b in beta]
        H = [[(lam if r == c else 0.0) for c in range(p)] for r in range(p)]
        for C, xe in comp:
            etas = [sum(b * v for b, v in zip(beta, x)) for x, _ in C]
            m = max(etas)
            S = 0.0
            mu = [0.0] * p
            M2 = [[0.0] * p for _ in range(p)]
            for (x, n), h in zip(C, etas):
                wt = n * math.exp(h - m)
                S += wt
                for r in range(p):
                    wr = wt * x[r]
                    mu[r] += wr
                    row = M2[r]
                    for c in range(r, p):
                        row[c] += wr * x[c]
            for r in range(p):
                mu[r] /= S
            for r in range(p):
                g[r] += xe[r] - mu[r]
                for c in range(r, p):
                    v = M2[r][c] / S - mu[r] * mu[c]
                    H[r][c] += v
                    if c != r:
                        H[c][r] += v
        step = solve(H, g)
        beta = [b + s for b, s in zip(beta, step)]
        if max(abs(s) for s in step) < 1e-10:
            break
    return beta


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


def logp(D, which, beta):
    out = []
    for date, C, xe in D:
        etas = [(sum(b * v for b, v in zip(beta, proj(x, which))), n) for x, n in C.items()]
        m = max(h for h, _ in etas)
        he = sum(b * v for b, v in zip(beta, proj(xe, which)))
        out.append((date, he - (m + math.log(sum(n * math.exp(h - m) for h, n in etas)))))
    return out


def loglik(D, which, beta):
    return sum(v for _, v in logp(D, which, beta))


def heldout(D):
    dates = sorted({d for d, _, _ in D})
    per, allg = {}, []
    for d in dates:
        tr = [x for x in D if x[0] != d]
        te = [x for x in D if x[0] == d]
        bf, bb = fit(tr, FULL), fit(tr, BASE)
        g = [a[1] - b[1] for a, b in zip(logp(te, FULL, bf), logp(te, BASE, bb))]
        per[d] = (len(te), sum(g) / len(g))
        allg += g
    return sum(allg) / len(allg), per


def jackknife(D):
    dates = sorted({d for d, _, _ in D})
    bs = [fit([x for x in D if x[0] != d], FULL)[0] for d in dates]
    mb = sum(bs) / len(bs)
    k = len(bs)
    se = math.sqrt((k - 1) / k * sum((b - mb) ** 2 for b in bs))
    return se, dict(zip(dates, bs))


def expected(D, k=0):
    return sum(sum(x[k] * n for x, n in C.items()) / sum(C.values()) for _, C, _ in D)


def observed(D, k=0):
    return sum(xe[k] for _, _, xe in D)


def phi(x):
    return 0.5 * (1 + math.erf(x / math.sqrt(2)))


# ---------------------------------------------------------------- permutation null

def permuted_labels(ctx, idx_by_tag, R, seed=SEED):
    """Per permutation, {tag: labels list aligned with idx_by_tag[tag]}."""
    rng = random.Random(seed)
    out = []
    for _ in range(R):
        res = {}
        for tag in sorted(ctx):
            ends, labels, oth = idx_by_tag[tag]
            pos = {r["line"]: k for k, r in enumerate(oth)}
            new = list(labels)
            cl_of = ctx[tag]["cl_of"]
            for ci, (a, b, members) in enumerate(ctx[tag]["clusters"]):
                # the pool is every rated complete other-voice row of the cluster (as
                # planned, flagged rows included, so the draw order is unchanged); labels
                # are written back only to unflagged rows, the ones that enter features
                lab_of = {r["line"]: (labels[pos[r["line"]]] if r["line"] in pos
                                      else steadiness(r["n"], r["ipis"]))
                          for r in members if r["focal"] == 0 and r["complete"]}
                rated = [r for r in sorted(members, key=lambda r: (r["start"], r["line"]))
                         if r["line"] in lab_of and lab_of[r["line"]] is not None]
                if len(rated) < 2:
                    continue
                labs = [lab_of[r["line"]] for r in rated]
                rng.shuffle(labs)
                for r, v in zip(rated, labs):
                    if r["line"] in pos:
                        new[pos[r["line"]]] = v
            res[tag] = new
        out.append(res)
    return out


_RAW = None


def _perm_beta(labels_by_tag):
    return fit(design(_RAW, labels_by_tag), FULL)[0]


def run_perms(raw, perms, procs):
    global _RAW
    _RAW = raw
    if procs > 1 and len(perms) > 1:
        import multiprocessing as mp
        with mp.get_context("fork").Pool(procs) as pool:
            return pool.map(_perm_beta, perms, chunksize=8)
    return [_perm_beta(p) for p in perms]


# ---------------------------------------------------------------- verdict

def verdict(n_ev, n_s, n_zs0, beta, p_upper, p_lower, gain, per, beta_dom, ci_hi_hr):
    if n_ev < 100 or n_s < 20 or n_zs0 < 20:
        return "evidence gap"
    scored = [g for n, g in per.values() if n >= 10]
    half = bool(scored) and sum(1 for g in scored if g > 0) * 2 >= len(scored)
    if (beta > 0 and p_upper is not None and p_upper <= 0.05 and gain > 0 and half
            and beta_dom > 0):
        return "supported"
    if (beta <= 0 and ci_hi_hr < 1.5) or (beta < 0 and p_lower is not None
                                          and p_lower <= 0.05):
        return "refuted"
    return "inconclusive"


# ---------------------------------------------------------------- analysis

def analyse(rows, R=PERMS, out=print, cases_file=None, procs=1, sens=True):
    tdate = tag_dates(rows)
    for t in ("sw115b", "sw133b", "sw134a"):
        if t in tdate and tdate[t] and not tdate[t].startswith("2016"):
            raise ValueError(f"{t} date {tdate[t]} not in 2016")
    flagged = flag_duplicates(rows, tdate)
    _, why0, _, _ = build(rows, tdate, set())
    cases, why, ctx, fcens = build(rows, tdate, flagged)
    n_wear = sum(1 for r in rows if r["focal"] == 1) + why["focal unknown"]
    out(f"tag dates: {tdate}")
    out(f"duplicate-flagged rows: {len(flagged)} "
        f"(wearer {sum(1 for r in rows if r['line'] in flagged and r['focal'] == 1)}, "
        f"other {sum(1 for r in rows if r['line'] in flagged and r['focal'] != 1)})")
    out("candidate wearer rows (incl. unlabelled rows on tags without wearer labels): "
        f"{n_wear}; " + ", ".join(f"{k} {why[k]}" for k in REASONS)
        + f"; sum {sum(why.values())}")
    out(f"cases removed by the duplicate rule: {why['duplicate flag']} excluded "
        f"(retained without the rule would be {why0['retained']}); follow-ups censored "
        f"by a flagged target {fcens['flagged target']}, by another flagged row "
        f"{fcens['flagged row']}")
    rs = risk_sets(cases)
    idx = {t: other_index(c["group"], flagged=flagged) for t, c in ctx.items()}
    own = {t: sorted(r["end"] for r in c["group"] if r["focal"] == 1 and r["complete"]
                     and r["line"] not in flagged) for t, c in ctx.items()}
    labels = {t: idx[t][1] for t in ctx}
    raw = raw_design(cases, rs, idx, own)
    D = design(raw, labels)
    n_ev = len(D)
    O_s, E_s = observed(D, 0), expected(D, 0)
    O_z = observed(D, 1)
    n_zs0 = sum(1 for _, _, xe in D if xe[1] == 1 and xe[0] == 0)
    E_zs0 = sum(sum(n for x, n in C.items() if x[1] == 1 and x[0] == 0) / sum(C.values())
                for _, C, _ in D)
    out(f"retained cases {len(cases)}, events {n_ev}, censored {len(cases) - n_ev}")
    out(f"events with z=1 {O_z} (E {expected(D, 1):.6f}); with s=1 {O_s} (E_s {E_s:.6f}); "
        f"with z=1,s=0 {n_zs0} (E {E_zs0:.6f})")
    # rated other rows
    out("-- rated other-voice rows (complete): by tag rated, steady, unrated")
    for t in sorted(ctx):
        lab = labels[t]
        if lab:
            out(f"   {t}: {sum(1 for v in lab if v is not None)}, "
                f"{sum(1 for v in lab if v)}, {sum(1 for v in lab if v is None)}")
    vc = defaultdict(lambda: [0, 0])
    for t in sorted(ctx):
        for r, v in zip(idx[t][2], labels[t]):
            if v is not None:
                vc[(t, r["whale"])][0] += 1
                vc[(t, r["whale"])][1] += int(v)
    out("-- steady share by local voice (tag, Whale): rated, steady")
    out("   " + "; ".join(f"{t}/{w} {a},{b}" for (t, w), (a, b) in sorted(vc.items())))
    for key in ("date", "tag"):
        out(f"-- by {key}: cases, events, O_s, E_s, events z=1")
        for g in sorted({v[key] for v in cases}):
            nint = sum(1 for v in cases if v[key] == g)
            sub = [x for x, (i, _, _) in zip(D, rs) if cases[i][key] == g]
            out(f"   {g}: {nint}, {len(sub)}, {observed(sub, 0)}, {expected(sub, 0):.4f}, "
                f"{observed(sub, 1)}")
    dom_tag = Counter(cases[i]["tag"] for i, _, _ in rs).most_common(1)[0]
    dom_s = sum(xe[0] for (_, _, xe), (i, _, _) in zip(D, rs)
                if cases[i]["tag"] == dom_tag[0])
    out(f"dominant tag {dom_tag[0]}: {dom_tag[1]} of {n_ev} events, {dom_s} of {O_s} "
        f"s=1 events")
    beta = fit(D, FULL)
    out("full fit beta (s, z, q, a, w) = " + ", ".join(f"{b:.8f}" for b in beta)
        + f"; HR steady {math.exp(beta[0]):.6f}")
    bb = fit(D, BASE)
    out("base fit beta (z, q, a, w) = " + ", ".join(f"{b:.8f}" for b in bb))
    gain, per = heldout(D)
    out(f"held-out gain {gain:.8f} nats/event")
    for d, (n, g) in per.items():
        out(f"   {d}: events {n}, gain {g:.8f}{'' if n >= 10 else ' (not scored)'}")
    se, bj = jackknife(D)
    lo, hi = math.exp(beta[0] - 1.96 * se), math.exp(beta[0] + 1.96 * se)
    out(f"jackknife SE {se:.8f}; HR 95% CI {lo:.6f} to {hi:.6f}; "
        f"leave-one-date-out betas " + ", ".join(f"{d} {b:.6f}" for d, b in bj.items()))
    power = phi(math.log(1.5) / se - 1.645) if se > 0 else float("nan")
    out(f"approximate power for HR 1.5: {power:.4f}")
    dom_date = Counter(d for d, _, _ in D).most_common(1)[0][0]
    beta_dom = fit([x for x in D if x[0] != dom_date], FULL)
    out(f"without dominant date {dom_date}: beta steady {beta_dom[0]:.8f}, "
        f"HR {math.exp(beta_dom[0]):.6f}")
    p_upper = p_lower = None
    if R > 0:
        perms = permuted_labels(ctx, idx, R)
        rb = run_perms(raw, perms, procs)
        p_upper = (1 + sum(1 for b in rb if b >= beta[0])) / (1 + R)
        p_lower = (1 + sum(1 for b in rb if b <= beta[0])) / (1 + R)
        srt = sorted(rb)
        out(f"permutations {R}: median beta {srt[len(srt) // 2]:.8f}, "
            f"mean {sum(rb) / R:.8f}, p_upper {p_upper:.4f}, p_lower {p_lower:.4f}")
    else:
        out("permutations 0: p unknown")
    v = verdict(n_ev, O_s, n_zs0, beta[0], p_upper, p_lower, gain, per, beta_dom[0], hi)
    out(f"VERDICT: {v}")
    res = dict(verdict=v, beta=beta, gain=gain, O_s=O_s, E_s=E_s, n_ev=n_ev, why=why,
               p_upper=p_upper, p_lower=p_lower, hi=hi)
    if sens:
        out("-- sensitivity and placebo (not used for the verdict)")
        for edge in (Fraction(5, 100), Fraction(20, 100)):
            lab_e = {t: other_index(c["group"], edge=edge, flagged=flagged)[1] for t, c in ctx.items()}
            De = design(raw, lab_e)
            b = fit(De, FULL)
            out(f"edge {float(edge)} ms: beta {b[0]:.8f}, HR {math.exp(b[0]):.6f}, "
                f"O_s {observed(De)}, E_s {expected(De):.4f}")
        raw2 = raw_design(cases, rs, idx, own, cue=2 * U)
        D2 = design(raw2, labels)
        b = fit(D2, FULL)
        out(f"cue window 2 s: beta {b[0]:.8f}, HR {math.exp(b[0]):.6f}, "
            f"O_s {observed(D2)}, E_s {expected(D2):.4f}")
        masked = set()
        for t, c in ctx.items():
            wsp = [(r["start"], reach(r)) for r in c["group"] if r["focal"] == 1]
            for r in c["group"]:
                if r["focal"] == 0 and r["complete"] and any(
                        s <= r["end"] and e >= r["start"] for s, e in wsp):
                    masked.add(r["line"])
        lab_m = {t: other_index(c["group"], masked=masked, flagged=flagged)[1] for t, c in ctx.items()}
        Dm = design(raw, lab_m)
        b = fit(Dm, FULL)
        out(f"masking (rows overlapping a wearer row unrated, {len(masked)} rows): "
            f"beta {b[0]:.8f}, HR {math.exp(b[0]):.6f}, O_s {observed(Dm)}, "
            f"E_s {expected(Dm):.4f}")
        keep = [k for k, (i, _, _) in enumerate(rs) if cases[i]["tag"] != "sw061b"]
        Dn = [D[k] for k in keep]
        b = fit(Dn, FULL)
        out(f"without sw061b: events {len(Dn)}, beta {b[0]:.8f}, HR {math.exp(b[0]):.6f}, "
            f"O_s {observed(Dn)}, E_s {expected(Dn):.4f}")
        rawf = raw_design(cases, rs, idx, own, future=True)
        Df = design(rawf, labels, hist_raw=raw, labels_hist=labels)
        b = fit(Df, FULL)
        out(f"future placebo (t, t+5]: beta s_f {b[0]:.8f}, HR {math.exp(b[0]):.6f}, "
            f"beta z_f {b[1]:.8f}, O {observed(Df)}, E {expected(Df):.4f}")
        out("-- post hoc sensitivities added after review (not in the frozen plan)")
        # IPI-near (#71 tolerance 0.10 ms): an other-voice coda whose mean IPI1-IPI3 lies
        # within 0.10 ms of the wearer's own signature on that tag may be the wearer itself
        # (off-voice credit); such codas are set aside as unrated.
        near = set()
        for t, c in ctx.items():
            sig = sorted(sum(Fraction(v) for v in r["ipis"]) / 3 for r in c["group"]
                         if r["focal"] == 1 and r["line"] not in flagged
                         and steadiness(r["n"], r["ipis"]) is not None)
            if not sig:
                continue
            k = len(sig)
            med = sig[k // 2] if k % 2 else (sig[k // 2 - 1] + sig[k // 2]) / 2
            for r in c["group"]:
                if (r["focal"] == 0 and r["complete"]
                        and steadiness(r["n"], r["ipis"]) is not None
                        and abs(sum(Fraction(v) for v in r["ipis"]) / 3 - med)
                        <= Fraction(10, 100)):
                    near.add(r["line"])
        lab_n = {t: other_index(c["group"], masked=near, flagged=flagged)[1] for t, c in ctx.items()}
        Dnr = design(raw, lab_n)
        b = fit(Dnr, FULL)
        out(f"IPI-near set aside (other codas within 0.10 ms of the wearer's median IPI, "
            f"{len(near)} rows): beta {b[0]:.8f}, HR {math.exp(b[0]):.6f}, "
            f"O_s {observed(Dnr)}, E_s {expected(Dnr):.4f}")
        # recipient-specific (voice) baseline: one free baseline per wearer (S19A Name on
        # the wearer rows), pooling the tags the same whale carried.
        wname = {}
        for t, c in ctx.items():
            nm = sorted({r["name"] for r in c["group"] if r["focal"] == 1})
            wname[t] = nm[0] if len(nm) == 1 else t
        rsv = risk_sets(cases, wname)
        Dv = design(raw_design(cases, rsv, idx, own), labels)
        b = fit(Dv, FULL)
        out(f"wearer baseline (strata = wearer name, {len(set(wname[c['tag']] for c in cases))}"
            f" strata): beta {b[0]:.8f}, HR {math.exp(b[0]):.6f}, O_s {observed(Dv)}, "
            f"E_s {expected(Dv):.4f}")
    if cases_file:
        evx = {i: xe for (i, _, _), (_, _, xe) in zip(rs, D)}
        with open(cases_file, "w") as f:
            f.write("tag\tdate\tline\tE_s\tfollowup_s\tevent\tcause\ttarget\tx_at_event\n")
            for i, c in enumerate(cases):
                f.write(f"{c['tag']}\t{c['date']}\t{c['line']}\t{Fraction(c['E'], U)}\t"
                        f"{Fraction(c['L'], U)}\t{int(c['event'])}\t{c['cause']}\t"
                        f"{c['target']}\t{evx.get(i, '')}\n")
    return res


# ---------------------------------------------------------------- self-tests

def synth_row(line, tag, start_s, gaps_s, focal, ipis=("3.1", "3.1", "3.1"),
              date="2015-01-01"):
    return make_row(line, tag, len(gaps_s) + 1, [str(g) for g in gaps_s], str(start_s),
                    focal, ipis, date, "2" if focal == 0 else "1")


def synth_tag(tag, mode, seed, date, n=180):
    """Other codas at random, half steady. 'plant': most wearer starts 0.5-3 s
    after a steady end; 'reverse': after an unsteady end; 'none': unrelated."""
    rng = random.Random(seed)
    rows, line, t = [], seed * 10000, 10.0
    oth = []
    for _ in range(n):
        s = round(t + rng.uniform(1.0, 7.0), 4)
        st = rng.random() < 0.5
        ip = ("3.1", "3.1", "3.15") if st else ("3.1", "3.4", "2.9")
        rows.append(synth_row(line, tag, s, [0.2, 0.2, 0.2], 0, ip, date))
        oth.append((s + 0.6, st))
        line += 1
        t = s
    t = 10.0
    while t < oth[-1][0]:
        s = None
        if mode in ("plant", "reverse") and rng.random() < 0.85:
            want = mode == "plant"
            cand = [e for e, st in oth if e > t + 0.5 and st == want]
            if not cand:
                break
            s = cand[0] + rng.uniform(0.5, 3.0)
        else:
            s = t + 1.0 + rng.expovariate(1 / 4.0)
        s = round(s, 4)
        rows.append(synth_row(line, tag, s, [0.25, 0.25, 0.25], 1, ("3.0",) * 3, date))
        line += 1
        t = s + 0.75
    return rows


def self_test():
    # steadiness: exact edge and unrated
    assert steadiness(5, ["3.10", "3.19", "3.15"]) is True        # span exactly 0.09
    assert steadiness(5, ["3.1", "3.1900001", "3.15"]) is False
    assert steadiness(5, ["3.1", "0.0", "3.1"]) is None
    assert steadiness(5, ["3.1", "", "3.1"]) is None
    assert steadiness(2, ["3.1", "3.1", "3.1"]) is None
    assert steadiness(5, ["3.1416667", "3.0583333", "3.1"]) is True   # 0.0833334
    assert steadiness(5, ["3.1", "65535.0", "3.1"]) is None         # missing code
    # no look-ahead: an end after t never counts; exactly at t does; left edge open
    ends = [ticks("10.0"), ticks("12.5")]
    labs = [True, True]
    f = lambda t: finish(raw_features(ticks(t), ends, []), labs)
    assert f("12.4999999")[0:2] == (1, 1)          # 10.0 inside (7.5, 12.4999999]
    assert finish(raw_features(ticks("12.4999999"), [ticks("12.5")], []), [True])[:2] == (0, 0)
    assert finish(raw_features(ticks("12.5"), [ticks("12.5")], []), [True])[:2] == (1, 1)
    assert finish(raw_features(ticks("17.5"), [ticks("12.5")], []), [True])[:2] == (0, 0)
    assert finish(raw_features(ticks("17.4999"), [ticks("12.5")], []), [True])[:2] == (1, 1)
    # a future steady row never enters s, z or q at t
    x = finish(raw_features(ticks("20"), [ticks("5"), ticks("20.0000001")], []),
               [False, True])
    assert x[0] == 0 and x[1] == 0 and x[2] == 0.0, x
    # selection path
    D = "2015-01-01"
    rows = [synth_row(2, "A", 0, [0.2, 0.2], 1, date=D),          # W flagged (copy on B)
            synth_row(3, "A", 5, [0.2, 0.2], 1, date=D),          # history touches flag
            synth_row(4, "A", 210, [0.2] * 41, 1, date=D),        # unknown end W
            synth_row(5, "A", 220, [0.3, 0.3], 1, date=D),        # own overlap with next
            synth_row(6, "A", 220.5, [0.3], 1, date=D),
            synth_row(7, "A", 230, [0.1] * 41, 0, date=D),        # unknown-end other row
            synth_row(8, "A", 236, [0.2], 1, date=D),             # origin inside block
            synth_row(9, "A", 250, [0.2], 1, date=D),
            synth_row(10, "A", 253, [0.2], 1, date=D),
            synth_row(11, "B", 0, [0.2, 0.2], 0, date=D)]         # copy of W1 on tag B
    tdate = tag_dates(rows)
    fl = flag_duplicates(rows, tdate)
    assert 2 in fl and 11 in fl, fl
    cs, why, _, _ = build(rows, tdate, fl)
    assert why["duplicate flag"] == 2 and why["unknown end"] == 1, why
    assert why["own overlap"] == 1 and why["origin blocked"] == 1, why
    assert sum(why.values()) == 8, why
    # flagged next wearer row censors at its start; flagged row after E censors
    rows4 = [synth_row(2, "A", 100, [0.2], 1, date=D), synth_row(3, "A", 106, [0.2, 0.2], 1, date=D),
             synth_row(4, "B", 106, [0.2, 0.2], 0, date=D),
             synth_row(5, "A", 200, [0.2], 1, date=D), synth_row(6, "A", 210, [0.2], 1, date=D),
             synth_row(7, "A", 203, [0.1, 0.1], 0, date=D), synth_row(8, "B", 203, [0.1, 0.1], 1, date=D)]
    t4 = tag_dates(rows4)
    f4 = flag_duplicates(rows4, t4)
    assert {3, 4, 7, 8} <= f4, f4
    c4, w4, _, fc4 = build(rows4, t4, f4)
    v = [x for x in c4 if x["line"] == 2][0]
    assert not v["event"] and v["E"] + v["L"] == rows4[1]["start"], v
    assert v["cause"] == "flagged target"
    v = [x for x in c4 if x["line"] == 5][0]
    assert not v["event"] and v["E"] + v["L"] == rows4[5]["start"] and v["cause"] == "flagged row"
    assert fc4["flagged target"] == 1 and fc4["flagged row"] == 1, fc4
    # unknown-end other row censors follow-up at its last known click
    rows3 = [synth_row(2, "A", 0, [0.2], 1, date=D), synth_row(3, "A", 9, [0.2], 1, date=D),
             synth_row(4, "A", 3, [0.1] * 41, 0, date=D)]
    c3, _, _, _ = build(rows3, tag_dates(rows3), set())
    v = [x for x in c3 if x["line"] == 2][0]
    assert not v["event"] and v["E"] + v["L"] == rows3[2]["last"], v
    # Newton fit vs grid optimum (one covariate)
    Dx = [("d", Counter({(1, 0, 0, 0, 0): 1, (0, 0, 0, 0.5, 0): 1, (0, 0, 0, 0, 0.3): 1}),
           (0, 0, 0, 0.5, 0)),
          ("d", Counter({(0, 0, 0, 0.2, 0): 1, (1, 0, 0, 0, 0.1): 1}), (0, 0, 0, 0.2, 0)),
          ("d", Counter({(1, 0, 0, 0.4, 0): 1, (0, 0, 0, 0, 0): 1}), (0, 0, 0, 0, 0))]
    b = fit(Dx, (0,))
    grid = max((loglik(Dx, (0,), [x / 1000]) - 0.5 * (x / 1000) ** 2, x / 1000)
               for x in range(-5000, 5001))
    assert abs(grid[1] - b[0]) < 2e-3, (grid, b)
    # planted and reverse effects
    for mode, sign in (("plant", 1), ("reverse", -1)):
        rows = []
        for k in range(6):
            rows += synth_tag(f"T{k}", mode, 100 + k, f"2015-0{k + 1}-01")
        res = analyse(rows, R=19, out=lambda s: None, sens=False)
        assert (res["beta"][0] > 0) == (sign > 0), (mode, res["beta"])
        if mode == "plant":
            assert res["p_upper"] <= 0.05, res["p_upper"]
        else:
            assert res["verdict"] != "supported", res["verdict"]
    rows = []
    for k in range(6):
        rows += synth_tag(f"T{k}", "plant", 200 + k, f"2015-0{k + 1}-01")
    res = analyse(rows, R=0, out=lambda s: None, sens=False)
    assert res["p_upper"] is None and res["verdict"] != "supported"
    assert verdict(500, 100, 100, 1.0, None, None, 0.1, {"d": (50, 0.1)}, 1.0, 9) != "supported"
    assert verdict(500, 100, 100, -0.5, 0.99, 0.01, -0.1, {"d": (50, -0.1)}, -0.5, 1.2) == "refuted"
    assert verdict(500, 100, 100, -0.1, 0.6, 0.4, -0.1, {"d": (50, -0.1)}, -0.5, 1.7) == "inconclusive"
    assert verdict(500, 10, 100, 1.0, 0.01, 0.99, 0.1, {"d": (50, 0.1)}, 1.0, 9) == "evidence gap"
    print("self-tests passed")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("root", nargs="?")
    ap.add_argument("--permutations", type=int, default=PERMS)
    ap.add_argument("--procs", type=int, default=1)
    ap.add_argument("--cases")
    ap.add_argument("--test", action="store_true")
    ap.add_argument("--earlier", action="store_true",
                    help="first scored version: IPI 65535 (missing code) read as a value")
    a = ap.parse_args()
    global EARLIER
    EARLIER = a.earlier
    if a.test:
        self_test()
        return
    if not a.root:
        sys.exit("give the input directory D")
    rows = load(Path(a.root), manifest())
    analyse(rows, a.permutations, cases_file=a.cases, procs=a.procs)


if __name__ == "__main__":
    main()
