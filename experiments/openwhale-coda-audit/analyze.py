#!/usr/bin/env python3
"""OpenWhale Coda Library v1 structural audit, T-5076 / W01 transfer, and synthetic filter null.

Standard-library-only implementation (Python 3.11+) following the frozen plan in
experiments/openwhale-coda-audit/plan.md. External OpenWhale CSV tables are never
stored inside Git; resolve them via --data-dir, WHALES_DATA_DIR, or the default
user cache, with strict byte-size and SHA-256 verification.

Usage:
    WHALES_DATA_DIR=/path/to/cache python3 -I -B experiments/openwhale-coda-audit/analyze.py
    WHALES_DATA_DIR=/path/to/cache python3 -I -B experiments/openwhale-coda-audit/analyze.py --no-write
"""

from __future__ import annotations

import argparse
import bisect
import collections
import csv
import datetime
import gzip
import hashlib
import itertools
import math
import operator
import os
import pathlib
import random
import sys
from urllib.request import urlopen

ROOT = pathlib.Path(__file__).resolve().parents[2]
EXP_DIR = pathlib.Path(__file__).resolve().parent
SUMMARY_PATH = EXP_DIR / "summary.txt"
KNOWN_FAULTS_PATH = ROOT / "tools" / "known-faults.csv"
WIL2020_REC_PATH = ROOT / "experiments" / "whale-minutes" / "recordings" / "WIL2020-371.csv.gz"

OPENWHALE_REV = "c1c4d3a796f801c2a478df1eff87da6c0a18c134"
OPENWHALE_BASE = f"https://huggingface.co/datasets/crimeacs/OpenWhale/resolve/{OPENWHALE_REV}/extra/coda-library-v1"
PINNED_TABLES: dict[str, tuple[int, str]] = {
    "expert": (39731, "f04990179fdc7a223f92126f06fd890723385af310ca9d84881e0d4b80f37143"),
    "candidates": (1750393, "0e4746bcbe43fe72223e57e7db46643cbf7da5f1e4c625e9835d7dde8171afc1"),
}

TRUST_RANK = {"labelled": 0, "likely": 1, "weak": 2}
LEVEL_RANK = {"A": 0, "B": 1, "C": 2, "D": 3}
TOP2_PHR_RECORDINGS = frozenset({"PHR_A_04_110617_141230", "PHR_A_04_110618_123345"})

BAR_R = 0.3302
BAR_R2 = 0.0493
MIN_T5076_DATES = 8
MIN_T5076_CODAS = 300
MIN_W01_MATCHED = 20
MIN_W01_DATES = 4

B_BOOT = 2000
P_PERM = 1999
SEED_BOOT_T5076 = 20270102
SEED_PERM_T5076 = 20270103
SEED_BOOT_W01 = 20270104
TINY = 1e-12


def default_data_dir() -> pathlib.Path:
    env = (os.environ.get("WHALES_DATA_DIR") or "").strip()
    if env:
        return pathlib.Path(env).expanduser()
    return pathlib.Path.home() / ".cache" / "whales2human" / "openwhale-v1"


def ensure_pinned_csv(data_dir: pathlib.Path, name: str, allow_fetch: bool) -> pathlib.Path:
    size, digest = PINNED_TABLES[name]
    path = data_dir / f"{name}.csv"
    if not path.exists():
        if not allow_fetch:
            raise FileNotFoundError(
                f"Missing {path.name} in data dir. Fetch via tools/coda-library/openwhale.py or pass --fetch."
            )
        data_dir.mkdir(parents=True, exist_ok=True)
        with urlopen(f"{OPENWHALE_BASE}/{name}.csv", timeout=30) as resp:
            blob = resp.read(size + 1)
        if len(blob) != size or hashlib.sha256(blob).hexdigest() != digest:
            raise ValueError(f"Fetched {name}.csv failed size/SHA-256 verification")
        with path.open("xb") as out:
            out.write(blob)
    blob = path.read_bytes()
    actual_sha = hashlib.sha256(blob).hexdigest()
    if len(blob) != size or actual_sha != digest:
        raise ValueError(
            f"Pinned check failed for {name}.csv: size={len(blob)} (expected {size}), sha256={actual_sha} (expected {digest})"
        )
    return path


def median_val(vals: list[float]) -> float:
    s = sorted(vals)
    n = len(s)
    mid = n // 2
    if n % 2 == 1:
        return s[mid]
    return 0.5 * (s[mid - 1] + s[mid])


def cv_pop(gaps: list[float]) -> float:
    m = len(gaps)
    mu = sum(gaps) / m
    var = sum((g - mu) ** 2 for g in gaps) / m
    return math.sqrt(var) / mu


def cv_sample(gaps: list[float]) -> float | None:
    m = len(gaps)
    if m < 2:
        return None
    mu = sum(gaps) / m
    var = sum((g - mu) ** 2 for g in gaps) / (m - 1)
    return math.sqrt(var) / mu


def uneven_clauses(gaps: list[float]) -> dict[str, bool]:
    m = len(gaps)
    mn = min(gaps)
    mx = max(gaps)
    med = median_val(gaps)
    cvp = cv_pop(gaps)
    step2 = max(abs(gaps[j + 2] - gaps[j]) for j in range(m - 2)) if m >= 3 else 0.0
    c_min = mn >= 0.045
    c_ratio = mx < 2.6 * mn
    c_med = 0.060 <= med <= 0.220
    c_cv = cvp >= 0.065
    c_step2 = m >= 3 and step2 >= 0.006
    uneven = c_min and c_ratio and c_med and c_cv and c_step2
    clicks = m + 1
    full = (5 <= clicks <= 12) and (mx <= 0.255) and uneven
    return {
        "c_min45": c_min,
        "c_ratio26": c_ratio,
        "c_med60_220": c_med,
        "c_cv065": c_cv,
        "c_step2_6ms": c_step2,
        "uneven_timing": uneven,
        "find_groups_full": full,
    }


def find_groups_full(gaps: list[float]) -> bool:
    m = len(gaps)
    clicks = m + 1
    if clicks < 5 or clicks > 12:
        return False
    mn = min(gaps)
    if mn < 0.045:
        return False
    mx = max(gaps)
    if mx > 0.255 or mx >= 2.6 * mn:
        return False
    med = median_val(gaps)
    if med < 0.060 or med > 0.220:
        return False
    if cv_pop(gaps) < 0.065:
        return False
    if m < 3:
        return False
    return max(abs(gaps[j + 2] - gaps[j]) for j in range(m - 2)) >= 0.006


def load_table(path: pathlib.Path, table_kind: str) -> list[dict]:
    rows: list[dict] = []
    seen_ids: set[str] = set()
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        for idx, raw in enumerate(reader):
            uid = (raw["id"] or "").strip()
            if not uid or uid in seen_ids:
                raise ValueError(f"Duplicate or empty id in {table_kind}: {uid!r}")
            seen_ids.add(uid)
            day = (raw["date"] or "").strip()
            datetime.date.fromisoformat(day)
            times = [float(tok) for tok in (raw["click_times_s"] or "").split()]
            clicks = int((raw["clicks"] or "").strip())
            if clicks != len(times) or clicks < 2 or not all(math.isfinite(t) for t in times):
                raise ValueError(f"Invalid click times for {uid}")
            gaps = [times[j + 1] - times[j] for j in range(clicks - 1)]
            if any(g <= 0.0 for g in gaps):
                raise ValueError(f"Non-positive gap in {uid}")
            src_raw = (raw["sources"] or "").strip()
            source_code = "DSWP_S01_S07" if table_kind == "expert" else src_raw.split()[-1]
            recording = (raw["recording"] or "").strip()
            recorder = (raw["recorder"] or "").strip()
            place = (raw["place"] or "").strip()
            sound = (raw["sound"] or "").strip()
            source_url = (raw["source_url"] or "").strip()
            method = (raw["method"] or "").strip()
            det_ver = (raw["detector_version"] or "").strip()
            trust = (raw["trust"] or "").strip()
            level = (raw["level"] or "").strip()
            channel = int((raw["channel"] or "").strip())
            source_hz = int((raw["source_hz"] or "").strip())

            times_us = [round(t * 1e6) for t in times]
            gaps_us = [times_us[j + 1] - times_us[j] for j in range(clicks - 1)]
            nearly_fixed = (len(gaps_us) >= 4) and ((max(gaps_us) - min(gaps_us)) <= 1000)
            grid_20ms = (clicks >= 5) and all(
                abs((t - times_us[0] + 10000) % 20000 - 10000) <= 2200 for t in times_us
            )
            cvp = cv_pop(gaps)
            cvs = cv_sample(gaps)
            u_flags = uneven_clauses(gaps)

            hay = f"{recording} {sound} {source_url}".lower()
            rec_low = recorder.lower()
            if table_kind == "candidates":
                f_drop = (source_hz == 10000) and ("kauai_a_01" in hay or "phr_a_05" in hay)
                f_onev = "saipan_a_06_150529_004945" in hay
                f_dead = (
                    ("wil2020-371" in rec_low and "2021-01-09" <= day <= "2021-07-21")
                    or ("vac2019-510" in rec_low and "2019-10-26" <= day <= "2020-07-14")
                    or ("vac2018-506" in rec_low and day >= "2018-06-26")
                )
                f_gulf_s9 = (
                    source_code == "BOEM"
                    and ("_s9_" in hay or "/s9/" in source_url.lower())
                    and day >= "2020-04-02"
                )
                faults = {
                    "fault_islands_dropouts": f_drop,
                    "fault_islands_one_value": f_onev,
                    "fault_lander_dead_stretch": f_dead,
                    "fault_gulf_s9": f_gulf_s9,
                    "known_fault_any": f_drop or f_onev or f_dead or f_gulf_s9,
                }
            else:
                clip_num = int(recording.split("_", 1)[1]) if recording.startswith("dswp_") else -1
                f_mis = 363 <= clip_num <= 387
                f_flat = 1206 <= clip_num <= 1422
                faults = {
                    "fault_s07_mismatch_clips": f_mis,
                    "fault_s07_flat_tops": f_flat,
                    "known_fault_any": f_mis or f_flat,
                }

            rows.append(
                {
                    "row_index": idx,
                    "id": uid,
                    "recording": recording,
                    "recorder": recorder,
                    "place": place,
                    "date": day,
                    "channel": channel,
                    "start_t": times[0],
                    "end_t": times[-1],
                    "duration": times[-1] - times[0],
                    "times": times,
                    "gaps": gaps,
                    "clicks": clicks,
                    "min_gap": min(gaps),
                    "max_gap": max(gaps),
                    "med_gap": median_val(gaps),
                    "cv_pop": cvp,
                    "cv_sample": cvs,
                    "nearly_fixed_beat": nearly_fixed,
                    "grid_20ms_fit": grid_20ms,
                    "uneven": u_flags,
                    "trust": trust,
                    "level": level,
                    "source_code": source_code,
                    "method": method,
                    "detector_version": det_ver,
                    "source_hz": source_hz,
                    "faults": faults,
                }
            )
    return rows


