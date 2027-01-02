#!/usr/bin/env python3
"""Independent pure-Python stdlib verifier for s19a-coda-ipi-cv-vs-duration."""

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


def pct(vals: list[float], q: float) -> float:
    s = sorted(vals)
    pos = (len(s) - 1) * (q / 100.0)
    lo = int(math.floor(pos))
    hi = int(math.ceil(pos))
    return s[lo] if lo == hi else s[lo] + (s[hi] - s[lo]) * (pos - lo)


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
            if not tag or not ct:
                continue
            try:
                nc = int(float(r.get("nClicks", "0")))
            except ValueError:
                continue
            m = nc - 1
            if m < 2:
                continue
            ic = []
            ok = True
            for k in range(1, m + 1):
                v = (r.get(f"ICI{k}") or "").strip()
                try:
                    x = float(v)
                except ValueError:
                    ok = False
                    break
                if not math.isfinite(x) or x <= 0.0:
                    ok = False
                    break
                ic.append(x)
            if not ok:
                continue
            ipis = []
            for k in range(1, min(nc, 40) + 1):
                v = (r.get(f"IPI{k}") or "").strip()
                try:
                    x = float(v)
                except ValueError:
                    continue
                if math.isfinite(x) and 2.0 <= x <= 9.0:
                    ipis.append(x)
            if len(ipis) < 3:
                continue
            dt = n2d.get(cn)
            if dt:
                td[tag][dt] += 1
            raw.append((tag, ct, m, nc, ic, ipis, dt))
    modal = {t: c.most_common(1)[0][0] for t, c in td.items() if c}
    res = [(dt or modal.get(tag), tag, ct, m, nc, ic, ipis) for tag, ct, m, nc, ic, ipis, dt in raw if (dt or modal.get(tag))]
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


def eval_spec(rows, spec: str):
    cells = defaultdict(list)
    for rdt, tag, ct, m, nc, ic, ipis in rows:
        if spec == "G2" and min(ic) <= 0.050:
            continue
        if spec == "G4" and nc < 5:
            continue
        if spec == "G3":
            disp = (pct(ipis, 75) - pct(ipis, 25)) / pct(ipis, 50)
        else:
            mu = sum(ipis) / len(ipis)
            disp = math.sqrt(sum((v - mu) ** 2 for v in ipis) / (len(ipis) - 1)) / mu
        cells[(rdt, tag, ct, m)].append((ic, disp))
    dtv = defaultdict(lambda: defaultdict(list))
    ncod = 0
    for (rdt, tag, ct, m), items in cells.items():
        if len(items) < 10:
            continue
        if spec == "G1":
            means = [sum(ic[k] for ic, _ in items) / len(items) for k in range(m)]
            if max(means) / min(means) > 1.5:
                continue
        v = spearman([math.log(sum(ic)) for ic, _ in items], [y for _, y in items])
        if v is not None:
            dtv[rdt][tag].append(v)
            ncod += len(items)
    days = sorted(dtv.keys())
    d_means = [sum(sum(v) / len(v) for v in dtv[d].values()) / len(dtv[d]) for d in days]
    n = len(d_means)
    obs = sum(d_means) / n
    ge = sum(1 for bits in itertools.product((-1.0, 1.0), repeat=n) if abs(sum(b * x for b, x in zip(bits, d_means)) / n) >= abs(obs) - 1e-15)
    return n, sum(len(dtv[d]) for d in days), ncod, obs, ge / (1 << n), sum(1 for x in d_means if x > 0.0)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", type=Path, required=True)
    ap.add_argument("--score-json", type=Path, required=True)
    args = ap.parse_args()
    scored = json.loads(args.score_json.read_text(encoding="utf-8"))
    rows = load_s19a(args.data_dir)
    md = 0.0
    for spec in ["P1", "G1", "G2", "G3", "G4"]:
        d, w, it, ms, pd, pos = eval_spec(rows, spec)
        ref = scored["results"][spec]
        assert (d, w, it, pos) == (ref["days"], ref["whales"], ref["items"], ref["pos_days"]), (spec, d, w, it, pos, ref)
        diff = max(abs(ms - ref["mean_stat"]), abs(pd - ref["p_day"]))
        md = max(md, diff)
        assert diff < 1e-9, (spec, ms, ref["mean_stat"])
    print(f"CHECK_PASS max_diff={md:.3e}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
