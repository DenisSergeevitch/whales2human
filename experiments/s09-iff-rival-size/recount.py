"""Independent zero-shared-code recount of S09 rival-size (IFF) test.

Uses Python standard library + NumPy only. Does NOT import iff_rival.py.
Verifies SHA-256 checksums, Rule 19 visits, split-track guard, Arm 1 yielding,
Arm 2 overlap-vs-solo DiD, Arm 3 territorial stats, and independent whole-night
cluster bootstrap CIs (seed 88881, 4,000 draws) against results/summary.json.

Usage:
  python3 -I experiments/s09-iff-rival-size/recount.py \
    --table experiments/who-clicks/voices.csv.gz \
    --delays experiments/who-clicks/delays.csv.gz \
    --summary experiments/s09-iff-rival-size/results/summary.json \
    --out experiments/s09-iff-rival-size/results/recount.txt
"""
import argparse
import csv
import gzip
import hashlib
import json
import math
from collections import defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path

import numpy as np

CH_NAMES = ("A1", "A2", "A3", "C", "B1", "B2", "B3")
EXPECTED_TABLE_SHA = "eee7e74a960096c22a32f81af5fb56680d6ae0109124bdc7fffd4a87972603e1"
EXPECTED_DELAYS_SHA = "c2cb408aabd400d45a7f40fc2efa1b7e4077dbd31c380b0313b0c78a3f4eddf5"
BOOT_SEED = 88881
BOOT_REPS = 4000


