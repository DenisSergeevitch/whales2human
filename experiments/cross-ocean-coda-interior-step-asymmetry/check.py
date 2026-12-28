#!/usr/bin/env python3
"""Independent pure-Python stdlib verifier for cross-ocean-coda-interior-step-asymmetry (zero numpy/scipy)."""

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


def get_icis(row: dict, m: int, prefix: str = "ICI") -> list[float] | None:
    out = []
    for k in range(1, m + 1):
        v = (row.get(f"{prefix}{k}") or "").strip()
        try:
            x = float(v)
        except ValueError:
            return None
        if not math.isfinite(x) or x <= 0.0:
            return None
        out.append(x)
    return out


def pct(vals: list[float], q: float) -> float:
    s = sorted(vals)
    pos = (len(s) - 1) * (q / 100.0)
    lo = int(math.floor(pos))
    hi = int(math.ceil(pos))
    return s[lo] if lo == hi else s[lo] + (s[hi] - s[lo]) * (pos - lo)


def load_tables(data_dir: Path):
    out = {"S02": [], "S782M": [], "S01": [], "S19A": []}
    with (data_dir / "pacific_coda_data.csv").open("r", encoding="utf-8-sig", errors="replace", newline="") as f:
        for r in csv.DictReader(f):
            dt = parse_dmy(r.get("date", "")) or (r.get("date") or "").strip()
            grp = (r.get("clan_name") or "").strip()
            if not grp or grp in ("NA", "#N/A"):
                grp = (r.get("loc") or "").strip() or "UNK"
            ct = (r.get("coda_type") or "").strip()
            try:
                nc = int(float(r.get("nclicks", "0")))
            except ValueError:
                continue
            if not dt or not ct or nc < 3:
                continue
            ic = get_icis(r, nc - 1, prefix="ICI")
            if ic:
                out["S02"].append((dt, grp, ct, nc - 1, ic))
    with (data_dir / "med.csv").open("r", encoding="utf-8-sig", errors="replace", newline="") as f:
        for r in csv.DictReader(f):
            if (r.get("codacontam") or "").strip().lower() != "clean":
                continue
            dt = parse_dmy(r.get("date", "")) or (r.get("date") or "").strip()
            grp = (r.get("loc") or "").strip() or "MED"
            ct = (r.get("codatype") or "").strip()
            try:
                nc = int(float(r.get("nclicks", "0")))
            except ValueError:
                continue
            if not dt or not ct or nc < 3:
                continue
            ic = get_icis(r, nc - 1, prefix="ICI")
            if ic:
                out["S782M"].append((dt, grp, ct, nc - 1, ic))
    n2d = {}
    with (data_dir / "DominicaCodas.csv").open("r", encoding="utf-8-sig", errors="replace", newline="") as f:
        for r in csv.DictReader(f):
            dt, cn = parse_dmy(r.get("Date", "")), (r.get("codaNUM2018") or "").strip()
            if dt and cn:
                n2d[cn] = dt
            grp, ct = (r.get("Unit") or "").strip() or "DOM", (r.get("CodaType") or "").strip()
            try:
                nc = int(float(r.get("nClicks", "0")))
            except ValueError:
                continue
            if not dt or not ct or nc < 3:
                continue
            ic = get_icis(r, nc - 1)
            if ic:
                out["S01"].append((dt, grp, ct, nc - 1, ic))
    raw19, td = [], defaultdict(Counter)
    with (data_dir / "S19A.csv").open("r", encoding="utf-8-sig", errors="replace", newline="") as f:
        for r in csv.DictReader(f):
            if (r.get("Focal") or "").strip() not in ("1", "1.0"):
                continue
            tag, ct, cn = (r.get("Tag") or "").strip(), (r.get("guy_coda_type") or "").strip(), (r.get("codaNUM2018") or "").strip()
            try:
                nc = int(float(r.get("nClicks", "0")))
            except ValueError:
                continue
            if not tag or not ct or nc < 3:
                continue
            ic = get_icis(r, nc - 1)
            if not ic:
                continue
            dt = n2d.get(cn)
            if dt:
                td[tag][dt] += 1
            raw19.append((tag, ct, nc - 1, ic, dt))
    modal = {t: c.most_common(1)[0][0] for t, c in td.items() if c}
    res19 = [(dt or modal.get(tag), tag, ct, m, ic) for tag, ct, m, ic, dt in raw19 if (dt or modal.get(tag))]
    by_dm = defaultdict(list)
    for idx, row in enumerate(res19):
        by_dm[(row[0], row[3])].append(idx)
    dup = set()
    for idxs in by_dm.values():
        for a_i in range(len(idxs)):
            i = idxs[a_i]
            for b_i in range(a_i + 1, len(idxs)):
                j = idxs[b_i]
                if res19[i][1] != res19[j][1] and max(abs(x - y) for x, y in zip(res19[i][4], res19[j][4])) <= 0.002:
                    dup.add(i)
                    dup.add(j)
    out["S19A"] = [row for idx, row in enumerate(res19) if idx not in dup]
    for k in ("S02", "S782M", "S01", "S19A"):
        if not out[k]:
            raise ValueError(f"Empty table loaded for {k}")
    return out


