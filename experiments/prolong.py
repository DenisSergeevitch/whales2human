"""Does the tag wearer prolong a coda that another whale starts calling into?

Implements experiments/prolong-plan.md. Standard library only:

    python3 -I experiments/prolong.py "$D" [--rotations 199] [--jobs 4] [--steps FILE]
    python3 -I experiments/prolong.py --test

D holds S01/DominicaCodas.csv and S19A/dswp-2014-2016-retagged-maor-2025.csv,
checked against experiments/prolong.sha256.

Times are exact integers in units of 1e-22 s (stored decimals have at most 16
places; rotation offsets are j/1e6 of a cluster length), so every window edge is
compared exactly. A step is one click k of a wearer coda; the outcome is whether
click k was the last one (stop). Every feature at step k uses only clicks at or
before the time of click k.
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
ROTATIONS = 199
MS = U // 1000
TOL = 2 * MS                       # duplicate rule and echo screen: 2 ms
SHARE = 1 * MS                     # shared-click screen: 1 ms
ABSORB = 5 * MS                    # absorption diagnostic: 5 ms
JOIN = 30 * U                      # cluster gap
HIST = 60 * U                      # flagged-history window and activity window
OWN = 120 * U                      # own recent length window
PRE = 2 * U                        # wearer started into others' calling
RECENT = 1 * U                     # sensitivity cue window
KMAX = 40
LAM = 1.0
REASONS = ("duplicate flag (target)", "missing gaps", "wearer self-overlap",
           "duplicate flag (history)", "ambiguous at onset", "retained")
STEP_REASONS = ("flag after onset", "ambiguous overlap", "retained step")
BASE_NAMES = ["k2", "k3", "k4", "k5", "k6", "k7", "k8", "k9+", "kl", "lg", "lr",
              "eq", "gt", "mm", "a", "act"]
FULL_NAMES = BASE_NAMES + ["z"]
NB = len(BASE_NAMES)


def ticks(s):
    f = Fraction(s.strip()) * U
    if f.denominator != 1:
        raise ValueError(f"time {s!r} not representable")
    return int(f)


# ---------------------------------------------------------------- inputs

def manifest():
    out = {}
    for line in Path(__file__).with_name("prolong.sha256").read_text().splitlines():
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


def make_row(line, tag, n, gap_ticks, start, focal, date=None, rec="R", whale="2"):
    gaps = list(gap_ticks[:min(n - 1, KMAX)])
    clicks = [start]
    for g in gaps:
        if g <= 0:
            break
        clicks.append(clicks[-1] + g)
    complete = n <= KMAX and len(clicks) == n
    return dict(line=line, tag=tag, n=n, start=start, clicks=clicks,
                last=clicks[-1], complete=complete,
                end=clicks[-1] if complete else None, focal=focal, date=date,
                voice=(tag, rec, whale))


def load(root, hashes):
    dates = {}
    with checked(root, S01, hashes).open(encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            dates[r["codaNUM2018"]] = iso(r["Date"])
    rows = []
    with checked(root, S19A, hashes).open(encoding="utf-8-sig", newline="") as f:
        for line, r in enumerate(csv.DictReader(f), 2):
            focal = {"1.0": 1, "0.0": 0}.get(r["Focal"].strip())
            n = int(r["nClicks"])
            gaps = [ticks(r[f"ICI{j}"]) for j in range(1, KMAX + 1)]
            rows.append(make_row(line, r["Tag"], n, gaps, ticks(r["TsTo"]), focal,
                                 dates.get(r["codaNUM2018"]),
                                 r["REC"].strip(), r["Whale"].strip()))
    return rows


def tag_dates(rows):
    out = {}
    for t in sorted({r["tag"] for r in rows}):
        c = Counter(r["date"] for r in rows if r["tag"] == t and r["date"])
        out[t] = c.most_common(1)[0][0] if c else None
    return out


# ---------------------------------------------------------------- flags

def row_gaps(r):
    c = r["clicks"]
    return [b - a for a, b in zip(c, c[1:])]


def same_gaps(a, b):
    if a["n"] != b["n"]:
        return False
    k = min(a["n"] - 1, KMAX)
    ga, gb = row_gaps(a), row_gaps(b)
    if len(ga) < k or len(gb) < k:
        return False
    return all(abs(x - y) <= TOL for x, y in zip(ga[:k], gb[:k]))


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


# ---------------------------------------------------------------- cases and steps

def near(xs, ys, tol):
    """Any x in xs within tol of any y in ys (both sorted)."""
    for x in xs:
        i = bisect.bisect_left(ys, x - tol)
        if i < len(ys) and ys[i] <= x + tol:
            return True
    return False


def echo_like(X, W, t):
    xc = [c for c in X["clicks"] if c <= t]
    if len(xc) < 2:
        return False
    wc = [c for c in W["clicks"] if c <= t]
    xg = [b - a for a, b in zip(xc, xc[1:])]
    wg = [b - a for a, b in zip(wc, wc[1:])]
    m = min(len(xg), len(wg))
    if m == 0:
        return False
    return all(abs(xg[j] - wg[j]) <= TOL for j in range(m))


def build(rows, tdate, flagged):
    """Return (steps, case reasons, step reasons, context per tag).

    Each step: dict(tag, date, line, k, y, t, c1, base features (without a, act),
    entering rows). Features a, act, z are added by `features`."""
    by_tag = defaultdict(list)
    for r in rows:
        by_tag[r["tag"]].append(r)
    steps, why, swhy, ctx = [], Counter(), Counter(), {}
    for tag in sorted(by_tag):
        group = sorted(by_tag[tag], key=lambda r: (r["start"], r["line"]))
        wear = [r for r in group if r["focal"] == 1]
        others = [r for r in group if r["focal"] == 0]
        ctx[tag] = dict(group=group, others=others)
        if not wear:
            continue
        flag_rows = [r for r in group if r["line"] in flagged]
        allclicks = sorted(c for X in others for c in X["clicks"])
        for wi, W in enumerate(wear):
            c1 = W["start"]
            prev = wear[wi - 1] if wi > 0 else None
            if W["line"] in flagged:
                why["duplicate flag (target)"] += 1
                continue
            if W["n"] <= KMAX and not W["complete"]:
                why["missing gaps"] += 1
                continue
            if prev is not None and (prev["end"] if prev["complete"] else prev["last"]) > c1:
                why["wearer self-overlap"] += 1
                continue
            if any(f["start"] <= c1 and f["last"] >= c1 - HIST for f in flag_rows):
                why["duplicate flag (history)"] += 1
                continue
            if near([c1], allclicks, SHARE):
                why["ambiguous at onset"] += 1
                continue
            why["retained"] += 1
            # own recent length: most recent earlier wearer row (start strictly before c1)
            m = None
            earlier = [r for r in wear[:wi] if r["start"] < c1]
            if earlier:
                p = earlier[-1]
                if p["start"] >= c1 - OWN and p["line"] not in flagged:
                    m = p["n"]
            K = W["n"] if W["complete"] else KMAX
            wc = W["clicks"]
            enter = [X for X in others if X["line"] not in flagged and X["start"] > c1
                     and X["start"] <= wc[K - 1]]
            dead = None
            for k in range(2, K + 1):
                t = wc[k - 1]
                if dead is None:
                    if any(c1 < f["start"] <= t for f in flag_rows):
                        dead = "flag after onset"
                    else:
                        wk = wc[:k]
                        for X in enter:
                            if X["start"] > t:
                                continue
                            xk = [c for c in X["clicks"] if c <= t]
                            if near(xk, wk, SHARE) or echo_like(X, W, t):
                                dead = "ambiguous overlap"
                                break
                if dead is not None:
                    swhy[dead] += 1
                    continue
                swhy["retained step"] += 1
                g1 = wc[1] - wc[0]
                gk = wc[k - 1] - wc[k - 2]
                kind = [1.0 if (k == j) else 0.0 for j in range(2, 9)]
                kind.append(1.0 if k >= 9 else 0.0)
                eq = 1.0 if m is not None and k == m else 0.0
                gt = 1.0 if m is not None and k > m else 0.0
                mm = 1.0 if m is None else 0.0
                y = 1 if (W["complete"] and k == W["n"]) else 0
                steps.append(dict(tag=tag, date=tdate[tag], line=W["line"], k=k, y=y,
                                  t=t, c1=c1, W=W,
                                  core=kind + [float(max(0, k - 9)),
                                               math.log(gk / U), math.log(gk / g1),
                                               eq, gt, mm]))
    return steps, why, swhy, ctx


def count_in(sorted_list, lo, hi):
    """Number of x with lo < x <= hi."""
    return bisect.bisect_right(sorted_list, hi) - bisect.bisect_right(sorted_list, lo)


def other_index(ctx, flagged, shift=None):
    """Per tag: sorted onsets, sorted clicks and onset->row list of unflagged others."""
    out = {}
    for tag, c in ctx.items():
        on, cl, rows = [], [], []
        for r in c["others"]:
            if r["line"] in flagged:
                continue
            u = 0 if shift is None else shift[tag].get(r["line"], 0)
            on.append(r["start"] + u)
            cl.extend(x + u for x in r["clicks"])
            rows.append((r["start"] + u, [x + u for x in r["clicks"]]))
        rows.sort(key=lambda p: p[0])
        out[tag] = (sorted(on), sorted(cl), rows)
    return out


def features(steps, O, cue="main"):
    """X (full feature vectors) and y. cue: main | two | recent."""
    X, Y = [], []
    for s in steps:
        on, cl, rows = O[s["tag"]]
        c1, t = s["c1"], s["t"]
        a = 1.0 if count_in(cl, c1 - PRE, c1) > 0 else 0.0
        act = math.log1p(count_in(on, c1 - HIST, c1))
        if cue == "main":
            z = 1.0 if count_in(on, c1, t) > 0 else 0.0
        elif cue == "recent":
            z = 1.0 if count_in(on, max(c1, t - RECENT), t) > 0 else 0.0
        elif cue == "two":
            z = 0.0
            i = bisect.bisect_right([p[0] for p in rows], c1)
            for st, clicks in rows[i:]:
                if st > t:
                    break
                if sum(1 for x in clicks if x <= t) >= 2:
                    z = 1.0
                    break
        else:
            raise ValueError(cue)
        X.append(s["core"] + [a, act, z])
        Y.append(s["y"])
    return X, Y


# ---------------------------------------------------------------- logistic fit

def sigmoid_loss(eta, y):
    """Log-loss of one observation with linear predictor eta."""
    if eta > 0:
        l1 = math.log1p(math.exp(-eta))
        return l1 if y == 1 else eta + l1
    l0 = math.log1p(math.exp(eta))
    return l0 - eta if y == 1 else l0


def objective(X, Y, beta, lam=LAM):
    return (sum(sigmoid_loss(sum(b * v for b, v in zip(beta, x)), y) for x, y in zip(X, Y))
            + 0.5 * lam * sum(b * b for b in beta))


def solve(A, b):
    n = len(b)
    M = [row[:] + [b[i]] for i, row in enumerate(A)]
    for c in range(n):
        piv = max(range(c, n), key=lambda r: abs(M[r][c]))
        M[c], M[piv] = M[piv], M[c]
        for r in range(n):
            if r != c:
                f = M[r][c] / M[c][c]
                if f:
                    for k in range(c, n + 1):
                        M[r][k] -= f * M[c][k]
    return [M[i][n] / M[i][i] for i in range(n)]


def fit(X, Y, p, start=None, lam=LAM):
    """Ridge logistic on the first p columns; Newton to max |step| < 1e-10."""
    beta = list(start) if start else [0.0] * p
    for _ in range(200):
        g = [lam * b for b in beta]
        H = [[(lam if r == c else 0.0) for c in range(p)] for r in range(p)]
        for x, y in zip(X, Y):
            xs = x[:p]
            eta = sum(b * v for b, v in zip(beta, xs))
            mu = 1.0 / (1.0 + math.exp(-eta)) if eta > -700 else 0.0
            w = mu * (1.0 - mu)
            d = mu - y
            nz = [(i, v) for i, v in enumerate(xs) if v]
            for i, v in nz:
                g[i] += d * v
                if w:
                    wv = w * v
                    Hi = H[i]
                    for j, u in nz:
                        if j >= i:
                            Hi[j] += wv * u
        for i in range(p):
            for j in range(i):
                H[i][j] = H[j][i]
        step = solve(H, [-v for v in g])
        beta = [b + s for b, s in zip(beta, step)]
        if max(abs(s) for s in step) < 1e-10:
            break
    return beta


def losses(X, Y, beta, p):
    return [sigmoid_loss(sum(b * v for b, v in zip(beta, x[:p])), y) for x, y in zip(X, Y)]


def heldout(X, Y, D, dates=None):
    """Leave one date out: per-date (steps, cue steps, mean gain); pooled mean gain."""
    dates = sorted(set(D)) if dates is None else dates
    per, allg = {}, []
    P = NB + 1
    for d in dates:
        tr = [i for i, dd in enumerate(D) if dd != d]
        te = [i for i, dd in enumerate(D) if dd == d]
        if not te:
            continue
        Xtr, Ytr = [X[i] for i in tr], [Y[i] for i in tr]
        bf, bb = fit(Xtr, Ytr, P), fit(Xtr, Ytr, NB)
        Xte, Yte = [X[i] for i in te], [Y[i] for i in te]
        g = [lb - lf for lb, lf in zip(losses(Xte, Yte, bb, NB), losses(Xte, Yte, bf, P))]
        per[d] = (len(te), int(sum(x[-1] for x in Xte)), sum(g) / len(g))
        allg += g
    return (sum(allg) / len(allg) if allg else float("nan")), per


def jackknife(X, Y, D):
    dates = sorted(set(D))
    bs = {}
    for d in dates:
        idx = [i for i, dd in enumerate(D) if dd != d]
        bs[d] = fit([X[i] for i in idx], [Y[i] for i in idx], NB + 1)[-1]
    v = list(bs.values())
    mb = sum(v) / len(v)
    k = len(v)
    se = math.sqrt((k - 1) / k * sum((b - mb) ** 2 for b in v))
    return se, bs


# ---------------------------------------------------------------- rotation

def clusters(group):
    out = []
    for r in sorted(group, key=lambda r: (r["start"], r["line"])):
        if out and r["start"] <= out[-1][1] + JOIN:
            out[-1][1] = max(out[-1][1], r["last"])
            out[-1][2].append(r)
        else:
            out.append([r["start"], r["last"], [r]])
    return out


def rotation_shifts(ctx, R, seed=SEED):
    rng = random.Random(seed)
    cl = {tag: clusters(ctx[tag]["group"]) for tag in sorted(ctx)}
    out = []
    for _ in range(R):
        rot = {}
        for tag in sorted(ctx):
            sh = {}
            for a, b, members in cl[tag]:
                L = b - a
                if L <= 0:
                    continue
                j = rng.randrange(1000000)
                if (j * L) % 1000000:
                    raise ValueError("offset not integral")
                u = j * L // 1000000
                for r in members:
                    if r["focal"] == 0:
                        sh[r["line"]] = u - L if r["start"] + u >= b else u
            rot[tag] = sh
        out.append(rot)
    return out


_G = {}


def _rot_job(rot):
    steps, ctx, flagged, start = _G["args"]
    X, Y = features(steps, other_index(ctx, flagged, rot))
    return fit(X, Y, NB + 1, start=start)[-1]


def run_rotations(steps, ctx, flagged, R, start, jobs):
    shifts = rotation_shifts(ctx, R)
    _G["args"] = (steps, ctx, flagged, start)
    if jobs > 1 and R > 1:
        import multiprocessing as mp
        with mp.get_context("fork").Pool(jobs) as pool:
            return pool.map(_rot_job, shifts)
    return [_rot_job(r) for r in shifts]


# ---------------------------------------------------------------- verdict

def verdict(cue_steps, cue_codas, beta, p_pred, p_rev, gain, per, beta_dom, or_lo):
    if cue_steps < 100 or cue_codas < 50:
        return "evidence gap"
    scored = [g for n, c, g in per.values() if c >= 20]
    half = bool(scored) and sum(1 for g in scored if g > 0) * 2 >= len(scored)
    if (beta < 0 and p_pred is not None and p_pred <= 0.05 and gain > 0 and half
            and beta_dom < 0):
        return "supported"
    if beta >= 0 and or_lo > 0.75:
        return "refuted"
    if beta > 0 and p_rev is not None and p_rev <= 0.05:
        return "refuted (reverse direction: earlier stop)"
    return "inconclusive"


# ---------------------------------------------------------------- analysis

def analyse(rows, R=ROTATIONS, out=print, jobs=1, sens=True, steps_file=None,
            check_dates=True):
    tdate = tag_dates(rows)
    if check_dates:
        for t in ("sw115b", "sw133b", "sw134a"):
            if t in tdate:
                assert tdate[t].startswith("2016"), (t, tdate[t])
    flagged = flag_duplicates(rows, tdate)
    wearer_tags = {r["tag"] for r in rows if r["focal"] == 1}
    no_date = [t for t in wearer_tags if not tdate.get(t)]
    assert not no_date, no_date
    steps, why, swhy, ctx = build(rows, tdate, flagged)
    cand = sum(1 for r in rows if r["focal"] == 1)
    out(f"rows {len(rows)}; wearer rows (candidates) {cand}; "
        f"rows without wearer label {sum(1 for r in rows if r['focal'] is None)}")
    out(f"duplicate flags: {len(flagged)} rows "
        f"({sum(1 for r in rows if r['line'] in flagged and r['focal'] == 1)} wearer)")
    for k in REASONS:
        out(f"  case {k}: {why[k]}")
    assert sum(why.values()) == cand, (sum(why.values()), cand)
    out(f"  reconciled: {sum(why.values())} = {cand} candidates")
    for k in STEP_REASONS:
        out(f"  step {k}: {swhy[k]}")
    out(f"  steps total {sum(swhy.values())}")
    O = other_index(ctx, flagged)
    X, Y = features(steps, O)
    D = [s["date"] for s in steps]
    cue_steps = int(sum(x[-1] for x in X))
    cue_lines = {s["line"] for s, x in zip(steps, X) if x[-1]}
    out(f"retained steps {len(X)}, stops {sum(Y)}, cue steps {cue_steps}, "
        f"codas with a cue step {len(cue_lines)}")

    # descriptives by date and tag
    out("\nunit       retained-codas steps cue-steps cue-codas stop@cue stop@nocue")
    for key, label in (("date", "date"), ("tag", "tag")):
        groups = defaultdict(list)
        for i, s in enumerate(steps):
            groups[s[key]].append(i)
        for gk in sorted(groups):
            idx = groups[gk]
            cs = [i for i in idx if X[i][-1]]
            ns = [i for i in idx if not X[i][-1]]
            fr = lambda ii: f"{sum(Y[i] for i in ii)}/{len(ii)}"
            out(f"{label} {gk:11s} {len({steps[i]['line'] for i in idx}):5d} {len(idx):6d} "
                f"{len(cs):6d} {len({steps[i]['line'] for i in cs}):6d} {fr(cs):>9s} {fr(ns):>10s}")

    P = NB + 1
    bf = fit(X, Y, P)
    bb = fit(X, Y, NB)
    beta = bf[-1]
    out("\nfull-fit coefficients: " + ", ".join(f"{n} {b:+.6f}" for n, b in zip(FULL_NAMES, bf)))
    out(f"beta_z {beta:+.8f}  OR {math.exp(beta):.4f}")
    gain, per = heldout(X, Y, D)
    out(f"held-out gain {gain:+.8f} nats/step")
    for d, (n, c, g) in sorted(per.items()):
        out(f"  {d}: steps {n}, cue steps {c}, gain {g:+.8f}{'  (scored)' if c >= 20 else ''}")
    se, bj = jackknife(X, Y, D)
    lo, hi = math.exp(beta - 1.96 * se), math.exp(beta + 1.96 * se)
    out(f"jackknife SE {se:.6f}; OR 95% {lo:.4f}-{hi:.4f}")
    cue_by_date = Counter(D[i] for i in range(len(X)) if X[i][-1])
    if not cue_by_date:  # no qualifying entry cues: the premise fails before any dominant-unit check
        v = verdict(cue_steps, len(cue_lines), beta, None, None, gain, per, beta, 1.0)
        out(f"VERDICT: {v}")
        return dict(beta=beta, gain=gain, verdict=v, why=why, swhy={}, X=X, Y=Y)
    dom = max(sorted(cue_by_date), key=lambda d: cue_by_date[d])
    keep = [i for i, d in enumerate(D) if d != dom]
    bdom = fit([X[i] for i in keep], [Y[i] for i in keep], P)[-1]
    gdom, _ = heldout([X[i] for i in keep], [Y[i] for i in keep], [D[i] for i in keep])
    cue_by_tag = Counter(steps[i]["tag"] for i in range(len(X)) if X[i][-1])
    domtag = max(sorted(cue_by_tag), key=lambda t: cue_by_tag[t])
    out(f"dominant date {dom} ({cue_by_date[dom]} of {cue_steps} cue steps); "
        f"dominant tag {domtag} ({cue_by_tag[domtag]} cue steps)")
    out(f"without {dom} in training: beta_z {bdom:+.8f}, held-out gain on the rest {gdom:+.8f}")

    if R > 0:
        rb = run_rotations(steps, ctx, flagged, R, bf, jobs)
        p_pred = (1 + sum(1 for b in rb if b <= beta)) / (1 + R)
        p_rev = (1 + sum(1 for b in rb if b >= beta)) / (1 + R)
        out(f"rotations {R}: mean beta_rot {sum(rb) / R:+.6f}; p_pred {p_pred:.4f}; "
            f"p_rev {p_rev:.4f}")
    else:
        p_pred = p_rev = None
        out("rotations 0: p unknown")
    v = verdict(cue_steps, len(cue_lines), beta, p_pred, p_rev, gain, per, bdom, lo)
    out(f"VERDICT: {v}")

    if sens:
        out("\nsensitivity (not used for the verdict)")
        idx = [i for i, s in enumerate(steps) if s["tag"] != "sw061b"]
        Xs, Ys, Ds = [X[i] for i in idx], [Y[i] for i in idx], [D[i] for i in idx]
        b = fit(Xs, Ys, P)[-1]
        g, _ = heldout(Xs, Ys, Ds)
        out(f"  without sw061b: cue steps {int(sum(x[-1] for x in Xs))}, beta_z {b:+.6f}, "
            f"OR {math.exp(b):.4f}, gain {g:+.8f}")
        for cue in ("two", "recent"):
            Xc, Yc = features(steps, O, cue)
            b = fit(Xc, Yc, P)[-1]
            g, _ = heldout(Xc, Yc, D)
            out(f"  cue {cue}: cue steps {int(sum(x[-1] for x in Xc))}, beta_z {b:+.6f}, "
                f"OR {math.exp(b):.4f}, gain {g:+.8f}")
        # An entering row is one that is a cue at some retained step: first click in
        # (c1, t_K], t_K = time of the coda's last retained step. (Corrected after the
        # independent check: the first version used the coda's last click, which also
        # counted rows entering only during abstained steps; 63 vs 48 codas dropped.)
        last_t = {}
        for s in steps:
            last_t[s["line"]] = max(last_t.get(s["line"], s["t"]), s["t"])
        bad = set()
        for s in steps:
            W = s["W"]
            if s["line"] in bad or s["t"] != last_t[s["line"]]:
                continue
            on, cl, rws = O[s["tag"]]
            wc = sorted(W["clicks"])
            for st, clicks in rws:
                if s["c1"] < st <= s["t"] and near(clicks, wc, ABSORB):
                    bad.add(s["line"])
                    break
        idx = [i for i, s in enumerate(steps) if s["line"] not in bad]
        Xs, Ys, Ds = [X[i] for i in idx], [Y[i] for i in idx], [D[i] for i in idx]
        b = fit(Xs, Ys, P)[-1]
        g, _ = heldout(Xs, Ys, Ds)
        out(f"  absorption screen (drops {len(bad)} codas): cue steps "
            f"{int(sum(x[-1] for x in Xs))}, beta_z {b:+.6f}, OR {math.exp(b):.4f}, "
            f"gain {g:+.8f}")

    if steps_file:
        with open(steps_file, "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(["tag", "date", "line", "k", "y"] + FULL_NAMES)
            for s, x, y in zip(steps, X, Y):
                w.writerow([s["tag"], s["date"], s["line"], s["k"], y]
                           + [f"{v:.12g}" for v in x])
    return dict(beta=beta, gain=gain, verdict=v, why=why, swhy=swhy, X=X, Y=Y,
                p_pred=p_pred, steps=steps)


# ---------------------------------------------------------------- self-tests

def srow(line, tag, start_s, gaps_s, focal, n=None, whale="2", date="2015-01-01"):
    start = ticks(repr(start_s)) if not isinstance(start_s, int) else start_s
    g = [ticks(repr(x)) for x in gaps_s]
    n = len(gaps_s) + 1 if n is None else n
    return make_row(line, tag, n, g, start, focal, date, "R", whale)


def synth(mode, seed, ntags=6, ncodas=220):
    """Synthetic tags; mode in {none, prolong, reverse}; returns rows."""
    rng = random.Random(seed)
    rows, line = [], 2
    factor = {"none": 1.0, "prolong": 0.4, "reverse": 2.5}[mode]
    for ti in range(ntags):
        tag = f"t{ti}"
        date = f"2015-0{1 + ti % 3}-0{1 + ti}"
        t = 10.0
        oth = []
        tt = 5.0
        while tt < 10.0 + ncodas * 4.0:
            tt += rng.uniform(0.6, 4.0)
            oth.append((round(tt, 4), [0.15] * rng.randint(3, 6)))
        for st, g in oth:
            rows.append(srow(line, tag, st, g, 0, date=date, whale="3"))
            line += 1
        onsets = [st for st, _ in oth]
        for _ in range(ncodas):
            t += rng.uniform(2.5, 5.0)
            c = round(t, 4)
            clicks = [c]
            k = 1
            while True:
                clicks.append(round(clicks[-1] + 0.2 + rng.uniform(-0.03, 0.03), 4))
                k += 1
                if k < 3:
                    continue
                cue = any(clicks[0] < o <= clicks[-1] for o in onsets)
                pr = 0.35
                if cue:
                    od = pr / (1 - pr) * factor
                    pr = od / (1 + od)
                if rng.random() < pr or k >= 30:
                    break
            gaps = [round(b - a, 4) for a, b in zip(clicks, clicks[1:])]
            rows.append(srow(line, tag, c, gaps, 1, date=date, whale="1"))
            line += 1
            t = clicks[-1]
    return rows


def self_test():
    ok = True

    def check(cond, msg):
        nonlocal ok
        print(("ok   " if cond else "FAIL ") + msg)
        ok = ok and cond

    D0 = "2015-01-01"
    # 1. no look-ahead in z: other onset just after click 3 of the wearer coda
    W = srow(10, "A", 100.0, [0.2, 0.2, 0.2, 0.2], 1)
    Xo = srow(11, "A", 100.45, [0.17, 0.17], 0, whale="3")
    rows = [W, Xo]
    td = {"A": D0}
    steps, why, swhy, ctx = build(rows, td, set())
    X, Y = features(steps, other_index(ctx, set()))
    zk = {s["k"]: x[-1] for s, x in zip(steps, X)}
    check(zk[3] == 0.0 and zk[4] == 1.0, "onset 50 ms after t_3 is not in z at k=3; enters at k=4")
    check([s["y"] for s in steps] == [0, 0, 0, 1], "stop only at the last click")
    # 2. ambiguity screen uses only clicks <= t_k: entering row shares a click at click 5
    Xs = srow(12, "A", 100.5, [0.3 - 1e-4], 0, whale="3")   # 2nd click 100.7999 ~ c5=100.8
    steps, why, swhy, ctx = build([W, Xs], td, set())
    ks = [s["k"] for s in steps]
    check(ks == [2, 3, 4] and swhy["ambiguous overlap"] == 1,
          "shared click after t_k does not abstain earlier steps")
    # 3. echo-like copy abstains
    Xe = srow(13, "A", 100.05, [0.2, 0.2, 0.2], 0, whale="3")
    steps, why, swhy, ctx = build([W, Xe], td, set())
    check(swhy["ambiguous overlap"] >= 1 and all(s["k"] < 4 for s in steps),
          "echo-like entering copy abstains once two of its clicks are heard")
    # 4. own length m uses only an earlier row; a later row never enters
    P1 = srow(20, "B", 50.0, [0.2] * 5, 1)               # n = 6, ended 51.0
    W2 = srow(21, "B", 60.0, [0.2] * 3, 1)
    L2 = srow(22, "B", 70.0, [0.2] * 1, 1)
    steps, *_ = build([P1, W2, L2], {"B": D0}, set())
    s21 = [s for s in steps if s["line"] == 21]
    check(all(s["core"][-1] == 0.0 and s["core"][-2] == 0.0 for s in s21),
          "m from the earlier coda (k < 6: eq = gt = mm = 0)")
    s20 = [s for s in steps if s["line"] == 20]
    check(all(s["core"][-1] == 1.0 for s in s20), "first coda has m missing")
    # 5. selection path: each case reason
    T = "C"
    base = [srow(30, T, 10.0, [0.2] * 3, 1)]
    flagged_target = srow(31, T, 20.0, [0.2] * 3, 1)
    gapless = srow(32, T, 200.0, [0.2, 0.0, 0.2], 1, n=4)
    selfov = srow(33, T, 200.1, [0.2] * 3, 1)
    fl_hist = srow(34, T, 400.0, [0.2] * 2, 0, whale="3")
    after_hist = srow(35, T, 430.0, [0.2] * 3, 1)
    amb = srow(36, T, 600.0, [0.2] * 3, 0, whale="3")
    amb_w = srow(37, T, 600.0005, [0.2] * 3, 1)
    rows = base + [flagged_target, gapless, selfov, fl_hist, after_hist, amb, amb_w]
    steps, why, swhy, ctx = build(rows, {T: D0}, {31, 34})
    check(why["duplicate flag (target)"] == 1 and why["missing gaps"] == 1
          and why["wearer self-overlap"] == 1 and why["duplicate flag (history)"] == 1
          and why["ambiguous at onset"] == 1 and why["retained"] == 1,
          f"case reasons {dict(why)}")
    # 6. flagged row starting after onset abstains from that step on
    W3 = srow(40, "E", 100.0, [0.2] * 5, 1)
    F3 = srow(41, "E", 100.5, [0.3, 0.3], 0, whale="3")
    steps, why, swhy, ctx = build([W3, F3], {"E": D0}, {41})
    check([s["k"] for s in steps] == [2, 3] and swhy["flag after onset"] == 3,
          "flagged row after onset abstains later steps; cue never uses it")
    # 7. rows with n > 40 never stop
    Wl = srow(50, "F", 10.0, [0.05] * 40, 1, n=45)
    steps, *_ = build([Wl], {"F": D0}, set())
    check(len(steps) == 39 and all(s["y"] == 0 for s in steps), "n > 40: 39 steps, no stop")
    # 8. duplicate flags need equal count and every gap within 2 ms, both sides
    a = srow(60, "G", 10.0, [0.2, 0.3], 1)
    b = srow(61, "H", 15.0, [0.2015, 0.2985], 0)
    c = srow(62, "H", 25.0, [0.2025, 0.3], 0)
    fl = flag_duplicates([a, b, c], {"G": D0, "H": D0})
    check(fl == {60, 61}, f"duplicate flags {sorted(fl)}")
    # 9. Newton vs coordinate search on the same objective
    rng = random.Random(1)
    Xt = [[1.0, rng.gauss(0, 1), float(rng.random() < 0.3)] for _ in range(300)]
    Yt = [int(rng.random() < 1 / (1 + math.exp(-(0.3 - 0.8 * x[1] + 0.5 * x[2])))) for x in Xt]
    bn = fit(Xt, Yt, 3)
    bc = [0.0, 0.0, 0.0]
    h = 0.5
    while h > 1e-9:
        moved = False
        for i in range(3):
            for s in (h, -h):
                t = bc[:]
                t[i] += s
                if objective(Xt, Yt, t) < objective(Xt, Yt, bc):
                    bc, moved = t, True
        if not moved:
            h /= 2
    check(max(abs(x - y) for x, y in zip(bn, bc)) < 1e-6, f"Newton {bn} vs search {bc}")
    # 10. planted effects
    res = {}
    for mode in ("prolong", "reverse", "none"):
        rows = synth(mode, 7)
        r = analyse(rows, R=0, out=lambda *_: None, sens=False, check_dates=False)
        res[mode] = r
    check(res["prolong"]["beta"] < -0.3, f"planted prolongation beta {res['prolong']['beta']:.3f} < 0")
    check(res["reverse"]["beta"] > 0.3, f"planted reverse beta {res['reverse']['beta']:.3f} > 0")
    check(res["reverse"]["verdict"] != "supported", "reverse never supported")
    check(res["prolong"]["p_pred"] is None and res["prolong"]["verdict"] != "supported",
          "zero rotations: p unknown, not supported")
    r0 = analyse([r for r in synth("none", 10) if r["focal"] != 0], R=0, out=lambda *_: None,
                 sens=False, check_dates=False)
    check(r0["verdict"] == "evidence gap", f"no entry cues: {r0['verdict']} (evidence gap, no crash)")
    rr = analyse(synth("reverse", 8), R=19, out=lambda *_: None, sens=False, check_dates=False)
    check(rr["verdict"] != "supported", f"reverse with rotations: {rr['verdict']}")
    rp = analyse(synth("prolong", 9), R=19, out=lambda *_: None, sens=False, check_dates=False)
    check(rp["p_pred"] is not None and rp["p_pred"] <= 0.05, f"planted prolongation p {rp['p_pred']}")
    check(verdict(500, 100, -0.5, None, None, 0.01, {"d": (10, 50, 0.1)}, -0.4, 0.5)
          != "supported", "verdict with p unknown is not supported")
    print("SELF-TEST", "PASSED" if ok else "FAILED")
    return ok


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("root", nargs="?")
    ap.add_argument("--rotations", type=int, default=ROTATIONS)
    ap.add_argument("--jobs", type=int, default=1)
    ap.add_argument("--steps")
    ap.add_argument("--test", action="store_true")
    a = ap.parse_args()
    if a.test:
        sys.exit(0 if self_test() else 1)
    if not a.root:
        ap.error("root required")
    rows = load(Path(a.root), manifest())
    analyse(rows, R=a.rotations, jobs=a.jobs, steps_file=a.steps)


if __name__ == "__main__":
    main()
