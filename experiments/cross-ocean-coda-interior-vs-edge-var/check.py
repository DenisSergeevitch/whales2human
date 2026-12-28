#!/usr/bin/env python3
"""Independent pure-Python stdlib verifier for cross-ocean-coda-interior-vs-edge-var."""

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


def lin_q(svals: list[float], p: float) -> float:
    pos = p * (len(svals) - 1)
    lo = int(math.floor(pos))
    hi = int(math.ceil(pos))
    if lo == hi:
        return svals[lo]
    f = pos - lo
    return svals[lo] * (1.0 - f) + svals[hi] * f


def sd1(xs: list[float]) -> float:
    n = len(xs)
    mu = sum(xs) / n
    return math.sqrt(sum((v - mu) ** 2 for v in xs) / (n - 1))


def load_all(data_dir: Path) -> dict[str, list[tuple[str, str, str, int, list[float]]]]:
    s02 = []
    with (data_dir / "pacific_coda_data.csv").open("r", encoding="utf-8", errors="replace", newline="") as f:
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
    with (data_dir / "med.csv").open("r", encoding="utf-8", errors="replace", newline="") as f:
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
        raise ValueError("Empty S01 codaNUM2018 date lookup (check BOM / utf-8-sig)")

    raw19 = []
    td: dict[str, Counter] = defaultdict(Counter)
    with (data_dir / "S19A.csv").open("r", encoding="utf-8", errors="replace", newline="") as f:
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
    return {"S02": s02, "S782M": s782m, "S01": s01, "S19A": s19a}


def eval_ds(recs: list[tuple[str, str, str, int, list[float]]], min_ici: float, ef: str, sm: str) -> dict:
    cells: dict[tuple[str, str, str, int], list[list[float]]] = defaultdict(list)
    for dt, g, ct, m, ic in recs:
        if min_ici > 0.0 and min(ic) <= min_ici:
            continue
        cells[(dt, g, ct, m)].append(ic)
    day_v: dict[str, list[float]] = defaultdict(list)
    nc = 0
    nco = 0
    for (dt, g, ct, m) in sorted(cells):
        rows = cells[(dt, g, ct, m)]
        if len(rows) < 10:
            continue
        means = [sum(r[k] for r in rows) / len(rows) for k in range(m)]
        ratio = max(means) / min(means)
        if ef == "even" and ratio > 1.5:
            continue
        if ef == "uneven" and ratio <= 1.5:
            continue
        scales = []
        for k in range(m):
            col = [math.log(r[k]) for r in rows]
            if sm == "sd":
                scales.append(sd1(col))
            else:
                sc = sorted(col)
                scales.append(lin_q(sc, 0.75) - lin_q(sc, 0.25))
        s_int = sum(scales[1:-1]) / (m - 2)
        s_edge = 0.5 * (scales[0] + scales[-1])
        if s_int <= 0.0 or s_edge <= 0.0:
            continue
        day_v[dt].append(math.log(s_int / s_edge))
        nc += 1
        nco += len(rows)
    if not day_v:
        return {"n_days": 0, "n_cells": 0, "n_codas": 0, "v_mean": 0.0}
    dmeans = [sum(day_v[d]) / len(day_v[d]) for d in sorted(day_v)]
    return {"n_days": len(dmeans), "n_cells": nc, "n_codas": nco, "v_mean": sum(dmeans) / len(dmeans)}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", type=Path, required=True)
    ap.add_argument("--score-json", type=Path, required=True)
    args = ap.parse_args()

    score = json.loads(args.score_json.read_text(encoding="utf-8"))
    ds = load_all(args.data_dir)
    specs = {
        "P1": (0.0, "all", "sd"),
        "G1_min50ms": (0.050, "all", "sd"),
        "G2_even": (0.0, "even", "sd"),
        "G3_uneven": (0.0, "uneven", "sd"),
        "G4_iqr": (0.0, "all", "iqr"),
    }
    max_diff = 0.0
    for sname, (mi, ef, sm) in specs.items():
        for dname in ("S02", "S782M", "S01", "S19A"):
            got = eval_ds(ds[dname], mi, ef, sm)
            exp = score[sname][dname]
            for ck in ("n_days", "n_cells", "n_codas"):
                if got[ck] != exp[ck]:
                    raise AssertionError(f"{sname}.{dname}.{ck} mismatch: {got[ck]} != {exp[ck]}")
            diff = abs(got["v_mean"] - exp["v_mean"])
            max_diff = max(max_diff, diff)
            if diff >= 1e-9:
                raise AssertionError(f"{sname}.{dname}.v_mean diff {diff} >= 1e-9")
    print(f"CHECK PASSED (pure Python stdlib, max_diff={max_diff:.3e})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
