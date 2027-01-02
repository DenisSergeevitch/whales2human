#!/usr/bin/env python3
"""Offline synthetic unit tests for T261227-b201 (zero network access).

Covers all pre-scoring invariants:
1. Long-window (200 s, >150 pairs) genuine <3.74 ms foraging track: untruncated >180 s growth,
   4-half matched_4h, p2>=2, PR #3794 nominal + stress exclusion, quiet-window noise match==0.
2. Stationary hard-bottom seabed bounce (@crimeacs, grazing dt=80 ms & large-dt 274.5 ms, plus
   intermediate h=12.25 m inside PHR B [10, 14.5] m) -> shifted_seabed on score.py & check.py.
3. Moving-source single-pulse seabed bounce (PR #3794 Line 54 + <3.74 ms moving bounce), dual
   h_bot (PHR B {10, 14.5} m), AND diving-whale (z: 200->440 m over 240 s) half-window T-3794 check.
4. float64 chunk-local energy spike immunity (1e7 spike before 20 dB clicks).
5. Global cross-10s-seam refractory guard (two clicks 10 ms apart across t=10.0 s keep louder only).
6. HARP rest-gap splitting (>0.05 s), headerless FLAC fail-closed check, and block_utc overlap skip.
7. Burst-mask kills HARP 12 ms disk bursts while preserving clicks + echoes + seabed bounce.
8. select_stage_b lifts 6-file cap (selects >6 files up to 30/dep) with week -> date priority.
9. Echo-free dense-click negative control -> 0 tracks.
10. decide_verdict branches (incl. UNDECIDED on weak T-3794, FAILED_CLOSED on >5% errors,
    equal_encounter_rate & n_encounters gates), score.py vs stdlib check.py parity, frozen
    blocked_dates.tsv SHA-256 + T04 ±1 day coverage + schedule zero-leak check, and
    end-to-end mocked pipeline.main() Stage-A + Stage-B smoke test.
"""
from __future__ import annotations

import csv
import gzip
import json
import math
import pathlib
import sys
import tempfile
from datetime import datetime, timedelta

import numpy as np
import soundfile as sf

EXP_DIR = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(EXP_DIR))
import build_schedule
import check
import pipeline
import score

SR = 200_000
C = 1500.0


def _ricker(fc: float = 6000.0) -> np.ndarray:
    u = np.pi * fc * np.arange(-100, 101) / SR
    return (1.0 - 2.0 * u * u) * np.exp(-u * u)


def _add_pulse(buf: np.ndarray, t_s: float, amp: float, pulse: np.ndarray) -> None:
    i0 = int(round(t_s * SR)) - len(pulse) // 2
    i1 = i0 + len(pulse)
    if 0 <= i0 and i1 <= len(buf):
        buf[i0:i1] += amp * pulse


def _add_click_train(
    buf: np.ndarray, emit_s: np.ndarray, r_m: np.ndarray, z_m: np.ndarray, z_h: float, h_bot: float,
    ipi_ms: float | None, add_seabed: bool, seabed_amp: float = 0.55,
) -> None:
    pulse = _ricker()
    for t_e, r, z in zip(emit_s, r_m, z_m):
        d = math.hypot(r, z_h - z)
        e = math.hypot(r, z_h + z)
        for path_len, sgn in ((d, 1.0), (e, -1.0)):
            amp = sgn * (1000.0 / path_len)
            ta = t_e + path_len / C
            _add_pulse(buf, ta, amp, pulse)
            if ipi_ms is not None:
                _add_pulse(buf, ta + ipi_ms / 1000.0, 0.55 * amp, pulse)
                _add_pulse(buf, ta + 2.0 * ipi_ms / 1000.0, 0.25 * amp, pulse)
        if add_seabed:
            db = math.hypot(r, z_h + 2.0 * h_bot - z)
            eb = math.hypot(r, z_h + 2.0 * h_bot + z)
            _add_pulse(buf, t_e + db / C, seabed_amp * (1000.0 / db), pulse)
            _add_pulse(buf, t_e + eb / C, -seabed_amp * (1000.0 / eb), pulse)


