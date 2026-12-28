#!/usr/bin/env python3
"""Score coda click count (m) vs relative duration variability SD(ln Duration) across S02, S782M, S01, and overlapping S19A."""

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
    resolved = [(dt or modal_dt.get(tag), tag, ct, m, ic) for tag, ct, m, ic, dt in raw19 if (dt or modal_dt.get(tag))]
    by_dm: dict[tuple[str, int], list[int]] = defaultdict(list)
    for idx, (rdt, tag, ct, m, ic) in enumerate(resolved):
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
    s19a = [row for idx, row in enumerate(resolved) if idx not in dup]
    return {"S02": s02, "S782M": s782m, "S01": s01, "S19A": s19a}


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
    if len(x) < 3 or len(set(x)) < 2:
        return None
    rx, ry = avg_ranks(x), avg_ranks(y)
    dx, dy = rx - np.mean(rx), ry - np.mean(ry)
    denom = float(np.sqrt(np.dot(dx, dx) * np.dot(dy, dy)))
    if denom <= 1e-12:
        return None
    return float(np.dot(dx, dy) / denom)


def slope_ln_x(x: list[float], y: list[float]) -> float | None:
    if len(x) < 3 or len(set(x)) < 2:
        return None
    lx = np.log(np.asarray(x, dtype=float))
    ya = np.asarray(y, dtype=float)
    dx = lx - np.mean(lx)
    dy = ya - np.mean(ya)
    sxx = float(np.dot(dx, dx))
    if sxx <= 1e-12:
        return None
    return float(np.dot(dx, dy) / sxx)


def day_stats(vals: list[float], seed: int) -> dict:
    if not vals:
        return {"days": 0, "mean_stat": None, "p_day": None, "pos_days": 0, "ci95": [None, None]}
    arr = np.asarray(vals, dtype=float)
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
        "mean_stat": obs,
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

    by_day: dict[str, list[tuple[float, float, int]]] = defaultdict(list)
    for (dt, g, ct, m), ics_list in cells.items():
        if len(ics_list) < 15:
            continue
        mat = np.asarray(ics_list, dtype=float)
        if spec == "G3":
            means = np.mean(mat, axis=0)
            if float(np.max(means) / np.min(means)) > 1.5:
                continue
        y = np.log(np.sum(mat, axis=1))
        if spec == "G1":
            q1, q3 = np.percentile(y, [25.0, 75.0])
            disp = float(q3 - q1)
        else:
            disp = float(np.std(y, ddof=1))
        by_day[dt].append((float(m), disp, len(ics_list)))

    day_vals = []
    n_cells = 0
    n_codas = 0
    for dt in sorted(by_day.keys()):
        items = by_day[dt]
        ms = [x[0] for x in items]
        ds = [x[1] for x in items]
        val = slope_ln_x(ms, ds) if spec == "G4" else spearman_rho(ms, ds)
        if val is not None:
            day_vals.append(val)
            n_cells += len(items)
            n_codas += sum(x[2] for x in items)

    st = day_stats(day_vals, seed)
    st["cells"] = n_cells
    st["codas"] = n_codas
    return st


def self_test() -> None:
    rng = np.random.default_rng(47)
    rows = []
    for d in range(1, 21):
        dt = f"2026-02-{d:02d}"
        for m in (2, 4, 6, 8):
            # Independent ICIs -> SD(ln(sum)) shrinks ~ 1/sqrt(m)
            for _ in range(30):
                ic = [float(math.exp(rng.normal(0.0, 0.25))) for _ in range(m)]
                rows.append((dt, "G1", f"{m + 1}R", m, ic))
    res = evaluate_dataset(rows, "P1", SEED)
    assert res["days"] == 20 and res["mean_stat"] < -0.5 and res["p_day"] < 0.005, res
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

    p1_ind = [out["results"]["P1"][k] for k in ("S02", "S782M", "S01")]
    g1_ind = [out["results"]["G1"][k] for k in ("S02", "S782M", "S01")]
    g2_ind = [out["results"]["G2"][k] for k in ("S02", "S782M", "S01")]
    same_sign_p1 = all(x["mean_stat"] is not None for x in p1_ind) and (
        all(x["mean_stat"] > 0 for x in p1_ind) or all(x["mean_stat"] < 0 for x in p1_ind)
    )
    sig_p1 = all(x["p_day"] is not None and x["p_day"] < 0.01 for x in p1_ind)
    sign_ref = 1 if (p1_ind[0]["mean_stat"] or 0.0) > 0 else -1
    g1_ok = all(x["mean_stat"] is not None and (x["mean_stat"] * sign_ref > 0) for x in g1_ind)
    g2_ok = all(x["mean_stat"] is not None and (x["mean_stat"] * sign_ref > 0) for x in g2_ind)
    out["verdict"] = "SUPPORTED" if (same_sign_p1 and sig_p1 and g1_ok and g2_ok) else "NOT_SUPPORTED"

    if args.json_out:
        args.json_out.parent.mkdir(parents=True, exist_ok=True)
        args.json_out.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(out, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
