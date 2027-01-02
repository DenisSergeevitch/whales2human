#!/usr/bin/env python3
"""Post-hoc day-level, seconds-scale, and pace-matched checks for T-2972."""

from __future__ import annotations

import argparse
import csv
import math
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

SEED = 20261224


def load_listed(path: Path) -> dict[str, str]:
    out: dict[str, str] = {}
    with path.open("r", encoding="utf-8", errors="replace") as f:
        r = csv.reader(f, delimiter=" ")
        next(r, None)
        for row in r:
            row = [c for c in row if c != ""]
            if len(row) >= 3:
                out[row[1].strip('"')] = row[2].strip('"')
    return out


def load_clall(path: Path, listed: dict[str, str]) -> dict[str, tuple[np.ndarray, np.ndarray]]:
    tb: dict[str, list[float]] = defaultdict(list)
    zb: dict[str, list[float]] = defaultdict(list)
    with path.open("r", encoding="utf-8", errors="replace") as f:
        _ = f.readline()
        for line in f:
            parts = line.split()
            if len(parts) < 4:
                continue
            tag = parts[2].strip('"')
            if tag not in listed:
                continue
            try:
                t = float(parts[1].strip('"'))
                z = float(parts[3].strip('"'))
            except ValueError:
                continue
            if math.isfinite(t) and math.isfinite(z):
                tb[tag].append(t)
                zb[tag].append(z)
    out = {}
    for tag in sorted(tb):
        ta = np.asarray(tb[tag], dtype=np.float64)
        za = np.asarray(zb[tag], dtype=np.float64)
        idx = np.argsort(ta, kind="mergesort")
        out[tag] = (ta[idx], za[idx])
    return out


def usual_mask(t: np.ndarray) -> np.ndarray:
    n = len(t)
    gp = np.empty(n, dtype=np.float64)
    gn = np.empty(n, dtype=np.float64)
    gp[0] = 9.0
    gn[-1] = 9.0
    if n > 1:
        dt = np.diff(t)
        gp[1:] = dt
        gn[:-1] = dt
    return (gp > 0.2) & (gn > 0.2)


def sign_flip_p(vals: np.ndarray) -> float:
    obs = abs(float(np.mean(vals)))
    rng = np.random.default_rng(SEED)
    signs = rng.choice(np.array([-1.0, 1.0]), size=(10000, len(vals)))
    flips = np.mean(signs * vals[None, :], axis=1)
    return float((int(np.sum(np.abs(flips) >= obs - 1e-15)) + 1) / 10001)


def boot_ci(vals: np.ndarray) -> tuple[float, float]:
    rng = np.random.default_rng(SEED)
    idx = rng.integers(0, len(vals), size=(2000, len(vals)))
    lo, hi = np.quantile(np.mean(vals[idx], axis=1), [0.025, 0.975], method="linear")
    return float(lo), float(hi)


def day_key(tag: str) -> str:
    # S429C tag names end with a/b/c... deployment letter on the same day (e.g. pm10_222a -> pm10_222)
    return tag[:-1] if tag and tag[-1].isalpha() else tag


def extract_triples(
    t: np.ndarray,
    z: np.ndarray,
    z_lo: float,
    min_dive_z: float = 200.0,
    min_triples: int = 20,
) -> list[tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]]:
    """Returns per-dive (desc_ici1, desc_ici2, asc_ici1, asc_ici2) for qualifying dives."""
    n = len(t)
    if n < 5:
        return []
    u = usual_mask(t)
    splits = np.flatnonzero(np.diff(t) > 600.0) + 1
    starts = np.concatenate(([0], splits))
    ends = np.concatenate((splits, [n]))
    dives = []
    for s, e in zip(starts, ends):
        if e - s < 5:
            continue
        td, zd, ud = t[s:e], z[s:e], u[s:e]
        ip = int(np.argmax(zd))
        mz = float(zd[ip])
        if mz < min_dive_z:
            continue
        z_hi = 0.75 * mz
        dt = np.diff(td)
        # Triple (i, i+1, i+2) uses dt[i] and dt[i+1]
        ok_u = ud[:-2] & ud[1:-1] & ud[2:]
        ok_z = (zd[:-2] >= z_lo) & (zd[:-2] <= z_hi) & (zd[1:-1] >= z_lo) & (zd[1:-1] <= z_hi) & (zd[2:] >= z_lo) & (zd[2:] <= z_hi)
        ok_dt = (dt[:-1] > 0.20) & (dt[:-1] <= 2.50) & (dt[1:] > 0.20) & (dt[1:] <= 2.50)
        idx = np.arange(e - s - 2)
        d_mask = ok_u & ok_z & ok_dt & (idx + 2 <= ip)
        a_mask = ok_u & ok_z & ok_dt & (idx >= ip)
        if int(np.sum(d_mask)) < min_triples or int(np.sum(a_mask)) < min_triples:
            continue
        dives.append((dt[:-1][d_mask], dt[1:][d_mask], dt[:-1][a_mask], dt[1:][a_mask]))
    return dives


def jitter(a: np.ndarray, b: np.ndarray, log_scale: bool, mad: bool) -> float:
    d = (np.log(b) - np.log(a)) if log_scale else (b - a)
    if mad:
        return float(np.median(np.abs(d - np.median(d))) / math.sqrt(2.0))
    return float(np.std(d, ddof=1) / math.sqrt(2.0))