def test_1_long_window_maternal_foraging_and_quiet_noise() -> None:
    rng = np.random.default_rng(101)
    buf = rng.normal(0.0, 0.002, 220 * SR)
    gaps = rng.uniform(0.75, 0.95, 220)
    emit = 5.0 + np.cumsum(gaps)
    emit = emit[emit < 208.0]
    r = np.linspace(1300.0, 1500.0, len(emit))
    z = np.linspace(260.0, 290.0, len(emit))
    _add_click_train(buf, emit, r, z, z_h=1082.0, h_bot=10.0, ipi_ms=3.12, add_seabed=False)
    meta = {
        "stratum": "A", "basin": "Pacific", "deployment": "ladd_d_03", "iso_week": "2026-W01",
        "date_utc": "2026-01-01", "file_name": "syn_long", "file_sha256": "abc", "h_bot_source": "metadata_json",
    }
    rows = pipeline.analyze_block(buf, SR, 1082.0, 10.0, meta, 0, "2026-01-01T00:00:00Z")
    fm = [r for r in rows if r["track_class"] in ("foraging", "mixed")]
    assert fm, f"Expected foraging/mixed track, got {rows}"
    tr = fm[0]
    assert float(tr["dur_s"]) >= 180.0, f"Track was truncated below 180 s: dur={tr['dur_s']}"
    assert int(tr["n_pairs"]) >= 160 and int(tr["d1_n"]) >= 80 and int(tr["e2_n"]) >= 80, tr
    assert float(tr["h1_dur_s"]) >= 80.0 and float(tr["h2_dur_s"]) >= 80.0, tr
    vals = [float(tr[f"{k}_ipi_ms"]) for k in ("d1", "d2", "e1", "e2")]
    qs = [float(tr[f"{k}_q"]) for k in ("d1", "d2", "e1", "e2")]
    assert min(qs) >= 2.0 and max(vals) < 3.74 and (max(vals) - min(vals)) <= 0.15, (vals, qs)
    assert all(abs(v - 3.12) <= 0.10 for v in vals), vals
    assert float(tr["d1_p2_ratio"]) >= 2.0 and float(tr["e1_p2_ratio"]) >= 2.0
    assert score.echo_outcome(tr, vals[0], vals[1]) == "matched_4h"
    assert score.t3794_verdict(tr, stress=False)["union_same_half"] is True
    assert score.t3794_verdict(tr, stress=True)["union_same_half"] is True
    nz = score.noise_control_summary([tr])
    assert nz["tested_4h"] == 1 and nz["match_4h"] == 0 and nz["low_match_4h"] == 0, nz
    print("PASS test_1_long_window_maternal_foraging_and_quiet_noise", f"dur={tr['dur_s']}s n={tr['n_pairs']}", vals)


def test_2_stationary_seabed_bounce_shifted_outcome() -> None:
    rng = np.random.default_rng(102)
    buf = rng.normal(0.0, 0.002, 70 * SR)
    emit = 3.0 + np.cumsum(rng.uniform(0.75, 0.95, 70))
    emit = emit[emit < 64.0]
    _add_click_train(buf, emit, np.full(len(emit), 4150.0), np.full(len(emit), 190.0), z_h=990.0, h_bot=10.0, ipi_ms=None, add_seabed=True, seabed_amp=0.65)
    meta = {
        "stratum": "A", "basin": "Pacific", "deployment": "syn", "iso_week": "2026-W01",
        "date_utc": "2026-01-01", "file_name": "syn2", "file_sha256": "def", "h_bot_source": "metadata_json",
    }
    rows = pipeline.analyze_block(buf, SR, 990.0, 10.0, meta, 0, "2026-01-01T00:00:00Z")
    assert rows, "Expected stationary seabed bounce track"
    tr = rows[0]
    assert score.echo_outcome(tr, float(tr["d1_ipi_ms"]), float(tr["d2_ipi_ms"])) == "shifted_seabed", tr
    assert check.outcome(tr, check.D(tr["d1_ipi_ms"]), check.D(tr["d2_ipi_ms"])) == "shifted_seabed", tr

    buf2 = rng.normal(0.0, 0.002, 70 * SR)
    emit2 = 3.0 + np.cumsum(rng.uniform(0.75, 0.95, 70))
    emit2 = emit2[emit2 < 64.0]
    _add_click_train(buf2, emit2, np.full(len(emit2), 2447.0), np.full(len(emit2), 517.0), z_h=1082.0, h_bot=10.0, ipi_ms=None, add_seabed=True, seabed_amp=0.65)
    rows2 = pipeline.analyze_block(buf2, SR, 1082.0, 10.0, meta, 0, "2026-01-01T00:00:00Z")
    tr2 = next((r for r in rows2 if abs(float(r["dt_med_ms"]) - 274.5) < 5.0), None)
    assert tr2 is not None, f"Expected large-dt stationary seabed track, got {[r['dt_med_ms'] for r in rows2]}"
    assert score.echo_outcome(tr2, float(tr2["d1_ipi_ms"]), float(tr2["d2_ipi_ms"])) == "shifted_seabed", tr2
    assert check.outcome(tr2, check.D(tr2["d1_ipi_ms"]), check.D(tr2["d2_ipi_ms"])) == "shifted_seabed", tr2

    e12 = pipeline.exact_seabed_e_lag(3.0, 180.0, 935.0, 12.25)
    assert e12 is not None
    row12 = {
        "z_h_m": "935.0", "h_bot_m": "14.5", "h_bot_source": "phrb_dual_10_14.5m", "dt_med_ms": "180.0",
        "e1_ipi_ms": f"{e12:.3f}", "e1_q": "4.0", "e2_ipi_ms": f"{e12:.3f}", "e2_q": "4.0",
    }
    assert score.echo_outcome(row12, 3.0, 3.0) == "shifted_seabed"
    assert check.outcome(row12, check.D("3.0"), check.D("3.0")) == "shifted_seabed"
    print("PASS test_2_stationary_seabed_bounce_shifted_outcome", tr["d1_ipi_ms"], tr["e1_ipi_ms"], "large_dt:", tr2["d1_ipi_ms"], tr2["e1_ipi_ms"])


