"""Leave-one-excerpt-out clock residual as a label-free caller rule (S19A).

Plan: experiments/hear-who-residual-plan.md
Usage: python3 -I experiments/hear_who_residual.py RETAG_CSV OUT_TXT [EXCERPTS_TSV]
"""
import csv
import hashlib
import math
import sys
from collections import Counter, defaultdict

import numpy as np

SHA = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
HEB = {"מרץ": "03", "מאי": "05"}
TAUS = [0.5, 1.0, 1.5, 2.0, 3.0, 4.0, 6.0]
DEV = ("sw090a", "sw090b")
OUT = []


def say(*a):
    s = " ".join(str(x) for x in a)
    print(s)
    OUT.append(s)


def norm_date(s):
    p = s.split("-")
    return "%s-%s-%s" % (p[0], HEB.get(p[1], p[1]), p[2])


def load(path):
    h = hashlib.sha256(open(path, "rb").read()).hexdigest()
    if h != SHA:
        sys.exit("SHA-256 mismatch: %s" % h)
    rows = []
    with open(path, newline="", encoding="utf-8") as f:
        for k, r in enumerate(csv.DictReader(f)):
            n = int(float(r["nClicks"]))
            ici = [float(r["ICI%d" % i]) for i in range(1, min(n, 41))] if n >= 2 else []
            rows.append(dict(line=k + 2, tag=r["Tag"], date=norm_date(r["Date"]),
                             t=float(r["TsTo"]), n=n, ici=ici, rec=r["REC"],
                             focal=int(float(r["Focal"])) if r["Focal"].strip() else None))
    return rows


def match(rows):
    by = defaultdict(list)
    for r in rows:
        by[(r["date"], r["tag"])].append(r)
    dates = defaultdict(set)
    for d, t in by:
        dates[d].add(t)
    pairs = {}
    for d in sorted(dates):
        tags = sorted(dates[d])
        for i in range(len(tags)):
            for j in range(i + 1, len(tags)):
                X, Y = tags[i], tags[j]
                cand = []
                for a in by[(d, X)]:
                    if a["n"] < 3:
                        continue
                    for b in by[(d, Y)]:
                        if b["n"] != a["n"]:
                            continue
                        md = max(abs(p - q) for p, q in zip(a["ici"], b["ici"]))
                        if md <= 0.002:
                            cand.append((md, a["t"] - b["t"], a, b))
                if not cand:
                    continue
                bins = Counter(math.floor(c[1]) for c in cand)
                top = max(bins.values())
                bmode = min(k for k, v in bins.items() if v == top)
                centre = float(np.median([c[1] for c in cand if math.floor(c[1]) == bmode]))
                kept = [c for c in cand if abs(c[1] - centre) <= 5.0]
                kept.sort(key=lambda c: (c[0], abs(c[1] - centre), c[2]["line"], c[3]["line"]))
                ua, ub, out = set(), set(), []
                for md, o, a, b in kept:
                    if a["line"] in ua or b["line"] in ub:
                        continue
                    ua.add(a["line"]); ub.add(b["line"])
                    cred = {(1, 0): "X", (0, 1): "Y", (1, 1): "double", (0, 0): "neither"}.get(
                        (a["focal"], b["focal"]), "unknown")
                    out.append(dict(date=d, X=X, Y=Y, lx=a["line"], ly=b["line"], t=a["t"], o=o,
                                    e=(a["rec"], b["rec"]), cred=cred))
                pairs[(X, Y)] = sorted(out, key=lambda m: m["t"])
    return pairs


def loo_ols(ms):
    """Residual (ms) of each coda from an OLS line fitted on other excerpt pairs."""
    exc = sorted(set(m["e"] for m in ms))
    for m in ms:
        oth = [q for q in ms if q["e"] != m["e"]]
        ne = len(set(q["e"] for q in oth))
        if ne < 2 or len(oth) < 5:
            m["r"] = None
            continue
        t = np.array([q["t"] for q in oth]); o = np.array([q["o"] for q in oth])
        tc = t.mean()
        b = np.sum((t - tc) * (o - o.mean())) / np.sum((t - tc) ** 2)
        a = o.mean() - b * tc
        m["pred"] = a + b * m["t"]
        m["r"] = (m["o"] - m["pred"]) * 1000.0
    return exc


