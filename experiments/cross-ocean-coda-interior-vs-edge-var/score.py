#!/usr/bin/env python3
"""Score cross-ocean coda interior vs edge relative timing variability."""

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
SEED = 20261224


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
    parts = s.split(sep)
    if len(parts) != 3:
        return None
    try:
        a, b, c = int(parts[0]), int(parts[1]), int(parts[2])
    except ValueError:
        return None
    if len(parts[0]) == 4:
        return f"{a:04d}-{b:02d}-{c:02d}"
    return f"{c:04d}-{b:02d}-{a:02d}"


def parse_mdy(s: str) -> str | None:
    s = (s or "").strip()
    if not s or "/" not in s:
        return s or None
    parts = s.split("/")
    if len(parts) != 3:
        return None
    try:
        m, d, y = int(parts[0]), int(parts[1]), int(parts[2])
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


def load_s02(path: Path) -> list[tuple[str, str, str, int, list[float]]]:
    out = []
    with path.open("r", encoding="utf-8", errors="replace", newline="") as f:
        for r in csv.DictReader(f):
            dt = (r.get("date") or "").strip()
            grp = (r.get("grpvar") or "").strip()
            ct = (r.get("coda_type") or "").strip()
            if not dt or not grp or not ct or ct == "#N/A":
                continue
            try:
                nc = int(float(r.get("nclicks", "0")))
            except ValueError:
                continue
            m = nc - 1
            if m < 4:
                continue
            icis = extract_icis(r, m)
            if icis is not None:
                out.append((dt, grp, ct, m, icis))
    return out


def load_s782m(path: Path) -> list[tuple[str, str, str, int, list[float]]]:
    out = []
    with path.open("r", encoding="utf-8", errors="replace", newline="") as f:
        for r in csv.DictReader(f):
            if (r.get("codacontam") or "").strip().lower() != "clean":
                continue
            dt = parse_mdy(r.get("date", ""))
            grp = (r.get("grpvar") or "").strip()
            ct = (r.get("codatype") or "").strip()
            if not dt or not grp or not ct:
                continue
            try:
                nc = int(float(r.get("nclicks", "0")))
            except ValueError:
                continue
            m = nc - 1
            if m < 4:
                continue
            icis = extract_icis(r, m)
            if icis is not None:
                out.append((dt, grp, ct, m, icis))
    return out


def load_s01(path: Path) -> tuple[list[tuple[str, str, str, int, list[float]]], dict[str, str]]:
    out = []
    num_to_date: dict[str, str] = {}
    with path.open("r", encoding="utf-8-sig", errors="replace", newline="") as f:
        for r in csv.DictReader(f):
            dt = parse_dmy(r.get("Date", ""))
            cnum = (r.get("codaNUM2018") or "").strip()
            if dt and cnum:
                num_to_date[cnum] = dt
            unit = (r.get("Unit") or "").strip()
            ct = (r.get("CodaType") or "").strip()
            if not dt or not unit or not ct:
                continue
            try:
                nc = int(float(r.get("nClicks", "0")))
            except ValueError:
                continue
            m = nc - 1
            if m < 4:
                continue
            icis = extract_icis(r, m)
            if icis is not None:
                out.append((dt, unit, ct, m, icis))
    if not num_to_date:
        raise ValueError("Empty S01 codaNUM2018 date lookup (check BOM / utf-8-sig)")
    return out, num_to_date


def load_s19a(path: Path, num_to_date: dict[str, str]) -> list[tuple[str, str, str, int, list[float]]]:
    raw = []
    tag_dates: dict[str, Counter] = defaultdict(Counter)
    with path.open("r", encoding="utf-8", errors="replace", newline="") as f:
        for r in csv.DictReader(f):
            if (r.get("Focal") or "").strip() not in ("1", "1.0"):
                continue
            tag = (r.get("Tag") or "").strip()
            ct = (r.get("guy_coda_type") or "").strip()
            cnum = (r.get("codaNUM2018") or "").strip()
            if not tag or not ct:
                continue
            try:
                nc = int(float(r.get("nClicks", "0")))
            except ValueError:
                continue
            m = nc - 1
            if m < 4:
                continue
            icis = extract_icis(r, m)
            if icis is None:
                continue
            s01_dt = num_to_date.get(cnum)
            if s01_dt:
                tag_dates[tag][s01_dt] += 1
            raw.append((tag, ct, m, icis, parse_dmy(r.get("Date", ""))))

    modal_dt = {t: cnt.most_common(1)[0][0] for t, cnt in tag_dates.items() if cnt}
    resolved = []
    for tag, ct, m, icis, fallback in raw:
        dt = modal_dt.get(tag) or fallback
        if dt:
            resolved.append((dt, tag, ct, m, icis))

    # Exclude BOTH copies of cross-tag duplicates within (date, m) at <= 0.002 s
    by_dm: dict[tuple[str, int], list[int]] = defaultdict(list)
    for idx, (dt, tag, ct, m, icis) in enumerate(resolved):
        by_dm[(dt, m)].append(idx)
    dup_idx: set[int] = set()
    for idxs in by_dm.values():
        k = len(idxs)
        for a in range(k):
            ia = idxs[a]
            _, ta, _, _, icis_a = resolved[ia]
            for b in range(a + 1, k):
                ib = idxs[b]
                _, tb, _, _, icis_b = resolved[ib]
                if ta == tb:
                    continue
                if max(abs(x - y) for x, y in zip(icis_a, icis_b)) <= 0.002:
                    dup_idx.add(ia)
                    dup_idx.add(ib)

    return [resolved[i] for i in range(len(resolved)) if i not in dup_idx]