def test_3_t3794_moving_bottom_dual_hbot_and_diving_whale() -> None:
    # A. PR #3794 Line 54 planted moving-bottom counterexample MUST NOT be excluded even with per-half bounds!
    z_h, h_bot, n, T = 1280.0, 20.0, 138, 112.62
    k = n // 4 + 1
    frac = np.clip((np.arange(n) - (k - 1)) / (n - 2 * k + 1), 0.0, 1.0)
    r = 3457.680388 + (3985.834962 - 3457.680388) * frac
    z = 91.234549 + (89.844764 - 91.234549) * frac
    d_path = np.hypot(r, z_h - z)
    e_path = np.hypot(r, z_h + z)
    emit = np.linspace(0.0, T - (d_path[-1] - d_path[0]) / C, n) + 2.0
    buf = np.zeros(int(math.ceil(emit[-1] + 2.0)) * SR, dtype=np.float64)
    _add_click_train(buf, emit, r, z, z_h=z_h, h_bot=h_bot, ipi_ms=None, add_seabed=True, seabed_amp=0.5)
    t_dir = emit + d_path / C
    t_echo = emit + e_path / C
    nh = n // 2
    d1, dq1, _, _, _ = pipeline.coherent_cepstrum(t_dir[:nh], buf, SR)
    d2, dq2, _, _, _ = pipeline.coherent_cepstrum(t_dir[nh:], buf, SR)
    e1, eq1, _, _, _ = pipeline.coherent_cepstrum(t_echo[:nh], buf, SR)
    e2, eq2, _, _, _ = pipeline.coherent_cepstrum(t_echo[nh:], buf, SR)
    assert min(dq1, eq2) >= 2.0 and abs(d1 - e2) <= 0.15
    assert max(d1, d2, e1, e2) - min(d1, d2, e1, e2) > 1.0
    dt_ms = (e_path - d_path) / 1.5
    row = {
        "z_h_m": str(z_h), "h_bot_m": str(h_bot), "h_bot_source": "metadata_json", "dur_s": str(T),
        "dt_med_ms": f"{np.median(dt_ms):.2f}", "dt_drift_ms": f"{np.ptp(dt_ms):.2f}",
        "h1_dur_s": f"{t_dir[nh-1]-t_dir[0]:.2f}", "h1_dt_med_ms": f"{np.median(dt_ms[:nh]):.2f}", "h1_dt_drift_ms": f"{np.ptp(dt_ms[:nh]):.2f}",
        "h2_dur_s": f"{t_dir[-1]-t_dir[nh]:.2f}", "h2_dt_med_ms": f"{np.median(dt_ms[nh:]):.2f}", "h2_dt_drift_ms": f"{np.ptp(dt_ms[nh:]):.2f}",
        "d1_ipi_ms": f"{d1:.3f}", "d1_q": f"{dq1:.3f}", "d2_ipi_ms": f"{d2:.3f}", "d2_q": f"{dq2:.3f}",
        "e1_ipi_ms": f"{e1:.3f}", "e1_q": f"{eq1:.3f}", "e2_ipi_ms": f"{e2:.3f}", "e2_q": f"{eq2:.3f}",
    }
    v_line54 = score.t3794_verdict(row)
    assert v_line54 == check.check_t3794(row, None, False)
    assert v_line54["union_same_half"] is False and v_line54["abstain"] is False, v_line54

    # B. Diving whale (z: 200->440 m at 1 m/s over 240 s, r=1400 m, z_h=1082, h=10, true IPI=3.10 ms):
    # Full-track T-3794 weakens on large drift (189 ms), while per-half standalone T-3794 excludes it!
    rng = np.random.default_rng(103)
    buf_d = rng.normal(0.0, 0.002, 260 * SR)
    emit_d = 5.0 + np.cumsum(rng.uniform(0.80, 0.95, 270))
    emit_d = emit_d[emit_d < 245.0]
    z_d = 200.0 + (emit_d - emit_d[0]) * 1.0  # 1 m/s descent: 200 -> ~440 m
    r_d = np.full(len(emit_d), 1400.0)
    _add_click_train(buf_d, emit_d, r_d, z_d, z_h=1082.0, h_bot=10.0, ipi_ms=3.10, add_seabed=False)
    meta_d = {
        "stratum": "A", "basin": "Pacific", "deployment": "ladd_d_03", "iso_week": "2026-W01",
        "date_utc": "2026-01-01", "file_name": "syn_dive", "file_sha256": "dive", "h_bot_source": "metadata_json",
    }
    rows_d = pipeline.analyze_block(buf_d, SR, 1082.0, 10.0, meta_d, 0, "2026-01-01T00:00:00Z")
    assert rows_d, "Expected diving-whale track"
    tr_d = rows_d[0]
    assert float(tr_d["dur_s"]) >= 200.0 and float(tr_d["dt_drift_ms"]) >= 150.0, tr_d
    assert score.echo_outcome(tr_d, float(tr_d["d1_ipi_ms"]), float(tr_d["d2_ipi_ms"])) == "matched_4h"
    vd_nom = score.t3794_verdict(tr_d, stress=False)
    vd_str = score.t3794_verdict(tr_d, stress=True)
    assert vd_nom == check.check_t3794(tr_d, None, False)
    assert vd_str == check.check_t3794(tr_d, None, True)
    assert vd_nom["full_union"] is False and vd_nom["union_same_half"] is True and vd_str["union_same_half"] is True, (vd_nom, vd_str)

    # C. Dual h_bot PHR B test: h=14.5 excludes, h=10 does NOT -> combined MUST be False!
    phrb_row = {
        "z_h_m": "1090.0", "h_bot_m": "14.5", "h_bot_source": "phrb_dual_10_14.5m", "dur_s": "240.0",
        "dt_med_ms": "60.0", "dt_drift_ms": "5.0",
        "h1_dur_s": "120.0", "h1_dt_med_ms": "60.0", "h1_dt_drift_ms": "2.5",
        "h2_dur_s": "120.0", "h2_dt_med_ms": "60.0", "h2_dt_drift_ms": "2.5",
        "d1_ipi_ms": "3.100", "d1_q": "5.0", "d2_ipi_ms": "3.100", "d2_q": "5.0",
        "e1_ipi_ms": "3.100", "e1_q": "5.0", "e2_ipi_ms": "3.100", "e2_q": "5.0",
    }
    assert score.t3794_verdict(phrb_row, h_bot_override=14.5)["union_same_half"] is True
    assert score.t3794_verdict(phrb_row, h_bot_override=10.0)["union_same_half"] is False
    assert score.t3794_verdict(phrb_row)["union_same_half"] is False
    assert check.check_t3794(phrb_row, None, False)["union_same_half"] is False

    # D. Planted <3.74 ms moving-source seabed bounce at h_bot=10 m MUST remain NOT excluded
    emit_s = 2.0 + np.cumsum(rng.uniform(0.7, 0.9, 60))
    r_s = np.linspace(3800.0, 4250.0, len(emit_s))
    z_s = np.full(len(emit_s), 210.0)
    buf_s = np.zeros(int(math.ceil(emit_s[-1] + 5.0)) * SR, dtype=np.float64)
    _add_click_train(buf_s, emit_s, r_s, z_s, z_h=990.0, h_bot=10.0, ipi_ms=None, add_seabed=True, seabed_amp=0.55)
    td_s = emit_s + np.hypot(r_s, 990.0 - z_s) / C
    te_s = emit_s + np.hypot(r_s, 990.0 + z_s) / C
    nh_s = len(emit_s) // 2
    sd1, sq1, _, _, _ = pipeline.coherent_cepstrum(td_s[:nh_s], buf_s, SR)
    sd2, sq2, _, _, _ = pipeline.coherent_cepstrum(td_s[nh_s:], buf_s, SR)
    se1, eqs1, _, _, _ = pipeline.coherent_cepstrum(te_s[:nh_s], buf_s, SR)
    se2, eqs2, _, _, _ = pipeline.coherent_cepstrum(te_s[nh_s:], buf_s, SR)
    assert max(sd1, sd2, se1, se2) - min(sd1, sd2, se1, se2) > 0.5
    dt_s_ms = (te_s - td_s) * 1000.0
    row_s = {
        "z_h_m": "990.0", "h_bot_m": "10.0", "h_bot_source": "metadata_json", "dur_s": f"{td_s[-1]-td_s[0]:.2f}",
        "dt_med_ms": f"{np.median(dt_s_ms):.2f}", "dt_drift_ms": f"{np.ptp(dt_s_ms):.2f}",
        "h1_dur_s": f"{td_s[nh_s-1]-td_s[0]:.2f}", "h1_dt_med_ms": f"{np.median(dt_s_ms[:nh_s]):.2f}", "h1_dt_drift_ms": f"{np.ptp(dt_s_ms[:nh_s]):.2f}",
        "h2_dur_s": f"{td_s[-1]-td_s[nh_s]:.2f}", "h2_dt_med_ms": f"{np.median(dt_s_ms[nh_s:]):.2f}", "h2_dt_drift_ms": f"{np.ptp(dt_s_ms[nh_s:]):.2f}",
        "d1_ipi_ms": f"{sd1:.3f}", "d1_q": f"{sq1:.3f}", "d2_ipi_ms": f"{sd2:.3f}", "d2_q": f"{sq2:.3f}",
        "e1_ipi_ms": f"{se1:.3f}", "e1_q": f"{eqs1:.3f}", "e2_ipi_ms": f"{se2:.3f}", "e2_q": f"{eqs2:.3f}",
    }
    assert score.t3794_verdict(row_s)["union_same_half"] is False
    print("PASS test_3_t3794_moving_bottom_dual_hbot_and_diving_whale", f"dive_dur={tr_d['dur_s']}s drift={tr_d['dt_drift_ms']}ms")


