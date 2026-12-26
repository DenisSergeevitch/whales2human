"""Post hoc, 26 December 2026, after a second review. Not in the plan; the score had been seen.

Usage: python3 -I experiments/tempo-momentum/type_mixing.py D --out FILE

Does the sign of the momentum coefficient e survive when rhythm types are not mixed?
The plan pools rhythm types of one click count. S19A names the type of each coda
(guy_coda_type), S04 does not. Loader, dispute screen, features and fit are those of
score.py, unchanged. Only the choice of triples changes:
  A  as scored: p2, p1 and n have one click count
  B  A, and p1 has the type of p2 (known before n starts)
  C  B, and n has that type too (known only after n is made)
  D  C, with the two usual-tempo features computed inside the type as well
Intervals for e: resampling whole records (2,000 draws, seed 20261226).
"""
import argparse
import collections
import math
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import score as S  # noqa: E402

OUT = []
MO = S.RIV + ["D"]


def say(*a):
    OUT.append(" ".join(str(x) for x in a))


def add_types(rows, path):
    df = pd.read_csv(path, low_memory=False)
    df = df[(df["Tag"] != "sw133b") & (df["Focal"] == 1)]
    assert len(df) == len(rows)
    for r, tag, t0, typ in zip(rows, df["Tag"], df["TsTo"], df["guy_coda_type"]):
        assert r["tag"] == tag and r["start"] == float(t0)
        r["type"] = str(typ)


def triples(rows):
    """(n, p1, p2) in the order in which score.targets lists its targets."""
    seqs = {}
    for r in rows:
        if r["ok"]:
            seqs.setdefault((r["tag"], r["rec"]), []).append(r)
    out = []
    for s in seqs.values():
        s.sort(key=lambda r: r["start"])
        for k in range(2, len(s)):
            n, p1, p2 = s[k], s[k - 1], s[k - 2]
            if n["n"] == p1["n"] == p2["n"] and n["start"] - p1["start"] <= S.GAP \
                    and p1["start"] - p2["start"] <= S.GAP \
                    and not (n["disp"] or p1["disp"] or p2["disp"]):
                out.append((n, p1, p2))
    return out


def attach(t, rows):
    tr = triples(rows)
    assert len(tr) == len(t)
    for x, (n, p1, p2) in zip(t, tr):
        assert x["y"] == n["y"] and x["L"] == p1["y"] and x["D"] == p1["y"] - p2["y"]
        x["types"] = (p2["type"], p1["type"], n["type"])
        x["start"] = n["start"]


def typed_usual(t, rows, dev_mean):
    """Feature set D: other-record mean and earlier-in-record mean inside the coda's type."""
    out = []
    ok = [r for r in rows if r["ok"]]
    for x in t:
        typ = x["types"][2]
        same = [r for r in ok if r["tag"] == x["tag"] and r["n"] == x["n"] and r["type"] == typ]
        other = [r["y"] for r in same if r["rec"] != x["rec"]]
        mw = float(np.mean(other)) if other else dev_mean.get((x["n"], typ), x["Mw"])
        rec = sorted((r for r in ok if r["tag"] == x["tag"] and r["rec"] == x["rec"]
                      and r["start"] < x["start"]), key=lambda r: r["start"])
        early = [r["y"] for r in rec[:-2] if r["n"] == x["n"] and r["type"] == typ]
        z = dict(x, Mw=mw, Me=float(np.mean(early)) if early else mw, In=0.0 if early else 1.0)
        z["gd"] = z["g"] * (z["L"] - mw)
        out.append(z)
    return out


def se_e(t):
    X = S.design(t, MO)
    _, s = S.fit(t, MO)
    return math.sqrt(s * s * np.linalg.pinv(X.T @ X)[-1, -1])


def boot_e(t):
    rng = np.random.default_rng(S.SEED)
    keys = sorted({(x["tag"], x["rec"]) for x in t})
    X, y = S.design(t, MO), np.array([x["y"] for x in t])
    idx = {k: [i for i, x in enumerate(t) if (x["tag"], x["rec"]) == k] for k in keys}
    vals = []
    for _ in range(S.NBOOT):
        pick = np.concatenate([idx[keys[i]] for i in rng.integers(0, len(keys), len(keys))])
        vals.append(np.linalg.lstsq(X[pick], y[pick], rcond=None)[0][-1])
    return np.percentile(vals, [2.5, 97.5])


def line(label, t):
    e = S.fit(t, MO)[0][-1]
    lo, hi = boot_e(t)
    agree = sum((x["D"] > 0) == (x["y"] > x["L"]) for x in t)
    say(f"  {label}: n={len(t)} e={e:+.4f} OLS SE {se_e(t):.4f} record bootstrap 95% [{lo:+.3f}, {hi:+.3f}]; "
        f"next change has the direction of the last in {agree}/{len(t)}")


def lodo(label, t):
    parts = [(d, S.fit([x for x in t if x["date"] != d], MO)[0][-1]) for d in sorted({x["date"] for x in t})]
    say(f"  {label} without one date: " + ", ".join(f"{d} {v:+.3f}" for d, v in parts))