def sign_flip_p(vals: np.ndarray, n_flips: int, seed: int) -> float:
    if len(vals) == 0:
        return 1.0
    obs = float(np.mean(vals))
    rng = np.random.default_rng(seed)
    signs = rng.choice(np.array([-1.0, 1.0]), size=(n_flips, len(vals)))
    flips = np.mean(signs * vals[None, :], axis=1)
    ge = int(np.sum(np.abs(flips) >= abs(obs) - 1e-15))
    return float((ge + 1) / (n_flips + 1))


def bootstrap_ci(vals: np.ndarray, n_boot: int, seed: int) -> tuple[float, float]:
    if len(vals) == 0:
        return float("nan"), float("nan")
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(vals), size=(n_boot, len(vals)))
    means = np.mean(vals[idx], axis=1)
    lo, hi = np.quantile(means, [0.025, 0.975], method="linear")
    return float(lo), float(hi)


def score_dataset(
    records: list[tuple[str, str, str, int, list[float]]],
    min_ici: float,
    even_filter: str,
    scale_mode: str,
) -> dict:
    cells: dict[tuple[str, str, str, int], list[list[float]]] = defaultdict(list)
    for dt, grp, ct, m, icis in records:
        if min_ici > 0.0 and min(icis) <= min_ici:
            continue
        cells[(dt, grp, ct, m)].append(icis)

    day_vals: dict[str, list[float]] = defaultdict(list)
    n_cells = 0
    n_codas = 0

    for (dt, grp, ct, m) in sorted(cells):
        mat = np.asarray(cells[(dt, grp, ct, m)], dtype=np.float64)
        if len(mat) < 10:
            continue
        col_means = np.mean(mat, axis=0)
        ratio = float(np.max(col_means) / np.min(col_means))
        if even_filter == "even" and ratio > 1.5:
            continue
        if even_filter == "uneven" and ratio <= 1.5:
            continue
        lmat = np.log(mat)
        if scale_mode == "sd":
            scales = np.std(lmat, axis=0, ddof=1)
        else:
            q75 = np.quantile(lmat, 0.75, axis=0, method="linear")
            q25 = np.quantile(lmat, 0.25, axis=0, method="linear")
            scales = q75 - q25
        s_int = float(np.mean(scales[1:-1]))
        s_edge = float(0.5 * (scales[0] + scales[-1]))
        if s_int <= 0.0 or s_edge <= 0.0:
            continue
        v_c = math.log(s_int / s_edge)
        day_vals[dt].append(v_c)
        n_cells += 1
        n_codas += len(mat)

    d_arr = np.asarray([float(np.mean(day_vals[d])) for d in sorted(day_vals)], dtype=np.float64)
    if len(d_arr) == 0:
        return {"n_days": 0, "n_cells": 0, "n_codas": 0, "v_mean": 0.0, "p_day": 1.0, "ci95_lo": 0.0, "ci95_hi": 0.0, "n_pos_days": 0}
    v_mean = float(np.mean(d_arr))
    p_day = sign_flip_p(d_arr, 10000, SEED)
    lo, hi = bootstrap_ci(d_arr, 2000, SEED)
    return {
        "n_days": int(len(d_arr)),
        "n_cells": int(n_cells),
        "n_codas": int(n_codas),
        "v_mean": v_mean,
        "p_day": p_day,
        "ci95_lo": lo,
        "ci95_hi": hi,
        "n_pos_days": int(np.sum(d_arr > 0.0)),
    }


