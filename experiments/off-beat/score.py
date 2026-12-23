"""Does a listener follow the sound, or the beat? Implements plan.md.

    python3 -I experiments/off-beat/score.py "$D" [--rotations 499] [--procs 2]

D holds S19A/dswp-2014-2016-retagged-maor-2025.csv and S01/DominicaCodas.csv, checked
against experiments/wearer-join.sha256. Needs numpy. Loading, duplicate flags and activity
clusters come from the parent scorer, experiments/wearer_join.py (T-737).
"""
import argparse
import importlib.util
import math
import multiprocessing as mp
from bisect import bisect_right
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
_s = importlib.util.spec_from_file_location("wearer_join", HERE.parent / "wearer_join.py")
wj = importlib.util.module_from_spec(_s)
_s.loader.exec_module(wj)

SEED = 20261222
PMIN, PMAX, REACH = 1.5, 8.0, 12.0      # period limits and longest wait since s1, seconds
ON, OFF, NEW = 0, 1, 2
MASK = 0.3                              # share of A's onsets B's own coda might hide
CUES = ["heard on", "heard off", "heard none", "unheard on", "unheard off", "unheard none"]
BASE = ["other end 2 s", "other ends 60 s", "other onsets 60 s", "own ends 60 s"]
BEATS = ["due", "no own period", "beat"]
NAMES = CUES + BASE + BEATS
HO, HF, HN, UO, UF, UN = range(6)
FORECAST_BASE = list(range(6, 13))
FORECAST_FULL = [0, 1, 2] + FORECAST_BASE


def sec(x):
    return x / wj.U


# ------------------------------------------------------------------ labels and beats

def beat_labels(starts, tol, side=0):
    """For one role's sorted starts: label of each start, and the beats each one projects.
    side -1 or 1 keeps only early or late starts as off-beat (challenge 8)."""
    lab, beats = [], []
    for i, s in enumerate(starts):
        k = NEW
        if i >= 2:
            s1, p = starts[i - 1], starts[i - 1] - starts[i - 2]
            if PMIN <= p <= PMAX and s - s1 <= REACH:
                miss = min((s - s1 - p, s - s1 - 2 * p), key=abs)
                k = ON if abs(miss) <= tol + 1e-9 else OFF
                if k == OFF and side and miss * side < 0:
                    k = NEW
        lab.append(k)
        own = []
        if i >= 1:
            p = s - starts[i - 1]
            if PMIN <= p <= PMAX:
                own = [s + m * p for m in (1, 2) if m * p <= REACH]
        beats.append(own)
    return lab, beats


# ------------------------------------------------------------------ cohort

def load(root):
    rows = wj.load(Path(root), wj.manifest())
    tdate = wj.tag_dates(rows)
    return rows, tdate, wj.flag_duplicates(rows, tdate)


def add_roles(root, rows):
    """Attach the local role number (Whale) by file line."""
    import csv
    role = {}
    with (Path(root) / wj.S19A).open(encoding="utf-8-sig", newline="") as f:
        for line, r in enumerate(csv.DictReader(f), 2):
            role[line] = (r["Whale"].strip(), r["IDN"].strip())
    for r in rows:
        r["role"], r["idn"] = role[r["line"]]


