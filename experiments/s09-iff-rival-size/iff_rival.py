"""S09 biometric size ('Svoj/Chujoj' / IFF) rival-size yielding & asymmetric pace/level test.

Uses T-2686 (experiments/who-clicks/) published click-train tables strictly offline.
No raw audio downloaded.

Usage (dev check):
  python3 -I experiments/s09-iff-rival-size/iff_rival.py \\
    --table experiments/who-clicks/development.csv.gz \\
    --sha256 18661e7bd12f0519d07f74715268b7555aefb6eaf0a57e9053c1c54e29e211f5 \\
    --out-dir /tmp/iff_dev_check

Usage (Test 38 nights, after plan commit):
  python3 -I experiments/s09-iff-rival-size/iff_rival.py \\
    --table experiments/who-clicks/voices.csv.gz \\
    --sha256 eee7e74a960096c22a32f81af5fb56680d6ae0109124bdc7fffd4a87972603e1 \\
    --delays experiments/who-clicks/delays.csv.gz \\
    --delays-sha256 c2cb408aabd400d45a7f40fc2efa1b7e4077dbd31c380b0313b0c78a3f4eddf5 \\
    --out-dir experiments/s09-iff-rival-size/results
"""
import argparse
import csv
import gzip
import hashlib
import json
from collections import defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path

import numpy as np

NAMES = ["A1", "A2", "A3", "C", "B1", "B2", "B3"]
CLEAR_Q = 2.0
CLEAR_V = 5.75
ECHO_SHARE = 0.30
VISIT_GAP_S = 2700       # 45 min (T-2686 Rule 19)
VISIT_TOL_MS = 0.12      # ms (T-2686 Rule 19)
VISIT_MIN_READS = 4      # T-2686 Rule 19
CENS_END_REL = 7 * 3600 + 15 * 60   # 03:15 UTC = 7h15m after 20:00 UTC (T-2686 Rule 21)
MIN_DV = 0.30            # ms (~0.6-0.9 m body length difference)
STRICT_DV = 0.50         # ms sensitivity
SEP_DEG = 5.0            # deg bearing separation for same-group pairs
SPLIT_SAME_MS = 1.5      # ms (T-2686 split.py)
SPLIT_MIN_AGREE = 3      # >=3 agreeing hydrophones -> drop possible split-track pair
RESIDENT_LAG_S = 600     # 10 min established resident (Arm 3)
DID_MIN_MINS = 2         # >=2 overlap mins & >=2 solo mins per whale (Arm 2)
LOUD_MATCH_DB = 3.0      # equally loud sensitivity (T-2686 parts.py)
N_PERM = 10000
N_BOOT = 4000
N_PWR = 2000
SEED = 20261226


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def ang_diff(a, b):
    return abs((a - b + 180.0) % 360.0 - 180.0)


def load_rows_and_delays(table_path, delays_path=None):
    with gzip.open(table_path, "rt", newline="") as f:
        rows = list(csv.DictReader(f))
    delays = None
    if delays_path is not None:
        with gzip.open(delays_path, "rt", newline="") as f:
            drows = list(csv.DictReader(f))
        assert len(drows) == len(rows), (len(drows), len(rows))
        delays = []
        for r, d in zip(rows, drows):
            assert int(round(float(d["time"]))) == int(round(float(r["time"])))
            assert d["site"] == r["site"]
            assert abs(float(d["way"]) - float(r["way"])) < 1e-2
            delays.append(np.array([float(d[k]) if d[k] != "" else np.nan for k in NAMES], float))
    return rows, delays


def split_agree_count(d1, d2):
    d = d1 - d2
    d = np.sort(d[np.isfinite(d)])
    if len(d) == 0:
        return 0
    return int((np.searchsorted(d, d + SPLIT_SAME_MS, "right") - np.arange(len(d))).max())


