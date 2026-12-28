#!/usr/bin/env python3
"""Evaluate T-2994 deep-caller targets with v2 coda-stacked IPI estimator.

DO NOT RUN until pre-scoring gate.py and blind 3-lens review.py both PASS and val_summary.json
has validation_status != 'FAILED'. Evaluates two strictly separated strata:
  - exploratory_reanalysis: 3 previously opened PHR_B files covering all 3 T-2994 level exchanges
    (aside.py NEAR=120 s / SAME=12 ms: enc32 4 level + 2 diag, enc33 2 level, enc51 4 level).
  - unopened_in_task: 5 PHR_B files NOT opened in this task (prior direct-only 1.9-5.0 ms spacings
    exist in experiments/echo-tells-who/{known,test}-read.csv and are cross-checked explicitly):
    1 close diving exchange (enc35_20200623_0246: 2 down calls 3.5 s / 3.3 ms apart + 1 diag)
    and 8 same-encounter non-exchange deep calls (in_exchange=0) for dual-path cross-check.
"""
from __future__ import annotations

import base64
import bisect
import csv
import hashlib
import json
import math
import pathlib
import sys
import tempfile
import time
import urllib.parse
import urllib.request

import soundfile as sf

HERE = pathlib.Path(__file__).resolve().parent
REPO_ROOT = HERE.parent.parent
sys.path.insert(0, str(HERE))
import stack_estimator as se

BUCKET_PUB = "https://storage.googleapis.com/noaa-passive-bioacoustic/"
NOISE_OFFSETS_S = (-0.150, -0.250, -0.350, -0.450, -0.550, -0.650)
NOISE_GUARD_PRE_S = 0.025
NOISE_GUARD_POST_S = 0.045

NEAR_EXCHANGE_S = 120.0
SAME_EXCHANGE_MS = 12.0

# (stratum, file_name, group_id, call_start_s, echo_ms, way, eye_t2994, z_h_m)
# in_exchange and role are computed strictly via T-2994 aside.py NEAR=120 s / SAME=12 ms rule.
TARGETS = [
    # Exploratory re-analysis (previously opened in v1; exact 3 T-2994 level exchanges + 2 diagnostics)
    ("exploratory_reanalysis", "PHR_B_13_200603_054500.x.flac", "enc32_20200603_0558", 834.7672, 226.8, "level", "call", 990.0),
    ("exploratory_reanalysis", "PHR_B_13_200603_054500.x.flac", "enc32_20200603_0558", 854.0570, 226.6, "level", "call", 990.0),
    ("exploratory_reanalysis", "PHR_B_13_200603_054500.x.flac", "enc32_20200603_0558", 892.7896, 224.4, "level", "call", 990.0),
    ("exploratory_reanalysis", "PHR_B_13_200603_054500.x.flac", "enc32_20200603_0558", 900.8727, 217.2, "cannot_tell", "not", 990.0),
    ("exploratory_reanalysis", "PHR_B_13_200603_054500.x.flac", "enc32_20200603_0558", 906.9058, 225.8, "level", "call", 990.0),
    ("exploratory_reanalysis", "PHR_B_13_200603_054500.x.flac", "enc32_20200603_0558", 1668.1332, 305.3, "level", "call", 990.0),
    ("exploratory_reanalysis", "PHR_B_13_200607_214615.x.flac", "enc33_20200607_2146", 15.3206, 142.7, "level", "call", 990.0),
    ("exploratory_reanalysis", "PHR_B_13_200607_214615.x.flac", "enc33_20200607_2146", 24.6944, 143.4, "level", "call", 990.0),
    ("exploratory_reanalysis", "PHR_B_16_240315_144230.x.flac", "enc51_20240315_1517", 2073.0827, 155.0, "level", "call", 1163.0),
    ("exploratory_reanalysis", "PHR_B_16_240315_144230.x.flac", "enc51_20240315_1517", 2074.7542, 155.3, "level", "call", 1163.0),
    ("exploratory_reanalysis", "PHR_B_16_240315_144230.x.flac", "enc51_20240315_1517", 2181.0738, 162.5, "level", "call", 1163.0),
    ("exploratory_reanalysis", "PHR_B_16_240315_144230.x.flac", "enc51_20240315_1517", 2184.3944, 165.1, "level", "call", 1163.0),
    # Unopened in this task (prior direct-only spacings exist in experiments/echo-tells-who)
    ("unopened_in_task", "PHR_B_13_200611_223845.x.flac", "enc34_20200611_2238", 43.1673, 115.4, "level", "call", 990.0),
    ("unopened_in_task", "PHR_B_13_200611_223845.x.flac", "enc34_20200611_2238", 1684.0882, 158.9, "level", "call", 990.0),
    ("unopened_in_task", "PHR_B_13_200611_231615.x.flac", "enc34_20200611_2316", 768.3399, 269.5, "cannot_tell", "call", 990.0),
    ("unopened_in_task", "PHR_B_13_200611_231615.x.flac", "enc34_20200611_2316", 772.0029, 246.7, "level", "call", 990.0),
    ("unopened_in_task", "PHR_B_13_200623_024615.x.flac", "enc35_20200623_0246", 1919.2159, 115.2, "down", "call", 990.0),
    ("unopened_in_task", "PHR_B_13_200623_024615.x.flac", "enc35_20200623_0246", 2232.5510, 292.6, "down", "call", 990.0),
    ("unopened_in_task", "PHR_B_13_200623_024615.x.flac", "enc35_20200623_0246", 2236.0277, 295.9, "down", "call", 990.0),
    ("unopened_in_task", "PHR_B_13_200623_032345.x.flac", "enc35_20200623_0323", 69.6463, 221.7, "cannot_tell", "call", 990.0),
    ("unopened_in_task", "PHR_B_13_200623_032345.x.flac", "enc35_20200623_0323", 181.1894, 147.8, "cannot_tell", "call", 990.0),
    ("unopened_in_task", "PHR_B_16_240626_211230.x.flac", "enc55_20240626_2112", 806.3193, 231.8, "cannot_tell", "call", 1163.0),
    ("unopened_in_task", "PHR_B_16_240626_211230.x.flac", "enc55_20240626_2112", 1368.4658, 169.7, "cannot_tell", "call", 1163.0),
]


