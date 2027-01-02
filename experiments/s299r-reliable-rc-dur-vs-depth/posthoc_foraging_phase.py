#!/usr/bin/env python3
"""Post-hoc foraging-phase, dive-level, and buzz-vs-nonbuzz check for T-3632 (suggested by @sergey-nechaev)."""

from __future__ import annotations

import argparse
import csv
import hashlib
import itertools
import json
import math
import statistics
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

SHA = "6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d"
SONAR = {"CAS", "HPS", "MPS"}


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        while True:
            chunk = f.read(1 << 20)
            if not chunk:
                break
            h.update(chunk)
    return h.hexdigest()


def pf(s: str | None) -> float | None:
    s = (s or "").strip()
    if not s or s in ("NA", "NaN"):
        return None
    try:
        x = float(s)
    except ValueError:
        return None
    return x if math.isfinite(x) else None


def avg_ranks(vals: list[float]) -> np.ndarray:
    n = len(vals)
    order = sorted(range(n), key=lambda i: vals[i])
    ranks = np.zeros(n, dtype=float)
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


def spearman(x: list[float], y: list[float], min_n: int = 10) -> float | None:
    if len(x) < min_n:
        return None
    rx, ry = avg_ranks(x), avg_ranks(y)
    dx, dy = rx - np.mean(rx), ry - np.mean(ry)
    denom = float(np.sqrt(np.dot(dx, dx) * np.dot(dy, dy)))
    return float(np.dot(dx, dy) / denom) if denom > 1e-12 else None


def day_id(ind: str) -> str:
    return ind[:-1] if ind and ind[-1].isalpha() else ind


def exact_day_summary(day_vals: dict[str, list[float]], n_items: int) -> dict:
    days = sorted(day_vals.keys())
    arr = [float(np.mean(day_vals[d])) for d in days]
    n = len(arr)
    obs = sum(arr) / n
    ge = sum(1 for bits in itertools.product((-1.0, 1.0), repeat=n) if abs(sum(b * x for b, x in zip(bits, arr)) / n) >= abs(obs) - 1e-15)
    return {
        "days": n,
        "items": n_items,
        "mean_rho": obs,
        "p_day": ge / (1 << n),
        "pos_days": sum(1 for x in arr if x > 0.0),
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", type=Path, required=True)
    args = ap.parse_args()

    csv_path = args.data_dir / "s299r_supplement.csv"
    if sha256_file(csv_path) != SHA:
        raise ValueError("SHA256 mismatch")

    seen = set()
    rows = []
    with csv_path.open("r", encoding="utf-8-sig", errors="replace", newline="") as f:
        for r in csv.DictReader(f):
            ind = (r.get("ind") or "").strip()
            sft = pf(r.get("sfromtot"))
            if not ind or sft is None or (ind, sft) in seen:
                continue
            seen.add((ind, sft))
            rows.append({
                "ind": ind, "sfromtot": sft, "duration": pf(r.get("duration")),
                "label": (r.get("label") or "").strip(), "nextLabel": (r.get("nextLabel") or "").strip(),
                "ExposureType": (r.get("ExposureType") or "").strip(),
                "depth_first": pf(r.get("depth_first")), "ClickN": pf(r.get("ClickN")),
            })

    t_sonar: dict[str, float] = {}
    for r in rows:
        if r["ExposureType"] in SONAR:
            ind = r["ind"]
            if ind not in t_sonar or r["sfromtot"] < t_sonar[ind]:
                t_sonar[ind] = r["sfromtot"]

    by_w: dict[str, list[dict]] = defaultdict(list)
    for r in rows:
        if r["ExposureType"] == "BP" and r["sfromtot"] < t_sonar.get(r["ind"], float("inf")):
            by_w[r["ind"]].append(r)

    # Split each whale into dives at > 300 s gaps, label between-buzzes phase
    buckets: dict[str, dict[str, list[tuple[float, float]]]] = defaultdict(lambda: defaultdict(list))
    dive_meds: dict[str, list[tuple[float, float]]] = defaultdict(list)
    within_dive: dict[str, list[tuple[float, float]]] = defaultdict(list)

    for ind, seq in by_w.items():
        seq.sort(key=lambda x: x["sfromtot"])
        if not seq:
            continue
        dives = []
        s0 = 0
        for i in range(1, len(seq)):
            prev_end = seq[i - 1]["sfromtot"] + (seq[i - 1]["duration"] or 0.0)
            if seq[i]["sfromtot"] - prev_end > 300.0:
                dives.append(seq[s0:i])
                s0 = i
        dives.append(seq[s0:])

        for dv in dives:
            buzz_times = [r["sfromtot"] for r in dv if r["label"] == "BUZZ"]
            t_b0 = min(buzz_times) if buzz_times else None
            t_b1 = max(buzz_times) if buzz_times else None

            rc_deep = []
            for r in dv:
                if r["label"] != "RC":
                    continue
                cn, dur, dep = r["ClickN"], r["duration"], r["depth_first"]
                if cn is None or dur is None or dep is None or cn < 5 or dur <= 0.0 or (cn / dur) > 5.0:
                    continue
                between = (t_b0 is not None and t_b1 is not None and t_b0 <= r["sfromtot"] <= t_b1)
                if between:
                    buckets["between_buzz_all_depths"][ind].append((dep, dur))
                if dep >= 200.0:
                    rc_deep.append((dep, dur))
                    if between:
                        buckets["between_buzz_ge200"][ind].append((dep, dur))
                        if r["nextLabel"] == "BUZZ":
                            buckets["between_buzz_ge200_nextBUZZ"][ind].append((dep, dur))
                        else:
                            buckets["between_buzz_ge200_nonBUZZ"][ind].append((dep, dur))
                    if r["nextLabel"] == "BUZZ":
                        buckets["ge200_nextBUZZ"][ind].append((dep, dur))
                    else:
                        buckets["ge200_nonBUZZ"][ind].append((dep, dur))
            if rc_deep:
                md = statistics.median(x[0] for x in rc_deep)
                mt = statistics.median(x[1] for x in rc_deep)
                dive_meds[ind].append((md, mt))
                for dep, dur in rc_deep:
                    within_dive[ind].append((dep - md, dur - mt))

    out = {}
    for name, wdict in buckets.items():
        dvals: dict[str, list[float]] = defaultdict(list)
        n_it = 0
        for ind, items in wdict.items():
            r = spearman([x[0] for x in items], [x[1] for x in items], min_n=10)
            if r is not None:
                dvals[day_id(ind)].append(r)
                n_it += len(items)
        out[name] = exact_day_summary(dvals, n_it)

    # Dive-level medians (>= 4 dives per whale) and within-dive residualized (>= 10 trains)
    dm_dvals: dict[str, list[float]] = defaultdict(list)
    n_dv = 0
    for ind, items in dive_meds.items():
        r = spearman([x[0] for x in items], [x[1] for x in items], min_n=4)
        if r is not None:
            dm_dvals[day_id(ind)].append(r)
            n_dv += len(items)
    out["dive_medians_ge200"] = exact_day_summary(dm_dvals, n_dv)

    wd_dvals: dict[str, list[float]] = defaultdict(list)
    n_wd = 0
    for ind, items in within_dive.items():
        r = spearman([x[0] for x in items], [x[1] for x in items], min_n=10)
        if r is not None:
            wd_dvals[day_id(ind)].append(r)
            n_wd += len(items)
    out["within_dive_centered_ge200"] = exact_day_summary(wd_dvals, n_wd)

    print(json.dumps(out, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
