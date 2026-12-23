"""T-896. Does the latest complete other-voice coda the tag wearer could have
heard improve a forecast of the click-count class of the wearer's next coda?

Plan: experiments/omnibus-form-plan.md (frozen before scoring).
Input: S19A retagged table (SOURCES.md#s19a-retagged-deployment), outside
the checkout. Requires numpy and scipy.

    python -I experiments/omnibus_form.py "$D/S19A/retag.csv" --nulls 200 --details --sensitivity --reused
"""
import argparse
import csv
import hashlib
import math
import sys

import numpy as np
from scipy.optimize import minimize

SHA256 = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
DEV = {"sw106a": "2014-04-16", "sw106b": "2014-04-16", "sw114a": "2014-04-24",
       "sw114b": "2014-04-24", "sw119a": "2014-04-29", "sw119b": "2014-04-29",
       "sw061b": "2015-03-02", "sw078a": "2015-03-19", "sw078b": "2015-03-19",
       "sw078c": "2015-03-19", "sw085a": "2015-03-26", "sw090a": "2015-03-31",
       "sw090b": "2015-03-31"}
REUSED = {"sw091a": "2015-04-01", "sw091b": "2015-04-01", "sw097a": "2015-04-07",
          "sw100a": "2015-04-10", "sw100b": "2015-04-10", "sw103a": "2016-04-12",
          "sw115b": "2016-04-24", "sw133a": "2016-05-12", "sw134a": "2016-05-13"}
LARGEST = "2015-03-02"
MAXGAP, LAM, INT_LAM, MIN_GAIN, K = 30.0, 1.0, 1e-3, 0.02, 6
LABELS = ["<=3", "4", "5", "6", "7", ">=8"]


def cls(n):
    return 0 if n <= 3 else (5 if n >= 8 else n - 3)


def read(path):
    raw = open(path, "rb").read()
    if hashlib.sha256(raw).hexdigest() != SHA256:
        sys.exit("S19A checksum mismatch")
    out = {}
    for i, r in enumerate(csv.DictReader(raw.decode("utf-8").splitlines()), start=2):
        tag = r["Tag"]
        date = DEV.get(tag) or REUSED.get(tag)
        if date is None or r["Focal"] not in ("0.0", "1.0"):
            continue
        n = int(float(r["nClicks"]))
        ici = [float(r[f"ICI{k}"]) for k in range(1, 41)][: n - 1]
        ok = len(ici) == n - 1 and all(g > 0 for g in ici)
        dur = sum(ici) if ok else float(r["Duration"])
        s = float(r["TsTo"])
        out.setdefault((tag, r["REC"]), []).append(dict(
            row=i, date=date, focal=r["Focal"] == "1.0", start=s, end=s + dur, n=n, dur=dur, ici=ici))
    for k in out:
        out[k].sort(key=lambda c: (c["start"], c["row"]))
    return out


def double_credit(a, b):
    return a["n"] == b["n"] and len(a["ici"]) == len(b["ici"]) and \
        all(abs(x - y) <= 0.010 for x, y in zip(a["ici"], b["ici"]))


def mark_disputed(recs):
    """Post hoc (after review): flag wearer codas also credited Focal = 1 on another tag of
    the same date, with equal length and every gap within 2 ms (the W01 matching rule)."""
    wear = {}
    for (tag, _), cs in recs.items():
        for c in cs:
            c["disputed"] = False
            if c["focal"]:
                wear.setdefault(c["date"], []).append((tag, c))
    for d, lst in wear.items():
        for i, (ta, a) in enumerate(lst):
            for tb, b in lst[i + 1:]:
                if ta != tb and a["n"] == b["n"] and len(a["ici"]) == len(b["ici"]) and \
                        all(abs(x - y) < 0.002 for x, y in zip(a["ici"], b["ici"])):
                    a["disputed"] = b["disputed"] = True


DROP_DISPUTED = False


def opportunities(recs, tags, sensitive=False):
    """Static wearer history for each eligible opportunity (no other-voice info)."""
    opps, excl = [], dict(nonpos=0, toolong=0)
    for key, cs in recs.items():
        if key[0] not in tags:
            continue
        b = [c for c in cs if c["focal"]]
        for k in range(1, len(b)):
            p, q = b[k - 1], b[k]
            g = q["start"] - p["end"]
            if g <= 0:
                excl["nonpos"] += 1
                continue
            if g > MAXGAP:
                excl["toolong"] += 1
                continue
            if DROP_DISPUTED and q["disputed"]:
                excl["disputed"] = excl.get("disputed", 0) + 1
                continue
            p2 = b[k - 2] if k >= 2 else None
            opps.append(dict(key=key, date=p["date"], prev=p, cur=q, prev2=p2, gap=g, y=cls(q["n"]),
                             sensitive=sensitive))
    return opps, excl


