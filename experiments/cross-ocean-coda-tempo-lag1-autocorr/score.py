#!/usr/bin/env python3
"""Score cross-ocean coda lag-1 tempo autocorrelation (raw and linear-detrended)."""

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
    return f"{a:04d}-{b:02d}-{c:02d}" if len(parts[0]) == 4 else f"{c:04d}-{b:02d}-{a:02d}"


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


def safe_float(s: str, default: float) -> float:
    try:
        x = float(s)
        return x if math.isfinite(x) else default
    except (ValueError, TypeError):
        return default


def load_s02(path: Path) -> list[tuple[str, str, str, int, tuple, list[float]]]:
    out = []
    with path.open("r", encoding="utf-8", errors="replace", newline="") as f:
        for idx, r in enumerate(csv.DictReader(f)):
            dt, grp, ct = (r.get("date") or "").strip(), (r.get("grpvar") or "").strip(), (r.get("coda_type") or "").strip()
            if not dt or not grp or not ct or ct == "#N/A":
                continue
            try:
                m = int(float(r.get("nclicks", "0"))) - 1
            except ValueError:
                continue
            if m < 2:
                continue
            icis = extract_icis(r, m)
            if icis is not None:
                out.append((dt, grp, ct, m, (idx,), icis))
    return out


def load_s782m(path: Path) -> list[tuple[str, str, str, int, tuple, list[float]]]:
    out = []
    with path.open("r", encoding="utf-8", errors="replace", newline="") as f:
        for idx, r in enumerate(csv.DictReader(f)):
            if (r.get("codacontam") or "").strip().lower() != "clean":
                continue
            dt = parse_mdy(r.get("date", ""))
            grp, ct = (r.get("grpvar") or "").strip(), (r.get("codatype") or "").strip()
            if not dt or not grp or not ct:
                continue
            try:
                m = int(float(r.get("nclicks", "0"))) - 1
            except ValueError:
                continue
            if m < 2:
                continue
            icis = extract_icis(r, m)
            if icis is not None:
                fk = safe_float(r.get("file", ""), float(idx))
                ck = safe_float(r.get("codanum", ""), float(idx))
                out.append((dt, grp, ct, m, (fk, ck, idx), icis))
    return out


def load_s01(path: Path) -> tuple[list[tuple[str, str, str, int, tuple, list[float]]], dict[str, str]]:
    out = []
    n2d: dict[str, str] = {}
    with path.open("r", encoding="utf-8-sig", errors="replace", newline="") as f:
        for idx, r in enumerate(csv.DictReader(f)):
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
            if m < 2:
                continue
            icis = extract_icis(r, m)
            if icis is not None:
                ck = safe_float(cn, float(idx))
                out.append((dt, u, ct, m, (ck, idx), icis))
    if not n2d:
        raise ValueError("Empty S01 codaNUM2018 date lookup (check BOM / utf-8-sig)")
    return out, n2d


def load_s19a(path: Path, n2d: dict[str, str]) -> list[tuple[str, str, str, int, tuple, list[float]]]:
    raw = []
    td: dict[str, Counter] = defaultdict(Counter)
    with path.open("r", encoding="utf-8", errors="replace", newline="") as f:
        for idx, r in enumerate(csv.DictReader(f)):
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
            icis = extract_icis(r, m)
            if icis is None:
                continue
            tsto = safe_float(r.get("TsTo", ""), float("nan"))
            if not math.isfinite(tsto):
                continue
            if cn in n2d:
                td[tag][n2d[cn]] += 1
            raw.append((tag, ct, m, (tsto, idx), icis, parse_dmy(r.get("Date", ""))))

    mdt = {t: c.most_common(1)[0][0] for t, c in td.items() if c}
    resolved = [(mdt.get(t) or fb, t, ct, m, sk, ic) for t, ct, m, sk, ic, fb in raw if (mdt.get(t) or fb)]

    by_dm: dict[tuple[str, int], list[int]] = defaultdict(list)
    for i, (dt, t, ct, m, sk, ic) in enumerate(resolved):
        by_dm[(dt, m)].append(i)
    dups: set[int] = set()
    for idxs in by_dm.values():
        for a in range(len(idxs)):
            ia = idxs[a]
            _, ta, _, _, _, ica = resolved[ia]
            for b in range(a + 1, len(idxs)):
                ib = idxs[b]
                _, tb, _, _, _, icb = resolved[ib]
                if ta != tb and max(abs(x - y) for x, y in zip(ica, icb)) <= 0.002:
                    dups.add(ia)
                    dups.add(ib)
    return [resolved[i] for i in range(len(resolved)) if i not in dups]