def loo_interp(ms):
    """S1: interpolate between medians of nearest other excerpt pairs."""
    med = {}
    for e in set(m["e"] for m in ms):
        g = [q for q in ms if q["e"] == e]
        med[e] = (float(np.median([q["t"] for q in g])), float(np.median([q["o"] for q in g])))
    for m in ms:
        pts = sorted(v for e, v in med.items() if e != m["e"])
        if len(pts) < 2:
            m["r1"] = None
            continue
        before = [p for p in pts if p[0] <= m["t"]]
        after = [p for p in pts if p[0] > m["t"]]
        if before and after:
            (t0, o0), (t1, o1) = before[-1], after[0]
            pred = o0 + (o1 - o0) * (m["t"] - t0) / (t1 - t0)
        elif before:
            pred = before[-1][1]
        else:
            pred = after[0][1]
        m["r1"] = (m["o"] - pred) * 1000.0


def call(r, tau):
    if r is None:
        return None
    if r <= -tau:
        return "X"
    if r >= tau:
        return "Y"
    return "abstain"


def score(ms, tau, key="r"):
    dec = [m for m in ms if m["cred"] in ("X", "Y") and call(m[key], tau) in ("X", "Y")]
    agree = sum(call(m[key], tau) == m["cred"] for m in dec)
    return dec, agree


def wilson(k, n, z=1.96):
    if n == 0:
        return (float("nan"), float("nan"))
    p = k / n
    den = 1 + z * z / n
    c = (p + z * z / (2 * n)) / den
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return (c - h, c + h)


def by_excerpt(dec, tau, key="r"):
    g = defaultdict(lambda: [0, 0])
    for m in dec:
        k = (m["X"], m["Y"], m["e"])
        g[k][0] += call(m[key], tau) == m["cred"]
        g[k][1] += 1
    return g


def boot(dec, tau, key="r", n=2000, seed=1):
    g = by_excerpt(dec, tau, key)
    ks = sorted(g)
    rng = np.random.default_rng(seed)
    a = np.array([g[k][0] for k in ks]); t = np.array([g[k][1] for k in ks])
    vals = []
    for _ in range(n):
        idx = rng.integers(0, len(ks), len(ks))
        vals.append(a[idx].sum() / t[idx].sum())
    return float(np.percentile(vals, 2.5)), float(np.percentile(vals, 97.5))


def flip_null(ms_list, tau, n=2000, seed=2):
    """C3: flip the sign of each excerpt's residuals at random."""
    rng = np.random.default_rng(seed)
    dec_all = [m for m in ms_list if m["cred"] in ("X", "Y") and m["r"] is not None]
    keys = sorted(set((m["X"], m["Y"], m["e"]) for m in dec_all))
    idx = {k: i for i, k in enumerate(keys)}
    obs_dec, obs_agree = score(dec_all, tau)
    obs = obs_agree / len(obs_dec) if obs_dec else float("nan")
    ge = 0
    for _ in range(n):
        s = rng.choice([-1.0, 1.0], len(keys))
        d = a = 0
        for m in dec_all:
            c = call(m["r"] * s[idx[(m["X"], m["Y"], m["e"])]], tau)
            if c in ("X", "Y"):
                d += 1
                a += c == m["cred"]
        if d and a / d >= obs - 1e-12:
            ge += 1
    return obs, (ge + 1) / (n + 1)


def report(name, ms, tau, key="r"):
    dec, agree = score(ms, tau, key)
    n = len(dec)
    dates = Counter(m["date"] for m in dec)
    g = by_excerpt(dec, tau, key)
    maj = sum(1 for v in g.values() if 2 * v[0] > v[1])
    mis = sum(1 for v in g.values() if 2 * v[0] < v[1])
    tie = len(g) - maj - mis
    lo, hi = wilson(agree, n)
    say("%s: tau %.1f ms, decided single-credited %d, agree %d (%.3f), Wilson %.3f-%.3f, excerpts %d (majority agree %d, disagree %d, tie %d), dates %s"
        % (name, tau, n, agree, agree / n if n else float("nan"), lo, hi, len(g), maj, mis, tie, dict(dates)))
    return dec, agree, g, maj, mis, tie, dates


