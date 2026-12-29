#!/usr/bin/env python3
"""Score first-interval vs final-interval excess timing variability in regular (even) codas."""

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


def load_tables(data_dir: Path) -> dict[str, list[tuple[str, str, str, int, list[float]]]]:
    s02 = []
    with (data_dir / "pacific_coda_data.csv").open("r", encoding="utf-8-sig", errors="replace", newline="") as f:
        for r in csv.DictReader(f):
            dt, grp, ct = (r.get("date") or "").strip(), (r.get("grpvar") or "").strip(), (r.get("coda_type") or "").strip()
            if not dt or not grp or not ct or ct == "#N/A":
                continue
            try:
                m = int(float(r.get("nclicks", "0"))) - 1
            except ValueError:
                continue
            if m >= 4:
                ic = extract_icis(r, m)
                if ic:
                    s02.append((dt, grp, ct, m, ic))

    s782m = []
    with (data_dir / "med.csv").open("r", encoding="utf-8-sig", errors="replace", newline="") as f:
        for r in csv.DictReader(f):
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
            if m >= 4:
                ic = extract_icis(r, m)
                if ic:
                    s782m.append((dt, grp, ct, m, ic))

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
            if m >= 4:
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
            if m >= 4:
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
    return {"S02": s02, "S01": s01, "S782M": s782m, "S19A": s19a}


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


def score_ds(recs: list[tuple[str, str, str, int, list[float]]], min_ici: float, min_m: int, use_iqr: bool) -> dict:
    cells: dict[tuple[str, str, str, int], list[list[float]]] = defaultdict(list)
    for dt, g, ct, m, ic in recs:
        if m < min_m:
            continue
        if min_ici > 0.0 and min(ic) <= min_ici:
            continue
        cells[(dt, g, ct, m)].append(ic)

    d_first: dict[str, list[float]] = defaultdict(list)
    d_last: dict[str, list[float]] = defaultdict(list)
    d_diff: dict[str, list[float]] = defaultdict(list)
    nc = 0
    nco = 0

    for (dt, g, ct, m) in sorted(cells):
        mat = np.asarray(cells[(dt, g, ct, m)], dtype=np.float64)
        if len(mat) < 10:
            continue
        cmeans = np.mean(mat, axis=0)
        if float(np.max(cmeans) / np.min(cmeans)) > 1.5:
            continue
        lmat = np.log(mat)
        if use_iqr:
            scales = np.quantile(lmat, 0.75, axis=0, method="linear") - np.quantile(lmat, 0.25, axis=0, method="linear")
        else:
            scales = np.std(lmat, axis=0, ddof=1)
        s1, sm, sint = float(scales[0]), float(scales[-1]), float(np.mean(scales[1:-1]))
        if s1 <= 0.0 or sm <= 0.0 or sint <= 0.0:
            continue
        d_first[dt].append(math.log(s1 / sint))
        d_last[dt].append(math.log(sm / sint))
        d_diff[dt].append(math.log(sm / s1))
        nc += 1
        nco += len(mat)

    days = sorted(d_first)
    if not days:
        return {"n_days": 0, "n_cells": 0, "n_codas": 0, "v_first": 0.0, "p_first": 1.0, "v_last": 0.0, "p_last": 1.0, "v_diff": 0.0, "p_diff": 1.0}
    af = np.asarray([float(np.mean(d_first[d])) for d in days], dtype=np.float64)
    al = np.asarray([float(np.mean(d_last[d])) for d in days], dtype=np.float64)
    ad = np.asarray([float(np.mean(d_diff[d])) for d in days], dtype=np.float64)
    f_lo, f_hi = boot_ci(af, SEED)
    l_lo, l_hi = boot_ci(al, SEED)
    d_lo, d_hi = boot_ci(ad, SEED)
    return {
        "n_days": int(len(days)),
        "n_cells": int(nc),
        "n_codas": int(nco),
        "v_first": float(np.mean(af)),
        "p_first": sign_flip_p(af, SEED),
        "ci_first": [f_lo, f_hi],
        "pos_first": int(np.sum(af > 0.0)),
        "v_last": float(np.mean(al)),
        "p_last": sign_flip_p(al, SEED),
        "ci_last": [l_lo, l_hi],
        "pos_last": int(np.sum(al > 0.0)),
        "v_diff": float(np.mean(ad)),
        "p_diff": sign_flip_p(ad, SEED),
        "ci_diff": [d_lo, d_hi],
        "pos_diff": int(np.sum(ad > 0.0)),
    }