def build_visits(rows, delays=None):
    by_ns = defaultdict(list)
    for idx, r in enumerate(rows):
        if float(r["share"]) >= ECHO_SHARE:
            continue
        if float(r["quality"]) < CLEAR_Q or float(r["voice"]) <= CLEAR_V:
            continue
        t = int(round(float(r["time"])))
        dt = datetime.fromtimestamp(t, tz=timezone.utc)
        nt = (dt - timedelta(hours=12)).strftime("%Y-%m-%d")
        t_rel = ((dt.hour - 20) % 24) * 3600 + dt.minute * 60 + dt.second
        by_ns[(nt, r["site"])].append((
            t, t_rel, float(r["voice"]), float(r["way"]),
            float(r["gap"]), float(r["level"]),
            delays[idx] if delays is not None else None,
        ))

    visits = []
    for (nt, site), rs in sorted(by_ns.items()):
        rs.sort(key=lambda x: (x[0], x[2]))
        open_v = []
        for rec in rs:
            t, t_rel, v = rec[0], rec[1], rec[2]
            cands = []
            for vi, vis in enumerate(open_v):
                if t - vis[-1][0] <= VISIT_GAP_S:
                    med9 = float(np.median([x[2] for x in vis[-9:]]))
                    diff = abs(v - med9)
                    if diff <= VISIT_TOL_MS:
                        cands.append((diff, vi))
            if cands:
                cands.sort()
                vi = cands[0][1]
                if open_v[vi][-1][0] == t:
                    continue
                open_v[vi].append(rec)
            else:
                open_v.append([rec])
        for vis in open_v:
            if len(vis) >= VISIT_MIN_READS:
                t0_rel, t1_rel = vis[0][1], vis[-1][1]
                visits.append({
                    "night": nt,
                    "site": site,
                    "v_med": float(np.median([x[2] for x in vis])),
                    "lev_med": float(np.median([x[5] for x in vis])),
                    "gap_med": float(np.median([x[4] for x in vis])),
                    "t0": t0_rel,
                    "t1": t1_rel,
                    "cens_end": t1_rel >= CENS_END_REL,
                    "n_reads": len(vis),
                    "by_rel": {x[1]: x for x in vis},
                })
    return visits


