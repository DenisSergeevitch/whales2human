#!/usr/bin/env python3
"""Score cross-whale click-level following on SADEON/S-AEON whale-minutes tables.

Standard library only. Implements the frozen rules in plan.md verbatim.
"""
from __future__ import annotations

import csv
import gzip
import hashlib
import json
import math
import random
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TABLES = ROOT / "experiments" / "whale-minutes"
OUT_DIR = Path(__file__).resolve().parent

SEED = 20261229
FIT_MIN = 70.0
UNEVEN_MIN = 0.5
UNEVEN_MAX = 10.0
CLICKS_MIN = 5
SEP_MIN = 15.0
N_PERM = 500
N_BOOT = 2000
N_SIM = 100
N_SIM_BOOT = 200
MIN_GAIN_PCT = 0.50
FLOOR_EVENTS = 100
FLOOR_DATES = 15
FLOOR_RECORDERS = 4
BLAKE_RECORDERS = {"BLE2017-501", "BLE2018-384", "BLE2018-508", "BLE2019-705"}


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        while chunk := f.read(1 << 20):
            h.update(chunk)
    return h.hexdigest()


def fnum(x):
    if x is None:
        return None
    s = str(x).strip()
    if s == "":
        return None
    try:
        v = float(s)
    except ValueError:
        return None
    return v if math.isfinite(v) else None


def inum(x):
    v = fnum(x)
    return int(round(v)) if v is not None else None


def angle_3d(b_a: float, h_a: float, b_b: float, h_b: float) -> float:
    side = (b_b - b_a + 180.0) % 360.0 - 180.0
    p = math.radians(h_a)
    q = math.radians(h_b)
    s = math.radians(side)
    c = math.sin(p) * math.sin(q) + math.cos(p) * math.cos(q) * math.cos(s)
    return math.degrees(math.acos(max(-1.0, min(1.0, c))))


def dist_3d(b_a: float, d_a: float, r_a: float, b_b: float, d_b: float, r_b: float) -> float:
    side = math.radians((b_b - b_a + 180.0) % 360.0 - 180.0)
    deeper = d_b - d_a
    horiz_sq = max(0.0, r_a * r_a + r_b * r_b - 2.0 * r_a * r_b * math.cos(side))
    return math.sqrt(horiz_sq + deeper * deeper)