def analyze_overlaps(rows: list[dict]) -> dict:
    by_rec = collections.defaultdict(list)
    for idx, r in enumerate(rows):
        by_rec[(r["recording"], r["channel"])].append(idx)

    adj: dict[int, list[int]] = {i: [] for i in range(len(rows))}
    pair_count = 0
    shared_click_pairs = 0
    nested_pairs = 0
    same_det_pairs = 0
    cross_det_pairs = 0

    for _key, idxs in by_rec.items():
        if len(idxs) < 2:
            continue
        k = len(idxs)
        for a in range(k):
            i = idxs[a]
            ri = rows[i]
            for b in range(a + 1, k):
                j = idxs[b]
                rj = rows[j]
                if max(ri["start_t"], rj["start_t"]) <= min(ri["end_t"], rj["end_t"]):
                    pair_count += 1
                    adj[i].append(j)
                    adj[j].append(i)
                    if ri["detector_version"] == rj["detector_version"]:
                        same_det_pairs += 1
                    else:
                        cross_det_pairs += 1
                    ti, tj = ri["times"], rj["times"]
                    has_shared = any(abs(x - y) <= 0.005 for x in ti for y in tj)
                    if has_shared:
                        shared_click_pairs += 1
                    small, big = (ti, tj) if len(ti) <= len(tj) else (tj, ti)
                    if all(min(abs(x - y) for y in big) <= 0.005 for x in small):
                        nested_pairs += 1

    visited = [False] * len(rows)
    in_overlap = set()
    kept_dedup = set()
    drop_all_ovl_kept = set()
    comp_sizes: list[int] = []
    ovl_components = 0

    for i in range(len(rows)):
        if visited[i]:
            continue
        stack = [i]
        visited[i] = True
        comp = []
        while stack:
            u = stack.pop()
            comp.append(u)
            for v in adj[u]:
                if not visited[v]:
                    visited[v] = True
                    stack.append(v)
        comp.sort()
        comp_sizes.append(len(comp))
        if len(comp) == 1:
            kept_dedup.add(comp[0])
            drop_all_ovl_kept.add(comp[0])
        else:
            ovl_components += 1
            for u in comp:
                in_overlap.add(u)
            rep = min(
                comp,
                key=lambda u: (
                    TRUST_RANK[rows[u]["trust"]],
                    LEVEL_RANK[rows[u]["level"]],
                    -rows[u]["clicks"],
                    rows[u]["start_t"],
                    rows[u]["id"],
                ),
            )
            kept_dedup.add(rep)

    # Exact timing copies across table
    seen_sig: set[tuple] = set()
    exact_copies = 0
    for r in rows:
        sig = (r["date"], r["clicks"], tuple(round(g, 4) for g in r["gaps"]))
        if sig in seen_sig:
            exact_copies += 1
        else:
            seen_sig.add(sig)

    return {
        "overlap_pairs": pair_count,
        "shared_click_5ms_pairs": shared_click_pairs,
        "nested_5ms_pairs": nested_pairs,
        "same_detector_pairs": same_det_pairs,
        "cross_detector_pairs": cross_det_pairs,
        "overlap_components": ovl_components,
        "rows_in_overlap": len(in_overlap),
        "rows_removed_dedup": len(rows) - len(kept_dedup),
        "max_component_size": max(comp_sizes) if comp_sizes else 0,
        "kept_dedup_indices": kept_dedup,
        "drop_all_ovl_indices": drop_all_ovl_kept,
        "exact_timing_copies": exact_copies,
    }


def percentile(values: list[float], q: float) -> float:
    s = sorted(values)
    idx = q * (len(s) - 1)
    lo = int(idx)
    hi = min(lo + 1, len(s) - 1)
    return s[lo] + (s[hi] - s[lo]) * (idx - lo)


def fmt_opt(val: float | None, spec: str = "+.6f") -> str:
    if val is None or not math.isfinite(val):
        return "NA"
    return format(val, spec)


def score_t5076(items: list[tuple[str, int, list[float]]]) -> dict:
    """items: list of (date, clicks, gaps) in file order."""
    elig = [(d, n, g) for d, n, g in items if 4 <= n <= 10 and min(g) >= 0.015]
    n_elig = len(elig)
    dates_all = sorted({d for d, _, _ in elig})

    cells: dict[tuple[str, int], list[tuple[float, float]]] = collections.defaultdict(list)
    by_date_raw: dict[str, list[tuple[float, float, float]]] = collections.defaultdict(list)
    for d, n, g in elig:
        x = math.log(g[0])
        y = math.log(sum(g[1:]))
        ln_m = math.log(n - 1)
        cells[(d, n)].append((x, y))
        by_date_raw[d].append((x, y, ln_m))

    # Cell summaries
    cell_stats: dict[tuple[str, int], tuple[int, float, float, float, float, float]] = {}
    for key, pts in cells.items():
        k = len(pts)
        mx = sum(p[0] for p in pts) / k
        my = sum(p[1] for p in pts) / k
        sxx = sum((x - mx) ** 2 for x, _ in pts)
        syy = sum((y - my) ** 2 for _, y in pts)
        sxy = sum((x - mx) * (y - my) for x, y in pts)
        cell_stats[key] = (k, mx, my, sxx, syy, sxy)

    per_date_cell: dict[str, list[float | int]] = collections.defaultdict(lambda: [0.0, 0.0, 0.0, 0])
    for (d, _n), (k, _mx, _my, sxx, syy, sxy) in cell_stats.items():
        if k >= 2:
            acc = per_date_cell[d]
            acc[0] += sxx
            acc[1] += syy
            acc[2] += sxy
            acc[3] += k

    cell_dates = sorted(per_date_cell)
    contrib_dates = [d for d in cell_dates if per_date_cell[d][0] > TINY]
    codas_in_cells = sum(per_date_cell[d][3] for d in cell_dates)
    codas_in_contrib = sum(per_date_cell[d][3] for d in contrib_dates)

    tot_sxx = sum(per_date_cell[d][0] for d in cell_dates)
    tot_syy = sum(per_date_cell[d][1] for d in cell_dates)
    tot_sxy = sum(per_date_cell[d][2] for d in cell_dates)
    r_prim = tot_sxy / math.sqrt(tot_sxx * tot_syy) if (tot_sxx > TINY and tot_syy > TINY) else None
    beta_prim = tot_sxy / tot_sxx if tot_sxx > TINY else None

    # Date-cluster bootstrap 95% CI for r_prim
    r_ci = None
    if r_prim is not None and len(cell_dates) >= 2:
        vecs = [per_date_cell[d] for d in cell_dates]
        rng = random.Random(SEED_BOOT_T5076)
        draws = []
        nd = len(vecs)
        for _ in range(B_BOOT):
            bxx = byy = bxy = 0.0
            for _ in range(nd):
                v = vecs[rng.randrange(nd)]
                bxx += v[0]
                byy += v[1]
                bxy += v[2]
            if bxx > TINY and byy > TINY:
                draws.append(bxy / math.sqrt(bxx * byy))
        if draws:
            r_ci = (percentile(draws, 0.025), percentile(draws, 0.975))

    # Within-cell permutation p-value
    p_perm = None
    if r_prim is not None:
        rng_p = random.Random(SEED_PERM_T5076)
        groups = []
        for key in sorted(cells):
            pts = cells[key]
            if len(pts) >= 2:
                mx = sum(p[0] for p in pts) / len(pts)
                my = sum(p[1] for p in pts) / len(pts)
                groups.append(([x - mx for x, _ in pts], [y - my for _, y in pts]))
        denom = math.sqrt(tot_sxx * tot_syy)
        hits = 0
        obs_abs = abs(r_prim) - TINY
        mul = operator.mul
        for _ in range(P_PERM):
            psxy = 0.0
            for xs, ys in groups:
                shuf = ys[:]
                rng_p.shuffle(shuf)
                psxy += sum(map(mul, xs, shuf))
            if abs(psxy / denom) >= obs_abs:
                hits += 1
        p_perm = (1 + hits) / (P_PERM + 1)

    # Primary LODO R^2 and within-date LODO R^2
    r2_lodo = None
    r2_lodo_within = None
    scored_lodo = 0
    if len(dates_all) >= 2:
        sse0 = sse1 = 0.0
        sse0_w = sse1_w = 0.0
        for held in dates_all:
            tr_n: dict[int, list[float]] = collections.defaultdict(lambda: [0, 0.0, 0.0])
            tr_sxx = tr_sxy = 0.0
            for (d, n), (k, mx, my, cxx, _cyy, cxy) in cell_stats.items():
                if d == held:
                    continue
                t = tr_n[n]
                t[0] += k
                t[1] += k * mx
                t[2] += k * my
                if k >= 2:
                    tr_sxx += cxx
                    tr_sxy += cxy
            if tr_sxx <= TINY:
                continue
            b_tr = tr_sxy / tr_sxx
            for (d, n), (k, mx, my, cxx, cyy, cxy) in cell_stats.items():
                if d != held:
                    continue
                if n in tr_n and tr_n[n][0] >= 2:
                    ax = tr_n[n][1] / tr_n[n][0]
                    ay = tr_n[n][2] / tr_n[n][0]
                    sse0 += cyy + k * (my - ay) ** 2
                    sse1 += cyy - 2.0 * b_tr * cxy + b_tr * b_tr * cxx + k * (my - ay - b_tr * (mx - ax)) ** 2
                    scored_lodo += k
                if k >= 2:
                    sse0_w += cyy
                    sse1_w += cyy - 2.0 * b_tr * cxy + b_tr * b_tr * cxx
        if sse0 > TINY:
            r2_lodo = 1.0 - sse1 / sse0
        if sse0_w > TINY:
            r2_lodo_within = 1.0 - sse1_w / sse0_w

    # Unconditioned within-date r_uncond, r(x, ln(m)), and R^2_LODO,uncond
    per_date_uncond: dict[str, tuple[int, float, float, float, float, float, float, float]] = {}
    for d in sorted(by_date_raw):
        pts = by_date_raw[d]
        k = len(pts)
        mx = sum(p[0] for p in pts) / k
        my = sum(p[1] for p in pts) / k
        mm = sum(p[2] for p in pts) / k
        sxx = sum((x - mx) ** 2 for x, _, _ in pts)
        syy = sum((y - my) ** 2 for _, y, _ in pts)
        sxy = sum((x - mx) * (y - my) for x, y, _ in pts)
        smm = sum((lm - mm) ** 2 for _, _, lm in pts)
        sxm = sum((x - mx) * (lm - mm) for x, _, lm in pts)
        per_date_uncond[d] = (k, mx, my, sxx, syy, sxy, smm, sxm)

    u_dates = [d for d in sorted(per_date_uncond) if per_date_uncond[d][0] >= 2]
    u_sxx = sum(per_date_uncond[d][3] for d in u_dates)
    u_syy = sum(per_date_uncond[d][4] for d in u_dates)
    u_sxy = sum(per_date_uncond[d][5] for d in u_dates)
    u_smm = sum(per_date_uncond[d][6] for d in u_dates)
    u_sxm = sum(per_date_uncond[d][7] for d in u_dates)
    r_uncond = u_sxy / math.sqrt(u_sxx * u_syy) if (u_sxx > TINY and u_syy > TINY) else None
    r_x_lnm = u_sxm / math.sqrt(u_sxx * u_smm) if (u_sxx > TINY and u_smm > TINY) else None

    r_uncond_ci = None
    if r_uncond is not None and len(u_dates) >= 2:
        uvecs = [(per_date_uncond[d][3], per_date_uncond[d][4], per_date_uncond[d][5]) for d in u_dates]
        rng_u = random.Random(SEED_BOOT_T5076)
        udraws = []
        nud = len(uvecs)
        for _ in range(B_BOOT):
            bxx = byy = bxy = 0.0
            for _ in range(nud):
                vx, vy, vxy = uvecs[rng_u.randrange(nud)]
                bxx += vx
                byy += vy
                bxy += vxy
            if bxx > TINY and byy > TINY:
                udraws.append(bxy / math.sqrt(bxx * byy))
        if udraws:
            r_uncond_ci = (percentile(udraws, 0.025), percentile(udraws, 0.975))

    r2_lodo_uncond = None
    if len(dates_all) >= 2:
        usse0 = usse1 = 0.0
        for held in dates_all:
            tr_k = 0
            tr_sx = tr_sy = tr_sxx = tr_sxy = 0.0
            for d, (k, mx, my, sxx, _syy, sxy, _smm, _sxm) in per_date_uncond.items():
                if d == held:
                    continue
                tr_k += k
                tr_sx += k * mx
                tr_sy += k * my
                if k >= 2:
                    tr_sxx += sxx
                    tr_sxy += sxy
            if tr_k < 2 or tr_sxx <= TINY:
                continue
            ax = tr_sx / tr_k
            ay = tr_sy / tr_k
            b_u = tr_sxy / tr_sxx
            hk, hmx, hmy, hxx, hyy, hxy, _hmm, _hxm = per_date_uncond[held]
            usse0 += hyy + hk * (hmy - ay) ** 2
            usse1 += hyy - 2.0 * b_u * hxy + b_u * b_u * hxx + hk * (hmy - ay - b_u * (hmx - ax)) ** 2
        if usse0 > TINY:
            r2_lodo_uncond = 1.0 - usse1 / usse0

    return {
        "n_elig": n_elig,
        "dates_elig": len(dates_all),
        "dates_cell": len(cell_dates),
        "dates_contrib": len(contrib_dates),
        "codas_in_cells": codas_in_cells,
        "codas_in_contrib": codas_in_contrib,
        "scored_lodo": scored_lodo,
        "r": r_prim,
        "r_ci": r_ci,
        "beta": beta_prim,
        "p_perm": p_perm,
        "r2_lodo": r2_lodo,
        "r2_lodo_within": r2_lodo_within,
        "r_uncond": r_uncond,
        "r_uncond_ci": r_uncond_ci,
        "r2_lodo_uncond": r2_lodo_uncond,
        "r_x_lnm": r_x_lnm,
    }


