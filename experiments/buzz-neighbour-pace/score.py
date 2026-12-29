#!/usr/bin/env python3
"""Score buzz-neighbour-pace: does a neighbour whale's hunting click pace shift after another whale's buzz?

Standard library only. Offline, deterministic, reproducible from committed repo tables:
  - experiments/whale-buzzes/buzzes.csv (T-4066)
  - experiments/whale-minutes/{days.csv, recordings/*.csv.gz, whales/*.csv.gz, minutes/*.csv.gz} (T-2986)
"""

import collections
import csv
import gzip
import hashlib
import json
import math
import pathlib
import random

SEED = 20261229
N_BOOT = 4000
N_PERM = 4000
N_PLANT = 200
N_PLANT_INNER = 400
MIN_ANGLE_DEG = 15.0
MIN_FIT = 70.0
MIN_STEADY = 60
UNEVEN_LO = 0.5
UNEVEN_HI = 10.0
VAC_RECORDERS = {"VAC2018-510", "VAC2019-510"}

ROOT = pathlib.Path(__file__).resolve().parents[2]
OUT_DIR = pathlib.Path(__file__).resolve().parent
BUZZES_CSV = ROOT / "experiments" / "whale-buzzes" / "buzzes.csv"
WM_DIR = ROOT / "experiments" / "whale-minutes"


