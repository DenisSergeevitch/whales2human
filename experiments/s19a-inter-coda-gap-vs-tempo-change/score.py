#!/usr/bin/env python3
"""Score inter-coda gap vs tempo change in chronological single-wearer S19A sequences."""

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


def load_s19a(data_dir: Path) -> list[tuple[str, str, str, int, float, list[float]]]:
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
                tsto = float(r.get("TsTo", ""))
                m = int(float(r.get("nClicks", "0"))) - 1
            except ValueError:
                continue
            if not math.isfinite(tsto) or m < 2:
                continue
            ic = extract_icis(r, m)
            if not ic:
                continue
            dt = n2d.get(cn)
            if dt:
                td[tag][dt] += 1
            raw.append((tag, ct, m, tsto, ic, dt))

    modal = {t: c.most_common(1)[0][0] for t, c in td.items() if c}
    resolved = []
    for tag, ct, m, tsto, ic, dt in raw:
        rdt = dt or modal.get(tag)
        if rdt:
            resolved.append((rdt, tag, ct, m, tsto, ic))

    by_dm: dict[tuple[str, int], list[int]] = defaultdict(list)
    for idx, (rdt, tag, ct, m, tsto, ic) in enumerate(resolved):
        by_dm[(rdt, m)].append(idx)
    dup = set()
    for idxs in by_dm.values():
        for a_i in range(len(idxs)):
            i = idxs[a_i]
            ti, ici = resolved[i][1], resolved[i][5]
            for b_i in range(a_i + 1, len(idxs)):
                j = idxs[b_i]
                if resolved[j][1] != ti and max(abs(x - y) for x, y in zip(ici, resolved[j][5])) <= 0.002:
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
    xa = np.asarray(x, dtype=float)
    ya = np.asarray(y, dtype=float)
    dx = xa - np.mean(xa)
    dy = ya - np.mean(ya)
    sxx = float(np.dot(dx, dx))
    if sxx <= 1e-12:
        return None
    return float(np.dot(dx, dy) / sxx)


def day_stats(day_vals: dict[str, list[float]], seed: int) -> dict:
    days = sorted(day_vals.keys())
    if not days:
        return {"days": 0, "tags": 0, "mean_stat": None, "p_day": None, "pos_days": 0, "ci95": [None, None]}
    arr = np.array([float(np.mean(day_vals[d])) for d in days], dtype=float)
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
        "tags": int(sum(len(v) for v in day_vals.values())),
        "mean_stat": obs,
        "p_day": p_day,
        "pos_days": int(np.sum(arr > 0.0)),
        "ci95": [float(lo), float(hi)],
    }


def evaluate_spec(rows: list[tuple[str, str, str, int, float, list[float]]], spec: str, seed: int) -> dict:
    max_gap = 30.0 if spec == "G1" else 600.0
    seqs: dict[tuple[str, str, str, int], list[tuple[float, list[float]]]] = defaultdict(list)
    for rdt, tag, ct, m, tsto, ic in rows:
        seqs[(rdt, tag, ct, m)].append((tsto, ic))

    by_dt_tag: dict[tuple[str, str], list[tuple[float, float]]] = defaultdict(list)
    for (rdt, tag, ct, m), items in seqs.items():
        if len(items) < 2:
            continue
        if spec == "G4":
            mat = np.asarray([ic for _, ic in items], dtype=float)
            means = np.mean(mat, axis=0)
            if float(np.max(means) / np.min(means)) > 1.5:
                continue
        items.sort(key=lambda x: x[0])
        for i in range(len(items) - 1):
            t0, ic0 = items[i]
            t1, ic1 = items[i + 1]
            dt = t1 - t0
            if not (0.5 <= dt <= max_gap):
                continue
            if spec == "G3" and (min(ic0) <= 0.050 or min(ic1) <= 0.050):
                continue
            d_dur = abs(math.log(sum(ic1)) - math.log(sum(ic0)))
            by_dt_tag[(rdt, tag)].append((math.log(dt), d_dur))

    day_vals: dict[str, list[float]] = defaultdict(list)
    total_pairs = 0
    for (rdt, tag) in sorted(by_dt_tag.keys()):
        pairs = by_dt_tag[(rdt, tag)]
        xs = [p[0] for p in pairs]
        ys = [p[1] for p in pairs]
        val = spearman_rho(xs, ys) if spec == "G2" else simple_slope(xs, ys)
        if val is not None:
            day_vals[rdt].append(val)
            total_pairs += len(pairs)

    st = day_stats(day_vals, seed)
    st["pairs"] = total_pairs
    return st


def self_test() -> None:
    rng = np.random.default_rng(29)
    rows = []
    for d in range(1, 13):
        rdt = f"2015-03-{d:02d}"
        tag = f"sw0{d:02d}a"
        t = 0.0
        ln_dur = 0.0
        for _ in range(40):
            gap = float(math.exp(rng.uniform(math.log(1.0), math.log(300.0))))
            t += gap
            # Diffusive random walk: step SD grows with sqrt(gap)
            ln_dur += float(rng.normal(0.0, 0.02 * math.sqrt(gap)))
            dur = math.exp(max(-1.0, min(1.0, ln_dur)))
            rows.append((rdt, tag, "5R", 4, t, [dur / 4.0] * 4))
    res = evaluate_spec(rows, "P1", SEED)
    assert res["days"] == 12 and res["mean_stat"] > 0.02 and res["p_day"] < 0.005, res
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
    specs = ["P1", "G1", "G2", "G3", "G4"]
    out: dict = {"seed": SEED, "focal_dedup_codas": len(rows), "results": {}}
    for idx, spec in enumerate(specs):
        out["results"][spec] = evaluate_spec(rows, spec, SEED + idx * 100)

    p1 = out["results"]["P1"]
    gate = [out["results"][s] for s in ("P1", "G1", "G2", "G3")]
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
