#!/usr/bin/env python3
"""Score strictly causal 6-ch S08 W01 train tables against pre-registered Gates 0-4.

Reads only derived train CSVs produced by extract_causal_6ch.py (zero audio).
Computes for each reader (r1_raw, r1_prb, r2):
- Raw h10 (boundary-free 1.00 s) & end60 (0.60 s silence-cut) hit rates
- Standard W01 matched-peer excess (closing.py exact rule: dt <= 100 ms, dp <= 10 ms,
  rank by dt + 4*dp, up to 3 nearest peers within the same field_encounter)
- T-3477 prior-slowing-controlled matched-peer excess (+ |prev_gap_peer - prev_gap_fc| <= 10 ms)
- Suffix-permutation null (permuting post-click-8 gaps within each eligible train, 2,000 draws)
- Separate k >= 9 (all) and k >= 12 (ceiling-free) trigger splits
- Encounter-clustered bootstrap 95% CIs (10,000 draws, seed 20261228) & leave-largest-encounter-out
- Stage 1 attribution audit (same-bearing vs ambiguous vs rival-bearing clicks within 1.00 s)
"""
from __future__ import annotations

import argparse
import csv
from collections import defaultdict
from pathlib import Path
from statistics import mean

import numpy as np

SEED = 20261228
N_BOOT = 10000
N_PERM = 2000
MAX_H = 1.000
MAX_GAP = 0.600


def parse_gaps(s: str) -> list[float]:
    if not s or not s.strip():
        return []
    return [float(x) / 1000.0 for x in s.strip().split()]


def h10_left_from_gaps(g: list[float], trig_i: int, horizon_s: float = MAX_H) -> int:
    """Clicks falling within (t_trig, t_trig + horizon_s] where t_trig = sum(g[:trig_i+1])."""
    elapsed = 0.0
    left = 0
    for x in g[trig_i + 1:]:
        elapsed += x
        if elapsed <= horizon_s + 1e-9:
            left += 1
        else:
            break
    return left


def end60_left_from_gaps(g: list[float], trig_i: int, max_gap_s: float = MAX_GAP) -> int:
    left = 0
    for x in g[trig_i + 1:]:
        if x > max_gap_s:
            break
        left += 1
    return left


def opening_pace(g: list[float]) -> float | None:
    if len(g) < 8:
        return None
    q = g[:8]
    if min(q) < 0.015 - 1e-8 or max(q[:2]) > 0.23 + 1e-7:
        return None
    k = 1 if q[1] > q[0] else 0
    sub = q[k + 1: k + 7] if q[k] >= 0.1 - 1e-10 else q[:6]
    return float(np.median(sub)) if 0.030 <= float(np.median(sub)) <= 0.060 else None


def parse_ints(s: str) -> list[int]:
    if not s or not s.strip():
        return []
    return [int(x) for x in s.strip().split()]