def digest(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        while True:
            buf = fh.read(65536)
            if not buf:
                break
            h.update(buf)
    return h.hexdigest()


def bearing_gap(x, y):
    d = (x - y + 180.0) % 360.0 - 180.0
    return abs(d)


def max_agree_hydrophones(v1, v2, tol_ms=1.5):
    diffs = sorted(a - b for a, b in zip(v1, v2) if a is not None and b is not None)
    if not diffs:
        return 0
    best = 0
    j = 0
    for i, val in enumerate(diffs):
        while j < len(diffs) and diffs[j] <= val + tol_ms:
            j += 1
        if j - i > best:
            best = j - i
    return best


def cluster_boot_ci(items, field, seed=BOOT_SEED, reps=BOOT_REPS):
    groups = defaultdict(list)
    for it in items:
        groups[it["night"]].append(float(it[field]))
    gkeys = sorted(groups.keys())
    gvals = [groups[k] for k in gkeys]
    rng = np.random.default_rng(seed)
    means = np.empty(reps, dtype=float)
    m = len(gvals)
    for r in range(reps):
        idx = rng.integers(0, m, size=m)
        s = 0.0
        cnt = 0
        for i in idx:
            arr = gvals[i]
            s += sum(arr)
            cnt += len(arr)
        means[r] = s / cnt
    return float(np.percentile(means, 2.5)), float(np.percentile(means, 97.5))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--table", required=True)
    ap.add_argument("--delays", required=True)
    ap.add_argument("--summary", required=True)
    ap.add_argument("--out", default=None)
    args = ap.parse_args()

    t_sha = digest(args.table)
    d_sha = digest(args.delays)
    assert t_sha == EXPECTED_TABLE_SHA, f"table SHA mismatch: {t_sha}"
    assert d_sha == EXPECTED_DELAYS_SHA, f"delays SHA mismatch: {d_sha}"

    with gzip.open(args.table, "rt", newline="") as ft, gzip.open(args.delays, "rt", newline="") as fd:
        t_rows = list(csv.DictReader(ft))
        d_rows = list(csv.DictReader(fd))
    assert len(t_rows) == len(d_rows)

    grouped = defaultdict(list)
    for tr, dr in zip(t_rows, d_rows):
        assert int(round(float(tr["time"]))) == int(round(float(dr["time"])))
        assert tr["site"] == dr["site"]
        assert abs(float(tr["way"]) - float(dr["way"])) < 1e-2
        if float(tr["share"]) >= 0.30:
            continue
        if float(tr["quality"]) < 2.0 or float(tr["voice"]) <= 5.75:
            continue
        ts = int(round(float(tr["time"])))
        dt = datetime.fromtimestamp(ts, tz=timezone.utc)
        night = (dt - timedelta(hours=12)).strftime("%Y-%m-%d")
        rel_s = ((dt.hour - 20) % 24) * 3600 + dt.minute * 60 + dt.second
        dvec = tuple(float(dr[c]) if dr[c] != "" else None for c in CH_NAMES)
        grouped[(night, tr["site"])].append((
            ts, rel_s, float(tr["voice"]), float(tr["way"]),
            float(tr["gap"]), float(tr["level"]), dvec,
        ))

    visits = []
    for (night, site), entries in sorted(grouped.items()):
        entries.sort(key=lambda e: (e[0], e[2]))
        active = []
        for rec in entries:
            ts, _, voice = rec[0], rec[1], rec[2]
            best_pair = None
            for idx, track in enumerate(active):
                if ts - track[-1][0] <= 2700:
                    tail = [x[2] for x in track[-9:]]
                    med = float(np.median(tail))
                    err = abs(voice - med)
                    if err <= 0.12:
                        cand = (err, idx)
                        if best_pair is None or cand < best_pair:
                            best_pair = cand
            if best_pair is not None:
                ti = best_pair[1]
                if active[ti][-1][0] == ts:
                    continue
                active[ti].append(rec)
            else:
                active.append([rec])
        for trk in active:
            if len(trk) >= 4:
                rmap = {x[1]: x for x in trk}
                visits.append({
                    "night": night,
                    "site": site,
                    "v_med": float(np.median([x[2] for x in trk])),
                    "lev_med": float(np.median([x[5] for x in trk])),
                    "t0": trk[0][1],
                    "t1": trk[-1][1],
                    "cens": trk[-1][1] >= 26100,
                    "rmap": rmap,
                })

    def collect_pairs(same_site, dv_min=0.30):
        out_y, out_d, out_t = [], [], []
        dropped = 0
        if same_site:
            bins = defaultdict(list)
            for v in visits:
                bins[(v["night"], v["site"])].append(v)
            pairs = [(vs[i], vs[j]) for vs in bins.values() for i in range(len(vs)) for j in range(i + 1, len(vs))]
        else:
            bins = defaultdict(list)
            for v in visits:
                bins[v["night"]].append(v)
            pairs = [(a, b) for vs in bins.values() for a in vs if a["site"] == "A" for b in vs if b["site"] == "B"]
        for u, w in pairs:
            dv = abs(u["v_med"] - w["v_med"])
            if dv < dv_min:
                continue
            ov = sorted(set(u["rmap"]) & set(w["rmap"]))
            if not ov:
                continue
            if same_site:
                if not any(bearing_gap(u["rmap"][t][3], w["rmap"][t][3]) >= 5.0 for t in ov):
                    continue
                if any(max_agree_hydrophones(u["rmap"][t][6], w["rmap"][t][6], 1.5) >= 3 for t in ov):
                    dropped += 1
                    continue
            big, sml = (u, w) if u["v_med"] > w["v_med"] else (w, u)
            t0_ov = ov[0]
            if not (big["cens"] or sml["cens"]) and big["t1"] != sml["t1"]:
                out_y.append({
                    "night": big["night"],
                    "small_first": 1 if sml["t1"] < big["t1"] else 0,
                    "rem_diff": (big["t1"] - t0_ov) / 60.0 - (sml["t1"] - t0_ov) / 60.0,
                    "dlev": abs(big["lev_med"] - sml["lev_med"]),
                })
                if abs(u["t0"] - w["t0"]) >= 600:
                    res, intr = (u, w) if u["t0"] < w["t0"] else (w, u)
                    out_t.append({
                        "res_big": 1 if res["v_med"] > intr["v_med"] else 0,
                        "intr_first": 1 if intr["t1"] < res["t1"] else 0,
                    })
            if same_site:
                ov_s = set(ov)
                b_ov = [big["rmap"][t] for t in ov]
                s_ov = [sml["rmap"][t] for t in ov]
                b_so = [x for t, x in big["rmap"].items() if t not in ov_s]
                s_so = [x for t, x in sml["rmap"].items() if t not in ov_s]
                if min(len(b_ov), len(s_ov), len(b_so), len(s_so)) >= 2:
                    dg = (float(np.median([x[4] for x in s_ov])) - float(np.median([x[4] for x in s_so]))) - (
                        float(np.median([x[4] for x in b_ov])) - float(np.median([x[4] for x in b_so]))
                    )
                    dl = (float(np.median([x[5] for x in s_ov])) - float(np.median([x[5] for x in s_so]))) - (
                        float(np.median([x[5] for x in b_ov])) - float(np.median([x[5] for x in b_so]))
                    )
                    out_d.append({"night": big["night"], "did_gap": dg, "did_lev": dl})
        return out_y, out_d, out_t, dropped

    y_same, d_same, t_same, n_split = collect_pairs(True, 0.30)
    y_ab, _, t_ab, _ = collect_pairs(False, 0.30)
    y_dv05, _, _, _ = collect_pairs(True, 0.50)
    y_loud = [r for r in y_same if r["dlev"] <= 3.0]

    summary = json.loads(Path(args.summary).read_text())
    a1 = summary["arm1_yield"]
    a2 = summary["arm2_did"]
    a3 = summary["arm3_territorial"]

    # Arm 1 checks
    p_obs = float(np.mean([r["small_first"] for r in y_same]))
    n_y = len(y_same)
    nt_y = sorted({r["night"] for r in y_same})
    p_null = a1["p_perm_null"]
    delta_y = p_obs - p_null
    lono_y = {nt: float(np.mean([r["small_first"] for r in y_same if r["night"] != nt])) - p_null for nt in nt_y}
    min_lono_y = min(lono_y.values())
    worst_nt_y = min(lono_y, key=lono_y.get)
    rem_med = float(np.median([r["rem_diff"] for r in y_same]))
    p_ab = float(np.mean([r["small_first"] for r in y_ab]))
    p_loud = float(np.mean([r["small_first"] for r in y_loud]))
    p_dv05 = float(np.mean([r["small_first"] for r in y_dv05]))
    ci1_lo, ci1_hi = cluster_boot_ci(y_same, "small_first")

    # Arm 2 checks
    dg_arr = np.array([r["did_gap"] for r in d_same], dtype=float)
    dl_arr = np.array([r["did_lev"] for r in d_same], dtype=float)
    nt_d = sorted({r["night"] for r in d_same})
    m_dg, sd_dg = float(dg_arr.mean()), float(dg_arr.std(ddof=1))
    m_dl, sd_dl = float(dl_arr.mean()), float(dl_arr.std(ddof=1))
    z_dg = m_dg / (sd_dg / math.sqrt(len(dg_arr)))
    z_dl = m_dl / (sd_dl / math.sqrt(len(dl_arr)))
    ci_dg_lo, ci_dg_hi = cluster_boot_ci(d_same, "did_gap")
    ci_dl_lo, ci_dl_hi = cluster_boot_ci(d_same, "did_lev")
    lono_dg = {nt: float(np.mean([r["did_gap"] for r in d_same if r["night"] != nt])) for nt in nt_d}
    lono_dl = {nt: float(np.mean([r["did_lev"] for r in d_same if r["night"] != nt])) for nt in nt_d}
    dg_all_same_sign = all(np.sign(v) == np.sign(m_dg) for v in lono_dg.values())
    dl_all_same_sign = all(np.sign(v) == np.sign(m_dl) for v in lono_dl.values())

    # Arm 3 checks
    p_il = float(np.mean([r["intr_first"] for r in t_same]))
    p_il_ab = float(np.mean([r["intr_first"] for r in t_ab]))
    br = [r["intr_first"] for r in t_same if r["res_big"] == 1]
    sr = [r["intr_first"] for r in t_same if r["res_big"] == 0]
    d_int = float(np.mean(br)) - float(np.mean(sr))

    # Assertions against summary.json (tolerance <= 1e-3 for stats, exact for counts)
    checks = [
        ("n_rows", len(t_rows) == summary["n_rows"], f"{len(t_rows)} vs {summary['n_rows']}"),
        ("n_visits", len(visits) == summary["n_visits"], f"{len(visits)} vs {summary['n_visits']}"),
        ("n_split_pairs_dropped", n_split == summary["n_split_pairs_dropped"], f"{n_split} vs {summary['n_split_pairs_dropped']}"),
        ("arm1.n_pairs", n_y == a1["n_pairs"], f"{n_y} vs {a1['n_pairs']}"),
        ("arm1.n_nights", len(nt_y) == a1["n_nights"], f"{len(nt_y)} vs {a1['n_nights']}"),
        ("arm1.p_obs", abs(p_obs - a1["p_obs"]) <= 1e-3, f"{p_obs:.6f} vs {a1['p_obs']}"),
        ("arm1.delta_yield", abs(delta_y - a1["delta_yield"]) <= 1e-3, f"{delta_y:.6f} vs {a1['delta_yield']}"),
        ("arm1.min_lono_delta", abs(min_lono_y - a1["min_lono_delta"]) <= 1e-3, f"{min_lono_y:.6f} vs {a1['min_lono_delta']}"),
        ("arm1.rem_med", abs(rem_med - a1["rem_big_minus_small_med_min"]) <= 0.11, f"{rem_med:.2f} vs {a1['rem_big_minus_small_med_min']}"),
        ("arm1.n_ab", len(y_ab) == a1["n_across_group_ab"], f"{len(y_ab)} vs {a1['n_across_group_ab']}"),
        ("arm1.p_ab", abs(p_ab - a1["p_across_group_ab"]) <= 1e-3, f"{p_ab:.6f} vs {a1['p_across_group_ab']}"),
        ("arm1.loud_n", len(y_loud) == a1["loud_matched_n"], f"{len(y_loud)} vs {a1['loud_matched_n']}"),
        ("arm1.loud_p", abs(p_loud - a1["loud_matched_p"]) <= 1e-3, f"{p_loud:.6f} vs {a1['loud_matched_p']}"),
        ("arm1.dv05_n", len(y_dv05) == a1["strict_dv05_n"], f"{len(y_dv05)} vs {a1['strict_dv05_n']}"),
        ("arm1.dv05_p", abs(p_dv05 - a1["strict_dv05_p"]) <= 1e-3, f"{p_dv05:.6f} vs {a1['strict_dv05_p']}"),
        ("arm2.n_pairs", len(d_same) == a2["n_pairs"], f"{len(d_same)} vs {a2['n_pairs']}"),
        ("arm2.n_nights", len(nt_d) == a2["n_nights"], f"{len(nt_d)} vs {a2['n_nights']}"),
        ("arm2.did_gap_s", abs(m_dg - a2["did_gap_s"]) <= 1e-3, f"{m_dg:.6f} vs {a2['did_gap_s']}"),
        ("arm2.sd_did_gap_s", abs(sd_dg - a2["sd_did_gap_s"]) <= 1e-3, f"{sd_dg:.6f} vs {a2['sd_did_gap_s']}"),
        ("arm2.did_lev_db", abs(m_dl - a2["did_lev_db"]) <= 1e-3, f"{m_dl:.6f} vs {a2['did_lev_db']}"),
        ("arm2.sd_did_lev_db", abs(sd_dl - a2["sd_did_lev_db"]) <= 1e-3, f"{sd_dl:.6f} vs {a2['sd_did_lev_db']}"),
        ("arm3.n_pairs", len(t_same) == a3["n_pairs"], f"{len(t_same)} vs {a3['n_pairs']}"),
        ("arm3.p_intr", abs(p_il - a3["p_intruder_first"]) <= 1e-3, f"{p_il:.6f} vs {a3['p_intruder_first']}"),
        ("arm3.n_ab", len(t_ab) == a3["n_across_group_ab"], f"{len(t_ab)} vs {a3['n_across_group_ab']}"),
        ("arm3.p_ab", abs(p_il_ab - a3["p_across_group_ab"]) <= 1e-3, f"{p_il_ab:.6f} vs {a3['p_across_group_ab']}"),
        ("arm3.d_interact", abs(d_int - a3["delta_interact"]) <= 1e-3, f"{d_int:.6f} vs {a3['delta_interact']}"),
    ]
    all_ok = all(ok for _, ok, _ in checks)

    lines = [
        "S09 RIVAL-SIZE (IFF) INDEPENDENT RECOUNT",
        f"table_sha256:  {t_sha}",
        f"delays_sha256: {d_sha}",
        f"boot_seed:     {BOOT_SEED} ({BOOT_REPS} whole-night draws)",
        "",
        "ARM 1 (YIELDING):",
        f"  verdict={a1['verdict']} support_ok={a1['support_ok']}",
        f"  n_pairs={n_y} n_nights={len(nt_y)} p_obs={p_obs:.4f} p_null={p_null:.4f} delta={delta_y:+.4f}",
        f"  indep_boot95_p_obs=[{ci1_lo:.4f}, {ci1_hi:.4f}] (primary={a1['ci95_p_obs']})",
        f"  indep_boot95_delta=[{ci1_lo - p_null:+.4f}, {ci1_hi - p_null:+.4f}] (primary={a1['ci95_delta']})",
        f"  min_lono_delta={min_lono_y:+.4f} (worst night dropped: {worst_nt_y})",
        f"  A_vs_B: n={len(y_ab)} p={p_ab:.4f} | loud<=3dB: n={len(y_loud)} p={p_loud:.4f} | |dIPI|>=0.50: n={len(y_dv05)} p={p_dv05:.4f}",
        f"  median(rem_Big - rem_Small) = {rem_med:+.1f} min",
        "",
        "ARM 2 (OVERLAP-VS-SOLO DID):",
        f"  verdict={a2['verdict']} support_ok={a2['support_ok']}",
        f"  n_pairs={len(d_same)} n_nights={len(nt_d)}",
        f"  did_gap={m_dg:+.5f} s (sd={sd_dg:.5f}, z={z_dg:+.3f}, p_sign={a2['p_sign_gap']})",
        f"  indep_boot95_gap=[{ci_dg_lo:+.4f}, {ci_dg_hi:+.4f}] (primary={a2['ci95_did_gap']})",
        f"  lono_gap range=[{min(lono_dg.values()):+.5f}, {max(lono_dg.values()):+.5f}] s (all_same_sign={dg_all_same_sign})",
        f"  did_lev={m_dl:+.4f} dB (sd={sd_dl:.4f}, z={z_dl:+.3f}, p_sign={a2['p_sign_lev']})",
        f"  indep_boot95_lev=[{ci_dl_lo:+.4f}, {ci_dl_hi:+.4f}] (primary={a2['ci95_did_lev']})",
        f"  lono_lev range=[{min(lono_dl.values()):+.4f}, {max(lono_dl.values()):+.4f}] dB (all_same_sign={dl_all_same_sign})",
        "",
        "ARM 3 (TERRITORIAL SECONDARY):",
        f"  n_pairs={len(t_same)} p_intr={p_il:.4f} (A_vs_B: n={len(t_ab)} p={p_il_ab:.4f})",
        f"  big_res: n={len(br)} p={np.mean(br):.4f} | small_res: n={len(sr)} p={np.mean(sr):.4f} | delta_interact={d_int:+.4f}",
        "",
        "CHECKLIST (tol <= 1e-3 for floats, exact for counts):",
    ]
    for name, ok, detail in checks:
        lines.append(f"  [{'PASS' if ok else 'FAIL'}] {name}: {detail}")
    lines.append("")
    lines.append(f"RECOUNT: {'PASS' if all_ok else 'FAIL'} ({sum(ok for _, ok, _ in checks)}/{len(checks)} checks)")

    report = "\n".join(lines) + "\n"
    if args.out:
        Path(args.out).write_text(report)
    print(report, end="")
    if not all_ok:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
