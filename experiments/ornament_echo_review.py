#!/usr/bin/env python3
"""POST HOC, 26 December 2026, after an independent review of the result.

Written after the score of ornament_echo.py and its review were known. Nothing
here changes the frozen plan, scorer or verdict. Sections:
A  reading 4 by date, with the cue coefficient each held-out date was scored with
B  sensitivity S1 against its own expectation, and the direction of S2
C  labels that rest on a coda starting at or after the target T
D  caller numbers that may restart inside one recording
E  pulse-interval differences between two codas of one role, beside those of H and T
F  what the design could detect: the gate alone (exact) and the whole decision
   rule (planted echoes; labels, cues and baseline features rebuilt in each draw)
Not in F: errors in the supplied marks, and cues that depend on each other.
numpy only. Reuses load_labels, load_rows, build_units and the model of the scorer.
"""
import argparse
import csv
import math
import os
import sys
from collections import Counter, defaultdict

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ornament_echo as oe  # noqa: E402

NEIGHBOUR = 10.0    # s between starts; the looser "either neighbour" reading of T-1034, C5
SHARES = (0.05, 0.10, 0.15, 0.20, 0.30)
SHUFFLES = 199      # per draw; the frozen score used 2,000


def by_date(us, cue, out):
    """echoes, date-stratified expectation, P(<= echoes), P(>= echoes) under within-date shuffles"""
    groups = defaultdict(list)
    for u in us:
        groups[u["date"]].append(u)
    dist, exp, obs = np.array([1.0]), 0.0, 0
    for g in groups.values():
        n, k, m = len(g), sum(u[out] for u in g), sum(u[cue] for u in g)
        obs += sum(u[cue] * u[out] for u in g)
        exp += m * k / n
        pmf = np.array([math.comb(k, i) * math.comb(n - k, m - i) / math.comb(n, m)
                        for i in range(min(k, m) + 1)])
        dist = np.convolve(dist, pmf)
    return obs, exp, dist[:obs + 1].sum(), dist[obs:].sum()


def line(name, us, cue="x", out="y"):
    o, e, lo, hi = by_date(us, cue, out)
    print(f"{name}: turns {len(us)}, cues {sum(u[cue] for u in us)}, echoes {o}, expected by date {e:.2f}, "
          f"P(<= {o}) = {lo:.3f}, P(>= {o}) = {hi:.3f}")


def reading4(units):
    base = np.array([u["base"] for u in units], float)
    y = np.array([u["y"] for u in units], float)
    x = np.array([[u["x"]] for u in units], float)
    dates = np.array([u["date"] for u in units])
    gain = (oe.lodo(base, y, None, dates) - oe.lodo(base, y, x, dates)) / math.log(2)
    print("date        cues echoes  coefficient from the other dates  held-out gain: cue turns, other turns, sum (bits)")
    for d in sorted(set(dates)):
        te, tr = dates == d, dates != d
        c = x[te, 0] == 1
        if c.sum() < 3:
            continue
        coef = oe.full_coef(base[tr], y[tr], x[tr])
        g = gain[te]
        print(f"{d}  {int(c.sum()):4d} {int(y[te][c].sum()):6d}  {coef:+.3f}  "
              f"{g[c].sum():+.4f} {g[~c].sum():+.4f} {g.sum():+.4f}")


def support(rows):
    """Own-role reading: one click more than the previous and/or next coda of the same
    role in the same recording, starts at most 10 s apart. Returns per row
    (prev supports, next supports, index of next)."""
    groups = defaultdict(list)
    for r in rows:
        groups[(r["rec"], r["whale"])].append(r)
    sup = {}
    for g in groups.values():
        g.sort(key=lambda r: (r["t"], r["i"]))
        for k, r in enumerate(g):
            p = g[k - 1] if k and r["t"] - g[k - 1]["t"] <= NEIGHBOUR else None
            q = g[k + 1] if k + 1 < len(g) and g[k + 1]["t"] - r["t"] <= NEIGHBOUR else None
            sup[r["i"]] = (bool(p) and r["n"] == p["n"] + 1, bool(q) and r["n"] == q["n"] + 1,
                           q["i"] if q else None)
    return sup


