#!/usr/bin/env python3
"""Score within-tag permutation-referenced lag-1 IPI autocorrelation in chronological S19A sequences."""

from __future__ import annotations

import argparse
import csv
import hashlib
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
SEED = 202612285
N_PERM = 2000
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
    if not n2d:
        raise ValueError("Empty S01 lookup")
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
            ipis = []
            ipi1 = None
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


def avg_ranks(vals: np.ndarray) -> np.ndarray:
    n = len(vals)
    order = np.argsort(vals, kind="mergesort")
    ranks = np.zeros(n, dtype=float)
    i = 0
    while i < n:
        j = i
        while j + 1 < n and vals[order[j + 1]] == vals[order[i]]:
            j += 1
        ranks[order[i : j + 1]] = 0.5 * (i + j) + 1.0
        i = j + 1
    return ranks


def spearman_pairs(vals: np.ndarray, pa: np.ndarray, pb: np.ndarray) -> float | None:
    if len(pa) < 10:
        return None
    rx, ry = avg_ranks(vals[pa]), avg_ranks(vals[pb])
    dx, dy = rx - np.mean(rx), ry - np.mean(ry)
    d = float(np.sqrt(np.dot(dx, dx) * np.dot(dy, dy)))
    return float(np.dot(dx, dy) / d) if d > 1e-12 else None


def detrend(vals: np.ndarray) -> np.ndarray:
    t = np.arange(len(vals), dtype=float)
    dt = t - np.mean(t)
    s = float(np.dot(dt, dt))
    if s <= 1e-12:
        return vals.copy()
    b = float(np.dot(dt, vals - np.mean(vals)) / s)
    a = float(np.mean(vals) - b * np.mean(t))
    return vals - (a + b * t)


def evaluate_spec(rows, spec: str, seed: int) -> dict:
    by_dt: dict[tuple[str, str], list] = defaultdict(list)
    for row in rows:
        rdt, tag, ct, m, tsto, ic, mipi, ipi1 = row
        y = ipi1 if spec == "G3" else mipi
        if y is None:
            continue
        by_dt[(rdt, tag)].append((tsto, sum(ic), ct, y))

    max_dt = 15.0 if spec == "G2" else 60.0
    rng = np.random.default_rng(seed)
    day_obs: dict[str, list[float]] = defaultdict(list)
    day_perm: dict[str, list[np.ndarray]] = defaultdict(list)
    n_tags = 0
    n_pairs = 0

    for (rdt, tag) in sorted(by_dt.keys()):
        seq = sorted(by_dt[(rdt, tag)], key=lambda x: x[0])
        vals = np.array([x[3] for x in seq], dtype=float)
        pa, pb = [], []
        for k in range(len(seq) - 1):
            gap = seq[k + 1][0] - (seq[k][0] + seq[k][1])
            if not (0.0 < gap <= max_dt):
                continue
            if spec == "G1" and seq[k][2] != seq[k + 1][2]:
                continue
            pa.append(k)
            pb.append(k + 1)
        if len(pa) < 10:
            continue
        pa_a, pb_a = np.array(pa, dtype=int), np.array(pb, dtype=int)
        obs_v = detrend(vals) if spec == "G4" else vals
        obs_r = spearman_pairs(obs_v, pa_a, pb_a)
        if obs_r is None:
            continue
        pr = np.zeros(N_PERM, dtype=float)
        for p in range(N_PERM):
            pv = vals[rng.permutation(len(vals))]
            if spec == "G4":
                pv = detrend(pv)
            r_p = spearman_pairs(pv, pa_a, pb_a)
            pr[p] = 0.0 if r_p is None else r_p
        day_obs[rdt].append(obs_r)
        day_perm[rdt].append(pr)
        n_tags += 1
        n_pairs += len(pa)

    days = sorted(day_obs.keys())
    if not days:
        return {"days": 0, "whales": 0, "items": 0, "obs_raw": None, "null_mean": None, "mean_stat": None, "p_day": None, "pos_days": 0, "ci95": [None, None]}
    obs_d = np.array([float(np.mean(day_obs[d])) for d in days], dtype=float)
    perm_d = np.array([np.mean(day_perm[d], axis=0) for d in days], dtype=float)
    null_d = np.mean(perm_d, axis=1)
    diff_d = obs_d - null_d
    obs_mean = float(np.mean(obs_d))
    perm_means = np.mean(perm_d, axis=0)
    null_mean = float(np.mean(perm_means))
    excess = obs_mean - null_mean
    p_perm = float((1 + int(np.sum(np.abs(perm_means - null_mean) >= abs(excess) - 1e-15))) / (N_PERM + 1))
    b_idx = rng.integers(0, len(diff_d), size=(N_BOOT, len(diff_d)))
    lo, hi = np.percentile(np.mean(diff_d[b_idx], axis=1), [2.5, 97.5])
    return {
        "days": len(days),
        "whales": n_tags,
        "items": n_pairs,
        "obs_raw": obs_mean,
        "null_mean": null_mean,
        "mean_stat": excess,
        "p_day": p_perm,
        "pos_days": int(np.sum(diff_d > 0.0)),
        "ci95": [float(lo), float(hi)],
    }


def self_test() -> None:
    rng = np.random.default_rng(85)
    rows = []
    for d in range(1, 13):
        rdt = f"2015-03-{d:02d}"
        tag = f"sw0{d:02d}a"
        y = 3.5
        t = 0.0
        for _ in range(30):
            y = max(2.2, min(8.5, 0.85 * y + 0.15 * 3.5 + float(rng.normal(0.0, 0.1))))
            rows.append((rdt, tag, "5R", 4, t, [0.2] * 4, y, y))
            t += 5.0
    res = evaluate_spec(rows, "P1", SEED)
    assert res["days"] == 12 and res["mean_stat"] > 0.5 and res["p_day"] < 0.005, res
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
    gate = [out["results"][s] for s in ("P1", "G1", "G2", "G3", "G4")]
    out["verdict"] = "SUPPORTED" if (p1["mean_stat"] is not None and p1["p_day"] < 0.01 and all(x["mean_stat"] is not None and x["p_day"] < 0.01 and x["mean_stat"] * p1["mean_stat"] > 0 for x in gate)) else "NOT_SUPPORTED"
    if args.json_out:
        args.json_out.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(out, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