def decide_verdict(res: dict) -> str:
    oceans = ["S02", "S782M", "S01"]
    p1 = [res["P1"][o] for o in oceans]
    not_sup = sum(1 for d in p1 if d["p_day"] > 0.05 or abs(d["v_mean"]) < 0.02)
    if not_sup >= 2:
        return "NOT_SUPPORTED"
    signs = [1 if d["v_mean"] > 0 else -1 for d in p1]
    if all(s == signs[0] for s in signs) and all(abs(d["v_mean"]) >= 0.05 and d["p_day"] <= 0.01 for d in p1):
        s0 = signs[0]
        g1_ok = sum(1 for o in oceans if res["G1_min50ms"][o]["v_mean"] * s0 > 0 and res["G1_min50ms"][o]["p_day"] <= 0.05) >= 2
        g2_ok = sum(1 for o in oceans if res["G2_even"][o]["v_mean"] * s0 > 0 and res["G2_even"][o]["p_day"] <= 0.05) >= 2
        if g1_ok and g2_ok:
            return "INTERIOR_EDGE_VAR_ASYMMETRIC"
    return "INCONCLUSIVE"


def self_test() -> None:
    rng = np.random.default_rng(20261225)

    def make_synth(sd_edge: float, sd_int: float) -> list[tuple[str, str, str, int, list[float]]]:
        recs = []
        for d in range(30):
            dt = f"2020-01-{d+1:02d}"
            for _ in range(25):
                sds = [sd_edge, sd_int, sd_int, sd_int, sd_edge]
                icis = [math.exp(math.log(0.20) + rng.normal(0.0, s)) for s in sds]
                recs.append((dt, "G1", "5R", 5, icis))
        return recs

    r0 = score_dataset(make_synth(0.10, 0.10), 0.0, "all", "sd")
    assert r0["p_day"] > 0.10, f"Uniform failed: {r0}"

    re = score_dataset(make_synth(0.20, 0.10), 0.0, "all", "sd")
    assert re["v_mean"] < -0.5 and re["p_day"] < 0.01, f"Edge noisy failed: {re}"

    ri = score_dataset(make_synth(0.10, 0.20), 0.0, "all", "sd")
    assert ri["v_mean"] > 0.5 and ri["p_day"] < 0.01, f"Interior noisy failed: {ri}"

    print("SELF-TEST PASSED")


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
        ap.error("--data-dir is required unless --self-test is set")

    got_shas = {}
    for fname, exp in SHAS.items():
        got = sha256_file(args.data_dir / fname)
        if got != exp:
            raise ValueError(f"{fname} SHA-256 mismatch: {got}")
        got_shas[fname] = got

    s02 = load_s02(args.data_dir / "pacific_coda_data.csv")
    s782m = load_s782m(args.data_dir / "med.csv")
    s01, num_to_date = load_s01(args.data_dir / "DominicaCodas.csv")
    s19a = load_s19a(args.data_dir / "S19A.csv", num_to_date)

    datasets = {"S02": s02, "S782M": s782m, "S01": s01, "S19A": s19a}
    specs = {
        "P1": (0.0, "all", "sd"),
        "G1_min50ms": (0.050, "all", "sd"),
        "G2_even": (0.0, "even", "sd"),
        "G3_uneven": (0.0, "uneven", "sd"),
        "G4_iqr": (0.0, "all", "iqr"),
    }
    res: dict = {"sha256": got_shas}
    for sname, (mici, ef, sm) in specs.items():
        res[sname] = {dname: score_dataset(recs, mici, ef, sm) for dname, recs in datasets.items()}
    res["verdict"] = decide_verdict(res)

    if args.json_out:
        args.json_out.parent.mkdir(parents=True, exist_ok=True)
        args.json_out.write_text(json.dumps(res, indent=2) + "\n", encoding="utf-8")

    print(f"VERDICT: {res['verdict']}")
    for sname in specs:
        print(f"--- {sname} ---")
        for dname in ("S02", "S782M", "S01", "S19A"):
            d = res[sname][dname]
            print(
                f"  {dname:5s}: days={d['n_days']:3d} cells={d['n_cells']:4d} codas={d['n_codas']:5d} "
                f"v_mean={d['v_mean']:+.6f} p_day={d['p_day']:.6f} pos={d['n_pos_days']}/{d['n_days']} "
                f"CI95=[{d['ci95_lo']:+.6f}, {d['ci95_hi']:+.6f}]"
            )
    return 0


if __name__ == "__main__":
    sys.exit(main())
