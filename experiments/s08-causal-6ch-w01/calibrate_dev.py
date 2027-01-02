#!/usr/bin/env python3
"""DEV-only (2017-07-19) causal truncation self-test and 300-call planted 6-ch calibration.

Strictly uses ONLY DEV (field_encounter 1706-58, date 20170719) audio.
Tests:
1. Causal equivalence: truncating a 3-min DEV block at t_trigger + 0.025 s yields
   IDENTICAL Reader 1 (raw & probed) W01 trigger click and gap as running on full block.
2. Planted 3-channel rapid calls (300 total: 100 true rapid endings, 100 continuing
   controls with 3-8 clicks past >=100 ms gap, 100 shuffled-gap nulls) injected into
   real DEV 3-ch background noise at realistic SNR & TDOA `(dt_ab, delay_ms)`.
   Reports Reader 1 (raw & probed) and Reader 2 sensitivity, false-positive rate,
   and shuffled-gap null excess.
"""
from __future__ import annotations

import argparse
import csv
import json
import sys
from pathlib import Path
from statistics import median

import numpy as np
from scipy.signal import sosfilt

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import extract_causal_6ch as E  # noqa: E402
import score as S  # noqa: E402

FS = E.FS
SEED = 20261228


def load_dev_3min_audio(manifest_path: Path, tmp_dir: Path, n_min: int = 4, start_idx: int = 0):
    with manifest_path.open(newline="", encoding="utf-8") as fh:
        rows = [r for r in csv.DictReader(fh) if r["block_id"] == "2017-07-19_b001"]
    rows = sorted(rows, key=lambda r: int(r["start_s"]))[start_idx: start_idx + n_min]
    ref = rows[0]
    pa, pb, fc = int(ref["pair_a"]), int(ref["pair_b"]), int(ref["far_c"])
    ratio = float(ref["ratio"])
    delay_full_ms = float(ref["delay_full_ms"])

    x_parts, y_parts = [], []
    zi = np.zeros((E.SOS.shape[0], 3, 2), dtype=np.float64)
    for r in rows:
        dst = tmp_dir / r["file"]
        E.download_flac(r["gcs_path"], dst, expected_md5=r["md5"])
        x3 = E.decode_3ch(dst, pa, pb, fc, sr_out=FS)
        y3 = np.empty_like(x3)
        for ch in range(3):
            y3[ch], zi[:, ch, :] = sosfilt(E.SOS, x3[ch], zi=zi[:, ch, :])
        x_parts.append(x3)
        y_parts.append(y3)
    return np.concatenate(x_parts, axis=1), np.concatenate(y_parts, axis=1), ratio, delay_full_ms


