"""Does the post-coda reply shortage survive the tag wearer's own calling cycle?

Implements experiments/own-cycle-plan.md. Standard library only:

    python3 -I experiments/own_cycle.py "$D" [--rotations 499] [--cases FILE]
    python3 -I experiments/own_cycle.py --test

D holds S01/DominicaCodas.csv and S19A/dswp-2014-2016-retagged-maor-2025.csv,
checked against experiments/own-cycle.sha256.

Times are exact integers in units of 1e-22 s (the stored decimals have at most
16 places and rotation offsets are k/1e6 of a cluster span), so every window edge
is compared exactly.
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
U = 10 ** 22                       # time unit: 1e-22 s (16 stored decimals + 6 for offsets)
SEED = 20261221
ROTATIONS = 499
TOL = 2 * U // 1000                # duplicate rule: every ICI within 2 ms
JOIN = 30 * U                      # cluster gap
HORIZON = 60 * U                   # follow-up cap and history window
BLOCK = 7 * U                      # unknown-end other row: last known click + 7 s
CUE = 2 * U                        # cue window (t - 2, t]
LAM = 1.0
REASONS = ("focal unknown", "unknown end", "duplicate flag", "own overlap",
           "origin blocked", "no follow-up", "retained")


def ticks(s):
    f = Fraction(s.strip()) * U
    if f.denominator != 1:
        raise ValueError(f"time {s!r} not representable")
    return int(f)


# ---------------------------------------------------------------- inputs

def manifest():
    out = {}
    for line in Path(__file__).with_name("own-cycle.sha256").read_text().splitlines():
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


def make_row(line, tag, n, gap_strings, start, focal, date=None, ipi=None):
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
                end=clicks[-1] if complete else None, focal=focal, date=date, ipi=ipi)


def coda_ipi(strings):
    """Post hoc review diagnostic only (#71 rule): median of the positive
    IPI1-IPI40 values in ms, 65535 treated as missing; exact Fractions."""
    v = []
    for s in strings:
        s = (s or "").strip()
        try:
            x = Fraction(s)
        except (ValueError, ZeroDivisionError):
            continue
        if 0 < x and x != 65535:
            v.append(x)
    if not v:
        return None
    v.sort()
    n = len(v)
    return v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2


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
                                 [r[f"ICI{j}"] for j in range(1, 41)], r["TsTo"],
                                 focal, dates.get(r["codaNUM2018"]),
                                 coda_ipi([r[f"IPI{j}"] for j in range(1, 41)])))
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


# ---------------------------------------------------------------- intervals

def reach(r):
    return r["end"] if r["complete"] else r["last"]


def clusters(group):
    """List of (start, end, rows) per tag; join if start <= reach so far + 30 s."""
    out = []
    for r in sorted(group, key=lambda r: (r["start"], r["line"])):
        if out and r["start"] <= out[-1][1] + JOIN:
            out[-1][1] = max(out[-1][1], reach(r))
            out[-1][2].append(r)
        else:
            out.append([r["start"], reach(r), [r]])
    return [(min(x["start"] for x in c[2]), c[1], c[2]) for c in out]


def build(rows, tdate, flagged=None, censor_flags=False):
    """Return (intervals, reasons Counter, per-tag context).

    censor_flags (post hoc, after review of the frozen rule): a flagged row
    blocks the interval only if it touches [E - 60 s, E]; a flagged row that
    starts later, inside follow-up (start in (E, stop], a flagged target
    included), censors follow-up at its start instead of excluding the
    interval, so eligibility uses only marks available at E. A flagged next
    wearer row that lies beyond follow-up no longer excludes the interval
    (second post hoc fix, after review of #465)."""
    if flagged is None:
        flagged = flag_duplicates(rows, tdate)
    by_tag = defaultdict(list)
    for r in rows:
        by_tag[r["tag"]].append(r)
    ivs, why, ctx = [], Counter(), {}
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
        ctx[tag] = dict(group=group, clusters=cls, blocks=blocks)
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
            stop, event = min(E + HORIZON, b), False
            if nxt is not None and nxt["start"] > E and cl_of[nxt["line"]] == cl_of[W["line"]] \
                    and nxt["start"] - E <= HORIZON:
                if nxt["start"] <= stop:
                    stop, event = nxt["start"], True
            for s, e in blocks:            # entry into a blocked span censors
                if s <= E < e:
                    break
                if E < s < stop:
                    stop, event = s, False
            origin_blocked = any(s <= E < e for s, e in blocks)
            if censor_flags:
                # only marks that start by E can exclude; a flagged row (the
                # target included) starting in (E, stop] censors at its start,
                # and a flagged next row beyond follow-up is not looked at
                dup = (W["line"] in flagged
                       or any(fs <= E and fe >= E - HORIZON for fs, fe in flag_rows))
                for fs, fe in flag_rows:
                    if E < fs <= stop:
                        stop, event = fs, False
            else:
                dup = (W["line"] in flagged or (nxt is not None and nxt["line"] in flagged)
                       or any(fs <= stop and fe >= E - HORIZON for fs, fe in flag_rows))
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
                ivs.append(dict(tag=tag, date=tdate[tag], line=W["line"], E=E,
                                L=stop - E, event=event, cl=cl_of[W["line"]],
                                target=nxt["line"] if event else None))
    return ivs, why, ctx


# ---------------------------------------------------------------- covariates

def ends_index(group, shift=None):
    """Sorted end times of complete other-voice rows (optionally rotated) and of
    complete wearer rows (unflagged)."""
    oth = []
    for r in group:
        if r["focal"] == 0 and r["complete"]:
            oth.append(r["end"] if shift is None else shift(r))
    return sorted(oth)


def count_in(sorted_list, lo, hi):
    """Number of x with lo < x <= hi."""
    return bisect.bisect_right(sorted_list, hi) - bisect.bisect_right(sorted_list, lo)


def covariates(t, oth, own, cue=CUE, lo_cue=0):
    z = 1 if count_in(oth, t - cue, t - lo_cue) > 0 else 0
    a = math.log1p(count_in(oth, t - HORIZON, t - CUE))
    w = math.log1p(count_in(own, t - HORIZON, t))
    return z, a, w


def risk_sets(ivs, local=False):
    """For each event: (event index, [indices at risk], elapsed).

    local (post hoc sensitivity after review, not in the plan): the risk set
    keeps only intervals of the same tag AND the same 30 s activity cluster."""
    by_tag = defaultdict(list)
    for i, v in enumerate(ivs):
        by_tag[(v["tag"], v["cl"]) if local else v["tag"]].append(i)
    out = []
    for tag in sorted(by_tag):
        idx = by_tag[tag]
        for i in idx:
            if ivs[i]["event"]:
                e = ivs[i]["L"]
                out.append((i, [j for j in idx if ivs[j]["L"] >= e], e))
    return out


def design(ivs, rs, oth_by_tag, own_by_tag, cue=CUE, lo_cue=0):
    """List per event of (date, [(z, a, w) for each at-risk j], position of event)."""
    out = []
    for i, R, e in rs:
        tag = ivs[i]["tag"]
        oth, own = oth_by_tag[tag], own_by_tag[tag]
        X = [covariates(ivs[j]["E"] + e, oth, own, cue, lo_cue) for j in R]
        out.append((ivs[i]["date"], X, R.index(i)))
    return out


# ---------------------------------------------------------------- Cox fit

def cols(X, which):
    return [tuple(x[k] for k in which) for x in X]


def loglik(D, which, beta):
    tot = 0.0
    for _, X, pos in D:
        eta = [sum(b * v for b, v in zip(beta, x)) for x in cols(X, which)]
        m = max(eta)
        tot += eta[pos] - (m + math.log(sum(math.exp(h - m) for h in eta)))
    return tot


def fit(D, which, lam=LAM):
    p = len(which)
    beta = [0.0] * p
    for _ in range(100):
        g = [-lam * b for b in beta]
        H = [[(lam if r == c else 0.0) for c in range(p)] for r in range(p)]
        for _, X, pos in D:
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
    for date, X, pos in D:
        eta = [sum(b * v for b, v in zip(beta, x)) for x in cols(X, which)]
        m = max(eta)
        out.append((date, eta[pos] - (m + math.log(sum(math.exp(h - m) for h in eta)))))
    return out


FULL, BASE = (0, 1, 2), (1, 2)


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


def e_own(D):
    return sum(sum(x[0] for x in X) / len(X) for _, X, _ in D)


def observed(D):
    return sum(X[pos][0] for _, X, pos in D)


# ---------------------------------------------------------------- rotation

def rotation_shifts(ctx, R, flagged, seed=SEED):
    """For each rotation, {tag: {row line: shifted end}} for complete other rows.

    Duplicate-flagged rows are held at their observed ends (never shifted):
    the observed rules never let a flagged row act as a cue or as other
    activity for a retained interval, so the null must not either
    (implementation correction after review of #465; the draw order is
    unchanged)."""
    rng = random.Random(seed)
    out = []
    for _ in range(R):
        rot = {}
        for tag in sorted(ctx):
            ends = {}
            for a, b, members in ctx[tag]["clusters"]:
                L = b - a
                if L <= 0:                 # not rotated: ends stay as observed
                    for r in members:
                        if r["focal"] == 0 and r["complete"]:
                            ends[r["line"]] = r["end"]
                    continue
                k = rng.randrange(1000000)
                u = k * L // 1000000 if (k * L) % 1000000 == 0 else None
                # exact: u = k * L / 1e6; times are scaled so that this is integral
                if u is None:
                    raise ValueError("offset not integral; rescale units")
                for r in members:
                    if r["focal"] == 0 and r["complete"]:
                        if r["line"] in flagged:
                            ends[r["line"]] = r["end"]
                            continue
                        s = r["start"] + u
                        back = L if s >= b else 0
                        ends[r["line"]] = r["end"] + u - back
            rot[tag] = ends
        out.append(rot)
    return out


# ---------------------------------------------------------------- verdict

def verdict(n_ev, n_cue, oe_rot, beta, p_lower, p_upper, gain, per, beta_dom, ci_lo_hr):
    if n_ev < 100 or n_cue < 30 or oe_rot is None or oe_rot >= 1:
        return "evidence gap"
    scored = [g for n, g in per.values() if n >= 10]
    half = sum(1 for g in scored if g > 0) * 2 >= len(scored) and scored
    if (beta < 0 and p_lower is not None and p_lower <= 0.05 and gain > 0 and half
            and beta_dom < 0):
        return "supported"
    if (beta >= 0 and ci_lo_hr > 0.70) or (beta > 0 and p_upper is not None and p_upper <= 0.05):
        return "refuted"
    return "inconclusive"


# ---------------------------------------------------------------- main analysis

def analyse(rows, R=ROTATIONS, out=print, cases=None, censor_flags=False, review=False):
    tdate = tag_dates(rows)
    for t in ("sw115b", "sw133b", "sw134a"):
        if t in tdate and tdate[t] and not tdate[t].startswith("2016"):
            raise ValueError(f"{t} date {tdate[t]} not in 2016")
    flagged = flag_duplicates(rows, tdate)
    _, why0, _ = build(rows, tdate, flagged=set())
    ivs, why, ctx = build(rows, tdate, flagged, censor_flags)
    if censor_flags:
        out("POST HOC: flagged rows inside follow-up censor instead of excluding")
    n_wear = sum(1 for r in rows if r["focal"] == 1) + why["focal unknown"]
    out(f"tag dates: {tdate}")
    out(f"duplicate-flagged rows: {len(flagged)}")
    out("candidate wearer rows (incl. unlabelled rows on tags without wearer labels): "
        f"{n_wear}; " + ", ".join(f"{k} {why[k]}" for k in REASONS)
        + f"; sum {sum(why.values())}")
    out(f"intervals removed by the duplicate rule: {why['duplicate flag']} "
        f"(retained without the rule would be {why0['retained']})")
    rs = risk_sets(ivs)
    oth = {t: ends_index(c["group"]) for t, c in ctx.items()}
    own = {t: sorted(r["end"] for r in c["group"] if r["focal"] == 1 and r["complete"]
                     and r["line"] not in flagged) for t, c in ctx.items()}
    D = design(ivs, rs, oth, own)
    n_ev = len(D)
    O, Eo = observed(D), e_own(D)
    out(f"retained intervals {len(ivs)}, events {n_ev}, censored {len(ivs) - n_ev}")
    # stratified descriptives
    for key, name in (("date", "date"), ("tag", "tag")):
        out(f"-- by {name}: intervals, events, O (cue at event), E_own")
        groups = sorted({v[key] for v in ivs})
        for g in groups:
            nint = sum(1 for v in ivs if v[key] == g)
            sub = [x for (x, (i, _, _)) in zip(D, rs) if ivs[i][key] == g]
            out(f"   {g}: {nint}, {len(sub)}, {observed(sub)}, {e_own(sub):.4f}")
    dom_tag = Counter(ivs[i]["tag"] for i, _, _ in rs).most_common(1)[0]
    dom_cue = sum(X[pos][0] for (x, (i, _, _)) in zip(D, rs) for X, pos in [(x[1], x[2])]
                  if ivs[i]["tag"] == dom_tag[0])
    out(f"dominant tag {dom_tag[0]}: {dom_tag[1]} of {n_ev} events, {dom_cue} of {O} cue events")
    beta = fit(D, FULL)
    out(f"full fit beta (cue, other activity, own activity) = "
        + ", ".join(f"{b:.6f}" for b in beta) + f"; HR cue {math.exp(beta[0]):.4f}")
    gain, per = heldout(D)
    out(f"held-out gain {gain:.6f} nats/event")
    for d, (n, g) in per.items():
        out(f"   {d}: events {n}, gain {g:.6f}{'' if n >= 10 else ' (not scored)'}")
    se, bj = jackknife(D)
    lo, hi = math.exp(beta[0] - 1.96 * se), math.exp(beta[0] + 1.96 * se)
    out(f"jackknife SE {se:.6f}; HR 95% CI {lo:.4f} to {hi:.4f}")
    dom_date = Counter(d for d, _, _ in D).most_common(1)[0][0]
    beta_dom = fit([x for x in D if x[0] != dom_date], FULL)
    out(f"without dominant date {dom_date}: beta cue {beta_dom[0]:.6f}")
    # rotations
    p_lower = p_upper = oe_rot = None
    if R > 0:
        shifts = rotation_shifts(ctx, R, flagged)
        rb, rc = [], []
        for rot in shifts:
            oth_r = {t: sorted(rot[t].values()) for t in ctx}
            Dr = design(ivs, rs, oth_r, own)
            rb.append(fit(Dr, FULL)[0])
            rc.append(observed(Dr))
        p_lower = (1 + sum(1 for b in rb if b <= beta[0])) / (1 + R)
        p_upper = (1 + sum(1 for b in rb if b >= beta[0])) / (1 + R)
        Er = sum(rc) / R
        oe_rot = O / Er if Er > 0 else None
        out(f"rotations {R}: E_rot {Er:.4f}, median rotated beta "
            f"{sorted(rb)[len(rb) // 2]:.6f}, p_lower {p_lower:.4f}, p_upper {p_upper:.4f}")
    else:
        out("rotations 0: p unknown")
    out(f"O {O}; E_own {Eo:.4f}; O/E_own {O / Eo:.4f}; "
        f"O/E_rot {'unknown' if oe_rot is None else f'{oe_rot:.4f}'}")
    v = verdict(n_ev, O, oe_rot, beta[0], p_lower, p_upper, gain, per, beta_dom[0], lo)
    out(f"VERDICT: {v}")
    # sensitivity
    out("-- sensitivity (not used for the verdict)")
    Ds = design(ivs, rs, oth, own, lo_cue=CUE // 8)
    b = fit(Ds, FULL)
    out(f"cue window (0.25, 2]: beta {b[0]:.6f}, HR {math.exp(b[0]):.4f}, "
        f"O {observed(Ds)}, E_own {e_own(Ds):.4f}")
    keep = [k for k, (i, _, _) in enumerate(rs) if ivs[i]["tag"] != "sw061b"]
    Dn = [D[k] for k in keep]
    b = fit(Dn, FULL)
    out(f"without sw061b: events {len(Dn)}, beta {b[0]:.6f}, HR {math.exp(b[0]):.4f}, "
        f"O {observed(Dn)}, E_own {e_own(Dn):.4f}")
    b = fit(D, (0, 1))
    out(f"without own-activity covariate: beta {b[0]:.6f}, HR {math.exp(b[0]):.4f}")
    # POST HOC (after review of #465): same intervals, covariates, lambda and
    # folds; risk sets restricted to the same tag and same activity cluster.
    rsl = risk_sets(ivs, local=True)
    Dl = design(ivs, rsl, oth, own)
    n_comp = sum(1 for _, X, _ in Dl if len(X) > 1)
    n_contrast = sum(1 for _, X, _ in Dl if len({x[0] for x in X}) > 1)
    bl = fit(Dl, FULL)
    gl, perl = heldout(Dl)
    scl = [g for n, g in perl.values() if n >= 10]
    out(f"POST HOC same-cluster risk sets: events {len(Dl)}, with a competitor {n_comp}, "
        f"with a cue contrast {n_contrast}; O {observed(Dl)}, E_own {e_own(Dl):.6f}; "
        f"beta {bl[0]:.6f}, HR {math.exp(bl[0]):.6f}; held-out gain {gl:.8f} nats/event, "
        f"positive on {sum(1 for g in scl if g > 0)} of {len(scl)} scored dates")
    for d, (n, g) in perl.items():
        out(f"   {d}: events {n}, gain {g:.6f}{'' if n >= 10 else ' (not scored)'}")
    if review:
        review_diagnostics(rows, ivs, rs, ctx, oth, own, D, flagged, out)
    if cases:
        with open(cases, "w") as f:
            f.write("tag\tdate\tline\tE_s\tfollowup_s\tevent\ttarget\tcue_at_event\n")
            evz = {i: X[pos][0] for (i, _, _), (_, X, pos) in zip(rs, D)}
            for i, v_ in enumerate(ivs):
                f.write(f"{v_['tag']}\t{v_['date']}\t{v_['line']}\t{Fraction(v_['E'], U)}\t"
                        f"{Fraction(v_['L'], U)}\t{int(v_['event'])}\t{v_['target']}\t"
                        f"{evz.get(i, '')}\n")
    return dict(verdict=v, beta=beta, gain=gain, O=O, E_own=Eo, oe_rot=oe_rot,
                p_lower=p_lower, n_ev=n_ev, why=why)


# ---------------------------------------------------------------- post hoc review diagnostics
# Added after the review of #465 by @siriusfreak. None of this is in the frozen
# plan and none of it enters the verdict. Same intervals, clocks, lambda and folds
# as the frozen run unless a line says otherwise.

AGE_BINS = ((0, U // 4), (U // 4, U), (U, CUE))      # cue age [0, .25], (.25, 1], (1, 2] s
NEAR = Fraction(1, 10)                               # #71: within 0.10 ms of the wearer signature
SPLIT = 3 * U                                        # own-elapsed split at 3 s
DRAWS = 100                                          # matched random removals
BOOT = 200                                           # date bootstrap resamples
DIAG_SEED = 465


def compress(D):
    """Merge identical covariate rows in each risk set (weights) for fast refits;
    the event row is kept as its own entry."""
    out = []
    for date, X, pos in D:
        c = Counter(X)
        xs = list(c)
        out.append((date, xs, [c[x] for x in xs], X[pos]))
    return out


def fit_w(C, lam=LAM):
    p = len(C[0][3]) if C else 0
    beta = [0.0] * p
    for _ in range(100):
        g = [-lam * b for b in beta]
        H = [[(lam if r == c else 0.0) for c in range(p)] for r in range(p)]
        for _, Xs, ns, xe in C:
            eta = [sum(b * v for b, v in zip(beta, x)) for x in Xs]
            m = max(eta)
            wts = [n * math.exp(h - m) for n, h in zip(ns, eta)]
            S = sum(wts)
            mu = [sum(wt * x[k] for wt, x in zip(wts, Xs)) / S for k in range(p)]
            for k in range(p):
                g[k] += xe[k] - mu[k]
            for r in range(p):
                for c in range(r, p):
                    v = sum(wt * x[r] * x[c] for wt, x in zip(wts, Xs)) / S - mu[r] * mu[c]
                    H[r][c] += v
                    if c != r:
                        H[c][r] += v
        step = solve(H, g)
        beta = [b + s for b, s in zip(beta, step)]
        if max(abs(s) for s in step) < 1e-10:
            break
    return beta


def jack_w(C, k=0):
    dates = sorted({c[0] for c in C})
    full = fit_w(C)[k]
    bs = [fit_w([c for c in C if c[0] != d])[k] for d in dates]
    mb = sum(bs) / len(bs)
    se = math.sqrt((len(bs) - 1) / len(bs) * sum((b - mb) ** 2 for b in bs))
    return full, math.exp(full - 1.96 * se), math.exp(full + 1.96 * se)


def boot_w(C, k=0, n=BOOT, seed=DIAG_SEED):
    """Date bootstrap: resample dates with replacement, refit, 2.5/97.5 percentiles."""
    by = defaultdict(list)
    for c in C:
        by[c[0]].append(c)
    dates = sorted(by)
    rng = random.Random(seed)
    hr = []
    for _ in range(n):
        pick = [rng.choice(dates) for _ in dates]
        hr.append(math.exp(fit_w([c for d in pick for c in by[d]])[k]))
    hr.sort()
    return hr[int(0.025 * n)], hr[int(0.975 * n) - 1]


def diag_design(ivs, rs, fn):
    """Generic design: fn(tag, t, elapsed) -> covariate tuple."""
    return [(ivs[i]["date"], [fn(ivs[i]["tag"], ivs[j]["E"] + e, e) for j in R], R.index(i))
            for i, R, e in rs]


def last_end(sorted_list, t):
    k = bisect.bisect_right(sorted_list, t)
    return sorted_list[k - 1] if k else None


def age_bin(oth, t):
    x = last_end(oth, t)
    if x is None:
        return None
    age = t - x
    for b, (lo, hi) in enumerate(AGE_BINS):
        if (age >= lo if b == 0 else age > lo) and age <= hi:
            return b
    return None


def running_index(starts_ends):
    """(sorted starts, running max of reach) for the running covariate."""
    se = sorted(starts_ends)
    mx, best = [], None
    for _, r in se:
        best = r if best is None or r > best else best
        mx.append(best)
    return [s for s, _ in se], mx


def running(idx, t):
    """1 if some other-voice row has started by t and not yet reached its end
    (last known click for unknown-end rows): start <= t < reach."""
    starts, mx = idx
    k = bisect.bisect_right(starts, t)
    return 1 if k and mx[k - 1] > t else 0


def review_diagnostics(rows, ivs, rs, ctx, oth, own, D, flagged, out):
    if out is print:
        out = lambda s: print(s, flush=True)
    out("== POST HOC review diagnostics (after review of #465 by @siriusfreak; "
        "not in the plan, not used for the verdict)")
    O, Eo = observed(D), e_own(D)
    # 0. own-clock share and rotation draw order
    shifts = rotation_shifts(ctx, ROTATIONS, flagged)
    n_draw = sum(1 for t in ctx for a, b, _ in ctx[t]["clusters"] if b - a > 0)
    n_zero = sum(1 for t in ctx for a, b, _ in ctx[t]["clusters"] if b - a <= 0)
    out(f"rotation draw order: {n_draw} clusters with L > 0 take one draw each per "
        f"rotation; {n_zero} clusters with L = 0 take no draw")
    ev = [(ivs[i]["tag"], ivs[i]["E"] + e) for i, _, e in rs]
    rot_bins = [[0, 0, 0] for _ in shifts]
    for r, rot in enumerate(shifts):
        o_r = {t: sorted(rot[t].values()) for t in ctx}
        for tag, t in ev:
            b = age_bin(o_r[tag], t)
            if b is not None:
                rot_bins[r][b] += 1
    E_rot = sum(sum(x) for x in rot_bins) / len(shifts)
    out(f"E_rot {E_rot:.4f}; missing starts against rotation {E_rot - O:.2f}, of which the "
        f"own clock (E_rot - E_own) accounts for {E_rot - Eo:.2f} "
        f"({(E_rot - Eo) / (E_rot - O):.3f}); log scale "
        f"{math.log(Eo / E_rot) / math.log(O / E_rot):.3f}")
    # 1. cue age
    out("-- cue age (time since the latest other end at the event): O, E_rot, O/E_rot, "
        "E_own, O/E_own")
    Da = diag_design(ivs, rs, lambda tag, t, e: (age_bin(oth[tag], t),))
    for b, (lo, hi) in enumerate(AGE_BINS):
        Ob = sum(1 for _, X, pos in Da if X[pos][0] == b)
        Eb = sum(sum(1 for x in X if x[0] == b) / len(X) for _, X, _ in Da)
        Rb = sum(x[b] for x in rot_bins) / len(shifts)
        out(f"   {'[' if b == 0 else '('}{Fraction(lo, U)}, {Fraction(hi, U)}] s: O {Ob}, "
            f"E_rot {Rb:.2f}, O/E_rot {Ob / Rb:.3f}, E_own {Eb:.2f}, O/E_own {Ob / Eb:.3f}")
    # 2. IPI-near other codas
    sig = {}
    for tag, c in ctx.items():
        v = sorted(r["ipi"] for r in c["group"] if r["focal"] == 1 and r["ipi"] is not None)
        if len(v) >= 10:
            n = len(v)
            sig[tag] = v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2
    cases_tags = sorted({v["tag"] for v in ivs})
    comp = {t: [r for r in ctx[t]["group"] if r["focal"] == 0 and r["complete"]]
            for t in cases_tags}
    near = {t: [r for r in comp[t] if t in sig and r["ipi"] is not None
                and abs(r["ipi"] - sig[t]) <= NEAR] for t in cases_tags}
    n_comp = sum(len(v) for v in comp.values())
    n_near = sum(len(v) for v in near.values())
    n_noipi = sum(1 for t in cases_tags for r in comp[t] if r["ipi"] is None)
    allo = [r for r in rows if r["focal"] == 0]
    n_all_near = sum(1 for r in allo if r["tag"] in sig and r["ipi"] is not None
                     and abs(r["ipi"] - sig[r["tag"]]) <= NEAR)
    out(f"-- IPI-near other codas (|coda IPI - wearer signature| <= 0.10 ms; signature = "
        f"median coda IPI of all the tag's wearer rows, a whole-tag quantity): "
        f"{n_near} of {n_comp} complete other codas on case tags "
        f"({n_near / n_comp:.3f}; {n_noipi} without an IPI count as not near); "
        f"{n_all_near} of {len(allo)} other rows on all tags")
    for t in cases_tags:
        out(f"   {t}: signature {float(sig[t]) if t in sig else None}, near {len(near[t])} "
            f"of {len(comp[t])}")
    nearset = {r["line"] for v in near.values() for r in v}
    far_e = {t: sorted(r["end"] for r in comp[t] if r["line"] not in nearset) for t in cases_tags}
    near_e = {t: sorted(r["end"] for r in comp[t] if r["line"] in nearset) for t in cases_tags}

    pts = [(ivs[i]["tag"], [ivs[j]["E"] + e for j in R]) for i, R, e in rs]

    def design_cue(src):
        """Frozen design with z rebuilt from the other-end list src; a and w unchanged."""
        return [(d, [(1 if count_in(src[tag], t - CUE, t) else 0,) + x[1:]
                     for t, x in zip(ts, X)], pos)
                for (d, X, pos), (tag, ts) in zip(D, pts)]

    for name, src in (("near codas removed as cues", far_e), ("near codas alone as cues", near_e)):
        Dx = design_cue(src)
        C = compress(Dx)
        b, lo, hi = jack_w(C)
        bl, bh = boot_w(C)
        out(f"   {name}: O {observed(Dx)}, E_own {e_own(Dx):.2f}, O/E_own "
            f"{observed(Dx) / e_own(Dx):.3f}, HR {math.exp(b):.3f} (jackknife {lo:.3f}-{hi:.3f}; "
            f"date bootstrap {bl:.3f}-{bh:.3f})")
        if src is far_e:
            hr_far = math.exp(b)
    rng = random.Random(DIAG_SEED)
    hrs = []
    for _ in range(DRAWS):
        keep = {}
        for t in cases_tags:
            drop = set(r["line"] for r in rng.sample(comp[t], len(near[t])))
            keep[t] = sorted(r["end"] for r in comp[t] if r["line"] not in drop)
        hrs.append(math.exp(fit_w(compress(design_cue(keep)))[0]))
    hrs.sort()
    ge = sum(1 for h in hrs if h >= hr_far)
    out(f"   random removal of the same number of complete other codas per tag "
        f"({DRAWS} draws, seed {DIAG_SEED}): median HR {hrs[DRAWS // 2]:.3f}, range "
        f"{hrs[0]:.3f}-{hrs[-1]:.3f}; {ge} of {DRAWS} draws >= {hr_far:.3f} "
        f"(P = {(1 + ge) / (1 + DRAWS):.3f})")
    # 3. finer baselines
    C = compress(D)
    b, lo, hi = jack_w(C)
    bl, bh = boot_w(C)
    out(f"-- baselines: frozen strata (tag): HR {math.exp(b):.3f} (jackknife {lo:.3f}-{hi:.3f}; "
        f"date bootstrap {bl:.3f}-{bh:.3f})")
    rsl = risk_sets(ivs, local=True)
    Cl = compress(design(ivs, rsl, oth, own))
    b, lo, hi = jack_w(Cl)
    bl, bh = boot_w(Cl)
    out(f"   strata tag x activity cluster: HR {math.exp(b):.3f} (jackknife {lo:.3f}-{hi:.3f}; "
        f"date bootstrap {bl:.3f}-{bh:.3f})")
    # previous gap: wearer's own last silence before W (previous wearer end to W start),
    # known at E; terciles over retained intervals that have one
    prev = {}
    for tag, c in ctx.items():
        wear = sorted((r for r in c["group"] if r["focal"] == 1), key=lambda r: (r["start"], r["line"]))
        for k in range(1, len(wear)):
            p_ = wear[k - 1]
            if p_["complete"] and wear[k]["start"] > p_["end"]:
                prev[wear[k]["line"]] = wear[k]["start"] - p_["end"]
    gaps = sorted(prev[v["line"]] for v in ivs if v["line"] in prev)
    c1, c2 = gaps[len(gaps) // 3], gaps[2 * len(gaps) // 3]
    terc = []
    for v in ivs:
        g = prev.get(v["line"])
        terc.append(3 if g is None else (0 if g <= c1 else 1 if g <= c2 else 2))
    ivt = [dict(v, cl=(v["cl"], terc[i])) for i, v in enumerate(ivs)]
    rst = risk_sets(ivt, local=True)
    Ct = compress(design(ivt, rst, oth, own))
    b, lo, hi = jack_w(Ct)
    bl, bh = boot_w(Ct)
    out(f"   strata tag x cluster x previous-gap tercile (cuts {float(Fraction(c1, U)):.3f}, "
        f"{float(Fraction(c2, U)):.3f} s; {sum(1 for x in terc if x == 3)} intervals without a "
        f"previous gap form their own level): HR {math.exp(b):.3f} (jackknife {lo:.3f}-{hi:.3f}; "
        f"date bootstrap {bl:.3f}-{bh:.3f})")
    # 4. other coda still running at t
    se_by = {t: running_index([(r["start"], reach(r)) for r in ctx[t]["group"] if r["focal"] == 0])
             for t in cases_tags}
    Dr = diag_design(ivs, rs, lambda tag, t, e: covariates(t, oth[tag], own[tag])
                     + (running(se_by[tag], t),))
    Cr = compress(Dr)
    br = fit_w(Cr)
    _, lo, hi = jack_w(Cr)
    pz = [x for _, X, _ in Dr for x in X if x[0] == 1]
    pn = [x for _, X, _ in Dr for x in X if x[0] == 0]
    out(f"-- running covariate (an other coda started by t and not yet ended): HR cue "
        f"{math.exp(br[0]):.3f} (jackknife {lo:.3f}-{hi:.3f}), HR running {math.exp(br[3]):.3f}; "
        f"running in {sum(x[3] for x in pz) / len(pz):.3f} of cue risk pairs vs "
        f"{sum(x[3] for x in pn) / len(pn):.3f} of non-cue pairs; events while running "
        f"{sum(X[pos][3] for _, X, pos in Dr)}")
    # 5. own-elapsed split
    Ds = diag_design(ivs, rs, lambda tag, t, e: (lambda z, a, w: (z * (e < SPLIT), z * (e >= SPLIT),
                                                                   a, w))(*covariates(t, oth[tag], own[tag])))
    bs = fit_w(compress(Ds))
    out(f"-- own-elapsed split at 3 s: HR cue before {math.exp(bs[0]):.3f}, after "
        f"{math.exp(bs[1]):.3f}")
    for lo_, hi_ in ((0, 3), (3, 10), (10, 60)):
        sub = [x for x, (_, _, e) in zip(D, rs) if lo_ * U <= e < hi_ * U or (hi_ == 60 and e == 60 * U)]
        out(f"   elapsed [{lo_}, {hi_}) s: events {len(sub)}, O {observed(sub)}, "
            f"E_own {e_own(sub):.2f}, O/E_own {observed(sub) / e_own(sub):.3f}")
    # 6. units
    for name, keep in (("sw061b alone", lambda t: t == "sw061b"),
                       ("all but sw061b", lambda t: t != "sw061b")):
        Dk = [x for x, (i, _, _) in zip(D, rs) if keep(ivs[i]["tag"])]
        out(f"-- {name}: events {len(Dk)}, O {observed(Dk)}, HR {math.exp(fit_w(compress(Dk))[0]):.3f}")
    out(f"units: {len(cases_tags)} tags with intervals on {len({v['date'] for v in ivs})} dates")


# ---------------------------------------------------------------- self-tests

def synth_row(line, tag, start_s, gaps_s, focal, date="2015-01-01"):
    return make_row(line, tag, len(gaps_s) + 1, [str(g) for g in gaps_s], str(start_s),
                    focal, date)


def synth_tag(tag, mode, seed, date, n=160):
    """Wearer codas every ~5-9 s; other voice codas at random. mode 'short'
    drops wearer starts within 2 s after an other end; 'reverse' places most
    wearer starts 0.3-1.5 s after an other end."""
    rng = random.Random(seed)
    rows, line, t = [], seed * 10000, 10.0
    others = []
    for _ in range(n):
        s = t + rng.uniform(0.5, 8.0)
        others.append(round(s, 4))
        t = s
    for s in others:
        rows.append(synth_row(line, tag, s, [0.2, 0.2, 0.2], 0, date))
        line += 1
    oth_ends = sorted(s + 0.6 for s in others)
    t = 10.0
    while t < others[-1]:
        if mode == "reverse" and rng.random() < 0.8:
            k = bisect.bisect_right(oth_ends, t + 1.0)
            if k >= len(oth_ends):
                break
            s = oth_ends[k] + rng.uniform(0.3, 1.5)
        else:
            s = t + 1.0 + rng.expovariate(1 / 3.0)
        if mode == "short":
            k = bisect.bisect_right(oth_ends, s) - 1
            while k >= 0 and s - oth_ends[k] <= 2.0:
                s = oth_ends[k] + 2.0 + rng.uniform(0.01, 1.0)
                k = bisect.bisect_right(oth_ends, s) - 1
        s = round(s, 4)
        rows.append(synth_row(line, tag, s, [0.25, 0.25, 0.25, 0.25], 1, date))
        line += 1
        t = s + 1.0
    return rows


def self_test():
    # no look-ahead: an end after t never counts, an end exactly at t does
    oth = [ticks("10.0"), ticks("12.5")]
    assert covariates(ticks("12.4999999"), oth, [])[0] == 0
    assert covariates(ticks("12.5"), oth, [])[0] == 1
    assert covariates(ticks("11.9999999"), [ticks("10.0")], [])[0] == 1
    assert covariates(ticks("12.0"), [ticks("10.0")], [])[0] == 0   # (t-2, t] open at left
    # selection path
    D = "2015-01-01"
    rows = [synth_row(2, "A", 0, [0.2, 0.2], 1, D),          # W flagged (copy on B)
            synth_row(3, "A", 5, [0.2, 0.2], 1, D),          # history touches flag
            synth_row(4, "A", 210, [0.2] * 41, 1, D),        # unknown end W
            synth_row(5, "A", 220, [0.3, 0.3], 1, D),        # own overlap with next
            synth_row(6, "A", 220.5, [0.3], 1, D),
            synth_row(7, "A", 230, [0.1] * 41, 0, D),        # unknown-end other row
            synth_row(8, "A", 234, [0.2], 1, D),             # origin inside block
            synth_row(9, "A", 250, [0.2], 1, D),
            synth_row(10, "A", 253, [0.2], 1, D),
            synth_row(11, "B", 0, [0.2, 0.2], 0, D),         # copy of W1 on tag B
            ]
    tdate = tag_dates(rows)
    fl = flag_duplicates(rows, tdate)
    assert 2 in fl and 11 in fl, fl
    ivs, why, _ = build(rows, tdate, fl)
    assert why["duplicate flag"] >= 1 and why["unknown end"] == 1, why
    assert why["own overlap"] == 1 and why["origin blocked"] == 1, why
    assert sum(why.values()) == 8, why
    # flagged row inside history window blocks an otherwise clean interval
    rows2 = [synth_row(2, "A", 0, [0.2], 1, D), synth_row(3, "A", 4, [0.2], 1, D),
             synth_row(4, "A", 2, [0.1, 0.1], 0, D), synth_row(5, "B", 2, [0.1, 0.1], 1, D)]
    t2 = tag_dates(rows2)
    f2 = flag_duplicates(rows2, t2)
    assert 4 in f2 and 5 in f2
    iv2, w2, _ = build(rows2, t2, f2)
    assert all(v["tag"] != "A" for v in iv2) and w2["duplicate flag"] >= 2, w2
    # post hoc rule: a flagged row starting after the origin censors, not excludes
    rows4 = [synth_row(2, "A", 100, [0.2], 1, D), synth_row(3, "A", 106, [0.2], 1, D),
             synth_row(4, "A", 103, [0.1, 0.1], 0, D), synth_row(5, "B", 103, [0.1, 0.1], 1, D)]
    t4 = tag_dates(rows4)
    f4 = flag_duplicates(rows4, t4)
    iv4, w4, _ = build(rows4, t4, f4)
    assert not any(v["line"] == 2 for v in iv4)
    iv4, w4, _ = build(rows4, t4, f4, censor_flags=True)
    v = [x for x in iv4 if x["line"] == 2][0]
    assert not v["event"] and v["E"] + v["L"] == rows4[2]["start"], v
    # second post hoc fix: a flagged next wearer row beyond follow-up (another
    # cluster) no longer excludes; a flagged target inside follow-up censors at
    # its start (exact tie with the target start)
    rows5 = [synth_row(2, "A", 100, [0.2], 1, D), synth_row(3, "A", 130, [0.1, 0.1], 0, D),
             synth_row(4, "A", 200, [0.3, 0.3], 1, D), synth_row(5, "B", 200, [0.3, 0.3], 0, D)]
    t5 = tag_dates(rows5)
    f5 = flag_duplicates(rows5, t5)
    assert 4 in f5 and 5 in f5 and 2 not in f5, f5
    iv5, _, _ = build(rows5, t5, f5)
    assert not any(v["line"] == 2 for v in iv5)
    iv5, _, _ = build(rows5, t5, f5, censor_flags=True)
    v = [x for x in iv5 if x["line"] == 2][0]
    assert not v["event"] and v["E"] + v["L"] == rows5[1]["last"], v
    rows6 = [synth_row(2, "A", 100, [0.2], 1, D), synth_row(3, "A", 106, [0.3, 0.3], 1, D),
             synth_row(4, "B", 106, [0.3, 0.3], 0, D)]
    t6 = tag_dates(rows6)
    f6 = flag_duplicates(rows6, t6)
    iv6, _, _ = build(rows6, t6, f6, censor_flags=True)
    v = [x for x in iv6 if x["line"] == 2][0]
    assert not v["event"] and v["target"] is None and v["E"] + v["L"] == rows6[1]["start"], v
    # rotation null (correction after review of #465): a duplicate-flagged
    # other row is held at its observed end in every rotation, unflagged rows
    # still move, and the draw stream is the same with or without flags
    rows7 = [synth_row(2, "A", 100, [0.2], 1, D), synth_row(3, "A", 103, [0.1, 0.1], 0, D),
             synth_row(4, "A", 107, [0.1, 0.1, 0.1], 0, D), synth_row(5, "A", 112, [0.2], 1, D),
             synth_row(6, "B", 107, [0.1, 0.1, 0.1], 1, D)]
    t7 = tag_dates(rows7)
    f7 = flag_duplicates(rows7, t7)
    assert 4 in f7 and 6 in f7 and 3 not in f7, f7
    _, _, c7 = build(rows7, t7, f7)
    held = rotation_shifts(c7, 50, f7)
    free = rotation_shifts(c7, 50, set())
    assert all(r["A"][4] == rows7[2]["end"] for r in held)
    assert any(r["A"][4] != rows7[2]["end"] for r in free)
    assert [r["A"][3] for r in held] == [r["A"][3] for r in free]
    assert any(r["A"][3] != rows7[1]["end"] for r in held)
    # unknown-end other row censors follow-up at its last known click
    rows3 = [synth_row(2, "A", 0, [0.2], 1, D), synth_row(3, "A", 9, [0.2], 1, D),
             synth_row(4, "A", 3, [0.1] * 41, 0, D)]
    iv3, w3, _ = build(rows3, tag_dates(rows3))
    v = [x for x in iv3 if x["line"] == 2][0]
    assert not v["event"] and v["E"] + v["L"] == rows3[2]["last"], v
    # post hoc local risk sets: only the same tag and the same activity cluster
    ivl = [dict(tag="A", cl=0, L=5, event=True), dict(tag="A", cl=0, L=9, event=False),
           dict(tag="A", cl=1, L=7, event=True), dict(tag="B", cl=0, L=8, event=True)]
    assert [R for _, R, _ in risk_sets(ivl)] == [[0, 1, 2], [1, 2], [3]]
    assert [R for _, R, _ in risk_sets(ivl, local=True)] == [[0, 1], [2], [3]]
    # post hoc review helpers: cue age bins, running covariate, coda IPI, weighted fit
    oth = [ticks("10.0")]
    assert age_bin(oth, ticks("10.0")) == 0 and age_bin(oth, ticks("10.25")) == 0
    assert age_bin(oth, ticks("10.2500001")) == 1 and age_bin(oth, ticks("11.0")) == 1
    assert age_bin(oth, ticks("12.0")) == 2 and age_bin(oth, ticks("12.0000001")) is None
    idx = running_index([(ticks("5"), ticks("6")), (ticks("1"), ticks("9"))])
    assert running(idx, ticks("8.9")) == 1 and running(idx, ticks("9")) == 0
    assert running(idx, ticks("0.5")) == 0
    assert coda_ipi(["3.1", "0", "65535", "3.3", "", "3.2"]) == Fraction("3.2")
    assert coda_ipi(["3.1", "3.2"]) == Fraction("3.15") and coda_ipi(["0", ""]) is None
    Dw = [("d", [(1, 0.0, 0.0), (0, 0.5, 0.0), (0, 0.5, 0.0), (0, 0.0, 0.3)], 1),
          ("d", [(0, 0.2, 0.0), (1, 0.0, 0.1), (1, 0.0, 0.1)], 0)]
    assert max(abs(x - y) for x, y in zip(fit(Dw, FULL), fit_w(compress(Dw)))) < 1e-9
    # Newton fit vs grid optimum
    Dx = [("d", [(1, 0.0, 0.0), (0, 0.5, 0.0), (0, 0.0, 0.3)], 1),
          ("d", [(0, 0.2, 0.0), (1, 0.0, 0.1)], 0),
          ("d", [(1, 0.4, 0.0), (0, 0.0, 0.0)], 1)]
    b = fit(Dx, (0,))
    grid = max((loglik(Dx, (0,), [x / 1000]) - 0.5 * (x / 1000) ** 2, x / 1000)
               for x in range(-5000, 5001))
    assert abs(grid[1] - b[0]) < 2e-3, (grid, b)
    # planted shortage and reverse effect
    for mode, sign in (("short", -1), ("reverse", 1)):
        rows = []
        for k in range(6):
            rows += synth_tag(f"T{k}", mode, 100 + k, f"2015-0{k + 1}-01")
        lines = []
        res = analyse(rows, R=19, out=lines.append)
        assert (res["beta"][0] < 0) == (sign < 0), (mode, res["beta"])
        if mode == "reverse":
            assert res["verdict"] != "supported", res["verdict"]
    # zero rotations: p unknown, never supported
    rows = []
    for k in range(6):
        rows += synth_tag(f"T{k}", "short", 200 + k, f"2015-0{k + 1}-01")
    res = analyse(rows, R=0, out=lambda s: None)
    assert res["p_lower"] is None and res["verdict"] != "supported"
    assert verdict(500, 100, 0.5, -1.0, None, None, 0.1, {"d": (50, 0.1)}, -1.0, 0.2) != "supported"
    assert verdict(500, 100, 0.5, 0.5, 0.9, 0.01, -0.1, {"d": (50, -0.1)}, 0.5, 1.2) == "refuted"
    print("self-tests passed")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("root", nargs="?")
    ap.add_argument("--rotations", type=int, default=ROTATIONS)
    ap.add_argument("--cases")
    ap.add_argument("--test", action="store_true")
    ap.add_argument("--posthoc-censor", action="store_true",
                    help="post hoc: flagged rows after the origin censor follow-up")
    ap.add_argument("--posthoc-review", action="store_true",
                    help="post hoc diagnostics requested in review of #465 (not for the verdict)")
    a = ap.parse_args()
    if a.test:
        self_test()
        return
    if not a.root:
        sys.exit("give the input directory D")
    rows = load(Path(a.root), manifest())
    analyse(rows, a.rotations, cases=a.cases, censor_flags=a.posthoc_censor,
            review=a.posthoc_review)


if __name__ == "__main__":
    main()