def test_4_float64_spike_immunity() -> None:
    rng = np.random.default_rng(104)
    buf = rng.normal(0.0, 0.001, 220 * SR)
    buf[5 * SR] = 1.0e7
    pulse = _ricker()
    expected = [200.0 + k * 0.12 for k in range(6)]
    for tc in expected:
        _add_pulse(buf, tc, 0.05, pulse)
    t, _snr = pipeline.detect_clicks(buf, SR)
    assert sum(1 for tc in expected if np.any(np.abs(t - tc) <= 0.005)) == len(expected)
    print("PASS test_4_float64_spike_immunity")


def test_5_global_cross_seam_refractory() -> None:
    rng = np.random.default_rng(105)
    buf = rng.normal(0.0, 0.001, 20 * SR)
    pulse = _ricker()
    _add_pulse(buf, 9.995, 0.05, pulse)
    _add_pulse(buf, 10.005, 0.15, pulse)
    t, _snr = pipeline.detect_clicks(buf, SR)
    near = t[(t >= 9.95) & (t <= 10.05)]
    assert len(near) == 1 and abs(float(near[0]) - 10.005) < 0.003, near
    if len(t) > 1:
        assert float(np.min(np.diff(t))) >= pipeline.CLICK_MIN_DIST_S - 1e-6
    print("PASS test_5_global_cross_seam_refractory", near)