def w01_opening(gaps: list[float]) -> tuple[str, float | None]:
    if len(gaps) < 8:
        return "fail_lt9", None
    q = gaps[:8]
    if min(q) < 0.015 - 1e-8:
        return "fail_min15", None
    if max(q[:2]) > 0.23 + 1e-7:
        return "fail_first2_230", None
    k0 = 1 if q[1] > q[0] else 0
    pace = median_val(q[k0 + 1 : k0 + 7] if q[k0] >= 0.1 - 1e-10 else q[:6])
    if pace < 0.030:
        return "fail_pace_lt30", None
    if pace > 0.060:
        return "fail_pace_gt60", None
    return "eligible", pace


def score_w01(items: list[tuple[str, int, list[float]]]) -> dict:
    """Exact frozen W01 scorer matching experiments/closing.py."""
    attr = collections.Counter()
    by_day: dict[str, list[tuple[list[float], float]]] = collections.defaultdict(list)
    for d, _n, g in items:
        status, pace = w01_opening(g)
        attr[status] += 1
        if status == "eligible" and pace is not None:
            by_day[d].append((g, pace))

    issued = hits = matched = matched_hits = 0
    matched_exp = 0.0
    exact_hits = 0
    exact_exp = 0.0
    rem = [0, 0, 0, 0]
    unmiss_le11 = 0
    ge12_issued = ge12_hits = 0
    ge12_matched = ge12_matched_hits = 0
    ge12_matched_exp = 0.0
    trig12_issued = trig12_hits = 0

    day_issued_vec: list[tuple[int, int]] = []
    day_matched_vec: list[tuple[int, int, float]] = []
    day_equal_rates: list[tuple[float, float]] = []

    for d in sorted(by_day):
        group = by_day[d]
        d_iss = d_hit = 0
        d_obs: list[int] = []
        d_ref: list[float] = []
        # Precompute prefix sums and first >= 0.100 trigger index for fast exact peer lookup
        prepped = []
        for ridx, (g, pace) in enumerate(group):
            pref = list(itertools.accumulate(g, initial=0.0))
            ft = next((i + 1 for i in range(7, len(g)) if g[i] >= 0.100), len(g) + 1)
            prepped.append((pace, ridx, len(g), ft, pref))
        by_pace = sorted(prepped, key=lambda x: (x[0], x[1]))
        paces_sorted = [x[0] for x in by_pace]

        for pace, _ridx, glen, ft, pref in prepped:
            if ft > glen:
                continue
            k = ft
            clicks = glen + 1
            left = glen - k
            hit = 1 if left <= 2 else 0
            issued += 1
            hits += hit
            d_iss += 1
            d_hit += hit
            rem[min(3, left)] += 1
            if clicks <= 11:
                unmiss_le11 += 1
            else:
                ge12_issued += 1
                ge12_hits += hit
            if k >= 11:
                trig12_issued += 1
                trig12_hits += hit

            elapsed = pref[k]
            lo = bisect.bisect_left(paces_sorted, pace - 0.010 - 1e-12)
            hi = bisect.bisect_right(paces_sorted, pace + 0.010 + 1e-12)
            peers = []
            for p_idx in range(lo, hi):
                opace, oridx, hlen, hft, hpref = by_pace[p_idx]
                if hlen < k or hft <= k:
                    continue
                dp = abs(opace - pace)
                if dp > 0.010:
                    continue
                dt = abs(hpref[k] - elapsed)
                if dt <= 0.100:
                    peers.append((dt + 4.0 * dp, oridx, hlen - k))
            if peers:
                peers.sort(key=lambda x: (x[0], x[1]))
                near = peers[:3]
                exp_h = sum(1 for _, _, lf in near if lf <= 2) / len(near)
                exp_1 = sum(1 for _, _, lf in near if lf == 1) / len(near)
                d_obs.append(hit)
                d_ref.append(exp_h)
                exact_hits += 1 if left == 1 else 0
                exact_exp += exp_1
                if clicks >= 12:
                    ge12_matched += 1
                    ge12_matched_hits += hit
                    ge12_matched_exp += exp_h
        if d_iss:
            day_issued_vec.append((d_iss, d_hit))
        if d_obs:
            matched += len(d_obs)
            matched_hits += sum(d_obs)
            matched_exp += sum(d_ref)
            day_matched_vec.append((len(d_obs), sum(d_obs), sum(d_ref)))
            day_equal_rates.append((sum(d_obs) / len(d_obs), sum(d_ref) / len(d_ref)))

    eligible = attr["eligible"]
    hit_rate = hits / issued if issued else None
    matched_diff = (matched_hits - matched_exp) / matched if matched else None
    ge12_diff = (ge12_matched_hits - ge12_matched_exp) / ge12_matched if ge12_matched else None

    rng = random.Random(SEED_BOOT_W01)
    hit_ci = None
    if len(day_issued_vec) >= 2:
        nd = len(day_issued_vec)
        draws = []
        for _ in range(B_BOOT):
            si = sh = 0
            for _ in range(nd):
                di, dh = day_issued_vec[rng.randrange(nd)]
                si += di
                sh += dh
            if si:
                draws.append(sh / si)
        if draws:
            hit_ci = (percentile(draws, 0.025), percentile(draws, 0.975))

    diff_ci = None
    if len(day_matched_vec) >= 2:
        nd = len(day_matched_vec)
        draws = []
        for _ in range(B_BOOT):
            sm = sh = 0
            se = 0.0
            for _ in range(nd):
                dm, dh, de = day_matched_vec[rng.randrange(nd)]
                sm += dm
                sh += dh
                se += de
            if sm:
                draws.append((sh - se) / sm)
        if draws:
            diff_ci = (percentile(draws, 0.025), percentile(draws, 0.975))

    eq_obs = sum(a for a, _ in day_equal_rates) / len(day_equal_rates) if day_equal_rates else None
    eq_exp = sum(b for _, b in day_equal_rates) / len(day_equal_rates) if day_equal_rates else None

    return {
        "total": len(items),
        "fail_lt9": attr["fail_lt9"],
        "fail_min15": attr["fail_min15"],
        "fail_first2_230": attr["fail_first2_230"],
        "fail_pace_lt30": attr["fail_pace_lt30"],
        "fail_pace_gt60": attr["fail_pace_gt60"],
        "eligible": eligible,
        "no_forecast": eligible - issued,
        "issued": issued,
        "hits": hits,
        "hit_rate": hit_rate,
        "hit_ci": hit_ci,
        "issued_dates": len(day_issued_vec),
        "rem": rem,
        "unmiss_le11": unmiss_le11,
        "ge12_issued": ge12_issued,
        "ge12_hits": ge12_hits,
        "trig12_issued": trig12_issued,
        "trig12_hits": trig12_hits,
        "matched": matched,
        "matched_dates": len(day_matched_vec),
        "matched_hits": matched_hits,
        "matched_exp": matched_exp,
        "matched_diff": matched_diff,
        "matched_diff_ci": diff_ci,
        "ge12_matched": ge12_matched,
        "ge12_matched_hits": ge12_matched_hits,
        "ge12_matched_exp": ge12_matched_exp,
        "ge12_diff": ge12_diff,
        "exact_hits": exact_hits,
        "exact_exp": exact_exp,
        "eq_obs": eq_obs,
        "eq_exp": eq_exp,
    }


