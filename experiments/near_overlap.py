"""Are near-coincident other codas echoes or mislabelled wearer codas? Implements near-overlap-plan.md.

    python3 -I experiments/near_overlap.py "$D/S19A/dswp-2014-2016-retagged-maor-2025.csv"
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import ipi_roles as ir  # noqa: E402
import reply_direction as rd  # noqa: E402


def fisher_greater(a, b, c, d):
    """One-sided p that the first row's share exceeds the second's (hypergeometric upper tail)."""
    n1, n2, k = a + b, c + d, a + c
    tot = math.comb(n1 + n2, k)
    return sum(math.comb(n1, x) * math.comb(n2, k - x) for x in range(a, min(n1, k) + 1)) / tot


def main(path):
    rows = ir.load(path)
    links, _ = ir.link(rows)
    doubled = {v["line"] for _, a, b, _ in links if a["focal"] and b["focal"] for v in (a, b)}
    sig = {t: v[0] for t, v in ir.signatures([r for r in rows if r["line"] not in doubled]).items()}
    tags = {}
    for r in rows:
        tags.setdefault(r["tag"], []).append(r)
    near, far = [], []
    for tag, rs in tags.items():
        if tag not in sig:
            continue
        F = sig[tag]
        W = [r for r in rs if r["focal"] and r["line"] not in doubled and r["ipi"] is not None and abs(r["ipi"] - F) <= 0.10]
        O = [r for r in rs if not r["focal"] and r["whale"] != "" and r["ipi"] is not None]
        for o in O:
            dists = [(abs(o["t"] - w["t"]), w) for w in W]
            d, w = min(dists, key=lambda x: x[0]) if dists else (1e9, None)
            same = abs(o["ipi"] - F) <= 0.10
            if d <= 0.5:
                copy = w is not None and o["n"] == w["n"] and all(abs(x - y) < 0.002 for x, y in zip(o["gaps"], w["gaps"]))
                near.append({"tag": tag, "same": same, "copy": copy, "lag": d, "o": o, "w": w})
            else:
                far.append({"tag": tag, "same": same})
    a = sum(x["same"] for x in near); b = len(near) - a
    c = sum(x["same"] for x in far); d = len(far) - c
    p = fisher_greater(a, b, c, d)
    sn, sf = a / len(near), c / len(far)
    cp = sum(x["copy"] for x in near)
    print(f"Near O codas (start within 0.5 s of a wearer start): {len(near)}; same voice {a} ({100 * sn:.1f}%)")
    print(f"Far O codas: {len(far)}; same voice {c} ({100 * sf:.1f}%)")
    print(f"Ratio {sn / sf if sf else float('inf'):.2f}, Fisher one-sided p {p:.4g}")
    print(f"Near codas copying their wearer coda's gaps (same clicks, every gap within 2 ms): {cp} ({100 * cp / len(near):.1f}%)")
    print(f"  of which within 0.1 s: {sum(x['copy'] for x in near if x['lag'] <= 0.1)} of {sum(x['lag'] <= 0.1 for x in near)}")
    # Descriptive tolerance replay (requested in review): same rule with wider gap tolerances
    for tol in (0.002, 0.005, 0.010, 0.020):
        k = sum(1 for x in near if x["w"] is not None and x["o"]["n"] == x["w"]["n"]
                and all(abs(a - b) < tol for a, b in zip(x["o"]["gaps"], x["w"]["gaps"])))
        print(f"  gap tolerance {tol * 1000:.0f} ms: {k} of {len(near)} near codas match their nearest wearer coda")
    if (sn >= 2 * sf and p < 0.05) or cp / len(near) >= 0.25:
        v = "ECHO/MISLABEL SUPPORTED"
    elif p >= 0.05 and cp / len(near) < 0.10:
        v = "REJECTED"
    else:
        v = "INCONCLUSIVE"
    print(f"Verdict: {v}")
    if v.startswith("ECHO"):
        drop = set()
        for tag, rs in tags.items():
            if tag not in sig:
                continue
            F = sig[tag]
            W = [r for r in rs if r["focal"] and r["line"] not in doubled and r["ipi"] is not None and abs(r["ipi"] - F) <= 0.10]
            for o in rs:
                if o["focal"] or o["ipi"] is None:
                    continue
                for w in W:
                    if abs(o["t"] - w["t"]) <= 0.5 and (abs(o["ipi"] - F) <= 0.10 or (o["n"] == w["n"] and all(abs(x - y) < 0.002 for x, y in zip(o["gaps"], w["gaps"])))):
                        drop.add((tag, round(o["t"], 4)))
        t, _, _ = rd.prepare(path)
        t = {k: [c for c in v if not (c["spk"] == "O" and (k, round(c["s"], 4)) in drop)] for k, v in t.items()}
        rd.analyse(t, f"Sensitivity: #124 without {len(drop)} same-voice or gap-copy near codas")


if __name__ == "__main__":
    main(sys.argv[1])
