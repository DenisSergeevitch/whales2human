#!/usr/bin/env python3
"""Post-hoc detector-reliability check for T-2980 (S299R ODBA vs zpeak0).

Applies both the T-316 screen (ClickN > 5 and ClickN / duration <= 5/s)
and the source authors' screen (Isojunno et al. 2021 §2.3/§3.1: ClickN >= 5
and ClickN / duration <= 5/s) to P1 and G1 without modifying frozen score.py.
"""

from __future__ import annotations

import argparse
import csv
import math
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

SONAR_TYPES = {"CAS", "HPS", "MPS"}
CLIP_DB = 187.9


def pf(v: str | None) -> float | None:
    if not v or v == "NA":
        return None
    try:
        x = float(v)
    except ValueError:
        return None
    return x if math.isfinite(x) else None


def exact_sign_flip_p(vals: np.ndarray) -> float:
    k = len(vals)
    obs = abs(float(np.mean(vals)))
    total = 1 << k
    ge = 0
    for mask in range(total):
        s = 0.0
        for i in range(k):
            s += vals[i] if ((mask >> i) & 1) else -vals[i]
        if abs(s / k) >= obs - 1e-15:
            ge += 1
    return float(ge / total)


def run_cut(rows: list[dict], t_sonar: dict[str, float], min_clicks_strict: bool, min_depth: float, min_n: int) -> tuple[int, int, int, float, int, float]:
    cl: dict[str, list[tuple]] = defaultdict(list)
    n_removed = 0
    for r in rows:
        if (r.get("Focal") or "").strip().upper() != "TRUE":
            continue
        if (r.get("ExposureType") or "").strip() != "BP":
            continue
        if (r.get("label") or "").strip() != "RC":
            continue
        ind = (r.get("ind") or "").strip()
        sf = r["_sf"]
        if ind in t_sonar and sf >= t_sonar[ind]:
            continue
        zp, ici = pf(r.get("zpeak0")), pf(r.get("ICI_med"))
        df, dl = pf(r.get("depth_first")), pf(r.get("depth_last"))
        vs, pi, od = pf(r.get("vspeed_mean")), pf(r.get("pitch_mean")), pf(r.get("odba_rms"))
        if None in (zp, ici, df, dl, vs, pi, od) or ici <= 0.0 or od <= 0.0 or zp >= CLIP_DB:
            continue
        dm = 0.5 * (df + dl)
        if dm < min_depth:
            continue
        cn, dur = pf(r.get("ClickN")), pf(r.get("duration"))
        ok_n = (cn is not None and (cn > 5.0 if min_clicks_strict else cn >= 5.0))
        ok_r = (cn is not None and dur is not None and dur > 0.0 and (cn / dur) <= 5.0)
        if not (ok_n and ok_r):
            n_removed += 1
            continue
        cl[ind[:8]].append((ind, sf, zp, math.log(od), dm / 1000.0, vs, pi, math.log(ici)))

    slopes = []
    tot = 0
    for cid in sorted(cl):
        recs = cl[cid]
        if len(recs) < min_n:
            continue
        recs.sort(key=lambda x: (x[0], x[1]))
        y = np.asarray([x[2] for x in recs], dtype=np.float64)
        X = np.column_stack([
            np.ones(len(recs)),
            [x[3] for x in recs],
            [x[4] for x in recs],
            [x[5] for x in recs],
            [x[6] for x in recs],
            [x[7] for x in recs],
        ])
        b = float(np.linalg.lstsq(X, y, rcond=None)[0][1])
        slopes.append(b)
        tot += len(recs)
    arr = np.asarray(slopes, dtype=np.float64)
    return len(arr), tot, n_removed, float(np.mean(arr)), int(np.sum(arr < 0.0)), exact_sign_flip_p(arr)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", type=Path, required=True)
    args = ap.parse_args()

    seen: set[tuple[str, float]] = set()
    rows: list[dict] = []
    t_sonar: dict[str, float] = {}
    with (args.data_dir / "s299r_supplement.csv").open("r", encoding="utf-8", errors="replace", newline="") as f:
        for r in csv.DictReader(f):
            ind, sf = (r.get("ind") or "").strip(), pf(r.get("sfromtot"))
            if not ind or sf is None or (ind, sf) in seen:
                continue
            seen.add((ind, sf))
            r["_sf"] = sf
            rows.append(r)
            if (r.get("ExposureType") or "").strip() in SONAR_TYPES:
                if ind not in t_sonar or sf < t_sonar[ind]:
                    t_sonar[ind] = sf

    for name, strict in (("T-316 (>5 clicks, <=5/s)", True), ("Authors (>=5 clicks, <=5/s)", False)):
        for spec, md, mn in (("P1", 0.0, 20), ("G1 (>=200m)", 200.0, 15)):
            nc, nt, nrem, b, nneg, p = run_cut(rows, t_sonar, strict, md, mn)
            print(f"{name:28s} | {spec:11s} | clusters={nc:2d} | trains={nt:4d} (removed={nrem:3d}) | b={b:+.4f} dB | neg={nneg}/{nc} | p={p:.4f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