def run_causal_truncation_test(x3: np.ndarray, y3: np.ndarray, ratio: float, delay_full_ms: float, cfg: dict) -> dict:
    """Verify bit-for-bit causal trigger decision under truncation at t_trig + 0.025 s
    for BOTH r1_raw AND r1_prb (with causal in-gap missed-click probe)."""
    def run_prb(tr_list, y_arr):
        prb = [dict(tr_list[0])]
        for idx in range(1, len(tr_list)):
            cc = tr_list[idx]
            if len(prb) >= 8:
                gap = cc["t"] - prb[-1]["t"]
                if gap >= 0.100:
                    gs = np.diff([x["t"] for x in prb])
                    g_with = np.append(gs, gap)
                    if len(g_with) >= 8 and E.W.opening(g_with) is not None:
                        rec = E.probe_gap_causal(y_arr, 0.0, prb[-1]["t"], cc["t"], list(gs), prb, cfg)
                        if rec:
                            prb.extend(rec)
            prb.append(dict(cc))
        return prb

    clicks_full, _ = E.detect_clicks_in_minute(x3, y3, 0.0, ratio, delay_full_ms, cfg)
    trains_full = E.segment_online(clicks_full, cfg)
    checked_raw = matched_raw = 0
    checked_prb = matched_prb = 0
    mismatches = []
    for tr in trains_full:
        if len(tr) < 9:
            continue
        g = np.diff([c["t"] for c in tr])
        if E.W.opening(g) is None:
            continue
        trig_i_raw = next((i for i in range(7, len(g)) if g[i] >= 0.100), None)
        if trig_i_raw is None:
            continue
        tr_prb = run_prb(tr, y3)
        gp = np.diff([c["t"] for c in tr_prb])
        trig_i_prb = next((i for i in range(7, len(gp)) if gp[i] >= 0.100), None)

        # Test r1_raw truncation at t_trig_raw + probe_ahead_s
        t_trig = tr[trig_i_raw + 1]["t"]
        n_cut = min(x3.shape[1], int(round((t_trig + cfg["probe_ahead_s"]) * FS)))
        if n_cut > int(1.0 * FS):
            clicks_cut, _ = E.detect_clicks_in_minute(x3[:, :n_cut], y3[:, :n_cut], 0.0, ratio, delay_full_ms, cfg)
            trains_cut = E.segment_online(clicks_cut, cfg)
            base_ts = [c["t"] for c in tr[:9]]
            cand = max(
                trains_cut,
                key=lambda tc: sum(1 for bt in base_ts if any(abs(cc["t"] - bt) < 0.002 for cc in tc)),
                default=None,
            )
            ov = sum(1 for bt in base_ts if any(abs(cc["t"] - bt) < 0.002 for cc in cand)) if cand else 0
            if cand is not None and ov >= 7:
                gc = np.diff([c["t"] for c in cand])
                ti_cut = next((i for i in range(7, len(gc)) if gc[i] >= 0.100), None)
                checked_raw += 1
                if ti_cut == trig_i_raw and abs(cand[ti_cut + 1]["t"] - t_trig) < 1e-4:
                    matched_raw += 1
                else:
                    mismatches.append(("raw", round(t_trig, 4), trig_i_raw, ti_cut, ov))

        # Test r1_prb truncation at t_trig_prb + probe_ahead_s
        if trig_i_prb is not None:
            t_trig_p = tr_prb[trig_i_prb + 1]["t"]
            n_cut_p = min(x3.shape[1], int(round((t_trig_p + cfg["probe_ahead_s"]) * FS)))
            if n_cut_p > int(1.0 * FS):
                clicks_cut_p, _ = E.detect_clicks_in_minute(x3[:, :n_cut_p], y3[:, :n_cut_p], 0.0, ratio, delay_full_ms, cfg)
                trains_cut_p = E.segment_online(clicks_cut_p, cfg)
                base_ts = [c["t"] for c in tr[:9]]
                cand_p = max(
                    trains_cut_p,
                    key=lambda tc: sum(1 for bt in base_ts if any(abs(cc["t"] - bt) < 0.002 for cc in tc)),
                    default=None,
                )
                ov_p = sum(1 for bt in base_ts if any(abs(cc["t"] - bt) < 0.002 for cc in cand_p)) if cand_p else 0
                if cand_p is not None and ov_p >= 7:
                    cand_prb = run_prb(cand_p, y3[:, :n_cut_p])
                    gcp = np.diff([c["t"] for c in cand_prb])
                    tip_cut = next((i for i in range(7, len(gcp)) if gcp[i] >= 0.100), None)
                    checked_prb += 1
                    if tip_cut == trig_i_prb and abs(cand_prb[tip_cut + 1]["t"] - t_trig_p) < 1e-4:
                        matched_prb += 1
                    else:
                        mismatches.append(("prb", round(t_trig_p, 4), trig_i_prb, tip_cut, ov_p))
    return {
        "checked_raw": checked_raw, "matched_raw": matched_raw,
        "checked_prb": checked_prb, "matched_prb": matched_prb,
        "mismatches": mismatches,
    }