def held(label, train, test, group):
    bR, sR = S.fit(train, S.RIV)
    bM, sM = S.fit(train, MO)
    g = S.ll(test, MO, bM, sM) - S.ll(test, S.RIV, bR, sR)
    lo, hi = S.boot(g, [x[group] for x in test], np.random.default_rng(S.SEED))
    say(f"  {label}: n={len(test)} gain {g.mean():+.5f} nats, {group} bootstrap 95% [{lo:+.5f}, {hi:+.5f}]")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("data")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    repo = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    path = os.path.join(a.data, "S19A", "dswp-2014-2016-retagged-maor-2025.csv")
    if S.sha(path) != S.S19A_SHA:
        sys.exit("S19A checksum mismatch")
    s19 = S.load_s19a(path)
    add_types(s19, path)
    S.mark_disputed(s19)
    s04, _ = S.load_s04(os.path.join(a.data, "S04"), S.pinned(repo))
    S.mark_disputed(s04)
    rows = {"development": [r for r in s19 if r["date"] in S.DEV],
            "later dates": [r for r in s19 if r["date"] in S.LATER]}
    dev0, _ = S.targets(rows["development"])
    by = collections.defaultdict(list)
    for x in dev0:
        by[x["n"]].append(x["y"])
    cm, am = {k: float(np.mean(v)) for k, v in by.items()}, float(np.mean([x["y"] for x in dev0]))
    sets = {k: S.targets(v, cm, am)[0] for k, v in rows.items()}
    s4 = S.targets(s04, cm, am)[0]
    say("# Post hoc: is the coefficient e a mixture of rhythm types? (type_mixing.py, not in the plan)")
    med = []
    for typ in ("5R1", "5R2", "5R3", "2+3", "1+1+3"):
        d = [math.exp(r["y"]) for r in s19 if r["ok"] and r["type"] == typ]
        med.append(f"{typ} {np.median(d):.2f} s ({len(d)})")
    say("median duration of the five-click types, all wearer codas: " + ", ".join(med))
    typed = {}
    for k, t in sets.items():
        attach(t, rows[k])
        assert not any("NOISE" in q or q == "nan" for x in t for q in x["types"])
        B = [x for x in t if x["types"][0] == x["types"][1]]
        C = [x for x in B if x["types"][1] == x["types"][2]]
        jump = [x for x in t if x["types"][0] != x["types"][1]]
        ss = sum(x["D"] ** 2 for x in t)
        say(f"{k}: {len(t)} triples, {len(t) - len(C)} with more than one type, {len(jump)} with a type change "
            f"between p2 and p1; those {len(jump)} hold {100 * sum(x['D'] ** 2 for x in jump) / ss:.1f}% of the "
            f"summed squared change")
        say("  type changes p2>p1>n (change in log duration): "
            + "; ".join(f"{x['date']} {'>'.join(x['types'])} ({x['D']:+.2f})" for x in jump))
        if k == "development":
            m = collections.defaultdict(list)
            for x in C:
                m[(x["n"], x["types"][2])].append(x["y"])
            dev_mean = {q: float(np.mean(v)) for q, v in m.items()}
        Dset = typed_usual(C, rows[k], dev_mean)
        typed[k] = (B, C, Dset)
        line("A as scored", t)
        line("B p2 and p1 of one type", B)
        line("C all three of one type", C)
        line("D as C, usual tempo inside the type", Dset)
        rm = [math.sqrt(np.mean([(x["y"] - x["Mw"]) ** 2 for x in q])) for q in (C, Dset)]
        say(f"  error (RMSE) of the usual tempo alone on the {len(C)} one-type triples: {rm[0]:.3f} when types are "
            f"pooled, {rm[1]:.3f} inside the type; repeat-last "
            f"{math.sqrt(np.mean([(x['y'] - x['L']) ** 2 for x in C])):.3f}")
        for x in ("1+1+3", "5R1"):
            sub = [z for z in C if z["types"][2] == x]
            if len(sub) >= 50:
                line(f"C, {x} only", sub)
        if k == "development":
            lodo("A", t)
            lodo("B", B)
            lodo("C", C)
    say("S04 (types not named), fitted on itself:")
    line("all targets", s4)
    drop = [(S.fit(s4[:i] + s4[i + 1:], MO)[0][-1], x["rec"]) for i, x in enumerate(s4)]
    lo, hi = min(drop), max(drop)
    say(f"  leaving out one target moves e between {lo[0]:+.3f} ({lo[1]}) and {hi[0]:+.3f} ({hi[1]})")
    say("Fitted on development and scored elsewhere (spent dates, description only):")
    for name, tr in (("A", sets["development"]), ("B", typed["development"][0]), ("C", typed["development"][1])):
        say(f" fit {name}, e={S.fit(tr, MO)[0][-1]:+.4f}")
        held("S04", tr, s4, "rec")
        held("later dates, one type (C)", tr, typed["later dates"][1], "date")
    with open(a.out, "w") as f:
        f.write("\n".join(OUT) + "\n")
    print("\n".join(OUT))


if __name__ == "__main__":
    main()
