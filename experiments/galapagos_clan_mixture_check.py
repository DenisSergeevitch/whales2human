"""Independent check for T-203 (galapagos_clan_mixture.py). Second implementation.

Does NOT import galapagos_clan_mixture.py or closing.py. Re-parses S02 GAL and S03,
asserts the clan sizes, and re-fits the multinomial clan mixture with a separately
written EM (different initialization and convergence test), then prints the weights,
TV distance, chi-square and verdict for comparison with the analysis. Same analyst,
same data: a calculation check, not replication.

Usage:
    python3 -I experiments/galapagos_clan_mixture_check.py \
        --pacific "$D/S02/pacific_coda_data.csv" --galapagos "$D/S03/codasp.galapagos.20260423.csv"
"""
import argparse
import csv
import hashlib
from pathlib import Path

PAC = "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"
GAL = "7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d"
CLANS = ["REG", "PO", "PALI", "SH", "SI", "FP", "RI"]
K = 30
SIZES = {"REG": 3813, "PO": 1865, "PALI": 1860, "SH": 1135,
         "SI": 903, "FP": 659, "RI": 418}


def length(row):
    g = [float(v or 0) for k, v in row.items() if k.startswith("ICI")]
    while g and g[-1] == 0:
        g.pop()
    return len(g) + 1


def parse(path, sha, gal_only):
    if hashlib.sha256(path.read_bytes()).hexdigest() != sha:
        raise ValueError("SHA-256 mismatch")
    out = []
    with path.open(encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            if gal_only and row.get("loc") != "GAL":
                continue
            n = length(row)
            if n >= 1:
                out.append((row.get("clan_name"), min(n, K)))
    return out


def pmf(counts):
    t = sum(counts)
    return [c / t for c in counts]


def em(P, obs):
    # Separate implementation: start from the empirical best single clan, use a
    # relative-change convergence test, and accumulate responsibilities per bin.
    m = len(P)
    N = sum(obs)
    # initialize near the best single clan but with strictly positive weight on
    # every component (zero weights are degenerate for EM: responsibility ∝ w_c).
    best = min(range(m), key=lambda c: sum(abs(P[c][k] - obs[k] / N) for k in range(K)))
    w = [0.5 / (m - 1)] * m
    w[best] = 0.5
    prev = None
    for _ in range(20000):
        mix = [sum(w[c] * P[c][k] for c in range(m)) for k in range(K)]
        acc = [0.0] * m
        for k in range(K):
            if obs[k] == 0 or mix[k] == 0:
                continue
            share = obs[k] / mix[k]
            for c in range(m):
                acc[c] += w[c] * P[c][k] * share
        w = [a / N for a in acc]
        if prev is not None and max(abs(w[c] - prev[c]) for c in range(m)) < 1e-7:
            break
        prev = w[:]
    return w


def mixpmf(P, w):
    return [sum(w[c] * P[c][k] for c in range(len(P))) for k in range(K)]


def tv(pmf, obs):
    N = sum(obs)
    return 0.5 * sum(abs(pmf[k] - obs[k] / N) for k in range(K))


def chisq(pmf, obs):
    N = sum(obs)
    e = [N * pmf[k] for k in range(K)]
    s = 0.0
    po = pe = 0.0
    for k in range(K):
        if e[k] >= 1:
            s += (obs[k] - e[k]) ** 2 / e[k]
        else:
            po += obs[k]; pe += e[k]
    if pe > 0:
        s += (po - pe) ** 2 / pe
    return s


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--pacific", required=True)
    ap.add_argument("--galapagos", required=True)
    args = ap.parse_args()
    s02 = parse(Path(args.pacific), PAC, True)
    s03 = parse(Path(args.galapagos), GAL, False)
    fails = []

    def check(label, got, want):
        ok = got == want
        print(f"  [{'PASS' if ok else 'FAIL'}] {label}: got {got}, want {want}")
        if not ok:
            fails.append(label)

    cc = {c: [0] * K for c in CLANS}
    for clan, n in s02:
        if clan in cc:
            cc[clan][n - 1] += 1
    print("Clan sizes:")
    for c in CLANS:
        check(f"{c} n", sum(cc[c]), SIZES[c])
    obs = [0] * K
    for clan, n in s03:
        obs[n - 1] += 1
    check("S03 n", sum(obs), 687)

    P = [pmf(cc[c]) for c in CLANS]
    w = em(P, obs)
    pm = mixpmf(P, w)
    t = tv(pm, obs)
    chi = chisq(pm, obs)
    print("Independent mixture fit:")
    for c, wc in sorted(zip(CLANS, w), key=lambda x: -x[1]):
        print(f"  {c:5} {wc:.4f}")
    print(f"  TV={t:.5f} chi-square={chi:.3f}")
    if t <= 0.05:
        v = "clan mix sufficient (TV<=0.05; confirm p>=0.05 from analysis)"
    elif t > 0.10:
        v = "clan mix insufficient"
    else:
        v = "inconclusive"
    print(f"  TV-based verdict: {v}")

    if fails:
        print(f"\nFAIL: {len(fails)} size checks disagreed: {fails}")
        raise SystemExit(1)
    print("\nOK: independent sizes match; compare TV/weights/verdict with the analysis.")


if __name__ == "__main__":
    main()
