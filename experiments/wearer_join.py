"""Does the tag wearer start into another whale's coda beyond its own calling cycle?

Implements experiments/wearer-join-plan.md. Standard library only:

    python3 -I experiments/wearer_join.py "$D" [--rotations 499] [--procs 4] [--cases FILE]
    python3 -I experiments/wearer_join.py --test

D holds S01/DominicaCodas.csv and S19A/dswp-2014-2016-retagged-maor-2025.csv,
checked against experiments/wearer-join.sha256.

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
U = 10 ** 22                       # time unit: 1e-22 s
SEED = 20261221
ROTATIONS = 499
TOL = 2 * U // 1000                # duplicate rule: every ICI within 2 ms
SHARED = U // 1000                 # shared-click screen: 1 ms
JOIN = 30 * U                      # cluster gap
HORIZON = 60 * U                   # follow-up cap and history window
BLOCK = 7 * U                      # unknown-end other row: last known click + 7 s
ONW = 1 * U                        # cue window: first click in (t - 1, t]
ENDW = 2 * U                       # shortage window: end in (t - 2, t]
LAM = 1.0
IPI_BAND = Fraction(1, 10)         # ms
REASONS = ("focal unknown", "unknown end", "duplicate flag", "own overlap",
           "origin blocked", "no follow-up", "retained")
NAMES = ("z_on", "z_end", "a", "b", "w")
FULL, BASE = (0, 1, 2, 3, 4), (1, 2, 3, 4)


def ticks(s):
    f = Fraction(s.strip()) * U
    if f.denominator != 1:
        raise ValueError(f"time {s!r} not representable")
    return int(f)


# ---------------------------------------------------------------- inputs

def manifest():
    out = {}
    for line in Path(__file__).with_name("wearer-join.sha256").read_text().splitlines():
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


def median(xs):
    xs = sorted(xs)
    n = len(xs)
    if not n:
        return None
    return xs[n // 2] if n % 2 else (xs[n // 2 - 1] + xs[n // 2]) / 2


def row_ipi(strings):
    vals = []
    for s in strings:
        s = (s or "").strip()
        if not s:
            continue
        v = Fraction(s)
        if 0 < v < 20:
            vals.append(v)
    return median(vals)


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
                                 row_ipi([r.get(f"IPI{j}") for j in range(1, 41)])))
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


def build(rows, tdate, flagged=None):
    """Return (intervals, reasons Counter, per-tag context, censored-by-flag count)."""
    if flagged is None:
        flagged = flag_duplicates(rows, tdate)
    by_tag = defaultdict(list)
    for r in rows:
        by_tag[r["tag"]].append(r)
    ivs, why, ctx, flag_cens = [], Counter(), {}, 0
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
                    and nxt["start"] - E <= HORIZON and nxt["start"] <= stop:
                stop, event = nxt["start"], True
            origin_blocked = any(s <= E < e for s, e in blocks)
            for s, e in blocks:            # entry into a blocked span censors
                if E < s < stop:
                    stop, event = s, False
            censored_flag = False
            for fs, fe in flag_rows:       # flagged row starting in follow-up censors
                if E < fs <= stop:
                    stop, event, censored_flag = fs, False, True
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
                flag_cens += censored_flag
                ivs.append(dict(tag=tag, date=tdate[tag], line=W["line"], E=E,
                                L=stop - E, event=event,
                                target=nxt["line"] if event else None))
    return ivs, why, ctx, flag_cens


# ---------------------------------------------------------------- covariates

def count_in(sorted_list, lo, hi):
    """Number of x with lo < x <= hi."""
    return bisect.bisect_right(sorted_list, hi) - bisect.bisect_right(sorted_list, lo)


def tag_lists(group, flagged, keep_cue=None, like=None):
    """Sorted event times for one tag: other onsets (cue), other onsets (all, for b),
    other complete ends, unflagged complete wearer ends; optional split of cue onsets."""
    oth = [r for r in group if r["focal"] == 0]
    cue = sorted(r["start"] for r in oth if keep_cue is None or keep_cue(r))
    ons = sorted(r["start"] for r in oth)
    ends = sorted(r["end"] for r in oth if r["complete"])
    own = sorted(r["end"] for r in group if r["focal"] == 1 and r["complete"]
                 and r["line"] not in flagged)
    out = dict(cue=cue, ons=ons, ends=ends, own=own)
    if like is not None:
        out["like"] = sorted(r["start"] for r in oth if like(r) is True)
        out["unlike"] = sorted(r["start"] for r in oth if like(r) is not True)
    return out


def covariates(t, L, lo_cue=0, split=False):
    """Covariates at absolute time t from clicks at or before t only."""
    z_end = 1 if count_in(L["ends"], t - ENDW, t) > 0 else 0
    a = math.log1p(count_in(L["ends"], t - HORIZON, t - ENDW))
    b = math.log1p(count_in(L["ons"], t - HORIZON, t - ONW))
    w = math.log1p(count_in(L["own"], t - HORIZON, t))
    if split:
        zl = 1 if count_in(L["like"], t - ONW, t - lo_cue) > 0 else 0
        zu = 1 if count_in(L["unlike"], t - ONW, t - lo_cue) > 0 else 0
        return (zl, zu, z_end, a, b, w)
    z_on = 1 if count_in(L["cue"], t - ONW, t - lo_cue) > 0 else 0
    return (z_on, z_end, a, b, w)


def risk_sets(ivs):
    """For each event: (event index, [indices at risk], elapsed)."""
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


def design(ivs, rs, lists, lo_cue=0, split=False):
    """Per event: (date, Counter{covariate tuple: multiplicity} over the risk set,
    covariate tuple of the event)."""
    out = []
    for i, R, e in rs:
        L = lists[ivs[i]["tag"]]
        c = Counter(covariates(ivs[j]["E"] + e, L, lo_cue, split) for j in R)
        out.append((ivs[i]["date"], c, covariates(ivs[i]["E"] + e, L, lo_cue, split)))
    return out


# ---------------------------------------------------------------- Cox fit

def proj(D, which):
    out = []
    for date, c, x in D:
        cc = Counter()
        for k, m in c.items():
            cc[tuple(k[q] for q in which)] += m
        out.append((date, list(cc.items()), tuple(x[q] for q in which)))
    return out


def loglik(P, beta):
    tot = 0.0
    for _, items, x in P:
        eta = [sum(b * v for b, v in zip(beta, k)) for k, _ in items]
        m = max(eta)
        tot += sum(b * v for b, v in zip(beta, x)) - (
            m + math.log(sum(mu * math.exp(h - m) for h, (_, mu) in zip(eta, items))))
    return tot


def fit_p(P, p, lam=LAM):
    beta = [0.0] * p
    for _ in range(100):
        g = [-lam * b for b in beta]
        H = [[(lam if r == c else 0.0) for c in range(p)] for r in range(p)]
        for _, items, x in P:
            eta = [sum(b * v for b, v in zip(beta, k)) for k, _ in items]
            m = max(eta)
            wts = [mu * math.exp(h - m) for h, (_, mu) in zip(eta, items)]
            S = sum(wts)
            mean = [sum(wt * k[q] for wt, (k, _) in zip(wts, items)) / S for q in range(p)]
            for q in range(p):
                g[q] += x[q] - mean[q]
            for r in range(p):
                for c in range(r, p):
                    v = sum(wt * k[r] * k[c] for wt, (k, _) in zip(wts, items)) / S \
                        - mean[r] * mean[c]
                    H[r][c] += v
                    if c != r:
                        H[c][r] += v
        step = solve(H, g)
        beta = [b + s for b, s in zip(beta, step)]
        if max(abs(s) for s in step) < 1e-10:
            break
    return beta


def fit(D, which, lam=LAM):
    return fit_p(proj(D, which), len(which), lam)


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
    for date, items, x in proj(D, which):
        eta = [sum(b * v for b, v in zip(beta, k)) for k, _ in items]
        m = max(eta)
        out.append((date, sum(b * v for b, v in zip(beta, x)) - (
            m + math.log(sum(mu * math.exp(h - m) for h, (_, mu) in zip(eta, items))))))
    return out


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


def e_own(D, k=0):
    return sum(sum(mu * key[k] for key, mu in c.items()) / sum(c.values()) for _, c, _ in D)


def observed(D, k=0):
    return sum(x[k] for _, _, x in D)


def phi(x):
    return 0.5 * (1 + math.erf(x / math.sqrt(2)))


# ---------------------------------------------------------------- rotation

def rotation_offsets(ctx, R, seed=SEED):
    """For each rotation, {tag: [(cluster start, end, offset u)]} drawn in the frozen order."""
    rng = random.Random(seed)
    out = []
    for _ in range(R):
        rot = {}
        for tag in sorted(ctx):
            offs = []
            for a, b, members in ctx[tag]["clusters"]:
                L = b - a
                if L <= 0:
                    continue
                k = rng.randrange(1000000)
                if (k * L) % 1000000:
                    raise ValueError("offset not integral; rescale units")
                offs.append((members, b, L, k * L // 1000000))
            rot[tag] = offs
        out.append(rot)
    return out


def rotated_lists(ctx, rot, flagged):
    lists = {}
    for tag, c in ctx.items():
        moved = {}
        for members, b, L, u in rot.get(tag, []):
            for r in members:
                if r["focal"] == 0:
                    s = r["start"] + u
                    back = L if s >= b else 0
                    moved[r["line"]] = u - back
        oth = [r for r in c["group"] if r["focal"] == 0]
        ons = sorted(r["start"] + moved.get(r["line"], 0) for r in oth)
        ends = sorted(r["end"] + moved.get(r["line"], 0) for r in oth if r["complete"])
        own = sorted(r["end"] for r in c["group"] if r["focal"] == 1 and r["complete"]
                     and r["line"] not in flagged)
        lists[tag] = dict(cue=ons, ons=ons, ends=ends, own=own)
    return lists


_W = {}


def _rot_worker(args):
    rot = args
    ivs, rs, ctx, flagged = _W["ivs"], _W["rs"], _W["ctx"], _W["flagged"]
    Dr = design(ivs, rs, rotated_lists(ctx, rot, flagged))
    return fit(Dr, FULL)[0], observed(Dr)


def run_rotations(ivs, rs, ctx, flagged, R, procs=1):
    rots = rotation_offsets(ctx, R)
    _W.update(ivs=ivs, rs=rs, ctx=ctx, flagged=flagged)
    if procs > 1:
        import multiprocessing as mp
        with mp.get_context("fork").Pool(procs) as pool:
            res = pool.map(_rot_worker, rots, chunksize=4)
    else:
        res = [_rot_worker(r) for r in rots]
    return [r[0] for r in res], [r[1] for r in res]


# ---------------------------------------------------------------- verdict

def verdict(n_ev, eown, beta, p_lower, p_upper, gain, per, beta_dom, ci_hi_hr):
    if n_ev < 100 or eown < 15:
        return "evidence gap"
    scored = [g for n, g in per.values() if n >= 10]
    half = bool(scored) and sum(1 for g in scored if g > 0) * 2 >= len(scored)
    if (beta > 0 and p_upper is not None and p_upper <= 0.05 and gain > 0 and half
            and beta_dom > 0):
        return "supported"
    if (beta <= 0 and ci_hi_hr < 1.5) or (beta < 0 and p_lower is not None and p_lower <= 0.05):
        return "refuted"
    return "inconclusive"


# ---------------------------------------------------------------- main analysis

def wearer_ipi_ref(group, flagged):
    vals = [r["ipi"] for r in group if r["focal"] == 1 and r["complete"]
            and r["line"] not in flagged and r["ipi"] is not None]
    return median(vals)


def shared_click(r, wear_clicks):
    for c in r["clicks"]:
        k = bisect.bisect_left(wear_clicks, c - SHARED)
        if k < len(wear_clicks) and wear_clicks[k] <= c + SHARED:
            return True
    return False


def analyse(rows, R=ROTATIONS, out=print, cases=None, procs=1, sens=True):
    tdate = tag_dates(rows)
    for t in ("sw115b", "sw133b", "sw134a"):
        if t in tdate and tdate[t] and not tdate[t].startswith("2016"):
            raise ValueError(f"{t} date {tdate[t]} not in 2016")
    flagged = flag_duplicates(rows, tdate)
    _, why0, _, _ = build(rows, tdate, flagged=set())
    ivs, why, ctx, fcens = build(rows, tdate, flagged)
    n_wear = sum(1 for r in rows if r["focal"] == 1) + why["focal unknown"]
    out(f"tag dates: {tdate}")
    out(f"duplicate-flagged rows: {len(flagged)} "
        f"(wearer {sum(1 for r in rows if r['line'] in flagged and r['focal'] == 1)})")
    out("candidate wearer rows (incl. unlabelled rows on tags without wearer labels): "
        f"{n_wear}; " + ", ".join(f"{k} {why[k]}" for k in REASONS)
        + f"; sum {sum(why.values())}")
    assert sum(why.values()) == n_wear
    out(f"duplicate rule: {why['duplicate flag']} intervals excluded, {fcens} retained "
        f"intervals censored at a flagged row (retained without the rule would be "
        f"{why0['retained']})")
    rs = risk_sets(ivs)
    lists = {t: tag_lists(c["group"], flagged) for t, c in ctx.items()}
    D = design(ivs, rs, lists)
    n_ev = len(D)
    O, Eo = observed(D), e_own(D)
    out(f"retained intervals {len(ivs)}, events {n_ev}, censored {len(ivs) - n_ev}")
    for key in ("date", "tag"):
        out(f"-- by {key}: intervals, events, O (cue at event), E_own")
        for g in sorted({v[key] for v in ivs}):
            nint = sum(1 for v in ivs if v[key] == g)
            sub = [x for x, (i, _, _) in zip(D, rs) if ivs[i][key] == g]
            out(f"   {g}: {nint}, {len(sub)}, {observed(sub)}, {e_own(sub):.4f}")
    dom_tag, dom_n = Counter(ivs[i]["tag"] for i, _, _ in rs).most_common(1)[0]
    dom_cue = sum(x[2][0] for x, (i, _, _) in zip(D, rs) if ivs[i]["tag"] == dom_tag)
    out(f"dominant tag {dom_tag}: {dom_n} of {n_ev} events, {dom_cue} of {O} cue events")
    beta = fit(D, FULL)
    out("full fit beta (" + ", ".join(NAMES) + ") = "
        + ", ".join(f"{b:.6f}" for b in beta) + f"; HR cue {math.exp(beta[0]):.4f}")
    bb = fit(D, BASE)
    out("base fit beta (" + ", ".join(NAMES[1:]) + ") = " + ", ".join(f"{b:.6f}" for b in bb))
    gain, per = heldout(D)
    out(f"held-out gain {gain:.8f} nats/event")
    for d, (n, g) in per.items():
        out(f"   {d}: events {n}, gain {g:.8f}{'' if n >= 10 else ' (not scored)'}")
    se, bj = jackknife(D)
    lo, hi = math.exp(beta[0] - 1.96 * se), math.exp(beta[0] + 1.96 * se)
    out(f"jackknife SE {se:.6f}; HR 95% CI {lo:.4f} to {hi:.4f}")
    out("   leave-one-date-out beta: " + ", ".join(f"{d} {b:.4f}" for d, b in bj.items()))
    power = phi(math.log(2) / se - 1.645) if se > 0 else None
    out(f"approximate power at HR 2.0: {power:.3f}")
    dom_date = Counter(d for d, _, _ in D).most_common(1)[0][0]
    beta_dom = fit([x for x in D if x[0] != dom_date], FULL)
    out(f"without dominant date {dom_date}: beta cue {beta_dom[0]:.6f}, "
        f"HR {math.exp(beta_dom[0]):.4f}")
    p_lower = p_upper = Er = None
    if R > 0:
        rb, rc = run_rotations(ivs, rs, ctx, flagged, R, procs)
        p_lower = (1 + sum(1 for b in rb if b <= beta[0])) / (1 + R)
        p_upper = (1 + sum(1 for b in rb if b >= beta[0])) / (1 + R)
        Er = sum(rc) / R
        srb = sorted(rb)
        out(f"rotations {R}: E_rot {Er:.4f}, rotated beta median {srb[len(srb) // 2]:.6f}, "
            f"mean {sum(rb) / R:.6f}, p_upper {p_upper:.4f}, p_lower {p_lower:.4f}")
    else:
        out("rotations 0: p unknown")
    out(f"O {O}; E_own {Eo:.4f}; O/E_own {O / Eo:.4f}; "
        f"O/E_rot {'unknown' if not Er else f'{O / Er:.4f}'}")
    v = verdict(n_ev, Eo, beta[0], p_lower, p_upper, gain, per, beta_dom[0], hi)
    out(f"VERDICT: {v}")
    if sens:
        out("-- sensitivity (not used for the verdict)")
        Ds = design(ivs, rs, lists, lo_cue=U // 5)
        b = fit(Ds, FULL)
        out(f"cue first click 0.2-1 s old: beta {b[0]:.6f}, HR {math.exp(b[0]):.4f}, "
            f"O {observed(Ds)}, E_own {e_own(Ds):.4f}")
        keep = [k for k, (i, _, _) in enumerate(rs) if ivs[i]["tag"] != "sw061b"]
        Dn = [D[k] for k in keep]
        b = fit(Dn, FULL)
        out(f"without sw061b: events {len(Dn)}, beta {b[0]:.6f}, HR {math.exp(b[0]):.4f}, "
            f"O {observed(Dn)}, E_own {e_own(Dn):.4f}")
        lists_s, nshared = {}, 0
        for t, c in ctx.items():
            wc = sorted(x for r in c["group"] if r["focal"] == 1 for x in r["clicks"])
            bad = {r["line"] for r in c["group"] if r["focal"] == 0 and shared_click(r, wc)}
            nshared += len(bad)
            lists_s[t] = tag_lists(c["group"], flagged, keep_cue=lambda r, bad=bad:
                                   r["line"] not in bad)
        Dsh = design(ivs, rs, lists_s)
        b = fit(Dsh, FULL)
        out(f"shared-click screen ({nshared} other rows dropped from the cue): "
            f"beta {b[0]:.6f}, HR {math.exp(b[0]):.4f}, O {observed(Dsh)}, "
            f"E_own {e_own(Dsh):.4f}")
        lists_i, nlike = {}, Counter()
        for t, c in ctx.items():
            ref = wearer_ipi_ref(c["group"], flagged)

            def like(r, ref=ref):
                if ref is None or r["ipi"] is None:
                    return None
                return abs(r["ipi"] - ref) <= IPI_BAND
            for r in c["group"]:
                if r["focal"] == 0:
                    nlike[like(r)] += 1
            lists_i[t] = tag_lists(c["group"], flagged, like=like)
        Di = design(ivs, rs, lists_i, split=True)
        b = fit(Di, (0, 1, 2, 3, 4, 5))
        out(f"pulse-interval split (other rows: like {nlike[True]}, unlike {nlike[False]}, "
            f"unknown {nlike[None]}): HR like {math.exp(b[0]):.4f} "
            f"(O {observed(Di, 0)}, E_own {e_own(Di, 0):.4f}), "
            f"HR unlike/unknown {math.exp(b[1]):.4f} "
            f"(O {observed(Di, 1)}, E_own {e_own(Di, 1):.4f})")
    if cases:
        with open(cases, "w") as f:
            f.write("tag\tdate\tline\tE_s\tfollowup_s\tevent\ttarget\tcue_at_event\n")
            evz = {i: x[2][0] for (i, _, _), x in zip(rs, D)}
            for i, v_ in enumerate(ivs):
                f.write(f"{v_['tag']}\t{v_['date']}\t{v_['line']}\t{Fraction(v_['E'], U)}\t"
                        f"{Fraction(v_['L'], U)}\t{int(v_['event'])}\t{v_['target']}\t"
                        f"{evz.get(i, '')}\n")
    return dict(verdict=v, beta=beta, gain=gain, O=O, E_own=Eo, E_rot=Er,
                p_upper=p_upper, p_lower=p_lower, n_ev=n_ev, why=why)


# ---------------------------------------------------------------- self-tests

def synth_row(line, tag, start_s, gaps_s, focal, date="2015-01-01"):
    return make_row(line, tag, len(gaps_s) + 1, [str(g) for g in gaps_s], str(start_s),
                    focal, date)


def synth_tag(tag, mode, seed, date, n=160):
    """Other voice codas at random; wearer codas every ~4-8 s. mode 'join' puts
    most wearer starts 0.1-0.9 s after an other onset; 'reverse' moves any wearer
    start that falls within 1 s after an other onset to after that window."""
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
    t = 10.0
    while t < others[-1]:
        if mode == "join" and rng.random() < 0.7:
            k = bisect.bisect_right(others, t + 1.0)
            if k >= len(others):
                break
            s = others[k] + rng.uniform(0.1, 0.9)
        else:
            s = t + 1.0 + rng.expovariate(1 / 3.0)
        if mode == "reverse":
            k = bisect.bisect_right(others, s) - 1
            while k >= 0 and s - others[k] < 1.0:
                s = others[k] + 1.0 + rng.uniform(0.01, 0.5)
                k = bisect.bisect_right(others, s) - 1
        s = round(s, 4)
        rows.append(synth_row(line, tag, s, [0.25, 0.25, 0.25, 0.25], 1, date))
        line += 1
        t = s + 1.0
    return rows


def self_test():
    D0 = "2015-01-01"
    # no look-ahead: onsets/ends after t never count, at t they do; left edge open
    L = dict(cue=[ticks("10.0")], ons=[ticks("10.0")], ends=[ticks("10.6")], own=[])
    assert covariates(ticks("9.9999999"), L)[0] == 0
    assert covariates(ticks("10.0"), L)[0] == 1
    assert covariates(ticks("10.9999999"), L)[0] == 1
    assert covariates(ticks("11.0"), L)[0] == 0
    assert covariates(ticks("10.5999999"), L)[1] == 0
    assert covariates(ticks("10.6"), L)[1] == 1
    assert covariates(ticks("12.6"), L)[1] == 0
    # later clicks of a cue row cannot enter any covariate at t
    flagged = set()
    r1 = synth_row(2, "A", 10.0, [0.2, 0.2, 3.0], 0, D0)
    r2 = synth_row(2, "A", 10.0, [0.2, 0.2, 5.0], 0, D0)   # clicks after 10.4 s differ
    for t in ("10.1", "10.3", "10.9", "13.3999"):
        c1 = covariates(ticks(t), tag_lists([r1], flagged))
        c2 = covariates(ticks(t), tag_lists([r2], flagged))
        assert c1 == c2, (t, c1, c2)
    # selection path
    rows = [synth_row(2, "A", 0, [0.2, 0.2], 1, D0),          # W flagged (copy on B)
            synth_row(3, "A", 5, [0.2, 0.2], 1, D0),          # history touches flag
            synth_row(4, "A", 210, [0.2] * 41, 1, D0),        # unknown end W
            synth_row(5, "A", 220, [0.3, 0.3], 1, D0),        # own overlap with next
            synth_row(6, "A", 220.5, [0.3], 1, D0),
            synth_row(7, "A", 230, [0.1] * 41, 0, D0),        # unknown-end other row
            synth_row(8, "A", 234, [0.2], 1, D0),             # origin inside block
            synth_row(9, "A", 250, [0.2], 1, D0),
            synth_row(10, "A", 253, [0.2], 1, D0),
            synth_row(11, "B", 0, [0.2, 0.2], 0, D0)]         # copy of W1 on tag B
    tdate = tag_dates(rows)
    fl = flag_duplicates(rows, tdate)
    assert 2 in fl and 11 in fl, fl
    ivs, why, _, _ = build(rows, tdate, fl)
    assert why["duplicate flag"] == 2 and why["unknown end"] == 1, why
    assert why["own overlap"] == 1 and why["origin blocked"] == 1, why
    assert sum(why.values()) == 8, why
    # flagged W' censors at its start; flagged row inside follow-up censors at its start
    rows4 = [synth_row(2, "A", 100, [0.2], 1, D0), synth_row(3, "A", 106, [0.2, 0.2], 1, D0),
             synth_row(4, "B", 106, [0.2, 0.2], 0, D0)]
    t4 = tag_dates(rows4)
    f4 = flag_duplicates(rows4, t4)
    assert 3 in f4
    iv4, w4, _, fc = build(rows4, t4, f4)
    v = [x for x in iv4 if x["line"] == 2][0]
    assert not v["event"] and v["E"] + v["L"] == rows4[1]["start"] and fc == 1, v
    rows5 = [synth_row(2, "A", 100, [0.2], 1, D0), synth_row(3, "A", 108, [0.2], 1, D0),
             synth_row(4, "A", 103, [0.1, 0.1], 0, D0), synth_row(5, "B", 103, [0.1, 0.1], 1, D0)]
    t5 = tag_dates(rows5)
    f5 = flag_duplicates(rows5, t5)
    iv5, _, _, _ = build(rows5, t5, f5)
    v = [x for x in iv5 if x["line"] == 2][0]
    assert not v["event"] and v["E"] + v["L"] == rows5[2]["start"], v
    # flagged row in history excludes regardless of where its later clicks fall
    rows6 = [synth_row(2, "A", 100, [0.2], 1, D0), synth_row(3, "A", 104, [0.2], 1, D0),
             synth_row(4, "A", 70, [0.1, 0.1], 0, D0), synth_row(5, "B", 70, [0.1, 0.1], 1, D0)]
    t6 = tag_dates(rows6)
    iv6, w6, _, _ = build(rows6, t6, flag_duplicates(rows6, t6))
    assert not any(x["line"] == 2 for x in iv6) and w6["duplicate flag"] >= 1, w6
    # unknown-end other row censors follow-up at its last known click
    rows3 = [synth_row(2, "A", 0, [0.2], 1, D0), synth_row(3, "A", 9, [0.2], 1, D0),
             synth_row(4, "A", 3, [0.1] * 41, 0, D0)]
    iv3, _, _, _ = build(rows3, tag_dates(rows3))
    v = [x for x in iv3 if x["line"] == 2][0]
    assert not v["event"] and v["E"] + v["L"] == rows3[2]["last"], v
    # Newton fit vs grid optimum; compressed = uncompressed log-likelihood
    Dx = [("d", Counter({(1, 0.0): 1, (0, 0.5): 1, (0, 0.0): 1}), (0, 0.5)),
          ("d", Counter({(0, 0.2): 1, (1, 0.0): 1}), (0, 0.2)),
          ("d", Counter({(1, 0.4): 2, (0, 0.0): 1}), (1, 0.4))]
    b = fit(Dx, (0,))
    grid = max((loglik(proj(Dx, (0,)), [x / 1000]) - 0.5 * (x / 1000) ** 2, x / 1000)
               for x in range(-5000, 5001))
    assert abs(grid[1] - b[0]) < 2e-3, (grid, b)
    flat = 0.0
    for _, c, x in Dx:
        keys = [k for k, m in c.items() for _ in range(m)]
        flat += 0.3 * x[0] - math.log(sum(math.exp(0.3 * k[0]) for k in keys))
    assert abs(flat - loglik(proj(Dx, (0,)), [0.3])) < 1e-12
    # planted join and reverse effect
    for mode, sign in (("join", 1), ("reverse", -1)):
        rows = []
        for k in range(6):
            rows += synth_tag(f"T{k}", mode, 100 + k, f"2015-0{k + 1}-01")
        res = analyse(rows, R=19, out=lambda s: None, sens=False)
        assert (res["beta"][0] > 0) == (sign > 0), (mode, res["beta"])
        if mode == "reverse":
            assert res["verdict"] != "supported", res["verdict"]
        else:
            assert res["verdict"] == "supported", res
    # zero rotations: p unknown, never supported
    rows = []
    for k in range(6):
        rows += synth_tag(f"T{k}", "join", 200 + k, f"2015-0{k + 1}-01")
    res = analyse(rows, R=0, out=lambda s: None, sens=False)
    assert res["p_upper"] is None and res["verdict"] != "supported"
    assert verdict(500, 100, 1.0, None, None, 0.1, {"d": (50, 0.1)}, 1.0, 3.0) != "supported"
    assert verdict(500, 100, -0.5, 0.01, 0.99, -0.1, {"d": (50, -0.1)}, -0.5, 0.9) == "refuted"
    assert verdict(500, 10, 1.0, 0.99, 0.01, 0.1, {"d": (50, 0.1)}, 1.0, 3.0) == "evidence gap"
    print("self-tests passed")


def posthoc(rows, out=print):
    """Post hoc (after scoring, not in the frozen plan): O and E_own by the age of the
    latest other-voice first click at the event time, at equal own elapsed time."""
    tdate = tag_dates(rows)
    flagged = flag_duplicates(rows, tdate)
    ivs, _, ctx, _ = build(rows, tdate, flagged)
    rs = risk_sets(ivs)
    lists = {t: tag_lists(c["group"], flagged) for t, c in ctx.items()}
    bins = [(0, U // 5), (U // 5, U // 2), (U // 2, U), (U, 2 * U), (2 * U, 3 * U)]

    def inbin(t, L, lo, hi):          # some first click with age in [lo, hi)
        return count_in(L["ons"], t - hi, t - lo) > 0
    out("POST HOC: events with an other-voice first click aged [lo, hi) s at the event time")
    for lo, hi in bins:
        o = e = 0.0
        for i, R, el in rs:
            L = lists[ivs[i]["tag"]]
            o += inbin(ivs[i]["E"] + el, L, lo, hi)
            e += sum(inbin(ivs[j]["E"] + el, L, lo, hi) for j in R) / len(R)
        out(f"   [{Fraction(lo, U)}, {Fraction(hi, U)}): O {int(o)}, E_own {e:.4f}, "
            f"O/E_own {o / e:.4f}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("root", nargs="?")
    ap.add_argument("--rotations", type=int, default=ROTATIONS)
    ap.add_argument("--procs", type=int, default=1)
    ap.add_argument("--cases")
    ap.add_argument("--test", action="store_true")
    ap.add_argument("--posthoc", action="store_true",
                    help="post hoc: O and E_own by onset age (not in the frozen plan)")
    a = ap.parse_args()
    if a.test:
        self_test()
        return
    if not a.root:
        sys.exit("give the input directory D")
    rows = load(Path(a.root), manifest())
    if a.posthoc:
        posthoc(rows)
        return
    analyse(rows, a.rotations, cases=a.cases, procs=a.procs)


if __name__ == "__main__":
    main()
