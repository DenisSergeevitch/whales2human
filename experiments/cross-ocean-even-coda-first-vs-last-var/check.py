#!/usr/bin/env python3
"""Independent pure-Python stdlib verifier for cross-ocean-even-coda-first-vs-last-var."""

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


def lin_q(sv: list[float], p: float) -> float:
    pos = p * (len(sv) - 1)
    lo, hi = int(math.floor(pos)), int(math.ceil(pos))
    return sv[lo] if lo == hi else sv[lo] * (1.0 - (pos - lo)) + sv[hi] * (pos - lo)


def sd1(xs: list[float]) -> float:
    mu = sum(xs) / len(xs)
    return math.sqrt(sum((v - mu) ** 2 for v in xs) / (len(xs) - 1))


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
            if m >= 4:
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
            if m >= 4:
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


def eval_ds(recs: list[tuple[str, str, str, int, list[float]]], mi: float, mm: int, iqr: bool) -> dict:
    cells: dict[tuple[str, str, str, int], list[list[float]]] = defaultdict(list)
    for dt, g, ct, m, ic in recs:
        if m < mm or (mi > 0.0 and min(ic) <= mi):
            continue
        cells[(dt, g, ct, m)].append(ic)
    df: dict[str, list[float]] = defaultdict(list)
    dl: dict[str, list[float]] = defaultdict(list)
    dd: dict[str, list[float]] = defaultdict(list)
    nc = nco = 0
    for (dt, g, ct, m) in sorted(cells):
        rows = cells[(dt, g, ct, m)]
        if len(rows) < 10:
            continue
        means = [sum(r[k] for r in rows) / len(rows) for k in range(m)]
        if max(means) / min(means) > 1.5:
            continue
        scales = []
        for k in range(m):
            col = [math.log(r[k]) for r in rows]
            if iqr:
                sc = sorted(col)
                scales.append(lin_q(sc, 0.75) - lin_q(sc, 0.25))
            else:
                scales.append(sd1(col))
        s1, sm, sint = scales[0], scales[-1], sum(scales[1:-1]) / (m - 2)
        if s1 <= 0.0 or sm <= 0.0 or sint <= 0.0:
            continue
        df[dt].append(math.log(s1 / sint))
        dl[dt].append(math.log(sm / sint))
        dd[dt].append(math.log(sm / s1))
        nc += 1
        nco += len(rows)
    days = sorted(df)
    if not days:
        return {"n_days": 0, "n_cells": 0, "n_codas": 0, "v_first": 0.0, "v_last": 0.0, "v_diff": 0.0}
    return {
        "n_days": len(days),
        "n_cells": nc,
        "n_codas": nco,
        "v_first": sum(sum(df[d]) / len(df[d]) for d in days) / len(days),
        "v_last": sum(sum(dl[d]) / len(dl[d]) for d in days) / len(days),
        "v_diff": sum(sum(dd[d]) / len(dd[d]) for d in days) / len(days),
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", type=Path, required=True)
    ap.add_argument("--score-json", type=Path, required=True)
    args = ap.parse_args()

    score = json.loads(args.score_json.read_text(encoding="utf-8"))
    ds = load_all(args.data_dir)
    specs = {"P1": (0.0, 4, False), "G1_min50ms": (0.050, 4, False), "G2_iqr": (0.0, 4, True), "G3_m5": (0.0, 5, False)}
    max_diff = 0.0
    for sn, (mi, mm, iqr) in specs.items():
        for dn in ("S02", "S01", "S782M", "S19A"):
            got = eval_ds(ds[dn], mi, mm, iqr)
            exp = score[sn][dn]
            for ck in ("n_days", "n_cells", "n_codas"):
                if got[ck] != exp[ck]:
                    raise AssertionError(f"{sn}.{dn}.{ck} mismatch: {got[ck]} != {exp[ck]}")
            for fk in ("v_first", "v_last", "v_diff"):
                d = abs(got[fk] - exp[fk])
                max_diff = max(max_diff, d)
                if d >= 1e-9:
                    raise AssertionError(f"{sn}.{dn}.{fk} diff {d} >= 1e-9")
    print(f"CHECK PASSED (pure Python stdlib, max_diff={max_diff:.3e})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