def any_role_marks(rows):
    groups, out = defaultdict(list), set()
    for r in rows:
        groups[r["rec"]].append(r)
    for g in groups.values():
        g.sort(key=lambda r: (r["t"], r["i"]))
        for k, r in enumerate(g):
            for q in g[max(0, k - 1):k] + g[k + 1:k + 2]:
                if abs(q["t"] - r["t"]) <= NEIGHBOUR and r["n"] == q["n"] + 1:
                    out.add(r["i"])
    return out


def label_timing(rows, units):
    sup = support(rows)
    t = {r["i"]: r["t"] for r in rows}
    marked = [r["i"] for r in rows if r["orn"]]
    own = {i for i, s in sup.items() if s[0] or s[1]}
    anyr = any_role_marks(rows)
    print(f"marked codas {len(marked)}: own-role rule gives {len(own & set(marked))} of them "
          f"(and {len(own - set(marked))} unmarked codas), any-role rule {len(anyr & set(marked))} "
          f"(and {len(anyr - set(marked))})")

    def kind(i):
        a, b, _ = sup[i]
        return "both" if a and b else "previous only" if a else "next only" if b else "neither"
    for name, key, val in (("ornamented cue H", "Hi", "x"), ("ornamented own coda P", "Pi", None)):
        us = [u for u in units if (u[val] if val else u["base"][0])]
        c = Counter(kind(u[key]) for u in us)
        late = [u for u in us if kind(u[key]) == "next only"]
        is_t = sum(sup[u[key]][2] == u["Ti"] for u in late)
        after = sum(t[sup[u[key]][2]] >= t[u["Ti"]] for u in late)
        print(f"{name}: {len(us)} turns, supported by {dict(sorted(c.items()))}; "
              f"next only: that next coda is T in {is_t}, starts at or after T in {after}; "
              f"T ornamented in {sum(u['y'] for u in us)}")
    late_mark = {i for i in marked if kind(i) == "next only"}
    rec_rows = defaultdict(list)
    for r in rows:
        rec_rows[r["rec"]].append(r)
    n_hist = sum(any(r["i"] in late_mark and r["t"] < t[u["Ti"]] and t[sup[r["i"]][2]] >= t[u["Ti"]]
                     for r in rec_rows[u["rec"]]) for u in units)
    print(f"turns whose recording share (feature 4) counts such a mark: {n_hist} of {len(units)}")
    keep = [u for u in units if not (u["x"] and kind(u["Hi"]) == "next only")
            and not (u["base"][0] and kind(u["Pi"]) == "next only")]
    line("without turns whose H or P mark rests only on the next coda", keep)


def block_ids(rows):
    groups, out = defaultdict(list), {}
    for r in rows:
        groups[r["rec"]].append(r)
    for rec, g in groups.items():
        g.sort(key=lambda r: (r["t"], r["i"]))
        b = 0
        for k, r in enumerate(g):
            b += bool(k and r["t"] - g[k - 1]["t"] >= oe.BLOCK_GAP)
            out[r["i"]] = (rec, b)
    return out


def restarts(rows, units):
    blk = block_ids(rows)
    prior = defaultdict(list)
    for r in rows:
        prior[(r["rec"], r["whale"])].append(r)
    t = {r["i"]: r["t"] for r in rows}
    span = [u for u in units if u["B"] != 1 and
            any(r["t"] < t[u["Ti"]] and blk[r["i"]] != blk[u["Ti"]] for r in prior[(u["rec"], u["B"])])]
    print(f"turns of a non-wearer B whose history reaches into an earlier 12 s block: {len(span)} of {len(units)}, "
          f"{sum(u['x'] for u in span)} of them cue turns")
    far = [u for u in units if blk[u["Pi"]] != blk[u["Ti"]]]
    print(f"turns with P in an earlier block than T: {len(far)}, {sum(u['x'] for u in far)} of them cue turns")
    near = []
    for u in units:
        if blk[u["Pi"]] != blk[u["Ti"]]:
            continue
        v = dict(u, base=list(u["base"]))
        if u["B"] != 1:
            own = [r["orn"] for r in prior[(u["rec"], u["B"])]
                   if r["t"] < t[u["Ti"]] and blk[r["i"]] == blk[u["Ti"]]]
            v["base"][1], v["base"][2] = float(np.mean(own)), math.log1p(len(own))
        near.append(v)
    line("without those", near)
    oe.score(near, label="same turns, history of a non-wearer B restarted in each block")


