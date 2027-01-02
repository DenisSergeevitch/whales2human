#!/usr/bin/env python3
"""Score click inter-pulse interval (IPI) vs coda duration within single-wearer S19A cells."""

from __future__ import annotations

import argparse
import csv
import hashlib
import itertools
import json
import math
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

SHAS = {
    "S19A.csv": "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
    "DominicaCodas.csv": "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45",
}
SEED = 20261226
N_PERM = 10000
N_BOOT = 5000


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        while True:
            chunk = f.read(1 << 20)
            if not chunk:
                break
            h.update(chunk)
    return h.hexdigest()


def parse_dmy(s: str) -> str | None:
    s = (s or "").strip()
    if not s:
        return None
    sep = "/" if "/" in s else ("-" if "-" in s else None)
    if not sep:
        return None
    p = s.split(sep)
    if len(p) != 3:
        return None
    try:
        a, b, c = int(p[0]), int(p[1]), int(p[2])
    except ValueError:
        return None
    return f"{a:04d}-{b:02d}-{c:02d}" if len(p[0]) == 4 else f"{c:04d}-{b:02d}-{a:02d}"


def extract_icis(row: dict, m: int) -> list[float] | None:
    out = []
    for k in range(1, m + 1):
        v = (row.get(f"ICI{k}") or "").strip()
        if not v or v in ("NA", "#N/A"):
            return None
        try:
            x = float(v)
        except ValueError:
            return None
        if not math.isfinite(x) or x <= 0.0:
            return None
        out.append(x)
    return out


def extract_ipis(row: dict, n_clicks: int, max_ipi: float | None = None, min_ipi: float = 0.0) -> tuple[float | None, float | None]:
    vals = []
    ipi1 = None
    for k in range(1, min(n_clicks, 40) + 1):
        v = (row.get(f"IPI{k}") or "").strip()
        if not v or v in ("NA", "#N/A"):
            continue
        try:
            x = float(v)
        except ValueError:
            continue
        if math.isfinite(x) and x > min_ipi and (max_ipi is None or x < max_ipi):
            vals.append(x)
            if k == 1:
                ipi1 = x
    mean_ipi = (sum(vals) / len(vals)) if vals else None
    return mean_ipi, ipi1


def load_s19a(data_dir: Path, max_ipi: float | None = None, min_ipi: float = 0.0) -> list[tuple[str, str, str, int, list[float], float, float | None]]:
    n2d: dict[str, str] = {}
    with (data_dir / "DominicaCodas.csv").open("r", encoding="utf-8-sig", errors="replace", newline="") as f:
        for r in csv.DictReader(f):
            dt = parse_dmy(r.get("Date", ""))
            cn = (r.get("codaNUM2018") or "").strip()
            if dt and cn:
                n2d[cn] = dt
    if not n2d:
        raise ValueError("Empty S01 codaNUM2018 date lookup")

    raw = []
    td: dict[str, Counter] = defaultdict(Counter)
    with (data_dir / "S19A.csv").open("r", encoding="utf-8-sig", errors="replace", newline="") as f:
        for r in csv.DictReader(f):
            if (r.get("Focal") or "").strip() not in ("1", "1.0"):
                continue
            tag = (r.get("Tag") or "").strip()
            ct = (r.get("guy_coda_type") or "").strip()
            cn = (r.get("codaNUM2018") or "").strip()
            if not tag or not ct:
                continue
            try:
                nc = int(float(r.get("nClicks", "0")))
            except ValueError:
                continue
            m = nc - 1
            if m < 2:
                continue
            ic = extract_icis(r, m)
            if not ic:
                continue
            mean_ipi, ipi1 = extract_ipis(r, nc, max_ipi=max_ipi, min_ipi=min_ipi)
            if mean_ipi is None:
                continue
            dt = n2d.get(cn)
            if dt:
                td[tag][dt] += 1
            raw.append((tag, ct, m, ic, mean_ipi, ipi1, dt))

    modal = {t: c.most_common(1)[0][0] for t, c in td.items() if c}
    resolved = []
    for tag, ct, m, ic, mean_ipi, ipi1, dt in raw:
        rdt = dt or modal.get(tag)
        if rdt:
            resolved.append((rdt, tag, ct, m, ic, mean_ipi, ipi1))

    by_dm: dict[tuple[str, int], list[int]] = defaultdict(list)
    for idx, (rdt, tag, ct, m, ic, mean_ipi, ipi1) in enumerate(resolved):
        by_dm[(rdt, m)].append(idx)
    dup = set()
    for idxs in by_dm.values():
        for a_i in range(len(idxs)):
            i = idxs[a_i]
            ti, ici = resolved[i][1], resolved[i][4]
            for b_i in range(a_i + 1, len(idxs)):
                j = idxs[b_i]
                if resolved[j][1] != ti and max(abs(x - y) for x, y in zip(ici, resolved[j][4])) <= 0.002:
                    dup.add(i)
                    dup.add(j)
    return [row for idx, row in enumerate(resolved) if idx not in dup]


