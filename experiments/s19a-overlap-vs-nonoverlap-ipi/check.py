#!/usr/bin/env python3
"""Pure-Python stdlib verifier for s19a-overlap-vs-nonoverlap-ipi (no numpy)."""

from __future__ import annotations

import argparse
import csv
import json
import math
from collections import Counter, defaultdict
from pathlib import Path


_HEB_MONTH = {"\u05de\u05e8\u05e5": "03", "\u05de\u05d0\u05d9": "05"}


def norm_s19a_date(s: str) -> str:
    s = (s or "").strip().replace("/", "-")
    if not s:
        return ""
    parts = s.split("-")
    if len(parts) == 3:
        d, m, y = parts[0].zfill(2), _HEB_MONTH.get(parts[1], parts[1]).zfill(2), parts[2]
        out = f"{d}-{m}-{y}"
        assert "\u05de\u05e8\u05e5" not in out and "\u05de\u05d0\u05d9" not in out
        return out
    return s


def pfloat(s):
    if s is None:
        return None
    s = s.strip()
    if not s or s.upper() == "NA":
        return None
    try:
        v = float(s)
        return v if math.isfinite(v) else None
    except ValueError:
        return None


def median_py(xs):
    s = sorted(xs)
    n = len(s)
    return s[n // 2] if n % 2 == 1 else 0.5 * (s[n // 2 - 1] + s[n // 2])


def avg_ranks_py(vals):
    indexed = sorted(enumerate(vals), key=lambda kv: kv[1])
    ranks = [0.0] * len(vals)
    i = 0
    while i < len(vals):
        j = i
        while j + 1 < len(vals) and indexed[j + 1][1] == indexed[i][1]:
            j += 1
        r = 0.5 * (i + j) + 1.0
        for k in range(i, j + 1):
            ranks[indexed[k][0]] = r
        i = j + 1
    return ranks


def spearman_py(x, y):
    if len(x) < 6:
        return None
    rx, ry = avg_ranks_py(x), avg_ranks_py(y)
    mx, my = sum(rx) / len(rx), sum(ry) / len(ry)
    num = sum((a - mx) * (b - my) for a, b in zip(rx, ry))
    den = math.sqrt(sum((a - mx) ** 2 for a in rx) * sum((b - my) ** 2 for b in ry))
    return num / den if den > 1e-12 else None


def eval_py(rows, turns, spec):
    min_ipi = 4 if spec == "G4" else 1
    by_d = defaultdict(lambda: {"A": [], "B": []})
    for r in rows:
        pc = r["pcat"]
        if pc in ("overlap_pair", "reverse_overlap_pair"):
            grp = "A"
        elif pc in ("non_overlap_pair", "reverse_non_overlap_pair"):
            grp = "B"
        else:
            continue
        if r["n_ipi"] < min_ipi:
            continue
        if spec == "G1" and r["nclicks"] < 4:
            continue
        if spec == "G2" and r["rec"] == "sw061b00":
            continue
        if spec == "G3" and r["focal"] != 1:
            continue
        by_d[r["date"]][grp].append(r["med_ipi"])
    vals, n_items = [], 0
    for dt in sorted(by_d):
        va, vb = by_d[dt]["A"], by_d[dt]["B"]
        if len(va) >= 3 and len(vb) >= 3:
            vals.append(math.log(median_py(va) / median_py(vb)))
            n_items += len(va) + len(vb)
    return len(vals), n_items, (sum(vals) / len(vals) if vals else None)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", type=Path, required=True)
    ap.add_argument("--score-json", type=Path, required=True)
    args = ap.parse_args()
    raw, dtc = [], defaultdict(Counter)
    with (args.data_dir / "S19A.csv").open("r", encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            dt, tag = norm_s19a_date(r.get("Date") or ""), (r.get("Tag") or "").strip()
            if not dt or not tag:
                continue
            dtc[dt][tag] += 1
            ipis = [v for k in range(1, 41) if (v := pfloat(r.get(f"IPI{k}"))) is not None and 2.0 <= v <= 9.0]
            nc, foc = pfloat(r.get("nClicks")), pfloat(r.get("Focal"))
            n_int = int(round(nc)) if nc is not None else 0
            dur = pfloat(r.get("Duration"))
            raw.append({
                "date": dt, "tag": tag, "rec": (r.get("REC") or "").strip(),
                "bout": (r.get("Bout") or "").strip(), "whale": (r.get("Whale") or "").strip(),
                "t0": pfloat(r.get("TsTo")), "dur": dur, "nclicks": n_int,
                "mean_ici": (dur / (n_int - 1)) if (dur and dur > 0 and n_int >= 3) else None,
                "focal": int(round(foc)) if foc is not None else -1,
                "pcat": (r.get("pair_category") or "").strip(),
                "n_ipi": len(ipis),
                "med_ipi": median_py(ipis) if ipis else None,
                "ipi_first": ipis[0] if ipis else None,
                "ipi_last": ipis[-1] if ipis else None,
            })
    best_tag = {dt: sorted(c.items(), key=lambda kv: (-kv[1], kv[0]))[0][0] for dt, c in dtc.items()}
    kept = [r for r in raw if r["tag"] == best_tag[r["date"]]]
    by_rb = defaultdict(list)
    for row in kept:
        if row["rec"] and row["bout"] and row["whale"] and row["t0"] is not None and row["dur"] is not None and row["dur"] > 0:
            by_rb[(row["date"], row["rec"], row["bout"])].append(row)
    turns = []
    for (dt, rec, bout), seq in sorted(by_rb.items()):
        seq.sort(key=lambda x: x["t0"])
        for i in range(1, len(seq)):
            p_c, c_c = seq[i - 1], seq[i]
            if c_c["whale"] != p_c["whale"]:
                turns.append({"date": dt, "rec": rec, "a": p_c, "b": c_c, "gap": c_c["t0"] - (p_c["t0"] + p_c["dur"])})
    scored = json.loads(args.score_json.read_text(encoding="utf-8"))["results"]
    max_diff = 0.0
    for spec in ("P1", "G1", "G2", "G3", "G4"):
        u, it, m = eval_py(kept, turns, spec)
        s = scored[spec]
        assert u == s["units"], f"{spec} units: {u} vs {s['units']}"
        assert it == s["items"], f"{spec} items: {it} vs {s['items']}"
        if m is not None and s["mean_stat"] is not None:
            max_diff = max(max_diff, abs(m - s["mean_stat"]))
    assert max_diff < 1e-12, f"max_diff too large: {max_diff}"
    print(f"CHECK_PASS max_diff={max_diff:.3e}")


if __name__ == "__main__":
    main()