def onehot(c):
    v = [0.0] * K
    if c is not None:
        v[c] = 1.0
    return v


def wearer_x(o):
    p, p2 = o["prev"], o["prev2"]
    return onehot(cls(p["n"])) + onehot(cls(p2["n"]) if p2 else None) + \
        [0.0 if p2 else 1.0, math.log(o["gap"]), math.log(max(p["dur"], 1e-3))]


def shifted_streams(recs, rng):
    out = {}
    for key, cs in recs.items():
        a = [dict(c) for c in cs if not c["focal"]]
        if a:
            lo = min(c["start"] for c in cs)
            span = max(c["end"] for c in cs) - lo
            if span > 0:
                off = rng.uniform(0.25, 0.75) * span
                for c in a:
                    d = c["end"] - c["start"]
                    c["start"] = (c["start"] - lo + off) % span + lo
                    c["end"] = c["start"] + d
        out[key] = sorted(a, key=lambda c: (c["start"], c["row"]))
    return out


def plain_streams(recs):
    return {key: [c for c in cs if not c["focal"]] for key, cs in recs.items()}


def cue_x(o, a):
    """Features of M1 (slow) and M2 (heard cue) and placebo for one opportunity."""
    p, q = o["prev"], o["cur"]
    s = q["start"]
    n60 = sum(1 for c in a if s - 60.0 <= c["start"] < s)
    cands = [c for c in a if p["end"] < c["end"] < s]
    if o["sensitive"]:
        cands = [c for c in cands if abs(c["start"] - p["start"]) >= 0.5
                 and not double_credit(c, p) and not double_credit(c, q)]
    cue = max(cands, key=lambda c: (c["end"], c["row"])) if cands else None
    slow = [math.log1p(n60), 0.0 if cue else 1.0]
    if cue:
        heard = onehot(cls(cue["n"])) + [math.log(max(cue["dur"], 1e-3)),
                                         1.0 if cls(cue["n"]) == cls(p["n"]) else 0.0,
                                         math.log(max(s - cue["end"], 1e-3))]
    else:
        heard = [0.0] * (K + 3)
    nxt = [c for c in a if s < c["start"] <= s + MAXGAP]
    nx = min(nxt, key=lambda c: (c["start"], c["row"])) if nxt else None
    if nx:
        plac = onehot(cls(nx["n"])) + [math.log(max(nx["dur"], 1e-3)),
                                       1.0 if cls(nx["n"]) == cls(p["n"]) else 0.0,
                                       math.log(max(nx["start"] - s, 1e-3)), 0.0]
    else:
        plac = [0.0] * (K + 3) + [1.0]
    return slow, heard, plac, cue


def design(opps, streams):
    W = np.array([wearer_x(o) for o in opps])
    S, Hd, P, cues = [], [], [], []
    for o in opps:
        s, h, pl, c = cue_x(o, streams[o["key"]])
        S.append(s), Hd.append(h), P.append(pl), cues.append(c)
    S, Hd, P = np.array(S), np.array(Hd), np.array(P)
    return {"M0": W, "M1": np.hstack([W, S]), "M2": np.hstack([W, S, Hd]), "P": np.hstack([W, S, P])}, cues


def fit(X, y):
    mu, sd = X.mean(0), X.std(0)
    sd[sd == 0] = 1
    Z = np.hstack([np.ones((len(X), 1)), (X - mu) / sd])
    d = Z.shape[1]
    Y = np.eye(K)[y]
    pen = np.r_[INT_LAM, np.full(d - 1, LAM)]

    def f(w):
        B = np.vstack([np.zeros(d), w.reshape(K - 1, d)])  # reference class 0
        E = Z @ B.T
        lse = np.logaddexp.reduce(E, axis=1)
        ll = np.sum(np.sum(Y * E, 1) - lse)
        P = np.exp(E - lse[:, None])
        G = (P - Y).T @ Z
        Wt = B[1:]
        return -ll + 0.5 * np.sum(pen * Wt ** 2), (G[1:] + pen * Wt).ravel()

    res = minimize(f, np.zeros((K - 1) * d), jac=True, method="L-BFGS-B",
                   options=dict(maxiter=5000, gtol=1e-9))
    return np.vstack([np.zeros(d), res.x.reshape(K - 1, d)]), mu, sd