def score_w01_rel2x(items: list[tuple[str, int, list[float]]]) -> dict:
    """Secondary pace-adapted diagnostic: 2x opening median slowdown from click 9."""
    by_day: dict[str, list[tuple[list[float], float]]] = collections.defaultdict(list)
    eligible = 0
    for d, _n, g in items:
        if len(g) < 8 or min(g[:8]) < 0.015:
            continue
        pace = median_val(g[:6])
        eligible += 1
        by_day[d].append((g, pace))

    issued = hits = matched = matched_hits = 0
    matched_exp = 0.0
    unmiss_le11 = ge12_matched = ge12_matched_hits = 0
    ge12_matched_exp = 0.0
    day_matched_vec: list[tuple[int, int, float]] = []
    issued_days = 0

    for d in sorted(by_day):
        group = by_day[d]
        d_iss = 0
        d_obs: list[int] = []
        d_ref: list[float] = []
        prepped = []
        for ridx, (g, pace) in enumerate(group):
            pref = list(itertools.accumulate(g, initial=0.0))
            thr = 2.0 * pace
            ft = next((i + 1 for i in range(7, len(g)) if g[i] >= thr), len(g) + 1)
            prepped.append((math.log(pace), pace, ridx, len(g), ft, pref))
        by_lp = sorted(prepped, key=lambda x: (x[0], x[2]))
        lps_sorted = [x[0] for x in by_lp]

        for lpace, pace, _ridx, glen, ft, pref in prepped:
            if ft > glen:
                continue
            k = ft
            d_iss += 1
            issued += 1
            clicks = glen + 1
            left = glen - k
            hit = 1 if left <= 2 else 0
            hits += hit
            if clicks <= 11:
                unmiss_le11 += 1
            elapsed = pref[k]
            lo = bisect.bisect_left(lps_sorted, lpace - 0.20 - 1e-12)
            hi = bisect.bisect_right(lps_sorted, lpace + 0.20 + 1e-12)
            peers = []
            max_dt = 2.0 * pace
            for p_idx in range(lo, hi):
                olp, _opace, oridx, hlen, hft, hpref = by_lp[p_idx]
                if hlen < k or hft <= k:
                    continue
                dlp = abs(olp - lpace)
                if dlp > 0.20:
                    continue
                dt = abs(hpref[k] - elapsed)
                if dt <= max_dt:
                    peers.append((dt / pace + 4.0 * dlp, oridx, hlen - k))
            if peers:
                peers.sort(key=lambda x: (x[0], x[1]))
                near = peers[:3]
                exp_h = sum(1 for _, _, lf in near if lf <= 2) / len(near)
                d_obs.append(hit)
                d_ref.append(exp_h)
                if clicks >= 12:
                    ge12_matched += 1
                    ge12_matched_hits += hit
                    ge12_matched_exp += exp_h
        if d_iss:
            issued_days += 1
        if d_obs:
            matched += len(d_obs)
            matched_hits += sum(d_obs)
            matched_exp += sum(d_ref)
            day_matched_vec.append((len(d_obs), sum(d_obs), sum(d_ref)))

    diff = (matched_hits - matched_exp) / matched if matched else None
    diff_ci = None
    if len(day_matched_vec) >= 2:
        rng = random.Random(SEED_BOOT_W01)
        nd = len(day_matched_vec)
        draws = []
        for _ in range(B_BOOT):
            sm = sh = 0
            se = 0.0
            for _ in range(nd):
                dm, dh, de = day_matched_vec[rng.randrange(nd)]
                sm += dm
                sh += dh
                se += de
            if sm:
                draws.append((sh - se) / sm)
        if draws:
            diff_ci = (percentile(draws, 0.025), percentile(draws, 0.975))

    return {
        "eligible": eligible,
        "issued": issued,
        "issued_dates": issued_days,
        "hits": hits,
        "hit_rate": hits / issued if issued else None,
        "unmiss_le11": unmiss_le11,
        "matched": matched,
        "matched_dates": len(day_matched_vec),
        "matched_hits": matched_hits,
        "matched_exp": matched_exp,
        "matched_diff": diff,
        "matched_diff_ci": diff_ci,
        "ge12_matched": ge12_matched,
        "ge12_matched_hits": ge12_matched_hits,
        "ge12_matched_exp": ge12_matched_exp,
    }


def synth_dates(start_iso: str, count: int) -> list[str]:
    base = datetime.date.fromisoformat(start_iso)
    return [(base + datetime.timedelta(days=i)).isoformat() for i in range(count)]


def run_synthetic_suite(cand_dedup_rows: list[dict]) -> tuple[list[tuple[str, dict, int, int, int]], dict]:
    t5076_dates = synth_dates("2099-01-01", 40)
    per_date_target = 100
    synth_t5076_results: list[tuple[str, dict, int, int, int]] = []

    def gen_fixed_trials(seed: int, draw_fn, predicate) -> tuple[list[tuple[str, int, list[float]]], int, int]:
        rng = random.Random(seed)
        out = []
        attempted = 0
        for d in t5076_dates:
            got = 0
            while got < per_date_target:
                attempted += 1
                g = draw_fn(rng)
                if predicate(g):
                    out.append((d, len(g) + 1, g))
                    got += 1
        return out, len(out), attempted

    def gen_stream(seed: int, sigma: float, predicate) -> tuple[list[tuple[str, int, list[float]]], int, int]:
        rng = random.Random(seed)
        out = []
        attempted = 0
        for d in t5076_dates:
            got = 0
            cur: list[float] = []
            while got < per_date_target:
                g = max(0.005, 0.140 * math.exp(rng.gauss(0.0, sigma)))
                if g > 0.255:
                    if cur:
                        clicks = len(cur) + 1
                        if 5 <= clicks <= 10:
                            attempted += 1
                            if predicate(cur):
                                out.append((d, clicks, cur))
                                got += 1
                        cur = []
                else:
                    cur.append(g)
        return out, len(out), attempted

    # D0: Positive calibration control
    def draw_d0(rng: random.Random) -> list[float]:
        n = rng.randint(5, 10)
        tempo = rng.gauss(0.0, 0.28)
        return [max(0.015, 0.110 * math.exp(tempo + rng.gauss(0.0, 0.16))) for _ in range(n - 1)]

    for name, seed, pred in (
        ("D0_unfiltered", 20270200, lambda _g: True),
        ("D0_uneven", 20270201, find_groups_full),
    ):
        items, acc, att = gen_fixed_trials(seed, draw_d0, pred)
        synth_t5076_results.append((name, score_t5076(items), acc, att, 0))

    # D1: Broad log-uniform i.i.d. [45 ms, 255 ms]
    lo_ln, hi_ln = math.log(0.045), math.log(0.255)

    def draw_d1(rng: random.Random) -> list[float]:
        n = rng.randint(5, 10)
        return [math.exp(rng.uniform(lo_ln, hi_ln)) for _ in range(n - 1)]

    for name, seed, pred in (
        ("D1_unfiltered", 20270202, lambda _g: True),
        ("D1_uneven", 20270203, find_groups_full),
    ):
        items, acc, att = gen_fixed_trials(seed, draw_d1, pred)
        synth_t5076_results.append((name, score_t5076(items), acc, att, 0))

    # D2 & D3: Stationary segmented streams
    for name, seed, sigma, pred in (
        ("D2_seg_only", 20270204, 0.45, lambda g: min(g) >= 0.015),
        ("D2_uneven", 20270205, 0.45, find_groups_full),
        ("D3_seg_only", 20270206, 0.70, lambda g: min(g) >= 0.015),
        ("D3_uneven", 20270207, 0.70, find_groups_full),
    ):
        items, acc, att = gen_stream(seed, sigma, pred)
        synth_t5076_results.append((name, score_t5076(items), acc, att, 0))

    # D4: Constant 120 ms + 20 ms Gaussian jitter
    def draw_d4(rng: random.Random) -> list[float]:
        n = rng.randint(5, 10)
        return [max(0.015, 0.120 + rng.gauss(0.0, 0.020)) for _ in range(n - 1)]

    for name, seed, pred in (
        ("D4_unfiltered", 20270208, lambda _g: True),
        ("D4_uneven", 20270209, find_groups_full),
    ):
        items, acc, att = gen_fixed_trials(seed, draw_d4, pred)
        synth_t5076_results.append((name, score_t5076(items), acc, att, 0))

    # D5: Empirical-marginal i.i.d. pool from cand_dedup 4..10-click eligible rows
    elig_dedup = [r for r in cand_dedup_rows if 4 <= r["clicks"] <= 10 and r["min_gap"] >= 0.015]
    pool = [g for r in elig_dedup for g in r["gaps"]]
    pool_len = len(pool)

    d5_specs = (
        ("D5_unfiltered", 20270210, 4, lambda _g: True),
        ("D5_uneven", 20270211, 5, find_groups_full),
        ("D5_ratio_26_only", 20270212, 4, lambda g: max(g) < 2.6 * min(g)),
        ("D5_cv_065_only", 20270213, 4, lambda g: cv_pop(g) >= 0.065),
        ("D5_ratio_145_weber", 20270214, 5, lambda g: max(g) <= 1.45 * min(g)),
    )
    for name, seed, min_n, pred in d5_specs:
        rng = random.Random(seed)
        items = []
        attempted = 0
        skipped_cap = 0
        for r in elig_dedup:
            n = r["clicks"]
            if n < min_n:
                continue
            m = n - 1
            found = None
            for _ in range(50000):
                attempted += 1
                cand_g = [pool[rng.randrange(pool_len)] for _ in range(m)]
                if pred(cand_g):
                    found = cand_g
                    break
            if found is not None:
                items.append((r["date"], n, found))
            else:
                skipped_cap += 1
        synth_t5076_results.append((name, score_t5076(items), len(items), attempted, skipped_cap))

    # D6: W01 stationary renewal stream null
    w01_dates = synth_dates("2099-03-01", 30)
    rng6 = random.Random(20270215)
    stream_groups: list[tuple[str, int, list[float]]] = []
    for d in w01_dates:
        emitted = 0
        cur: list[float] = []
        while emitted < 5000:
            u = rng6.random()
            if u < 0.08:
                if cur:
                    stream_groups.append((d, len(cur) + 1, cur))
                    emitted += 1
                    cur = []
            elif u < 0.16:
                cur.append(rng6.uniform(0.100, 0.255))
            else:
                cur.append(max(0.015, min(0.255, 0.056 * math.exp(rng6.gauss(0.0, 0.15)))))

    d6_regimes = {
        "D6a_stream_uncapped": [x for x in stream_groups if x[1] <= 100],
        "D6b_stream_cap12": [x for x in stream_groups if 5 <= x[1] <= 12],
        "D6c_stream_uneven": [x for x in stream_groups if find_groups_full(x[2])],
        "D6d_stream_ratio26_cv065_cap12": [
            x
            for x in stream_groups
            if 5 <= x[1] <= 12 and max(x[2]) < 2.6 * min(x[2]) and cv_pop(x[2]) >= 0.065
        ],
    }
    d6_results = {}
    for name, subset in d6_regimes.items():
        d6_results[name] = {
            "n_groups": len(subset),
            "w01": score_w01(subset),
            "w01_rel2x": score_w01_rel2x(subset),
        }

    return synth_t5076_results, d6_results