def lag1_r(x: np.ndarray) -> float | None:
    xc = x - np.mean(x)
    denom = float(np.dot(xc, xc))
    if denom <= 1e-18:
        return None
    return float(np.dot(xc[:-1], xc[1:]) / denom)


def detrend_linear(x: np.ndarray) -> np.ndarray:
    n = len(x)
    t = np.arange(n, dtype=np.float64)
    tc = t - np.mean(t)
    xc = x - np.mean(x)
    b = float(np.dot(tc, xc) / np.dot(tc, tc))
    return xc - b * tc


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
        return 0.0, 0.0
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(vals), size=(n_boot, len(vals)))
    means = np.mean(vals[idx], axis=1)
    lo, hi = np.quantile(means, [0.025, 0.975], method="linear")
    return float(lo), float(hi)


def score_dataset(
    records: list[tuple[str, str, str, int, tuple, list[float]]],
    min_ici: float,
    even_filter: str,
    detrend: bool,
) -> dict:
    cells: dict[tuple[str, str, str, int], list[tuple[tuple, list[float]]]] = defaultdict(list)
    for dt, grp, ct, m, sk, icis in records:
        if min_ici > 0.0 and min(icis) <= min_ici:
            continue
        cells[(dt, grp, ct, m)].append((sk, icis))

    rng = np.random.default_rng(SEED)
    day_vals: dict[str, list[float]] = defaultdict(list)
    day_perm_vals: dict[str, list[float]] = defaultdict(list)
    n_cells = 0
    n_codas = 0

    for (dt, grp, ct, m) in sorted(cells):
        items = cells[(dt, grp, ct, m)]
        if len(items) < 10:
            continue
        items.sort(key=lambda pair: pair[0])
        mat = np.asarray([p[1] for p in items], dtype=np.float64)
        col_means = np.mean(mat, axis=0)
        ratio = float(np.max(col_means) / np.min(col_means))
        if even_filter == "even" and ratio > 1.5:
            continue
        if even_filter == "uneven" and ratio <= 1.5:
            continue
        x = np.log(np.sum(mat, axis=1))
        n = len(x)
        if detrend:
            e = detrend_linear(x)
            r = lag1_r(e)
            if r is None:
                continue
            adj = r + 1.0 / n
            # 200 within-cell permutations for empirical detrended null
            p_rs = []
            for _ in range(200):
                xp = rng.permutation(x)
                rp = lag1_r(detrend_linear(xp))
                if rp is not None:
                    p_rs.append(rp)
            adj_perm = r - float(np.mean(p_rs)) if p_rs else adj
            day_perm_vals[dt].append(adj_perm)
        else:
            r = lag1_r(x)
            if r is None:
                continue
            adj = r + 1.0 / n
        day_vals[dt].append(adj)
        n_cells += 1
        n_codas += n

    d_arr = np.asarray([float(np.mean(day_vals[d])) for d in sorted(day_vals)], dtype=np.float64)
    if len(d_arr) == 0:
        return {"n_days": 0, "n_cells": 0, "n_codas": 0, "r_mean": 0.0, "p_day": 1.0, "ci95_lo": 0.0, "ci95_hi": 0.0, "n_pos_days": 0}
    out = {
        "n_days": int(len(d_arr)),
        "n_cells": int(n_cells),
        "n_codas": int(n_codas),
        "r_mean": float(np.mean(d_arr)),
        "p_day": sign_flip_p(d_arr, 10000, SEED),
        "ci95_lo": bootstrap_ci(d_arr, 2000, SEED)[0],
        "ci95_hi": bootstrap_ci(d_arr, 2000, SEED)[1],
        "n_pos_days": int(np.sum(d_arr > 0.0)),
    }
    if detrend:
        dp = np.asarray([float(np.mean(day_perm_vals[d])) for d in sorted(day_perm_vals)], dtype=np.float64)
        lo_p, hi_p = bootstrap_ci(dp, 2000, SEED)
        out["r_mean_perm"] = float(np.mean(dp))
        out["p_day_perm"] = sign_flip_p(dp, 10000, SEED)
        out["ci95_perm_lo"] = lo_p
        out["ci95_perm_hi"] = hi_p
        out["n_pos_days_perm"] = int(np.sum(dp > 0.0))
    return out