def ll_bits(model, X, y):
    B, mu, sd = model
    Z = np.hstack([np.ones((len(X), 1)), (X - mu) / sd])
    E = Z @ B.T
    return (E[np.arange(len(y)), y] - np.logaddexp.reduce(E, axis=1)) / math.log(2)


def lodo(Xs, y, dates, models):
    out = {m: np.zeros(len(y)) for m in models}
    for d in sorted(set(dates)):
        tr, te = dates != d, dates == d
        for m in models:
            out[m][te] = ll_bits(fit(Xs[m][tr], y[tr]), Xs[m][te], y[te])
    return out


def per_date(g, dates):
    return {d: float(g[dates == d].mean()) for d in sorted(set(dates))}


def stat(dg):
    v = np.array(list(dg.values()))
    return float(v.mean()), int((v > 0).sum()), float(np.mean([x for d, x in dg.items() if d != LARGEST]))


def run(recs, nulls, seed, details, sensitive=False):
    opps, excl = opportunities(recs, DEV, sensitive)
    y = np.array([o["y"] for o in opps])
    dates = np.array([o["date"] for o in opps])
    Xs, cues = design(opps, plain_streams(recs))
    ll = lodo(Xs, y, dates, ["M0", "M1", "M2", "P"])
    label = "sensitivity: possible double credits and starts within 0.5 s of the previous wearer start removed as cues" \
        if sensitive else "primary"
    print(f"\n== {label}: development dates ==")
    ncue = sum(c is not None for c in cues)
    print(f"opportunities {len(opps)} (with heard cue {ncue}, without {len(opps) - ncue}); "
          f"excluded overlapping/zero {excl['nonpos']}, > {MAXGAP:.0f} s {excl['toolong']}"
          + (f", disputed credit {excl['disputed']}" if "disputed" in excl else ""))
    print("target classes " + ", ".join(f"{LABELS[i]} {int((y == i).sum())}" for i in range(K)))
    g = {"primary M2-M1": ll["M2"] - ll["M1"], "omnibus M2-M0": ll["M2"] - ll["M0"],
         "placebo P-M1": ll["P"] - ll["M1"], "slow M1-M0": ll["M1"] - ll["M0"]}
    dg = {k: per_date(v, dates) for k, v in g.items()}
    print("per date: n | " + " | ".join(dg))
    for d in sorted(set(dates)):
        print(f"  {d} {int((dates == d).sum()):4d} | " + " | ".join(f"{dg[k][d]:+.4f}" for k in dg))
    print("M0 held-out bits per coda by date: " + ", ".join(
        f"{d} {v:.3f}" for d, v in per_date(ll["M0"], dates).items()))
    res = {k: stat(v) for k, v in dg.items()}
    for k, (m, pos, drop) in res.items():
        print(f"{k:14s} mean {m:+.4f}, {pos}/7 dates positive, without {LARGEST} {drop:+.4f}")
    if nulls:
        rng = np.random.default_rng(seed)
        n_p, n_o = [], []
        for _ in range(nulls):
            Xn, _ = design(opps, shifted_streams(recs, rng))
            Xn["M0"] = Xs["M0"]
            ln = lodo(Xn, y, dates, ["M1", "M2"])
            n_p.append(stat(per_date(ln["M2"] - ln["M1"], dates))[0])
            n_o.append(stat(per_date(ln["M2"] - ll["M0"], dates))[0])
        for k, arr in (("primary M2-M1", n_p), ("omnibus M2-M0", n_o)):
            arr = np.array(arr)
            print(f"{k} null ({nulls} shifts, seed {seed}): 95th pct {np.quantile(arr, .95):+.4f}, "
                  f"share >= observed {np.mean(arr >= res[k][0]):.3f}")
        m, pos, drop = res["primary M2-M1"]
        q95 = float(np.quantile(np.array(n_p), .95))
        c1, c3 = m >= MIN_GAIN, m > q95
        if not c1 or not c3:
            v = "fails"
        elif pos >= 5 and drop > 0 and m > res["placebo P-M1"][0]:
            v = "supported (exploratory)"
        elif pos >= 5 and drop > 0:
            v = "explained by shared state"
        else:
            v = "inconclusive"
        print(f"FROZEN VERDICT (primary M2-M1): {v}")
    if details:
        prev = np.array([cls(o["prev"]["n"]) for o in opps])
        cc = np.array([cls(c["n"]) if c else -1 for c in cues])
        for name, src in (("previous wearer class", prev), ("heard cue class", cc)):
            print(f"\nrows: {name}; columns: next wearer class ({' '.join(LABELS)}); diagonal share")
            for i in range(K):
                row = [int(((src == i) & (y == j)).sum()) for j in range(K)]
                tot = sum(row)
                print(f"  {LABELS[i]:>4s} " + " ".join(f"{x:4d}" for x in row) +
                      (f"   {row[i] / tot:.2f} of {tot}" if tot else ""))
        both = cc >= 0
        agree_prev = np.mean(prev[both] == y[both])
        agree_cue = np.mean(cc[both] == y[both])
        diff = both & (cc != prev)
        print(f"\nWith a heard cue ({both.sum()}): next = previous wearer class {agree_prev:.3f}, next = cue class {agree_cue:.3f}")
        print(f"Cue class differs from previous wearer class in {diff.sum()}: next = previous "
              f"{int((y[diff] == prev[diff]).sum())}, next = cue {int((y[diff] == cc[diff]).sum())}, neither "
              f"{int(((y[diff] != prev[diff]) & (y[diff] != cc[diff])).sum())}")
        gd = ll["M2"] - ll["M1"]
        print("\nTen opportunities where M2 lost most to M1 (S19A rows; header = 1):")
        for i in np.argsort(gd)[:10]:
            o, c = opps[i], cues[i]
            print(f"  {o['date']} {o['key'][1]} prev row {o['prev']['row']} ({o['prev']['n']} clicks) -> next row "
                  f"{o['cur']['row']} ({o['cur']['n']}); cue row {c['row'] if c else '-'} "
                  f"({c['n'] if c else '-'}); gain {gd[i]:+.3f} bits")


