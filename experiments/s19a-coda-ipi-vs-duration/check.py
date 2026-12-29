#!/usr/bin/env python3
"""Independent pure-Python stdlib verifier for S19A single-wearer click IPI vs coda duration."""

from __future__ import annotations

import argparse
import csv
import itertools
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


def get_ipis(row: dict, nc: int, max_ipi: float | None = None, min_ipi: float = 0.0) -> tuple[float | None, float | None]:
    vals = []
    ipi1 = None
    for k in range(1, min(nc, 40) + 1):
        v = (row.get(f"IPI{k}") or "").strip()
        if not v or v in ("NA", "#N/A"):
            continue
        try:
            x = float(v)
        except ValueError:
            continue
        if math.isfinite(x) and x > min_ipi and (max_ipi is None or x < max_ipi):
            vals.append(x)
            if k == 1:
                ipi1 = x
    return ((sum(vals) / len(vals)) if vals else None), ipi1


def load_s19a(data_dir: Path, max_ipi: float | None = None, min_ipi: float = 0.0) -> list[tuple[str, str, str, int, list[float], float, float | None]]:
    n2d: dict[str, str] = {}
    with (data_dir / "DominicaCodas.csv").open("r", encoding="utf-8-sig", errors="replace", newline="") as f:
        for r in csv.DictReader(f):
            dt = parse_dmy(r.get("Date", ""))
            cn = (r.get("codaNUM2018") or "").strip()
            if dt and cn:
                n2d[cn] = dt
    if not n2d:
        raise ValueError("Empty S01 lookup")

    raw = []
    td: dict[str, Counter] = defaultdict(Counter)
    with (data_dir / "S19A.csv").open("r", encoding="utf-8-sig", errors="replace", newline="") as f:
        for r in csv.DictReader(f):
            if (r.get("Focal") or "").strip() not in ("1", "1.0"):
                continue
            tag, ct, cn = (r.get("Tag") or "").strip(), (r.get("guy_coda_type") or "").strip(), (r.get("codaNUM2018") or "").strip()
            if not tag or not ct:
                continue
            try:
                nc = int(float(r.get("nClicks", "0")))
            except ValueError:
                continue
            m = nc - 1
            if m < 2:
                continue
            ic = get_icis(r, m)
            if not ic:
                continue
            mipi, ipi1 = get_ipis(r, nc, max_ipi=max_ipi, min_ipi=min_ipi)
            if mipi is None:
                continue
            dt = n2d.get(cn)
            if dt:
                td[tag][dt] += 1
            raw.append((tag, ct, m, ic, mipi, ipi1, dt))

    modal = {t: c.most_common(1)[0][0] for t, c in td.items() if c}
    res = [(dt or modal.get(tag), tag, ct, m, ic, mipi, ipi1) for tag, ct, m, ic, mipi, ipi1, dt in raw if (dt or modal.get(tag))]
    by_dm: dict[tuple[str, int], list[int]] = defaultdict(list)
    for idx, (rdt, tag, ct, m, ic, mipi, ipi1) in enumerate(res):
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
    return [row for idx, row in enumerate(res) if idx not in dup]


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
    if len(x) < 10:
        return None
    rx, ry = avg_ranks(x), avg_ranks(y)
    mx, my = sum(rx) / len(rx), sum(ry) / len(ry)
    denom = math.sqrt(sum((v - mx) ** 2 for v in rx) * sum((v - my) ** 2 for v in ry))
    if denom <= 1e-12:
        return None
    return sum((a - mx) * (b - my) for a, b in zip(rx, ry)) / denom


def slope(x: list[float], y: list[float]) -> float | None:
    if len(x) < 10:
        return None
    mx, my = sum(x) / len(x), sum(y) / len(y)
    sxx = sum((v - mx) ** 2 for v in x)
    if sxx <= 1e-12:
        return None
    return sum((a - mx) * (b - my) for a, b in zip(x, y)) / sxx


def eval_spec(rows: list[tuple[str, str, str, int, list[float], float, float | None]], spec: str) -> tuple[int, int, int, int, float | None, float | None, int]:
    cells: dict[tuple[str, str, str, int], list[tuple[list[float], float]]] = defaultdict(list)
    for rdt, tag, ct, m, ic, mipi, ipi1 in rows:
        if spec == "G2" and min(ic) <= 0.050:
            continue
        if spec == "G3":
            if ipi1 is None:
                continue
            y_val = ipi1
        else:
            y_val = mipi
        cells[(rdt, tag, ct, m)].append((ic, y_val))

    dtv: dict[str, dict[str, list[float]]] = defaultdict(lambda: defaultdict(list))
    ncod = 0
    for (rdt, tag, ct, m), items in cells.items():
        if len(items) < 10:
            continue
        if spec == "G1":
            means = [sum(ic[k] for ic, _ in items) / len(items) for k in range(m)]
            if max(means) / min(means) > 1.5:
                continue
        xs = [math.log(sum(ic)) for ic, _ in items]
        ys = [y for _, y in items]
        v = slope(xs, ys) if spec == "G4" else spearman(xs, ys)
        if v is not None:
            dtv[rdt][tag].append(v)
            ncod += len(items)

    if not dtv:
        return 0, 0, 0, 0, None, None, 0
    d_means = []
    nt, nc = 0, 0
    for d in sorted(dtv.keys()):
        tm = [sum(v) / len(v) for v in dtv[d].values()]
        d_means.append(sum(tm) / len(tm))
        nt += len(tm)
        nc += sum(len(v) for v in dtv[d].values())
    n = len(d_means)
    obs = sum(d_means) / n
    ge = sum(1 for bits in itertools.product((-1.0, 1.0), repeat=n) if abs(sum(b * x for b, x in zip(bits, d_means)) / n) >= abs(obs) - 1e-15)
    return n, nt, nc, ncod, obs, ge / (1 << n), sum(1 for x in d_means if x > 0.0)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", type=Path, required=True)
    ap.add_argument("--score-json", type=Path, required=True)
    args = ap.parse_args()

    scored = json.loads(args.score_json.read_text(encoding="utf-8"))
    panels = [
        ("results", load_s19a(args.data_dir)),
        ("results_no_65535", load_s19a(args.data_dir, max_ipi=65535.0)),
        ("results_2_to_9ms", load_s19a(args.data_dir, min_ipi=2.0, max_ipi=9.000001)),
    ]
    max_diff = 0.0
    for key, rows in panels:
        for spec in ["P1", "G1", "G2", "G3", "G4"]:
            days, tags, cells, codas, mean_stat, p_day, pos_days = eval_spec(rows, spec)
            ref = scored[key][spec]
            assert days == ref["days"], (key, spec, days, ref["days"])
            assert tags == ref["tags"], (key, spec, tags, ref["tags"])
            assert cells == ref["cells"], (key, spec, cells, ref["cells"])
            assert codas == ref["codas"], (key, spec, codas, ref["codas"])
            assert pos_days == ref["pos_days"], (key, spec, pos_days, ref["pos_days"])
            if mean_stat is None:
                assert ref["mean_stat"] is None
            else:
                diff = max(abs(mean_stat - ref["mean_stat"]), abs(p_day - ref["p_day"]))
                max_diff = max(max_diff, diff)
                assert diff < 1e-9, (key, spec, mean_stat, ref["mean_stat"], p_day, ref["p_day"])
    print(f"CHECK_PASS max_diff={max_diff:.3e}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