def load_reader_trains(csv_paths: list[Path], reader: str) -> list[dict]:
    """Extract normalized per-train records for a given reader ('r1_raw', 'r1_prb', 'r2')."""
    gap_col = {"r1_raw": "full_gaps_ms", "r1_prb": "r1_prb_gaps_ms", "r2": "r2_gaps_ms"}[reader]
    hc_col = {"r1_raw": "r1_raw_h10_counts", "r1_prb": "r1_prb_h10_counts", "r2": None}[reader]
    h10_left_col = {"r1_raw": "r1_raw_h10_left", "r1_prb": "r1_prb_h10_left", "r2": "r2_h10_left"}[reader]
    cov_col = {"r1_raw": "r1_raw_edge_covered_1s", "r1_prb": "edge_covered_1s", "r2": "r2_edge_covered_1s"}[reader]
    same_col = {"r1_raw": "r1_raw_same_clicks_1s_le02", "r1_prb": "same_clicks_1s_le02", "r2": "r2_same_clicks_1s_le02"}[reader]
    ambig_col = {"r1_raw": "r1_raw_ambig_clicks_1s_02_05", "r1_prb": "ambig_clicks_1s_02_05", "r2": "r2_ambig_clicks_1s_02_05"}[reader]
    rival_col = {"r1_raw": "r1_raw_rival_clicks_1s_gt05", "r1_prb": "rival_clicks_1s_gt05", "r2": "r2_rival_clicks_1s_gt05"}[reader]
    out = []
    seen = set()
    for p in csv_paths:
        with p.open(newline="", encoding="utf-8") as fh:
            for r in csv.DictReader(fh):
                uid = (r["block_id"], r["train_id"])
                if uid in seen:
                    continue
                seen.add(uid)
                g = parse_gaps(r[gap_col])
                h_counts = parse_ints(r[hc_col]) if (hc_col and hc_col in r) else None
                pace = opening_pace(g)
                if pace is None:
                    continue
                # Find first crossing >= 100 ms from gap index 7 (ending at click 9)
                trig_i = next((i for i in range(7, len(g)) if g[i] >= 0.100), None)
                if trig_i is None:
                    rec = {
                        "fe": r["field_encounter"],
                        "date": r["date"],
                        "block_id": r["block_id"],
                        "train_id": r["train_id"],
                        "gaps": g,
                        "h_counts": h_counts,
                        "pace": pace,
                        "issued": False,
                        "k": None,
                        "trig_i": None,
                        "edge_ok": int(r.get(cov_col, r["edge_covered_1s"])) == 1,
                        "same_1s": int(r.get(same_col, r["same_clicks_1s_le02"])),
                        "ambig_1s": int(r.get(ambig_col, r["ambig_clicks_1s_02_05"])),
                        "rival_1s": int(r.get(rival_col, r["rival_clicks_1s_gt05"])),
                        "n_probed": int(r["r1_n_probed_filled"]),
                    }
                else:
                    k_click = trig_i + 2  # 1-indexed click closing gap trig_i (k=9 means trig_i=7)
                    k_gaps = trig_i + 1   # number of gaps up to and including trigger gap (closing.py's k)
                    # Use true boundary-free same-bearing 1.0 s count from CSV when present
                    raw_hl = r.get(h10_left_col, "")
                    if raw_hl != "" and h_counts is not None and (k_click - 9) < len(h_counts):
                        h10_l = h_counts[k_click - 9]
                    elif raw_hl != "":
                        h10_l = int(raw_hl)
                    else:
                        h10_l = h10_left_from_gaps(g, trig_i)
                    end60_l = end60_left_from_gaps(g, trig_i)
                    rec = {
                        "fe": r["field_encounter"],
                        "date": r["date"],
                        "block_id": r["block_id"],
                        "train_id": r["train_id"],
                        "gaps": g,
                        "h_counts": h_counts,
                        "pace": pace,
                        "issued": True,
                        "k": k_gaps,          # 8 == click 9, 11 == click 12
                        "k_click": k_click,   # 9, 10, 11, 12+
                        "trig_i": trig_i,
                        "prev_gap": g[trig_i - 1],
                        "trig_gap": g[trig_i],
                        "elapsed": sum(g[:trig_i + 1]),
                        "h10_left": h10_l,
                        "end60_left": end60_l,
                        "h10_hit": int(h10_l <= 2),
                        "end60_hit": int(end60_l <= 2),
                        "edge_ok": int(r.get(cov_col, r["edge_covered_1s"])) == 1,
                        "same_1s": int(r.get(same_col, r["same_clicks_1s_le02"])),
                        "ambig_1s": int(r.get(ambig_col, r["ambig_clicks_1s_02_05"])),
                        "rival_1s": int(r.get(rival_col, r["rival_clicks_1s_gt05"])),
                        "n_probed": int(r["r1_n_probed_filled"]),
                    }
                out.append(rec)
    return out


def match_peers(
    records: list[dict],
    prev_gap_match: bool = False,
    min_k_click: int = 9,
    outcome_key: str = "h10_hit",
    group_by_enc: bool = True,
) -> list[dict]:
    """Match each issued forecast to up to 3 nearest untriggered peers (closing.py exact)."""
    by_grp = defaultdict(list)
    for rec in records:
        if not rec["edge_ok"]:
            continue
        key = rec["fe"] if group_by_enc else "ALL"
        by_grp[key].append(rec)

    matched = []
    for grp_key, group in sorted(by_grp.items()):
        for rec in group:
            if not rec["issued"] or rec["k_click"] < min_k_click:
                continue
            k = rec["k"]
            elapsed = rec["elapsed"]
            pace = rec["pace"]
            prev_g = rec["prev_gap"]
            peers = []
            for other in group:
                if other is rec:
                    continue
                h = other["gaps"]
                if len(h) < k or max(h[7:k]) >= 0.100:
                    continue
                dt = abs(sum(h[:k]) - elapsed)
                dp = abs(other["pace"] - pace)
                if dt > 0.100 or dp > 0.010:
                    continue
                if prev_gap_match and abs(h[k - 2] - prev_g) > 0.010:
                    continue
                if outcome_key == "h10_hit":
                    hc = other.get("h_counts")
                    if hc is not None and (k - 8) < len(hc):
                        o_left = hc[k - 8]
                    else:
                        o_left = h10_left_from_gaps(h, k - 1)
                else:
                    o_left = end60_left_from_gaps(h, k - 1)
                peers.append((dt + 4.0 * dp, int(o_left <= 2)))
            if peers:
                near = sorted(peers, key=lambda x: x[0])[:3]
                matched.append({
                    "fe": rec["fe"],
                    "date": rec["date"],
                    "obs": rec[outcome_key],
                    "exp": mean(x[1] for x in near),
                    "diff": rec[outcome_key] - mean(x[1] for x in near),
                    "n_peers": len(near),
                    "k_click": rec["k_click"],
                })
    return matched