def test_6_harp_rest_split_headerless_fail_closed_and_block_utc_skip() -> None:
    raws = [(0.0, 150.0, 1000.0, 200000), (150.0, 300.0, 1400.0, 200000), (300.0, 450.0, 1550.0, 200000)]
    blocks = pipeline.split_harp_pieces(raws, 450.0)
    assert len(blocks) == 2 and abs(blocks[0][1] - 150.0) < 1e-6 and abs(blocks[1][0] - 150.0) < 1e-6
    with tempfile.NamedTemporaryFile(suffix=".flac") as tf:
        sf.write(tf.name, np.zeros(2000, dtype=np.float32), SR, format="FLAC")
        try:
            pipeline.parse_harp_blocks(pathlib.Path(tf.name))
            raise AssertionError("Expected valid FLAC without harp block to fail closed")
        except ValueError as exc:
            assert "missing_or_invalid_harp" in str(exc), exc

        orig_parse = pipeline.parse_harp_blocks
        pipeline.parse_harp_blocks = lambda _p: [(0.0, 100.0, "2010-06-01T00:30:00Z", SR)]
        try:
            trs, n_blk, n_skip = pipeline.process_local_flac(
                pathlib.Path(tf.name), "B", "Pacific", "phr_a_02", "2010-W19", "2010-05-11",
                742.0, 10.0, "sha", blocked_dates={"2010-06-01"},
            )
            assert trs == [] and n_blk == 1 and n_skip == 1, (trs, n_blk, n_skip)
        finally:
            pipeline.parse_harp_blocks = orig_parse
    print("PASS test_6_harp_rest_split_headerless_fail_closed_and_block_utc_skip")


def test_7_burst_mask_preserves_clicks_and_echoes() -> None:
    rng = np.random.default_rng(107)
    sig = rng.normal(0.0, 0.001, 25 * SR)
    pulse = _ricker()
    for k in range(6):
        _add_pulse(sig, 3.0 + k * 0.012, 0.08, pulse)
    foraging = [10.0 + k * 0.60 for k in range(8)]
    for tc in foraging:
        _add_pulse(sig, tc, 0.08, pulse)
        _add_pulse(sig, tc + 0.0109, 0.05, pulse)
        _add_pulse(sig, tc + 0.080, -0.06, pulse)
    td, _ = pipeline.detect_clicks(sig, SR)
    assert not np.any((td >= 2.8) & (td <= 3.3)), f"HARP burst leaked: {td}"
    kept = [tc for tc in foraging if np.any(np.abs(td - tc) <= 0.004)]
    assert len(kept) == len(foraging), f"Burst mask ate clicks: {len(kept)}/{len(foraging)}"
    print("PASS test_7_burst_mask_preserves_clicks_and_echoes")


def test_8_select_stage_b_lifts_6_file_cap() -> None:
    rows = []
    for i in range(20):
        day = 1 + (i % 12)
        wk = f"2009-W{20 + (day - 1) // 3:02d}"
        rows.append({
            "stratum": "A", "deployment": "ladd_d_03", "iso_week": wk,
            "date_utc": f"2009-05-{day:02d}", "file_name": f"f_{i:02d}.x.flac",
            "gcs_object": f"obj/{i:02d}", "screen_sw_clicks": str(15 + i),
            "screen_pass": "1", "screen_err": "",
        })
    sel = pipeline.select_stage_b(rows)
    assert len(sel) == 20, f"Expected 20 (>6 cap), got {len(sel)}"
    assert len({r["iso_week"] for r in sel[:4]}) == 4
    assert len({r["date_utc"] for r in sel[:12]}) == 12
    print("PASS test_8_select_stage_b_lifts_6_file_cap")


def test_9_dense_clicks_without_echo_negative_control() -> None:
    rng = np.random.default_rng(109)
    buf = rng.normal(0.0, 0.002, 95 * SR)
    pulse = _ricker()
    t_cur = 3.0
    for c_idx in range(18):
        gaps = [0.070 + 0.015 * ((k + c_idx) % 4) for k in range(7)]
        tc = t_cur
        for g in [0.0] + gaps:
            tc += g
            _add_pulse(buf, tc, 0.15, pulse)
        t_cur = tc + 3.5
    t, snr = pipeline.detect_clicks(buf, SR)
    tracks = pipeline.find_echo_tracks(t, snr, 95.0, z_h=990.0)
    assert len(tracks) == 0, f"Expected 0 tracks without surface echo, got {len(tracks)}"
    print("PASS test_9_dense_clicks_without_echo_negative_control")


