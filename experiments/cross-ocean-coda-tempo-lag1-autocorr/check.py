#!/usr/bin/env python3
"""Independent pure-Python stdlib verifier for cross-ocean-coda-tempo-lag1-autocorr."""

from __future__ import annotations

import argparse
import csv
import json
import math
import sys
from collections import Counter, defaultdict
from pathlib import Path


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
    out: list[float] = []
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


def sfloat(s: str, default: float) -> float:
    try:
        x = float(s)
        return x if math.isfinite(x) else default
    except (ValueError, TypeError):
        return default


def lag1_r(xs: list[float]) -> float | None:
    n = len(xs)
    mu = sum(xs) / n
    xc = [v - mu for v in xs]
    den = sum(v * v for v in xc)
    if den <= 1e-18:
        return None
    num = sum(xc[i] * xc[i + 1] for i in range(n - 1))
    return num / den


def detrend_lin(xs: list[float]) -> list[float]:
    n = len(xs)
    t_mu = (n - 1) / 2.0
    x_mu = sum(xs) / n
    s_tt = sum((i - t_mu) ** 2 for i in range(n))
    s_tx = sum((i - t_mu) * (xs[i] - x_mu) for i in range(n))
    b = s_tx / s_tt
    return [(xs[i] - x_mu) - b * (i - t_mu) for i in range(n)]


def load_all(data_dir: Path) -> dict[str, list[tuple[str, str, str, int, tuple, list[float]]]]:
    s02 = []
    with (data_dir / "pacific_coda_data.csv").open("r", encoding="utf-8", errors="replace", newline="") as f:
        for idx, r in enumerate(csv.DictReader(f)):
            dt, grp, ct = (r.get("date") or "").strip(), (r.get("grpvar") or "").strip(), (r.get("coda_type") or "").strip()
            if not dt or not grp or not ct or ct == "#N/A":
                continue
            try:
                m = int(float(r.get("nclicks", "0"))) - 1
            except ValueError:
                continue
            if m >= 2:
                ic = extract_icis(r, m)
                if ic:
                    s02.append((dt, grp, ct, m, (idx,), ic))

    s782m = []
    with (data_dir / "med.csv").open("r", encoding="utf-8", errors="replace", newline="") as f:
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
            if m >= 2:
                ic = extract_icis(r, m)
                if ic:
                    s782m.append((dt, grp, ct, m, (sfloat(r.get("file", ""), float(idx)), sfloat(r.get("codanum", ""), float(idx)), idx), ic))

    s01 = []
    n2d: dict[str, str] = {}
    with (data_dir / "DominicaCodas.csv").open("r", encoding="utf-8-sig", errors="replace", newline="") as f:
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
            if m >= 2:
                ic = extract_icis(r, m)
                if ic:
                    s01.append((dt, u, ct, m, (sfloat(cn, float(idx)), idx), ic))
    if not n2d:
        raise ValueError("Empty S01 codaNUM2018 date lookup (check BOM / utf-8-sig)")

    raw19 = []
    td: dict[str, Counter] = defaultdict(Counter)
    with (data_dir / "S19A.csv").open("r", encoding="utf-8", errors="replace", newline="") as f:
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
            if m >= 2:
                ic = extract_icis(r, m)
                tsto = sfloat(r.get("TsTo", ""), float("nan"))
                if ic and math.isfinite(tsto):
                    if cn in n2d:
                        td[tag][n2d[cn]] += 1
                    raw19.append((tag, ct, m, (tsto, idx), ic, parse_dmy(r.get("Date", ""))))

    mdt = {t: c.most_common(1)[0][0] for t, c in td.items() if c}
    res19 = [(mdt.get(t) or fb, t, ct, m, sk, ic) for t, ct, m, sk, ic, fb in raw19 if (mdt.get(t) or fb)]
    by_dm: dict[tuple[str, int], list[int]] = defaultdict(list)
    for i, (dt, t, ct, m, sk, ic) in enumerate(res19):
        by_dm[(dt, m)].append(i)
    dups: set[int] = set()
    for idxs in by_dm.values():
        for a in range(len(idxs)):
            ia = idxs[a]
            _, ta, _, _, _, ica = res19[ia]
            for b in range(a + 1, len(idxs)):
                ib = idxs[b]
                _, tb, _, _, _, icb = res19[ib]
                if ta != tb and max(abs(x - y) for x, y in zip(ica, icb)) <= 0.002:
                    dups.add(ia)
                    dups.add(ib)
    s19a = [res19[i] for i in range(len(res19)) if i not in dups]
    return {"S02": s02, "S782M": s782m, "S01": s01, "S19A": s19a}


def eval_ds(recs: list[tuple[str, str, str, int, tuple, list[float]]], min_ici: float, ef: str, det: bool) -> dict:
    cells: dict[tuple[str, str, str, int], list[tuple[tuple, list[float]]]] = defaultdict(list)
    for dt, g, ct, m, sk, ic in recs:
        if min_ici > 0.0 and min(ic) <= min_ici:
            continue
        cells[(dt, g, ct, m)].append((sk, ic))
    day_v: dict[str, list[float]] = defaultdict(list)
    nc = 0
    nco = 0
    for (dt, g, ct, m) in sorted(cells):
        items = cells[(dt, g, ct, m)]
        if len(items) < 10:
            continue
        items.sort(key=lambda p: p[0])
        rows = [p[1] for p in items]
        means = [sum(r[k] for r in rows) / len(rows) for k in range(m)]
        ratio = max(means) / min(means)
        if ef == "even" and ratio > 1.5:
            continue
        if ef == "uneven" and ratio <= 1.5:
            continue
        xs = [math.log(sum(r)) for r in rows]
        r = lag1_r(detrend_lin(xs) if det else xs)
        if r is None:
            continue
        day_v[dt].append(r + 1.0 / len(xs))
        nc += 1
        nco += len(xs)
    if not day_v:
        return {"n_days": 0, "n_cells": 0, "n_codas": 0, "r_mean": 0.0}
    dmeans = [sum(day_v[d]) / len(day_v[d]) for d in sorted(day_v)]
    return {"n_days": len(dmeans), "n_cells": nc, "n_codas": nco, "r_mean": sum(dmeans) / len(dmeans)}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", type=Path, required=True)
    ap.add_argument("--score-json", type=Path, required=True)
    args = ap.parse_args()

    score = json.loads(args.score_json.read_text(encoding="utf-8"))
    ds = load_all(args.data_dir)
    specs = {
        "P1_raw": (0.0, "all", False),
        "G1_detrended": (0.0, "all", True),
        "G2_min50ms": (0.050, "all", False),
        "G3_even": (0.0, "even", False),
        "G4_uneven": (0.0, "uneven", False),
    }
    max_diff = 0.0
    for sname, (mi, ef, det) in specs.items():
        for dname in ("S02", "S782M", "S01", "S19A"):
            got = eval_ds(ds[dname], mi, ef, det)
            exp = score[sname][dname]
            for ck in ("n_days", "n_cells", "n_codas"):
                if got[ck] != exp[ck]:
                    raise AssertionError(f"{sname}.{dname}.{ck} mismatch: {got[ck]} != {exp[ck]}")
            diff = abs(got["r_mean"] - exp["r_mean"])
            max_diff = max(max_diff, diff)
            if diff >= 1e-9:
                raise AssertionError(f"{sname}.{dname}.r_mean diff {diff} >= 1e-9")
    print(f"CHECK PASSED (pure Python stdlib, max_diff={max_diff:.3e})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