def extract_dev_templates(x3: np.ndarray, y3: np.ndarray, ratio: float, delay_full_ms: float, cfg: dict):
    """Grab clean isolated high-SNR click waveforms from DEV for realistic planting."""
    clicks, _ = E.detect_clicks_in_minute(x3, y3, 0.0, ratio, delay_full_ms, cfg)
    clicks_sorted = sorted(clicks, key=lambda c: -c["snr_db"])
    tpls = []
    half_pre, half_post = 60, 140
    for c in clicks_sorted:
        pk = int(round(c["t"] * FS))
        if c["snr_db"] < 18.0:
            continue
        if pk < half_pre + 1000 or pk + half_post + 1000 >= y3.shape[1]:
            continue
        snip_raw = x3[0, pk - half_pre: pk + half_post].astype(np.float64)
        snip_filt = y3[0, pk - half_pre: pk + half_post].astype(np.float64)
        norm_f = float(np.sqrt(snip_filt @ snip_filt))
        if norm_f <= 1e-12:
            continue
        tpls.append((snip_raw / norm_f, snip_filt / norm_f, half_pre))
        if len(tpls) >= 40:
            break
    return tpls


def make_rhythm(kind: str, rng: np.random.Generator) -> tuple[list[float], int]:
    """Generate synthetic rapid coda inter-click gaps (s) and index of trigger gap (>=100 ms)."""
    pace = float(rng.uniform(0.036, 0.054))
    n_pre = int(rng.integers(8, 13))  # trigger gap at index 7..11 (click 9..13)
    pre = [float(pace * rng.uniform(0.84, 1.16)) for _ in range(n_pre)]
    # Slight realistic slowing before trigger on some calls
    trig_gap = float(rng.uniform(0.110, 0.210))
    if kind == "ending":
        # True W01 ending: 0, 1, or 2 clicks left
        n_left = int(rng.choice([0, 1, 2], p=[0.30, 0.45, 0.25]))
        tail = [float(rng.uniform(0.115, 0.240)) for _ in range(n_left)]
        return pre + [trig_gap] + tail, n_pre
    elif kind == "continuing":
        # True miss: 3 to 8 clicks continue past trigger gap
        n_left = int(rng.integers(3, 9))
        tail = [float(rng.uniform(0.105, 0.210)) for _ in range(n_left)]
        return pre + [trig_gap] + tail, n_pre
    else:
        # Shuffled-gap null: random placement of short and long gaps (trigger uninformative)
        n_left = int(rng.integers(0, 7))
        pool = pre + [trig_gap] + [float(rng.uniform(0.105, 0.210)) for _ in range(n_left)]
        head = pool[:7]
        tail_pool = pool[7:]
        rng.shuffle(tail_pool)
        gaps = head + tail_pool
        ti = next((i for i in range(7, len(gaps)) if gaps[i] >= 0.100), -1)
        return gaps, ti


