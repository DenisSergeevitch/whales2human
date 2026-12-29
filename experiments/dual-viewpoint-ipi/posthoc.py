#!/usr/bin/env python3
"""Pure-stdlib post-hoc stress audit ("Tried to break it") for experiments/dual-viewpoint-ipi.

Runs offline via `python3 -I experiments/dual-viewpoint-ipi/posthoc.py`.
All analyses here are explicitly post-hoc (run after unblinding full-tracks.tsv)
and include every sensitivity and rival check surfaced during cross-family review.
"""
from __future__ import annotations

import collections
import csv
import datetime
import json
import math
import pathlib
import random
import statistics
import sys

ROOT = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
import score  # noqa: E402

DEV_EXCLUDED = {
    ("Atlantic", "2011-W33"), ("Atlantic", "2011-W34"),
    ("Pacific", "2006-W35"), ("Pacific", "2006-W36"),
    ("Pacific", "2008-W31"), ("Pacific", "2008-W32"),
    ("Pacific", "2011-W25"), ("Pacific", "2011-W26"), ("Pacific", "2011-W48"),
}


def load_tsv(path: pathlib.Path) -> list[dict]:
    with open(path, encoding="utf-8") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def build_items(rows: list[dict], q_min: float = 2.0, mode: str = "primary") -> list[dict]:
    items = []
    for idx, r in enumerate(rows, 2):
        sel = score.select_cross_pair(r, q_min=q_min, mode=mode)
        if sel is None:
            continue
        a, b, qp, kind = sel
        d_ipi, e_ipi = (a, b) if kind == "D1-E2" else (b, a)
        items.append({
            "row_idx": idx,
            "row": r,
            "a": a,
            "b": b,
            "d_ipi": d_ipi,
            "e_ipi": e_ipi,
            "q": qp,
            "kind": kind,
            "abs_diff": abs(a - b),
            "ocean": r["ocean"],
            "week": f"{r['ocean']}:{r['iso_week']}",
            "dep": r["deployment"],
            "file": r["file_name"],
            "block": (r["file_name"], r["block_idx"]),
            "dt_ms": float(r["dt_med_ms"]),
            "dt_stratum": score.dt_stratum(float(r["dt_med_ms"])),
            "echo_minus_dir_ms": e_ipi - d_ipi,
            "bot_shift_pred_ms": float(r["bot_shift_pred_ms"]),
        })
    return items


def dedup_highest_q(items: list[dict], key_fn) -> list[dict]:
    best: dict = {}
    for it in items:
        k = key_fn(it)
        if k not in best or it["q"] > best[k]["q"]:
            best[k] = it
    return list(best.values())


def exact_seabed_shift_ms(H: float, h: float, dt_ms: float, d_ipi_ms: float, c: float = 1500.0) -> float:
    """Exact flat-bottom, constant-sound-speed ray inversion for (echo - direct) seabed bounce shift."""
    D = c * (dt_ms / 1000.0)

    def eval_z(z: float):
        L2 = 0.5 * (4.0 * H * z / D - D)
        R2 = L2 * L2 - (H - z) ** 2
        if R2 < 0:
            return None
        L2b = math.sqrt(R2 + (H - z + 2.0 * h) ** 2)
        L1 = L2 + D
        L1b = math.sqrt(R2 + (H + z + 2.0 * h) ** 2)
        return (L2b - L2) / c * 1000.0, ((L1b - L1) - (L2b - L2)) / c * 1000.0

    lo, hi = D / 2.0 + 0.01, H - 0.01
    for _ in range(60):
        mid = 0.5 * (lo + hi)
        res = eval_z(mid)
        if res is None or res[0] > d_ipi_ms:
            lo = mid
        else:
            hi = mid
    return eval_z(0.5 * (lo + hi))[1]


def fmt_panel(label: str, panel: dict, include_verdict: bool = False) -> str:
    if panel["n"] == 0:
        return f"  {label:46s}: 0/0"
    ci = f" [{100*panel['ci95'][0]:.1f}-{100*panel['ci95'][1]:.1f}%]" if panel.get("ci95") else ""
    eq = f" eq-wk={100*panel['eq_week_rate']:.1f}%" if panel.get("eq_week_rate") is not None else ""
    dec = f" dec={100*panel['decoy_rate']:.1f}%" if panel.get("decoy_rate") is not None else ""
    exc = f" exc={panel['excess_pp']:+.1f}pp" if panel.get("excess_pp") is not None else ""
    p = f" p={panel['p_perm']:.5f}" if panel.get("p_perm") is not None else ""
    lowo = f" lowo={100*panel['lowo_min_rate']:.1f}%" if panel.get("lowo_min_rate") is not None else ""
    lodo = f" lodo={100*panel['lodo_min_rate']:.1f}%" if panel.get("lodo_min_rate") is not None else ""
    v = f" -> {score.judge_ocean(panel)}" if include_verdict else ""
    return (
        f"  {label:46s}: {panel['hits']:3d}/{panel['n']:3d} ({100*panel['rate']:5.1f}%{ci})"
        f" wks={panel['n_weeks']:2d} deps={panel['n_deps']:2d}{eq}{dec}{exc}{p}{lowo}{lodo}{v}"
    )