def _classify_exchange_roles(targets: list[tuple]) -> dict[tuple[str, float], tuple[int, str]]:
    """Assign (in_exchange, role) strictly by T-2994 aside.py rule: eye=='call', same known way,
    consecutive delta_t <= 120 s and |delta_echo| <= 12 ms."""
    roles: dict[tuple[str, float], tuple[int, str]] = {}
    by_grp: dict[tuple[str, str], list[tuple]] = {}
    for t in targets:
        by_grp.setdefault((t[1], t[2]), []).append(t)
    for (_fn, _gid), grp in by_grp.items():
        elig = sorted((t for t in grp if t[6] == "call" and t[5] in ("level", "down")), key=lambda r: r[3])
        clusters: list[list[tuple]] = []
        for r in elig:
            if (
                clusters
                and clusters[-1][-1][5] == r[5]
                and (r[3] - clusters[-1][-1][3]) <= NEAR_EXCHANGE_S
                and abs(r[4] - clusters[-1][-1][4]) <= SAME_EXCHANGE_MS
            ):
                clusters[-1].append(r)
            else:
                clusters.append([r])
        ex_keys = {(r[1], r[3]): (1, f"{r[5]}_exchange") for cl in clusters if len(cl) >= 2 for r in cl}
        has_ex = bool(ex_keys)
        for r in grp:
            k = (r[1], r[3])
            if k in ex_keys:
                roles[k] = ex_keys[k]
            elif has_ex:
                roles[k] = (0, "diag_non_exchange")
            else:
                roles[k] = (0, "encounter_non_exchange")
    return roles