def to_items(rows: list[dict]) -> list[tuple[str, int, list[float]]]:
    return [(r["date"], r["clicks"], r["gaps"]) for r in rows]


def leave_largest_date_out(rows: list[dict]) -> tuple[str, int, dict]:
    elig = [r for r in rows if 4 <= r["clicks"] <= 10 and r["min_gap"] >= 0.015]
    counts = collections.Counter(r["date"] for r in elig)
    biggest = min(counts, key=lambda d: (-counts[d], d))
    kept = [r for r in rows if r["date"] != biggest]
    return biggest, counts[biggest], score_t5076(to_items(kept))


def fmt_t5076_line(prefix: str, label: str, s: dict, extra: str = "") -> str:
    ci_lo = fmt_opt(s["r_ci"][0] if s["r_ci"] else None)
    ci_hi = fmt_opt(s["r_ci"][1] if s["r_ci"] else None)
    uci_lo = fmt_opt(s["r_uncond_ci"][0] if s["r_uncond_ci"] else None)
    uci_hi = fmt_opt(s["r_uncond_ci"][1] if s["r_uncond_ci"] else None)
    tail = f" {extra}" if extra else ""
    return (
        f"{prefix} subset={label} n_elig={s['n_elig']} dates_elig={s['dates_elig']} "
        f"dates_contrib={s['dates_contrib']} codas_cells={s['codas_in_cells']} "
        f"r={fmt_opt(s['r'])} ci95=[{ci_lo},{ci_hi}] beta={fmt_opt(s['beta'])} "
        f"p_perm={fmt_opt(s['p_perm'], '.4f')} r2_lodo={fmt_opt(s['r2_lodo'])} "
        f"r2_within={fmt_opt(s['r2_lodo_within'])} scored_lodo={s['scored_lodo']} "
        f"r_uncond={fmt_opt(s['r_uncond'])} uci95=[{uci_lo},{uci_hi}] "
        f"r2_uncond={fmt_opt(s['r2_lodo_uncond'])} r_x_lnm={fmt_opt(s['r_x_lnm'])}{tail}"
    )


def fmt_w01_line(prefix: str, label: str, s: dict, extra: str = "") -> str:
    hci_lo = fmt_opt(s["hit_ci"][0] if s["hit_ci"] else None, ".4f")
    hci_hi = fmt_opt(s["hit_ci"][1] if s["hit_ci"] else None, ".4f")
    dci_lo = fmt_opt(s["matched_diff_ci"][0] if s["matched_diff_ci"] else None, "+.4f")
    dci_hi = fmt_opt(s["matched_diff_ci"][1] if s["matched_diff_ci"] else None, "+.4f")
    tail = f" {extra}" if extra else ""
    return (
        f"{prefix} subset={label} total={s['total']} elig={s['eligible']} no_fc={s['no_forecast']} "
        f"issued={s['issued']} hits={s['hits']} hit_rate={fmt_opt(s['hit_rate'], '.4f')} "
        f"hit_ci95=[{hci_lo},{hci_hi}] iss_dates={s['issued_dates']} "
        f"rem={s['rem'][0]},{s['rem'][1]},{s['rem'][2]},{s['rem'][3]} unmiss_le11={s['unmiss_le11']} "
        f"ge12_iss={s['ge12_issued']} ge12_hits={s['ge12_hits']} trig12_iss={s['trig12_issued']} trig12_hits={s['trig12_hits']} "
        f"matched={s['matched']} m_dates={s['matched_dates']} m_hits={s['matched_hits']} "
        f"m_exp={s['matched_exp']:.2f} m_diff={fmt_opt(s['matched_diff'], '+.4f')} "
        f"m_diff_ci95=[{dci_lo},{dci_hi}] ge12_m={s['ge12_matched']} ge12_m_hits={s['ge12_matched_hits']} "
        f"ge12_m_exp={s['ge12_matched_exp']:.2f} ge12_m_diff={fmt_opt(s['ge12_diff'], '+.4f')}{tail}"
    )