def pair_records(visits, dv_min=MIN_DV, check_sep=True, check_split=True, same_group=True):
    """Build all unequal-size overlapping encounter pairs."""
    yield_recs, did_recs, terr_recs = [], [], []
    n_split_dropped = 0
    if same_group:
        buckets = defaultdict(list)
        for v in visits:
            buckets[(v["night"], v["site"])].append(v)
        iter_pairs = [
            (vs[i], vs[j])
            for vs in buckets.values()
            for i in range(len(vs))
            for j in range(i + 1, len(vs))
        ]
    else:
        by_n = defaultdict(list)
        for v in visits:
            by_n[v["night"]].append(v)
        iter_pairs = [
            (a, b)
            for vs in by_n.values()
            for a in vs if a["site"] == "A"
            for b in vs if b["site"] == "B"
        ]

    for a, b in iter_pairs:
        dv = abs(a["v_med"] - b["v_med"])
        if dv < dv_min:
            continue
        shared = sorted(set(a["by_rel"]) & set(b["by_rel"]))
        if not shared:
            continue
        if check_sep and same_group:
            if not any(ang_diff(a["by_rel"][t][3], b["by_rel"][t][3]) >= SEP_DEG for t in shared):
                continue
        if check_split and same_group:
            is_split = False
            for t in shared:
                d1, d2 = a["by_rel"][t][6], b["by_rel"][t][6]
                if d1 is not None and d2 is not None and split_agree_count(d1, d2) >= SPLIT_MIN_AGREE:
                    is_split = True
                    break
            if is_split:
                n_split_dropped += 1
                continue

        big, sml = (a, b) if a["v_med"] > b["v_med"] else (b, a)
        t_ov0 = shared[0]
        dlev = abs(big["lev_med"] - sml["lev_med"])

        # Arm 1: Yielding (uncensored ends, no exact tie)
        if not (big["cens_end"] or sml["cens_end"]) and big["t1"] != sml["t1"]:
            rem_b = (big["t1"] - t_ov0) / 60.0
            rem_s = (sml["t1"] - t_ov0) / 60.0
            sf = 1 if sml["t1"] < big["t1"] else 0
            yield_recs.append({
                "night": big["night"], "site": big["site"],
                "v_big": round(big["v_med"], 3), "v_small": round(sml["v_med"], 3),
                "dv_ms": round(dv, 3), "dlev_db": round(dlev, 2),
                "t_ov0": t_ov0, "rem_big_min": round(rem_b, 1), "rem_small_min": round(rem_s, 1),
                "small_first": sf, "n_shared": len(shared),
            })
            # Arm 3: Territorial resident (>=10 min established earlier)
            if abs(a["t0"] - b["t0"]) >= RESIDENT_LAG_S:
                res, intr = (a, b) if a["t0"] < b["t0"] else (b, a)
                ilf = 1 if intr["t1"] < res["t1"] else 0
                terr_recs.append({
                    "night": res["night"], "site": res["site"],
                    "res_is_big": 1 if res["v_med"] > intr["v_med"] else 0,
                    "intr_first": ilf,
                })

        # Arm 2: Overlap-vs-Solo DiD (same-group only)
        if same_group:
            ov_set = set(shared)
            b_ov = [big["by_rel"][t] for t in shared]
            s_ov = [sml["by_rel"][t] for t in shared]
            b_so = [x for t, x in big["by_rel"].items() if t not in ov_set]
            s_so = [x for t, x in sml["by_rel"].items() if t not in ov_set]
            if len(b_ov) >= DID_MIN_MINS and len(s_ov) >= DID_MIN_MINS and len(b_so) >= DID_MIN_MINS and len(s_so) >= DID_MIN_MINS:
                dg_s = float(np.median([x[4] for x in s_ov]) - np.median([x[4] for x in s_so]))
                dg_b = float(np.median([x[4] for x in b_ov]) - np.median([x[4] for x in b_so]))
                dl_s = float(np.median([x[5] for x in s_ov]) - np.median([x[5] for x in s_so]))
                dl_b = float(np.median([x[5] for x in b_ov]) - np.median([x[5] for x in b_so]))
                did_recs.append({
                    "night": big["night"], "site": big["site"],
                    "v_big": round(big["v_med"], 3), "v_small": round(sml["v_med"], 3),
                    "dv_ms": round(dv, 3), "dlev_db": round(dlev, 2),
                    "n_ov": len(shared), "n_solo_big": len(b_so), "n_solo_small": len(s_so),
                    "did_gap": round(dg_s - dg_b, 5), "did_lev": round(dl_s - dl_b, 4),
                    "dg_small": round(dg_s, 5), "dg_big": round(dg_b, 5),
                    "dl_small": round(dl_s, 4), "dl_big": round(dl_b, 4),
                })

    return yield_recs, did_recs, terr_recs, n_split_dropped


def night_boot_ci(recs, key, rng, reps=N_BOOT):
    by_n = defaultdict(list)
    for r in recs:
        by_n[r["night"]].append(float(r[key]))
    keys = sorted(by_n)
    if len(keys) < 3:
        return None
    arrs = [by_n[k] for k in keys]
    vals = []
    for _ in range(reps):
        pick = rng.integers(0, len(keys), size=len(keys))
        samp = [v for i in pick for v in arrs[i]]
        if samp:
            vals.append(sum(samp) / len(samp))
    return [round(float(np.percentile(vals, 2.5)), 4), round(float(np.percentile(vals, 97.5)), 4)]