def intervals(rows, tdate, flagged, recipient):
    """Silence intervals of recipient(row) -> stratum key or None. Same rules as T-737."""
    by_tag = defaultdict(list)
    for r in rows:
        by_tag[r["tag"]].append(r)
    out, ctx = [], {}
    for tag in sorted(by_tag):
        group = by_tag[tag]
        cls = wj.clusters(group)
        cl = {r["line"]: i for i, c in enumerate(cls) for r in c[2]}
        ctx[tag] = dict(group=group, clusters=cls, cl=cl)
        fl = [(sec(r["start"]), sec(wj.reach(r))) for r in group if r["line"] in flagged]
        who = defaultdict(list)
        for r in sorted(group, key=lambda r: (r["start"], r["line"])):
            k = recipient(r)
            if k is not None:
                who[k].append(r)
        for key in sorted(who):
            own = who[key]
            blocks = [(sec(r["last"]), sec(r["last"] + wj.BLOCK)) for r in group
                      if not r["complete"] and r["focal"] is not None and recipient(r) != key]
            for i, W in enumerate(own):
                if not W["complete"]:
                    continue
                E, end = sec(W["end"]), sec(cls[cl[W["line"]]][1])
                nxt = own[i + 1] if i + 1 < len(own) else None
                if (W["line"] in flagged or any(a <= E and b >= E - 60 for a, b in fl)
                        or (nxt and nxt["start"] <= W["end"])
                        or any(a <= E < b for a, b in blocks)):
                    continue
                limit = min([E + 60.0, end] + [a for a, _ in blocks if a > E]
                            + [a for a, _ in fl if a > E])
                hard = min([math.inf] + [a for a, _ in fl if a > E])
                if limit <= E:
                    continue
                s = sec(nxt["start"]) if nxt else math.inf
                event = bool(nxt and cl[nxt["line"]] == cl[W["line"]] and s <= limit
                             and s < hard)
                S, p = sec(W["start"]), None
                if i and cl[own[i - 1]["line"]] == cl[W["line"]]:
                    q = S - sec(own[i - 1]["start"])
                    p = q if PMIN <= q <= PMAX else None
                out.append(dict(tag=tag, key=(tag, key), date=tdate[tag], E=E, limit=limit,
                                stop=s if event else limit, event=event, line=W["line"],
                                idn=W["idn"], due=S + p if p else None))
    return out, ctx


# ------------------------------------------------------------------ marks of the callers

def marks(ctx, flagged, caller, tol=0.5, keep=None, side=0, steady=False):
    """Per tag: onsets with labels, beats, ends. caller(row) is True for cue rows.
    Every array is aligned with row lines so that a rotation can shift it."""
    out = {}
    for tag, c in ctx.items():
        roles = defaultdict(list)
        for r in sorted(c["group"], key=lambda r: (r["start"], r["line"])):
            if caller(r):
                roles[r["role"]].append(r)
        on, bt, who = [], [], []
        for name, rs in roles.items():
            who += [name] * len(rs)
            lab, beats = beat_labels([sec(r["start"]) for r in rs], tol, side)
            if steady:                 # challenge 7: three alike pulse intervals or no label
                for i in range(len(rs)):
                    v = [r["ipi"] for r in rs[max(0, i - 2):i + 1]]
                    if lab[i] != NEW and (None in v or max(v) - min(v) > wj.IPI_BAND):
                        lab[i] = NEW
            for r, k, b in zip(rs, lab, beats):
                on.append((sec(r["start"]), k, r["line"], keep is None or keep(r)))
                bt += [(x, r["line"]) for x in b]
        out[tag] = dict(
            role=who, t=np.array([x[0] for x in on]), lab=np.array([x[1] for x in on], int),
            line=np.array([x[2] for x in on], int), keep=np.array([x[3] for x in on], bool),
            bt=np.array([x[0] for x in bt]), bline=np.array([x[1] for x in bt], int))
    return out


def others(ctx, recipient_role):
    """Ends and onsets of every voice except the recipient's own role, per stratum."""
    out = {}
    for tag, c in ctx.items():
        for key in {recipient_role(r) for r in c["group"]} - {None}:
            oth = [r for r in c["group"] if r["focal"] is not None and recipient_role(r) != key]
            own = [r for r in c["group"] if recipient_role(r) == key]
            out[(tag, key)] = dict(
                on=np.array([sec(r["start"]) for r in oth]),
                onl=np.array([r["line"] for r in oth], int),
                end=np.array([sec(r["end"]) for r in oth if r["complete"]]),
                endl=np.array([r["line"] for r in oth if r["complete"]], int),
                own=np.sort([sec(r["end"]) for r in own if r["complete"]
                             and r["line"] not in c["flagged"]]))
    return out


# ------------------------------------------------------------------ design

