#!/usr/bin/env python3
"""Score phrase-final lengthening inside regular (even) sperm whale codas."""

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
            if m >= 3:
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
            if m >= 3:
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
            if m >= 3:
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
            if m >= 3:
                ic = extract_icis(r, m)
                if ic:
                    if cn in n2d:
                        td[tag][n2d[cn]] += 1
                    raw19.append((tag, ct, m, ic, parse_dmy(r.get("Date", ""))))
    mdt = {t: c.most_common(1)[0][0] for t, c in td.items() if c}
    res19 = [(mdt.get(t) or fb, t, ct, m, ic) for t, ct, m, ic, fb in raw19 if (mdt.get(t) or fb)]
    by_dm: dict[tuple[str, int], list[int]] = defaultdict(list)
    for i, (dt, t, ct, m, ic) in enumerate(res19):
        by_dm[(dt, m)].append(i)
    dups: set[int] = set()
    for idxs in by_dm.values():
        for a in range(len(idxs)):
            ia = idxs[a]
            _, ta, _, _, ica = res19[ia]
            for b in range(a + 1, len(idxs)):
                ib = idxs[b]
                _, tb, _, _, icb = res19[ib]
                if ta != tb and max(abs(x - y) for x, y in zip(ica, icb)) <= 0.002:
                    dups.add(ia)
                    dups.add(ib)
    s19a = [res19[i] for i in range(len(res19)) if i not in dups]
    return {"S02": s02, "S782M": s782m, "S01": s01, "S19A": s19a}


def sign_flip_p(vals: np.ndarray, seed: int) -> float:
    if len(vals) == 0:
        return 1.0
    obs = abs(float(np.mean(vals)))
    rng = np.random.default_rng(seed)
    signs = rng.choice(np.array([-1.0, 1.0]), size=(10000, len(vals)))
    flips = np.mean(signs * vals[None, :], axis=1)
    return float((int(np.sum(np.abs(flips) >= obs - 1e-15)) + 1) / 10001)


def boot_ci(vals: np.ndarray, seed: int) -> tuple[float, float]:
    if len(vals) == 0:
        return 0.0, 0.0
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(vals), size=(2000, len(vals)))
    lo, hi = np.quantile(np.mean(vals[idx], axis=1), [0.025, 0.975], method="linear")
    return float(lo), float(hi)


def score_ds(recs: list[tuple[str, str, str, int, list[float]]], min_ici: float, mode: str) -> dict:
    min_m = 4 if mode == "interior" else 3
    cells: dict[tuple[str, str, str, int], list[list[float]]] = defaultdict(list)
    for dt, g, ct, m, ic in recs:
        if m < min_m or (min_ici > 0.0 and min(ic) <= min_ici):
            continue
        cells[(dt, g, ct, m)].append(ic)

    day_v: dict[str, list[float]] = defaultdict(list)
    nc = nco = 0
    for (dt, g, ct, m) in sorted(cells):
        mat = np.asarray(cells[(dt, g, ct, m)], dtype=np.float64)
        if len(mat) < 10:
            continue
        cmeans = np.mean(mat, axis=0)
        if float(np.max(cmeans) / np.min(cmeans)) > 1.5:
            continue
        if mode == "prev_all":
            ref = np.mean(mat[:, :-1], axis=1)
        elif mode == "interior":
            ref = np.mean(mat[:, 1:-1], axis=1)
        else:  # last_step
            ref = mat[:, -2]
        vals = np.log(mat[:, -1] / ref)
        day_v[dt].append(float(np.mean(vals)))
        nc += 1
        nco += len(mat)

    days = sorted(day_v)
    if not days:
        return {"n_days": 0, "n_cells": 0, "n_codas": 0, "L_mean": 0.0, "p_day": 1.0, "ci95": [0.0, 0.0], "pos_days": 0}
    arr = np.asarray([float(np.mean(day_v[d])) for d in days], dtype=np.float64)
    lo, hi = boot_ci(arr, SEED)
    return {
        "n_days": int(len(days)),
        "n_cells": int(nc),
        "n_codas": int(nco),
        "L_mean": float(np.mean(arr)),
        "p_day": sign_flip_p(arr, SEED),
        "ci95": [lo, hi],
        "pos_days": int(np.sum(arr > 0.0)),
    }