def night_lono(recs, key):
    nights = sorted({r["night"] for r in recs})
    out = {}
    for nt in nights:
        vals = [float(r[key]) for r in recs if r["night"] != nt]
        out[nt] = float(np.mean(vals)) if vals else float("nan")
    return out


def perm_visit_nights(visits, rng, dv_min=MIN_DV):
    """Exact visit-night permutation within each site (no bearing check needed across permuted nights)."""
    # Pre-index per site for fast evaluation!
    sites = {}
    for site in ("A", "B"):
        sv = [v for v in visits if v["site"] == site]
        # Store compact tuples: (t0, t1, v_med, cens_end, set_of_rel_mins)
        sites[site] = (
            [v["night"] for v in sv],
            [(v["t0"], v["t1"], v["v_med"], v["cens_end"], frozenset(v["by_rel"].keys())) for v in sv],
        )
    null_sf, null_il, null_int = [], [], []
    for _ in range(N_PERM):
        sf_n, sf_k = 0, 0
        il_n, il_k = 0, 0
        br_n, br_k = 0, 0
        sr_n, sr_k = 0, 0
        for site in ("A", "B"):
            nts, items = sites[site]
            if len(nts) < 2:
                continue
            perm = rng.permutation(nts)
            by_nt = defaultdict(list)
            for pn, it in zip(perm, items):
                by_nt[pn].append(it)
            for vs in by_nt.values():
                nv = len(vs)
                for i in range(nv):
                    t0a, t1a, va, ca, sa = vs[i]
                    if ca:
                        continue
                    for j in range(i + 1, nv):
                        t0b, t1b, vb, cb, sb = vs[j]
                        if cb or t1a == t1b:
                            continue
                        if abs(va - vb) < dv_min:
                            continue
                        if sa.isdisjoint(sb):
                            continue
                        sf_n += 1
                        big_first = (va > vb and t1b < t1a) or (vb > va and t1a < t1b)
                        if big_first:
                            sf_k += 1
                        if abs(t0a - t0b) >= RESIDENT_LAG_S:
                            il_n += 1
                            res_is_a = t0a < t0b
                            if (res_is_a and t1b < t1a) or ((not res_is_a) and t1a < t1b):
                                il_k += 1
                            res_is_big = (res_is_a and va > vb) or ((not res_is_a) and vb > va)
                            intr_left = (res_is_a and t1b < t1a) or ((not res_is_a) and t1a < t1b)
                            if res_is_big:
                                br_n += 1
                                br_k += int(intr_left)
                            else:
                                sr_n += 1
                                sr_k += int(intr_left)
        if sf_n > 0:
            null_sf.append(sf_k / sf_n)
        if il_n > 0:
            null_il.append(il_k / il_n)
        if br_n > 0 and sr_n > 0:
            null_int.append(br_k / br_n - sr_k / sr_n)
    return np.array(null_sf), np.array(null_il), np.array(null_int)


def sign_flip_p(vals, rng, reps=N_PERM):
    arr = np.asarray(vals, float)
    if len(arr) < 3:
        return float("nan")
    obs = abs(float(arr.mean()))
    signs = rng.choice([-1.0, 1.0], size=(reps, len(arr)))
    null_abs = np.abs((signs * arr[None, :]).mean(axis=1))
    return float((1 + np.sum(null_abs >= obs)) / (1 + reps))