def build_summary_text(data_dir: pathlib.Path, allow_fetch: bool) -> str:
    exp_path = ensure_pinned_csv(data_dir, "expert", allow_fetch)
    cand_path = ensure_pinned_csv(data_dir, "candidates", allow_fetch)
    kf_sha = hashlib.sha256(KNOWN_FAULTS_PATH.read_bytes()).hexdigest()

    exp_rows = load_table(exp_path, "expert")
    cand_rows = load_table(cand_path, "candidates")
    if len(exp_rows) != 85 or len(cand_rows) != 2906:
        raise ValueError(f"Unexpected row counts: expert={len(exp_rows)}, candidates={len(cand_rows)}")

    exp_ovl = analyze_overlaps(exp_rows)
    cand_ovl = analyze_overlaps(cand_rows)

    exp_dedup = [r for i, r in enumerate(exp_rows) if i in exp_ovl["kept_dedup_indices"]]
    cand_dedup = [r for i, r in enumerate(cand_rows) if i in cand_ovl["kept_dedup_indices"]]
    cand_drop_all_ovl = [r for i, r in enumerate(cand_rows) if i in cand_ovl["drop_all_ovl_indices"]]

    cand_dedup_no_cv5 = [r for r in cand_dedup if r["cv_pop"] >= 0.05]
    cand_dedup_no_top2phr = [r for r in cand_dedup if r["recording"] not in TOP2_PHR_RECORDINGS]
    cand_clean = [
        r
        for r in cand_dedup
        if r["cv_pop"] >= 0.05
        and r["recording"] not in TOP2_PHR_RECORDINGS
        and not r["faults"]["known_fault_any"]
    ]
    cand_drop_all_ovl_clean = [
        r
        for r in cand_drop_all_ovl
        if r["cv_pop"] >= 0.05
        and r["recording"] not in TOP2_PHR_RECORDINGS
        and not r["faults"]["known_fault_any"]
    ]
    cand_clean_keep_wil2020 = [
        r
        for r in cand_dedup
        if r["cv_pop"] >= 0.05
        and r["recording"] not in TOP2_PHR_RECORDINGS
        and not (
            r["faults"]["fault_islands_dropouts"]
            or r["faults"]["fault_islands_one_value"]
            or r["faults"]["fault_gulf_s9"]
        )
    ]

    lines: list[str] = [
        "# OpenWhale Coda Library v1 Audit (plan.md frozen before scoring)",
        "",
        "[MODULE_A_INTAKE_AND_CENSUS]",
        f"A_PIN table=expert bytes={PINNED_TABLES['expert'][0]} sha256={PINNED_TABLES['expert'][1]} rows={len(exp_rows)}",
        f"A_PIN table=candidates bytes={PINNED_TABLES['candidates'][0]} sha256={PINNED_TABLES['candidates'][1]} rows={len(cand_rows)}",
        f"A_KNOWN_FAULTS_FILE path=tools/known-faults.csv sha256={kf_sha}",
    ]

    for tname, rows, ovl in (("expert", exp_rows, exp_ovl), ("candidates", cand_rows, cand_ovl)):
        n = len(rows)
        n_rec = len({r["recording"] for r in rows})
        n_dates = len({r["date"] for r in rows})
        n_places = len({r["place"] for r in rows})
        n_recorders = len({r["recorder"] for r in rows})
        n_sources = len({r["source_code"] for r in rows})
        n_methods = len({r["method"] for r in rows})
        n_detvers = len({r["detector_version"] for r in rows})
        lt15 = sum(1 for r in rows if r["min_gap"] < 0.015)
        n_4_10 = sum(1 for r in rows if 4 <= r["clicks"] <= 10 and r["min_gap"] >= 0.015)
        n_ge9 = sum(1 for r in rows if r["clicks"] >= 9)
        n_ge12 = sum(1 for r in rows if r["clicks"] >= 12)
        lines.append(
            f"A_VOLUME table={tname} rows={n} recordings={n_rec} dates={n_dates} places={n_places} "
            f"recorders={n_recorders} sources={n_sources} methods={n_methods} detector_versions={n_detvers} "
            f"min_gap_lt15ms={lt15} t5076_elig={n_4_10} clicks_ge9={n_ge9} clicks_ge12={n_ge12}"
        )
        lines.append(
            f"A_OVERLAP table={tname} pairs={ovl['overlap_pairs']} shared_5ms_pairs={ovl['shared_click_5ms_pairs']} "
            f"nested_5ms_pairs={ovl['nested_5ms_pairs']} same_det_pairs={ovl['same_detector_pairs']} "
            f"cross_det_pairs={ovl['cross_detector_pairs']} components={ovl['overlap_components']} "
            f"rows_in_overlap={ovl['rows_in_overlap']} rows_in_overlap_share={ovl['rows_in_overlap']/n:.6f} "
            f"rows_removed_dedup={ovl['rows_removed_dedup']} max_comp_size={ovl['max_component_size']} "
            f"exact_timing_copies={ovl['exact_timing_copies']}"
        )
        cvp_lt5 = sum(1 for r in rows if r["cv_pop"] < 0.05)
        cvs_lt5 = sum(1 for r in rows if r["cv_sample"] is not None and r["cv_sample"] < 0.05)
        cvp_lt65 = sum(1 for r in rows if r["cv_pop"] < 0.065)
        nfb = sum(1 for r in rows if r["nearly_fixed_beat"])
        g20 = sum(1 for r in rows if r["grid_20ms_fit"])
        lines.append(
            f"A_REGULARITY table={tname} cv_pop_lt05={cvp_lt5} cv_pop_lt05_share={cvp_lt5/n:.6f} "
            f"cv_sample_lt05={cvs_lt5} cv_pop_lt065={cvp_lt65} nearly_fixed_beat={nfb} grid_20ms_fit={g20}"
        )
        c_min = sum(1 for r in rows if r["uneven"]["c_min45"])
        c_rat = sum(1 for r in rows if r["uneven"]["c_ratio26"])
        c_med = sum(1 for r in rows if r["uneven"]["c_med60_220"])
        c_cv = sum(1 for r in rows if r["uneven"]["c_cv065"])
        c_st2 = sum(1 for r in rows if r["uneven"]["c_step2_6ms"])
        c_unv = sum(1 for r in rows if r["uneven"]["uneven_timing"])
        c_fg = sum(1 for r in rows if r["uneven"]["find_groups_full"])
        lines.append(
            f"A_UNEVEN_SCREEN table={tname} c_min45={c_min} c_ratio26={c_rat} c_med60_220={c_med} "
            f"c_cv065={c_cv} c_step2_6ms={c_st2} uneven_timing={c_unv} find_groups_full={c_fg} "
            f"find_groups_full_share={c_fg/n:.6f}"
        )

    # Known faults summary
    lines.append(
        "A_FAULTS table=expert "
        f"s07_mismatch_clips={sum(1 for r in exp_rows if r['faults']['fault_s07_mismatch_clips'])} "
        f"s07_flat_tops={sum(1 for r in exp_rows if r['faults']['fault_s07_flat_tops'])} "
        f"any={sum(1 for r in exp_rows if r['faults']['known_fault_any'])}"
    )
    cand_fault_any = sum(1 for r in cand_rows if r["faults"]["known_fault_any"])
    lines.append(
        "A_FAULTS table=candidates "
        f"islands_dropouts={sum(1 for r in cand_rows if r['faults']['fault_islands_dropouts'])} "
        f"islands_one_value={sum(1 for r in cand_rows if r['faults']['fault_islands_one_value'])} "
        f"lander_dead_stretch={sum(1 for r in cand_rows if r['faults']['fault_lander_dead_stretch'])} "
        f"gulf_s9={sum(1 for r in cand_rows if r['faults']['fault_gulf_s9'])} "
        f"any={cand_fault_any}"
    )

    # Cross-check WIL2020-371 date-flagged files against experiments/whale-minutes/recordings/WIL2020-371.csv.gz
    with gzip.open(WIL2020_REC_PATH, "rt", encoding="utf-8") as wfh:
        wil_recs = list(csv.DictReader(wfh))
    wil_span = [w for w in wil_recs if "20210109" <= w["recording"][:8] <= "20210721"]
    wil_gt40 = sum(1 for w in wil_span if float(w["noise"]) > -40.0)
    wil_map = {w["recording"]: w for w in wil_recs}
    wil_flagged_files = sorted({r["recording"] for r in cand_rows if r["faults"]["fault_lander_dead_stretch"]})
    wil_matched_entries = []
    for rec in wil_flagged_files:
        parts = rec.split("_")
        key = f"20{parts[1]}T{parts[2]}Z"
        if key in wil_map:
            wil_matched_entries.append((key, float(wil_map[key]["noise"])))
    wil_confirmed_gt40 = sum(1 for _k, db in wil_matched_entries if db > -40.0)
    wil_matched_str = ",".join(f"{k}:{db:.1f}" for k, db in wil_matched_entries) if wil_matched_entries else "none"
    lines.append(
        f"A_WIL2020_CROSSCHECK span_recs={len(wil_span)} span_gt_neg40db={wil_gt40} "
        f"flagged_files={len(wil_flagged_files)} matched_in_table={len(wil_matched_entries)} "
        f"confirmed_gt_neg40db={wil_confirmed_gt40} matched_noise_db={wil_matched_str}"
    )

    # 10 kHz integer-sample grid check matching tools/coda-library/find_groups.py
    i_min450 = i_st2_60 = i_fg = 0
    int_diff_ids = []
    for r in cand_rows:
        samp = [round(t * 10000) for t in r["times"]]
        ig = [samp[j + 1] - samp[j] for j in range(len(samp) - 1)]
        mn_i, mx_i = min(ig), max(ig)
        med_i = median_val([float(x) for x in ig])
        mu_i = sum(ig) / len(ig)
        sd_i = math.sqrt(sum((x - mu_i) ** 2 for x in ig) / len(ig))
        st2_i = max(abs(ig[j + 2] - ig[j]) for j in range(len(ig) - 2)) if len(ig) >= 3 else 0
        if mn_i >= 450:
            i_min450 += 1
        if len(ig) >= 3 and st2_i >= 60:
            i_st2_60 += 1
        unv_i = (
            mn_i >= 450
            and mx_i < 2.6 * mn_i
            and 600 <= med_i <= 2200
            and sd_i >= 0.065 * mu_i
            and len(ig) >= 3
            and st2_i >= 60
        )
        fg_i = (5 <= r["clicks"] <= 12) and (mx_i <= 2550) and unv_i
        if fg_i:
            i_fg += 1
        if fg_i != r["uneven"]["find_groups_full"]:
            int_diff_ids.append(r["id"])
    lines.append(
        f"A_UNEVEN_INT10K table=candidates c_min450={i_min450} c_step2_60={i_st2_60} "
        f"find_groups_full={i_fg} diff_count={len(int_diff_ids)} diff_ids={','.join(int_diff_ids) or 'none'}"
    )

    # Multi-date recordings inside cand_clean
    clean_elig_rec_dates = collections.defaultdict(set)
    clean_elig_rows = [r for r in cand_clean if 4 <= r["clicks"] <= 10 and r["min_gap"] >= 0.015]
    for r in clean_elig_rows:
        clean_elig_rec_dates[r["recording"]].add(r["date"])
    multi_elig_recs = {rec for rec, ds in clean_elig_rec_dates.items() if len(ds) >= 2}
    multi_elig_n = sum(1 for r in clean_elig_rows if r["recording"] in multi_elig_recs)
    clean_all_rec_dates = collections.defaultdict(set)
    for r in cand_clean:
        clean_all_rec_dates[r["recording"]].add(r["date"])
    multi_all_recs = {rec for rec, ds in clean_all_rec_dates.items() if len(ds) >= 2}
    multi_all_n = sum(1 for r in cand_clean if r["recording"] in multi_all_recs)
    lines.append(
        f"A_MULTIDATE_RECORDINGS scope=cand_clean elig_multi_recs={len(multi_elig_recs)} "
        f"elig_multi_rows={multi_elig_n} elig_total={len(clean_elig_rows)} "
        f"all_multi_recs={len(multi_all_recs)} all_multi_rows={multi_all_n} all_total={len(cand_clean)}"
    )

    # Standalone trust and level totals (required by plan.md)
    for tr, cnt in sorted(collections.Counter(r["trust"] for r in cand_rows).items(), key=lambda x: (-x[1], x[0])):
        sub = [r for r in cand_rows if r["trust"] == tr]
        lines.append(
            f"A_TRUST trust={tr} rows={cnt} dates={len({r['date'] for r in sub})} "
            f"cv_pop_lt05={sum(1 for r in sub if r['cv_pop'] < 0.05)} "
            f"find_groups_full={sum(1 for r in sub if r['uneven']['find_groups_full'])}"
        )

    for lv, cnt in sorted(collections.Counter(r["level"] for r in cand_rows).items()):
        sub = [r for r in cand_rows if r["level"] == lv]
        lines.append(
            f"A_LEVEL level={lv} rows={cnt} likely={sum(1 for r in sub if r['trust'] == 'likely')} "
            f"dates={len({r['date'] for r in sub})} "
            f"cv_pop_lt05={sum(1 for r in sub if r['cv_pop'] < 0.05)} "
            f"find_groups_full={sum(1 for r in sub if r['uneven']['find_groups_full'])}"
        )

    # Trust x level, sources, methods, concentration
    for (tr, lv), cnt in sorted(collections.Counter((r["trust"], r["level"]) for r in cand_rows).items()):
        cv5 = sum(1 for r in cand_rows if r["trust"] == tr and r["level"] == lv and r["cv_pop"] < 0.05)
        fg = sum(1 for r in cand_rows if r["trust"] == tr and r["level"] == lv and r["uneven"]["find_groups_full"])
        lines.append(f"A_TRUST_LEVEL trust={tr} level={lv} rows={cnt} cv_pop_lt05={cv5} find_groups_full={fg}")

    for src, cnt in sorted(collections.Counter(r["source_code"] for r in cand_rows).items(), key=lambda x: (-x[1], x[0])):
        lk = sum(1 for r in cand_rows if r["source_code"] == src and r["trust"] == "likely")
        cv5 = sum(1 for r in cand_rows if r["source_code"] == src and r["cv_pop"] < 0.05)
        dts = len({r["date"] for r in cand_rows if r["source_code"] == src})
        lines.append(f"A_SOURCE source={src} rows={cnt} likely={lk} dates={dts} cv_pop_lt05={cv5}")

    for meth, cnt in sorted(collections.Counter(r["method"] for r in cand_rows).items(), key=lambda x: (-x[1], x[0])):
        sub = [r for r in cand_rows if r["method"] == meth]
        lines.append(
            f'A_METHOD rows={cnt} likely={sum(1 for r in sub if r["trust"] == "likely")} '
            f'dates={len({r["date"] for r in sub})} '
            f'cv_pop_lt05={sum(1 for r in sub if r["cv_pop"] < 0.05)} '
            f'find_groups_full={sum(1 for r in sub if r["uneven"]["find_groups_full"])} '
            f'method="{meth}"'
        )

    for rank, (pl, cnt) in enumerate(
        sorted(collections.Counter(r["place"] for r in cand_rows).items(), key=lambda x: (-x[1], x[0]))[:10], 1
    ):
        sub = [r for r in cand_rows if r["place"] == pl]
        lines.append(
            f'A_TOP_PLACE rank={rank} place="{pl}" rows={cnt} '
            f'likely={sum(1 for r in sub if r["trust"] == "likely")} '
            f'dates={len({r["date"] for r in sub})} '
            f'cv_pop_lt05={sum(1 for r in sub if r["cv_pop"] < 0.05)}'
        )

    # Trust=likely concentration by place and top-2 PHR files
    likely_rows = [r for r in cand_rows if r["trust"] == "likely"]
    for pl, cnt in sorted(collections.Counter(r["place"] for r in likely_rows).items(), key=lambda x: (-x[1], x[0])):
        lines.append(f'A_LIKELY_PLACE place="{pl}" rows={cnt} share_of_likely={cnt/len(likely_rows):.6f}')

    top2_all = sum(1 for r in cand_rows if r["recording"] in TOP2_PHR_RECORDINGS)
    top2_likely = sum(1 for r in likely_rows if r["recording"] in TOP2_PHR_RECORDINGS)
    phr_all = sum(1 for r in cand_rows if r["place"] == "Pearl and Hermes Reef")
    phr_likely = sum(1 for r in likely_rows if r["place"] == "Pearl and Hermes Reef")
    top_date_counts = collections.Counter(r["date"] for r in cand_rows)
    top_date, top_date_n = min(top_date_counts.items(), key=lambda x: (-x[1], x[0]))
    lines.append(
        f"A_CONCENTRATION top2_phr_all={top2_all} top2_phr_all_share={top2_all/len(cand_rows):.6f} "
        f"top2_phr_likely={top2_likely} top2_phr_likely_share={top2_likely/len(likely_rows):.6f} "
        f"phr_all={phr_all} phr_likely={phr_likely} top_date={top_date} top_date_rows={top_date_n} "
        f"top_date_share={top_date_n/len(cand_rows):.6f}"
    )

    for rank, (rec, cnt) in enumerate(
        sorted(collections.Counter(r["recording"] for r in cand_rows).items(), key=lambda x: (-x[1], x[0]))[:10], 1
    ):
        lk = sum(1 for r in cand_rows if r["recording"] == rec and r["trust"] == "likely")
        cv5 = sum(1 for r in cand_rows if r["recording"] == rec and r["cv_pop"] < 0.05)
        lines.append(f'A_TOP_RECORDING rank={rank} recording="{rec}" rows={cnt} likely={lk} cv_pop_lt05={cv5}')

    for rank, (dt, cnt) in enumerate(
        sorted(top_date_counts.items(), key=lambda x: (-x[1], x[0]))[:10], 1
    ):
        sub = [r for r in cand_rows if r["date"] == dt]
        lines.append(
            f"A_TOP_DATE rank={rank} date={dt} rows={cnt} "
            f"likely={sum(1 for r in sub if r['trust'] == 'likely')} "
            f"recordings={len({r['recording'] for r in sub})} "
            f"cv_pop_lt05={sum(1 for r in sub if r['cv_pop'] < 0.05)}"
        )

    for rank, (dv, cnt) in enumerate(
        sorted(collections.Counter(r["detector_version"] for r in cand_rows).items(), key=lambda x: (-x[1], x[0]))[:10], 1
    ):
        lk = sum(1 for r in cand_rows if r["detector_version"] == dv and r["trust"] == "likely")
        cv5 = sum(1 for r in cand_rows if r["detector_version"] == dv and r["cv_pop"] < 0.05)
        fg = sum(1 for r in cand_rows if r["detector_version"] == dv and r["uneven"]["find_groups_full"])
        lines.append(
            f'A_TOP_DETECTOR rank={rank} rows={cnt} likely={lk} cv_pop_lt05={cv5} find_groups_full={fg} detector_version="{dv}"'
        )

    # Module B: T-5076
    lines.append("")
    lines.append("[MODULE_B_T5076_TRANSFER]")

    t5076_subsets: list[tuple[str, list[dict]]] = [
        ("expert_raw", exp_rows),
        ("expert_dedup", exp_dedup),
        ("cand_raw", cand_rows),
        ("cand_dedup", cand_dedup),
        ("cand_dedup_no_cv5", cand_dedup_no_cv5),
        ("cand_dedup_no_top2phr", cand_dedup_no_top2phr),
        ("cand_clean", cand_clean),
        ("cand_clean_keep_wil2020", cand_clean_keep_wil2020),
        ("cand_drop_all_ovl_clean", cand_drop_all_ovl_clean),
        ("trust_likely_raw", [r for r in cand_rows if r["trust"] == "likely"]),
        ("trust_likely_dedup", [r for r in cand_dedup if r["trust"] == "likely"]),
        ("trust_likely_clean", [r for r in cand_clean if r["trust"] == "likely"]),
        ("trust_weak_raw", [r for r in cand_rows if r["trust"] == "weak"]),
        ("trust_weak_dedup", [r for r in cand_dedup if r["trust"] == "weak"]),
        ("trust_weak_clean", [r for r in cand_clean if r["trust"] == "weak"]),
        ("level_B_dedup", [r for r in cand_dedup if r["level"] == "B"]),
        ("level_C_dedup", [r for r in cand_dedup if r["level"] == "C"]),
        ("level_D_dedup", [r for r in cand_dedup if r["level"] == "D"]),
        ("src_PIFSC_dedup", [r for r in cand_dedup if r["source_code"] == "PIFSC"]),
        ("src_PIFSC_clean", [r for r in cand_clean if r["source_code"] == "PIFSC"]),
        ("src_BOEM_clean", [r for r in cand_clean if r["source_code"] == "BOEM"]),
        ("src_ADEON_clean", [r for r in cand_clean if r["source_code"] == "ADEON"]),
        ("src_SANCTSOUND_clean", [r for r in cand_clean if r["source_code"] == "SANCTSOUND"]),
        ("src_SWFSC_clean", [r for r in cand_clean if r["source_code"] == "SWFSC"]),
        ("src_AEON_clean", [r for r in cand_clean if r["source_code"] == "AEON"]),
        ("cand_clean_uneven_pass", [r for r in cand_clean if r["uneven"]["find_groups_full"]]),
        ("cand_clean_uneven_fail", [r for r in cand_clean if not r["uneven"]["find_groups_full"]]),
    ]
    b_map: dict[str, dict] = {}
    for label, subset_rows in t5076_subsets:
        res = score_t5076(to_items(subset_rows))
        b_map[label] = res
        lines.append(fmt_t5076_line("B_T5076", label, res))

    # Leave-largest-date-out sensitivity
    lodo_drop_map: dict[str, dict] = {}
    for label, subset_rows in (("cand_raw", cand_rows), ("cand_dedup", cand_dedup), ("cand_clean", cand_clean)):
        dropped_date, dropped_n, res = leave_largest_date_out(subset_rows)
        lodo_drop_map[label] = res
        lines.append(
            fmt_t5076_line("B_T5076_NO_TOP_DATE", label, res, extra=f"dropped_date={dropped_date} dropped_elig={dropped_n}")
        )

    # Exact detector_version stratification (>= 20 codas in k>=2 cells)
    for scope_name, scope_rows in (("dedup", cand_dedup), ("clean", cand_clean)):
        by_dv = collections.defaultdict(list)
        for r in scope_rows:
            by_dv[r["detector_version"]].append(r)
        scored_dvs = []
        for dv, rlist in by_dv.items():
            res = score_t5076(to_items(rlist))
            if res["codas_in_cells"] >= 20:
                scored_dvs.append((dv, res))
        scored_dvs.sort(key=lambda x: (-x[1]["codas_in_cells"], x[0]))
        for dv, res in scored_dvs:
            lines.append(fmt_t5076_line("B_T5076_DETECTOR", scope_name, res, extra=f'detector_version="{dv}"'))

    # Targeted diagnostic: pacific-history inside TOP2_PHR_RECORDINGS (dedup)
    ph_top2_rows = [
        r
        for r in cand_dedup
        if r["detector_version"] == "lone groups on 10 kHz sound (pacific-history)"
        and r["recording"] in TOP2_PHR_RECORDINGS
    ]
    lines.append(fmt_t5076_line("B_T5076_DIAG", "pacific_history_top2phr_dedup", score_t5076(to_items(ph_top2_rows))))

    # Module C: W01
    lines.append("")
    lines.append("[MODULE_C_W01_TRANSFER]")

    w01_subsets: list[tuple[str, list[dict]]] = [
        ("expert_raw", exp_rows),
        ("cand_raw", cand_rows),
        ("cand_dedup", cand_dedup),
        ("cand_dedup_no_cv5", cand_dedup_no_cv5),
        ("cand_dedup_no_top2phr", cand_dedup_no_top2phr),
        ("cand_clean", cand_clean),
        ("cand_clean_keep_wil2020", cand_clean_keep_wil2020),
        ("trust_likely_dedup", [r for r in cand_dedup if r["trust"] == "likely"]),
        ("trust_weak_dedup", [r for r in cand_dedup if r["trust"] == "weak"]),
    ]
    c_map: dict[str, dict] = {}
    for label, subset_rows in w01_subsets:
        res = score_w01(to_items(subset_rows))
        c_map[label] = res
        lines.append(
            f"C_W01_ATTRITION subset={label} total={res['total']} fail_lt9={res['fail_lt9']} "
            f"fail_min15={res['fail_min15']} fail_first2_230={res['fail_first2_230']} "
            f"fail_pace_lt30={res['fail_pace_lt30']} fail_pace_gt60={res['fail_pace_gt60']} elig={res['eligible']}"
        )
        lines.append(fmt_w01_line("C_W01", label, res))

    # W01 by exact detector_version (>= 10 W01-eligible rows in cand_dedup)
    by_dv_dedup = collections.defaultdict(list)
    for r in cand_dedup:
        by_dv_dedup[r["detector_version"]].append(r)
    w01_dvs = []
    for dv, rlist in by_dv_dedup.items():
        res = score_w01(to_items(rlist))
        if res["eligible"] >= 10:
            w01_dvs.append((dv, res))
    w01_dvs.sort(key=lambda x: (-x[1]["eligible"], x[0]))
    for dv, res in w01_dvs:
        lines.append(fmt_w01_line("C_W01_DETECTOR", "dedup", res, extra=f'detector_version="{dv}"'))

    # Secondary W01_rel2x diagnostic
    for label, subset_rows in (
        ("cand_raw", cand_rows),
        ("cand_dedup", cand_dedup),
        ("cand_clean", cand_clean),
        ("cand_clean_keep_wil2020", cand_clean_keep_wil2020),
        ("trust_likely_dedup", [r for r in cand_dedup if r["trust"] == "likely"]),
        ("trust_weak_dedup", [r for r in cand_dedup if r["trust"] == "weak"]),
    ):
        r2x = score_w01_rel2x(to_items(subset_rows))
        dlo = fmt_opt(r2x["matched_diff_ci"][0] if r2x["matched_diff_ci"] else None, "+.4f")
        dhi = fmt_opt(r2x["matched_diff_ci"][1] if r2x["matched_diff_ci"] else None, "+.4f")
        lines.append(
            f"C_W01_REL2X_DIAG subset={label} elig={r2x['eligible']} issued={r2x['issued']} "
            f"iss_dates={r2x['issued_dates']} hits={r2x['hits']} hit_rate={fmt_opt(r2x['hit_rate'], '.4f')} "
            f"unmiss_le11={r2x['unmiss_le11']} matched={r2x['matched']} m_dates={r2x['matched_dates']} "
            f"m_hits={r2x['matched_hits']} m_exp={r2x['matched_exp']:.2f} "
            f"m_diff={fmt_opt(r2x['matched_diff'], '+.4f')} m_diff_ci95=[{dlo},{dhi}] "
            f"ge12_m={r2x['ge12_matched']} ge12_m_hits={r2x['ge12_matched_hits']} ge12_m_exp={r2x['ge12_matched_exp']:.2f}"
        )

    # Module D: Synthetic Filter Null Suite
    lines.append("")
    lines.append("[MODULE_D_SYNTHETIC_FILTER_NULL]")
    synth_t5076, d6_results = run_synthetic_suite(cand_dedup)
    d_t5076_map: dict[str, dict] = {}
    for sname, sres, acc, att, sk in synth_t5076:
        d_t5076_map[sname] = sres
        acc_rate = acc / att if att else 0.0
        lines.append(
            fmt_t5076_line(
                "D_SYNTH_T5076",
                sname,
                sres,
                extra=f"accepted={acc} attempted={att} accept_rate={acc_rate:.6f} skipped_cap={sk}",
            )
        )

    for sname in ("D6a_stream_uncapped", "D6b_stream_cap12", "D6c_stream_uneven", "D6d_stream_ratio26_cv065_cap12"):
        rec = d6_results[sname]
        lines.append(fmt_w01_line("D_SYNTH_W01", sname, rec["w01"], extra=f"groups={rec['n_groups']}"))
        r2x = rec["w01_rel2x"]
        dlo = fmt_opt(r2x["matched_diff_ci"][0] if r2x["matched_diff_ci"] else None, "+.4f")
        dhi = fmt_opt(r2x["matched_diff_ci"][1] if r2x["matched_diff_ci"] else None, "+.4f")
        lines.append(
            f"D_SYNTH_W01_REL2X subset={sname} groups={rec['n_groups']} elig={r2x['eligible']} "
            f"issued={r2x['issued']} hits={r2x['hits']} hit_rate={fmt_opt(r2x['hit_rate'], '.4f')} "
            f"unmiss_le11={r2x['unmiss_le11']} matched={r2x['matched']} m_dates={r2x['matched_dates']} "
            f"m_hits={r2x['matched_hits']} m_exp={r2x['matched_exp']:.2f} "
            f"m_diff={fmt_opt(r2x['matched_diff'], '+.4f')} m_diff_ci95=[{dlo},{dhi}] "
            f"ge12_m={r2x['ge12_matched']} ge12_m_hits={r2x['ge12_matched_hits']} ge12_m_exp={r2x['ge12_matched_exp']:.2f}"
        )

    # Verdict computation strictly following plan.md Section 5
    lines.append("")
    lines.append("[VERDICT]")

    ovl_share = cand_ovl["rows_in_overlap"] / len(cand_rows)
    cv5_share = sum(1 for r in cand_rows if r["cv_pop"] < 0.05) / len(cand_rows)
    top2_all_share = top2_all / len(cand_rows)
    top2_likely_share = top2_likely / len(likely_rows)
    hygiene_verdict = (
        "MATERIAL_CONCENTRATION_AND_ARTIFACTS"
        if (
            ovl_share >= 0.01
            or cv5_share >= 0.05
            or top2_all_share >= 0.20
            or top2_likely_share >= 0.40
            or cand_fault_any > 0
        )
        else "CLEAN_STRUCTURE"
    )

    null_names = ("D1_uneven", "D2_uneven", "D3_uneven", "D4_uneven", "D5_uneven")
    null_vals = [d_t5076_map[nm]["r"] for nm in null_names if d_t5076_map[nm]["r"] is not None]
    r_null_max = max([0.0] + null_vals)
    clean_b = b_map["cand_clean"]
    r_clean = clean_b["r"]
    r2_clean = clean_b["r2_lodo"]
    ci_lo_clean = clean_b["r_ci"][0] if clean_b["r_ci"] else None
    p_clean = clean_b["p_perm"]
    mech_share_clean = (r_null_max / r_clean) if (r_clean is not None and r_clean > 0.0) else None
    r_clean_unv = b_map["cand_clean_uneven_pass"]["r"]
    mech_share_unv = (r_null_max / r_clean_unv) if (r_clean_unv is not None and r_clean_unv > 0.0) else None

    lodo_clean = lodo_drop_map["cand_clean"]
    no_top_pass = (
        lodo_clean["r"] is not None
        and lodo_clean["r"] >= BAR_R
        and lodo_clean["r2_lodo"] is not None
        and lodo_clean["r2_lodo"] >= BAR_R2
    )
    tl = b_map["trust_likely_clean"]
    tw = b_map["trust_weak_clean"]
    tl_bar = tl["r"] is not None and tl["r"] >= BAR_R and tl["r_ci"] is not None and tl["r_ci"][0] > 0.0
    tw_bar = tw["r"] is not None and tw["r"] >= BAR_R and tw["r_ci"] is not None and tw["r_ci"][0] > 0.0
    tl_pos_req = (tl["dates_contrib"] < MIN_T5076_DATES) or (tl["r_ci"] is not None and tl["r_ci"][0] > 0.0)
    tw_pos_req = (tw["dates_contrib"] < MIN_T5076_DATES) or (tw["r_ci"] is not None and tw["r_ci"][0] > 0.0)
    trust_ok = (tl_bar or tw_bar) and tl_pos_req and tw_pos_req

    if clean_b["dates_contrib"] < MIN_T5076_DATES or clean_b["codas_in_cells"] < MIN_T5076_CODAS:
        t5076_verdict = "UNDERPOWERED"
    elif (
        r_clean is None
        or r2_clean is None
        or ci_lo_clean is None
        or p_clean is None
        or r_clean < BAR_R
        or r2_clean < BAR_R2
        or ci_lo_clean <= 0.0
        or p_clean >= 0.05
    ):
        t5076_verdict = "NOT_TRANSFERRED"
    elif (r_null_max >= 0.50 * r_clean) or (not no_top_pass) or (not trust_ok):
        t5076_verdict = "FILTER_CONFOUNDED"
    else:
        t5076_verdict = "TRANSFERRED_EXCEEDS_FILTER_NULL"

    w01_null_candidates = []
    for nm in ("D6b_stream_cap12", "D6c_stream_uneven", "D6d_stream_ratio26_cv065_cap12"):
        w = d6_results[nm]["w01"]
        if w["matched"] >= MIN_W01_MATCHED and w["matched_diff"] is not None:
            w01_null_candidates.append(w["matched_diff"])
    diff_null_max = max([0.0] + w01_null_candidates)

    clean_c = c_map["cand_clean"]
    if clean_c["matched"] < MIN_W01_MATCHED or clean_c["matched_dates"] < MIN_W01_DATES:
        w01_verdict = "UNDERPOWERED"
    elif (
        clean_c["matched_diff"] is None
        or clean_c["matched_diff_ci"] is None
        or clean_c["matched_diff"] <= 0.0
        or clean_c["matched_diff_ci"][0] <= 0.0
    ):
        w01_verdict = "NOT_TRANSFERRED"
    elif (
        diff_null_max >= 0.50 * clean_c["matched_diff"]
        or clean_c["ge12_matched"] < 10
        or clean_c["ge12_diff"] is None
        or clean_c["ge12_diff"] <= 0.0
    ):
        w01_verdict = "FILTER_OR_CEILING_CONFOUNDED"
    else:
        w01_verdict = "TRANSFERRED_EXCEEDS_FILTER_NULL"

    if t5076_verdict == "TRANSFERRED_EXCEEDS_FILTER_NULL" and w01_verdict == "TRANSFERRED_EXCEEDS_FILTER_NULL":
        overall_verdict = "BOTH_EXCEED_FILTER_NULL"
    elif t5076_verdict == "TRANSFERRED_EXCEEDS_FILTER_NULL":
        overall_verdict = f"T5076_EXCEEDS_FILTER_NULL_W01_{w01_verdict}"
    elif w01_verdict == "TRANSFERRED_EXCEEDS_FILTER_NULL":
        overall_verdict = f"W01_EXCEEDS_FILTER_NULL_T5076_{t5076_verdict}"
    elif t5076_verdict == "FILTER_CONFOUNDED" or w01_verdict == "FILTER_OR_CEILING_CONFOUNDED":
        overall_verdict = "FILTER_CONFOUNDED"
    else:
        overall_verdict = "NEITHER_TRANSFERRED"

    lines.append(
        f"V_T5076_SUMMARY r_clean={fmt_opt(r_clean)} r2_clean={fmt_opt(r2_clean)} r_null_max={r_null_max:+.6f} "
        f"mech_share_clean={fmt_opt(mech_share_clean, '.4f')} mech_share_uneven={fmt_opt(mech_share_unv, '.4f')} "
        f"no_top_date_pass={int(no_top_pass)} trust_ok={int(trust_ok)}"
    )
    lines.append(
        f"V_W01_SUMMARY matched_clean={clean_c['matched']} m_dates_clean={clean_c['matched_dates']} "
        f"m_diff_clean={fmt_opt(clean_c['matched_diff'], '+.4f')} diff_null_max={diff_null_max:+.4f} "
        f"ge12_matched_clean={clean_c['ge12_matched']} ge12_diff_clean={fmt_opt(clean_c['ge12_diff'], '+.4f')}"
    )
    lines.append(f"HYGIENE_VERDICT={hygiene_verdict}")
    lines.append(f"T5076_VERDICT={t5076_verdict}")
    lines.append(f"W01_VERDICT={w01_verdict}")
    lines.append(f"OVERALL_VERDICT={overall_verdict}")

    text = "\n".join(lines) + "\n"
    if "\u00b7" in text:
        raise ValueError("Forbidden middle-dot character appeared in summary output")
    return text


