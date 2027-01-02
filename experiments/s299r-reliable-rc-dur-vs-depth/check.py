#!/usr/bin/env python3
"""Independent pure-Python stdlib verifier for S299R reliable RC train duration vs depth."""

from __future__ import annotations

import argparse
import csv
import itertools
import json
import math
import sys
from collections import defaultdict
from pathlib import Path

SONAR = {"CAS", "HPS", "MPS"}


def pf(s: str | None) -> float | None:
    s = (s or "").strip()
    if not s or s in ("NA", "NaN"):
        return None
    try:
        x = float(s)
    except ValueError:
        return None
    return x if math.isfinite(x) else None


def avg_ranks(vals: list[float]) -> list[float]:
    n = len(vals)
    order = sorted(range(n), key=lambda i: vals[i])
    ranks = [0.0] * n
    i = 0
    while i < n:
        j = i
        while j + 1 < n and vals[order[j + 1]] == vals[order[i]]:
            j += 1
        avg_r = 0.5 * (i + j) + 1.0
        for k in range(i, j + 1):
            ranks[order[k]] = avg_r
        i = j + 1
    return ranks


def spearman(x: list[float], y: list[float]) -> float | None:
    if len(x) < 10:
        return None
    rx, ry = avg_ranks(x), avg_ranks(y)
    mx, my = sum(rx) / len(rx), sum(ry) / len(ry)
    denom = math.sqrt(sum((v - mx) ** 2 for v in rx) * sum((v - my) ** 2 for v in ry))
    if denom <= 1e-12:
        return None
    return sum((a - mx) * (b - my) for a, b in zip(rx, ry)) / denom


def load_rows(path: Path) -> list[dict]:
    seen = set()
    rows = []
    with path.open("r", encoding="utf-8-sig", errors="replace", newline="") as f:
        for r in csv.DictReader(f):
            ind = (r.get("ind") or "").strip()
            sft = pf(r.get("sfromtot"))
            if not ind or sft is None or (ind, sft) in seen:
                continue
            seen.add((ind, sft))
            rows.append({
                "ind": ind, "sfromtot": sft, "duration": pf(r.get("duration")),
                "label": (r.get("label") or "").strip(), "nextLabel": (r.get("nextLabel") or "").strip(),
                "ExposureType": (r.get("ExposureType") or "").strip(), "NS": pf(r.get("NS")) or 0.0,
                "depth_first": pf(r.get("depth_first")), "ClickN": pf(r.get("ClickN")),
            })
    return rows


def eval_spec(rows: list[dict], spec: str) -> tuple[int, int, int, float, float, int]:
    t_cut: dict[str, float] = {}
    for r in rows:
        et = r["ExposureType"]
        if (et in SONAR) or (spec == "G2" and (et == "NS" or r["NS"] > 0.0)):
            ind = r["ind"]
            if ind not in t_cut or r["sfromtot"] < t_cut[ind]:
                t_cut[ind] = r["sfromtot"]

    min_c = 6 if spec == "G4" else 5
    by_w: dict[str, list[tuple[float, float]]] = defaultdict(list)
    for r in rows:
        if r["ExposureType"] != "BP" or r["label"] != "RC" or r["sfromtot"] >= t_cut.get(r["ind"], float("inf")):
            continue
        cn, dur, dep = r["ClickN"], r["duration"], r["depth_first"]
        if cn is None or dur is None or dep is None or cn < min_c or dur <= 0.0 or (cn / dur) > 5.0:
            continue
        if spec == "G1" and dep < 200.0:
            continue
        if spec == "G3" and r["nextLabel"] != "BUZZ":
            continue
        by_w[r["ind"]].append((dep, dur))

    by_d: dict[str, list[float]] = defaultdict(list)
    n_tr = 0
    for ind, items in by_w.items():
        v = spearman([x[0] for x in items], [x[1] for x in items])
        if v is not None:
            did = ind[:-1] if ind and ind[-1].isalpha() else ind
            by_d[did].append(v)
            n_tr += len(items)

    vals = [sum(v) / len(v) for v in by_d.values()]
    n = len(vals)
    obs = sum(vals) / n
    ge = sum(1 for bits in itertools.product((-1.0, 1.0), repeat=n) if abs(sum(b * x for b, x in zip(bits, vals)) / n) >= abs(obs) - 1e-15)
    return n, sum(len(v) for v in by_d.values()), n_tr, obs, ge / (1 << n), sum(1 for x in vals if x > 0.0)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", type=Path, required=True)
    ap.add_argument("--score-json", type=Path, required=True)
    args = ap.parse_args()

    scored = json.loads(args.score_json.read_text(encoding="utf-8"))
    rows = load_rows(args.data_dir / "s299r_supplement.csv")
    max_diff = 0.0
    for spec in ["P1", "G1", "G2", "G3", "G4"]:
        days, whales, trains, mean_stat, p_day, pos_days = eval_spec(rows, spec)
        ref = scored["results"][spec]
        assert days == ref["days"], (spec, days, ref["days"])
        assert whales == ref["whales"], (spec, whales, ref["whales"])
        assert trains == ref["trains"], (spec, trains, ref["trains"])
        assert pos_days == ref["pos_days"], (spec, pos_days, ref["pos_days"])
        diff = max(abs(mean_stat - ref["mean_stat"]), abs(p_day - ref["p_day"]))
        max_diff = max(max_diff, diff)
        assert diff < 1e-9, (spec, mean_stat, ref["mean_stat"], p_day, ref["p_day"])
    print(f"CHECK_PASS max_diff={max_diff:.3e}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