def test_10_verdicts_parity_blocked_dates_and_main_smoke() -> None:
    nz_ok = {"tested_4h": 10, "clear_4h": 1, "match_4h": 0, "low_match_4h": 0}
    st_base = {
        "n_e_clear": 12, "matched_4h": 10, "shifted_seabed": 0, "rate_among_e_clear": 10.0 / 12.0,
        "equal_encounter_rate": 0.85, "n_encounters": 5, "n_dates": 5, "n_deployments": 2,
        "decoy_n": 20, "excess_pp": 40.0, "perm_p": 0.002, "t3794_nom_union_excl": 10, "tested_4h_matched": 8,
    }
    assert score.decide_verdict(st_base, nz_ok) == "CONFIRMED"
    assert score.decide_verdict(st_base, nz_ok, stage_b_failed_closed=True) == "FAILED_CLOSED"
    assert score.decide_verdict({**st_base, "tested_4h_matched": 0}, nz_ok) == "UNDECIDED"
    assert score.decide_verdict({**st_base, "n_deployments": 1}, nz_ok) == "UNDECIDED"
    assert score.decide_verdict({**st_base, "equal_encounter_rate": 0.70}, nz_ok) == "UNDECIDED"
    # Weak T-3794 exclusion MUST be UNDECIDED, NEVER REFUTED!
    assert score.decide_verdict({**st_base, "t3794_nom_union_excl": 2}, nz_ok) == "UNDECIDED"
    assert score.decide_verdict({**st_base, "rate_among_e_clear": 0.40}, nz_ok) == "REFUTED"
    assert score.decide_verdict({**st_base, "n_e_clear": 9}, nz_ok) == "UNDERPOWERED"
    assert score.decide_verdict({**st_base, "n_encounters": 3}, nz_ok) == "UNDERPOWERED"

    # Verify frozen blocked_dates.tsv SHA-256, T04 ±1 day coverage, and 0 schedule leaks
    blk_path = EXP_DIR / "blocked_dates.tsv"
    sched_path = EXP_DIR / "schedule.tsv.gz"
    t04_path = EXP_DIR / "t04_exclusions.tsv"
    assert blk_path.is_file() and sched_path.is_file() and t04_path.is_file(), "Missing frozen manifests"
    frozen_blk = check.load_blocked(blk_path, verify_sha256=True)
    assert score.load_blocked_dates(blk_path, verify_sha256=True) == frozen_blk
    assert pipeline.load_frozen_blocked_dates(blk_path, verify_sha256=True) == frozen_blk
    with t04_path.open(encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f, delimiter="\t"):
            dep = row["deployment"].strip()
            if dep in build_schedule.SCHEDULED_DEPS:
                d0 = datetime.strptime(row["date_utc"].strip(), "%Y-%m-%d")
                for delta in (-1, 0, 1):
                    ds = (d0 + timedelta(days=delta)).strftime("%Y-%m-%d")
                    assert ds in frozen_blk.get(dep, set()), f"Missing T04 exclusion ({dep}, {ds}) in blocked_dates.tsv"
    with gzip.open(sched_path, "rt", encoding="utf-8", newline="") as f:
        srows = list(csv.DictReader(f, delimiter="\t"))
    assert len(srows) > 0
    assert not any(r["date_utc"] in frozen_blk.get(r["deployment"], set()) for r in srows)
    assert not any(r["deployment"] in ("phr_a_05", "kauai_a_01") for r in srows)

    base = {k: "" for k in pipeline.TRACK_FIELDS}
    r1 = {
        **base, "stratum": "A", "basin": "Pacific", "deployment": "ladd_d_03",
        "iso_week": "2009-W25", "date_utc": "2009-06-18", "block_utc": "2009-06-18T00:00:00Z",
        "track_start_s": "10.0", "track_class": "foraging", "z_h_m": "1082.0", "h_bot_m": "10.0",
        "h_bot_source": "metadata_json", "n_pairs": "120", "dur_s": "195.0", "dt_med_ms": "220.0",
        "dt_drift_ms": "4.0", "h1_dur_s": "97.0", "h1_dt_med_ms": "220.0", "h1_dt_drift_ms": "2.0",
        "h2_dur_s": "97.0", "h2_dt_med_ms": "220.0", "h2_dt_drift_ms": "2.0",
        "dsnr_sign_flip": "1", "bot_shift_pred_ms": "4.000",
        "d1_ipi_ms": "3.100", "d1_q": "4.0", "d1_p2_ratio": "3.0",
        "d2_ipi_ms": "3.120", "d2_q": "4.2", "d2_p2_ratio": "2.8",
        "e1_ipi_ms": "3.140", "e1_q": "3.9", "e1_p2_ratio": "2.5", "e1_shift_d1_q": "0.5",
        "e2_ipi_ms": "3.110", "e2_q": "3.8", "e2_p2_ratio": "2.7", "e2_shift_d2_q": "0.4",
        "d1_alt_ms": "3.100", "d1_alt_q": "3.5", "d2_alt_ms": "3.110", "d2_alt_q": "3.5",
        "e1_alt_ms": "3.120", "e1_alt_q": "3.5", "e2_alt_ms": "3.130", "e2_alt_q": "3.5",
        "d1_s9_ms": "3.100", "d1_s9_q": "3.0", "d2_s9_ms": "3.110", "d2_s9_q": "3.0",
        "e1_s9_ms": "3.120", "e1_s9_q": "3.0", "e2_s9_ms": "3.130", "e2_s9_q": "3.0",
        "noise_d1_n": "20", "noise_d1_ms": "5.000", "noise_d1_q": "2.5",
        "noise_d2_n": "20", "noise_d2_ms": "5.010", "noise_d2_q": "2.5",
        "noise_e1_n": "20", "noise_e1_ms": "5.020", "noise_e1_q": "2.5",
        "noise_e2_n": "20", "noise_e2_ms": "5.030", "noise_e2_q": "2.5",
    }
    r2 = {**r1, "stratum": "B", "deployment": "phr_b_11", "z_h_m": "590.0", "h_bot_m": "14.5", "h_bot_source": "phrb_dual_10_14.5m", "track_class": "mixed", "iso_week": "2017-W44", "date_utc": "2017-11-02", "block_utc": "2017-11-02T01:00:00Z", "n_pairs": "85", "dur_s": "140.0"}
    e_sh = pipeline.exact_seabed_e_lag(3.10, 220.0, 1082.0, 10.0)
    assert e_sh is not None
    r3 = {**r1, "iso_week": "2009-W26", "date_utc": "2009-06-25", "block_utc": "2009-06-25T00:00:00Z", "e1_ipi_ms": f"{e_sh:.3f}", "e2_ipi_ms": f"{e_sh:.3f}"}
    # T04-excluded date (ladd_d_03 2009-05-29 +-1d -> 2009-05-30 MUST be excluded!)
    r_t04 = {**r1, "iso_week": "2009-W22", "date_utc": "2009-05-30", "block_utc": "2009-05-30T00:00:00Z"}

    p_rows = [
        {"stratum": "A", "deployment": "ladd_d_03", "file_name": "f1", "file_sha256": "s1", "n_blocks": "8", "n_blocks_skipped": "0", "n_tracks": "3", "error": ""},
        {"stratum": "B", "deployment": "phr_b_11", "file_name": "f2", "file_sha256": "s2", "n_blocks": "8", "n_blocks_skipped": "0", "n_tracks": "1", "error": ""},
    ]
    with tempfile.TemporaryDirectory() as td:
        tp = pathlib.Path(td) / "tracks.tsv"
        pp = pathlib.Path(td) / "processed.tsv"
        bp = pathlib.Path(td) / "blocked.tsv"
        bp.write_text("deployment\tdate_utc\nladd_d_03\t2009-05-30\n", encoding="utf-8")
        pipeline.write_tsv(tp, pipeline.TRACK_FIELDS, [r1, r2, r3, r_t04])
        pipeline.write_tsv(pp, list(p_rows[0].keys()), p_rows)
        res = score.score_files(tp, pp, blocked_path=bp)
        assert res["n_excluded_block_utc_overlap"] == 1 and res["n_tracks_total"] == 3, res
        ab = res["stratum_ab_fm_low"]
        assert ab["n_direct_cohort"] == 3 and ab["n_e_clear"] == 3 and ab["matched_4h"] == 2 and ab["shifted_seabed"] == 1, ab
        assert ab["t3794_dual_10_20_union_excl"] == 2 and abs(ab["equal_encounter_rate"] - 2.0 / 3.0) < 1e-6
        assert res["stratum_ab_fm_low_long180"]["matched_4h"] == 1
        assert res["stratum_ab_fm_low_long120"]["matched_4h"] == 2
        assert res["stratum_ab_fm_low_npairs80"]["matched_4h"] == 2
        assert res["stratum_ab_fm_low_no_ladd"]["matched_4h"] == 1
        assert res["stratum_ab_fm_low_signflip"]["matched_4h"] == 2
        mismatches = check.verify_against_summary(tp, res, pp, blocked_path=bp)
        assert not mismatches, f"Parity mismatch: {mismatches}"

        # Inclusive permutation test: n=2 across 2 weeks MUST return perm_p=None (no resampling artifact);
        # n=4 disjoint tracks across 4 weeks MUST include identity (p ~ 1/24 > 0.01, never 0.0005).
        assert ab["perm_p"] is None, f"Expected perm_p=None for n<4, got {ab['perm_p']}"
        p4_rows = []
        for idx_p, (wk, dt_u, ipi_v) in enumerate((
            ("2009-W25", "2009-06-18", "2.600"),
            ("2009-W26", "2009-06-25", "2.950"),
            ("2009-W27", "2009-07-02", "3.300"),
            ("2009-W28", "2009-07-09", "3.600"),
        )):
            p4_rows.append({
                **r1, "iso_week": wk, "date_utc": dt_u, "block_utc": f"{dt_u}T00:00:00Z",
                "d1_ipi_ms": ipi_v, "d2_ipi_ms": ipi_v, "e1_ipi_ms": ipi_v, "e2_ipi_ms": ipi_v,
            })
        p4_g = score.summarize_group(p4_rows, True)
        assert p4_g["perm_p"] is not None and 0.02 <= p4_g["perm_p"] <= 0.08, p4_g["perm_p"]
        assert abs(check.verify_group(p4_rows, True)["perm_p"] - p4_g["perm_p"]) < 1e-6

        # Stage-B error rate > 5%, empty processed.tsv, or track-count mismatch -> FAILED_CLOSED + check.main() == 1
        pp_err = pathlib.Path(td) / "proc_err.tsv"
        res_err_p = pathlib.Path(td) / "res_err.json"
        pipeline.write_tsv(pp_err, list(p_rows[0].keys()), [p_rows[0], {**p_rows[1], "error": "MemoryError: "}])
        res_err = score.score_files(tp, pp_err, blocked_path=bp)
        assert res_err["stage_b_failed_closed"] is True and res_err["stratum_a_verdict"] == "FAILED_CLOSED"
        assert not check.verify_against_summary(tp, res_err, pp_err, blocked_path=bp)
        res_err_p.write_text(json.dumps(score.score_files(tp, pp_err)), encoding="utf-8")
        orig_argv_c = sys.argv
        sys.argv = ["check.py", str(tp), str(res_err_p), str(pp_err)]
        try:
            assert check.main() == 1
        finally:
            sys.argv = orig_argv_c

        pp_empty = pathlib.Path(td) / "proc_empty.tsv"
        pipeline.write_tsv(pp_empty, list(p_rows[0].keys()), [])
        res_empty = score.score_files(tp, pp_empty, blocked_path=bp)
        assert res_empty["stage_b_failed_closed"] is True and not check.verify_against_summary(tp, res_empty, pp_empty, blocked_path=bp)

        pp_short = pathlib.Path(td) / "proc_short.tsv"
        pipeline.write_tsv(pp_short, list(p_rows[0].keys()), [p_rows[0]])
        res_short = score.score_files(tp, pp_short, blocked_path=bp)
        assert res_short["stage_b_failed_closed"] is True and not check.verify_against_summary(tp, res_short, pp_short, blocked_path=bp)

        # Tampered or empty blocked_dates.tsv must fail loud
        try:
            check.load_blocked(bp, verify_sha256=True)
            raise AssertionError("Expected ValueError on tampered blocked_dates SHA-256")
        except ValueError:
            pass
        empty_bp = pathlib.Path(td) / "empty_blocked.tsv"
        empty_bp.write_text("deployment\tdate_utc\n", encoding="utf-8")
        try:
            score.load_blocked_dates(empty_bp, verify_sha256=False)
            raise AssertionError("Expected ValueError on empty blocked_dates.tsv")
        except ValueError:
            pass

        # Fail-closed check on missing processed.tsv or missing blocked_dates.tsv
        for bad_args in ((tp, res, pathlib.Path(td) / "missing.tsv", bp), (tp, res, pp, pathlib.Path(td) / "missing_blk.tsv")):
            try:
                check.verify_against_summary(*bad_args)
                raise AssertionError(f"Expected FileNotFoundError for {bad_args}")
            except FileNotFoundError:
                pass

        # End-to-end mocked pipeline.main() smoke test exercising BOTH Stage A and Stage B!
        sched = pathlib.Path(td) / "one.tsv"
        out_dir = pathlib.Path(td) / "out"
        sched.write_text(
            "stratum\tbasin\tdeployment\tz_h_m\th_bot_m\tiso_week\tdate_utc\tfile_name\tgcs_object\tsize_bytes\tgcs_md5\th_bot_source\n"
            "A\tPacific\tladd_d_03\t1082.0\t10.0\t2009-W25\t2009-06-18\tf1.x.flac\tobj/f1\t100\tmd5\tmetadata_json\n",
            encoding="utf-8",
        )
        orig_argv = sys.argv
        orig_sa, orig_dl, orig_pl = pipeline.stage_a_screen_one, pipeline.download_and_verify, pipeline.process_local_flac
        pipeline.stage_a_screen_one = lambda row: {**row, "screen_dur_s": "30.00", "screen_sw_clicks": "25", "screen_pass": "1", "screen_err": ""}
        pipeline.download_and_verify = lambda obj, sz, md5, dst: (dst.write_bytes(b"ok"), ("sha_mock", 2))[1]
        pipeline.process_local_flac = lambda *a, **kw: ([r1], 8, 0)
        sys.argv = ["pipeline.py", "--schedule", str(sched), "--out-dir", str(out_dir), "--blocked-dates", str(bp), "--screen-workers", "1", "--proc-workers", "1"]
        try:
            rc = pipeline.main()
        finally:
            sys.argv = orig_argv
            pipeline.stage_a_screen_one, pipeline.download_and_verify, pipeline.process_local_flac = orig_sa, orig_dl, orig_pl
        assert rc == 0 and (out_dir / "screen.tsv").is_file() and (out_dir / "processed.tsv").is_file() and (out_dir / "tracks.tsv").is_file()
        smoke_res = score.score_files(out_dir / "tracks.tsv", out_dir / "processed.tsv", blocked_path=bp)
        assert smoke_res["n_processed_files"] == 1 and smoke_res["n_tracks_total"] == 1
        assert not check.verify_against_summary(out_dir / "tracks.tsv", smoke_res, out_dir / "processed.tsv", blocked_path=bp)
    print("PASS test_10_verdicts_parity_blocked_dates_and_main_smoke")


if __name__ == "__main__":
    test_1_long_window_maternal_foraging_and_quiet_noise()
    test_2_stationary_seabed_bounce_shifted_outcome()
    test_3_t3794_moving_bottom_dual_hbot_and_diving_whale()
    test_4_float64_spike_immunity()
    test_5_global_cross_seam_refractory()
    test_6_harp_rest_split_headerless_fail_closed_and_block_utc_skip()
    test_7_burst_mask_preserves_clicks_and_echoes()
    test_8_select_stage_b_lifts_6_file_cap()
    test_9_dense_clicks_without_echo_negative_control()
    test_10_verdicts_parity_blocked_dates_and_main_smoke()
    print("ALL 10 OFFLINE TESTS PASSED")
