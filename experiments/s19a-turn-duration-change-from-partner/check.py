#!/usr/bin/env python3
"""Pure-Python stdlib verifier for s19a-turn-duration-change-from-partner (no numpy)."""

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


def load_turns(data_dir: Path):
    raw = []
    dtc = defaultdict(Counter)
    with (data_dir / "S19A.csv").open("r", encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            dt, tag = norm_s19a_date(r.get("Date") or ""), (r.get("Tag") or "").strip()
            if not dt or not tag:
                continue
            dtc[dt][tag] += 1
            ipis = [v for k in range(1, 41) if (v := pfloat(r.get(f"IPI{k}"))) is not None and 2.0 <= v <= 9.0]
            nc, foc = pfloat(r.get("nClicks")), pfloat(r.get("Focal"))
            raw.append({
                "date": dt, "tag": tag, "rec": (r.get("REC") or "").strip(),
                "bout": (r.get("Bout") or "").strip(), "whale": (r.get("Whale") or "").strip(),
                "t0": pfloat(r.get("TsTo")), "dur": pfloat(r.get("Duration")),
                "nclicks": int(round(nc)) if nc is not None else 0,
                "ici1": pfloat(r.get("ICI1")),
                "focal": int(round(foc)) if foc is not None else -1,
                "n_ipi": len(ipis), "med_ipi": median_py(ipis) if ipis else None,
            })
    best_tag = {dt: sorted(c.items(), key=lambda kv: (-kv[1], kv[0]))[0][0] for dt, c in dtc.items()}
    by_rb = defaultdict(list)
    for row in raw:
        if row["tag"] == best_tag[row["date"]] and row["rec"] and row["bout"] and row["whale"] and row["t0"] is not None and row["dur"] is not None and row["dur"] > 0:
            by_rb[(row["date"], row["rec"], row["bout"])].append(row)
    turns = []
    for (dt, rec, bout), seq in sorted(by_rb.items()):
        seq.sort(key=lambda x: x["t0"])
        last_w = {}
        for i in range(1, len(seq)):
            p, c = seq[i - 1], seq[i]
            last_w[p["whale"]] = p
            if c["whale"] != p["whale"]:
                turns.append({"date": dt, "rec": rec, "bout": bout, "a": p, "b": c, "b_prev": last_w.get(c["whale"]), "gap": c["t0"] - (p["t0"] + p["dur"])})
    return turns


def extract_pairs(turns, spec):
    out = []
    for tr in turns:
        if tr["b_prev"] is None:
            continue
        gap = tr["gap"]
        if not (0.0 < gap <= (2.0 if spec == "G1" else 5.0)):
            continue
        if spec == "G2" and tr["rec"] == "sw061b00":
            continue
        if spec == "G3" and tr["b"]["focal"] != 1:
            continue
        da, dbp, dbn = tr["a"]["dur"], tr["b_prev"]["dur"], tr["b"]["dur"]
        if da and dbp and dbn and da > 0 and dbp > 0 and dbn > 0:
            out.append((tr["date"], da, dbp, dbn))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", type=Path, required=True)
    ap.add_argument("--score-json", type=Path, required=True)
    args = ap.parse_args()
    turns = load_turns(args.data_dir)
    scored = json.loads(args.score_json.read_text(encoding="utf-8"))["results"]
    max_diff = 0.0
    for spec in ("P1", "G1", "G2", "G3", "G4"):
        pts = extract_pairs(turns, spec)
        by_d = defaultdict(list)
        for row in pts:
            by_d[row[0]].append(row[1:])
        vals, n_items = [], 0
        for dt in sorted(by_d):
            arr = by_d[dt]
            if len(arr) < 6:
                continue
            pairs = [(math.log(a[0] / a[1]), math.log(a[2] / a[1])) for a in arr]
            rho = spearman_py([z[0] for z in pairs], [z[1] for z in pairs])
            if rho is not None:
                vals.append(rho)
                n_items += len(arr)
        s = scored[spec]
        assert len(vals) == s["units"], f"{spec} units: {len(vals)} vs {s['units']}"
        assert n_items == s["items"], f"{spec} items: {n_items} vs {s['items']}"
        if spec != "G4" or False:
            m = sum(vals) / len(vals) if vals else None
            if m is not None and s["mean_stat"] is not None:
                max_diff = max(max_diff, abs(m - s["mean_stat"]))
    assert max_diff < 1e-12, f"max_diff too large: {max_diff}"
    print(f"CHECK_PASS max_diff={max_diff:.3e}")


if __name__ == "__main__":
    main()