def encounter_bootstrap_ci(items: list[dict], key: str = "diff", seed: int = SEED, n_boot: int = N_BOOT):
    if not items:
        return float("nan"), float("nan"), float("nan"), float("nan"), 0
    by_fe = defaultdict(list)
    for x in items:
        by_fe[x["fe"]].append(x[key])
    fes = sorted(by_fe.keys())
    sums = np.array([sum(by_fe[f]) for f in fes], dtype=np.float64)
    cnts = np.array([len(by_fe[f]) for f in fes], dtype=np.float64)
    pt = float(sums.sum() / cnts.sum())
    if len(fes) == 1:
        return pt, pt, pt, float("nan"), 1
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(fes), size=(n_boot, len(fes)))
    b_vals = sums[idx].sum(axis=1) / np.maximum(cnts[idx].sum(axis=1), 1.0)
    lo, hi = float(np.percentile(b_vals, 2.5)), float(np.percentile(b_vals, 97.5))
    # Leave-one-encounter-out min
    loeo = []
    for i in range(len(fes)):
        d = cnts.sum() - cnts[i]
        if d > 0:
            loeo.append(float((sums.sum() - sums[i]) / d))
    # Also equal-weight across encounters
    return pt, lo, hi, (min(loeo) if loeo else float("nan")), len(fes)


def suffix_permutation_null(records: list[dict], min_k_click: int = 9, n_perm: int = N_PERM, seed: int = SEED):
    """Permute post-click-8 gaps within every eligible train; compare h10 hit rate."""
    elig = [r for r in records if r["edge_ok"] and len(r["gaps"]) >= 9]
    obs_hits = [r["h10_hit"] for r in elig if r["issued"] and r["k_click"] >= min_k_click]
    if not obs_hits:
        return 0, 0.0, 0.0, float("nan")
    obs_rate = float(np.mean(obs_hits))
    rng = np.random.default_rng(seed)
    perm_rates = []
    for _ in range(n_perm):
        hits = []
        for r in elig:
            g = r["gaps"]
            prefix = g[:7]
            suffix = list(g[7:])
            rng.shuffle(suffix)
            gp = prefix + suffix
            ti = next((i for i in range(7, len(gp)) if gp[i] >= 0.100), None)
            if ti is not None and (ti + 2) >= min_k_click:
                hits.append(int(h10_left_from_gaps(gp, ti) <= 2))
        if hits:
            perm_rates.append(float(np.mean(hits)))
    if not perm_rates:
        return len(obs_hits), obs_rate, float("nan"), float("nan")
    arr = np.array(perm_rates)
    p = float((1 + np.sum(arr >= obs_rate)) / (1 + len(arr)))
    return len(obs_hits), obs_rate, float(arr.mean()), p


