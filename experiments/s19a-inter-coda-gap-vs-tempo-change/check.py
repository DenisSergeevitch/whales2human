#!/usr/bin/env python3
"""Independent pure-Python stdlib verifier for S19A inter-coda gap vs tempo change."""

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


def load_s19a(data_dir: Path) -> list[tuple[str, str, str, int, float, list[float]]]:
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
                tsto = float(r.get("TsTo", ""))
                m = int(float(r.get("nClicks", "0"))) - 1
            except ValueError:
                continue
            if not math.isfinite(tsto) or m < 2:
                continue
            ic = get_icis(r, m)
            if not ic:
                continue
            dt = n2d.get(cn)
            if dt:
                td[tag][dt] += 1
            raw.append((tag, ct, m, tsto, ic, dt))

    modal = {t: c.most_common(1)[0][0] for t, c in td.items() if c}
    res = [(dt or modal.get(tag), tag, ct, m, tsto, ic) for tag, ct, m, tsto, ic, dt in raw if (dt or modal.get(tag))]
    by_dm: dict[tuple[str, int], list[int]] = defaultdict(list)
    for idx, (rdt, tag, ct, m, tsto, ic) in enumerate(res):
        by_dm[(rdt, m)].append(idx)
    dup = set()
    for idxs in by_dm.values():
        for a_i in range(len(idxs)):
            i = idxs[a_i]
            for b_i in range(a_i + 1, len(idxs)):
                j = idxs[b_i]
                if res[i][1] != res[j][1] and max(abs(x - y) for x, y in zip(res[i][5], res[j][5])) <= 0.002:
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


def eval_spec(rows: list[tuple[str, str, str, int, float, list[float]]], spec: str) -> tuple[int, int, int, float, float, int]:
    max_gap = 30.0 if spec == "G1" else 600.0
    seqs: dict[tuple[str, str, str, int], list[tuple[float, list[float]]]] = defaultdict(list)
    for rdt, tag, ct, m, tsto, ic in rows:
        seqs[(rdt, tag, ct, m)].append((tsto, ic))

    by_dt_tag: dict[tuple[str, str], list[tuple[float, float]]] = defaultdict(list)
    for (rdt, tag, ct, m), items in seqs.items():
        if len(items) < 2:
            continue
        if spec == "G4":
            means = [sum(ic[k] for _, ic in items) / len(items) for k in range(m)]
            if max(means) / min(means) > 1.5:
                continue
        items.sort(key=lambda x: x[0])
        for i in range(len(items) - 1):
            t0, ic0 = items[i]
            t1, ic1 = items[i + 1]
            dt = t1 - t0
            if not (0.5 <= dt <= max_gap):
                continue
            if spec == "G3" and (min(ic0) <= 0.050 or min(ic1) <= 0.050):
                continue
            by_dt_tag[(rdt, tag)].append((math.log(dt), abs(math.log(sum(ic1)) - math.log(sum(ic0)))))

    by_d: dict[str, list[float]] = defaultdict(list)
    total_pairs = 0
    for (rdt, tag), pairs in by_dt_tag.items():
        xs, ys = [p[0] for p in pairs], [p[1] for p in pairs]
        v = spearman(xs, ys) if spec == "G2" else slope(xs, ys)
        if v is not None:
            by_d[rdt].append(v)
            total_pairs += len(pairs)

    vals = [sum(v) / len(v) for v in by_d.values()]
    n = len(vals)
    obs = sum(vals) / n
    ge = sum(1 for bits in itertools.product((-1.0, 1.0), repeat=n) if abs(sum(b * x for b, x in zip(bits, vals)) / n) >= abs(obs) - 1e-15)
    return n, sum(len(v) for v in by_d.values()), total_pairs, obs, ge / (1 << n), sum(1 for x in vals if x > 0.0)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", type=Path, required=True)
    ap.add_argument("--score-json", type=Path, required=True)
    args = ap.parse_args()

    scored = json.loads(args.score_json.read_text(encoding="utf-8"))
    rows = load_s19a(args.data_dir)
    max_diff = 0.0
    for spec in ["P1", "G1", "G2", "G3", "G4"]:
        days, tags, pairs, mean_stat, p_day, pos_days = eval_spec(rows, spec)
        ref = scored["results"][spec]
        assert days == ref["days"], (spec, days, ref["days"])
        assert tags == ref["tags"], (spec, tags, ref["tags"])
        assert pairs == ref["pairs"], (spec, pairs, ref["pairs"])
        assert pos_days == ref["pos_days"], (spec, pos_days, ref["pos_days"])
        diff = max(abs(mean_stat - ref["mean_stat"]), abs(p_day - ref["p_day"]))
        max_diff = max(max_diff, diff)
        assert diff < 1e-9, (spec, mean_stat, ref["mean_stat"], p_day, ref["p_day"])
    print(f"CHECK_PASS max_diff={max_diff:.3e}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
