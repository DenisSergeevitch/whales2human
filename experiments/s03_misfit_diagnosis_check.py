"""Independent check for T-229 (s03_misfit_diagnosis.py). Second implementation.

Does NOT import s03_misfit_diagnosis.py or closing.py. Re-parses S02 GAL and S03,
asserts the vowel counts, and re-fits the clan mixture per subset with a separately
written EM (different initialization), then asserts the subset TVs. Same analyst,
same data: a calculation check, not replication.

Usage:
    python3 -I experiments/s03_misfit_diagnosis_check.py \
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
                out.append((row.get("clan_name"), row.get("autovbycoda"), min(n, K)))
    return out


def em(P, obs):
    m = len(P)
    N = sum(obs)
    # non-degenerate spread initialization (different from uniform in analysis)
    w = [0.5 / (m - 1)] * m
    w[0] = 0.5
    prev = None
    for _ in range(5000):
        mix = [sum(w[c] * P[c][k] for c in range(m)) for k in range(K)]
        acc = [0.0] * m
        for k in range(K):
            if obs[k] and mix[k] > 0:
                share = obs[k] / mix[k]
                for c in range(m):
                    acc[c] += w[c] * P[c][k] * share
        w = [a / N for a in acc]
        if prev is not None and max(abs(w[c] - prev[c]) for c in range(m)) < 1e-8:
            break
        prev = w[:]
    return w


def tv(P, w, obs):
    N = sum(obs)
    mix = [sum(w[c] * P[c][k] for c in range(len(P))) for k in range(K)]
    return 0.5 * sum(abs(mix[k] - obs[k] / N) for k in range(K))


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--pacific", required=True)
    ap.add_argument("--galapagos", required=True)
    args = ap.parse_args()
    s02 = parse(Path(args.pacific), PAC, True)
    s03 = parse(Path(args.galapagos), GAL, False)
    fails = []

    def check(label, got, want):
        ok = got == want if isinstance(want, int) else abs(got - want) < 2e-3
        print(f"  [{'PASS' if ok else 'FAIL'}] {label}: got {got}, want {want}")
        if not ok:
            fails.append(label)

    from collections import Counter
    vc = Counter(it[1] for it in s03)
    print("Vowel counts:")
    check("a", vc["a"], 136); check("i", vc["i"], 238); check("?", vc["?"], 313)

    cc = {c: [0] * K for c in CLANS}
    for clan, vowel, n in s02:
        if clan in cc:
            cc[clan][n - 1] += 1
    P = [[x / sum(cc[c]) for x in cc[c]] for c in CLANS]

    subsets = {"all": lambda it: True, "a/i": lambda it: it[1] in ("a", "i"),
               "?": lambda it: it[1] == "?", "a": lambda it: it[1] == "a",
               "i": lambda it: it[1] == "i"}
    expect_tv = {"all": 0.1408, "a/i": 0.1790, "?": 0.1103, "a": 0.2436, "i": 0.1479}
    expect_n = {"all": 687, "a/i": 374, "?": 313, "a": 136, "i": 238}
    print("Subset fits:")
    for name, filt in subsets.items():
        obs = [0] * K
        for it in s03:
            if filt(it):
                obs[it[2] - 1] += 1
        check(f"{name} n", sum(obs), expect_n[name])
        w = em(P, obs)
        check(f"{name} TV", tv(P, w, obs), expect_tv[name])

    if fails:
        print(f"\nFAIL: {len(fails)} checks disagreed: {fails}")
        raise SystemExit(1)
    print("\nOK: independent recount agrees on every decisive count.")


if __name__ == "__main__":
    main()