def write_csv(path, rows):
    if not rows:
        path.write_text("")
        return
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--table", required=True)
    ap.add_argument("--sha256", required=True)
    ap.add_argument("--delays", default=None)
    ap.add_argument("--delays-sha256", default=None)
    ap.add_argument("--out-dir", required=True)
    args = ap.parse_args()

    got_sha = sha256_file(args.table)
    assert got_sha == args.sha256, f"table SHA mismatch: {got_sha} != {args.sha256}"
    if args.delays is not None:
        got_d = sha256_file(args.delays)
        assert got_d == args.delays_sha256, f"delays SHA mismatch: {got_d} != {args.delays_sha256}"

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    rows, delays = load_rows_and_delays(args.table, args.delays)
    visits = build_visits(rows, delays)
    y_recs, d_recs, t_recs, n_split = pair_records(visits, MIN_DV, check_sep=True, check_split=True, same_group=True)
    y_ab, _, t_ab, _ = pair_records(visits, MIN_DV, check_sep=False, check_split=False, same_group=False)
    y_strict, _, _, _ = pair_records(visits, STRICT_DV, check_sep=True, check_split=True, same_group=True)
    y_loud = [r for r in y_recs if r["dlev_db"] <= LOUD_MATCH_DB]

    write_csv(out_dir / "yield_pairs.csv", y_recs)
    write_csv(out_dir / "did_pairs.csv", d_recs)

    rng = np.random.default_rng(SEED)
    null_sf, null_il, null_int = perm_visit_nights(visits, rng, MIN_DV)

    # Arm 1 stats
    p_obs = float(np.mean([r["small_first"] for r in y_recs])) if y_recs else float("nan")
    p_null = float(null_sf.mean()) if len(null_sf) else float("nan")
    delta_y = p_obs - p_null
    p_perm_1s = float((1 + np.sum(null_sf >= p_obs)) / (1 + len(null_sf))) if len(null_sf) else float("nan")
    p_perm_2s = float((1 + np.sum(np.abs(null_sf - p_null) >= abs(p_obs - p_null))) / (1 + len(null_sf))) if len(null_sf) else float("nan")
    ci_p = night_boot_ci(y_recs, "small_first", rng)
    ci_delta = [round(ci_p[0] - p_null, 4), round(ci_p[1] - p_null, 4)] if ci_p else None
    lono_p = night_lono(y_recs, "small_first")
    lono_delta = {k: round(v - p_null, 4) for k, v in lono_p.items() if np.isfinite(v)}
    min_lono_delta = min(lono_delta.values()) if lono_delta else float("nan")
    p_ab = float(np.mean([r["small_first"] for r in y_ab])) if y_ab else float("nan")
    rem_diff_med = float(np.median([r["rem_big_min"] - r["rem_small_min"] for r in y_recs])) if y_recs else float("nan")
    nights_y = sorted({r["night"] for r in y_recs})

    # Arm 1 power
    pwr_y = {}
    if y_recs and np.isfinite(p_null):
        n1 = len(y_recs)
        for dp in (0, 10, 15, 20):
            p1 = min(0.99, p_null + dp / 100.0)
            ks = rng.binomial(n1, p1, size=N_PWR)
            zs = (ks / n1 - p_null) / np.sqrt(p_null * (1.0 - p_null) / n1)
            hits = (zs > 1.645) if dp > 0 else (np.abs(zs) > 1.96)
            pwr_y[f"+{dp}pp"] = round(float(hits.mean() * 100.0), 1)

    # Arm 2 stats
    dg_vals = np.array([r["did_gap"] for r in d_recs], float)
    dl_vals = np.array([r["did_lev"] for r in d_recs], float)
    mean_dg = float(dg_vals.mean()) if len(dg_vals) else float("nan")
    mean_dl = float(dl_vals.mean()) if len(dl_vals) else float("nan")
    sd_dg = float(dg_vals.std(ddof=1)) if len(dg_vals) > 1 else float("nan")
    sd_dl = float(dl_vals.std(ddof=1)) if len(dl_vals) > 1 else float("nan")
    ci_dg = night_boot_ci(d_recs, "did_gap", rng)
    ci_dl = night_boot_ci(d_recs, "did_lev", rng)
    p_dg = sign_flip_p(dg_vals, rng)
    p_dl = sign_flip_p(dl_vals, rng)
    lono_dg = night_lono(d_recs, "did_gap")
    lono_dl = night_lono(d_recs, "did_lev")
    nights_d = sorted({r["night"] for r in d_recs})
    pwr_dg, pwr_dl = {}, {}
    if len(d_recs) >= 5:
        n2 = len(d_recs)
        for eff in (0.0, 0.05, 0.08, 0.10):
            zs = rng.normal(eff, sd_dg, size=(N_PWR, n2)).mean(axis=1) / (sd_dg / np.sqrt(n2))
            pwr_dg[f"{eff:.2f}s"] = round(float((np.abs(zs) > 1.96).mean() * 100.0), 1)
        for eff in (0.0, -1.0, -1.5, -2.0):
            zs = rng.normal(eff, sd_dl, size=(N_PWR, n2)).mean(axis=1) / (sd_dl / np.sqrt(n2))
            pwr_dl[f"{eff:.1f}dB"] = round(float((np.abs(zs) > 1.96).mean() * 100.0), 1)

    # Arm 3 stats
    il_obs = float(np.mean([r["intr_first"] for r in t_recs])) if t_recs else float("nan")
    il_null = float(null_il.mean()) if len(null_il) else float("nan")
    il_p1s = float((1 + np.sum(null_il >= il_obs)) / (1 + len(null_il))) if len(null_il) else float("nan")
    il_ab = float(np.mean([r["intr_first"] for r in t_ab])) if t_ab else float("nan")
    br = [r["intr_first"] for r in t_recs if r["res_is_big"] == 1]
    sr = [r["intr_first"] for r in t_recs if r["res_is_big"] == 0]
    d_int = (float(np.mean(br)) - float(np.mean(sr))) if (br and sr) else float("nan")
    p_int = float((1 + np.sum(null_int >= d_int)) / (1 + len(null_int))) if (len(null_int) and np.isfinite(d_int)) else float("nan")

    # Night breakdown CSV
    all_nights = sorted(set(nights_y) | set(nights_d))
    nt_rows = []
    for nt in all_nights:
        ny = [r for r in y_recs if r["night"] == nt]
        nd = [r for r in d_recs if r["night"] == nt]
        nt_rows.append({
            "night": nt,
            "n_yield": len(ny),
            "p_small_first": round(float(np.mean([r["small_first"] for r in ny])), 4) if ny else "",
            "lono_delta_yield": lono_delta.get(nt, ""),
            "n_did": len(nd),
            "did_gap": round(float(np.mean([r["did_gap"] for r in nd])), 5) if nd else "",
            "did_lev": round(float(np.mean([r["did_lev"] for r in nd])), 4) if nd else "",
        })
    write_csv(out_dir / "nights.csv", nt_rows)

    # Gates & Verdicts
    a1_sup = bool(len(y_recs) >= 60 and len(nights_y) >= 8 and pwr_y.get("+15pp", 0.0) >= 80.0)
    a1_pass = bool(
        a1_sup and delta_y > 0 and p_perm_1s < 0.05
        and ci_delta is not None and ci_delta[0] > 0
        and min_lono_delta > 0
        and (not np.isfinite(p_ab) or p_obs > p_ab)
    )
    v_a1 = "INCONCLUSIVE (underpowered)" if not a1_sup else ("PASSED" if a1_pass else "FAILED (well-powered null)")

    a2_sup = bool(len(d_recs) >= 60 and len(nights_d) >= 8 and pwr_dg.get("0.08s", 0.0) >= 80.0 and pwr_dl.get("-1.5dB", 0.0) >= 80.0)
    a2_dg_pass = bool(a2_sup and p_dg < 0.05 and ci_dg is not None and (ci_dg[0] > 0 or ci_dg[1] < 0) and all(np.sign(v) == np.sign(mean_dg) for v in lono_dg.values() if np.isfinite(v)))
    a2_dl_pass = bool(a2_sup and p_dl < 0.05 and ci_dl is not None and (ci_dl[0] > 0 or ci_dl[1] < 0) and all(np.sign(v) == np.sign(mean_dl) for v in lono_dl.values() if np.isfinite(v)))
    v_a2 = "INCONCLUSIVE (underpowered)" if not a2_sup else ("PASSED" if (a2_dg_pass or a2_dl_pass) else "FAILED (well-powered null)")

    summary = {
        "table_sha256": got_sha,
        "n_rows": len(rows),
        "n_visits": len(visits),
        "n_split_pairs_dropped": n_split,
        "arm1_yield": {
            "verdict": v_a1,
            "support_ok": a1_sup,
            "n_pairs": len(y_recs),
            "n_nights": len(nights_y),
            "p_obs": round(p_obs, 4) if np.isfinite(p_obs) else None,
            "p_perm_null": round(p_null, 4) if np.isfinite(p_null) else None,
            "delta_yield": round(delta_y, 4) if np.isfinite(delta_y) else None,
            "ci95_p_obs": ci_p,
            "ci95_delta": ci_delta,
            "p_perm_1s": round(p_perm_1s, 4) if np.isfinite(p_perm_1s) else None,
            "p_perm_2s": round(p_perm_2s, 4) if np.isfinite(p_perm_2s) else None,
            "min_lono_delta": round(min_lono_delta, 4) if np.isfinite(min_lono_delta) else None,
            "p_across_group_ab": round(p_ab, 4) if np.isfinite(p_ab) else None,
            "n_across_group_ab": len(y_ab),
            "rem_big_minus_small_med_min": round(rem_diff_med, 1) if np.isfinite(rem_diff_med) else None,
            "loud_matched_n": len(y_loud),
            "loud_matched_p": round(float(np.mean([r["small_first"] for r in y_loud])), 4) if y_loud else None,
            "strict_dv05_n": len(y_strict),
            "strict_dv05_p": round(float(np.mean([r["small_first"] for r in y_strict])), 4) if y_strict else None,
            "power": pwr_y,
        },
        "arm2_did": {
            "verdict": v_a2,
            "support_ok": a2_sup,
            "n_pairs": len(d_recs),
            "n_nights": len(nights_d),
            "did_gap_s": round(mean_dg, 5) if np.isfinite(mean_dg) else None,
            "sd_did_gap_s": round(sd_dg, 5) if np.isfinite(sd_dg) else None,
            "ci95_did_gap": ci_dg,
            "p_sign_gap": round(p_dg, 4) if np.isfinite(p_dg) else None,
            "gap_pass": a2_dg_pass,
            "did_lev_db": round(mean_dl, 4) if np.isfinite(mean_dl) else None,
            "sd_did_lev_db": round(sd_dl, 4) if np.isfinite(sd_dl) else None,
            "ci95_did_lev": ci_dl,
            "p_sign_lev": round(p_dl, 4) if np.isfinite(p_dl) else None,
            "lev_pass": a2_dl_pass,
            "power_gap": pwr_dg,
            "power_lev": pwr_dl,
        },
        "arm3_territorial": {
            "n_pairs": len(t_recs),
            "p_intruder_first": round(il_obs, 4) if np.isfinite(il_obs) else None,
            "p_perm_null": round(il_null, 4) if np.isfinite(il_null) else None,
            "p_perm_1s": round(il_p1s, 4) if np.isfinite(il_p1s) else None,
            "p_across_group_ab": round(il_ab, 4) if np.isfinite(il_ab) else None,
            "n_across_group_ab": len(t_ab),
            "big_res_n": len(br),
            "big_res_p": round(float(np.mean(br)), 4) if br else None,
            "small_res_n": len(sr),
            "small_res_p": round(float(np.mean(sr)), 4) if sr else None,
            "delta_interact": round(d_int, 4) if np.isfinite(d_int) else None,
            "p_interact_1s": round(p_int, 4) if np.isfinite(p_int) else None,
        },
    }
    (out_dir / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
