#!/usr/bin/env python3
"""Ornament echo: does one whale's ornamented coda forecast another whale's next coda being ornamented?

Plan: experiments/ornament-echo-plan.md (every rule and constant is there).
Inputs: S01 sperm-whale-dialogues.csv, the authors' ornaments.p (read without
unpickling), optionally S19A retag.csv for the credit check. numpy only.
"""
import argparse
import csv
import hashlib
import math
import pickletools
import sys
from collections import Counter, defaultdict

import numpy as np

SHA = {
    "dialogues": "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2",
    "ornaments": "8e37ba3e6ee9938286cc255be0a5fd07067fd8aa4b0393c8978e9968c1655f1d",
    "retag": "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
}
HEARD_WINDOW = 10.0
OWN_WINDOW = 60.0
MIRROR_WINDOW = 10.0
BLOCK_GAP = 12.0
PREV_WINDOW_S1 = 10.0
LAMBDA = 1.0
PERMS = 2000
SEED = 2512
MIN_CUES, MIN_CUE_POS = 20, 5
IPI_DIFF = 0.2  # ms

# copied from experiments/ornament_change.py (T-1034)
DATES = {
    "sw061b": "2015-03-02", "sw078a": "2015-03-19", "sw078b": "2015-03-19",
    "sw078c": "2015-03-19", "sw085a": "2015-03-26", "sw090a": "2015-03-31",
    "sw090b": "2015-03-31", "sw091a": "2015-04-01", "sw091b": "2015-04-01",
    "sw097a": "2015-04-07", "sw100a": "2015-04-10", "sw100b": "2015-04-10",
    "sw106a": "2014-04-16", "sw106b": "2014-04-16", "sw114a": "2014-04-24",
    "sw114b": "2014-04-24", "sw115b": "2016-04-24", "sw119a": "2014-04-29",
    "sw119b": "2014-04-29", "sw133a": "2016-05-12", "sw133b": "2016-05-12",
    "sw134a": "2016-05-13",
}
DEVELOPMENT = {"2014-04-16", "2014-04-24", "2014-04-29", "2015-03-02",
               "2015-03-19", "2015-03-26", "2015-03-31"}
SAFE_OPS = {"PROTO", "FRAME", "EMPTY_LIST", "BINPUT", "LONG_BINPUT", "MEMOIZE",
            "MARK", "BININT1", "APPENDS", "APPEND", "STOP"}


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def load_labels(path):
    """Flat pickled list of 0/1, parsed as an opcode stream (copied from ornament_change.py)."""
    with open(path, "rb") as f:
        data = f.read()
    labels = []
    for op, arg, _ in pickletools.genops(data):
        if op.name not in SAFE_OPS:
            raise ValueError(f"unexpected pickle opcode {op.name}; refusing to read")
        if op.name == "BININT1":
            if arg not in (0, 1):
                raise ValueError(f"label {arg!r} is not 0 or 1")
            labels.append(arg)
    return labels


def load_rows(path, labels):
    rows = []
    with open(path, newline="") as f:
        for i, r in enumerate(csv.DictReader(f)):
            t = float(r["TsTo"])
            rows.append(dict(i=i, rec=r["REC"], dep=r["REC"][:6], whale=int(r["Whale"]),
                             t=t, end=t + float(r["Duration"]), n=int(r["nClicks"]),
                             orn=labels[i]))
    return rows


def ncls(n):
    return [int(n == k) for k in (4, 5, 6, 7)] + [int(n >= 8)]