def avg_ranks(vals: list[float]) -> np.ndarray:
    n = len(vals)
    order = sorted(range(n), key=lambda i: vals[i])
    ranks = np.zeros(n, dtype=float)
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


def spearman_rho(x: list[float], y: list[float]) -> float | None:
    if len(x) < 10:
        return None
    rx, ry = avg_ranks(x), avg_ranks(y)
    dx, dy = rx - np.mean(rx), ry - np.mean(ry)
    denom = float(np.sqrt(np.dot(dx, dx) * np.dot(dy, dy)))
    if denom <= 1e-12:
        return None
    return float(np.dot(dx, dy) / denom)


def simple_slope(x: list[float], y: list[float]) -> float | None:
    if len(x) < 10:
        return None
    xa, ya = np.asarray(x, dtype=float), np.asarray(y, dtype=float)
    dx, dy = xa - np.mean(xa), ya - np.mean(ya)
    sxx = float(np.dot(dx, dx))
    if sxx <= 1e-12:
        return None
    return float(np.dot(dx, dy) / sxx)


def day_stats(day_tag_vals: dict[str, dict[str, list[float]]], seed: int) -> dict:
    days = sorted(day_tag_vals.keys())
    if not days:
        return {"days": 0, "tags": 0, "cells": 0, "mean_stat": None, "p_day": None, "pos_days": 0, "ci95": [None, None]}
    d_means = []
    n_tags = 0
    n_cells = 0
    for d in days:
        t_means = [float(np.mean(v)) for v in day_tag_vals[d].values()]
        d_means.append(float(np.mean(t_means)))
        n_tags += len(t_means)
        n_cells += sum(len(v) for v in day_tag_vals[d].values())
    arr = np.asarray(d_means, dtype=float)
    obs = float(np.mean(arr))
    n = len(arr)
    if n <= 16:
        ge = sum(1 for bits in itertools.product((-1.0, 1.0), repeat=n) if abs(sum(b * x for b, x in zip(bits, arr)) / n) >= abs(obs) - 1e-15)
        p_day = float(ge / (1 << n))
    else:
        rng_p = np.random.default_rng(seed)
        signs = rng_p.choice([-1.0, 1.0], size=(N_PERM, n))
        p_day = float((1 + int(np.sum(np.abs(np.mean(signs * arr[None, :], axis=1)) >= abs(obs) - 1e-15))) / (N_PERM + 1))
    rng_b = np.random.default_rng(seed)
    b_idx = rng_b.integers(0, n, size=(N_BOOT, n))
    lo, hi = np.percentile(np.mean(arr[b_idx], axis=1), [2.5, 97.5])
    return {
        "days": n,
        "tags": n_tags,
        "cells": n_cells,
        "mean_stat": obs,
        "p_day": p_day,
        "pos_days": int(np.sum(arr > 0.0)),
        "ci95": [float(lo), float(hi)],
    }