def pulse_control(rows, units, retag):
    idx = defaultdict(list)
    with open(retag, newline="") as f:
        for r in csv.DictReader(f):
            try:
                idx[r["REC"]].append((float(r["TsTo"]), float(r["IPI1"])))
            except ValueError:
                continue
    ipi = {}
    for r in rows:
        for ts, v in idx.get(r["rec"], []):
            if abs(ts - r["t"]) <= 0.001:
                if v > 0:
                    ipi[r["i"]] = v
                break

    def show(name, pairs):
        d = [abs(ipi[a] - ipi[b]) for a, b in pairs if a in ipi and b in ipi]
        k = sum(v >= oe.IPI_DIFF for v in d)
        print(f"{name}: {k} of {len(d)} differ by >= {oe.IPI_DIFF} ms ({100 * k / len(d):.0f}%)")
    show("H and T, two roles", [(u["Hi"], u["Ti"]) for u in units])
    show("P and T, one role", [(u["Pi"], u["Ti"]) for u in units])
    show("P and T, role 1 only", [(u["Pi"], u["Ti"]) for u in units if u["B"] == 1])
    show("P and T, other roles", [(u["Pi"], u["Ti"]) for u in units if u["B"] != 1])


# ---------------------------------------------------------------- F: detectability

def tail(n, s, k=oe.MIN_CUE_POS):
    return 1 - sum(math.comb(n, i) * s ** i * (1 - s) ** (n - i) for i in range(k))


def wilson(k, n, z=1.96):
    c, h = (k + z * z / 2) / (n + z * z), z * math.sqrt(k * (n - k) / n + z * z / 4) / (n + z * z)
    return c - h, c + h


class World:
    """The scored turns with every label-based quantity rebuilt from a label vector."""

    def __init__(self, rows, units):
        self.u = units
        self.lab0 = np.array([r["orn"] for r in rows], float)
        self.H, self.T, self.P = (np.array([u[k] for u in units]) for k in ("Hi", "Ti", "Pi"))
        self.dates = np.array([u["date"] for u in units])
        self.mir = np.array([u["Fi"] is not None for u in units])
        self.F = np.array([u["Fi"] if u["Fi"] is not None else 0 for u in units])
        self.wear = np.array([u["wearer"] for u in units]) == 1
        self.base0 = np.array([u["base"] for u in units], float)
        t = np.array([r["t"] for r in rows])
        rec = np.array([r["rec"] for r in rows])
        who = np.array([r["whale"] for r in rows])
        self.Mall = np.array([(rec == u["rec"]) & (t < t[u["Ti"]]) for u in units], float)
        self.Mown = self.Mall * np.array([who == u["B"] for u in units])
        self.Mall /= self.Mall.sum(1, keepdims=True)
        self.Mown /= self.Mown.sum(1, keepdims=True)
        self.order = np.argsort(t[self.T], kind="stable")  # H and P start before T
        assert np.allclose(self.base(self.lab0), self.base0)

    def base(self, lab):
        b = self.base0.copy()
        b[:, 0], b[:, 1], b[:, 3] = lab[self.P], self.Mown @ lab, self.Mall @ lab
        return b

    def plant(self, share, rng):
        """In time order: a turn whose cue is ornamented gets an ornamented T with this chance."""
        lab = self.lab0.copy()
        r = rng.random(len(self.u))
        for k in self.order:
            if lab[self.H[k]]:
                lab[self.T[k]] = float(r[k] < share[k])
        return lab

    def verdict(self, lab, rng):
        x, y, b = lab[self.H][:, None], lab[self.T], self.base(lab)
        cues, echoes = int(x.sum()), int((x[:, 0] * y).sum())
        if cues < oe.MIN_CUES or echoes < oe.MIN_CUE_POS:
            return "abstain", cues
        lb = oe.lodo(b, y, None, self.dates)
        lc = oe.lodo(b, y, x, self.dates)
        g = oe.gain_bits(lb, lc)
        m, w = self.mir, self.wear
        lbm = oe.lodo(b[m], y[m], None, self.dates[m])
        gh = oe.gain_bits(lbm, oe.lodo(b[m], y[m], x[m], self.dates[m]))
        gf = oe.gain_bits(lbm, oe.lodo(b[m], y[m], lab[self.F[m]][:, None], self.dates[m]))
        gains = [(lb - lc)[self.dates == d].sum() for d in np.unique(self.dates)
                 if x[self.dates == d].sum() >= 3]
        if not (g > 0 and oe.full_coef(b, y, x) > 0 and gh > gf
                and sum(v > 0 for v in gains) > len(gains) / 2
                and oe.full_coef(b[w], y[w], x[w]) > 0):
            return "not found", cues
        strata = defaultdict(list)
        for k, d in enumerate(self.dates):
            strata[(d, b[k, 0])].append(k)
        ge, most = 0, math.ceil(0.05 * (SHUFFLES + 1)) - 2  # p < .05 allows this many
        for _ in range(SHUFFLES):
            xs = x.copy()
            for s in strata.values():
                xs[s] = x[rng.permutation(s)]
            ge += oe.gain_bits(lb, oe.lodo(b, y, xs, self.dates)) >= g
            if ge > most:
                return "not found", cues
        return "found", cues


