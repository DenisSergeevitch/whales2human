#!/usr/bin/env python3
"""Score within-coda click IPI dispersion (CV) vs. coda duration on single-wearer S19A cells."""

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
    "S19A.csv": "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
    "DominicaCodas.csv": "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45",
}
SEED = 202612284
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


def extract_valid_ipis(row: dict, nc: int) -> list[float]:
    vals = []
    for k in range(1, min(nc, 40) + 1):
        v = (row.get(f"IPI{k}") or "").strip()
        if not v or v in ("NA", "#N/A"):
            continue
        try:
            x = float(v)
        except ValueError:
            continue
        if math.isfinite(x) and 2.0 <= x <= 9.0:
            vals.append(x)
    return vals


def load_s19a(data_dir: Path):
    n2d: dict[str, str] = {}
    with (data_dir / "DominicaCodas.csv").open("r", encoding="utf-8-sig", errors="replace", newline="") as f:
        for r in csv.DictReader(f):
            dt = parse_dmy(r.get("Date", ""))
            cn = (r.get("codaNUM2018") or "").strip()
            if dt and cn:
                n2d[cn] = dt
    if not n2d:
        raise ValueError("Empty S01 codaNUM2018 lookup")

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
            ic = extract_icis(r, m)
            if not ic:
                continue
            ipis = extract_valid_ipis(r, nc)
            if len(ipis) < 3:
                continue
            dt = n2d.get(cn)
            if dt:
                td[tag][dt] += 1
            raw.append((tag, ct, m, nc, ic, ipis, dt))

    modal = {t: c.most_common(1)[0][0] for t, c in td.items() if c}
    res = [(dt or modal.get(tag), tag, ct, m, nc, ic, ipis) for tag, ct, m, nc, ic, ipis, dt in raw if (dt or modal.get(tag))]
    by_dm: dict[tuple[str, int], list[int]] = defaultdict(list)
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


def avg_ranks(vals: list[float]) -> np.ndarray:
    n = len(vals)
    order = sorted(range(n), key=lambda i: vals[i])
    ranks = np.zeros(n, dtype=float)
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


def spearman_rho(x: list[float], y: list[float]) -> float | None:
    if len(x) < 10:
        return None
    rx, ry = avg_ranks(x), avg_ranks(y)
    dx, dy = rx - np.mean(rx), ry - np.mean(ry)
    denom = float(np.sqrt(np.dot(dx, dx) * np.dot(dy, dy)))
    return float(np.dot(dx, dy) / denom) if denom > 1e-12 else None


def iqr_over_med(vals: list[float]) -> float:
    s = sorted(vals)
    q1 = float(np.percentile(s, 25))
    q3 = float(np.percentile(s, 75))
    med = float(np.median(s))
    return (q3 - q1) / med


def evaluate_spec(rows, spec: str, seed: int) -> dict:
    cells: dict[tuple[str, str, str, int], list[tuple[list[float], float]]] = defaultdict(list)
    for rdt, tag, ct, m, nc, ic, ipis in rows:
        if spec == "G2" and min(ic) <= 0.050:
            continue
        if spec == "G4" and nc < 5:
            continue
        if spec == "G3":
            disp = iqr_over_med(ipis)
        else:
            mu = sum(ipis) / len(ipis)
            sd = math.sqrt(sum((v - mu) ** 2 for v in ipis) / (len(ipis) - 1))
            disp = sd / mu
        cells[(rdt, tag, ct, m)].append((ic, disp))

    dtv: dict[str, dict[str, list[float]]] = defaultdict(lambda: defaultdict(list))
    n_codas = 0
    for (rdt, tag, ct, m), items in cells.items():
        if len(items) < 10:
            continue
        if spec == "G1":
            mat = np.asarray([ic for ic, _ in items], dtype=float)
            means = np.mean(mat, axis=0)
            if float(np.max(means) / np.min(means)) > 1.5:
                continue
        val = spearman_rho([math.log(sum(ic)) for ic, _ in items], [y for _, y in items])
        if val is not None:
            dtv[rdt][tag].append(val)
            n_codas += len(items)

    days = sorted(dtv.keys())
    if not days:
        return {"days": 0, "whales": 0, "items": 0, "mean_stat": None, "p_day": None, "pos_days": 0, "ci95": [None, None]}
    d_means = [float(np.mean([float(np.mean(v)) for v in dtv[d].values()])) for d in days]
    n_tags = sum(len(dtv[d]) for d in days)
    arr = np.asarray(d_means, dtype=float)
    n = len(arr)
    obs = float(np.mean(arr))
    ge = sum(1 for bits in itertools.product((-1.0, 1.0), repeat=n) if abs(sum(b * x for b, x in zip(bits, arr)) / n) >= abs(obs) - 1e-15)
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, n, size=(N_BOOT, n))
    lo, hi = np.percentile(np.mean(arr[idx], axis=1), [2.5, 97.5])
    return {"days": n, "whales": n_tags, "items": n_codas, "mean_stat": obs, "p_day": float(ge / (1 << n)), "pos_days": int(np.sum(arr > 0.0)), "ci95": [float(lo), float(hi)]}


def self_test() -> None:
    rng = np.random.default_rng(84)
    rows = []
    for d in range(1, 13):
        rdt = f"2015-03-{d:02d}"
        tag = f"sw0{d:02d}a"
        for _ in range(25):
            dur = float(math.exp(rng.normal(0.0, 0.3)))
            spread = 0.05 + 0.25 * (dur / 2.0)
            ipis = [3.5 - spread, 3.5, 3.5 + spread, 3.5, 3.5 + 0.5 * spread]
            rows.append((rdt, tag, "5R", 4, 5, [dur / 4.0] * 4, ipis))
    res = evaluate_spec(rows, "P1", SEED)
    assert res["days"] == 12 and res["mean_stat"] > 0.8 and res["p_day"] < 0.005, res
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
    for fn, exp in SHAS.items():
        if sha256_file(args.data_dir / fn) != exp:
            raise ValueError(f"SHA256 mismatch for {fn}")
    rows = load_s19a(args.data_dir)
    out = {"seed": SEED, "results": {}}
    for idx, spec in enumerate(["P1", "G1", "G2", "G3", "G4"]):
        out["results"][spec] = evaluate_spec(rows, spec, SEED + idx * 100)
    p1 = out["results"]["P1"]
    gate = [out["results"][s] for s in ("P1", "G2", "G3", "G4")]
    out["verdict"] = "SUPPORTED" if (p1["mean_stat"] is not None and p1["p_day"] < 0.01 and all(x["mean_stat"] is not None and x["p_day"] < 0.01 and x["mean_stat"] * p1["mean_stat"] > 0 for x in gate)) else "NOT_SUPPORTED"
    if args.json_out:
        args.json_out.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(out, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
