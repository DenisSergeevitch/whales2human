#!/usr/bin/env python3
"""Pure-Python stdlib verifier for s19a-same-vs-cross-caller-ici-last-lag1 (no numpy)."""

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
            icis = [v for k in range(1, 41) if (v := pfloat(r.get(f"ICI{k}"))) is not None and v > 0]
            nc, foc = pfloat(r.get("nClicks")), pfloat(r.get("Focal"))
            n_int = int(round(nc)) if nc is not None else 0
            dur = pfloat(r.get("Duration"))
            raw.append({
                "date": dt, "tag": tag, "rec": (r.get("REC") or "").strip(),
                "bout": (r.get("Bout") or "").strip(), "whale": (r.get("Whale") or "").strip(),
                "t0": pfloat(r.get("TsTo")), "dur": dur,
                "nclicks": float(n_int) if n_int >= 3 else None,
                "n_int": n_int,
                "mean_ici": (dur / (n_int - 1)) if (dur and dur > 0 and n_int >= 3) else None,
                "ici1": icis[0] if icis else None,
                "ici_last": icis[-1] if (icis and n_int >= 2 and len(icis) == n_int - 1) else None,
                "focal": int(round(foc)) if foc is not None else -1,
            })
    best_tag = {dt: sorted(c.items(), key=lambda kv: (-kv[1], kv[0]))[0][0] for dt, c in dtc.items()}
    by_rb = defaultdict(list)
    for row in raw:
        if row["tag"] == best_tag[row["date"]] and row["rec"] and row["bout"] and row["whale"] and row["t0"] is not None and row["dur"] is not None and row["dur"] > 0:
            by_rb[(row["date"], row["rec"], row["bout"])].append(row)
    pairs = []
    for (dt, rec, bout), seq in sorted(by_rb.items()):
        seq.sort(key=lambda x: x["t0"])
        for i in range(1, len(seq)):
            p_c, c_c = seq[i - 1], seq[i]
            pairs.append({"date": dt, "rec": rec, "same": p_c["whale"] == c_c["whale"], "gap": c_c["t0"] - (p_c["t0"] + p_c["dur"]), "prev": p_c, "cur": c_c})
    scored = json.loads(args.score_json.read_text(encoding="utf-8"))["results"]
    max_diff = 0.0
    for spec in ("P1", "G1", "G2", "G3", "G4"):
        max_gap = 2.0 if spec == "G1" else 5.0
        by_d = defaultdict(lambda: {"same": [], "cross": []})
        for pr in pairs:
            if not (0.0 < pr["gap"] <= max_gap):
                continue
            if spec == "G2" and pr["rec"] == "sw061b00":
                continue
            if spec == "G3" and pr["cur"]["focal"] != 1:
                continue
            if spec == "G4" and (pr["prev"]["n_int"] < 4 or pr["cur"]["n_int"] < 4):
                continue
            x, y = pr["prev"]["ici_last"], pr["cur"]["ici_last"]
            if x is not None and y is not None:
                by_d[pr["date"]]["same" if pr["same"] else "cross"].append((x, y))
        vals, n_items = [], 0
        for dt in sorted(by_d):
            ps, pc = by_d[dt]["same"], by_d[dt]["cross"]
            if len(ps) < 6 or len(pc) < 6:
                continue
            rs = spearman_py([a[0] for a in ps], [a[1] for a in ps])
            rc = spearman_py([a[0] for a in pc], [a[1] for a in pc])
            if rs is not None and rc is not None:
                vals.append(rs - rc)
                n_items += len(ps) + len(pc)
        s = scored[spec]
        assert len(vals) == s["units"], f"{spec} units: {len(vals)} vs {s['units']}"
        assert n_items == s["items"], f"{spec} items: {n_items} vs {s['items']}"
        m = sum(vals) / len(vals) if vals else None
        if m is not None and s["mean_stat"] is not None:
            max_diff = max(max_diff, abs(m - s["mean_stat"]))
    assert max_diff < 1e-12, f"max_diff too large: {max_diff}"
    print(f"CHECK_PASS max_diff={max_diff:.3e}")


if __name__ == "__main__":
    main()