def detect(rows, units, draws):
    n = sum(u["x"] for u in units)
    for s in SHARES:
        print(f"total echo share {s:.2f}: chance of >= {oe.MIN_CUE_POS} echoes in {n} independent cues {tail(n, s):.3f}")
    w = World(rows, units)
    rate = {}
    for d in np.unique(w.dates):
        g = [u["y"] for u in units if u["date"] == d and not u["x"]]
        rate[d] = sum(g) / len(g)
    none = np.array([rate[d] for d in w.dates])
    print(f"whole rule, {draws} draws per row, {SHUFFLES} shuffles per draw, seed {oe.SEED}")
    print("share after an ornamented cue   mean cues   FOUND (95% range)      NOT FOUND   abstained")
    for name, share in [("no echo (rate of that date)", none)] + [(f"{s:.2f}", np.full(len(units), s)) for s in SHARES]:
        rng = np.random.default_rng(oe.SEED)
        c, cues = Counter(), 0
        for _ in range(draws):
            v, k = w.verdict(w.plant(share, rng), rng)
            c[v] += 1
            cues += k
        lo, hi = wilson(c["found"], draws)
        print(f"{name:<30}  {cues / draws:9.1f}   {c['found'] / draws:.3f} ({max(lo, 0):.3f} to {hi:.3f})   "
              f"{c['not found'] / draws:9.3f}   {c['abstain'] / draws:9.3f}", flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dialogues", required=True)
    ap.add_argument("--ornaments", required=True)
    ap.add_argument("--retag", required=True)
    ap.add_argument("--draws", type=int, default=400)
    a = ap.parse_args()
    for key in ("dialogues", "ornaments", "retag"):
        if oe.sha256(getattr(a, key)) != oe.SHA[key]:
            sys.exit(f"checksum mismatch: {key}")
    rows = oe.load_rows(a.dialogues, oe.load_labels(a.ornaments))
    units, _ = oe.build_units(rows)
    print("POST HOC, after an independent review; does not change the frozen verdict")
    print("\n== A · reading 4, dates with at least 3 cues ==")
    reading4(units)
    print("\n== B · S1 and S2 ==")
    line("primary, for comparison", units)
    line("S1, labels recounted from earlier codas only", units, "x1", "y1")
    s2 = Counter(u["nT"] - u["nH"] for u in units if u["x"] and abs(u["nT"] - u["nH"]) == 1)
    print(f"S2, clicks of T minus clicks of H: {dict(s2)}")
    print("\n== C · marks that rest on a later coda ==")
    label_timing(rows, units)
    print("\n== D · caller numbers inside one recording ==")
    restarts(rows, units)
    print("\n== E · first pulse interval ==")
    pulse_control(rows, units, a.retag)
    print("\n== F · what the design could detect ==")
    detect(rows, units, a.draws)


if __name__ == "__main__":
    main()