def main() -> int:
    parser = argparse.ArgumentParser(description="OpenWhale v1 structural audit, T-5076/W01 transfer, and synthetic null.")
    parser.add_argument("--data-dir", type=pathlib.Path, default=None, help="Directory holding pinned expert.csv and candidates.csv")
    parser.add_argument("--fetch", action="store_true", help="Download missing pinned OpenWhale v1 CSVs to data-dir")
    parser.add_argument("--no-write", action="store_true", help="Compare generated summary with existing summary.txt without writing")
    args = parser.parse_args()

    data_dir = args.data_dir.expanduser() if args.data_dir is not None else default_data_dir()
    text = build_summary_text(data_dir, args.fetch)
    if args.no_write:
        if not SUMMARY_PATH.exists():
            print("ERROR: summary.txt does not exist", file=sys.stderr)
            return 1
        existing = SUMMARY_PATH.read_text(encoding="utf-8")
        if existing != text:
            print("ERROR: --no-write output differs from summary.txt", file=sys.stderr)
            for idx, (a_l, b_l) in enumerate(zip(existing.splitlines(), text.splitlines()), 1):
                if a_l != b_l:
                    print(f"First diff at line {idx}:\n  file: {a_l}\n  calc: {b_l}", file=sys.stderr)
                    break
            return 1
        print("NO_WRITE_CHECK PASS: 0 differences from summary.txt")
        return 0

    SUMMARY_PATH.write_text(text, encoding="utf-8")
    print(f"Wrote {SUMMARY_PATH.relative_to(ROOT)} ({len(text.splitlines())} lines)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