def build_units(rows):
    """One unit per eligible target coda T. Returns units and exclusion counts."""
    by_rec = defaultdict(list)
    for r in rows:
        by_rec[r["rec"]].append(r)
    units, excl = [], Counter()
    for rec, rs in by_rec.items():
        rs = sorted(rs, key=lambda r: (r["t"], r["i"]))
        # blocks and position
        pos = {}
        j = 0
        for k, r in enumerate(rs):
            if k > 0 and r["t"] - rs[k - 1]["t"] >= BLOCK_GAP:
                j = 0
            pos[r["i"]] = j
            j += 1
        # causal increments for S1: n == n(prev own coda started <=10 s before) + 1
        inc = {}
        for k, r in enumerate(rs):
            prev = [q for q in rs[:k] if q["whale"] == r["whale"] and r["t"] - q["t"] <= PREV_WINDOW_S1]
            inc[r["i"]] = int(bool(prev) and r["n"] == prev[-1]["n"] + 1)
        for k, T in enumerate(rs):
            excl["targets"] += 1
            B = T["whale"]
            before = rs[:k]
            others_done = [q for q in rs if q["whale"] != B and q["end"] <= T["t"] and q["i"] != T["i"]]
            if not others_done:
                excl["no other-role coda ended before"] += 1
                continue
            H = max(others_done, key=lambda q: (q["end"], q["t"]))
            if T["t"] - H["end"] > HEARD_WINDOW:
                excl["heard coda > 10 s before"] += 1
                continue
            if any(q["whale"] == B and H["t"] < q["t"] < T["t"] for q in rs):
                excl["B called between H and T"] += 1
                continue
            if any(q["whale"] != B and q["t"] < T["t"] < q["end"] for q in rs):
                excl["other voice running at T start"] += 1
                continue
            own = [q for q in before if q["whale"] == B and q["t"] < H["t"]]
            if not own or T["t"] - own[-1]["t"] > OWN_WINDOW:
                excl["no own coda before H within 60 s"] += 1
                continue
            P = own[-1]
            # all of B's codas and all REC codas that started before T
            b_prior = [q for q in rs if q["whale"] == B and q["t"] < T["t"] and q["i"] != T["i"]]
            all_prior = [q for q in rs if q["t"] < T["t"] and q["i"] != T["i"]]
            A = H["whale"]
            fs = [q for q in rs if q["whale"] == A and q["t"] > T["t"] and q["t"] - T["end"] <= MIRROR_WINDOW]
            F = min(fs, key=lambda q: q["t"]) if fs else None
            prevA = [q for q in rs if q["whale"] == A and q["t"] < H["t"] and H["t"] - q["t"] <= PREV_WINDOW_S1]
            u = dict(rec=rec, dep=T["dep"], date=DATES[T["dep"]], A=A, B=B,
                     Ti=T["i"], Hi=H["i"], Pi=P["i"], Fi=F["i"] if F else None,
                     y=T["orn"], x=H["orn"], f=F["orn"] if F else None,
                     nH=H["n"], nT=T["n"], nP=P["n"],
                     base=[P["orn"], np.mean([q["orn"] for q in b_prior]), math.log1p(len(b_prior)),
                           np.mean([q["orn"] for q in all_prior]), math.log(T["t"] - P["t"]),
                           math.log1p(pos[T["i"]])] + ncls(P["n"]),
                     # S1 causal recomputed labels
                     y1=int(T["n"] == P["n"] + 1),
                     x1=int(bool(prevA) and H["n"] == prevA[-1]["n"] + 1),
                     base1=[inc[P["i"]], np.mean([inc[q["i"]] for q in b_prior]), math.log1p(len(b_prior)),
                            np.mean([inc[q["i"]] for q in all_prior]), math.log(T["t"] - P["t"]),
                            math.log1p(pos[T["i"]])] + ncls(P["n"]),
                     wearer=int(A == 1 or B == 1))
            units.append(u)
    excl["eligible"] = len(units)
    return units, excl


# ---------------------------------------------------------------- model

N_STD = 6  # first six baseline features are continuous and standardized; one-hots are not


def fit(X, y):
    n, p = X.shape
    w = np.zeros(p)
    pen = np.full(p, LAMBDA)
    pen[0] = 0.0
    for _ in range(50):
        z = X @ w
        pr = 1 / (1 + np.exp(-z))
        g = X.T @ (pr - y) + pen * w
        Hm = (X * (pr * (1 - pr))[:, None]).T @ X + np.diag(pen)
        step = np.linalg.solve(Hm, g)
        w -= step
        if np.max(np.abs(step)) < 1e-8:
            break
    return w


def design(base, extra, mu, sd):
    b = (base[:, :N_STD] - mu) / sd
    cols = [np.ones((len(base), 1)), b, base[:, N_STD:]]
    if extra is not None:
        cols.append(extra)
    return np.hstack(cols)


def logloss(p, y):
    p = np.clip(p, 1e-12, 1 - 1e-12)
    return -(y * np.log(p) + (1 - y) * np.log(1 - p))


