#!/usr/bin/env python3
"""Score within-type log-duration skewness across three independent oceans (S02, S782M, S01) + overlapping S19A."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

SHAS = {
    "pacific_coda_data.csv": "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf",
    "med.csv": "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71",
    "DominicaCodas.csv": "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45",
    "S19A.csv": "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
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


def parse_mdy(s: str) -> str | None:
    s = (s or "").strip()
    if not s or "/" not in s:
        return s or None
    p = s.split("/")
    if len(p) != 3:
        return None
    try:
        m, d, y = int(p[0]), int(p[1]), int(p[2])
    except ValueError:
        return None
    return f"{y:04d}-{m:02d}-{d:02d}"


def extract_icis(row: dict, m: int) -> list[float] | None:
    icis: list[float] = []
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
        icis.append(x)
    return icis


def load_tables(data_dir: Path) -> dict[str, list[tuple[str, str, str, int, list[float]]]]:
    s02 = []
    with (data_dir / "pacific_coda_data.csv").open("r", encoding="utf-8-sig", errors="replace", newline="") as f:
        for r in csv.DictReader(f):
            dt, g, ct = (r.get("date") or "").strip(), (r.get("grpvar") or "").strip(), (r.get("coda_type") or "").strip()
            if not dt or not g or not ct or ct == "#N/A":
                continue
            try:
                m = int(float(r.get("nclicks", "0"))) - 1
            except ValueError:
                continue
            if m >= 2:
                ic = extract_icis(r, m)
                if ic:
                    s02.append((dt, g, ct, m, ic))

    s782m = []
    with (data_dir / "med.csv").open("r", encoding="utf-8-sig", errors="replace", newline="") as f:
        for r in csv.DictReader(f):
            if (r.get("codacontam") or "").strip().lower() != "clean":
                continue
            dt, g, ct = parse_mdy(r.get("date", "")), (r.get("grpvar") or "").strip(), (r.get("codatype") or "").strip()
            if not dt or not g or not ct:
                continue
            try:
                m = int(float(r.get("nclicks", "0"))) - 1
            except ValueError:
                continue
            if m >= 2:
                ic = extract_icis(r, m)
                if ic:
                    s782m.append((dt, g, ct, m, ic))

    s01 = []
    n2d: dict[str, str] = {}
    with (data_dir / "DominicaCodas.csv").open("r", encoding="utf-8-sig", errors="replace", newline="") as f:
        for r in csv.DictReader(f):
            dt = parse_dmy(r.get("Date", ""))
            cn = (r.get("codaNUM2018") or "").strip()
            if dt and cn:
                n2d[cn] = dt
            u, ct = (r.get("Unit") or "").strip(), (r.get("CodaType") or "").strip()
            if not dt or not u or not ct:
                continue
            try:
                m = int(float(r.get("nClicks", "0"))) - 1
            except ValueError:
                continue
            if m >= 2:
                ic = extract_icis(r, m)
                if ic:
                    s01.append((dt, u, ct, m, ic))
    if not n2d:
        raise ValueError("Empty S01 codaNUM2018 date lookup")

    raw19 = []
    td: dict[str, Counter] = defaultdict(Counter)
    with (data_dir / "S19A.csv").open("r", encoding="utf-8-sig", errors="replace", newline="") as f:
        for r in csv.DictReader(f):
            if (r.get("Focal") or "").strip() not in ("1", "1.0"):
                continue
            tag, ct, cn = (r.get("Tag") or "").strip(), (r.get("guy_coda_type") or "").strip(), (r.get("codaNUM2018") or "").strip()
            if not tag or not ct:
                continue
            try:
                m = int(float(r.get("nClicks", "0"))) - 1
            except ValueError:
                continue
            if m < 2:
                continue
            ic = extract_icis(r, m)
            if not ic:
                continue
            dt = n2d.get(cn)
            if dt:
                td[tag][dt] += 1
            raw19.append((tag, ct, m, ic, dt))

    modal_dt = {t: c.most_common(1)[0][0] for t, c in td.items() if c}
    resolved = []
    for tag, ct, m, ic, dt in raw19:
        rdt = dt or modal_dt.get(tag)
        if rdt:
            resolved.append((rdt, tag, ct, m, ic))

    # Exclude BOTH copies of cross-tag duplicates within (date, m) at <= 0.002 s
    by_dm: dict[tuple[str, int], list[int]] = defaultdict(list)
    for idx, (rdt, tag, ct, m, ic) in enumerate(resolved):
        by_dm[(rdt, m)].append(idx)
    dup = set()
    for idxs in by_dm.values():
        if len(idxs) < 2:
            continue
        for a_i in range(len(idxs)):
            i = idxs[a_i]
            ti, ici = resolved[i][1], resolved[i][4]
            for b_i in range(a_i + 1, len(idxs)):
                j = idxs[b_i]
                if resolved[j][1] == ti:
                    continue
                icj = resolved[j][4]
                if max(abs(x - y) for x, y in zip(ici, icj)) <= 0.002:
                    dup.add(i)
                    dup.add(j)
    s19a = [row for idx, row in enumerate(resolved) if idx not in dup]
    return {"S02": s02, "S782M": s782m, "S01": s01, "S19A": s19a}


def bowley_skew(y: np.ndarray) -> float | None:
    q1, q2, q3 = np.percentile(y, [25.0, 50.0, 75.0])
    iqr = float(q3 - q1)
    if iqr <= 1e-12:
        return None
    return float((q3 + q1 - 2.0 * q2) / iqr)


def moment_skew(y: np.ndarray) -> float | None:
    mu = float(np.mean(y))
    sd = float(np.std(y, ddof=0))
    if sd <= 1e-12:
        return None
    return float(np.mean(((y - mu) / sd) ** 3))


def day_stats(day_vals: dict[str, list[float]], seed: int) -> dict:
    days = sorted(day_vals.keys())
    if not days:
        return {"days": 0, "cells": 0, "d_mean": None, "p_day": None, "pos_days": 0, "ci95": [None, None]}
    arr = np.array([float(np.mean(day_vals[d])) for d in days], dtype=float)
    obs = float(np.mean(arr))
    rng = np.random.default_rng(seed)
    signs = rng.choice([-1.0, 1.0], size=(N_PERM, len(arr)))
    perm_means = np.mean(signs * arr[None, :], axis=1)
    p_day = float((1 + int(np.sum(np.abs(perm_means) >= abs(obs) - 1e-15))) / (N_PERM + 1))
    b_idx = rng.integers(0, len(arr), size=(N_BOOT, len(arr)))
    b_means = np.mean(arr[b_idx], axis=1)
    lo, hi = np.percentile(b_means, [2.5, 97.5])
    return {
        "days": len(arr),
        "cells": int(sum(len(v) for v in day_vals.values())),
        "d_mean": obs,
        "p_day": p_day,
        "pos_days": int(np.sum(arr > 0.0)),
        "ci95": [float(lo), float(hi)],
    }


def evaluate_dataset(rows: list[tuple[str, str, str, int, list[float]]], spec: str, seed: int) -> dict:
    cells: dict[tuple[str, str, str, int], list[list[float]]] = defaultdict(list)
    for dt, g, ct, m, ic in rows:
        if spec == "G2" and min(ic) <= 0.050:
            continue
        cells[(dt, g, ct, m)].append(ic)

    day_vals: dict[str, list[float]] = defaultdict(list)
    n_codas = 0
    for (dt, g, ct, m), ics_list in cells.items():
        if len(ics_list) < 15:
            continue
        mat = np.asarray(ics_list, dtype=float)
        if spec in ("G3", "G4"):
            mean_ic = np.mean(mat, axis=0)
            ratio = float(np.max(mean_ic) / np.min(mean_ic))
            if spec == "G3" and ratio > 1.5:
                continue
            if spec == "G4" and ratio <= 1.5:
                continue
        y = np.log(np.sum(mat, axis=1))
        val = moment_skew(y) if spec == "G1" else bowley_skew(y)
        if val is None or not math.isfinite(val):
            continue
        day_vals[dt].append(val)
        n_codas += len(ics_list)

    st = day_stats(day_vals, seed)
    st["codas"] = n_codas
    return st


def self_test() -> None:
    # Synthetic right-skewed lognormal vs symmetric normal
    rng = np.random.default_rng(42)
    rows_skew = []
    rows_sym = []
    for d in range(1, 21):
        dt = f"2026-01-{d:02d}"
        # Strongly right-skewed positive durations -> exp(exp-like) so ln(Dur) is right-skewed
        u_skew = rng.exponential(scale=0.3, size=40)
        for v in u_skew:
            dur = math.exp(0.0 + v)
            rows_skew.append((dt, "G1", "4R", 3, [dur / 3.0] * 3))
        # Symmetric normal in ln(Dur)
        u_sym = rng.normal(loc=0.0, scale=0.2, size=40)
        for v in u_sym:
            dur = math.exp(v)
            rows_sym.append((dt, "G1", "4R", 3, [dur / 3.0] * 3))
    r_skew = evaluate_dataset(rows_skew, "P1", SEED)
    r_sym = evaluate_dataset(rows_sym, "P1", SEED)
    assert r_skew["days"] == 20 and r_skew["d_mean"] > 0.15 and r_skew["p_day"] < 0.005, r_skew
    assert r_sym["days"] == 20 and abs(r_sym["d_mean"]) < 0.10, r_sym
    r_g1 = evaluate_dataset(rows_skew, "G1", SEED)
    assert r_g1["d_mean"] > 0.5, r_g1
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

    tables = load_tables(args.data_dir)
    specs = ["P1", "G1", "G2", "G3", "G4"]
    out: dict = {"seed": SEED, "results": {}}
    for s_idx, spec in enumerate(specs):
        out["results"][spec] = {}
        for d_idx, ds in enumerate(["S02", "S782M", "S01", "S19A"]):
            out["results"][spec][ds] = evaluate_dataset(tables[ds], spec, SEED + s_idx * 100 + d_idx)

    # Pre-registered verdict
    p1_ind = [out["results"]["P1"][k] for k in ("S02", "S782M", "S01")]
    g1_ind = [out["results"]["G1"][k] for k in ("S02", "S782M", "S01")]
    g2_ind = [out["results"]["G2"][k] for k in ("S02", "S782M", "S01")]
    same_sign_p1 = all(x["d_mean"] is not None for x in p1_ind) and (
        all(x["d_mean"] > 0 for x in p1_ind) or all(x["d_mean"] < 0 for x in p1_ind)
    )
    sig_p1 = all(x["p_day"] is not None and x["p_day"] < 0.01 for x in p1_ind)
    sign_ref = 1 if (p1_ind[0]["d_mean"] or 0.0) > 0 else -1
    g1_ok = all(x["d_mean"] is not None and (x["d_mean"] * sign_ref > 0) for x in g1_ind)
    g2_ok = all(x["d_mean"] is not None and (x["d_mean"] * sign_ref > 0) for x in g2_ind)
    out["verdict"] = "SUPPORTED" if (same_sign_p1 and sig_p1 and g1_ok and g2_ok) else "NOT_SUPPORTED"

    if args.json_out:
        args.json_out.parent.mkdir(parents=True, exist_ok=True)
        args.json_out.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(out, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
