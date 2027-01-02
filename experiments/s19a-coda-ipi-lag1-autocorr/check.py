#!/usr/bin/env python3
"""Independent pure-Python stdlib verifier for observed raw lag-1 IPI autocorrelation in s19a-coda-ipi-lag1-autocorr."""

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


def load_s19a(data_dir: Path):
    n2d = {}
    with (data_dir / "DominicaCodas.csv").open("r", encoding="utf-8-sig", errors="replace", newline="") as f:
        for r in csv.DictReader(f):
            dt, cn = parse_dmy(r.get("Date", "")), (r.get("codaNUM2018") or "").strip()
            if dt and cn:
                n2d[cn] = dt
    raw, td = [], defaultdict(Counter)
    with (data_dir / "S19A.csv").open("r", encoding="utf-8-sig", errors="replace", newline="") as f:
        for r in csv.DictReader(f):
            if (r.get("Focal") or "").strip() not in ("1", "1.0"):
                continue
            tag, ct, cn = (r.get("Tag") or "").strip(), (r.get("guy_coda_type") or "").strip(), (r.get("codaNUM2018") or "").strip()
            try:
                tsto = float(r.get("TsTo", ""))
                nc = int(float(r.get("nClicks", "0")))
            except ValueError:
                continue
            if not tag or not ct or not math.isfinite(tsto) or nc < 3:
                continue
            m = nc - 1
            ic = []
            ok = True
            for k in range(1, m + 1):
                try:
                    x = float((r.get(f"ICI{k}") or "").strip())
                except ValueError:
                    ok = False
                    break
                if not math.isfinite(x) or x <= 0.0:
                    ok = False
                    break
                ic.append(x)
            if not ok:
                continue
            ipis, ipi1 = [], None
            for k in range(1, min(nc, 40) + 1):
                try:
                    x = float((r.get(f"IPI{k}") or "").strip())
                except ValueError:
                    continue
                if math.isfinite(x) and 2.0 <= x <= 9.0:
                    ipis.append(x)
                    if k == 1:
                        ipi1 = x
            if not ipis:
                continue
            dt = n2d.get(cn)
            if dt:
                td[tag][dt] += 1
            raw.append((tag, ct, m, tsto, ic, sum(ipis) / len(ipis), ipi1, dt))
    modal = {t: c.most_common(1)[0][0] for t, c in td.items() if c}
    res = [(dt or modal.get(tag), tag, ct, m, tsto, ic, mipi, ipi1) for tag, ct, m, tsto, ic, mipi, ipi1, dt in raw if (dt or modal.get(tag))]
    by_dm = defaultdict(list)
    for idx, row in enumerate(res):
        by_dm[(row[0], row[3])].append(idx)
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
        r = 0.5 * (i + j) + 1.0
        for k in range(i, j + 1):
            ranks[order[k]] = r
        i = j + 1
    return ranks


def spearman(x: list[float], y: list[float]) -> float | None:
    if len(x) < 10:
        return None
    rx, ry = avg_ranks(x), avg_ranks(y)
    mx, my = sum(rx) / len(rx), sum(ry) / len(ry)
    d = math.sqrt(sum((a - mx) ** 2 for a in rx) * sum((b - my) ** 2 for b in ry))
    return sum((a - mx) * (b - my) for a, b in zip(rx, ry)) / d if d > 1e-12 else None


def detrend(vals: list[float]) -> list[float]:
    n = len(vals)
    mt = (n - 1) / 2.0
    my = sum(vals) / n
    s = sum((i - mt) ** 2 for i in range(n))
    if s <= 1e-12:
        return vals[:]
    b = sum((i - mt) * (vals[i] - my) for i in range(n)) / s
    a = my - b * mt
    return [vals[i] - (a + b * i) for i in range(n)]


def eval_spec(rows, spec: str):
    by_dt = defaultdict(list)
    for rdt, tag, ct, m, tsto, ic, mipi, ipi1 in rows:
        y = ipi1 if spec == "G3" else mipi
        if y is None:
            continue
        by_dt[(rdt, tag)].append((tsto, sum(ic), ct, y))
    mdt = 15.0 if spec == "G2" else 60.0
    day_obs = defaultdict(list)
    nt, npairs = 0, 0
    for (rdt, tag) in sorted(by_dt.keys()):
        seq = sorted(by_dt[(rdt, tag)], key=lambda x: x[0])
        vals = [x[3] for x in seq]
        pa, pb = [], []
        for k in range(len(seq) - 1):
            gap = seq[k + 1][0] - (seq[k][0] + seq[k][1])
            if not (0.0 < gap <= mdt):
                continue
            if spec == "G1" and seq[k][2] != seq[k + 1][2]:
                continue
            pa.append(k)
            pb.append(k + 1)
        if len(pa) < 10:
            continue
        vv = detrend(vals) if spec == "G4" else vals
        r = spearman([vv[i] for i in pa], [vv[j] for j in pb])
        if r is not None:
            day_obs[rdt].append(r)
            nt += 1
            npairs += len(pa)
    days = sorted(day_obs.keys())
    obs = sum(sum(day_obs[d]) / len(day_obs[d]) for d in days) / len(days)
    return len(days), nt, npairs, obs


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", type=Path, required=True)
    ap.add_argument("--score-json", type=Path, required=True)
    args = ap.parse_args()
    scored = json.loads(args.score_json.read_text(encoding="utf-8"))
    rows = load_s19a(args.data_dir)
    md = 0.0
    for spec in ["P1", "G1", "G2", "G3", "G4"]:
        d, w, it, obs = eval_spec(rows, spec)
        ref = scored["results"][spec]
        assert (d, w, it) == (ref["days"], ref["whales"], ref["items"]), (spec, d, w, it, ref)
        diff = abs(obs - ref["obs_raw"])
        md = max(md, diff)
        assert diff < 1e-9, (spec, obs, ref["obs_raw"])
    print(f"CHECK_PASS max_diff={md:.3e}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