def decide_verdict(res: dict) -> str:
    p02, p782, p01 = res["P1"]["S02"], res["P1"]["S782M"], res["P1"]["S01"]
    if p02["L_mean"] * p01["L_mean"] < 0:
        return "NOT_SUPPORTED"
    not_sup = sum(1 for d in (p02, p782, p01) if d["p_day"] > 0.05 or abs(d["L_mean"]) < 0.01)
    if not_sup >= 2:
        return "NOT_SUPPORTED"
    s = 1 if p02["L_mean"] > 0 else -1
    if (
        abs(p02["L_mean"]) >= 0.03 and p02["p_day"] <= 0.01
        and abs(p01["L_mean"]) >= 0.03 and p01["p_day"] <= 0.01
        and p782["L_mean"] * s > 0
        and res["G1_min50ms"]["S02"]["L_mean"] * s > 0 and res["G1_min50ms"]["S02"]["p_day"] <= 0.025
        and res["G1_min50ms"]["S01"]["L_mean"] * s > 0 and res["G1_min50ms"]["S01"]["p_day"] <= 0.025
        and res["G3_last_step"]["S02"]["L_mean"] * s > 0 and res["G3_last_step"]["S02"]["p_day"] <= 0.025
        and res["G3_last_step"]["S01"]["L_mean"] * s > 0 and res["G3_last_step"]["S01"]["p_day"] <= 0.025
    ):
        return "EVEN_FINAL_LENGTHENING_ASYMMETRIC"
    return "INCONCLUSIVE"


def self_test() -> None:
    rng = np.random.default_rng(20261226)

    def make(mult: float) -> list[tuple[str, str, str, int, list[float]]]:
        out = []
        for d in range(30):
            dt = f"2020-01-{d+1:02d}"
            for _ in range(25):
                base = [0.20, 0.20, 0.20, 0.20 * mult]
                ic = [b * math.exp(rng.normal(0.0, 0.02)) for b in base]
                out.append((dt, "G1", "5R", 4, ic))
        return out

    r0 = score_ds(make(1.0), 0.0, "prev_all")
    assert r0["p_day"] > 0.10, f"Isochronous failed: {r0}"
    rp = score_ds(make(1.10), 0.0, "prev_all")
    assert rp["L_mean"] > 0.08 and rp["p_day"] < 0.01, f"Lengthening failed: {rp}"
    rn = score_ds(make(0.90), 0.0, "prev_all")
    assert rn["L_mean"] < -0.08 and rn["p_day"] < 0.01, f"Shortening failed: {rn}"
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

    ds = load_tables(args.data_dir)
    specs = {
        "P1": (0.0, "prev_all"),
        "G1_min50ms": (0.050, "prev_all"),
        "G2_interior": (0.0, "interior"),
        "G3_last_step": (0.0, "last_step"),
    }
    res: dict = {"sha256": got_shas}
    for sn, (mi, md) in specs.items():
        res[sn] = {dn: score_ds(ds[dn], mi, md) for dn in ("S02", "S782M", "S01", "S19A")}
    res["verdict"] = decide_verdict(res)

    if args.json_out:
        args.json_out.parent.mkdir(parents=True, exist_ok=True)
        args.json_out.write_text(json.dumps(res, indent=2) + "\n", encoding="utf-8")

    print(f"VERDICT: {res['verdict']}")
    for sn in specs:
        print(f"--- {sn} ---")
        for dn in ("S02", "S782M", "S01", "S19A"):
            d = res[sn][dn]
            print(
                f"  {dn:5s}: d={d['n_days']:3d} c={d['n_cells']:3d} n={d['n_codas']:4d} | "
                f"L_mean={d['L_mean']:+.6f} p_day={d['p_day']:.6f} pos={d['pos_days']}/{d['n_days']} "
                f"CI95=[{d['ci95'][0]:+.6f}, {d['ci95'][1]:+.6f}]"
            )
    return 0


if __name__ == "__main__":
    sys.exit(main())