def _load_echo_tells_who() -> dict[tuple[str, float], tuple[float, float]]:
    """Load published direct-only (1.9-5.0 ms) spacings from experiments/echo-tells-who/{known,test}-read.csv."""
    out: dict[tuple[str, float], tuple[float, float]] = {}
    for fn in ("known-read.csv", "test-read.csv"):
        with (REPO_ROOT / "experiments/echo-tells-who" / fn).open(newline="", encoding="utf-8") as f:
            for row in csv.DictReader(f):
                rec = row["recording"]
                t0 = round(float(row["start"]), 4)
                out[(rec, t0)] = (float(row["spacing"]), float(row["hump_at_twice"]))
    return out


def _fmt(v: float | None, nd: int = 4) -> str:
    return "" if (v is None or not math.isfinite(v)) else f"{v:.{nd}f}"


def _write_tsv(path: pathlib.Path, fields: list[str], rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields, delimiter="\t", lineterminator="\n")
        w.writeheader()
        for r in rows:
            w.writerow({k: r.get(k, "") for k in fields})


def _load_recording_meta(names: set[str]) -> dict[str, dict]:
    out: dict[str, dict] = {}
    with (REPO_ROOT / "experiments/deep-callers/recordings.csv").open(newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            fname = row["file"].rsplit("/", 1)[-1]
            if fname in names:
                out[fname] = {
                    "gcs_object": f"pifsc/audio/pipan_200/{row['file']}",
                    "size_bytes": int(row["bytes"]),
                    "gcs_md5": row["md5"],
                    "sha256": row["sha256"],
                }
    missing = names - set(out)
    if missing:
        raise ValueError(f"Missing recordings.csv entries: {sorted(missing)}")
    return out


def _load_catalog_clicks(fname: str) -> tuple[list[float], dict[float, list[float]]]:
    parts = fname.split("_")
    stamp = f"20{parts[3]}_{parts[4].split('.')[0]}"
    dep = f"{parts[0].lower()}_{parts[1].lower()}_{parts[2]}"
    all_t: list[float] = []
    by_start: dict[float, list[float]] = {}
    with (REPO_ROOT / "experiments/who-calls-next/calls.csv").open(newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            if row["deployment"] == dep and row["file"] == stamp:
                t0 = float(row["start"])
                gaps = [float(g) / 1000.0 for g in row["gaps"].split()] if row["gaps"].strip() else []
                times = [t0]
                for g in gaps:
                    times.append(times[-1] + g)
                all_t.extend(times)
                by_start[round(t0, 4)] = times
    all_t.sort()
    return all_t, by_start


def _download_verify(obj: str, size_bytes: int, md5_b64: str, sha256_exp: str, dst: pathlib.Path) -> str:
    url = BUCKET_PUB + urllib.parse.quote(obj)
    req = urllib.request.Request(url, headers={"User-Agent": "whales2human-t261227-c510-v2/1.0"})
    for attempt in range(3):
        hs = hashlib.sha256()
        hm = hashlib.md5()
        nb = 0
        try:
            with urllib.request.urlopen(req, timeout=180) as resp, open(dst, "wb") as f:
                if resp.status != 200:
                    raise OSError(f"HTTP {resp.status}")
                while chunk := resp.read(1 << 20):
                    f.write(chunk)
                    hs.update(chunk)
                    hm.update(chunk)
                    nb += len(chunk)
            if nb != size_bytes:
                raise ValueError(f"size_mismatch:{nb}!={size_bytes}")
            got_md5 = base64.b64encode(hm.digest()).decode("ascii")
            if got_md5 != md5_b64:
                raise ValueError(f"md5_mismatch:{got_md5}!={md5_b64}")
            got_sha = hs.hexdigest()
            if got_sha != sha256_exp:
                raise ValueError(f"sha256_mismatch:{got_sha}!={sha256_exp}")
            return got_sha
        except Exception:
            if attempt == 2:
                raise
            time.sleep(2.0 * (attempt + 1))
    raise RuntimeError("unreachable")


def _pick_quiet_time(
    t_abs: float, echo_ms: float, obstacles: list[float], picked: list[float], bs0: float, bs1: float,
) -> float | None:
    echo_s = echo_ms * 1e-3
    for off in NOISE_OFFSETS_S:
        tn = t_abs + off
        te = tn + echo_s
        if tn - se.PAD_S < bs0 or te + se.PAD_S > bs1:
            continue
        if bisect.bisect_left(obstacles, tn - NOISE_GUARD_PRE_S) != bisect.bisect_right(obstacles, tn + NOISE_GUARD_POST_S):
            continue
        if bisect.bisect_left(obstacles, te - NOISE_GUARD_PRE_S) != bisect.bisect_right(obstacles, te + NOISE_GUARD_POST_S):
            continue
        if any(abs(a - b) < NOISE_GUARD_POST_S for p in picked for a in (tn, te) for b in (p, p + echo_s)):
            continue
        return tn
    return None


def main() -> int:
    out_dir = HERE / "results"
    val_path = out_dir / "val_summary.json"
    if not val_path.is_file():
        print("REFUSED: val_summary.json missing; run validate.py first", file=sys.stderr)
        return 1
    val_rep = json.loads(val_path.read_text(encoding="utf-8"))
    val_status = val_rep.get("validation_status")
    if val_status not in ("VALIDATED", "LIMITED_POWER"):
        print(f"REFUSED: validation_status={val_status!r} blocks T-2994 evaluation", file=sys.stderr)
        return 1

    fnames = sorted({t[1] for t in TARGETS})
    meta_map = _load_recording_meta(set(fnames))
    role_map = _classify_exchange_roles(TARGETS)
    etw_map = _load_echo_tells_who()
    all_calls: list[dict] = []
    all_clicks: list[dict] = []
    all_noise: list[dict] = []

    for fname in fnames:
        m = meta_map[fname]
        parts = fname.split("_")
        stamp = f"20{parts[3]}_{parts[4].split('.')[0]}"
        all_t, by_start = _load_catalog_clicks(fname)
        sub_targets = [t for t in TARGETS if t[1] == fname]
        with tempfile.TemporaryDirectory(prefix="w2h_t2994_v2_") as td:
            dst = pathlib.Path(td) / fname
            sha = _download_verify(m["gcs_object"], m["size_bytes"], m["gcs_md5"], m["sha256"], dst)
            blocks = se.parse_harp_blocks(dst)

            for stratum, _fn, ex_id, call_s, echo_ms, way, _eye, z_h in sub_targets:
                in_ex, role = role_map[(fname, call_s)]
                key = round(call_s, 4)
                if key not in by_start:
                    raise ValueError(f"Missing click times for {fname}@{call_s}")
                click_times = by_start[key]
                blk = next(((s0, s1, sr) for s0, s1, _iso, sr in blocks if s0 <= click_times[0] - 0.8 and click_times[-1] + echo_ms * 1e-3 + 0.8 < s1), None)
                if blk is None:
                    raise ValueError(f"Call {fname}@{call_s} crosses or falls outside HARP continuous block")
                bs0, bs1, sr = blk
                w0 = max(bs0, click_times[0] - 0.8)
                w1 = min(bs1, click_times[-1] + echo_ms * 1e-3 + 0.8)
                x, sr_r = sf.read(str(dst), start=int(round(w0 * sr)), stop=int(round(w1 * sr)), dtype="float64")
                if x.ndim > 1:
                    x = x[:, 0]
                sr_i = int(sr_r)

                csum, caudit = se.process_call_stack(
                    x, sr_i, w0, click_times, echo_ms, z_h,
                    direct_obstacles_abs=all_t,
                    h_lo=10.0, h_hi=14.5, include_alt=True,
                )
                etw_sp, etw_h2 = etw_map[(stamp, key)]
                d_minus_etw = (csum["d_ipi_ms"] - etw_sp) if csum["d_ipi_ms"] is not None else None
                for cr in caudit:
                    all_clicks.append({
                        "stratum": stratum, "file_name": fname, "exchange_id": ex_id,
                        "call_start_s": f"{call_s:.4f}", "click_idx": cr["click_idx"],
                        "t_mark_s": f"{cr['t_mark_s']:.4f}",
                        "d_collision": cr["d_collision"], "e_collision": cr["e_collision"],
                        "d_snr_db": _fmt(cr["d_snr_db"], 4), "e_snr_db": _fmt(cr["e_snr_db"], 4),
                        "echo_lag_ms": _fmt(cr["echo_lag_ms"], 3),
                    })

                all_calls.append({
                    "stratum": stratum, "file_name": fname, "file_sha256": sha,
                    "exchange_id": ex_id, "call_start_s": f"{call_s:.4f}",
                    "in_exchange": in_ex, "role": role,
                    "way_t2994": way, "echo_ms_t2994": f"{echo_ms:.1f}", "z_h_m": f"{z_h:.1f}",
                    "dur_s": f"{csum['dur_s']:.3f}", "dt_drift_ms": f"{csum['dt_drift_ms']:.3f}",
                    "n_clicks": csum["n_clicks"], "n_d_col": csum["n_d_col"], "n_e_col": csum["n_e_col"],
                    "n_d_valid": csum["n_d_valid"], "n_e_valid": csum["n_e_valid"],
                    "d_ipi_ms": _fmt(csum["d_ipi_ms"]), "d_q_ac": _fmt(csum["d_q_ac"], 2),
                    "d_q_cep": _fmt(csum["d_q_cep"], 2), "d_ac_pk": _fmt(csum["d_ac_pk"], 3),
                    "d_guard": csum["d_guard"], "d_loo_ms": _fmt(csum["d_loo_ms"]),
                    "d_jk_ok": csum["d_jk_ok"], "d_conf": csum["d_conf"], "d_reason": csum["d_reason"],
                    "d_top2_ms": _fmt(csum["d_top2_ms"]), "d_top2_q_ac": _fmt(csum["d_top2_q_ac"], 2),
                    "e_ipi_ms": _fmt(csum["e_ipi_ms"]), "e_q_ac": _fmt(csum["e_q_ac"], 2),
                    "e_q_cep": _fmt(csum["e_q_cep"], 2), "e_ac_pk": _fmt(csum["e_ac_pk"], 3),
                    "e_guard": csum["e_guard"], "e_loo_ms": _fmt(csum["e_loo_ms"]),
                    "e_jk_ok": csum["e_jk_ok"], "e_conf": csum["e_conf"], "e_reason": csum["e_reason"],
                    "e_top2_ms": _fmt(csum["e_top2_ms"]), "e_top2_q_ac": _fmt(csum["e_top2_q_ac"], 2),
                    "e_probe_ac": _fmt(csum["e_probe_ac"], 4), "e_probe_q": _fmt(csum["e_probe_q"], 4),
                    "e_probe_lag_ms": _fmt(csum["e_probe_lag_ms"], 3),
                    "d_alt_ms": _fmt(csum["d_alt_ms"]), "d_alt_conf": csum["d_alt_conf"],
                    "e_alt_ms": _fmt(csum["e_alt_ms"]), "e_alt_conf": csum["e_alt_conf"],
                    "seabed_iv_lo_ms": _fmt(csum["seabed_iv_lo_ms"], 3),
                    "seabed_iv_hi_ms": _fmt(csum["seabed_iv_hi_ms"], 3),
                    "seabed_shift": csum["seabed_shift"], "status": csum["status"],
                    "etw_spacing_ms": f"{etw_sp:.2f}", "etw_h2": f"{etw_h2:.1f}",
                    "d_minus_etw_ms": _fmt(d_minus_etw),
                    "d1_ms": _fmt(csum["d1_ms"]), "d2_ms": _fmt(csum["d2_ms"]),
                    "e1_ms": _fmt(csum["e1_ms"]), "e2_ms": _fmt(csum["e2_ms"]),
                    "t3794_nom_abstain": csum["t3794_nom_abstain"],
                    "t3794_nom_union_excl": csum["t3794_nom_union_excl"],
                    "t3794_str_union_excl": csum["t3794_str_union_excl"],
                })

                # Matched call-level stacked quiet-window control (same D+E stack rule, both D and E clear of obstacles)
                noise_obs = sorted(all_t + [t + echo_ms * 1e-3 for t in click_times])
                q_times: list[float] = []
                for t_abs in click_times:
                    qt = _pick_quiet_time(t_abs, echo_ms, noise_obs, q_times, w0, w1)
                    if qt is not None:
                        q_times.append(qt)
                q_d_cuts = [c for qt in q_times if (c := se.extract_click_cut(x, sr_i, qt - w0, se.SEARCH_DIRECT_S)) is not None]
                q_e_cuts = [c for qt in q_times if (c := se.extract_click_cut(x, sr_i, qt + echo_ms * 1e-3 - w0, se.SEARCH_ECHO_S)) is not None]
                qd = se.stack_coda_path(q_d_cuts, sr_i)
                qe = se.stack_coda_path(q_e_cuts, sr_i)
                q_dual = int(
                    qd["conf"] == "confident" and qe["conf"] == "confident"
                    and round(abs(qd["ipi_ms"] - qe["ipi_ms"]), 6) <= se.MATCH_TOL_MS
                )
                all_noise.append({
                    "stratum": stratum, "file_name": fname, "exchange_id": ex_id,
                    "call_start_s": f"{call_s:.4f}", "n_quiet": len(q_times),
                    "d_conf": qd["conf"], "d_ipi_ms": _fmt(qd["ipi_ms"]),
                    "e_conf": qe["conf"], "e_ipi_ms": _fmt(qe["ipi_ms"]),
                    "noise_verified_dual": q_dual,
                })

    _write_tsv(out_dir / "t2994_calls.tsv", list(all_calls[0].keys()), all_calls)
    _write_tsv(out_dir / "t2994_click_lags.tsv", list(all_clicks[0].keys()), all_clicks)
    _write_tsv(out_dir / "t2994_noise_calls.tsv", list(all_noise[0].keys()), all_noise)

    calls_num = [{**r, "d_ipi_ms": float(r["d_ipi_ms"]) if r["d_ipi_ms"] else None} for r in all_calls]
    strata_sum: dict[str, dict] = {}
    for st_name in ("exploratory_reanalysis", "unopened_in_task"):
        sub_all = [r for r in calls_num if r["stratum"] == st_name]
        prim = [r for r in sub_all if r["in_exchange"] == 1]
        n_sub = [r for r in all_noise if r["stratum"] == st_name]
        n_noise_usable = sum(1 for r in n_sub if int(r["n_quiet"]) >= se.MIN_CLEAN_CLICKS)
        n_noise_vd = sum(int(r["noise_verified_dual"]) for r in n_sub)
        noise_ok = n_noise_vd == 0 and n_noise_usable >= (len(n_sub) + 1) // 2
        ex_ids = sorted({r["exchange_id"] for r in prim})
        ex_map = {
            ex_id: se.exchange_verdict([r for r in sub_all if r["exchange_id"] == ex_id], noise_ok=noise_ok)
            for ex_id in ex_ids
        }
        vd_all = [r for r in sub_all if r["status"] == "verified_dual"]
        etw_agree = sum(1 for r in vd_all if r["d_minus_etw_ms"] != "" and round(abs(float(r["d_minus_etw_ms"])), 6) <= se.MATCH_TOL_MS)
        strata_sum[st_name] = {
            "n_exchange_calls": len(prim),
            "n_non_exchange_calls": len(sub_all) - len(prim),
            "n_all_verified_dual": len(vd_all),
            "n_ex_verified_dual": sum(1 for r in prim if r["status"] == "verified_dual"),
            "n_ex_shifted_seabed": sum(1 for r in prim if r["status"] == "shifted_seabed"),
            "n_ex_disagreed_other": sum(1 for r in prim if r["status"] == "disagreed_other"),
            "n_ex_direct_only_conf": sum(1 for r in prim if r["status"] == "direct_only_conf"),
            "n_ex_unclear": sum(1 for r in prim if r["status"] == "unclear"),
            "n_vd_etw_agree_015": etw_agree,
            "n_noise_calls": len(n_sub),
            "n_noise_usable": n_noise_usable,
            "n_noise_verified_dual": n_noise_vd,
            "noise_control_passed": noise_ok,
            "exchanges": ex_map,
        }

    summary = {"validation_status": val_status, "strata": strata_sum}
    (out_dir / "t2994_summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