def sha256_file(path: pathlib.Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def angle_3d_deg(a_bear: float, a_hgt: float, b_bear: float, b_hgt: float) -> float:
    side = (b_bear - a_bear + 180.0) % 360.0 - 180.0
    p = math.radians(a_hgt)
    q = math.radians(b_hgt)
    s = math.radians(side)
    c = math.sin(p) * math.sin(q) + math.cos(p) * math.cos(q) * math.cos(s)
    c = max(-1.0, min(1.0, c))
    return math.degrees(math.acos(c))


def dist_3d_m(a_bear: float, a_dep, a_rng, b_bear: float, b_dep, b_rng):
    if a_dep is None or a_rng is None or b_dep is None or b_rng is None:
        return None
    side = (b_bear - a_bear + 180.0) % 360.0 - 180.0
    s = math.radians(side)
    dz = b_dep - a_dep
    horiz_sq = max(0.0, a_rng * a_rng + b_rng * b_rng - 2.0 * a_rng * b_rng * math.cos(s))
    return math.sqrt(horiz_sq + dz * dz)


def solve_linear(a_mat, b_vec):
    """Gaussian elimination with partial pivoting for small dense systems."""
    n = len(b_vec)
    m = [list(a_mat[i]) + [b_vec[i]] for i in range(n)]
    for col in range(n):
        piv = max(range(col, n), key=lambda r: abs(m[r][col]))
        if abs(m[piv][col]) < 1e-14:
            return [0.0] * n
        m[col], m[piv] = m[piv], m[col]
        div = m[col][col]
        for j in range(col, n + 1):
            m[col][j] /= div
        for r in range(n):
            if r != col and m[r][col] != 0.0:
                fac = m[r][col]
                for j in range(col, n + 1):
                    m[r][j] -= fac * m[col][j]
    return [m[i][n] for i in range(n)]


def fit_lodo_residuals(calm_rows, target_rows, feature_fn, y_key="y"):
    """Fit OLS on calm_rows excluding each UTC date d, return residuals for calm_rows and target_rows."""
    p = len(feature_fn(calm_rows[0]))
    g_xtx = [[0.0] * p for _ in range(p)]
    g_xty = [0.0] * p
    d_xtx = collections.defaultdict(lambda: [[0.0] * p for _ in range(p)])
    d_xty = collections.defaultdict(lambda: [0.0] * p)

    for r in calm_rows:
        x = feature_fn(r)
        y = r[y_key]
        d = r["date"]
        dx = d_xtx[d]
        dy = d_xty[d]
        for i in range(p):
            xi = x[i]
            g_xty[i] += xi * y
            dy[i] += xi * y
            for j in range(p):
                v = xi * x[j]
                g_xtx[i][j] += v
                dx[i][j] += v

    coefs_by_date = {}
    all_dates = {r["date"] for r in calm_rows} | {r["date"] for r in target_rows}
    for d in all_dates:
        if d in d_xtx:
            dx = d_xtx[d]
            dy = d_xty[d]
            xtx = [[g_xtx[i][j] - dx[i][j] for j in range(p)] for i in range(p)]
            xty = [g_xty[i] - dy[i] for i in range(p)]
        else:
            xtx = g_xtx
            xty = g_xty
        coefs_by_date[d] = solve_linear(xtx, xty)

    def resid(r):
        beta = coefs_by_date[r["date"]]
        x = feature_fn(r)
        pred = sum(beta[i] * x[i] for i in range(p))
        return r[y_key] - pred

    calm_res = [resid(r) for r in calm_rows]
    targ_res = [resid(r) for r in target_rows]
    return calm_res, targ_res


def compute_stats(calm_rows, calm_res, buzz_rows, buzz_res, seed=SEED, n_boot=N_BOOT, n_perm=N_PERM):
    """Compute P1 (recorder-stratified excess), P2 (equal-date contrast), bootstrap 95% CIs, and sign-flip p-values."""
    if not buzz_rows or not calm_rows:
        return None

    # Recorder-stratified calm mean
    calm_by_rec = collections.defaultdict(list)
    for r, res in zip(calm_rows, calm_res):
        calm_by_rec[r["recorder"]].append(res)
    global_calm_mean = sum(calm_res) / len(calm_res)
    rec_calm_mean = {rec: sum(v) / len(v) for rec, v in calm_by_rec.items()}

    # Date-level aggregation for fast exact cluster bootstrap and sign-flip
    # Store per date: (sum_buzz_res, n_buzz, {rec: (sum_buzz_res, n_buzz)}, {rec: (sum_calm_res, n_calm)}, sum_calm_res, n_calm)
    dates = sorted({r["date"] for r in calm_rows} | {r["date"] for r in buzz_rows})
    d_idx = {d: i for i, d in enumerate(dates)}
    n_dates = len(dates)

    b_by_d_rec = [collections.defaultdict(lambda: [0.0, 0]) for _ in range(n_dates)]
    c_by_d_rec = [collections.defaultdict(lambda: [0.0, 0]) for _ in range(n_dates)]
    b_tot_d = [[0.0, 0] for _ in range(n_dates)]
    c_tot_d = [[0.0, 0] for _ in range(n_dates)]

    for r, res in zip(buzz_rows, buzz_res):
        di = d_idx[r["date"]]
        b_tot_d[di][0] += res
        b_tot_d[di][1] += 1
        st = b_by_d_rec[di][r["recorder"]]
        st[0] += res
        st[1] += 1

    for r, res in zip(calm_rows, calm_res):
        di = d_idx[r["date"]]
        c_tot_d[di][0] += res
        c_tot_d[di][1] += 1
        st = c_by_d_rec[di][r["recorder"]]
        st[0] += res
        st[1] += 1

    # Observed P1
    n_b_tot = len(buzz_rows)
    obs_buzz_mean = sum(buzz_res) / n_b_tot
    buzz_rec_counts = collections.Counter(r["recorder"] for r in buzz_rows)
    obs_calm_matched = sum(
        (cnt / n_b_tot) * rec_calm_mean.get(rec, global_calm_mean)
        for rec, cnt in buzz_rec_counts.items()
    )
    p1_obs = obs_buzz_mean - obs_calm_matched

    # Observed P2 (equal-date within-date contrast)
    paired_dates = []
    d_diffs = []
    for di, d in enumerate(dates):
        if b_tot_d[di][1] > 0 and c_tot_d[di][1] > 0:
            diff = (b_tot_d[di][0] / b_tot_d[di][1]) - (c_tot_d[di][0] / c_tot_d[di][1])
            paired_dates.append((d, b_tot_d[di][1], c_tot_d[di][1], diff))
            d_diffs.append(diff)
    p2_obs = sum(d_diffs) / len(d_diffs) if d_diffs else None

    # Date-level excess totals for P1 sign-flip (centered against recorder calm mean)
    s_d_list = []
    for di in range(n_dates):
        if b_tot_d[di][1] > 0:
            s_val = 0.0
            for rec, (s_res, cnt) in b_by_d_rec[di].items():
                s_val += s_res - cnt * rec_calm_mean.get(rec, global_calm_mean)
            s_d_list.append(s_val)

    rng = random.Random(seed)

    # Sign-flip p-values (date-clustered)
    ge_p1 = 0
    for _ in range(n_perm):
        tot = 0.0
        for sv in s_d_list:
            tot += sv if rng.getrandbits(1) else -sv
        if abs(tot / n_b_tot) >= abs(p1_obs) - 1e-15:
            ge_p1 += 1
    p_sf_p1 = (ge_p1 + 1) / (n_perm + 1)

    p_sf_p2 = None
    if d_diffs:
        ge_p2 = 0
        m_pd = len(d_diffs)
        for _ in range(n_perm):
            tot = 0.0
            for dv in d_diffs:
                tot += dv if rng.getrandbits(1) else -dv
            if abs(tot / m_pd) >= abs(p2_obs) - 1e-15:
                ge_p2 += 1
        p_sf_p2 = (ge_p2 + 1) / (n_perm + 1)

    # Cluster bootstrap over UTC dates
    boot_p1 = []
    boot_p2 = []
    for _ in range(n_boot):
        draw = [rng.randrange(n_dates) for _ in range(n_dates)]
        nb = 0
        sb = 0.0
        nc = 0
        sc = 0.0
        b_rec = collections.defaultdict(int)
        c_rec = collections.defaultdict(lambda: [0.0, 0])
        p2_vals = []
        for di in draw:
            bn = b_tot_d[di][1]
            cn = c_tot_d[di][1]
            if bn:
                nb += bn
                sb += b_tot_d[di][0]
                for rec, (_, cnt) in b_by_d_rec[di].items():
                    b_rec[rec] += cnt
            if cn:
                nc += cn
                sc += c_tot_d[di][0]
                for rec, (s_res, cnt) in c_by_d_rec[di].items():
                    st = c_rec[rec]
                    st[0] += s_res
                    st[1] += cnt
            if bn and cn:
                p2_vals.append((b_tot_d[di][0] / bn) - (c_tot_d[di][0] / cn))
        if nb > 0 and nc > 0:
            gcm = sc / nc
            cm = sum(
                (cnt / nb) * (c_rec[rec][0] / c_rec[rec][1] if c_rec[rec][1] > 0 else gcm)
                for rec, cnt in b_rec.items()
            )
            boot_p1.append((sb / nb) - cm)
        if p2_vals:
            boot_p2.append(sum(p2_vals) / len(p2_vals))

    boot_p1.sort()
    boot_p2.sort()

    def pct(arr, q):
        if not arr:
            return None
        pos = q * (len(arr) - 1)
        lo = int(math.floor(pos))
        hi = int(math.ceil(pos))
        if lo == hi:
            return arr[lo]
        return arr[lo] + (pos - lo) * (arr[hi] - arr[lo])

    return {
        "n_buzz": n_b_tot,
        "n_calm": len(calm_rows),
        "n_buzz_dates": sum(1 for di in range(n_dates) if b_tot_d[di][1] > 0),
        "n_calm_dates": sum(1 for di in range(n_dates) if c_tot_d[di][1] > 0),
        "n_paired_dates": len(paired_dates),
        "p1": p1_obs,
        "p1_ci_lo": pct(boot_p1, 0.025),
        "p1_ci_hi": pct(boot_p1, 0.975),
        "p_signflip_p1": p_sf_p1,
        "p2": p2_obs,
        "p2_ci_lo": pct(boot_p2, 0.025) if boot_p2 else None,
        "p2_ci_hi": pct(boot_p2, 0.975) if boot_p2 else None,
        "p_signflip_p2": p_sf_p2,
        "n_pos_paired_dates": sum(1 for dv in d_diffs if dv > 0),
        "n_neg_paired_dates": sum(1 for dv in d_diffs if dv < 0),
        "paired_dates_detail": paired_dates,
    }


def load_data():
    # Verify input hashes
    buzz_sha = sha256_file(BUZZES_CSV)
    days_sha = sha256_file(WM_DIR / "days.csv")

    day_kind = {}
    with (WM_DIR / "days.csv").open("r", encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            day_kind[(row["recorder"], row["day"])] = row["kind"]

    # Read buzzes.csv
    with BUZZES_CSV.open("r", encoding="utf-8", newline="") as f:
        buzz_raw = list(csv.DictReader(f))

    # Union-find for same_sound across all rows
    parent = {r["buzz"]: r["buzz"] for r in buzz_raw}

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for r in buzz_raw:
        if r["same_sound"]:
            for other in r["same_sound"].split():
                if other in parent:
                    ra, rb = find(r["buzz"]), find(other)
                    if ra != rb:
                        parent[rb] = ra

    # Available recorders in whale-minutes/minutes
    wm_recorders = {p.name[:-7] for p in (WM_DIR / "minutes").glob("*.csv.gz")}

    # All flagged buzz rows (for B-buzz exclusion and recording-minute calm exclusion)
    any_flagged_rec_min = collections.defaultdict(set)
    whale_flagged_mins = collections.defaultdict(set)
    flagged_by_sound = collections.defaultdict(list)
    rejected_nn_rows = []

    for r in buzz_raw:
        rec = r["recorder"]
        if rec not in wm_recorders:
            continue
        recording = r["buzz"].split("_")[1]
        m = int(float(r["second_in_recording"]) // 60)
        if r["both_say_buzz"] == "yes":
            any_flagged_rec_min[(rec, recording)].add(m)
            if r["whale_number"]:
                whale_flagged_mins[(rec, recording, r["whale_number"])].add(m)
                flagged_by_sound[find(r["buzz"])].append(r)
        elif r["reader_one"] == "N" and r["reader_two"] == "N" and r["whale_number"]:
            rejected_nn_rows.append(r)

    # Deduplicate flagged sounds: highest db_over_noise, tie-break smallest buzz ID
    dedup_flagged = []
    for sid, rows in flagged_by_sound.items():
        best = min(rows, key=lambda r: (-float(r["db_over_noise"]), r["buzz"]))
        dedup_flagged.append(best)

    # Determine recorders that actually have flagged buzzes with whale_number
    cand_recorders = sorted({r["recorder"] for r in dedup_flagged})

    # Load whale-minutes tables only for candidate recorders (and record manifest hash)
    manifest_hash = hashlib.sha256()
    rec_fit = {}
    whales_meta = {}
    mins_by_rec_file = {}

    for rec in cand_recorders:
        for sub in ("recordings", "whales", "minutes"):
            p = WM_DIR / sub / f"{rec}.csv.gz"
            manifest_hash.update(f"{sub}/{rec}.csv.gz:{sha256_file(p)}\n".encode())

        with gzip.open(WM_DIR / "recordings" / f"{rec}.csv.gz", "rt", encoding="utf-8") as f:
            for row in csv.DictReader(f):
                rec_fit[(rec, row["recording"])] = float(row["fit"]) if row["fit"] != "" else None

        with gzip.open(WM_DIR / "whales" / f"{rec}.csv.gz", "rt", encoding="utf-8") as f:
            for row in csv.DictReader(f):
                recording = row["recording"]
                wid = row["whale"]
                iv = float(row["interval"]) if row["interval"] != "" else None
                lo = float(row["low"]) if row["low"] != "" else None
                if rec in VAC_RECORDERS and iv is not None and lo is not None and iv >= 1.4 and lo >= 0.9:
                    continue
                st = int(row["steady"]) if row["steady"] != "" else 0
                un = float(row["uneven"]) if row["uneven"] != "" else None
                ld = float(row["loud"]) if row["loud"] != "" else None
                paced = (st >= MIN_STEADY) and (un is not None) and (UNEVEN_LO <= un < UNEVEN_HI)
                whales_meta[(rec, recording, wid)] = {"paced": paced, "loud": ld}

        by_file = collections.defaultdict(lambda: collections.defaultdict(dict))
        with gzip.open(WM_DIR / "minutes" / f"{rec}.csv.gz", "rt", encoding="utf-8") as f:
            for row in csv.DictReader(f):
                recording = row["recording"]
                wid = row["whale"]
                if (rec, recording, wid) not in whales_meta:
                    continue
                m = int(row["minute"])
                by_file[recording][wid][m] = {
                    "bearing": float(row["bearing"]) if row["bearing"] != "" else None,
                    "height": float(row["height"]) if row["height"] != "" else None,
                    "depth": float(row["depth"]) if row["depth"] != "" else None,
                    "range": float(row["range"]) if row["range"] != "" else None,
                    "interval": float(row["interval"]) if row["interval"] != "" else None,
                }
        mins_by_rec_file[rec] = by_file

    def build_pair_row(rec, recording, a_id, b_id, m, firm=False):
        day = recording[:8]
        kind = day_kind.get((rec, day), "")
        if kind == "other":
            return None, "day_other"
        fit = rec_fit.get((rec, recording))
        if fit is None or fit < MIN_FIT:
            return None, "low_fit"
        if a_id == b_id:
            return None, "same_whale"
        if (rec, recording, a_id) not in whales_meta:
            return None, "caller_excluded"
        b_meta = whales_meta.get((rec, recording, b_id))
        if b_meta is None or not b_meta["paced"]:
            return None, "recipient_not_paced"
        b_mins = mins_by_rec_file[rec][recording].get(b_id, {})
        a_mins = mins_by_rec_file[rec][recording].get(a_id, {})
        if m not in a_mins or m not in b_mins:
            return None, "missing_min_m"
        am, bm = a_mins[m], b_mins[m]
        if am["bearing"] is None or am["height"] is None or bm["bearing"] is None or bm["height"] is None:
            return None, "missing_bearing_height"
        ang = angle_3d_deg(am["bearing"], am["height"], bm["bearing"], bm["height"])
        if ang < MIN_ANGLE_DEG:
            return None, "angle_lt_15"
        if (m - 1) not in b_mins or (m + 1) not in b_mins:
            return None, "missing_adj_min"
        iv_pre = b_mins[m - 1]["interval"]
        iv_post = b_mins[m + 1]["interval"]
        if iv_pre is None or iv_post is None or iv_pre <= 0.0 or iv_post <= 0.0:
            return None, "missing_interval"
        iv_m2 = b_mins[m - 2]["interval"] if (m - 2) in b_mins else None
        pre_step = math.log(iv_pre) - math.log(iv_m2) if (iv_m2 is not None and iv_m2 > 0.0) else None
        metres = dist_3d_m(am["bearing"], am["depth"], am["range"], bm["bearing"], bm["depth"], bm["range"])
        return {
            "recorder": rec,
            "recording": recording,
            "date": day,
            "kind": kind,
            "a": a_id,
            "b": b_id,
            "minute": m,
            "angle": ang,
            "metres": metres,
            "firm": firm,
            "loud_b": b_meta["loud"],
            "x_prev": math.log(iv_pre),
            "y": math.log(iv_post) - math.log(iv_pre),
            "pre_step": pre_step,
            "x_prev2": math.log(iv_m2) if (iv_m2 is not None and iv_m2 > 0.0) else None,
        }, "ok"

    # Build buzz pair-minutes (deduplicating multiple buzzes by same A in same minute m)
    buzz_events_dedup = {}
    for r in dedup_flagged:
        rec = r["recorder"]
        recording = r["buzz"].split("_")[1]
        a_id = r["whale_number"]
        m = int(float(r["second_in_recording"]) // 60)
        key = (rec, recording, a_id, m)
        is_firm = r["firm"] == "yes"
        if key not in buzz_events_dedup:
            buzz_events_dedup[key] = is_firm
        else:
            buzz_events_dedup[key] = buzz_events_dedup[key] or is_firm

    buzz_rows = []
    exclusions = collections.Counter()
    for (rec, recording, a_id, m), is_firm in sorted(buzz_events_dedup.items()):
        rec_whales = sorted(mins_by_rec_file[rec].get(recording, {}).keys(), key=int)
        for b_id in rec_whales:
            if b_id == a_id:
                continue
            b_buzz_mins = whale_flagged_mins.get((rec, recording, b_id), set())
            if any((m + dm) in b_buzz_mins for dm in (-1, 0, 1)):
                exclusions["recipient_buzzed_adj"] += 1
                continue
            row, status = build_pair_row(rec, recording, a_id, b_id, m, firm=is_firm)
            if row is not None:
                buzz_rows.append(row)
            else:
                exclusions[status] += 1

    active_recorders = sorted({r["recorder"] for r in buzz_rows})

    # Build rejected-candidate (NN) pair-minutes (PL2)
    nn_events_dedup = set()
    for r in rejected_nn_rows:
        rec = r["recorder"]
        if rec not in active_recorders:
            continue
        recording = r["buzz"].split("_")[1]
        a_id = r["whale_number"]
        m = int(float(r["second_in_recording"]) // 60)
        flagged_ms = any_flagged_rec_min.get((rec, recording), set())
        if any((m + dm) in flagged_ms for dm in (-1, 0, 1)):
            continue
        nn_events_dedup.add((rec, recording, a_id, m))

    nn_rows = []
    for rec, recording, a_id, m in sorted(nn_events_dedup):
        rec_whales = sorted(mins_by_rec_file[rec].get(recording, {}).keys(), key=int)
        for b_id in rec_whales:
            if b_id == a_id:
                continue
            row, _ = build_pair_row(rec, recording, a_id, b_id, m, firm=False)
            if row is not None:
                nn_rows.append(row)

    # Build matched calm pair-minutes on active_recorders
    calm_rows = []
    for rec in active_recorders:
        by_file = mins_by_rec_file[rec]
        for recording, w_map in sorted(by_file.items()):
            if len(w_map) < 2:
                continue
            day = recording[:8]
            if day_kind.get((rec, day), "") == "other":
                continue
            fit = rec_fit.get((rec, recording))
            if fit is None or fit < MIN_FIT:
                continue
            flagged_ms = any_flagged_rec_min.get((rec, recording), set())
            # Collect all minutes where >= 2 whales are present
            w_by_m = collections.defaultdict(list)
            for wid, m_dict in w_map.items():
                for m in m_dict:
                    w_by_m[m].append(wid)
            for m, wids in sorted(w_by_m.items()):
                if len(wids) < 2:
                    continue
                if any((m + dm) in flagged_ms for dm in (-1, 0, 1)):
                    continue
                wids_sorted = sorted(wids, key=int)
                for a_id in wids_sorted:
                    for b_id in wids_sorted:
                        if a_id == b_id:
                            continue
                        row, _ = build_pair_row(rec, recording, a_id, b_id, m, firm=False)
                        if row is not None:
                            calm_rows.append(row)

    meta = {
        "buzzes_csv_sha256": buzz_sha,
        "days_csv_sha256": days_sha,
        "wm_tables_manifest_sha256": manifest_hash.hexdigest(),
        "cand_recorders": cand_recorders,
        "active_recorders": active_recorders,
        "n_flagged_sounds_in_wm": len(dedup_flagged),
        "n_flagged_events_dedup": len(buzz_events_dedup),
        "exclusions": dict(sorted(exclusions.items())),
    }
    return buzz_rows, calm_rows, nn_rows, meta


def run_planted_power(calm_rows, calm_res, buzz_rows, deltas=(0.0, -0.03, -0.05, -0.08, -0.10)):
    """Calibrate false-alarm rate and detection power on the exact date structure using calm residuals."""
    # Group calm residuals by (date, recorder)
    calm_by_d_rec = collections.defaultdict(list)
    for r, res in zip(calm_rows, calm_res):
        calm_by_d_rec[(r["date"], r["recorder"])].append(res)

    # Observed per-(date, recorder) buzz counts
    buzz_cnt_d_rec = collections.Counter((r["date"], r["recorder"]) for r in buzz_rows)
    # Matchable slots: dates with enough calm rows in same (date, recorder), else sample from same recorder
    calm_by_rec = collections.defaultdict(list)
    for r, res in zip(calm_rows, calm_res):
        calm_by_rec[r["recorder"]].append(res)

    rng = random.Random(SEED)
    out = {}
    for delta in deltas:
        hits = 0
        unsupported = 0
        for _ in range(N_PLANT):
            syn_b_d = collections.defaultdict(list)
            syn_c_rec = collections.defaultdict(list)
            syn_b_rec_cnt = collections.Counter()
            for (d, rec), cnt in buzz_cnt_d_rec.items():
                pool = calm_by_d_rec.get((d, rec), [])
                if len(pool) >= cnt:
                    chosen = rng.sample(pool, cnt)
                else:
                    rpool = calm_by_rec[rec]
                    chosen = [rng.choice(rpool) for _ in range(cnt)]
                syn_b_d[d].extend(v + delta for v in chosen)
                syn_b_rec_cnt[rec] += cnt
            # Calm background mean per recorder (fixed from full calm_rows for speed)
            rec_cm = {rec: sum(v) / len(v) for rec, v in calm_by_rec.items()}
            n_b = sum(syn_b_rec_cnt.values())
            if n_b == 0:
                unsupported += 1
                continue
            # Compute P1 and date-level sign-flip p-value + date-bootstrap CI
            # Date totals relative to recorder calm mean
            d_list = sorted(syn_b_d.keys())
            d_excess = []
            d_counts = []
            for d in d_list:
                # Approximate recorder calm mean for date d (exact since each date's buzzes are matched to its recorders)
                vals = syn_b_d[d]
                # subtract weighted recorder calm mean for this date
                recs_d = [(rec, cnt) for (dd, rec), cnt in buzz_cnt_d_rec.items() if dd == d]
                cm_sum = sum(cnt * rec_cm[rec] for rec, cnt in recs_d)
                d_excess.append(sum(vals) - cm_sum)
                d_counts.append(len(vals))
            p1 = sum(d_excess) / n_b
            # Sign-flip p-value
            ge = 0
            for _ in range(N_PLANT_INNER):
                tot = 0.0
                for sv in d_excess:
                    tot += sv if rng.getrandbits(1) else -sv
                if abs(tot / n_b) >= abs(p1) - 1e-15:
                    ge += 1
            p_sf = (ge + 1) / (N_PLANT_INNER + 1)
            # Bootstrap CI over buzz dates
            boots = []
            nd = len(d_list)
            for _ in range(N_PLANT_INNER):
                se = 0.0
                sc = 0
                for _ in range(nd):
                    idx = rng.randrange(nd)
                    se += d_excess[idx]
                    sc += d_counts[idx]
                if sc > 0:
                    boots.append(se / sc)
            boots.sort()
            lo = boots[int(0.025 * (len(boots) - 1))]
            hi = boots[int(0.975 * (len(boots) - 1))]
            ci_excl_0 = (lo > 0.0) or (hi < 0.0)
            if abs(p1) >= 0.03 and ci_excl_0 and p_sf < 0.05:
                hits += 1
        out[f"{delta:+.2f}"] = {
            "delta_log_ici": delta,
            "hits": hits,
            "trials": N_PLANT,
            "rate": hits / N_PLANT,
            "unsupported": unsupported,
        }
    return out


def main():
    buzz_rows, calm_rows, nn_rows, meta = load_data()
    base_feat = lambda r: (1.0, r["x_prev"], float(r["minute"]))

    # Primary LODO
    calm_res, buzz_res = fit_lodo_residuals(calm_rows, buzz_rows, base_feat, "y")
    primary = compute_stats(calm_rows, calm_res, buzz_rows, buzz_res)

    # Pre-buzz placebo PL1: Y_pre = ln(ICI_{m-1}) - ln(ICI_{m-2}), baseline = 1 + ln(ICI_{m-2}) + m
    calm_pre = [r for r in calm_rows if r["pre_step"] is not None]
    buzz_pre = [r for r in buzz_rows if r["pre_step"] is not None]
    pre_feat = lambda r: (1.0, r["x_prev2"], float(r["minute"]))
    c_pre_res, b_pre_res = fit_lodo_residuals(calm_pre, buzz_pre, pre_feat, "pre_step")
    pl1_pre = compute_stats(calm_pre, c_pre_res, buzz_pre, b_pre_res)

    # Rejected-candidate negative control PL2 (both readers N)
    _, nn_res = fit_lodo_residuals(calm_rows, nn_rows, base_feat, "y")
    pl2_nn = compute_stats(calm_rows, calm_res, nn_rows, nn_res)

    # S1: Prior-step controlled model on subset with valid pre_step
    s1_feat = lambda r: (1.0, r["x_prev"], float(r["minute"]), r["pre_step"])
    c_s1_res, b_s1_res = fit_lodo_residuals(calm_pre, buzz_pre, s1_feat, "y")
    s1_prior_step = compute_stats(calm_pre, c_s1_res, buzz_pre, b_s1_res)

    # Subsets on primary LODO residuals
    def subset_stats(b_pred, c_pred=None):
        b_sub = [(r, res) for r, res in zip(buzz_rows, buzz_res) if b_pred(r)]
        if c_pred is None:
            c_sub = list(zip(calm_rows, calm_res))
        else:
            c_sub = [(r, res) for r, res in zip(calm_rows, calm_res) if c_pred(r)]
        if not b_sub or not c_sub:
            return None
        return compute_stats([x[0] for x in c_sub], [x[1] for x in c_sub], [x[0] for x in b_sub], [x[1] for x in b_sub])

    s2_firm = subset_stats(lambda r: r["firm"])
    s3_sperm = subset_stats(lambda r: r["kind"] == "sperm", lambda r: r["kind"] == "sperm")
    s4_loud = subset_stats(lambda r: r["loud_b"] is not None and r["loud_b"] >= 20.0,
                           lambda r: r["loud_b"] is not None and r["loud_b"] >= 20.0)
    s5_near = subset_stats(lambda r: r["metres"] is not None and r["metres"] <= 1000.0,
                           lambda r: r["metres"] is not None and r["metres"] <= 1000.0)
    s5_far = subset_stats(lambda r: r["metres"] is not None and r["metres"] > 1000.0,
                          lambda r: r["metres"] is not None and r["metres"] > 1000.0)

    # Dominant date & leave-Blake-out
    date_counts = collections.Counter(r["date"] for r in buzz_rows)
    top_date, top_date_n = date_counts.most_common(1)[0]
    s6_no_top_date = subset_stats(lambda r: r["date"] != top_date, lambda r: r["date"] != top_date)
    s6_no_blake = subset_stats(lambda r: not r["recorder"].startswith("BLE"),
                               lambda r: not r["recorder"].startswith("BLE"))

    # Planted-response power check
    planted = run_planted_power(calm_rows, calm_res, buzz_rows)

    # Recorder breakdown
    rec_breakdown = {}
    for rec in meta["active_recorders"]:
        b_r = [res for r, res in zip(buzz_rows, buzz_res) if r["recorder"] == rec]
        c_r = [res for r, res in zip(calm_rows, calm_res) if r["recorder"] == rec]
        rec_breakdown[rec] = {
            "n_buzz": len(b_r),
            "n_calm": len(c_r),
            "mean_buzz_res": sum(b_r) / len(b_r) if b_r else None,
            "mean_calm_res": sum(c_r) / len(c_r) if c_r else None,
            "diff": (sum(b_r) / len(b_r) - sum(c_r) / len(c_r)) if (b_r and c_r) else None,
        }

    # Apply pre-registered decision rule
    p1 = primary["p1"]
    ci_excl_0 = (primary["p1_ci_lo"] > 0.0) or (primary["p1_ci_hi"] < 0.0)
    same_sign_p2 = (primary["p2"] is not None) and ((p1 > 0 and primary["p2"] > 0) or (p1 < 0 and primary["p2"] < 0))
    same_sign_lodo = (s6_no_top_date is not None) and ((p1 > 0 and s6_no_top_date["p1"] > 0) or (p1 < 0 and s6_no_top_date["p1"] < 0))
    beats_pre = (pl1_pre is not None) and (abs(p1) > abs(pl1_pre["p1"]))

    if abs(p1) >= 0.03 and ci_excl_0 and primary["p_signflip_p1"] < 0.05 and same_sign_p2 and same_sign_lodo and beats_pre:
        verdict = "SUPPORTED"
    elif max(abs(primary["p1_ci_lo"]), abs(primary["p1_ci_hi"])) < 0.05 or planted["-0.05"]["rate"] >= 0.80:
        verdict = "NOT_SUPPORTED"
    else:
        verdict = "INCONCLUSIVE"

    # Strip verbose paired_dates_detail from sub-objects except top-level summary
    def clean(obj):
        if obj is None:
            return None
        return {k: v for k, v in obj.items() if k != "paired_dates_detail"}

    results = {
        "verdict": verdict,
        "meta": meta,
        "top_date": {"date": top_date, "n_buzz": top_date_n},
        "primary": clean(primary),
        "pl1_pre_buzz": clean(pl1_pre),
        "pl2_rejected_nn": clean(pl2_nn),
        "s1_prior_step": clean(s1_prior_step),
        "s2_firm": clean(s2_firm),
        "s3_sperm_days": clean(s3_sperm),
        "s4_loud_20db": clean(s4_loud),
        "s5_near_1000m": clean(s5_near),
        "s5_far_1000m": clean(s5_far),
        "s6_leave_top_date": clean(s6_no_top_date),
        "s6_leave_blake": clean(s6_no_blake),
        "rec_breakdown": rec_breakdown,
        "planted_power": planted,
    }

    (OUT_DIR / "results.json").write_text(json.dumps(results, indent=2, sort_keys=True) + "\n", encoding="utf-8")

    lines = [
        f"VERDICT: {verdict}",
        f"buzzes.csv sha256: {meta['buzzes_csv_sha256']}",
        f"days.csv sha256:   {meta['days_csv_sha256']}",
        f"wm manifest sha256:{meta['wm_tables_manifest_sha256']}",
        f"Active recorders ({len(meta['active_recorders'])}): {', '.join(meta['active_recorders'])}",
        f"Flagged sounds in whale-minutes: {meta['n_flagged_sounds_in_wm']} (dedup caller-min events: {meta['n_flagged_events_dedup']})",
        f"Exclusions: {meta['exclusions']}",
        f"Dominant UTC date: {top_date} ({top_date_n} buzz pair-minutes)",
        "",
        "=== PRIMARY (LODO baseline: 1 + ln(ICI_{m-1}) + minute) ===",
        f"Buzz pair-minutes: {primary['n_buzz']} across {primary['n_buzz_dates']} UTC dates",
        f"Calm pair-minutes: {primary['n_calm']} across {primary['n_calm_dates']} UTC dates",
        f"Paired UTC dates:  {primary['n_paired_dates']} (pos={primary['n_pos_paired_dates']}, neg={primary['n_neg_paired_dates']})",
        f"P1 (recorder-stratified): {primary['p1']:+.6f} (95% CI [{primary['p1_ci_lo']:+.6f}, {primary['p1_ci_hi']:+.6f}]), signflip p={primary['p_signflip_p1']:.4f}",
        f"P2 (equal-date contrast): {primary['p2']:+.6f} (95% CI [{primary['p2_ci_lo']:+.6f}, {primary['p2_ci_hi']:+.6f}]), signflip p={primary['p_signflip_p2']:.4f}",
        "",
        "=== PLACEBOS & SENSITIVITIES ===",
    ]
    for label, obj in [
        ("PL1 pre-buzz (m-2 -> m-1)", pl1_pre),
        ("PL2 rejected NN candidates", pl2_nn),
        ("S1 prior-step controlled", s1_prior_step),
        ("S2 firm buzzes only", s2_firm),
        ("S3 kind=='sperm' days only", s3_sperm),
        ("S4 loud_B >= 20 dB", s4_loud),
        ("S5 near <= 1000 m", s5_near),
        ("S5 far > 1000 m", s5_far),
        (f"S6 leave top date ({top_date})", s6_no_top_date),
        ("S6 leave Blake Escarpment", s6_no_blake),
    ]:
        if obj is None:
            lines.append(f"  {label}: None (insufficient data)")
        else:
            lines.append(
                f"  {label}: n_buzz={obj['n_buzz']} ({obj['n_buzz_dates']}d), "
                f"P1={obj['p1']:+.6f} [{obj['p1_ci_lo']:+.6f}, {obj['p1_ci_hi']:+.6f}] p={obj['p_signflip_p1']:.4f}"
            )
    lines.append("")
    lines.append("=== RECORDER BREAKDOWN ===")
    for rec, info in rec_breakdown.items():
        diff_s = f"{info['diff']:+.6f}" if info["diff"] is not None else "n/a"
        lines.append(f"  {rec}: n_buzz={info['n_buzz']}, n_calm={info['n_calm']}, diff={diff_s}")
    lines.append("")
    lines.append("=== PLANTED POWER CALIBRATION ===")
    for k, v in planted.items():
        lines.append(f"  delta={k}: {v['hits']}/{v['trials']} ({100*v['rate']:.1f}%), unsupported={v['unsupported']}")

    out_text = "\n".join(lines) + "\n"
    (OUT_DIR / "output.txt").write_text(out_text, encoding="utf-8")
    print(out_text, end="")


if __name__ == "__main__":
    main()