def summarize_reader(name: str, records: list[dict], label: str) -> list[str]:
    lines = []
    covered = [r for r in records if r["edge_ok"]]
    issued = [r for r in covered if r["issued"]]
    issued12 = [r for r in issued if r["k_click"] >= 12]
    fes = sorted({r["fe"] for r in issued})
    n_probed = sum(1 for r in covered if r["n_probed"] > 0)
    h10_hits = sum(r["h10_hit"] for r in issued)
    e60_hits = sum(r["end60_hit"] for r in issued)
    h10_rate, h10_lo, h10_hi, h10_loeo, n_fe = encounter_bootstrap_ci(issued, key="h10_hit")
    e60_rate, e60_lo, e60_hi, _, _ = encounter_bootstrap_ci(issued, key="end60_hit")

    lines.append(f"--- {label} :: {name} ---")
    lines.append(f"  Eligible (1s covered): {len(covered)} (all incl edge={len(records)}), "
                 f"issued k>=9: {len(issued)} across {len(fes)} enc, issued k>=12: {len(issued12)}, "
                 f"trains with probed clicks: {n_probed}")
    if issued:
        lines.append(f"  Raw h10 hit rate (k>=9):   {h10_hits}/{len(issued)} = {h10_rate:.4f} "
                     f"[{h10_lo:.4f}, {h10_hi:.4f}], LOEO_min={h10_loeo:.4f}")
        lines.append(f"  Raw end60 hit rate (k>=9): {e60_hits}/{len(issued)} = {e60_rate:.4f} "
                     f"[{e60_lo:.4f}, {e60_hi:.4f}]")
    if issued12:
        h12, l12, hi12, loeo12, nfe12 = encounter_bootstrap_ci(issued12, key="h10_hit")
        lines.append(f"  Raw h10 hit rate (k>=12):  {sum(r['h10_hit'] for r in issued12)}/{len(issued12)} = "
                     f"{h12:.4f} [{l12:.4f}, {hi12:.4f}] ({nfe12} enc, LOEO_min={loeo12:.4f})")

    # Matched-peer comparisons (within field_encounter)
    for tag, pgm, mk, ok in [
        ("Std W01 peers h10 (k>=9)", False, 9, "h10_hit"),
        ("Std W01 peers end60 (k>=9)", False, 9, "end60_hit"),
        ("Std W01 peers h10 (k>=12)", False, 12, "h10_hit"),
        ("Prev-gap +-10ms h10 (k>=9)", True, 9, "h10_hit"),
        ("Prev-gap +-10ms h10 (k>=12)", True, 12, "h10_hit"),
    ]:
        mp = match_peers(records, prev_gap_match=pgm, min_k_click=mk, outcome_key=ok, group_by_enc=True)
        if not mp:
            lines.append(f"  {tag:28s}: 0 matched")
            continue
        obs_s = sum(x["obs"] for x in mp)
        exp_s = sum(x["exp"] for x in mp)
        pt, lo, hi, loeo, nf = encounter_bootstrap_ci(mp, key="diff")
        lines.append(f"  {tag:28s}: {obs_s}/{len(mp)} vs {exp_s:.2f} exp | "
                     f"excess={pt:+.4f} [{lo:+.4f}, {hi:+.4f}] ({nf} enc, LOEO_min={loeo:+.4f})")

    # Suffix permutation null (k>=9 and k>=12)
    for mk in (9, 12):
        n_o, r_o, r_p, pv = suffix_permutation_null(records, min_k_click=mk)
        if n_o:
            lines.append(f"  Suffix-perm h10 (k>={mk}): obs={r_o:.4f} vs null={r_p:.4f} (n={n_o}, p={pv:.4g})")

    # Attribution audit (Stage 1)
    if issued:
        n_rival_any = sum(1 for r in issued if r["rival_1s"] > 0)
        n_ambig_any = sum(1 for r in issued if r["ambig_1s"] > 0)
        n_flip_if_ambig = sum(1 for r in issued if r["h10_hit"] == 1 and (r["h10_left"] + r["ambig_1s"]) > 2)
        n_flip_if_rival = sum(1 for r in issued if r["h10_hit"] == 1 and (r["h10_left"] + r["rival_1s"]) > 2)
        lines.append(f"  Attribution audit (1.0s post-trig): "
                     f"same_clicks_mean={np.mean([r['same_1s'] for r in issued]):.2f}, "
                     f"ambig(0.2-0.5ms) in {n_ambig_any}/{len(issued)} (flips<=2->{n_flip_if_ambig}), "
                     f"rival(>0.5ms) in {n_rival_any}/{len(issued)} (flips<=2->{n_flip_if_rival})")
    return lines


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--csv", type=Path, nargs="+", required=True)
    ap.add_argument("--label", type=str, default="TEST")
    ap.add_argument("--out", type=Path, default=None)
    args = ap.parse_args()

    out_lines = [f"=== S08 CAUSAL 6-CH W01 REPORT: {args.label} ==="]
    for reader in ("r1_raw", "r1_prb", "r2"):
        recs = load_reader_trains(args.csv, reader)
        out_lines.extend(summarize_reader(reader, recs, args.label))
        out_lines.append("")

    # Per-encounter breakdown for r1_prb
    recs_prb = load_reader_trains(args.csv, "r1_prb")
    by_fe = defaultdict(list)
    for r in recs_prb:
        by_fe[r["fe"]].append(r)
    out_lines.append(f"--- Per-encounter breakdown ({args.label}, r1_prb) ---")
    for fe in sorted(by_fe):
        items = by_fe[fe]
        cov = [x for x in items if x["edge_ok"]]
        iss = [x for x in cov if x["issued"]]
        h = sum(x["h10_hit"] for x in iss)
        i12 = [x for x in iss if x["k_click"] >= 12]
        h12 = sum(x["h10_hit"] for x in i12)
        out_lines.append(f"  {fe:10s}: elig={len(cov):3d}, issued_k9={len(iss):3d} (hits={h:3d}), "
                         f"issued_k12={len(i12):2d} (hits={h12:2d})")

    text = "\n".join(out_lines) + "\n"
    print(text, end="")
    if args.out is not None:
        args.out.write_text(text, encoding="utf-8")


if __name__ == "__main__":
    main()
