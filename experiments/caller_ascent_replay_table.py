#!/usr/bin/env python3
"""Fast (<2 s) offline replay of T-1420 scores from derived caller-ascent-rows.tsv.

Requires only Python stdlib + numpy; no raw archives needed.
"""
from __future__ import annotations

import collections
import csv
import math
from pathlib import Path

import numpy as np

SEED = 20261222
EPS = 1e-6
N_BOOT = 2000
NON_DOM = ("Azores", "Norway", "Mediterranean", "Kaikoura", "Delaware")


def row_ll(y: int, p: float) -> float:
    pc = min(max(p, EPS), 1.0 - EPS)
    return -(y * math.log(pc) + (1 - y) * math.log(1.0 - pc))


def eq_date_mean(vals: list[float], dates: list[str]) -> float:
    by_d: dict[str, list[float]] = collections.defaultdict(list)
    for v, d in zip(vals, dates):
        by_d[d].append(v)
    return sum(sum(vs) / len(vs) for vs in by_d.values()) / len(by_d)


def date_boot_ci(diffs: list[float], dates: list[str], seed: int) -> tuple[float, float]:
    by_d: dict[str, list[float]] = collections.defaultdict(list)
    for v, d in zip(diffs, dates):
        by_d[d].append(v)
    dg = np.array([sum(by_d[d]) / len(by_d[d]) for d in sorted(by_d)], dtype=np.float64)
    rng = np.random.default_rng(seed)
    draws = rng.integers(0, len(dg), size=(N_BOOT, len(dg)))
    ms = dg[draws].mean(axis=1)
    lo, hi = np.percentile(ms, [2.5, 97.5])
    return float(lo), float(hi)


def main() -> int:
    rows_path = Path(__file__).with_name("caller-ascent-rows.tsv")
    with rows_path.open("r", encoding="utf-8") as f:
        rows = list(csv.DictReader(f, delimiter="\t"))

    prim = [r for r in rows if r["censored"] == "0"]
    specs = [
        ("GoM_train_in_sample", [r for r in prim if r["split"] == "GoM_train"], 0),
        ("GoM_held", [r for r in prim if r["split"] == "GoM_held"], 1),
        ("NonDominica_transfer", [r for r in prim if r["split"] in NON_DOM], 2),
        ("Azores", [r for r in prim if r["split"] == "Azores"], 3),
        ("Norway", [r for r in prim if r["split"] == "Norway"], 4),
        ("Mediterranean", [r for r in prim if r["split"] == "Mediterranean"], 5),
        ("Kaikoura", [r for r in prim if r["split"] == "Kaikoura"], 6),
        ("Delaware", [r for r in prim if r["split"] == "Delaware"], 7),
        ("Dominica_separate", [r for r in prim if r["split"] == "Dominica"], 9),
        ("S744A_continuous", [r for r in prim if r["split"] == "S744A"], 10),
    ]
    print(f"Loaded {len(rows)} derived rows ({len(prim)} uncensored) from {rows_path.name}")
    for name, sub, off in specs:
        if not sub:
            continue
        ys = [int(r["y_ascent"]) for r in sub]
        ds = [r["date_hash8"] for r in sub]
        ll_k = [row_ll(y, float(r["p_k"])) for y, r in zip(ys, sub)]
        ll_kv = [row_ll(y, float(r["p_kv"])) for y, r in zip(ys, sub)]
        ll_kq = [row_ll(y, float(r["p_kq"])) for y, r in zip(ys, sub)]
        ll_kqv = [row_ll(y, float(r["p_kqv"])) for y, r in zip(ys, sub)]
        diffs = [a - b for a, b in zip(ll_k, ll_kv)]
        mlk = eq_date_mean(ll_k, ds)
        mlkv = eq_date_mean(ll_kv, ds)
        dll = mlk - mlkv
        dllq = eq_date_mean(ll_kq, ds) - eq_date_mean(ll_kqv, ds)
        lo, hi = date_boot_ci(diffs, ds, SEED + off)
        lvl = [d for d, r in zip(diffs, sub) if r["is_level"] == "1"]
        lvl_d = [x for x, r in zip(ds, sub) if r["is_level"] == "1"]
        slvl = eq_date_mean(lvl, lvl_d) if lvl else float("nan")
        pairs = [r for r in sub if r["has_prev_pair"] == "1"]
        if pairs:
            py = [int(r["y_ascent"]) for r in pairs]
            pd = [r["date_hash8"] for r in pairs]
            fg = eq_date_mean([row_ll(y, float(r["p_k"])) - row_ll(y, float(r["p_kv"])) for y, r in zip(py, pairs)], pd)
            sg = eq_date_mean([row_ll(y, float(r["p_k"])) - row_ll(y, float(r["p_kv_stale"])) for y, r in zip(py, pairs)], pd)
            fs = fg - sg
        else:
            fs = float("nan")
        print(
            f"  {name:22s}: n={len(sub):4d} pos={sum(ys):3d} d={len(set(ds)):2d} "
            f"LL_K={mlk:.4f} LL_KV={mlkv:.4f} dLL={dll:+.5f} CI=[{lo:+.5f},{hi:+.5f}] "
            f"dLL_q={dllq:+.5f} S_lvl={slvl:+.5f} f-s={fs:+.5f}"
        )

    for bname, pred_splits in [("GoM_held", {"GoM_held"}), ("NonDominica_transfer", set(NON_DOM))]:
        sub_all = [r for r in rows if r["split"] in pred_splits]
        nc = sum(1 for r in sub_all if r["censored"] == "1")
        ds = [r["date_hash8"] for r in sub_all]
        d0 = eq_date_mean([row_ll(0 if r["censored"] == "1" else int(r["y_ascent"]), float(r["p_k"])) - row_ll(0 if r["censored"] == "1" else int(r["y_ascent"]), float(r["p_kv"])) for r in sub_all], ds)
        d1 = eq_date_mean([row_ll(1 if r["censored"] == "1" else int(r["y_ascent"]), float(r["p_k"])) - row_ll(1 if r["censored"] == "1" else int(r["y_ascent"]), float(r["p_kv"])) for r in sub_all], ds)
        print(f"  CENSOR {bname}: {nc}/{len(sub_all)} censored | all_0={d0:+.5f} all_1={d1:+.5f}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