def decide_verdict(res: dict) -> str:
    oceans = ["S02", "S782M", "S01"]
    p1 = [res["P1_raw"][o] for o in oceans]
    not_sup = sum(1 for d in p1 if d["p_day"] > 0.05 or d["r_mean"] < 0.02)
    if not_sup >= 2:
        return "NOT_SUPPORTED"
    if all(d["r_mean"] >= 0.05 and d["p_day"] <= 0.01 for d in p1):
        g1_ok = sum(1 for o in oceans if res["G1_detrended"][o]["r_mean_perm"] > 0 and res["G1_detrended"][o]["p_day_perm"] <= 0.05) >= 2
        g2_ok = sum(1 for o in oceans if res["G2_min50ms"][o]["r_mean"] > 0 and res["G2_min50ms"][o]["p_day"] <= 0.05) >= 2
        if g1_ok and g2_ok:
            return "CROSS_OCEAN_TEMPO_PERSISTENT"
    return "INCONCLUSIVE"


def self_test() -> None:
    rng = np.random.default_rng(20261225)

    def make_synth(mode: str) -> list[tuple[str, str, str, int, tuple, list[float]]]:
        recs = []
        for d in range(30):
            dt = f"2020-01-{d+1:02d}"
            n = 80
            if mode == "iid":
                xs = rng.normal(0.0, 0.15, size=n)
            elif mode == "ar1":
                xs = np.zeros(n)
                xs[0] = rng.normal(0.0, 0.15)
                for i in range(1, n):
                    xs[i] = 0.55 * xs[i - 1] + rng.normal(0.0, 0.12)
            else:  # pure linear drift + iid noise
                xs = np.linspace(-0.4, 0.4, n) + rng.normal(0.0, 0.08, size=n)
            for i, v in enumerate(xs):
                dur = math.exp(v)
                recs.append((dt, "G1", "4R", 3, (i,), [dur / 3.0, dur / 3.0, dur / 3.0]))
        return recs

    r_iid = score_dataset(make_synth("iid"), 0.0, "all", False)
    assert abs(r_iid["r_mean"]) < 0.03 and r_iid["p_day"] > 0.10, f"IID failed: {r_iid}"

    ar_recs = make_synth("ar1")
    r_ar = score_dataset(ar_recs, 0.0, "all", False)
    r_ar_det = score_dataset(ar_recs, 0.0, "all", True)
    assert r_ar["r_mean"] > 0.35 and r_ar["p_day"] < 0.01, f"AR1 raw failed: {r_ar}"
    assert r_ar_det["r_mean_perm"] > 0.25 and r_ar_det["p_day_perm"] < 0.01, f"AR1 det failed: {r_ar_det}"

    dr_recs = make_synth("drift")
    r_dr = score_dataset(dr_recs, 0.0, "all", False)
    r_dr_det = score_dataset(dr_recs, 0.0, "all", True)
    assert r_dr["r_mean"] > 0.30, f"Drift raw failed: {r_dr}"
    assert abs(r_dr_det["r_mean_perm"]) < 0.05, f"Drift detrend failed: {r_dr_det}"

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
    s01, n2d = load_s01(args.data_dir / "DominicaCodas.csv")
    s19a = load_s19a(args.data_dir / "S19A.csv", n2d)

    datasets = {"S02": s02, "S782M": s782m, "S01": s01, "S19A": s19a}
    specs = {
        "P1_raw": (0.0, "all", False),
        "G1_detrended": (0.0, "all", True),
        "G2_min50ms": (0.050, "all", False),
        "G3_even": (0.0, "even", False),
        "G4_uneven": (0.0, "uneven", False),
    }
    res: dict = {"sha256": got_shas}
    for sname, (mi, ef, det) in specs.items():
        res[sname] = {dname: score_dataset(recs, mi, ef, det) for dname, recs in datasets.items()}
    res["verdict"] = decide_verdict(res)

    if args.json_out:
        args.json_out.parent.mkdir(parents=True, exist_ok=True)
        args.json_out.write_text(json.dumps(res, indent=2) + "\n", encoding="utf-8")

    print(f"VERDICT: {res['verdict']}")
    for sname in specs:
        print(f"--- {sname} ---")
        for dname in ("S02", "S782M", "S01", "S19A"):
            d = res[sname][dname]
            extra = ""
            if "r_mean_perm" in d:
                extra = f" | perm_det={d['r_mean_perm']:+.6f} p_perm={d['p_day_perm']:.6f} pos_p={d['n_pos_days_perm']}/{d['n_days']}"
            print(
                f"  {dname:5s}: days={d['n_days']:3d} cells={d['n_cells']:4d} codas={d['n_codas']:5d} "
                f"r_mean={d['r_mean']:+.6f} p_day={d['p_day']:.6f} pos={d['n_pos_days']}/{d['n_days']} "
                f"CI95=[{d['ci95_lo']:+.6f}, {d['ci95_hi']:+.6f}]{extra}"
            )
    return 0


if __name__ == "__main__":
    sys.exit(main())