def plant_and_score(x3_bg: np.ndarray, y3_bg: np.ndarray, tpls, ratio: float, delay_full_ms: float, cfg: dict, n_each: int = 100):
    """Plant 300 3-channel rapid calls into real DEV background and score causally."""
    rng = np.random.default_rng(SEED)
    bg_rms = float(np.median(np.abs(y3_bg[0])) / 0.6745)
    n_bg = x3_bg.shape[1]

    # Pre-screen quiet background slots (avoid clipping edges)
    slot_len = int(4.5 * FS)
    n_slots = max(1, (n_bg - slot_len - 2000) // (int(2.0 * FS)))
    stats = {
        "ending": {"n": 0, "detected": 0, "r1_raw_hit": 0, "r1_prb_hit": 0, "r2_hit": 0, "r1_raw_iss": 0, "r1_prb_iss": 0, "r2_iss": 0},
        "continuing": {"n": 0, "detected": 0, "r1_raw_wrong_ok": 0, "r1_prb_wrong_ok": 0, "r2_wrong_ok": 0, "r1_raw_iss": 0, "r1_prb_iss": 0, "r2_iss": 0, "post_rec_frac_r1": [], "post_rec_frac_r2": []},
        "null": {"records_r1_prb": [], "records_r2": []},
    }
    for kind in ("ending", "continuing", "null"):
        for idx in range(n_each):
            gaps, true_ti = make_rhythm(kind, rng)
            if true_ti < 7:
                continue
            # Random physical bearing well away from end-fire
            true_delay_ms = float(rng.uniform(2.0, delay_full_ms - 3.0) * rng.choice([-1.0, 1.0]))
            dt_far = int(round(true_delay_ms / 1000.0 * FS))
            dt_ab = int(round(dt_far / ratio))
            # Realistic SNR (14-24 dB above background noise)
            snr_db = float(rng.uniform(14.0, 24.0))
            amp = bg_rms * (10.0 ** (snr_db / 20.0)) * np.sqrt(18.0)

            s_start = int(rng.integers(2000, max(2001, n_bg - slot_len - 2000)))
            xc = x3_bg[:, s_start: s_start + slot_len].copy()
            yc = y3_bg[:, s_start: s_start + slot_len].copy()

            raw_w, filt_w, hp = tpls[int(rng.integers(0, len(tpls)))]
            t_cur = 1.2
            click_times = [t_cur]
            for gg in gaps:
                t_cur += gg
                click_times.append(t_cur)
            if click_times[-1] + 1.2 >= slot_len / FS:
                continue

            # Inject click waveform across all 3 channels at exact physical TDOA (dt_ab, dt_far)
            for ci, tt in enumerate(click_times):
                pk = int(round(tt * FS))
                # Gentle amplitude taper (+-2.5 dB jitter, slight fade at very end)
                jit = 10.0 ** (float(rng.uniform(-2.0, 2.0)) / 20.0)
                fade = 0.85 if ci >= len(click_times) - 2 else 1.0
                a = amp * jit * fade
                for ch, off in ((0, 0), (1, dt_ab), (2, dt_far)):
                    p0 = pk + off - hp
                    p1 = p0 + len(raw_w)
                    if 0 <= p0 and p1 <= xc.shape[1]:
                        xc[ch, p0:p1] += (a * raw_w).astype(np.float32)
                        yc[ch, p0:p1] += (a * filt_w).astype(np.float32)

            clicks, _ = E.detect_clicks_in_minute(xc, yc, 0.0, ratio, delay_full_ms, cfg)
            # Match injected clicks near true bearing (+-0.35 ms)
            near = [c for c in clicks if abs(c["delay_ms"] - true_delay_ms) <= 0.35 and c["t"] >= 1.1]
            trains = E.segment_online(near, cfg)
            # Pick train matching first click best
            best_tr = None
            best_ov = 0
            for tr in trains:
                ov = sum(1 for tt in click_times[:9] if any(abs(c["t"] - tt) < 0.004 for c in tr))
                if ov > best_ov:
                    best_ov = ov
                    best_tr = tr

            if kind in ("ending", "continuing"):
                stats[kind]["n"] += 1
            if best_tr is None or len(best_tr) < 9 or best_ov < 7:
                continue
            g_raw = np.diff([c["t"] for c in best_tr])
            if E.W.opening(g_raw) is None:
                continue

            # Causal gap probe on R1 (including click-9 trigger gap)
            prb = [dict(best_tr[0])]
            for ci in range(1, len(best_tr)):
                cc = best_tr[ci]
                if len(prb) >= 8:
                    gap = cc["t"] - prb[-1]["t"]
                    if gap >= 0.100:
                        gs = np.diff([x["t"] for x in prb])
                        g_with = np.append(gs, gap)
                        if len(g_with) >= 8 and E.W.opening(g_with) is not None:
                            rec = E.probe_gap_causal(yc, 0.0, prb[-1]["t"], cc["t"], list(gs), prb, cfg)
                            if rec:
                                prb.extend(rec)
                prb.append(dict(cc))

            r2_ts, _ = E.reader2_beamform_follow(yc, 0.0, best_tr[:9], cfg)

            r1r = E.eval_w01_stream([c["t"] for c in best_tr])
            r1p = E.eval_w01_stream([c["t"] for c in prb])
            r2r = E.eval_w01_stream(r2_ts)

            true_left = len(gaps) - (true_ti + 1)
            t_trig_true = click_times[true_ti + 1]
            post_true = [tt for tt in click_times[true_ti + 2:] if tt <= t_trig_true + 1.00]

            if kind == "ending":
                stats[kind]["detected"] += 1
                if r1r["word"] in ("right", "wrong"):
                    stats[kind]["r1_raw_iss"] += 1
                    stats[kind]["r1_raw_hit"] += int(r1r["word"] == "right")
                if r1p["word"] in ("right", "wrong"):
                    stats[kind]["r1_prb_iss"] += 1
                    stats[kind]["r1_prb_hit"] += int(r1p["word"] == "right")
                if r2r["word"] in ("right", "wrong"):
                    stats[kind]["r2_iss"] += 1
                    stats[kind]["r2_hit"] += int(r2r["word"] == "right")
            elif kind == "continuing":
                stats[kind]["detected"] += 1
                if r1r["word"] in ("right", "wrong"):
                    stats[kind]["r1_raw_iss"] += 1
                    stats[kind]["r1_raw_wrong_ok"] += int(r1r["word"] == "wrong")
                if r1p["word"] in ("right", "wrong"):
                    stats[kind]["r1_prb_iss"] += 1
                    stats[kind]["r1_prb_wrong_ok"] += int(r1p["word"] == "wrong")
                if r2r["word"] in ("right", "wrong"):
                    stats[kind]["r2_iss"] += 1
                    stats[kind]["r2_wrong_ok"] += int(r2r["word"] == "wrong")
                if post_true:
                    f1 = sum(1 for tt in post_true if any(abs(c["t"] - tt) < 0.004 for c in prb)) / len(post_true)
                    f2 = sum(1 for tt in post_true if any(abs(t2 - tt) < 0.004 for t2 in r2_ts)) / len(post_true)
                    stats[kind]["post_rec_frac_r1"].append(f1)
                    stats[kind]["post_rec_frac_r2"].append(f2)
            else:
                for label, ts in (("records_r1_prb", [c["t"] for c in prb]), ("records_r2", r2_ts)):
                    gg = list(np.diff(ts))
                    op = S.opening_pace(gg)
                    if op is None:
                        continue
                    ti = next((i for i in range(7, len(gg)) if gg[i] >= 0.100), None)
                    rec = {
                        "fe": "NULL", "date": "NULL", "block_id": "NULL", "train_id": f"n{idx}",
                        "gaps": gg, "pace": op, "issued": ti is not None,
                        "k": (ti + 1) if ti is not None else None,
                        "k_click": (ti + 2) if ti is not None else None,
                        "trig_i": ti, "edge_ok": True,
                        "prev_gap": gg[ti - 1] if ti is not None else None,
                        "elapsed": sum(gg[:ti + 1]) if ti is not None else None,
                        "h10_hit": int(S.h10_left_from_gaps(gg, ti) <= 2) if ti is not None else 0,
                    }
                    stats["null"][label].append(rec)

    # Summarize null excess using standard peer matching
    null_out = {}
    for label in ("records_r1_prb", "records_r2"):
        mp = S.match_peers(stats["null"][label], prev_gap_match=False, min_k_click=9, outcome_key="h10_hit", group_by_enc=False)
        if mp:
            diffs = np.array([x["diff"] for x in mp])
            rng_b = np.random.default_rng(SEED)
            bs = rng_b.choice(diffs, size=(4000, len(diffs)), replace=True).mean(axis=1)
            null_out[label] = {
                "n_matched": len(mp),
                "excess": round(float(diffs.mean()), 4),
                "ci95": [round(float(np.percentile(bs, 2.5)), 4), round(float(np.percentile(bs, 97.5)), 4)],
            }
        else:
            null_out[label] = {"n_matched": 0}

    cont = stats["continuing"]
    end = stats["ending"]
    out = {
        "ending": {
            "n_planted": end["n"], "n_detected": end["detected"],
            "r1_raw_right_of_iss": f"{end['r1_raw_hit']}/{end['r1_raw_iss']}",
            "r1_prb_right_of_iss": f"{end['r1_prb_hit']}/{end['r1_prb_iss']}",
            "r2_right_of_iss": f"{end['r2_hit']}/{end['r2_iss']}",
        },
        "continuing": {
            "n_planted": cont["n"], "n_detected": cont["detected"],
            "r1_raw_wrong_of_iss": f"{cont['r1_raw_wrong_ok']}/{cont['r1_raw_iss']}",
            "r1_prb_wrong_of_iss": f"{cont['r1_prb_wrong_ok']}/{cont['r1_prb_iss']}",
            "r2_wrong_of_iss": f"{cont['r2_wrong_ok']}/{cont['r2_iss']}",
            "post_click_recovery_r1": round(float(np.mean(cont["post_rec_frac_r1"])), 4) if cont["post_rec_frac_r1"] else 0.0,
            "post_click_recovery_r2": round(float(np.mean(cont["post_rec_frac_r2"])), 4) if cont["post_rec_frac_r2"] else 0.0,
        },
        "shuffled_gap_null": null_out,
    }
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--manifest", type=Path, default=HERE / "dev_manifest.csv")
    ap.add_argument("--tmp-dir", type=Path, default=Path("/tmp/w2h_s08_w01/dev_cal"))
    ap.add_argument("--n-min", type=int, default=4)
    ap.add_argument("--start-idx", type=int, default=27)
    ap.add_argument("--n-each", type=int, default=100)
    ap.add_argument("--out", type=Path, default=HERE / "dev_calibration.json")
    args = ap.parse_args()

    cfg = dict(E.DEFAULT_CFG)
    print(f"[DEV] Loading {args.n_min} consecutive minutes (start_idx={args.start_idx}) from {args.manifest}...", flush=True)
    x3, y3, ratio, delay_full_ms = load_dev_3min_audio(args.manifest, args.tmp_dir, n_min=args.n_min, start_idx=args.start_idx)
    print(f"[DEV] Loaded {x3.shape[1]/FS:.1f} s audio (ratio={ratio}, delay_full_ms={delay_full_ms})", flush=True)

    print("[DEV] Running causal truncation self-test...", flush=True)
    ct = run_causal_truncation_test(x3, y3, ratio, delay_full_ms, cfg)
    print(f"  Causal self-test: raw {ct['matched_raw']}/{ct['checked_raw']}, prb {ct['matched_prb']}/{ct['checked_prb']}, mismatches={ct['mismatches']}", flush=True)

    print("[DEV] Extracting real click templates for planting...", flush=True)
    tpls = extract_dev_templates(x3, y3, ratio, delay_full_ms, cfg)
    print(f"  Extracted {len(tpls)} clean high-SNR templates", flush=True)

    print(f"[DEV] Planting {3*args.n_each} 3-ch rapid calls into real DEV noise...", flush=True)
    cal = plant_and_score(x3, y3, tpls, ratio, delay_full_ms, cfg, n_each=args.n_each)
    res = {"cfg": cfg, "causal_selftest": ct, "n_templates": len(tpls), "planted": cal}
    args.out.write_text(json.dumps(res, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(res, indent=2))

    # Clean up downloaded DEV calibration FLACs
    for p in args.tmp_dir.glob("*.flac"):
        p.unlink(missing_ok=True)


if __name__ == "__main__":
    main()