def lodo(base, y, extra, dates):
    """Held-out per-unit log-loss under leave-one-date-out."""
    out = np.zeros(len(y))
    for d in np.unique(dates):
        te, tr = dates == d, dates != d
        mu = base[tr, :N_STD].mean(0)
        sd = base[tr, :N_STD].std(0)
        sd[sd == 0] = 1.0
        Xtr = design(base[tr], None if extra is None else extra[tr], mu, sd)
        Xte = design(base[te], None if extra is None else extra[te], mu, sd)
        w = fit(Xtr, y[tr])
        out[te] = logloss(1 / (1 + np.exp(-(Xte @ w))), y[te])
    return out


def gain_bits(lb, lc):
    return (lb.sum() - lc.sum()) / len(lb) / math.log(2)


def full_coef(base, y, extra):
    mu = base[:, :N_STD].mean(0)
    sd = base[:, :N_STD].std(0)
    sd[sd == 0] = 1.0
    return fit(design(base, extra, mu, sd), y)[-1]


def score(units, ykey="y", xkey="x", bkey="base", perms=0, label=""):
    if not units:
        print(f"{label}: no units")
        return None
    base = np.array([u[bkey] for u in units], float)
    y = np.array([u[ykey] for u in units], float)
    x = np.array([[u[xkey]] for u in units], float)
    dates = np.array([u["date"] for u in units])
    if len(np.unique(dates)) < 2:
        print(f"{label}: one date only")
        return None
    lb = lodo(base, y, None, dates)
    lc = lodo(base, y, x, dates)
    g = gain_bits(lb, lc)
    coef = full_coef(base, y, x)
    res = dict(n=len(y), g=g, coef=coef, lb=lb, lc=lc, dates=dates, y=y, x=x[:, 0])
    print(f"{label}: units {len(y)}, cue+ {int(x.sum())}, outcome+ {int(y.sum())}, "
          f"cue+ & outcome+ {int((x[:, 0] * y).sum())}, gain {g:+.5f} bits/target, coef {coef:+.3f}")
    if perms:
        rng = np.random.default_rng(SEED)
        strata = defaultdict(list)
        for k, u in enumerate(units):
            strata[(u["date"], u[bkey][0])].append(k)
        strata = [np.array(v) for v in strata.values()]
        ge = 0
        for _ in range(perms):
            xs = x.copy()
            for s in strata:
                xs[s] = x[rng.permutation(s)]
            if gain_bits(lb, lodo(base, y, xs, dates)) >= g:
                ge += 1
        res["p"] = (1 + ge) / (perms + 1)
        print(f"{label}: within-date permutation (date x own-previous label), {perms} shuffles, "
              f"one-sided p = {res['p']:.4f}")
    return res


def per_date(res, units, xkey="x"):
    rows = []
    for d in sorted(set(res["dates"])):
        m = res["dates"] == d
        ncue = int(res["x"][m].sum())
        rows.append((d, int(m.sum()), ncue, int(res["y"][m].sum()), int((res["x"][m] * res["y"][m]).sum()),
                     (res["lb"][m].sum() - res["lc"][m].sum()) / math.log(2)))
    print("date        units cue+ out+ both  held-out gain (bits, summed)")
    for r in rows:
        print(f"{r[0]}  {r[1]:5d} {r[2]:4d} {r[3]:4d} {r[4]:4d}  {r[5]:+.4f}")
    return rows