def decide_verdict(res: dict) -> str:
    p1_02, p1_01 = res["P1"]["S02"], res["P1"]["S01"]
    last_pass = (
        p1_02["v_last"] >= 0.08 and p1_02["p_last"] <= 0.01
        and p1_01["v_last"] >= 0.08 and p1_01["p_last"] <= 0.01
        and res["G1_min50ms"]["S02"]["v_last"] > 0 and res["G1_min50ms"]["S02"]["p_last"] <= 0.025
        and res["G1_min50ms"]["S01"]["v_last"] > 0 and res["G1_min50ms"]["S01"]["p_last"] <= 0.025
        and res["G2_iqr"]["S02"]["v_last"] > 0 and res["G2_iqr"]["S02"]["p_last"] <= 0.025
        and res["G2_iqr"]["S01"]["v_last"] > 0 and res["G2_iqr"]["S01"]["p_last"] <= 0.025
    )
    first_pass = (
        p1_02["v_first"] >= 0.08 and p1_02["p_first"] <= 0.01
        and p1_01["v_first"] >= 0.08 and p1_01["p_first"] <= 0.01
        and res["G1_min50ms"]["S02"]["v_first"] > 0 and res["G1_min50ms"]["S02"]["p_first"] <= 0.025
        and res["G1_min50ms"]["S01"]["v_first"] > 0 and res["G1_min50ms"]["S01"]["p_first"] <= 0.025
        and res["G2_iqr"]["S02"]["v_first"] > 0 and res["G2_iqr"]["S02"]["p_first"] <= 0.025
        and res["G2_iqr"]["S01"]["v_first"] > 0 and res["G2_iqr"]["S01"]["p_first"] <= 0.025
    )
    if last_pass or first_pass:
        return "EVEN_EDGE_VAR_EXCESS"
    any_weak_last = p1_02["v_last"] >= 0.05 and p1_02["p_last"] <= 0.05 and p1_01["v_last"] >= 0.05 and p1_01["p_last"] <= 0.05
    any_weak_first = p1_02["v_first"] >= 0.05 and p1_02["p_first"] <= 0.05 and p1_01["v_first"] >= 0.05 and p1_01["p_first"] <= 0.05
    if not (any_weak_last or any_weak_first):
        return "NOT_SUPPORTED"
    return "INCONCLUSIVE"


def self_test() -> None:
    rng = np.random.default_rng(20261225)

    def make(s1: float, sint: float, sm: float) -> list[tuple[str, str, str, int, list[float]]]:
        out = []
        for d in range(30):
            dt = f"2020-01-{d+1:02d}"
            for _ in range(30):
                sds = [s1, sint, sint, sint, sm]
                out.append((dt, "G1", "6R", 5, [math.exp(math.log(0.20) + rng.normal(0.0, s)) for s in sds]))
        return out

    r0 = score_ds(make(0.10, 0.10, 0.10), 0.0, 4, False)
    assert r0["p_first"] > 0.10 and r0["p_last"] > 0.10, f"Uniform failed: {r0}"
    rl = score_ds(make(0.10, 0.10, 0.20), 0.0, 4, False)
    assert rl["v_last"] > 0.5 and rl["v_diff"] > 0.5 and abs(rl["v_first"]) < 0.1, f"Final failed: {rl}"
    rf = score_ds(make(0.20, 0.10, 0.10), 0.0, 4, False)
    assert rf["v_first"] > 0.5 and rf["v_diff"] < -0.5, f"First failed: {rf}"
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
        "P1": (0.0, 4, False),
        "G1_min50ms": (0.050, 4, False),
        "G2_iqr": (0.0, 4, True),
        "G3_m5": (0.0, 5, False),
    }
    res: dict = {"sha256": got_shas}
    for sname, (mi, mm, iqr) in specs.items():
        res[sname] = {dn: score_ds(ds[dn], mi, mm, iqr) for dn in ("S02", "S01", "S782M", "S19A")}
    res["verdict"] = decide_verdict(res)

    if args.json_out:
        args.json_out.parent.mkdir(parents=True, exist_ok=True)
        args.json_out.write_text(json.dumps(res, indent=2) + "\n", encoding="utf-8")

    print(f"VERDICT: {res['verdict']}")
    for sname in specs:
        print(f"--- {sname} ---")
        for dn in ("S02", "S01", "S782M", "S19A"):
            d = res[sname][dn]
            print(
                f"  {dn:5s}: d={d['n_days']:2d} c={d['n_cells']:3d} n={d['n_codas']:4d} | "
                f"v_first={d['v_first']:+.4f} (p={d['p_first']:.4f}) | "
                f"v_last={d['v_last']:+.4f} (p={d['p_last']:.4f}) | "
                f"v_diff={d['v_diff']:+.4f} (p={d['p_diff']:.4f})"
            )
    return 0


if __name__ == "__main__":
    sys.exit(main())