def eval_table(rows, spec: str):
    rc = 1.3 if spec == "G2" else 1.5
    cells = defaultdict(list)
    for dt, grp, ct, m, ic in rows:
        if m < 4 or (spec == "G1" and min(ic) <= 0.050):
            continue
        cells[(dt, grp, ct, m)].append(ic)
    dv = defaultdict(list)
    nc = 0
    for (dt, grp, ct, m), ics in cells.items():
        if len(ics) < 10:
            continue
        means = [sum(ic[k] for ic in ics) / len(ics) for k in range(m)]
        if max(means) / min(means) > rc:
            continue
        vals = [sum(math.log(ic[k + 1] / ic[k]) for k in range(1, m - 2)) / (m - 3) for ic in ics]
        dv[dt].append(sum(vals) / len(vals))
        nc += len(ics)
    if not dv:
        return 0, 0, None, 0
    arr = [sum(dv[d]) / len(dv[d]) for d in sorted(dv.keys())]
    return len(arr), nc, sum(arr) / len(arr), sum(1 for x in arr if x > 0.0)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", type=Path, required=True)
    ap.add_argument("--score-json", type=Path, required=True)
    args = ap.parse_args()
    scored = json.loads(args.score_json.read_text(encoding="utf-8"))
    tables = load_tables(args.data_dir)
    md = 0.0
    for tname in ["S02", "S782M", "S01", "S19A"]:
        for spec in ["P1", "G1", "G2"]:
            days, codas, ms, pos = eval_table(tables[tname], spec)
            ref = scored["results"][tname][spec]
            assert (days, codas, pos) == (ref["days"], ref["codas"], ref["pos_days"]), (tname, spec, days, codas, pos, ref)
            if ms is None:
                assert ref["mean_stat"] is None
            else:
                d = abs(ms - ref["mean_stat"])
                md = max(md, d)
                assert d < 1e-9, (tname, spec, ms, ref["mean_stat"])

    # Verify s01_single_view (tools/coda-pairs.csv, dropping later-listed line of each pair)
    if "s01_single_view" in scored:
        pairs_path = Path(__file__).resolve().parents[2] / "tools" / "coda-pairs.csv"
        dup_pairs = []
        if pairs_path.exists():
            with pairs_path.open("r", encoding="utf-8", newline="") as f:
                for r in csv.DictReader(f):
                    if r.get("table") == "DominicaCodas":
                        dup_pairs.append((int(r["line"]), int(r["other_line"])))
        s01_ln = []
        with (args.data_dir / "DominicaCodas.csv").open("r", encoding="utf-8-sig", errors="replace", newline="") as f:
            for ln, r in enumerate(csv.DictReader(f), start=2):
                dt = parse_dmy(r.get("Date", ""))
                grp = (r.get("Unit") or "").strip() or "DOM"
                ct = (r.get("CodaType") or "").strip()
                try:
                    nc = int(float(r.get("nClicks", "0")))
                except ValueError:
                    continue
                if not dt or not ct or nc < 3:
                    continue
                ic = get_icis(r, nc - 1)
                if ic:
                    s01_ln.append((ln, (dt, grp, ct, nc - 1, ic)))
        elig = {ln for ln, _ in s01_ln}
        adj = defaultdict(set)
        for a, b in dup_pairs:
            if a in elig and b in elig:
                adj[a].add(b); adj[b].add(a)
        seen_n, drop_n = set(), set()
        for node in sorted(adj):
            if node in seen_n: continue
            comp, q = [], [node]; seen_n.add(node)
            while q:
                u = q.pop(); comp.append(u)
                for v in adj[u]:
                    if v not in seen_n: seen_n.add(v); q.append(v)
            comp.sort()
            for x in comp[1:]: drop_n.add(x)
        s01_1c = [row for ln, row in s01_ln if ln not in drop_n]
        for spec in ("P1", "G1", "G2"):
            d, n_c, mean_v, _ = eval_table(s01_1c, spec)
            sv_exp = scored["s01_single_view"][spec]
            assert d == sv_exp["days"] and n_c == sv_exp["codas"], f"s01_single_view {spec} count mismatch"
            assert abs(mean_v - sv_exp["mean_stat"]) < 1e-12, f"s01_single_view {spec} mean mismatch"
    print(f"CHECK_PASS max_diff={md:.3e}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
