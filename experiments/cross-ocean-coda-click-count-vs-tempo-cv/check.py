#!/usr/bin/env python3
"""Independent pure-Python stdlib verifier for cross-ocean coda click count vs relative duration variability."""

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


def get_icis(row: dict, m: int) -> list[float] | None:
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


def pct_type7(vals: list[float], p: float) -> float:
    s = sorted(vals)
    idx = (len(s) - 1) * (p / 100.0)
    lo, hi = int(math.floor(idx)), int(math.ceil(idx))
    return s[lo] if lo == hi else s[lo] + (idx - lo) * (s[hi] - s[lo])


def load_all(data_dir: Path) -> dict[str, list[tuple[str, str, str, int, list[float]]]]:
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
                ic = get_icis(r, m)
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
                ic = get_icis(r, m)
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
                ic = get_icis(r, m)
                if ic:
                    s01.append((dt, u, ct, m, ic))
    if not n2d:
        raise ValueError("Empty S01 lookup")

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
            ic = get_icis(r, m)
            if not ic:
                continue
            dt = n2d.get(cn)
            if dt:
                td[tag][dt] += 1
            raw19.append((tag, ct, m, ic, dt))

    modal = {t: c.most_common(1)[0][0] for t, c in td.items() if c}
    res = [(dt or modal.get(tag), tag, ct, m, ic) for tag, ct, m, ic, dt in raw19 if (dt or modal.get(tag))]
    by_dm: dict[tuple[str, int], list[int]] = defaultdict(list)
    for idx, (rdt, tag, ct, m, ic) in enumerate(res):
        by_dm[(rdt, m)].append(idx)
    dup = set()
    for idxs in by_dm.values():
        for a_i in range(len(idxs)):
            i = idxs[a_i]
            for b_i in range(a_i + 1, len(idxs)):
                j = idxs[b_i]
                if res[i][1] != res[j][1] and max(abs(x - y) for x, y in zip(res[i][4], res[j][4])) <= 0.002:
                    dup.add(i)
                    dup.add(j)
    s19a = [row for idx, row in enumerate(res) if idx not in dup]
    return {"S02": s02, "S782M": s782m, "S01": s01, "S19A": s19a}


def avg_ranks(vals: list[float]) -> list[float]:
    n = len(vals)
    order = sorted(range(n), key=lambda i: vals[i])
    ranks = [0.0] * n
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


def spearman(x: list[float], y: list[float]) -> float | None:
    if len(x) < 3 or len(set(x)) < 2:
        return None
    rx, ry = avg_ranks(x), avg_ranks(y)
    mx, my = sum(rx) / len(rx), sum(ry) / len(ry)
    denom = math.sqrt(sum((v - mx) ** 2 for v in rx) * sum((v - my) ** 2 for v in ry))
    if denom <= 1e-12:
        return None
    return sum((a - mx) * (b - my) for a, b in zip(rx, ry)) / denom


def slope_ln_x(x: list[float], y: list[float]) -> float | None:
    if len(x) < 3 or len(set(x)) < 2:
        return None
    lx = [math.log(v) for v in x]
    mx, my = sum(lx) / len(lx), sum(y) / len(y)
    sxx = sum((v - mx) ** 2 for v in lx)
    if sxx <= 1e-12:
        return None
    return sum((a - mx) * (b - my) for a, b in zip(lx, y)) / sxx


def eval_spec(rows: list[tuple[str, str, str, int, list[float]]], spec: str) -> tuple[int, int, int, float | None, int]:
    cells: dict[tuple[str, str, str, int], list[list[float]]] = defaultdict(list)
    for dt, g, ct, m, ic in rows:
        if spec == "G2" and min(ic) <= 0.050:
            continue
        cells[(dt, g, ct, m)].append(ic)
    by_day: dict[str, list[tuple[float, float, int]]] = defaultdict(list)
    for (dt, g, ct, m), ics_list in cells.items():
        if len(ics_list) < 15:
            continue
        if spec == "G3":
            means = [sum(ic[k] for ic in ics_list) / len(ics_list) for k in range(m)]
            if max(means) / min(means) > 1.5:
                continue
        y = [math.log(sum(ic)) for ic in ics_list]
        if spec == "G1":
            disp = pct_type7(y, 75.0) - pct_type7(y, 25.0)
        else:
            mu = sum(y) / len(y)
            disp = math.sqrt(sum((v - mu) ** 2 for v in y) / (len(y) - 1))
        by_day[dt].append((float(m), disp, len(ics_list)))
    dvals = []
    nc, ncod = 0, 0
    for items in by_day.values():
        ms = [x[0] for x in items]
        ds = [x[1] for x in items]
        v = slope_ln_x(ms, ds) if spec == "G4" else spearman(ms, ds)
        if v is not None:
            dvals.append(v)
            nc += len(items)
            ncod += sum(x[2] for x in items)
    if not dvals:
        return 0, 0, 0, None, 0
    return len(dvals), nc, ncod, sum(dvals) / len(dvals), sum(1 for x in dvals if x > 0.0)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", type=Path, required=True)
    ap.add_argument("--score-json", type=Path, required=True)
    args = ap.parse_args()

    scored = json.loads(args.score_json.read_text(encoding="utf-8"))
    tables = load_all(args.data_dir)
    max_diff = 0.0
    for spec in ["P1", "G1", "G2", "G3", "G4"]:
        for ds in ["S02", "S782M", "S01", "S19A"]:
            days, cells, codas, mean_stat, pos_days = eval_spec(tables[ds], spec)
            ref = scored["results"][spec][ds]
            assert days == ref["days"], (spec, ds, days, ref["days"])
            assert cells == ref["cells"], (spec, ds, cells, ref["cells"])
            assert codas == ref["codas"], (spec, ds, codas, ref["codas"])
            assert pos_days == ref["pos_days"], (spec, ds, pos_days, ref["pos_days"])
            if mean_stat is None:
                assert ref["mean_stat"] is None
            else:
                diff = abs(mean_stat - ref["mean_stat"])
                max_diff = max(max_diff, diff)
                assert diff < 1e-9, (spec, ds, mean_stat, ref["mean_stat"], diff)
    print(f"CHECK_PASS max_diff={max_diff:.3e}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