def evaluate_spec(rows: list[tuple[str, str, str, int, list[float], float, float | None]], spec: str, seed: int) -> dict:
    cells: dict[tuple[str, str, str, int], list[tuple[list[float], float]]] = defaultdict(list)
    for rdt, tag, ct, m, ic, mean_ipi, ipi1 in rows:
        if spec == "G2" and min(ic) <= 0.050:
            continue
        if spec == "G3":
            if ipi1 is None:
                continue
            y_val = ipi1
        else:
            y_val = mean_ipi
        cells[(rdt, tag, ct, m)].append((ic, y_val))

    day_tag_vals: dict[str, dict[str, list[float]]] = defaultdict(lambda: defaultdict(list))
    n_codas = 0
    for (rdt, tag, ct, m), items in cells.items():
        if len(items) < 10:
            continue
        if spec == "G1":
            mat = np.asarray([ic for ic, _ in items], dtype=float)
            means = np.mean(mat, axis=0)
            if float(np.max(means) / np.min(means)) > 1.5:
                continue
        xs = [math.log(sum(ic)) for ic, _ in items]
        ys = [y for _, y in items]
        val = simple_slope(xs, ys) if spec == "G4" else spearman_rho(xs, ys)
        if val is not None:
            day_tag_vals[rdt][tag].append(val)
            n_codas += len(items)

    st = day_stats(day_tag_vals, seed)
    st["codas"] = n_codas
    return st


def self_test() -> None:
    rng = np.random.default_rng(71)
    rows = []
    for d in range(1, 13):
        rdt = f"2015-03-{d:02d}"
        tag = f"sw0{d:02d}a"
        for _ in range(25):
            dur = float(math.exp(rng.normal(0.0, 0.25)))
            ipi = 3.2 + 0.4 * math.log(dur) + float(rng.normal(0.0, 0.05))
            rows.append((rdt, tag, "5R", 4, [dur / 4.0] * 4, ipi, ipi))
    res = evaluate_spec(rows, "P1", SEED)
    assert res["days"] == 12 and res["mean_stat"] > 0.6 and res["p_day"] < 0.005, res
    print("SELF_TEST_PASS")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", type=Path)
    ap.add_argument("--json-out", type=Path)
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()

    if args.self_test:
        self_test()
        return 0
    if not args.data_dir:
        ap.error("--data-dir required unless --self-test")

    for fname, expected in SHAS.items():
        got = sha256_file(args.data_dir / fname)
        if got != expected:
            raise ValueError(f"SHA256 mismatch for {fname}: got {got}, expected {expected}")

    rows = load_s19a(args.data_dir)
    rows_no_65535 = load_s19a(args.data_dir, max_ipi=65535.0)
    rows_2_to_9 = load_s19a(args.data_dir, min_ipi=2.0, max_ipi=9.000001)
    specs = ["P1", "G1", "G2", "G3", "G4"]
    out: dict = {
        "seed": SEED,
        "focal_ipi_codas": len(rows),
        "results": {},
        "results_no_65535": {},
        "results_2_to_9ms": {},
    }
    for idx, spec in enumerate(specs):
        out["results"][spec] = evaluate_spec(rows, spec, SEED + idx * 100)
        out["results_no_65535"][spec] = evaluate_spec(rows_no_65535, spec, SEED + idx * 100)
        out["results_2_to_9ms"][spec] = evaluate_spec(rows_2_to_9, spec, SEED + idx * 100)

    p1 = out["results"]["P1"]
    gate = [out["results"][s] for s in ("P1", "G2", "G3", "G4")]
    if (
        p1["mean_stat"] is not None
        and p1["p_day"] is not None
        and p1["p_day"] < 0.01
        and all(
            x["mean_stat"] is not None
            and x["p_day"] is not None
            and x["p_day"] < 0.01
            and (x["mean_stat"] * p1["mean_stat"] > 0.0)
            for x in gate
        )
    ):
        out["verdict"] = "SUPPORTED"
    else:
        out["verdict"] = "NOT_SUPPORTED"

    if args.json_out:
        args.json_out.parent.mkdir(parents=True, exist_ok=True)
        args.json_out.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(out, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
