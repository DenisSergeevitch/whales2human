"""POST HOC, 2026-12-26: does the hear-med miss belong to the rule or to rhythm and tempo?

Not in the plan. Written after an independent review reported that other simple rules clear the
plan's lines on this split; every result of hear_med.py was known. It cannot replace the planned
verdict. Exclusions, split, library (>= 20 training codas) and features (ICI_i/D and log D) are
those of hear_med.py. Only the way a coda is compared with the training codas changes:
  mean, pooled SD   the planned rule (scored by hear_med.py's own functions)
  mean, own SD      each type's own SD per feature, no correlations
  pooled cov        one full covariance for all types of a click count
  own cov           each type's own full covariance
  1-NN, 5-NN        nearest training codas, features scaled by the planned pooled SD
Equal priors throughout. Full covariances leave out the last rhythm feature, because the rhythm
features of a coda sum to 1. A coda whose label is not in the library counts as wrong.
Prints counts only, no source rows.
Usage: python3 -I experiments/hear_med_rules.py --codas PATH/mediterranean_codas.csv
"""
import argparse
import hashlib
import math
import os
import sys
from collections import Counter, defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402
import hear_med as H  # noqa: E402

SHA = "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71"
RULES = ["mean, pooled SD", "mean, own SD", "pooled cov", "own cov", "1-NN", "5-NN"]


def vec(r, mode, cov):
    if mode == "abs":
        return list(r["icis"])
    d = sum(r["icis"])
    rh = [x / d for x in r["icis"]]
    if cov:
        rh = rh[:-1]
    return rh + [math.log(d)] if mode == "full" else rh


def gauss(x, mean, cov):
    """Squared Mahalanobis distance plus log determinant, one row per test coda."""
    sign, logdet = np.linalg.slogdet(cov)
    if sign <= 0:
        raise ValueError("singular covariance")
    d = x - mean
    return np.einsum("ij,ij->i", d @ np.linalg.inv(cov), d) + logdet


def predict(train, test, rule, mode="full", scale="within"):
    if rule == "mean, pooled SD" and mode != "abs":
        m = H.fit(train, mode)
        return [H.assign(m, r)[0] for r in test]
    m = H.fit(train, "full")
    out = [None] * len(test)
    use_cov = rule in ("pooled cov", "own cov")
    for n in sorted(set(m["nof"].values())):
        types = sorted(t for t in m["lib"] if m["nof"][t] == n)
        ii = [i for i, r in enumerate(test) if r["n"] == n]
        if not ii:
            continue
        x = np.array([vec(test[i], mode, use_cov) for i in ii])
        rows = {t: np.array([vec(r, mode, use_cov) for r in train if r["label"] == t and r["n"] == n])
                for t in types}
        mean = {t: v.mean(0) for t, v in rows.items()}
        resid = np.vstack([rows[t] - mean[t] for t in types])
        df = len(resid) - len(types)
        if rule in ("1-NN", "5-NN"):
            raw = np.vstack([rows[t] for t in types])
            sd = {"within": np.sqrt((resid ** 2).sum(0) / df), "total": raw.std(0, ddof=1),
                  "none": np.ones(raw.shape[1])}[scale]
            pts = raw / sd
            lab = [t for t in types for _ in range(len(rows[t]))]
            k = int(rule[0])
            for i, v in zip(ii, x / sd):
                near = np.argsort(((pts - v) ** 2).sum(1), kind="stable")[:k]
                votes = Counter(lab[j] for j in near)
                top = max(votes.values())
                out[i] = next(lab[j] for j in near if votes[lab[j]] == top)
            continue
        if rule == "mean, pooled SD":
            c = np.diag((resid ** 2).sum(0) / df)
            covs = {t: c for t in types}
        elif rule == "mean, own SD":
            covs = {t: np.diag(rows[t].var(0, ddof=1)) for t in types}
        elif rule == "pooled cov":
            c = resid.T @ resid / df
            covs = {t: c for t in types}
        else:
            covs = {t: np.atleast_2d(np.cov(rows[t], rowvar=False)) for t in types}
        score = np.stack([gauss(x, mean[t], covs[t]) for t in types], 1)
        for i, j in zip(ii, score.argmin(1)):
            out[i] = types[j]
    return out


def hits(pred, test):
    return [int(p == r["label"]) for p, r in zip(pred, test)]


def share(h, keep=None):
    h = h if keep is None else [a for a, k in zip(h, keep) if k]
    return "%d/%d = %.4f" % (sum(h), len(h), sum(h) / len(h))