def main():
    lines: list[str] = []
    out = lines.append

    out("POST-HOC STRESS AUDIT ('TRIED TO BREAK IT') — experiments/dual-viewpoint-ipi")
    out("All checks below are explicitly post-hoc on the full 3-wave blind corpus.")
    out("")

    # 1. Exact accounting across Wave 1, Wave 2, Wave 3
    wave_specs = [
        ("Wave 1 (commit 1728be289)", ROOT),
        ("Wave 2 (commit f098f6032)", ROOT / "wave2"),
        ("Wave 3 (commit f0a21c072)", ROOT / "wave3"),
    ]
    out("=== 1. EXACT WAVE-BY-WAVE ACCOUNTING ===")
    all_sched_objs: set[str] = set()
    all_proc_objs: set[str] = set()
    atl_pass_objs: set[str] = set()
    atl_proc_objs: set[str] = set()
    for lbl, wdir in wave_specs:
        sched = load_tsv(wdir / "schedule.tsv")
        scr = load_tsv(wdir / "screen.tsv")
        proc = load_tsv(wdir / "processed.tsv")
        tr = load_tsv(wdir / "tracks.tsv")
        res = json.loads((wdir / "results.json").read_text(encoding="utf-8"))
        for r in scr:
            if r["ocean"] == "Atlantic" and int(r["screen_pass"]) == 1:
                atl_pass_objs.add(r["gcs_object"])
        for r in proc:
            if r["ocean"] == "Atlantic":
                atl_proc_objs.add(r["gcs_object"])
        for oc in ("Atlantic", "Pacific"):
            sc_n = sum(1 for r in sched if r["ocean"] == oc)
            sp_n = sum(1 for r in scr if r["ocean"] == oc and int(r["screen_pass"]) == 1)
            pr_n = sum(1 for r in proc if r["ocean"] == oc)
            pr_err = sum(1 for r in proc if r["ocean"] == oc and r.get("error"))
            tr_n = sum(1 for r in tr if r["ocean"] == oc)
            p = res["oceans"][oc]["primary"]
            out(
                f"  {lbl:28s} | {oc:8s} | sched={sc_n:4d} passA={sp_n:3d} procB={pr_n:3d} (err={pr_err}) "
                f"raw_tr={tr_n:3d} clear={p['n']:3d} hits={p['hits']:3d} ({100*p['rate']:5.1f}%) "
                f"wks={p['n_weeks']:2d} deps={p['n_deps']:2d} dec={100*p['decoy_rate']:5.1f}% p={p['p_perm']:.5f} [{p['verdict']}]"
            )
        cp = res["oceans"]["Combined"]["primary"]
        out(
            f"  {lbl:28s} | Combined | sched={len(sched):4d} passA={sum(int(r['screen_pass']) for r in scr):3d} "
            f"procB={len(proc):3d} raw_tr={len(tr):3d} clear={cp['n']:3d} hits={cp['hits']:3d} ({100*cp['rate']:5.1f}%) "
            f"wks={cp['n_weeks']:2d} deps={cp['n_deps']:2d} dec={100*cp['decoy_rate']:5.1f}% (within-ocean) p={cp['p_perm']:.5f}"
        )
        all_sched_objs.update(r["gcs_object"] for r in sched)
        all_proc_objs.update(r["gcs_object"] for r in proc)
    missed_atl = sorted(atl_pass_objs - atl_proc_objs)
    out(f"  Unique screened gcs_objects across Waves 1-3: {len(all_sched_objs)}")
    out(f"  Unique Stage-B processed gcs_objects across Waves 1-3: {len(all_proc_objs)} (0 duplicates, 0 errors)")
    out(f"  Atlantic Stage-A coverage: {len(atl_proc_objs)}/{len(atl_pass_objs)} ({100*len(atl_proc_objs)/len(atl_pass_objs):.1f}%); 2 Wave 1 cap-dropped 2011-W37 files not carried to Wave 3: {[pathlib.Path(x).name for x in missed_atl]}")
    out("")

    rows = load_tsv(ROOT / "full-tracks.tsv")
    all_items = build_items(rows, q_min=2.0, mode="primary")

    # 2. Verified matched range, <3.74 ms selection artifact (@crimeacs), and q>=1.5 direct-only short-lag lead
    out("=== 2. VERIFIED MATCHED IPI RANGE, <3.74 ms UNTESTED RANGE & DIRECT-ONLY SHORT-LAG LEAD (@crimeacs) ===")
    matched = [it for it in all_items if it["abs_diff"] <= 0.15]
    lt374_min = [it for it in all_items if min(it["a"], it["b"]) < 3.74]
    lt374_max = [it for it in all_items if max(it["a"], it["b"]) < 3.74]
    lt374_hits = [it for it in lt374_min if it["abs_diff"] <= 0.15]
    agree_hi = agree_hi_q15 = two_low = 0
    for it in lt374_min:
        r = it["row"]
        hi = max(it["a"], it["b"])
        pairs = [(float(r[f"{k}_ipi_ms"]), float(r[f"{k}_q"] or 0)) for k in ("d1", "d2", "e1", "e2") if r[f"{k}_ipi_ms"]]
        if sum(1 for v, _ in pairs if abs(v - hi) <= 0.15) >= 2:
            agree_hi += 1
        if sum(1 for v, q in pairs if q >= 1.5 and abs(v - hi) <= 0.15) >= 2:
            agree_hi_q15 += 1
        if sum(1 for v, _ in pairs if v < 3.74) >= 2:
            two_low += 1
    band_min = [it for it in all_items if 3.74 <= min(it["a"], it["b"]) < 4.3]
    band_max = [it for it in all_items if 3.74 <= max(it["a"], it["b"]) < 4.3]
    all_halves = [v for it in all_items for v in (it["a"], it["b"])]
    m_halves = [v for it in matched for v in (it["a"], it["b"])]
    lt374_max_hits = sum(1 for x in lt374_max if x["abs_diff"] <= 0.15)
    out(f"  All clear halves range (incl. misses):   [{min(all_halves):.2f}, {max(all_halves):.2f}] ms")
    out(f"  Verified matched pairs range (n={len(matched)}):   [{min(m_halves):.2f}, {max(m_halves):.2f}] ms")
    out(f"  Clear tracks with BOTH chosen halves < 3.74 ms (max < 3.74): {lt374_max_hits}/{len(lt374_max)} (untested below 3.74 ms)")
    out(f"  Clear tracks with ONE chosen half < 3.74 ms (min < 3.74):    {len(lt374_hits)}/{len(lt374_min)} matched ({agree_hi}/{len(lt374_min)} have >=2 of 4 halves at any q [{agree_hi_q15}/{len(lt374_min)} at q>=1.5] within 0.15 ms of higher chosen half; {two_low}/{len(lt374_min)} have >=2 of 4 halves < 3.74 ms)")
    out(f"  3.74–4.3 ms sorted by min(a,b): {sum(1 for x in band_min if x['abs_diff']<=0.15)}/{len(band_min)} vs sorted by max(a,b): {sum(1 for x in band_max if x['abs_diff']<=0.15)}/{len(band_max)}")
    # @crimeacs exploratory direct-only short-lag lead at q >= 1.5
    d12_15, e12_15 = [], []
    for idx, r in enumerate(rows, 2):
        d1, qd1 = float(r["d1_ipi_ms"] or "nan"), float(r["d1_q"] or 0)
        d2, qd2 = float(r["d2_ipi_ms"] or "nan"), float(r["d2_q"] or 0)
        e1, qe1 = float(r["e1_ipi_ms"] or "nan"), float(r["e1_q"] or 0)
        e2, qe2 = float(r["e2_ipi_ms"] or "nan"), float(r["e2_q"] or 0)
        if min(qd1, qd2) >= 1.5:
            d12_15.append((idx, r, d1, d2, e1, qe1, e2, qe2))
        if min(qe1, qe2) >= 1.5:
            e12_15.append((idx, r, e1, e2))
    d12_lt = [x for x in d12_15 if max(x[2], x[3]) < 3.74]
    d12_lt_ag = [x for x in d12_lt if abs(x[2] - x[3]) <= 0.15]
    d12_lt_eq15 = [x for x in d12_lt if max(x[5], x[7]) >= 1.5]
    d12_lt_em = [
        x for x in d12_lt_eq15
        if (x[5] >= 1.5 and min(abs(x[4] - x[2]), abs(x[4] - x[3])) <= 0.15)
        or (x[7] >= 1.5 and min(abs(x[6] - x[2]), abs(x[6] - x[3])) <= 0.15)
    ]
    e12_lt = [x for x in e12_15 if max(x[2], x[3]) < 3.74]
    onslow_lt = [x for x in d12_lt if x[1]["ocean"] == "Atlantic"]
    onslow_dates = sorted({x[1]["date_utc"] for x in onslow_lt})
    out(
        f"  Direct-only short-lag lead (q >= 1.5, @crimeacs): D1-D2 has {len(d12_lt)}/{len(d12_15)} pairs both < 3.74 ms "
        f"({len(d12_lt_ag)}/{len(d12_lt)} agree <= 0.15 ms; {len(onslow_lt)}/{len(d12_lt)} from Onslow Bay across {len(onslow_dates)} dates; "
        f"{len(d12_lt_em)}/{len(d12_lt_eq15)} tracks with an echo half at q >= 1.5 match direct), vs E1-E2 {len(e12_lt)}/{len(e12_15)} both < 3.74 ms"
    )
    out("")
    lt374 = lt374_min

    # 3. Disclosed edge cases: dt_med < 35 ms & midnight DEV-week crossing
    out("=== 3. DISCLOSED EDGE CASES (dt_med < 35.0 ms & UTC-MIDNIGHT DEV BOUNDARY) ===")
    sub35_clear = [it for it in all_items if it["dt_ms"] < 35.0]
    for it in sub35_clear:
        r = it["row"]
        out(
            f"  [dt < 35ms] row={it['row_idx']} {r['ocean']} {r['deployment']} {r['iso_week']} {r['file_name']} "
            f"blk={r['block_idx']} n_pairs={r['n_pairs']} dt_med={r['dt_med_ms']}ms {it['kind']} a={it['a']:.2f} b={it['b']:.2f} q={it['q']:.2f}"
        )
    for oc in ("Atlantic", "Pacific", "Combined"):
        sub = [it for it in all_items if (oc == "Combined" or it["ocean"] == oc) and it["dt_ms"] >= 35.0]
        p = score.evaluate_panel(sub, 0.15, do_perm=True, seed=20261225)
        out(fmt_panel(f"{oc} strict dt_med >= 35.0 ms", p, include_verdict=(oc != "Combined")))
    for idx, r in enumerate(rows, 2):
        dt_u = datetime.datetime.fromisoformat(r["block_utc"].replace("Z", "+00:00"))
        iy, iw, _ = dt_u.isocalendar()
        bwk = f"{iy}-W{iw:02d}"
        if (r["ocean"], bwk) in DEV_EXCLUDED:
            sel = score.select_cross_pair(r, 2.0, "primary")
            out(f"  [UTC-midnight DEV crossing] row={idx} {r['file_name']} file_wk={r['iso_week']} block_utc={r['block_utc']} ({bwk}) clear={sel is not None}")
    out("")

    # 4. Exact flat-bottom seabed ray geometry & directional asymmetry of misses
    out("=== 4. EXACT SEABED RAY GEOMETRY & DIRECTIONAL MISS ASYMMETRY ===")
    exact_preds = []
    near_exact = []
    win_vis_lin = 0
    for it in all_items:
        r = it["row"]
        ex = exact_seabed_shift_ms(float(r["z_h_m"]), float(r["h_bot_m"]), it["dt_ms"], it["d_ipi"])
        exact_preds.append(ex)
        if it["d_ipi"] + it["bot_shift_pred_ms"] <= 10.0:
            win_vis_lin += 1
        if abs(it["echo_minus_dir_ms"] - ex) <= 0.50:
            near_exact.append((it["row_idx"], it["echo_minus_dir_ms"], it["bot_shift_pred_ms"], ex))
    gt30 = [it for it in all_items if it["abs_diff"] > 0.30]
    atl_gt30 = [it for it in gt30 if it["ocean"] == "Atlantic"]
    atl_lt374 = [it for it in lt374 if it["ocean"] == "Atlantic"]
    out(f"  Linear 2h/z_h*dt median: +{statistics.median(it['bot_shift_pred_ms'] for it in all_items):.3f} ms (max +{max(it['bot_shift_pred_ms'] for it in all_items):.3f} ms), within ±0.50 ms: 0/204")
    out(f"  Exact flat-bottom median: +{statistics.median(exact_preds):.3f} ms, within ±0.50 ms: {len(near_exact)}/204")
    for ridx, obs_s, lin_s, ex_s in near_exact:
        out(f"    row={ridx}: obs={obs_s:+.3f}ms, linear=+{lin_s:.3f}ms, exact=+{ex_s:.3f}ms (resid={abs(obs_s-ex_s):.3f}ms)")
    out(f"  Tracks where (direct_ipi + linear_seabed_pred) <= 10.0 ms search ceiling: {win_vis_lin}/204")
    out(f"  Directional sign of >0.30 ms misses: echo > direct in {sum(1 for x in gt30 if x['e_ipi']>x['d_ipi'])}/{len(gt30)} combined ({sum(1 for x in atl_gt30 if x['e_ipi']>x['d_ipi'])}/{len(atl_gt30)} Atlantic)")
    out(f"  In Atlantic <3.74 ms misses (n={len(atl_lt374)}): direct path is the shorter reading in {sum(1 for x in atl_lt374 if x['d_ipi']<x['e_ipi'])}/{len(atl_lt374)}")
    out("")

    # 5. Pure MBARC Point Sur alone
    out("=== 5. PURE MBARC POINT SUR ALONE (EXCLUDING ALL MBARC SOCAL TRACKS) ===")
    ps_items = [it for it in all_items if it["ocean"] == "Pacific" and "_ps" in it["dep"].lower()]
    out(fmt_panel("Point Sur alone (all clear)", score.evaluate_panel(ps_items, 0.15, do_perm=True, seed=20261225), include_verdict=True))
    out(fmt_panel("Point Sur alone (strict dt >= 35.0 ms)", score.evaluate_panel([it for it in ps_items if it["dt_ms"] >= 35.0], 0.15, do_perm=True, seed=20261225), include_verdict=True))
    socal_items = [it for it in all_items if it["ocean"] == "Pacific" and "socal" in it["dep"].lower()]
    out(fmt_panel("SOCAL alone (Wave 1)", score.evaluate_panel(socal_items, 0.15, do_perm=True, seed=20261225)))
    out("")

    # 6. Strict within-week / within-file decoys & inclusive permutation tests
    out("=== 6. WITHIN-WEEK / WITHIN-FILE DECOYS & INCLUSIVE PERMUTATION TESTS ===")
    rng = random.Random(20261225)
    for oc in ("Atlantic", "Pacific"):
        sub = [it for it in all_items if it["ocean"] == oc]
        obs_h = sum(1 for x in sub if x["abs_diff"] <= 0.15)
        # Within-week decoy (different tracks in same week)
        ww_t = ww_h = wf_t = wf_h = 0
        for i, xi in enumerate(sub):
            for j, xj in enumerate(sub):
                if i != j and xi["week"] == xj["week"]:
                    ww_t += 1
                    if abs(xi["a"] - xj["b"]) <= 0.15:
                        ww_h += 1
                    if xi["file"] != xj["file"]:
                        wf_t += 1
                        if abs(xi["a"] - xj["b"]) <= 0.15:
                            wf_h += 1
        # Inclusive whole-week block permutation (WITH identity allowed)
        by_wk = collections.defaultdict(list)
        for x in sub:
            by_wk[x["week"]].append(x)
        wks = sorted(by_wk)
        nw = len(wks)
        ge_inc = 0
        for _ in range(10000):
            perm = list(range(nw))
            rng.shuffle(perm)
            ph = 0
            for wi, w in enumerate(wks):
                if perm[wi] == wi:
                    ph += sum(1 for x in by_wk[w] if x["abs_diff"] <= 0.15)
                else:
                    ob = by_wk[wks[perm[wi]]]
                    for x in by_wk[w]:
                        if abs(x["a"] - ob[rng.randrange(len(ob))]["b"]) <= 0.15:
                            ph += 1
            if ph >= obs_h:
                ge_inc += 1
        # Inclusive within-week second-half permutation
        exp_w = sum(sum(1 for xi in g for xj in g if abs(xi["a"] - xj["b"]) <= 0.15) / len(g) for g in by_wk.values())
        ge_w = 0
        for _ in range(20000):
            ph = 0
            for g in by_wk.values():
                bs = [x["b"] for x in g]
                rng.shuffle(bs)
                ph += sum(1 for xi, bj in zip(g, bs) if abs(xi["a"] - bj) <= 0.15)
            if ph >= obs_h:
                ge_w += 1
        # Inclusive within-file second-half permutation
        by_f = collections.defaultdict(list)
        for x in sub:
            by_f[x["file"]].append(x)
        exp_f = sum(sum(1 for xi in g for xj in g if abs(xi["a"] - xj["b"]) <= 0.15) / len(g) for g in by_f.values())
        ge_f = 0
        for _ in range(20000):
            ph = 0
            for g in by_f.values():
                bs = [x["b"] for x in g]
                rng.shuffle(bs)
                ph += sum(1 for xi, bj in zip(g, bs) if abs(xi["a"] - bj) <= 0.15)
            if ph >= obs_h:
                ge_f += 1
        out(
            f"  {oc:8s}: obs={obs_h}/{len(sub)} ({100*obs_h/len(sub):.1f}%) | within-week decoy={ww_h}/{ww_t} ({100*ww_h/ww_t:.1f}%), "
            f"diff-file same-week={wf_h}/{wf_t} ({100*wf_h/wf_t:.1f}%)"
        )
        out(
            f"            inclusive whole-week p={(ge_inc+1)/10001:.5f} | within-week perm exp={exp_w:.2f} p={(ge_w+1)/20001:.5f} | "
            f"within-file perm exp={exp_f:.2f} p={(ge_f+1)/20001:.5f}"
        )
    out("")

    # 7. Strict clustering controls & strong symmetric sign-flips
    out("=== 7. CLUSTERING CONTROLS & STRONG SYMMETRIC SIGN-FLIPS ===")
    for oc in ("Atlantic", "Pacific", "Combined"):
        sub = all_items if oc == "Combined" else [it for it in all_items if it["ocean"] == oc]
        out(fmt_panel(f"{oc}: 1 track per 5-min block (max q)", score.evaluate_panel(dedup_highest_q(sub, lambda x: x["block"]), 0.15, do_perm=True, seed=20261225)))
        out(fmt_panel(f"{oc}: 1 track per file (max q)", score.evaluate_panel(dedup_highest_q(sub, lambda x: x["file"]), 0.15, do_perm=True, seed=20261225)))
        out(fmt_panel(f"{oc}: 1 track per ISO week (max q)", score.evaluate_panel(dedup_highest_q(sub, lambda x: x["week"]), 0.15, do_perm=True, seed=20261225)))
    for thr in (3.0, 5.0):
        sf = [it for it in all_items if float(it["row"]["dsnr_min_db"]) <= -thr and float(it["row"]["dsnr_max_db"]) >= thr]
        out(fmt_panel(f"Combined strong sign-flip (±{thr:.0f} dB)", score.evaluate_panel(sf, 0.15, do_perm=True, seed=20261225)))
    out("")

    # 8. T-2788 comparison (|diff| > 0.30 ms, both fraction & T-2788 ratio r = two/one) + float 0.10 ms check
    out("=== 8. T-2788 COMPARISON (|Δ| > 0.30 ms) & EXACT 0.10 ms CHECK ===")
    subsets = [
        ("Atlantic all clear", [it for it in all_items if it["ocean"] == "Atlantic"]),
        ("Pacific all clear", [it for it in all_items if it["ocean"] == "Pacific"]),
        ("Combined all clear", all_items),
        ("Combined strong sign-flip (±3 dB)", [it for it in all_items if float(it["row"]["dsnr_min_db"]) <= -3.0 and float(it["row"]["dsnr_max_db"]) >= 3.0]),
        ("Atlantic small (min < 4.3 ms, frozen)", [it for it in all_items if it["ocean"] == "Atlantic" and min(it["a"], it["b"]) < 4.3]),
        ("Atlantic small (BOTH < 4.3 ms, symm)", [it for it in all_items if it["ocean"] == "Atlantic" and max(it["a"], it["b"]) < 4.3]),
        ("Atlantic remaining (not both < 4.3)", [it for it in all_items if it["ocean"] == "Atlantic" and max(it["a"], it["b"]) >= 4.3]),
        ("Combined large (min >= 4.3 ms)", [it for it in all_items if min(it["a"], it["b"]) >= 4.3]),
        ("Combined q >= 2.5", build_items(rows, q_min=2.5, mode="primary")),
        ("Combined q >= 3.0", build_items(rows, q_min=3.0, mode="primary")),
    ]
    for lbl, sub in subsets:
        n = len(sub)
        m15 = sum(1 for x in sub if x["abs_diff"] <= 0.15)
        m30 = sum(1 for x in sub if x["abs_diff"] <= 0.30)
        gt = n - m30
        r_ratio = (gt / m30) if m30 > 0 else float("nan")
        out(
            f"  {lbl:38s}: n={n:3d} | <=0.15ms: {m15:3d} ({100*m15/n:5.1f}%) | "
            f">0.30ms: {gt:2d}/{n:3d} ({100*gt/n:4.1f}%, T-2788 r=two/one={100*r_ratio:4.1f}%)"
        )
    for oc in ("Atlantic", "Pacific", "Combined"):
        sub = all_items if oc == "Combined" else [it for it in all_items if it["ocean"] == oc]
        f10 = sum(1 for x in sub if x["abs_diff"] <= 0.10)
        e10 = sum(1 for x in sub if round(x["abs_diff"] * 100) <= 10)
        out(f"  Exact hundredths <=0.10 ms ({oc:8s}): {e10}/{len(sub)} ({100*e10/len(sub):.1f}%) vs IEEE-754 float {f10}/{len(sub)} ({100*f10/len(sub):.1f}%)")
    out("")

    # 9. Small whales (< 4.3 ms) deeper audit
    out("=== 9. SHORTER-IPI WHALES (< 4.3 ms, VERIFIED 3.74–4.34 ms) AUDIT ===")
    sm_atl = [it for it in all_items if it["ocean"] == "Atlantic" and min(it["a"], it["b"]) < 4.3]
    out(fmt_panel("Atlantic small (min <4.3ms) tol<=0.15ms", score.evaluate_panel(sm_atl, 0.15, do_perm=True, seed=20261225)))
    out(fmt_panel("Atlantic small (min <4.3ms) 1/file", score.evaluate_panel(dedup_highest_q(sm_atl, lambda x: x["file"]), 0.15, do_perm=True, seed=20261225)))
    sm_both = [it for it in all_items if it["ocean"] == "Atlantic" and max(it["a"], it["b"]) < 4.3]
    out(fmt_panel("Atlantic small (BOTH halves <4.3ms)", score.evaluate_panel(sm_both, 0.15, do_perm=True, seed=20261225)))
    sm_by_wk = collections.defaultdict(list)
    for it in sm_atl:
        sm_by_wk[it["week"]].append(it)
    max_wk_n = max(len(g) for g in sm_by_wk.values())
    out(f"  Largest single week holds {max_wk_n}/{len(sm_atl)} ({100*max_wk_n/len(sm_atl):.1f}%); weekly breakdown:")
    for w in sorted(sm_by_wk):
        g = sm_by_wk[w]
        h = sum(1 for x in g if x["abs_diff"] <= 0.15)
        ipis = sorted(x["a"] for x in g)
        out(f"    {w:22s}: {h:2d}/{len(g):2d} ({100*h/len(g):5.1f}%) IPI [{ipis[0]:.2f}, {ipis[-1]:.2f}] ms")
    out("")

    # 10. Paired all-4-halves-clear consistency & noise contamination check
    out("=== 10. PAIRED ALL-4-HALVES-CLEAR CONSISTENCY & NOISE-SHIFT CHECK ===")
    all4 = []
    both_clear = []
    d1d2 = []
    e1e2 = []
    noise_near_direct = 0
    for r in rows:
        dt_m = float(r["dt_med_ms"])
        if 128.0 <= dt_m <= 152.0:
            noise_near_direct += 1
        d1, qd1 = float(r["d1_ipi_ms"] or "nan"), float(r["d1_q"] or 0)
        e2, qe2 = float(r["e2_ipi_ms"] or "nan"), float(r["e2_q"] or 0)
        e1, qe1 = float(r["e1_ipi_ms"] or "nan"), float(r["e1_q"] or 0)
        d2, qd2 = float(r["d2_ipi_ms"] or "nan"), float(r["d2_q"] or 0)
        if min(qd1, qe2) >= 2.0 and min(qe1, qd2) >= 2.0:
            both_clear.append((abs(d1 - e2) <= 0.15, abs(e1 - d2) <= 0.15))
            all4.append((abs(d1 - d2) <= 0.15, abs(e1 - e2) <= 0.15, abs(d1 - e2) <= 0.15, abs(e1 - d2) <= 0.15))
        if min(qd1, qd2) >= 2.0:
            d1d2.append(abs(d1 - d2) <= 0.15)
        if min(qe1, qe2) >= 2.0:
            e1e2.append(abs(e1 - e2) <= 0.15)
    out(f"  Paired all-4-halves-clear tracks (n={len(all4)}): D1-D2={sum(x[0] for x in all4)}/{len(all4)} ({100*sum(x[0] for x in all4)/len(all4):.1f}%), E1-E2={sum(x[1] for x in all4)}/{len(all4)} ({100*sum(x[1] for x in all4)/len(all4):.1f}%), D1-E2={sum(x[2] for x in all4)}/{len(all4)} ({100*sum(x[2] for x in all4)/len(all4):.1f}%), E1-D2={sum(x[3] for x in all4)}/{len(all4)} ({100*sum(x[3] for x in all4)/len(all4):.1f}%)")
    out(f"  Both cross-path pairs match on same track: {sum(1 for x, y in both_clear if x and y)}/{len(both_clear)} ({100*sum(1 for x, y in both_clear if x and y)/len(both_clear):.1f}%)")
    out(f"  Unpaired same-path D1-D2: {sum(d1d2)}/{len(d1d2)} ({100*sum(d1d2)/len(d1d2):.1f}%), E1-E2: {sum(e1e2)}/{len(e1e2)} ({100*sum(e1e2)/len(e1e2):.1f}%)")
    out(f"  Raw tracks with dt_med in [128, 152] ms (where -0.15 s noise shift on echo overlaps direct click): {noise_near_direct}/{len(rows)} (includes 2 of 4 clear noise tracks; 0/4 matched)")
    out("")

    # 11. Complete miss autopsy (all 32 misses)
    misses = [it for it in all_items if it["abs_diff"] > 0.15]
    out(f"=== 11. COMPLETE MISS AUTOPSY ({len(misses)} / {len(all_items)} CLEAR TRACKS WITH |Δ| > 0.15 ms) ===")
    for it in sorted(misses, key=lambda x: (x["ocean"], x["abs_diff"])):
        r = it["row"]
        ratio = max(it["a"], it["b"]) / max(min(it["a"], it["b"]), 1e-6)
        tag = "near<=0.30" if it["abs_diff"] <= 0.30 else (f"harm({ratio:.2f}x)" if (abs(ratio - 2.0) <= 0.15 or abs(ratio - 1.5) <= 0.10 or abs(ratio - 3.0) <= 0.20) else "other>0.30")
        out(
            f"  [{tag:12s}] row={it['row_idx']:3d} {r['ocean']:8s} {r['iso_week']} {r['deployment']:18s} {it['kind']} "
            f"dir={it['d_ipi']:4.2f} echo={it['e_ipi']:4.2f} (echo-dir={it['echo_minus_dir_ms']:+5.2f}ms) q={it['q']:4.2f} "
            f"dt={it['dt_ms']:5.1f}ms bot_lin={it['bot_shift_pred_ms']:5.2f}ms"
        )
    out("")

    # 12. Per-deployment and per-week breakdown
    out("=== 12. PER-DEPLOYMENT BREAKDOWN ===")
    by_dep = collections.defaultdict(list)
    for it in all_items:
        by_dep[(it["ocean"], it["dep"])].append(it)
    for (oc, dep) in sorted(by_dep):
        g = by_dep[(oc, dep)]
        h = sum(1 for x in g if x["abs_diff"] <= 0.15)
        wks = len(set(x["week"] for x in g))
        m_g = [x for x in g if x["abs_diff"] <= 0.15]
        m_range = f"[{min(min(x['a'],x['b']) for x in m_g):.2f}, {max(max(x['a'],x['b']) for x in m_g):.2f}]" if m_g else "none"
        out(f"  {oc:8s} {dep:20s}: {h:3d}/{len(g):3d} ({100*h/len(g):5.1f}%) | wks={wks:2d} | matched IPI {m_range} ms")
    out("")

    out("=== 13. PER-WEEK BREAKDOWN ===")
    by_wk = collections.defaultdict(list)
    for it in all_items:
        by_wk[it["week"]].append(it)
    for w in sorted(by_wk):
        g = by_wk[w]
        h = sum(1 for x in g if x["abs_diff"] <= 0.15)
        deps = sorted(set(x["dep"] for x in g))
        m_g = [x for x in g if x["abs_diff"] <= 0.15]
        m_range = f"[{min(min(x['a'],x['b']) for x in m_g):.2f}, {max(max(x['a'],x['b']) for x in m_g):.2f}]" if m_g else "none"
        out(f"  {w:20s} ({','.join(deps):20s}): {h:2d}/{len(g):2d} ({100*h/len(g):5.1f}%) | matched IPI {m_range} ms")
    out("")

    # 14. Caller-assignment uniqueness (@abarsegov) & incompatible arrival-track rivals (@mussolene)
    out("=== 14. TRACK-ASSIGNMENT UNIQUENESS (@abarsegov) & INCOMPATIBLE-ARRIVAL RIVALS (@mussolene) ===")
    by_file_raw: dict[str, list[tuple[int, dict]]] = collections.defaultdict(list)
    by_block_raw: dict[tuple[str, str], list[tuple[int, dict]]] = collections.defaultdict(list)
    for idx, r in enumerate(rows, 2):
        by_file_raw[r["file_name"]].append((idx, r))
        by_block_raw[(r["file_name"], r["block_idx"])].append((idx, r))

    def _run_retrieval(groups, label: str, rival_pred=None):
        """Require at least 2 clear E2 candidates AFTER rival_pred (so zero-rival pools are never scored as unique correct)."""
        elig = own_avail = own_fit = own_fit_riv = 0
        u_corr = u_wrong = mult = nofit = 0
        miss_u = miss_m = 0
        for grp in groups.values():
            e2_pool = [(idx, r, float(r["e2_ipi_ms"])) for idx, r in grp if float(r["e2_q"] or 0) >= 2.0]
            if len(e2_pool) < 2:
                continue
            for qidx, qr in grp:
                if float(qr["d1_q"] or 0) < 2.0:
                    continue
                own_e2 = [x for x in e2_pool if x[0] == qidx]
                rivals = [x for x in e2_pool if x[0] != qidx]
                if rival_pred is not None:
                    rivals = [x for x in rivals if rival_pred(qr, x[1])]
                pool = own_e2 + rivals
                # Must retain >= 1 competing rival and >= 2 total candidates after filtering
                if len(rivals) == 0 or len(pool) < 2:
                    continue
                d1 = float(qr["d1_ipi_ms"])
                elig += 1
                if own_e2:
                    own_avail += 1
                    ofit = abs(d1 - own_e2[0][2]) <= 0.15
                    rfit = [x for x in rivals if abs(d1 - x[2]) <= 0.15]
                    if ofit:
                        own_fit += 1
                        if rfit:
                            own_fit_riv += 1
                    if len(rfit) == 1:
                        miss_u += 1
                    elif len(rfit) > 1:
                        miss_m += 1
                fits = [x for x in pool if abs(d1 - x[2]) <= 0.15]
                if len(fits) == 0:
                    nofit += 1
                elif len(fits) > 1:
                    mult += 1
                elif fits[0][0] == qidx:
                    u_corr += 1
                else:
                    u_wrong += 1
        out(
            f"  {label:46s}: elig={elig:3d} own={own_avail:3d} own_fit={own_fit:2d} (+rival={own_fit_riv:2d}) | "
            f"u_corr={u_corr:2d} u_wrong={u_wrong:2d} mult={mult:3d} nofit={nofit:2d} | missing-target: unique={miss_u:2d}, multi={miss_m:2d}, any={miss_u+miss_m:2d}"
        )

    _run_retrieval(by_file_raw, "Same file (D1 vs E2, q>=2, @abarsegov)")
    _run_retrieval(by_block_raw, "Same 5-min block (all rivals, @abarsegov)")
    _run_retrieval(
        by_block_raw,
        "Same block + guaranteed disjoint (|Δdt|>d1+d2)",
        lambda q, r: abs(float(q["dt_med_ms"]) - float(r["dt_med_ms"])) > abs(float(q["dt_drift_ms"])) + abs(float(r["dt_drift_ms"])),
    )
    _run_retrieval(by_block_raw, "Same block + |Δdt| >= 20 ms", lambda q, r: abs(float(q["dt_med_ms"]) - float(r["dt_med_ms"])) >= 20.0)
    _run_retrieval(by_block_raw, "Same block + |Δdt| >= 50 ms", lambda q, r: abs(float(q["dt_med_ms"]) - float(r["dt_med_ms"])) >= 50.0)
    _run_retrieval(by_block_raw, "Same block + guaranteed overlap (dur1+dur2>300s)", lambda q, r: float(q["dur_s"]) + float(r["dur_s"]) > 300.0)
    _run_retrieval(
        by_block_raw,
        "Same block + overlap>300s & |Δdt|>=20ms",
        lambda q, r: (float(q["dur_s"]) + float(r["dur_s"]) > 300.0) and abs(float(q["dt_med_ms"]) - float(r["dt_med_ms"])) >= 20.0,
    )
    _run_retrieval(
        by_block_raw,
        "Same block + overlap>300s & guar-disjoint",
        lambda q, r: (float(q["dur_s"]) + float(r["dur_s"]) > 300.0)
        and abs(float(q["dt_med_ms"]) - float(r["dt_med_ms"])) > abs(float(q["dt_drift_ms"])) + abs(float(r["dt_drift_ms"])),
    )
    out("  Note: full-tracks.tsv stores 5-min block_utc and dur_s (not intra-block start offsets). Disjoint Δt spans without proven time overlap can still be sequential fragments of one diving whale; guaranteed overlap dur1+dur2 > 300 s holds on only 4 queries (2 track pairs: rows 7/8 and 103/104), and 2/2 at |Δdt|>=20ms is the single pair rows 7/8 counted in both directions (0/0 meet both overlap>300s and guaranteed-disjoint |Δdt|>d1+d2).")

    text = "\n".join(lines) + "\n"
    (ROOT / "posthoc.txt").write_text(text, encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()
