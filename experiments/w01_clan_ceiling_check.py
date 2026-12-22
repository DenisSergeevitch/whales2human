"""Independent check for T-193 (w01_clan_ceiling.py). Second implementation.

Does NOT import closing.py or w01_clan_ceiling.py. Re-parses S02 and re-derives the
W01 opening, trigger and launch matching (same clan, same date), then asserts the
pooled #184 guard, the #46 per-clan totals and the per-clan length decomposition.
Same analyst, same data: a calculation check, not replication.

Usage:
    python3 -I experiments/w01_clan_ceiling_check.py --pacific "$D/S02/pacific_coda_data.csv"
"""
import argparse
import csv
import hashlib
from collections import defaultdict
from pathlib import Path
from statistics import mean, median

HASH = "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"


def opening(g):
    q = g[:8]
    if len(q) < 8 or min(q) < .015 - 1e-8 or max(q[:2]) > .23 + 1e-7:
        return None
    k = 1 if q[1] > q[0] else 0
    pace = median(q[k + 1:k + 7] if q[k] >= .1 - 1e-10 else q[:6])
    return pace if .030 <= pace <= .060 else None


def calls(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != HASH:
        raise ValueError("SHA-256 mismatch")
    out = []
    with path.open(encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            g = [float(v or 0) for k, v in row.items() if k.startswith("ICI")]
            while g and g[-1] == 0:
                g.pop()
            if len(g) < 8:
                continue
            p = opening(g)
            if p is not None:
                out.append((row["clan_name"], row["date"], g, p))
    return out


def trigger(g):
    return next((i + 1 for i in range(7, len(g)) if g[i] >= .100), None)


def score(cs):
    """cs: list of (clan,date,gaps,pace). Returns per-clan totals + length split."""
    by = defaultdict(list)
    for clan, date, g, p in cs:
        by[clan, date].append((g, p))
    agg = defaultdict(lambda: {"tO": 0.0, "tE": 0.0, "tn": 0,
                               "lO": 0.0, "lE": 0.0, "ln": 0})
    for (clan, date), group in sorted(by.items()):
        for g, pace in group:
            k = trigger(g)
            if k is None:
                continue
            elapsed = sum(g[:k])
            peers = []
            for h, op in group:
                if len(h) < k or max(h[7:k]) >= .100:
                    continue
                dt = abs(sum(h[:k]) - elapsed)
                dp = abs(op - pace)
                if dt <= .100 and dp <= .010:
                    peers.append((dt + 4 * dp, len(h) - k))
            if not peers:
                continue
            near = sorted(peers, key=lambda x: x[0])[:3]
            obs = (len(g) - k) <= 2
            ref = mean(l <= 2 for _, l in near)
            a = agg[clan]
            if len(g) + 1 <= 11:
                a["tO"] += obs; a["tE"] += ref; a["tn"] += 1
            else:
                a["lO"] += obs; a["lE"] += ref; a["ln"] += 1
    return agg


def close(a, b, tol=1e-6):
    return abs(a - b) <= tol


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--pacific", required=True)
    args = ap.parse_args()
    cs = calls(Path(args.pacific))
    agg = score(cs)
    fails = []

    def check(label, got, want):
        ok = got == want if isinstance(want, int) else close(got, want)
        print(f"  [{'PASS' if ok else 'FAIL'}] {label}: got {got}, want {want}")
        if not ok:
            fails.append(label)

    # Pooled #184 guard.
    tO = sum(a["tO"] for a in agg.values()); tE = sum(a["tE"] for a in agg.values())
    tn = sum(a["tn"] for a in agg.values())
    lO = sum(a["lO"] for a in agg.values()); lE = sum(a["lE"] for a in agg.values())
    ln = sum(a["ln"] for a in agg.values())
    print("Pooled #184 guard:")
    check("matched n", tn + ln, 129); check("matched O", tO + lO, 123)
    check("matched E", tE + lE, 105.1666667)
    check("trivial O-E", tO - tE, 15.1666667); check("long O-E", lO - lE, 2.6666667)

    # #46 per-clan totals and length decomposition.
    expect = {
        "PALI": {"tn": 75, "tO": 75, "tE": 65.0, "ln": 9, "lO": 9, "lE": 9.0,
                 "tot_n": 84, "tot_O": 84, "tot_E": 74.0},
        "SH": {"tn": 8, "tO": 8, "tE": 4.8333333, "ln": 9, "lO": 5, "lE": 1.0,
               "tot_n": 17, "tot_O": 13, "tot_E": 5.8333333},
        "RI": {"tn": 17, "tO": 17, "tE": 16.0, "ln": 1, "lO": 0, "lE": 1.0,
               "tot_n": 18, "tot_O": 17, "tot_E": 17.0},
    }
    for clan, e in expect.items():
        a = agg[clan]
        print(f"{clan}:")
        check("trivial n", a["tn"], e["tn"]); check("trivial O", a["tO"], e["tO"])
        check("trivial E", a["tE"], e["tE"])
        check("long n", a["ln"], e["ln"]); check("long O", a["lO"], e["lO"])
        check("long E", a["lE"], e["lE"])
        check("#46 total n", a["tn"] + a["ln"], e["tot_n"])
        check("#46 total O", a["tO"] + a["lO"], e["tot_O"])
        check("#46 total E", a["tE"] + a["lE"], e["tot_E"])

    if fails:
        print(f"\nFAIL: {len(fails)} checks disagreed: {fails}")
        raise SystemExit(1)
    print("\nOK: independent recount agrees on every decisive count.")


if __name__ == "__main__":
    main()