def pairs(ivs):
    """Risk sets: event index, member index, time at which the member is evaluated."""
    strata = defaultdict(list)
    for i, v in enumerate(ivs):
        strata[v["key"]].append(i)
    ev, mem, t, first = [], [], [], []
    for key in sorted(strata):
        idx = strata[key]
        for i in idx:
            if not ivs[i]["event"]:
                continue
            e = ivs[i]["stop"] - ivs[i]["E"]
            R = [i] + [j for j in idx if j != i and ivs[j]["stop"] - ivs[j]["E"] >= e - 1e-9]
            first.append(len(ev))
            ev += [i] * len(R)
            mem += R
            t += [ivs[i]["stop"]] + [ivs[j]["E"] + e for j in R[1:]]
    return np.array(ev), np.array(mem), np.array(t), np.array(first)


def cnt(a, lo, hi):
    """Marks x with lo < x <= hi, for a sorted array."""
    return np.searchsorted(a, hi, "right") - np.searchsorted(a, lo, "right")


def design(ivs, pr, M, O, shift=None, lo=0.0, tol=0.5):
    """Covariates for every (event, member) pair. shift maps row line to a time offset."""
    ev, mem, t, first = pr
    X = np.zeros((len(t), 13))
    key = np.array([hash(ivs[j]["key"]) for j in mem])
    due = np.array([ivs[j]["due"] if ivs[j]["due"] is not None else np.nan for j in mem])
    mv = (lambda a, l: np.sort(a)) if shift is None else (lambda a, l: np.sort(a + shift[l]))
    for k in {v["key"] for v in ivs}:
        q = key == hash(k)
        if not q.any():
            continue
        m, o, u = M[k[0]], O[k], t[q]
        for lab in (ON, OFF, NEW):
            w = (m["lab"] == lab) & m["keep"]
            a = mv(m["t"][w], m["line"][w])
            X[q, lab] = cnt(a, u - 1, u - lo) > 0
            X[q, 3 + lab] = cnt(a, u + lo, u + 1) > 0
        end, on = mv(o["end"], o["endl"]), mv(o["on"], o["onl"])
        X[q, 6] = cnt(end, u - 2, u) > 0
        X[q, 7] = np.log1p(cnt(end, u - 60, u - 2))
        X[q, 8] = np.log1p(cnt(on, u - 60, u - 1))
        X[q, 9] = np.log1p(cnt(o["own"], u - 60, u))
        b = mv(m["bt"], m["bline"])
        X[q, 12] = cnt(b, u - tol - 1e-9, u + tol) > 0
    X[:, 10] = np.abs(t - due) <= 0.5
    X[:, 11] = np.isnan(due)
    return X


# ------------------------------------------------------------------ Cox model

class Cox:
    """Stratified partial likelihood with ridge 1, stored by event."""

    def __init__(self, X, first, dates):
        self.X, self.first, self.dates = X, first, np.array(dates)
        self.size = np.diff(np.append(first, len(X)))

    def terms(self, cols, beta):
        X = self.X[:, cols]
        eta = X @ beta
        top = np.repeat(np.maximum.reduceat(eta, self.first), self.size)
        w = np.exp(eta - top)
        S = np.add.reduceat(w, self.first)
        w /= np.repeat(S, self.size)
        mean = np.add.reduceat(w[:, None] * X, self.first)
        logp = (eta - top)[self.first] - np.log(S)
        return X, w, mean, X[self.first] - mean, logp

    def fit(self, cols, use=None, start=None):
        beta = np.zeros(len(cols)) if start is None else start.copy()
        use = np.ones(len(self.first), bool) if use is None else use
        long = np.repeat(use, self.size)
        for _ in range(60):
            X, w, mean, g, _ = self.terms(cols, beta)
            H = (X[long] * w[long, None]).T @ X[long] - mean[use].T @ mean[use]
            step = np.linalg.solve(H + np.eye(len(cols)), g[use].sum(0) - beta)
            beta += step
            if np.abs(step).max() < 1e-10:
                break
        return beta

    def jackknife(self, cols, beta, exact=True):
        """Leave-one-date-out coefficients. One Newton step each if not exact."""
        ds = sorted(set(self.dates))
        if exact:
            return ds, np.array([self.fit(cols, self.dates != d, beta) for d in ds])
        X, w, mean, g, _ = self.terms(cols, beta)
        long = np.repeat(self.dates, self.size)
        hs, gs = [], []
        for d in ds:
            a, b = long == d, self.dates == d
            hs.append((X[a] * w[a, None]).T @ X[a] - mean[b].T @ mean[b])
            gs.append(g[b].sum(0))
        H, G = sum(hs) + np.eye(len(cols)), sum(gs) - beta
        return ds, np.array([beta + np.linalg.solve(H - h, G - x) for h, x in zip(hs, gs)])

    def heldout(self, full, base):
        out = {}
        for d in sorted(set(self.dates)):
            te = self.dates == d
            a = self.terms(full, self.fit(full, ~te))[4][te]
            b = self.terms(base, self.fit(base, ~te))[4][te]
            out[d] = (int(te.sum()), float((a - b).sum()))
        return out