def read_gz_rows(path: Path):
    with gzip.open(path, "rt", newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def solve_linear(a_mat, b_vec):
    """Gaussian elimination with partial pivoting for small k x k systems."""
    k = len(b_vec)
    m = [list(a_mat[i]) + [b_vec[i]] for i in range(k)]
    for col in range(k):
        piv = max(range(col, k), key=lambda r: abs(m[r][col]))
        if abs(m[piv][col]) < 1e-12:
            return None
        if piv != col:
            m[col], m[piv] = m[piv], m[col]
        div = m[col][col]
        for j in range(col, k + 1):
            m[col][j] /= div
        for r in range(k):
            if r != col:
                fac = m[r][col]
                if fac != 0.0:
                    for j in range(col, k + 1):
                        m[r][j] -= fac * m[col][j]
    return [m[i][k] for i in range(k)]


def ols_full(xs, ys):
    k = len(xs[0])
    s = [[0.0] * k for _ in range(k)]
    v = [0.0] * k
    for row, y in zip(xs, ys):
        for i in range(k):
            ri = row[i]
            v[i] += ri * y
            si = s[i]
            for j in range(i, k):
                si[j] += ri * row[j]
    for i in range(k):
        for j in range(i):
            s[i][j] = s[j][i]
    return solve_linear(s, v)


def lodo_mse_by_group(groups, xs, ys):
    """Exact leave-one-group-out OLS MSE per group via sufficient statistics."""
    k = len(xs[0])
    by_g = defaultdict(list)
    for idx, g in enumerate(groups):
        by_g[g].append(idx)

    s_all = [[0.0] * k for _ in range(k)]
    v_all = [0.0] * k
    s_g = {}
    v_g = {}

    for g, idxs in by_g.items():
        sg = [[0.0] * k for _ in range(k)]
        vg = [0.0] * k
        for idx in idxs:
            row = xs[idx]
            y = ys[idx]
            for i in range(k):
                ri = row[i]
                vg[i] += ri * y
                sgi = sg[i]
                for j in range(i, k):
                    sgi[j] += ri * row[j]
        for i in range(k):
            for j in range(i):
                sg[i][j] = sg[j][i]
        s_g[g] = sg
        v_g[g] = vg
        for i in range(k):
            v_all[i] += vg[i]
            for j in range(k):
                s_all[i][j] += sg[i][j]

    mse_g = {}
    se_total = 0.0
    n_total = 0
    singular = 0
    for g in sorted(by_g.keys()):
        idxs = by_g[g]
        sg = s_g[g]
        vg = v_g[g]
        s_tr = [[s_all[i][j] - sg[i][j] for j in range(k)] for i in range(k)]
        v_tr = [v_all[i] - vg[i] for i in range(k)]
        beta = solve_linear(s_tr, v_tr)
        if beta is None:
            singular += 1
            continue
        se = 0.0
        for idx in idxs:
            row = xs[idx]
            pred = sum(beta[j] * row[j] for j in range(k))
            err = ys[idx] - pred
            se += err * err
        mse_g[g] = se / len(idxs)
        se_total += se
        n_total += len(idxs)
    pooled = se_total / n_total if n_total else None
    return mse_g, pooled, singular


def summarize_lodo(groups, x0, x1, ys):
    m0, p0, sing0 = lodo_mse_by_group(groups, x0, ys)
    m1, p1, sing1 = lodo_mse_by_group(groups, x1, ys)
    common = sorted(set(m0.keys()) & set(m1.keys()))
    gains = [m0[g] - m1[g] for g in common]
    m0_vals = [m0[g] for g in common]
    m1_vals = [m1[g] for g in common]
    d = len(common)
    mean_m0 = sum(m0_vals) / d if d else None
    mean_m1 = sum(m1_vals) / d if d else None
    mean_gain = sum(gains) / d if d else None
    rel_pct = (100.0 * mean_gain / mean_m0) if (mean_gain is not None and mean_m0) else None
    pooled_gain = (p0 - p1) if (p0 is not None and p1 is not None) else None
    pooled_rel = (100.0 * pooled_gain / p0) if (pooled_gain is not None and p0) else None
    pos_groups = sum(1 for g in gains if g > 0.0)
    beta1 = ols_full(x1, ys) if ys else None
    return {
        "n_events": len(ys),
        "n_groups": d,
        "singular_folds": sing0 + sing1,
        "eq_mse0": mean_m0,
        "eq_mse1": mean_m1,
        "eq_gain": mean_gain,
        "eq_gain_pct": rel_pct,
        "pooled_mse0": p0,
        "pooled_mse1": p1,
        "pooled_gain": pooled_gain,
        "pooled_gain_pct": pooled_rel,
        "pos_groups": pos_groups,
        "beta_full": beta1,
        "group_gains": dict(zip(common, gains)),
        "group_m0": dict(zip(common, m0_vals)),
    }


def bootstrap_ci(group_m0, group_gains, n_boot, rng):
    keys = sorted(group_gains.keys())
    d = len(keys)
    g_arr = [group_gains[k] for k in keys]
    m0_arr = [group_m0[k] for k in keys]
    boot_g = []
    boot_pct = []
    for _ in range(n_boot):
        sg = 0.0
        sm0 = 0.0
        for _ in range(d):
            j = rng.randrange(d)
            sg += g_arr[j]
            sm0 += m0_arr[j]
        mg = sg / d
        boot_g.append(mg)
        boot_pct.append(100.0 * mg / (sm0 / d))
    boot_g.sort()
    boot_pct.sort()

    def pct(arr, q):
        r = (len(arr) - 1) * q
        lo = int(math.floor(r))
        hi = int(math.ceil(r))
        return arr[lo] if lo == hi else arr[lo] * (1.0 - (r - lo)) + arr[hi] * (r - lo)

    return {
        "gain_ci_lo": pct(boot_g, 0.025),
        "gain_ci_hi": pct(boot_g, 0.975),
        "pct_ci_lo": pct(boot_pct, 0.025),
        "pct_ci_hi": pct(boot_pct, 0.975),
    }


def load_data():
    hashes = {}
    days_path = TABLES / "days.csv"
    recorders_path = TABLES / "recorders.csv"
    hashes["experiments/whale-minutes/days.csv"] = sha256_file(days_path)
    hashes["experiments/whale-minutes/recorders.csv"] = sha256_file(recorders_path)

    days = {}
    with days_path.open(newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            days[(row["recorder"], row["day"])] = row.get("kind", "").strip()

    places = {}
    with recorders_path.open(newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            places[row["recorder"]] = row.get("place", "").strip()

    recordings = {}
    whales = {}
    minutes = {}
    for rec_path in sorted((TABLES / "recordings").glob("*.csv.gz")):
        recorder = rec_path.name[:-7]
        w_path = TABLES / "whales" / rec_path.name
        m_path = TABLES / "minutes" / rec_path.name
        hashes[f"experiments/whale-minutes/recordings/{rec_path.name}"] = sha256_file(rec_path)
        hashes[f"experiments/whale-minutes/whales/{rec_path.name}"] = sha256_file(w_path)
        hashes[f"experiments/whale-minutes/minutes/{rec_path.name}"] = sha256_file(m_path)

        for row in read_gz_rows(rec_path):
            recordings[(recorder, row["recording"])] = row
        for row in read_gz_rows(w_path):
            whales[(recorder, row["recording"], row["whale"])] = row
        by_w = defaultdict(dict)
        for row in read_gz_rows(m_path):
            m_idx = inum(row.get("minute"))
            if m_idx is not None:
                by_w[(recorder, row["recording"], row["whale"])][m_idx] = row
        minutes.update(by_w)
    return days, places, recordings, whales, minutes, hashes


def is_vac_tick(recorder: str, w_row: dict) -> bool:
    if recorder not in ("VAC2018-510", "VAC2019-510"):
        return False
    iv = fnum(w_row.get("interval"))
    lo = fnum(w_row.get("low"))
    return iv is not None and lo is not None and iv >= 1.4 and lo >= 0.9


def uneven_ok(w_row: dict) -> bool:
    u = fnum(w_row.get("uneven"))
    return u is None or (UNEVEN_MIN <= u < UNEVEN_MAX)


def valid_min_row(row):
    if row is None:
        return None
    c = inum(row.get("clicks"))
    ld = fnum(row.get("loud"))
    br = fnum(row.get("bearing"))
    ht = fnum(row.get("height"))
    if c is None or c < CLICKS_MIN or ld is None or br is None or ht is None:
        return None
    return {
        "clicks": c,
        "loud": ld,
        "bearing": br,
        "height": ht,
        "depth": fnum(row.get("depth")),
        "range": fnum(row.get("range")),
        "interval": fnum(row.get("interval")),
    }


def extract_events(days, places, recordings, whales, minutes):
    counts = {
        "recordings_total": len(recordings),
        "recordings_kept": 0,
        "tracks_in_kept_recs": 0,
        "tracks_after_screens": 0,
        "ordered_pairs_checked": 0,
        "pair_minutes_active_both": 0,
        "pair_minutes_after_sep15": 0,
        "pair_minutes_scored": 0,
    }

    kept_recs = {}
    for (recorder, recording), r_row in recordings.items():
        fit = fnum(r_row.get("fit"))
        day = recording[:8]
        if fit is None or fit < FIT_MIN:
            continue
        if days.get((recorder, day), "") == "other":
            continue
        kept_recs[(recorder, recording)] = r_row
    counts["recordings_kept"] = len(kept_recs)

    tracks_by_rec = defaultdict(list)
    for (recorder, recording, whale), w_row in whales.items():
        if (recorder, recording) not in kept_recs:
            continue
        counts["tracks_in_kept_recs"] += 1
        if is_vac_tick(recorder, w_row) or not uneven_ok(w_row):
            continue
        counts["tracks_after_screens"] += 1
        tracks_by_rec[(recorder, recording)].append(whale)

    # Pre-parse active minutes for screened tracks (needed for circular shift null)
    active_by_track = {}
    for (recorder, recording), w_list in tracks_by_rec.items():
        for w in w_list:
            key = (recorder, recording, w)
            raw_map = minutes.get(key, {})
            parsed = {}
            for m_idx, r in raw_map.items():
                vr = valid_min_row(r)
                if vr is not None:
                    parsed[m_idx] = vr
            active_by_track[key] = parsed

    events = []
    for (recorder, recording), w_list in sorted(tracks_by_rec.items()):
        if len(w_list) < 2:
            continue
        r_row = kept_recs[(recorder, recording)]
        seconds = fnum(r_row.get("seconds"))
        noise = fnum(r_row.get("noise"))
        day = recording[:8]
        kind = days.get((recorder, day), "")
        place = places.get(recorder, "")
        w_sorted = sorted(w_list, key=lambda x: int(x))

        for w_a in w_sorted:
            ma = active_by_track[(recorder, recording, w_a)]
            if len(ma) < 2:
                continue
            for w_b in w_sorted:
                if w_a == w_b:
                    continue
                counts["ordered_pairs_checked"] += 1
                mb = active_by_track[(recorder, recording, w_b)]
                if len(mb) < 3:
                    continue
                for m in sorted(mb.keys()):
                    if (m - 1) not in mb or (m + 1) not in mb:
                        continue
                    if (m - 1) not in ma or m not in ma:
                        continue
                    counts["pair_minutes_active_both"] += 1
                    ang = angle_3d(ma[m]["bearing"], ma[m]["height"], mb[m]["bearing"], mb[m]["height"])
                    if ang < SEP_MIN:
                        continue
                    counts["pair_minutes_after_sep15"] += 1
                    if seconds is None or seconds < 60.0 * (m + 2):
                        continue
                    counts["pair_minutes_scored"] += 1

                    # Optional 3D distance at minute m
                    metres = None
                    if (
                        ma[m]["depth"] is not None
                        and ma[m]["range"] is not None
                        and mb[m]["depth"] is not None
                        and mb[m]["range"] is not None
                    ):
                        metres = dist_3d(
                            ma[m]["bearing"], ma[m]["depth"], ma[m]["range"],
                            mb[m]["bearing"], mb[m]["depth"], mb[m]["range"],
                        )

                    # Optional unheard future cue dLA(m+2) = LA(m+2) - LA(m+1)
                    fut_dla = None
                    if (
                        seconds >= 60.0 * (m + 3)
                        and (m + 1) in ma
                        and (m + 2) in ma
                    ):
                        fut_dla = ma[m + 2]["loud"] - ma[m + 1]["loud"]

                    events.append({
                        "recorder": recorder,
                        "place": place,
                        "recording": recording,
                        "day": day,
                        "kind": kind,
                        "whale_a": w_a,
                        "whale_b": w_b,
                        "m": m,
                        "angle": ang,
                        "metres": metres,
                        "lb_m": mb[m]["loud"],
                        "dlb_m": mb[m]["loud"] - mb[m - 1]["loud"],
                        "y": mb[m + 1]["loud"] - mb[m]["loud"],
                        "dla_m": ma[m]["loud"] - ma[m - 1]["loud"],
                        "fut_dla": fut_dla,
                        "iv_b_m": mb[m]["interval"],
                        "noise": noise,
                        "track_a": (recorder, recording, w_a),
                    })
    return counts, events, active_by_track


def circular_shifted_dla(events, active_by_track, rng):
    """Shift each caller track's active-minute loud values circularly by non-zero offset."""
    shifted_loud = {}
    tracks_used = sorted({e["track_a"] for e in events})
    for tk in tracks_used:
        mp = active_by_track[tk]
        ms = sorted(mp.keys())
        n = len(ms)
        vals = [mp[m]["loud"] for m in ms]
        if n >= 3:
            k = rng.randrange(1, n)
            svals = vals[k:] + vals[:k]
        elif n == 2:
            svals = [vals[1], vals[0]]
        else:
            svals = vals
        shifted_loud[tk] = dict(zip(ms, svals))

    out = []
    for e in events:
        sl = shifted_loud[e["track_a"]]
        m = e["m"]
        out.append(sl[m] - sl[m - 1])
    return out


def main():
    days, places, recordings, whales, minutes, hashes = load_data()
    counts, events, active_by_track = extract_events(days, places, recordings, whales, minutes)

    recorders_used = sorted({e["recorder"] for e in events})
    dates_used = sorted({e["day"] for e in events})
    places_used = sorted({e["place"] for e in events})

    groups = [e["day"] for e in events]
    x0 = [[1.0, e["lb_m"], e["dlb_m"]] for e in events]
    x1 = [[1.0, e["lb_m"], e["dlb_m"], e["dla_m"]] for e in events]
    ys = [e["y"] for e in events]

    primary = summarize_lodo(groups, x0, x1, ys)
    rng = random.Random(SEED)
    primary_ci = bootstrap_ci(primary["group_m0"], primary["group_gains"], N_BOOT, rng)

    # Null 1: Within-date shuffle of dla_m
    by_day_idx = defaultdict(list)
    for i, e in enumerate(events):
        by_day_idx[e["day"]].append(i)
    day_keys = sorted(by_day_idx.keys())
    shuf_gains = []
    for _ in range(N_PERM):
        dla_perm = [0.0] * len(events)
        for d in day_keys:
            idxs = by_day_idx[d]
            vals = [events[i]["dla_m"] for i in idxs]
            if len(vals) > 1:
                rng.shuffle(vals)
            for i, v in zip(idxs, vals):
                dla_perm[i] = v
        x1_p = [[1.0, e["lb_m"], e["dlb_m"], v] for e, v in zip(events, dla_perm)]
        m1_p, _, _ = lodo_mse_by_group(groups, x1_p, ys)
        g_p = sum(primary["group_m0"][d] - m1_p[d] for d in day_keys) / len(day_keys)
        shuf_gains.append(g_p)
    p_shuf = (1 + sum(1 for g in shuf_gains if g >= primary["eq_gain"])) / (1 + N_PERM)

    # Null 2: Within-track circular minute-shift of caller loud series
    circ_gains = []
    for _ in range(N_PERM):
        dla_c = circular_shifted_dla(events, active_by_track, rng)
        x1_c = [[1.0, e["lb_m"], e["dlb_m"], v] for e, v in zip(events, dla_c)]
        m1_c, _, _ = lodo_mse_by_group(groups, x1_c, ys)
        g_c = sum(primary["group_m0"][d] - m1_c[d] for d in day_keys) / len(day_keys)
        circ_gains.append(g_c)
    p_circ = (1 + sum(1 for g in circ_gains if g >= primary["eq_gain"])) / (1 + N_PERM)

    # Unheard future-cue mirror
    fut_events = [e for e in events if e["fut_dla"] is not None]
    f_groups = [e["day"] for e in fut_events]
    f_x0 = [[1.0, e["lb_m"], e["dlb_m"]] for e in fut_events]
    f_x1_past = [[1.0, e["lb_m"], e["dlb_m"], e["dla_m"]] for e in fut_events]
    f_x1_fut = [[1.0, e["lb_m"], e["dlb_m"], e["fut_dla"]] for e in fut_events]
    f_ys = [e["y"] for e in fut_events]
    mirror_past = summarize_lodo(f_groups, f_x0, f_x1_past, f_ys)
    mirror_fut = summarize_lodo(f_groups, f_x0, f_x1_fut, f_ys)

    # Sensitivities S1..S6
    def run_subset(sub, group_key="day", extra_ctrl=False):
        if not sub:
            return {"n_events": 0, "n_groups": 0}
        gr = [e[group_key] for e in sub]
        if extra_ctrl:
            sx0 = [[1.0, e["lb_m"], e["dlb_m"], e["iv_b_m"], e["noise"]] for e in sub]
            sx1 = [[1.0, e["lb_m"], e["dlb_m"], e["iv_b_m"], e["noise"], e["dla_m"]] for e in sub]
        else:
            sx0 = [[1.0, e["lb_m"], e["dlb_m"]] for e in sub]
            sx1 = [[1.0, e["lb_m"], e["dlb_m"], e["dla_m"]] for e in sub]
        sy = [e["y"] for e in sub]
        res = summarize_lodo(gr, sx0, sx1, sy)
        return {k: v for k, v in res.items() if k not in ("group_gains", "group_m0")}

    date_counts = defaultdict(int)
    for e in events:
        date_counts[e["day"]] += 1
    dom_date = max(date_counts.keys(), key=lambda d: (date_counts[d], d))

    sens = {
        "S1_sperm_only": run_subset([e for e in events if e["kind"] == "sperm"]),
        "S2_no_blake": run_subset([e for e in events if e["recorder"] not in BLAKE_RECORDERS]),
        "S3_no_dom_date": {
            "dominant_date": dom_date,
            "dominant_date_events": date_counts[dom_date],
            **run_subset([e for e in events if e["day"] != dom_date]),
        },
        "S4_leave_one_site_out": run_subset(events, group_key="place"),
        "S5a_angle_15_45": run_subset([e for e in events if 15.0 <= e["angle"] < 45.0]),
        "S5b_angle_ge_45": run_subset([e for e in events if e["angle"] >= 45.0]),
        "S5c_with_3d_metres": run_subset([e for e in events if e["metres"] is not None]),
        "S6_pace_noise_ctrl": run_subset(
            [e for e in events if e["iv_b_m"] is not None and e["noise"] is not None],
            extra_ctrl=True,
        ),
    }

    # Planted-signal power calibration (What could this study detect?)
    power_results = {}
    for beta_plant in (0.00, 0.05, 0.10, 0.15):
        hits = 0
        fail_draws = 0
        gains_sim = []
        pct_sim = []
        for _ in range(N_SIM):
            dla_s = circular_shifted_dla(events, active_by_track, rng)
            y_s = [y + beta_plant * d for y, d in zip(ys, dla_s)]
            x1_s = [[1.0, e["lb_m"], e["dlb_m"], d] for e, d in zip(events, dla_s)]
            res_s = summarize_lodo(groups, x0, x1_s, y_s)
            if res_s["singular_folds"] > 0 or res_s["eq_gain_pct"] is None:
                fail_draws += 1
                continue
            ci_s = bootstrap_ci(res_s["group_m0"], res_s["group_gains"], N_SIM_BOOT, rng)
            gains_sim.append(res_s["eq_gain"])
            pct_sim.append(res_s["eq_gain_pct"])
            if res_s["eq_gain_pct"] >= MIN_GAIN_PCT and ci_s["gain_ci_lo"] > 0.0:
                hits += 1
        power_results[f"beta_{beta_plant:.2f}"] = {
            "beta_plant": beta_plant,
            "n_sim": N_SIM,
            "failed_draws": fail_draws,
            "hits": hits,
            "rate": hits / N_SIM,
            "mean_gain": sum(gains_sim) / len(gains_sim) if gains_sim else None,
            "mean_gain_pct": sum(pct_sim) / len(pct_sim) if pct_sim else None,
        }

    # Decision rule
    floor_ok = (
        len(events) >= FLOOR_EVENTS
        and len(dates_used) >= FLOOR_DATES
        and len(recorders_used) >= FLOOR_RECORDERS
    )
    power_010 = power_results["beta_0.10"]["rate"]
    past_beats_fut = (
        mirror_past["eq_gain"] is not None
        and mirror_fut["eq_gain"] is not None
        and mirror_past["eq_gain"] > mirror_fut["eq_gain"]
    )
    all_support = (
        floor_ok
        and primary["eq_gain_pct"] is not None
        and primary["eq_gain_pct"] >= MIN_GAIN_PCT
        and primary_ci["gain_ci_lo"] > 0.0
        and p_shuf < 0.05
        and p_circ < 0.05
        and past_beats_fut
        and (sens["S1_sperm_only"]["eq_gain"] or 0.0) > 0.0
        and (sens["S2_no_blake"]["eq_gain"] or 0.0) > 0.0
        and (sens["S3_no_dom_date"]["eq_gain"] or 0.0) > 0.0
    )
    if not floor_ok:
        verdict = "INCONCLUSIVE"
    elif all_support:
        verdict = "SUPPORTED"
    elif power_010 >= 0.80:
        verdict = "NOT_SUPPORTED"
    else:
        verdict = "INCONCLUSIVE"

    # Per-place breakdown
    by_place = {}
    for pl in places_used:
        sub = [e for e in events if e["place"] == pl]
        r_pl = run_subset(sub)
        by_place[pl] = {
            "n_events": r_pl["n_events"],
            "n_dates": r_pl["n_groups"],
            "eq_gain": r_pl.get("eq_gain"),
            "eq_gain_pct": r_pl.get("eq_gain_pct"),
            "beta_dla": r_pl["beta_full"][3] if r_pl.get("beta_full") else None,
        }

    # Extreme counterexample dates
    sorted_dates = sorted(primary["group_gains"].items(), key=lambda kv: kv[1])
    worst_dates = [{"day": d, "gain": g, "n_events": date_counts[d]} for d, g in sorted_dates[:3]]
    best_dates = [{"day": d, "gain": g, "n_events": date_counts[d]} for d, g in sorted_dates[-3:][::-1]]

    results = {
        "slug": "cross-whale-click-level-following",
        "seed": SEED,
        "verdict": verdict,
        "floor_ok": floor_ok,
        "counts": counts,
        "coverage": {
            "n_events": len(events),
            "n_dates": len(dates_used),
            "n_recorders": len(recorders_used),
            "n_places": len(places_used),
            "recorders": recorders_used,
            "places": places_used,
        },
        "primary": {
            **{k: v for k, v in primary.items() if k not in ("group_gains", "group_m0")},
            "bootstrap_ci": primary_ci,
            "null_within_date_shuffle": {
                "n_perm": N_PERM,
                "mean_gain": sum(shuf_gains) / len(shuf_gains),
                "p_upper": p_shuf,
            },
            "null_circular_shift": {
                "n_perm": N_PERM,
                "mean_gain": sum(circ_gains) / len(circ_gains),
                "p_upper": p_circ,
            },
        },
        "future_mirror": {
            "n_events": len(fut_events),
            "n_dates": mirror_past["n_groups"],
            "past_eq_gain": mirror_past["eq_gain"],
            "past_eq_gain_pct": mirror_past["eq_gain_pct"],
            "past_beta": mirror_past["beta_full"][3] if mirror_past["beta_full"] else None,
            "future_eq_gain": mirror_fut["eq_gain"],
            "future_eq_gain_pct": mirror_fut["eq_gain_pct"],
            "future_beta": mirror_fut["beta_full"][3] if mirror_fut["beta_full"] else None,
            "past_beats_future": past_beats_fut,
        },
        "sensitivities": sens,
        "by_place": by_place,
        "extreme_dates": {"worst": worst_dates, "best": best_dates},
        "planted_power": power_results,
        "input_hashes": hashes,
    }

    (OUT_DIR / "results.json").write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")

    lines = [
        "=== Cross-Whale Click-Level Following (SADEON/S-AEON whale-minutes) ===",
        f"VERDICT: {verdict}",
        f"Scored pair-minutes: {len(events)} across {len(dates_used)} UTC dates, {len(recorders_used)} recorders, {len(places_used)} sites",
        f"Eligibility funnel: recs={counts['recordings_kept']}/{counts['recordings_total']}, "
        f"tracks={counts['tracks_after_screens']}/{counts['tracks_in_kept_recs']}, "
        f"active_pair_mins={counts['pair_minutes_active_both']}, sep15={counts['pair_minutes_after_sep15']}, scored={counts['pair_minutes_scored']}",
        "",
        "--- Primary LODO (calendar UTC day) ---",
        f"Equal-date MSE0 (own history): {primary['eq_mse0']:.6f} dB^2",
        f"Equal-date MSE1 (+ dLA):       {primary['eq_mse1']:.6f} dB^2",
        f"Equal-date MSE gain:           {primary['eq_gain']:+.6f} dB^2 ({primary['eq_gain_pct']:+.4f}%)",
        f"95% date-bootstrap CI:         [{primary_ci['gain_ci_lo']:+.6f}, {primary_ci['gain_ci_hi']:+.6f}] dB^2 "
        f"([{primary_ci['pct_ci_lo']:+.4f}%, {primary_ci['pct_ci_hi']:+.4f}%])",
        f"Pooled MSE gain:               {primary['pooled_gain']:+.6f} dB^2 ({primary['pooled_gain_pct']:+.4f}%)",
        f"Dates with gain > 0:           {primary['pos_groups']}/{primary['n_groups']} ({100.0*primary['pos_groups']/primary['n_groups']:.1f}%)",
        f"Full-sample OLS beta_dLA:      {primary['beta_full'][3]:+.6f} (intercept={primary['beta_full'][0]:+.6f}, "
        f"beta_LB={primary['beta_full'][1]:+.6f}, beta_dLB={primary['beta_full'][2]:+.6f})",
        "",
        "--- Null Controls & Unheard Future Mirror ---",
        f"Within-date shuffle (N={N_PERM}): mean_gain={results['primary']['null_within_date_shuffle']['mean_gain']:+.6f}, p_upper={p_shuf:.4f}",
        f"Circular track shift (N={N_PERM}): mean_gain={results['primary']['null_circular_shift']['mean_gain']:+.6f}, p_upper={p_circ:.4f}",
        f"Future mirror (N={len(fut_events)}, D={mirror_past['n_groups']}): "
        f"past={mirror_past['eq_gain']:+.6f} ({mirror_past['eq_gain_pct']:+.4f}%, beta={results['future_mirror']['past_beta']:+.5f}) vs "
        f"future={mirror_fut['eq_gain']:+.6f} ({mirror_fut['eq_gain_pct']:+.4f}%, beta={results['future_mirror']['future_beta']:+.5f}) "
        f"[past>future={past_beats_fut}]",
        "",
        "--- Sensitivities ---",
        f"S1 sperm-only:      N={sens['S1_sperm_only']['n_events']}, D={sens['S1_sperm_only']['n_groups']}, gain={sens['S1_sperm_only']['eq_gain']:+.6f} ({sens['S1_sperm_only']['eq_gain_pct']:+.4f}%)",
        f"S2 no-Blake:        N={sens['S2_no_blake']['n_events']}, D={sens['S2_no_blake']['n_groups']}, gain={sens['S2_no_blake']['eq_gain']:+.6f} ({sens['S2_no_blake']['eq_gain_pct']:+.4f}%)",
        f"S3 no-dom-date:     dropped {dom_date} ({date_counts[dom_date]} ev), N={sens['S3_no_dom_date']['n_events']}, D={sens['S3_no_dom_date']['n_groups']}, gain={sens['S3_no_dom_date']['eq_gain']:+.6f} ({sens['S3_no_dom_date']['eq_gain_pct']:+.4f}%)",
        f"S4 leave-1-site:    N={sens['S4_leave_one_site_out']['n_events']}, sites={sens['S4_leave_one_site_out']['n_groups']}, gain={sens['S4_leave_one_site_out']['eq_gain']:+.6f} ({sens['S4_leave_one_site_out']['eq_gain_pct']:+.4f}%)",
        f"S5a angle 15-45:    N={sens['S5a_angle_15_45']['n_events']}, D={sens['S5a_angle_15_45']['n_groups']}, gain={sens['S5a_angle_15_45']['eq_gain']:+.6f} ({sens['S5a_angle_15_45']['eq_gain_pct']:+.4f}%)",
        f"S5b angle >=45:     N={sens['S5b_angle_ge_45']['n_events']}, D={sens['S5b_angle_ge_45']['n_groups']}, gain={sens['S5b_angle_ge_45']['eq_gain']:+.6f} ({sens['S5b_angle_ge_45']['eq_gain_pct']:+.4f}%)",
        f"S5c with 3D metres: N={sens['S5c_with_3d_metres']['n_events']}, D={sens['S5c_with_3d_metres']['n_groups']}, gain={sens['S5c_with_3d_metres']['eq_gain']:+.6f} ({sens['S5c_with_3d_metres']['eq_gain_pct']:+.4f}%)",
        f"S6 pace+noise ctrl: N={sens['S6_pace_noise_ctrl']['n_events']}, D={sens['S6_pace_noise_ctrl']['n_groups']}, gain={sens['S6_pace_noise_ctrl']['eq_gain']:+.6f} ({sens['S6_pace_noise_ctrl']['eq_gain_pct']:+.4f}%)",
        "",
        "--- Planted-Signal Power Calibration (N_SIM=100) ---",
    ]
    for k, pr in power_results.items():
        lines.append(
            f"{k}: hits={pr['hits']}/{pr['n_sim']} ({100.0*pr['rate']:.1f}%), "
            f"failed={pr['failed_draws']}, mean_gain={pr['mean_gain']:+.6f} ({pr['mean_gain_pct']:+.4f}%)"
        )
    lines.append("")
    lines.append(f"Input SHA-256 files verified: {len(hashes)}")
    out_text = "\n".join(lines) + "\n"
    (OUT_DIR / "output.txt").write_text(out_text, encoding="utf-8")
    print(out_text, end="")


if __name__ == "__main__":
    main()