def main():
    rows = load(sys.argv[1])
    pairs = match(rows)
    say("Input SHA-256 OK; rows", len(rows))
    say("== Matches per tag pair (X, Y), excerpt pairs, credits ==")
    for (X, Y), ms in pairs.items():
        c = Counter(m["cred"] for m in ms)
        say(ms[0]["date"], X, Y, "matched", len(ms), "excerpt pairs", len(set(m["e"] for m in ms)),
            "credits", dict(c))
    for ms in pairs.values():
        loo_ols(ms)
        loo_interp(ms)

    # --- tau on development pair only ---
    dev = pairs[DEV]
    say("== Development 090a/b: tau grid (agreement with single credits) ==")
    chosen = None
    grid = []
    for tau in TAUS:
        dec, agree = score(dev, tau)
        grid.append((tau, len(dec), agree))
        say("tau %.1f: decided %d agree %d rate %s" % (tau, len(dec), agree,
            "%.3f" % (agree / len(dec)) if dec else "nan"))
    ok = [g for g in grid if g[1] >= 20 and g[2] / g[1] >= 0.90]
    if ok:
        chosen = ok[0][0]
        how = "smallest tau with >=0.90 on >=20"
    else:
        el = [g for g in grid if g[1] >= 20]
        if el:
            best = max(g[2] / g[1] for g in el)
            chosen = min(g[0] for g in el if abs(g[2] / g[1] - best) < 1e-12)
            how = "no tau reached 0.90; highest agreement among >=20 decided"
        else:
            chosen = 2.0
            how = "no tau had 20 decided; fallback 2 ms"
    say("FROZEN tau = %.1f ms (%s)" % (chosen, how))
    report("DEV 090a/b", dev, chosen)

    # --- held out ---
    held_pairs = [k for k in pairs if k != DEV and len(set(m["e"] for m in pairs[k])) >= 3]
    say("== Held-out pairs (>=3 excerpt pairs):", held_pairs, "==")
    held = [m for k in held_pairs for m in pairs[k]]
    for k in held_pairs:
        nd = sum(1 for m in pairs[k] if m["r"] is None)
        say(k, "codas without a clock (abstain):", nd)
        report("  pair %s/%s" % k, pairs[k], chosen)
    dec, agree, g, maj, mis, tie, dates = report("HELD-OUT pooled", held, chosen)
    n = len(dec)
    blo, bhi = boot(dec, chosen) if n else (float("nan"), float("nan"))
    say("excerpt bootstrap 95%%: %.3f-%.3f" % (blo, bhi))
    # C1 base rate
    if n:
        maj_lab = Counter(m["cred"] for m in dec).most_common(1)[0]
        say("C1 constant rule 'always %s' on the same decided codas: %d/%d = %.3f"
            % (maj_lab[0], maj_lab[1], n, maj_lab[1] / n))
        per_pair_base = 0
        for k in held_pairs:
            dk = [m for m in dec if (m["X"], m["Y"]) == k]
            if dk:
                per_pair_base += Counter(m["cred"] for m in dk).most_common(1)[0][1]
        say("C1b per-pair majority credit on the same decided codas: %d/%d = %.3f" % (per_pair_base, n, per_pair_base / n))
    obs, p = flip_null(held, chosen)
    say("C3 excerpt sign-flip null: observed %.3f, one-sided p = %.4f (2000 draws, seed 2)" % (obs, p))
    # C2 within vs between SD
    for k in [DEV] + held_pairs:
        ms = [m for m in pairs[k] if m["r"] is not None]
        if not ms:
            continue
        ex = defaultdict(list)
        for m in ms:
            ex[m["e"]].append(m["r"])
        within = [x - np.mean(v) for v in ex.values() for x in v]
        means = [np.mean(v) for v in ex.values()]
        say("C2 %s/%s: within-excerpt residual SD %.2f ms (n %d), SD of excerpt mean residuals %.2f ms (%d excerpts)"
            % (k[0], k[1], float(np.std(within)), len(within), float(np.std(means)), len(means)))

    # decision
    ndates5 = sum(1 for v in dates.values() if v >= 5)
    rate = agree / n if n else float("nan")
    exc_share = maj / (maj + mis) if (maj + mis) else float("nan")
    if n >= 30 and len(g) >= 6 and ndates5 >= 2 and rate >= 0.85 and blo >= 0.60 and exc_share >= 0.75:
        verdict = "HOLDS"
    elif n >= 30 and rate <= 0.60:
        verdict = "FAILS"
    else:
        verdict = "INCONCLUSIVE"
    say("H1 gates: decided %d (>=30), excerpts %d (>=6), dates with >=5 %d (>=2), agreement %.3f (>=0.85), boot lower %.3f (>=0.60), excerpt-majority share %.3f (>=0.75)"
        % (n, len(g), ndates5, rate, blo, exc_share))
    say("VERDICT H1:", verdict)

    # sensitivities
    say("== Sensitivities (not gates) ==")
    report("S1 interpolation clock, held-out", held, chosen, key="r1")
    report("S1 interpolation clock, dev", dev, chosen, key="r1")
    held2 = [m for m in held if m["date"] != "01-04-2015"]
    d2, a2, *_ = report("S2 held-out without 1 Apr 2015", held2, chosen)
    if d2:
        say("S2 excerpt bootstrap 95%%: %.3f-%.3f" % boot(d2, chosen))
    i = TAUS.index(chosen)
    for j in (i - 1, i + 1):
        if 0 <= j < len(TAUS):
            report("S3 tau %.1f held-out" % TAUS[j], held, TAUS[j])

    # D1 double and neither
    say("== D1: R on double- and neither-credited codas (tau %.1f) ==" % chosen)
    for k in [DEV] + held_pairs:
        for cr in ("double", "neither"):
            c = Counter(call(m["r"], chosen) for m in pairs[k] if m["cred"] == cr)
            say(k[0], k[1], cr, dict(c))

    # per-excerpt listing for held out
    say("== Held-out excerpt pairs: n, median residual ms, credits (X/Y/double/neither), R calls on singles ==")
    rows_out = []
    for k in [DEV] + held_pairs + [p for p in pairs if p != DEV and p not in held_pairs]:
        ms = pairs[k]
        for e in sorted(set(m["e"] for m in ms), key=lambda e: min(m["t"] for m in ms if m["e"] == e)):
            g2 = [m for m in ms if m["e"] == e]
            rr = [m["r"] for m in g2 if m["r"] is not None]
            c = Counter(m["cred"] for m in g2)
            calls = Counter((m["cred"], call(m["r"], chosen)) for m in g2 if m["cred"] in ("X", "Y"))
            medr = float(np.median(rr)) if rr else float("nan")
            sdr = float(np.std(rr)) if len(rr) > 1 else float("nan")
            tmed = float(np.median([m["t"] for m in g2]))
            pred = float(np.median([m["pred"] for m in g2 if "pred" in m])) if rr else float("nan")
            rows_out.append([g2[0]["date"], k[0], k[1], e[0], e[1], len(g2), "%.3f" % min(m["t"] for m in g2),
                             "%.4f" % float(np.median([m["o"] for m in g2])), "%.4f" % pred if rr else "",
                             "%.2f" % medr if rr else "", "%.2f" % sdr if len(rr) > 1 else "",
                             c.get("X", 0), c.get("Y", 0), c.get("double", 0), c.get("neither", 0)])
            if k in held_pairs or k == DEV:
                say(k[0], k[1], e[0], e[1], "n", len(g2), "t %.0f" % tmed, "medr", "%.2f" % medr,
                    "cred", dict(c), "calls", {"%s->%s" % kk: v for kk, v in calls.items()})
    if len(sys.argv) > 3:
        with open(sys.argv[3], "w", newline="") as f:
            w = csv.writer(f, delimiter="\t")
            w.writerow(["date", "tag_X", "tag_Y", "rec_X", "rec_Y", "n_matched", "first_TsTo_X",
                        "median_offset_s", "loo_pred_offset_s", "median_residual_ms", "sd_residual_ms",
                        "single_X", "single_Y", "double", "neither"])
            w.writerows(rows_out)
    with open(sys.argv[2], "w") as f:
        f.write("\n".join(OUT) + "\n")


if __name__ == "__main__":
    main()