def se(v):
    n = len(v)
    return math.sqrt((n - 1) / n * ((v - v.mean()) ** 2).sum())


def contrast(beta, jack, weights):
    """Estimate and jackknife SE of a linear contrast given {column: weight}."""
    c = np.zeros(len(beta))
    for k, w in weights.items():
        c[k] = w
    return float(c @ beta), se(jack @ c)


def hr(est, s):
    return math.exp(est), math.exp(est - 1.96 * s), math.exp(est + 1.96 * s)


QUANTITIES = {
    "heard off": {HF: 1}, "unheard off": {UF: 1}, "R = heard off / unheard off": {HF: 1, UF: -1},
    "heard on": {HO: 1}, "unheard on": {UO: 1}, "heard on / heard off": {HO: 1, HF: -1},
    "heard none": {HN: 1}, "unheard none": {UN: 1}, "beat": {12: 1}, "due": {10: 1}}


def reading(q, p_rot, without_big, expected):
    """The frozen reading. q maps quantity to (HR, low, high)."""
    if expected < 15:
        return "evidence gap"
    moves = q["heard off"][1] > 1 and p_rot <= 0.05 and without_big > 1
    if moves and q["R = heard off / unheard off"][1] > 1 / (1 - MASK):
        return "follows the sound"
    if moves and q["R = heard off / unheard off"][1] > 1:
        return "follows the sound, masking open"
    if q["heard off"][2] < 1.5 and q["beat"][1] > 1:
        return "beat only"
    if moves and q["R = heard off / unheard off"][0] > 0 \
            and q["R = heard off / unheard off"][1] <= 1 <= q["R = heard off / unheard off"][2]:
        return "moves with A, direction open"
    return "inconclusive"


# ------------------------------------------------------------------ rotation

def rotation(ctx, rng, moves):
    """Shift every row with moves(row) by one random offset per activity cluster."""
    n = max(r["line"] for c in ctx.values() for r in c["group"]) + 1
    shift = np.zeros(n)
    for tag in sorted(ctx):
        for a, b, members in ctx[tag]["clusters"]:
            a, b = sec(a), sec(b)
            if b <= a:
                continue
            u = rng.random() * (b - a)
            for r in members:
                if moves(r):
                    shift[r["line"]] = u - (b - a if sec(r["start"]) + u >= b else 0)
    return shift


_G = {}


def _rot(seed):
    g = _G
    X = design(g["ivs"], g["pr"], g["M"], g["O"],
               rotation(g["ctx"], np.random.default_rng([SEED, seed]), g["moves"]))
    return Cox(X, g["pr"][3], g["dates"]).fit(list(range(13)))


# ------------------------------------------------------------------ arms

def wearer(r):
    return 1 if r["focal"] == 1 else None


def other_role(r):
    return r["role"] if r["focal"] == 0 else None


def prepare(rows, tdate, flagged, recipient, caller, tol=0.5, keep=None, keep_iv=None, **how):
    ivs, ctx = intervals(rows, tdate, flagged, recipient)
    if keep_iv:
        ivs = [v for v in ivs if keep_iv(v)]
    for c in ctx.values():
        c["flagged"] = flagged
    return ivs, ctx, marks(ctx, flagged, caller, tol, keep, **how), others(ctx, recipient)


