#!/usr/bin/env python3
"""Evaluate T-2994 deep level-caller exchanges using validated single-click waveform/envelope IPI.

DO NOT RUN until pre-scoring gate.py and blind 3-lens review.py both PASS and val_summary.json
has validation_status != 'FAILED'. Reads pinned metadata from experiments/deep-callers/recordings.csv
and exact click times from experiments/who-calls-next/calls.csv; downloads the 3 PHR_B .x.flac files
temporarily, verifies HTTP 200 + size + GCS MD5 + SHA-256, deletes audio immediately, and writes
derived TSV/JSON outputs.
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
import estimator as est

BUCKET_PUB = "https://storage.googleapis.com/noaa-passive-bioacoustic/"
NOISE_OFFSETS_S = (-0.150, -0.250, -0.350, -0.450, -0.550, -0.650)
NOISE_GUARD_PRE_S = 0.025
NOISE_GUARD_POST_S = 0.045

# Frozen targets (plan.md Section 4): exact 11 exchange calls + 1 non-exchange diagnostic (1668.1332)
EXCHANGE_TARGETS = [
    ("PHR_B_13_200603_054500.x.flac", "enc32_20200603_0558", 834.7672, 226.8, "level", 990.0, 1),
    ("PHR_B_13_200603_054500.x.flac", "enc32_20200603_0558", 854.0570, 226.6, "level", 990.0, 1),
    ("PHR_B_13_200603_054500.x.flac", "enc32_20200603_0558", 892.7896, 224.4, "level", 990.0, 1),
    ("PHR_B_13_200603_054500.x.flac", "enc32_20200603_0558", 900.8727, 217.2, "cannot_tell", 990.0, 1),
    ("PHR_B_13_200603_054500.x.flac", "enc32_20200603_0558", 906.9058, 225.8, "level", 990.0, 1),
    ("PHR_B_13_200603_054500.x.flac", "enc32_20200603_0558", 1668.1332, 305.3, "level", 990.0, 0),
    ("PHR_B_13_200607_214615.x.flac", "enc33_20200607_2146", 15.3206, 142.7, "level", 990.0, 1),
    ("PHR_B_13_200607_214615.x.flac", "enc33_20200607_2146", 24.6944, 143.4, "level", 990.0, 1),
    ("PHR_B_16_240315_144230.x.flac", "enc51_20240315_1517", 2073.0827, 155.0, "level", 1163.0, 1),
    ("PHR_B_16_240315_144230.x.flac", "enc51_20240315_1517", 2074.7542, 155.3, "level", 1163.0, 1),
    ("PHR_B_16_240315_144230.x.flac", "enc51_20240315_1517", 2181.0738, 162.5, "level", 1163.0, 1),
    ("PHR_B_16_240315_144230.x.flac", "enc51_20240315_1517", 2184.3944, 165.1, "level", 1163.0, 1),
]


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
    req = urllib.request.Request(url, headers={"User-Agent": "whales2human-t261227-c510/1.0"})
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


def _pick_quiet_time(t_abs: float, obstacles: list[float], bs0: float, bs1: float) -> float | None:
    for off in NOISE_OFFSETS_S:
        tn = t_abs + off
        if tn - est.PAD_S < bs0 or tn + est.PAD_S > bs1:
            continue
        if bisect.bisect_left(obstacles, tn - NOISE_GUARD_PRE_S) == bisect.bisect_right(obstacles, tn + NOISE_GUARD_POST_S):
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

    fnames = sorted({t[0] for t in EXCHANGE_TARGETS})
    meta_map = _load_recording_meta(set(fnames))
    all_clicks: list[dict] = []
    all_calls: list[dict] = []
    all_noise: list[dict] = []

    for fname in fnames:
        m = meta_map[fname]
        all_t, by_start = _load_catalog_clicks(fname)
        targets = [t for t in EXCHANGE_TARGETS if t[0] == fname]
        with tempfile.TemporaryDirectory(prefix="w2h_t2994_") as td:
            dst = pathlib.Path(td) / fname
            sha = _download_verify(m["gcs_object"], m["size_bytes"], m["gcs_md5"], m["sha256"], dst)
            blocks = est.parse_harp_blocks(dst)

            for _fn, ex_id, call_s, echo_ms, way, z_h, in_ex in targets:
                key = round(call_s, 4)
                if key not in by_start:
                    raise ValueError(f"Missing click times for {fname}@{call_s}")
                click_times = by_start[key]
                dur_s = click_times[-1] - click_times[0]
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

                c_rows = est.process_call_clicks(
                    x, sr_i, w0, click_times, echo_ms, z_h,
                    direct_obstacles_abs=all_t, echo_times_abs=None,
                    h_lo=10.0, h_hi=14.5, include_alt=True,
                )
                noise_obs = sorted(all_t + [t + echo_ms * 1e-3 for t in click_times])
                for ci, t_abs in enumerate(click_times):
                    qn = _pick_quiet_time(t_abs, noise_obs, w0, w1)
                    if qn is not None:
                        rn = est.extract_click(x, sr_i, qn - w0, est.SEARCH_DIRECT_S, est.BAND_PRIMARY, False)
                        all_noise.append({
                            "file_name": fname, "exchange_id": ex_id, "call_start_s": f"{call_s:.4f}",
                            "click_idx": ci, "noise_t_s": f"{qn:.4f}",
                            "conf": rn["conf"] if rn else "oob",
                            "reason": rn["reason"] if rn else "oob",
                            "snr_db": _fmt(rn["snr_db"] if rn else None, 2),
                            "ipi_ms": _fmt(rn["ipi_ms"] if rn else None),
                        })

                csum = est.summarize_call(c_rows, echo_ms, z_h, dur_s, 10.0, 14.5)
                for cr in c_rows:
                    all_clicks.append({
                        "file_name": fname, "file_sha256": sha, "exchange_id": ex_id,
                        "call_start_s": f"{call_s:.4f}", "in_exchange": in_ex,
                        "click_idx": cr["click_idx"], "t_mark_s": f"{cr['t_mark_s']:.4f}",
                        "echo_ms_t2994": f"{echo_ms:.1f}", "z_h_m": f"{z_h:.1f}",
                        "echo_lag_ms": _fmt(cr["echo_lag_ms"], 3),
                        "d_conf": cr["d_conf"], "d_reason": cr["d_reason"],
                        "d_collision": cr["d_collision"], "d_clipped": cr["d_clipped"],
                        "d_snr_db": _fmt(cr["d_snr_db"], 2), "d_ipi_ms": _fmt(cr["d_ipi_ms"]),
                        "d_ac_r": _fmt(cr["d_ac_r"], 3), "d_guard": cr["d_guard"],
                        "d_alt_ms": _fmt(cr["d_alt_ms"]), "d_alt_conf": cr["d_alt_conf"],
                        "e_conf": cr["e_conf"], "e_reason": cr["e_reason"],
                        "e_collision": cr["e_collision"], "e_clipped": cr["e_clipped"],
                        "e_snr_db": _fmt(cr["e_snr_db"], 2), "e_ipi_ms": _fmt(cr["e_ipi_ms"]),
                        "e_ac_r": _fmt(cr["e_ac_r"], 3), "e_guard": cr["e_guard"],
                        "e_alt_ms": _fmt(cr["e_alt_ms"]), "e_alt_conf": cr["e_alt_conf"],
                        "r_env_de": _fmt(cr["r_env_de"], 3),
                        "seabed_probe_ac": _fmt(cr["seabed_probe_ac"], 3),
                        "seabed_shift": cr["seabed_shift"], "click_dual": cr["click_dual"],
                    })

                all_calls.append({
                    "file_name": fname, "file_sha256": sha, "exchange_id": ex_id,
                    "call_start_s": f"{call_s:.4f}", "in_exchange": in_ex,
                    "way_t2994": way, "echo_ms_t2994": f"{echo_ms:.1f}",
                    "z_h_m": f"{z_h:.1f}", "dur_s": f"{dur_s:.3f}",
                    "dt_drift_ms": f"{csum['dt_drift_ms']:.3f}",
                    "n_clicks": csum["n_clicks"], "n_d_conf": csum["n_d_conf"],
                    "n_e_conf": csum["n_e_conf"], "n_click_dual": csum["n_click_dual"],
                    "d_med_ms": _fmt(csum["d_med_ms"]), "d_mad_ms": _fmt(csum["d_mad_ms"]),
                    "e_med_ms": _fmt(csum["e_med_ms"]), "e_mad_ms": _fmt(csum["e_mad_ms"]),
                    "d_span_ms": _fmt(csum["d_span_ms"]), "bimodal_call": csum["bimodal_call"],
                    "seabed_iv_lo_ms": _fmt(csum["seabed_iv_lo_ms"], 3),
                    "seabed_iv_hi_ms": _fmt(csum["seabed_iv_hi_ms"], 3),
                    "seabed_shift": csum["seabed_shift"], "status": csum["status"],
                    "d1_ms": _fmt(csum["d1_ms"]), "d2_ms": _fmt(csum["d2_ms"]),
                    "e1_ms": _fmt(csum["e1_ms"]), "e2_ms": _fmt(csum["e2_ms"]),
                    "t3794_nom_abstain": csum["t3794_nom_abstain"],
                    "t3794_nom_union_excl": csum["t3794_nom_union_excl"],
                    "t3794_str_union_excl": csum["t3794_str_union_excl"],
                })

    _write_tsv(out_dir / "t2994_clicks.tsv", list(all_clicks[0].keys()), all_clicks)
    _write_tsv(out_dir / "t2994_calls.tsv", list(all_calls[0].keys()), all_calls)
    _write_tsv(out_dir / "t2994_noise_clicks.tsv", list(all_noise[0].keys()), all_noise)

    calls_num = [{**r, "d_med_ms": float(r["d_med_ms"]) if r["d_med_ms"] else None} for r in all_calls]
    exchanges = {
        ex_id: est.exchange_verdict([r for r in calls_num if r["exchange_id"] == ex_id])
        for ex_id in sorted({r["exchange_id"] for r in all_calls})
    }
    prim_calls = [r for r in all_calls if r["in_exchange"] == 1]
    summary = {
        "validation_status": val_status,
        "n_exchange_calls": len(prim_calls),
        "n_diag_calls": len(all_calls) - len(prim_calls),
        "n_verified_dual": sum(1 for r in prim_calls if r["status"] == "verified_dual"),
        "n_shifted_seabed": sum(1 for r in prim_calls if r["status"] == "shifted_seabed"),
        "n_disagreed_other": sum(1 for r in prim_calls if r["status"] == "disagreed_other"),
        "n_direct_only_conf": sum(1 for r in prim_calls if r["status"] == "direct_only_conf"),
        "n_unclear": sum(1 for r in prim_calls if r["status"] == "unclear"),
        "n_bimodal_calls": sum(int(r["bimodal_call"]) for r in prim_calls),
        "n_noise_tested": len(all_noise),
        "n_noise_confident": sum(1 for r in all_noise if r["conf"] == "confident"),
        "exchanges": exchanges,
    }
    (out_dir / "t2994_summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