def reused(recs):
    od, _ = opportunities(recs, DEV)
    orr, excl = opportunities(recs, REUSED)
    st = plain_streams(recs)
    Xd, _ = design(od, st)
    Xr, _ = design(orr, st)
    yd, yr = np.array([o["y"] for o in od]), np.array([o["y"] for o in orr])
    dr = np.array([o["date"] for o in orr])
    ll = {m: ll_bits(fit(Xd[m], yd), Xr[m], yr) for m in ("M0", "M1", "M2", "P")}
    print("\n== secondary: fitted on all development dates, scored once on reused dates (not confirmation) ==")
    print(f"opportunities {len(orr)}; excluded overlapping/zero {excl['nonpos']}, > {MAXGAP:.0f} s {excl['toolong']}"
          + (f", disputed credit {excl['disputed']}" if "disputed" in excl else ""))
    for k, a, b in (("primary M2-M1", "M2", "M1"), ("omnibus M2-M0", "M2", "M0"), ("placebo P-M1", "P", "M1")):
        dg = per_date(ll[a] - ll[b], dr)
        v = np.array(list(dg.values()))
        print(f"{k:14s} mean over {len(v)} dates {v.mean():+.4f}, positive {(v > 0).sum()}/{len(v)}: " +
              ", ".join(f"{d} ({int((dr == d).sum())}) {x:+.4f}" for d, x in dg.items()))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("retag")
    ap.add_argument("--nulls", type=int, default=0)
    ap.add_argument("--seed", type=int, default=896)
    ap.add_argument("--details", action="store_true")
    ap.add_argument("--sensitivity", action="store_true")
    ap.add_argument("--reused", action="store_true")
    ap.add_argument("--lam", type=float, default=LAM, help="post hoc only; the frozen plan fixes 1")
    ap.add_argument("--drop-disputed", action="store_true",
                    help="post hoc only: drop targets credited Focal = 1 on two tags of one date")
    a = ap.parse_args()
    globals()["LAM"] = a.lam
    globals()["DROP_DISPUTED"] = a.drop_disputed
    if a.lam != 1.0:
        print(f"POST HOC: L2 penalty {a.lam} (frozen value 1)")
    recs = read(a.retag)
    mark_disputed(recs)
    if a.drop_disputed:
        print("POST HOC: targets with a disputed wearer credit removed")
    run(recs, a.nulls, a.seed, a.details)
    if a.sensitivity:
        run(recs, 0, a.seed, False, sensitive=True)
    if a.reused:
        reused(recs)


if __name__ == "__main__":
    main()