def lines(test, hf, hr, hc):
    """The plan's P1-P4 applied to another rule. P3 is applicable on this library (output.txt)."""
    n = len(test)
    acc = sum(hf) / n
    lo, hi = H.boot(test, hf)
    g2, l2 = (sum(hf) - sum(hc)) / n, H.boot_diff(test, hf, hc)[0]
    g3, l3 = (sum(hf) - sum(hr)) / n, H.boot_diff(test, hf, hr)[0]
    per = defaultdict(list)
    for r, h in zip(test, hf):
        per[(r["loc"], r["date"])].append(h)
    big = [sum(v) / len(v) for v in per.values() if len(v) >= 30]
    low = sum(v < 0.80 for v in big)
    drop = [(sum(hf) - sum(v)) / (n - len(v)) for v in per.values()]
    ok = (acc >= 0.90 and lo >= 0.85, g2 >= 0.10 and l2 > 0, g3 >= 0.02 and l3 > 0, low == 0)
    print("  all test codas %s [%.4f, %.4f]; leaving out any one date %.4f-%.4f" % (
        share(hf), lo, hi, min(drop), max(drop)))
    print("  over click count %+.4f (lower %+.4f); tempo adds %+.4f (lower %+.4f)" % (g2, l2, g3, l3))
    print("  dates with >= 30 codas below 0.80: %d of %d, lowest %.4f" % (low, len(big), min(big)))
    print("  plan's lines: " + "  ".join("P%d %s" % (i + 1, "pass" if a else "fail") for i, a in enumerate(ok)))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--codas", required=True)
    path = ap.parse_args().codas
    with open(path, "rb") as f:
        if hashlib.sha256(f.read()).hexdigest() != SHA:
            sys.exit("input is not the S782M file named in the plan")
    rows, _, _ = H.load(path)
    train = [r for r in rows if r["year"] <= 2009]
    test = [r for r in rows if r["year"] >= 2013]
    m = H.fit(train, "full")
    inlib = [r["label"] in m["lib"] for r in test]
    hc = hits([m["base"].get(r["n"]) for r in test], test)
    print("POST HOC. Same exclusions, split, library and features as the plan; other rules.")
    print("train %d, test %d, test codas with a library label %d" % (len(train), len(test), sum(inlib)))
    pat = {(r["n"], tuple(r["icis"])) for r in train}
    print("test codas whose exact intervals also occur in training: %d" % sum(
        (r["n"], tuple(r["icis"])) in pat for r in test))

    print("\n== A. Later visits, trained on 2003-2009 ==")
    preds = {}
    for rule in RULES:
        p = preds[rule] = predict(train, test, rule)
        h = hits(p, test)
        print(rule)
        lines(test, h, hits(predict(train, test, rule, "rhythm"), test), hc)
        print("  library labels %s; four clicks %s; BAL %s; HEL %s" % (
            share(h, inlib), share(h, [r["n"] == 4 for r in test]),
            share(h, [r["loc"] == "BAL" for r in test]), share(h, [r["loc"] == "HEL" for r in test])))
        c = Counter((r["label"], q) for r, q in zip(test, p))
        print("  43->46 %d, 43->42 %d, 46->43 %d; codamax < 0.90 %s; codamax >= 0.90 %s" % (
            c["43", "46"], c["43", "42"], c["46", "43"],
            share(h, [r["cmax"] < 0.90 for r in test]), share(h, [r["cmax"] >= 0.90 for r in test])))

    print("\n== B. Training years only: each 2003-2009 area-date scored from the other dates ==")
    dates = sorted({(r["loc"], r["date"]) for r in train})
    for rule in RULES:
        ok = 0
        for k in dates:
            held = [r for r in train if (r["loc"], r["date"]) == k]
            ok += sum(hits(predict([r for r in train if (r["loc"], r["date"]) != k], held, rule), held))
        print("%-16s %d/%d = %.4f" % (rule, ok, len(train), ok / len(train)))

    print("\n== C. Spread of the four-click library types, training codas (SD) ==")
    print("type    n  ICI1/D  ICI2/D  ICI3/D  log D")
    for t in sorted(t for t in m["lib"] if m["nof"][t] == 4):
        v = np.array([vec(r, "full", False) for r in train if r["label"] == t])
        print("%-5s %4d  %.3f   %.3f   %.3f   %.3f" % ((t, len(v)) + tuple(v.std(0, ddof=1))))
    print("pooled      " + "   ".join("%.3f" % s for s in m["scale"][4]))

    print("\n== D. Absolute intervals instead of rhythm and tempo, later visits ==")
    for rule in RULES:
        print("%-16s %s" % (rule, share(hits(predict(train, test, rule, "abs"), test))))

    print("\n== E. Nearest neighbours under other feature scalings, later visits ==")
    for rule in ("1-NN", "5-NN"):
        for sc, name in (("within", "pooled within-type SD (used above)"), ("total", "SD of all codas"),
                         ("none", "no scaling")):
            print("%s, %s: %s" % (rule, name, share(hits(predict(train, test, rule, "full", sc), test))))

    print("\n== F. One area to the other, all years ==")
    for a, b in (("BAL", "HEL"), ("HEL", "BAL")):
        tr, te = [r for r in rows if r["loc"] == a], [r for r in rows if r["loc"] == b]
        lib = H.fit(tr, "full")["lib"]
        for rule in RULES:
            h = hits(predict(tr, te, rule), te)
            print("%s -> %s  %-16s library labels %s; all codas %s" % (
                a, b, rule, share(h, [r["label"] in lib for r in te]), share(h)))


if __name__ == "__main__":
    main()