def pace_matched_sd(d1: np.ndarray, d2: np.ndarray, a1: np.ndarray, a2: np.ndarray) -> float | None:
    # Match each ascent triple to nearest descent triple by mean ln(ICI) within +-0.10 (without replacement)
    dm = 0.5 * (np.log(d1) + np.log(d2))
    am = 0.5 * (np.log(a1) + np.log(a2))
    used = np.zeros(len(dm), dtype=bool)
    md, ma = [], []
    for j in range(len(am)):
        diffs = np.abs(dm - am[j])
        diffs[used] = np.inf
        best = int(np.argmin(diffs))
        if diffs[best] <= 0.10:
            used[best] = True
            md.append(math.log(d2[best]) - math.log(d1[best]))
            ma.append(math.log(a2[j]) - math.log(a1[j]))
    if len(md) < 10:
        return None
    sd_d = float(np.std(md, ddof=1))
    sd_a = float(np.std(ma, ddof=1))
    if sd_d <= 0.0 or sd_a <= 0.0:
        return None
    return math.log(sd_a / sd_d)


def summarize(tag_vals: dict[str, float], label: str, by_day: bool = False) -> None:
    if by_day:
        days: dict[str, list[float]] = defaultdict(list)
        for tag, v in tag_vals.items():
            days[day_key(tag)].append(v)
        arr = np.asarray([float(np.mean(days[d])) for d in sorted(days)], dtype=np.float64)
        unit = "days"
    else:
        arr = np.asarray([tag_vals[t] for t in sorted(tag_vals)], dtype=np.float64)
        unit = "tags"
    lo, hi = boot_ci(arr)
    print(f"{label:28s}: n={len(arr):3d} {unit} | mean={float(np.mean(arr)):+.4f} | pos={int(np.sum(arr > 0))}/{len(arr)} | p={sign_flip_p(arr):.4f} | CI=[{lo:+.4f}, {hi:+.4f}]")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", type=Path, required=True)
    args = ap.parse_args()

    listed = load_listed(args.data_dir / "ListOfTagsUsed.txt")
    data = load_clall(args.data_dir / "clall.txt", listed)

    p1_tag, g1_tag, g2_tag, sec_sd, sec_mad, pm_tag = {}, {}, {}, {}, {}, {}
    dom_sec_mad = []
    n_dives_p1, n_dives_g1 = 0, 0
    for tag, (t, z) in data.items():
        dives0 = extract_triples(t, z, z_lo=0.0, min_dive_z=200.0, min_triples=20)
        if dives0:
            v_p1, v_g2, v_ssd, v_smad, v_pm = [], [], [], [], []
            for d1, d2, a1, a2 in dives0:
                jd, ja = jitter(d1, d2, True, False), jitter(a1, a2, True, False)
                if jd > 0 and ja > 0:
                    v_p1.append(math.log(ja / jd))
                    n_dives_p1 += 1
                md, ma = jitter(d1, d2, True, True), jitter(a1, a2, True, True)
                if md > 0 and ma > 0:
                    v_g2.append(math.log(ma / md))
                sd_d, sd_a = jitter(d1, d2, False, False), jitter(a1, a2, False, False)
                if sd_d > 0 and sd_a > 0:
                    v_ssd.append(math.log(sd_a / sd_d))
                smd, sma = jitter(d1, d2, False, True), jitter(a1, a2, False, True)
                if smd > 0 and sma > 0:
                    v_smad.append(math.log(sma / smd))
                pm = pace_matched_sd(d1, d2, a1, a2)
                if pm is not None:
                    v_pm.append(pm)
            if v_p1:
                p1_tag[tag] = float(np.mean(v_p1))
            if v_g2:
                g2_tag[tag] = float(np.mean(v_g2))
            if v_ssd:
                sec_sd[tag] = float(np.mean(v_ssd))
            if v_smad:
                sec_mad[tag] = float(np.mean(v_smad))
                if listed[tag] == "Dominica":
                    dom_sec_mad.append(sec_mad[tag])
            if v_pm:
                pm_tag[tag] = float(np.mean(v_pm))

        dives200 = extract_triples(t, z, z_lo=200.0, min_dive_z=350.0, min_triples=15)
        if dives200:
            v_g1 = []
            for d1, d2, a1, a2 in dives200:
                jd, ja = jitter(d1, d2, True, False), jitter(a1, a2, True, False)
                if jd > 0 and ja > 0:
                    v_g1.append(math.log(ja / jd))
                    n_dives_g1 += 1
            if v_g1:
                g1_tag[tag] = float(np.mean(v_g1))

    days_p1 = defaultdict(list)
    for tag in p1_tag:
        days_p1[day_key(tag)].append(tag)
    shared_days = [d for d, ts in days_p1.items() if len(ts) > 1]
    print(f"Frozen P1 eligibility: {len(p1_tag)} tags, {n_dives_p1} dives across {len(days_p1)} recording days ({len(shared_days)} shared days carry {sum(len(days_p1[d]) for d in shared_days)} tags)")
    print(f"Frozen G1 eligibility: {len(g1_tag)} tags, {n_dives_g1} dives")
    summarize(p1_tag, "P1 (tag-level sanity)", by_day=False)
    summarize(p1_tag, "P1 (day-level)", by_day=True)
    summarize(g1_tag, "G1 mid-water (day-level)", by_day=True)
    summarize(g2_tag, "G2 MAD (day-level)", by_day=True)
    summarize(sec_sd, "Seconds-scale SD (tag)", by_day=False)
    summarize(sec_mad, "Seconds-scale MAD (tag)", by_day=False)
    print(f"Seconds-scale MAD Dominica : n={len(dom_sec_mad)} tags | mean={float(np.mean(dom_sec_mad)):+.4f}")
    summarize(pm_tag, "Pace-matched SD (tag)", by_day=False)
    return 0


if __name__ == "__main__":
    sys.exit(main())