def expected(X, first):
    size = np.diff(np.append(first, len(X)))
    return X[first].sum(0), (np.add.reduceat(X, first) / size[:, None]).sum(0)


def arm(rows, tdate, flagged, recipient, caller, tol=0.5, lo=0.0, keep=None, keep_iv=None, **how):
    ivs, ctx, M, O = prepare(rows, tdate, flagged, recipient, caller, tol, keep, keep_iv, **how)
    pr = pairs(ivs)
    X = design(ivs, pr, M, O, lo=lo, tol=tol)
    dates = [ivs[pr[0][f]]["date"] for f in pr[3]]
    cox = Cox(X, pr[3], dates)
    cols = list(range(13))
    beta = cox.fit(cols)
    ds, jack = cox.jackknife(cols, beta)
    q = {n: hr(*contrast(beta, jack, w)) for n, w in QUANTITIES.items()}
    return dict(ivs=ivs, ctx=ctx, M=M, O=O, pr=pr, X=X, dates=dates, cox=cox, beta=beta,
                ds=ds, jack=jack, q=q)


def line(name, a, extra=""):
    o, e = expected(a["X"], a["pr"][3])
    f = lambda k: "{:.2f} ({:.2f}-{:.2f})".format(*a["q"][k])
    print(f"{name:34s} starts {len(a['dates']):5d} | heard off {o[HF]:3.0f}/{e[HF]:6.2f} HR "
          f"{f('heard off')} | unheard off {o[UF]:3.0f}/{e[UF]:6.2f} HR {f('unheard off')} | R "
          f"{f('R = heard off / unheard off')} | on/off {f('heard on / heard off')}{extra}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("root")
    ap.add_argument("--rotations", type=int, default=499)
    ap.add_argument("--procs", type=int, default=2)
    ap.add_argument("--gate-only", action="store_true")
    args = ap.parse_args()
    rows, tdate, flagged = load(args.root)
    add_roles(args.root, rows)
    is_other = lambda r: r["focal"] == 0
    ivs, ctx, M, O = prepare(rows, tdate, flagged, wearer, is_other)
    pr = pairs(ivs)
    X = design(ivs, pr, M, O)
    # Gate: the parent's five covariates, onset label ignored.
    Z = np.column_stack([X[:, :3].max(1), X[:, 6:10]])
    g = Cox(Z, pr[3], [ivs[pr[0][f]]["date"] for f in pr[3]])
    b = g.fit(list(range(5)))
    o, e = expected(Z, pr[3])
    print(f"gate: intervals {len(ivs)}, starts {len(pr[3])}, heard {o[0]:.0f}, expected "
          f"{e[0]:.2f}, HR {math.exp(b[0]):.4f}")
    if not (len(ivs) == 1002 and len(pr[3]) == 959 and o[0] == 262 and abs(e[0] - 135.90) < 0.01
            and abs(math.exp(b[0]) - 2.538) < 0.001):
        raise SystemExit("gate failed")
    if args.gate_only:
        return
    lab = Counter(int(k) for m in M.values() for k in m["lab"])
    print(f"caller onsets: on-beat {lab[ON]}, off-beat {lab[OFF]}, no beat {lab[NEW]}")

    a = arm(rows, tdate, flagged, wearer, is_other)
    o, e = expected(a["X"], a["pr"][3])
    print("\ncue             starts  expected  O/E")
    for k, n in enumerate(CUES):
        print(f"{n:14s} {o[k]:6.0f} {e[k]:9.2f} {o[k] / e[k]:5.2f}")
    print("\nmodel coefficients: " + ", ".join(f"{n} {v:+.4f}" for n, v in zip(NAMES, a["beta"])))
    for n, v in a["q"].items():
        print(f"{n:30s} {v[0]:.3f} ({v[1]:.3f}-{v[2]:.3f})")
    big = Counter(v["tag"] for v in a["ivs"] if v["event"]).most_common(1)[0][0]
    nb = arm(rows, tdate, flagged, wearer, is_other, keep_iv=lambda v: v["tag"] != big)

    _G.update(ivs=a["ivs"], pr=a["pr"], M=a["M"], O=a["O"], ctx=a["ctx"], dates=a["dates"],
              moves=is_other)
    with mp.get_context("fork").Pool(args.procs) as pool:
        R = np.array(pool.map(_rot, range(args.rotations), chunksize=8))
    p = lambda v, null: (1 + int((null >= v).sum())) / (len(null) + 1)
    p_off = p(a["beta"][HF], R[:, HF])
    p_R = p(a["beta"][HF] - a["beta"][UF], R[:, HF] - R[:, UF])
    print(f"\nrotations {len(R)}: p heard off {p_off:.3f} (null HR "
          f"{math.exp(R[:, HF].mean()):.2f}), p R {p_R:.3f} "
          f"(null R {math.exp((R[:, HF] - R[:, UF]).mean()):.2f}), p beat "
          f"{p(a['beta'][12], R[:, 12]):.3f}")
    print("\nREADING: " + reading(a["q"], p_off, nb["q"]["heard off"][0], e[HF]))

    h = a["cox"].heldout(FORECAST_FULL, FORECAST_BASE)
    h2 = a["cox"].heldout([HF] + FORECAST_BASE, FORECAST_BASE)
    n = sum(v[0] for v in h.values())
    print(f"\nheld-out gain per start, all heard cues {sum(v[1] for v in h.values()) / n:+.5f}, "
          f"off-beat cue alone {sum(v[1] for v in h2.values()) / n:+.5f}")
    print("date        starts  off O     E  gain all  gain off  HR off without date  R without date")
    dd = np.array(a["dates"])
    X, first = a["X"], a["pr"][3]
    size = np.diff(np.append(first, len(X)))
    Ei = np.add.reduceat(X, first) / size[:, None]
    for i, d in enumerate(a["ds"]):
        w = dd == d
        print(f"{d} {w.sum():6d} {X[first][w, HF].sum():6.0f} {Ei[w, HF].sum():6.2f} "
              f"{h[d][1] / h[d][0]:+9.5f} {h2[d][1] / h2[d][0]:+9.5f} "
              f"{math.exp(a['jack'][i, HF]):12.2f} "
              f"{math.exp(a['jack'][i, HF] - a['jack'][i, UF]):18.2f}")

    print("\nAttempts to break it")
    line("as frozen", a)
    for tol in (0.3, 0.75, 1.0):
        line(f"tolerance {tol} s", arm(rows, tdate, flagged, wearer, is_other, tol=tol))
    line("windows 0.2-1 s", arm(rows, tdate, flagged, wearer, is_other, lo=0.2))
    ref = {t: wj.wearer_ipi_ref(c["group"], flagged) for t, c in ctx.items()}
    unlike = lambda r: r["ipi"] is None or ref[r["tag"]] is None \
        or abs(r["ipi"] - ref[r["tag"]]) > wj.IPI_BAND
    line("pulse interval unlike wearer", arm(rows, tdate, flagged, wearer, is_other, keep=unlike))
    wc = {t: sorted(x for r in c["group"] if r["focal"] == 1 for x in r["clicks"])
          for t, c in ctx.items()}
    line("no click shared with wearer", arm(rows, tdate, flagged, wearer, is_other,
                                            keep=lambda r: not wj.shared_click(r, wc[r["tag"]])))
    line(f"without {big}", nb)
    ids = defaultdict(set)
    for v in a["ivs"]:
        ids[v["idn"]].add(v["tag"])
    for w in sorted(k for k, v in ids.items() if len(v) > 1 and k not in ("", "0")):
        line(f"without wearer {w} ({len(ids[w])} tags)",
             arm(rows, tdate, flagged, wearer, is_other, keep_iv=lambda v, w=w: v["idn"] != w))
    line("roles swapped", arm(rows, tdate, flagged, other_role, lambda r: r["focal"] == 1))


if __name__ == "__main__":
    main()