def credit_check(rows, retag_path, units):
    idx = defaultdict(list)
    with open(retag_path, newline="") as f:
        for r in csv.DictReader(f):
            try:
                idx[r["REC"]].append((float(r["TsTo"]), r["Focal"], r.get("IPI1", "")))
            except ValueError:
                continue
    join = {}
    for r in rows:
        best = None
        for t, foc, ipi in idx.get(r["rec"], []):
            if abs(t - r["t"]) <= 0.001:
                best = (foc, ipi)
                break
        if best:
            join[r["i"]] = best
    agree = Counter()
    for r in rows:
        if r["i"] in join:
            foc = join[r["i"]][0]
            try:
                fo = int(float(foc))
            except ValueError:
                agree["Focal missing"] += 1
                continue
            agree[(r["whale"] == 1, fo == 1)] += 1
    print(f"credit: {len(join)} of {len(rows)} S01 rows join an S19A row (same REC, TsTo within 1 ms)")
    print(f"credit: (role1, Focal1) counts {dict(agree)}")
    diff = same = 0
    for u in units:
        a, b = join.get(u["Hi"]), join.get(u["Ti"])
        try:
            ia, ib = float(a[1]), float(b[1])
        except (TypeError, ValueError):
            continue
        if ia > 0 and ib > 0:
            if abs(ia - ib) >= IPI_DIFF:
                diff += 1
            else:
                same += 1
    print(f"credit: scored turns with IPI1 on both H and T: {diff + same}; differ by >= {IPI_DIFF} ms: {diff}; closer: {same}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dialogues", required=True)
    ap.add_argument("--ornaments", required=True)
    ap.add_argument("--retag")
    ap.add_argument("--perms", type=int, default=PERMS)
    a = ap.parse_args()
    for key, path in (("dialogues", a.dialogues), ("ornaments", a.ornaments), ("retag", a.retag)):
        if path and sha256(path) != SHA[key]:
            sys.exit(f"checksum mismatch: {key}")
    labels = load_labels(a.ornaments)
    rows = load_rows(a.dialogues, labels)
    assert len(rows) == len(labels), (len(rows), len(labels))
    print(f"rows {len(rows)}, ornamented {sum(labels)}")
    units, excl = build_units(rows)
    print("eligibility:", dict(excl))

    print("\n== PRIMARY (authors' labels, all dates) ==")
    res = score(units, perms=a.perms, label="primary")
    rows_d = per_date(res, units)
    cues = int(res["x"].sum())
    cue_pos = int((res["x"] * res["y"]).sum())

    print("\n== MIRROR (units with an unheard F) ==")
    mu = [u for u in units if u["f"] is not None]
    rh = score(mu, label="heard H on mirror units")
    rf = score(mu, xkey="f", label="unheard F on mirror units")

    print("\n== WEARER-CREDITED SUBSET (A or B is role 1) ==")
    wu = [u for u in units if u["wearer"]]
    rw = score(wu, label="wearer subset")

    print("\n== DECISION ==")
    if cues < MIN_CUES or cue_pos < MIN_CUE_POS:
        print(f"ABSTAIN: {cues} ornamented cues (need {MIN_CUES}), {cue_pos} of them followed by an "
              f"ornamented target (need {MIN_CUE_POS}); readings below are reported but do not decide")
    elig = [r for r in rows_d if r[2] >= 3]
    r1 = res["g"] > 0 and res["coef"] > 0
    r2 = res["p"] < 0.05
    r3 = rh is not None and rf is not None and rh["g"] > rf["g"]
    r4 = sum(r[5] > 0 for r in elig) > len(elig) / 2
    r5 = rw is not None and rw["coef"] > 0
    print(f"1 gain>0 and coef>0: {r1}")
    print(f"2 permutation p<0.05: {r2}")
    print(f"3 heard gain > unheard gain: {r3}")
    print(f"4 positive on > half of {len(elig)} dates with >=3 cues: {r4} ({sum(r[5] > 0 for r in elig)})")
    print(f"5 wearer subset coef>0: {r5}")
    abst = cues < MIN_CUES or cue_pos < MIN_CUE_POS
    verdict = "INCONCLUSIVE (abstain)" if abst else ("FOUND" if all((r1, r2, r3, r4, r5)) else "NOT FOUND")
    print(f"VERDICT: {verdict}")

    print("\n== SENSITIVITIES (do not decide) ==")
    score(units, ykey="y1", xkey="x1", bkey="base1", label="S1 causal recomputed increments")
    s2 = sum(1 for u in units if u["x"] == 1 and abs(u["nH"] - u["nT"]) == 1)
    print(f"S2 cue+ turns with |n(H)-n(T)| = 1: {s2} of {cues}")
    score([u for u in units if u["date"] != "2015-03-02"], label="S3 without 2015-03-02")
    score([u for u in units if u["date"] in DEVELOPMENT], label="S4 development dates")
    score([u for u in units if u["date"] not in DEVELOPMENT], label="S4 later dates")
    if mu:
        base = np.array([u["base"] for u in mu], float)
        y = np.array([u["y"] for u in mu], float)
        xf = np.array([[u["x"], u["f"]] for u in mu], float)
        m = base[:, :N_STD].mean(0)
        sd = base[:, :N_STD].std(0)
        sd[sd == 0] = 1.0
        w = fit(design(base, xf, m, sd), y)
        print(f"S5 both on mirror units: coef heard {w[-2]:+.3f}, coef unheard {w[-1]:+.3f}")

    if a.retag:
        print("\n== CREDIT CHECK (S19A) ==")
        credit_check(rows, a.retag, units)


if __name__ == "__main__":
    main()
