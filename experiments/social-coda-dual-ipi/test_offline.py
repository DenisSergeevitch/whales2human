#!/usr/bin/env python3
"""Offline synthetic unit tests for T04 (zero network access).

Covers all pre-scoring invariants:
1. Genuine <3.74 ms maternal social codas (ICI=140 ms checks quiet-window noise control!).
2. Stationary hard-bottom seabed bounce (@crimeacs Track B.1) -> shifted_seabed outcome.
3. Moving-source single-pulse seabed bounce (PR #3794 Line 54 + <3.74 ms social) & dual h_bot DCLDE check.
4. float64 chunk-local energy immunity to 1e7 spike before a 20 dB coda.
5. HARP rest-gap splitting (>0.05 s) and real headerless FLAC fail-closed check.
6. T-2994 "one whale or two?" synthetic dual-IPI interleaved codas at one depth.
7. Burst-mask kills HARP 12 ms bursts while preserving 60 ms coda + 35 ms echo + 10.9 ms seabed bounce.
8. decide_verdict branches + full score.py vs stdlib check.py parity.
"""
from __future__ import annotations

import math
import pathlib
import sys
import tempfile

import numpy as np
import soundfile as sf

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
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


def _add_click_train(buf: np.ndarray, emit_s: np.ndarray, r_m: np.ndarray, z_m: np.ndarray, z_h: float, h_bot: float,
                     ipi_ms: float | None, add_seabed: bool, seabed_amp: float = 0.55) -> None:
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


def _coda_emits(n_codas: int, clicks_per_coda: int = 8, start_s: float = 5.0, gap_s: float = 0.085, pause_s: float = 6.0) -> np.ndarray:
    ts = []
    cur = start_s
    for _ in range(n_codas):
        for k in range(clicks_per_coda):
            ts.append(cur + k * gap_s)
        cur += clicks_per_coda * gap_s + pause_s
    return np.asarray(ts, dtype=np.float64)


def test_1_genuine_maternal_social_coda_and_quiet_noise() -> None:
    rng = np.random.default_rng(1)
    buf = rng.normal(0.0, 0.002, 55 * SR)
    # ICI = 0.140 s deliberately tests that noise control never lands on the preceding click (-0.150 s)
    emit = _coda_emits(6, 8, start_s=3.0, gap_s=0.140, pause_s=6.0)
    r = np.linspace(1200.0, 1320.0, len(emit))
    z = np.linspace(170.0, 180.0, len(emit))  # dt ~ 144 ms (wait use z=240 -> dt ~ 200 ms distinct from 140 ms!)
    z = np.linspace(240.0, 250.0, len(emit))
    _add_click_train(buf, emit, r, z, z_h=990.0, h_bot=10.0, ipi_ms=2.60, add_seabed=False)
    meta = {"stratum": "A", "basin": "Pacific", "deployment": "syn", "iso_week": "2026-W01", "date_utc": "2026-01-01", "file_name": "syn1", "file_sha256": "abc", "h_bot_source": "metadata_json"}
    rows = pipeline.analyze_block(buf, SR, 990.0, 10.0, meta, 0, "2026-01-01T00:00:00Z")
    social = [r for r in rows if r["track_class"] == "social"]
    assert social, f"Expected social coda track, got {rows}"
    tr = social[0]
    vals = [float(tr[f"{k}_ipi_ms"]) for k in ("d1", "d2", "e1", "e2")]
    qs = [float(tr[f"{k}_q"]) for k in ("d1", "d2", "e1", "e2")]
    assert min(qs) >= 2.0 and max(vals) < 3.74 and (max(vals) - min(vals)) <= 0.15, (vals, qs)
    assert all(abs(v - 2.60) <= 0.10 for v in vals), vals
    assert float(tr["d1_p2_ratio"]) >= 2.0 and float(tr["e1_p2_ratio"]) >= 2.0
    assert score.echo_outcome(tr, vals[0], vals[1]) == "matched_4h"
    nz = score.noise_control_summary([tr])
    assert nz["match_4h"] == 0 and nz["low_match_4h"] == 0, f"Quiet noise leaked real click: {nz} {tr}"
    print("PASS test_1_genuine_maternal_social_coda_and_quiet_noise", vals, nz)


def test_2_stationary_seabed_bounce_shifted_outcome() -> None:
    rng = np.random.default_rng(2)
    buf = rng.normal(0.0, 0.002, 50 * SR)
    z_h, h_bot = 990.0, 10.0
    emit = _coda_emits(6, 8, start_s=3.0, gap_s=0.085, pause_s=6.0)
    r = np.full(len(emit), 4150.0)
    z = np.full(len(emit), 190.0)
    _add_click_train(buf, emit, r, z, z_h=z_h, h_bot=h_bot, ipi_ms=None, add_seabed=True, seabed_amp=0.65)
    meta = {"stratum": "A", "basin": "Pacific", "deployment": "syn", "iso_week": "2026-W01", "date_utc": "2026-01-01", "file_name": "syn2", "file_sha256": "def", "h_bot_source": "metadata_json"}
    rows = pipeline.analyze_block(buf, SR, z_h, h_bot, meta, 0, "2026-01-01T00:00:00Z")
    assert rows, "Expected stationary seabed bounce track"
    tr = rows[0]
    out = score.echo_outcome(tr, float(tr["d1_ipi_ms"]), float(tr["d2_ipi_ms"]))
    assert out == "shifted_seabed", f"Expected shifted_seabed, got {out} ({tr['d1_ipi_ms']}, {tr['e1_ipi_ms']}, bs={tr['bot_shift_pred_ms']})"

    # Large-dt non-grazing stationary bounce (z_h=1082, h=10, r=2447, z=517 -> dt=274.5 ms, D~3.05, E~7.32; linear approx misses at 8.12!)
    buf2 = rng.normal(0.0, 0.002, 50 * SR)
    emit2 = _coda_emits(6, 8, start_s=3.0, gap_s=0.195, pause_s=6.0)
    _add_click_train(buf2, emit2, np.full(len(emit2), 2447.0), np.full(len(emit2), 517.0), z_h=1082.0, h_bot=10.0, ipi_ms=None, add_seabed=True, seabed_amp=0.65)
    rows2 = pipeline.analyze_block(buf2, SR, 1082.0, 10.0, meta, 0, "2026-01-01T00:00:00Z")
    tr2 = next((r for r in rows2 if abs(float(r["dt_med_ms"]) - 274.5) < 5.0), None)
    assert tr2 is not None, f"Expected large-dt (274.5 ms) stationary seabed track, got {[r['dt_med_ms'] for r in rows2]}"
    assert score.echo_outcome(tr2, float(tr2["d1_ipi_ms"]), float(tr2["d2_ipi_ms"])) == "shifted_seabed", tr2
    assert check.outcome(tr2, check.D(tr2["d1_ipi_ms"]), check.D(tr2["d2_ipi_ms"])) == "shifted_seabed", tr2

    # Intermediate h=15 m inside DCLDE [10, 20] m interval (z_h=1189, dt=140 ms) MUST also be caught
    e15 = pipeline.exact_seabed_e_lag(3.0, 140.0, 1189.0, 15.0)
    assert e15 is not None
    row15 = {
        "z_h_m": "1189.0", "h_bot_m": "20.0", "h_bot_source": "dclde_dual_10_20m", "dt_med_ms": "140.0",
        "e1_ipi_ms": f"{e15:.3f}", "e1_q": "4.0", "e2_ipi_ms": f"{e15:.3f}", "e2_q": "4.0",
    }
    assert score.echo_outcome(row15, 3.0, 3.0) == "shifted_seabed"
    assert check.outcome(row15, check.D("3.0"), check.D("3.0")) == "shifted_seabed"
    print("PASS test_2_stationary_seabed_bounce_shifted_outcome", tr["d1_ipi_ms"], tr["e1_ipi_ms"], "large_dt:", tr2["d1_ipi_ms"], tr2["e1_ipi_ms"])


def test_3_t3794_moving_bottom_and_dual_hbot() -> None:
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
        "d1_ipi_ms": f"{d1:.3f}", "d1_q": f"{dq1:.3f}", "d2_ipi_ms": f"{d2:.3f}", "d2_q": f"{dq2:.3f}",
        "e1_ipi_ms": f"{e1:.3f}", "e1_q": f"{eq1:.3f}", "e2_ipi_ms": f"{e2:.3f}", "e2_q": f"{eq2:.3f}",
    }
    v_line54 = score.t3794_verdict(row)
    assert v_line54 == check.check_t3794(row, None, False)
    # Planted moving seabed bounce (PR #3794 Line 54) MUST NOT be excluded by t3794_verdict!
    assert v_line54["union_same_half"] is False and v_line54["abstain"] is False, v_line54
    # Dual h_bot DCLDE test: h=20 excludes, h=10 does NOT -> combined MUST be False!
    dclde_row = {
        "z_h_m": "1189.0", "h_bot_m": "20.0", "h_bot_source": "dclde_dual_10_20m", "dur_s": "80.0",
        "dt_med_ms": "40.0", "dt_drift_ms": "1.0",
        "d1_ipi_ms": "2.600", "d1_q": "5.0", "d2_ipi_ms": "2.600", "d2_q": "5.0",
        "e1_ipi_ms": "2.600", "e1_q": "5.0", "e2_ipi_ms": "2.600", "e2_q": "5.0",
    }
    assert score.t3794_verdict(dclde_row, h_bot_override=20.0)["union_same_half"] is True
    assert score.t3794_verdict(dclde_row, h_bot_override=10.0)["union_same_half"] is False
    assert score.t3794_verdict(dclde_row)["union_same_half"] is False
    assert check.check_t3794(dclde_row, None, False)["union_same_half"] is False
    # Dual h_bot PHR B test (seabed-copy/region.py:13 -> 14.5 m vs metadata 10 m)
    phrb_row = {**dclde_row, "z_h_m": "935.0", "h_bot_m": "14.5", "h_bot_source": "phrb_dual_10_14.5m", "dt_med_ms": "79.0"}
    assert score.t3794_verdict(phrb_row) == check.check_t3794(phrb_row, None, False)
    # PHR B exact seabed shift at h=14.5 m (dt=79 ms, z_h=935 m, D=2.60) MUST be shifted_seabed!
    e_phrb = pipeline.exact_seabed_e_lag(2.60, 79.0, 935.0, 14.5)
    assert e_phrb is not None
    phrb_shift = {**phrb_row, "e1_ipi_ms": f"{e_phrb:.3f}", "e1_q": "4.0", "e2_ipi_ms": f"{e_phrb:.3f}", "e2_q": "4.0"}
    assert score.echo_outcome(phrb_shift, 2.60, 2.60) == "shifted_seabed"
    assert check.outcome(phrb_shift, check.D("2.60"), check.D("2.60")) == "shifted_seabed"
    # Planted <3.74 ms moving-source seabed bounce at h_bot=10 m
    emit_s = _coda_emits(6, 8, start_s=2.0, gap_s=0.085, pause_s=6.0)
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
        "d1_ipi_ms": f"{sd1:.3f}", "d1_q": f"{sq1:.3f}", "d2_ipi_ms": f"{sd2:.3f}", "d2_q": f"{sq2:.3f}",
        "e1_ipi_ms": f"{se1:.3f}", "e1_q": f"{eqs1:.3f}", "e2_ipi_ms": f"{se2:.3f}", "e2_q": f"{eqs2:.3f}",
    }
    assert score.t3794_verdict(row_s)["union_same_half"] is False, score.t3794_verdict(row_s)
    print("PASS test_3_t3794_moving_bottom_and_dual_hbot", f"low=({sd1:.2f},{sd2:.2f},{se1:.2f},{se2:.2f})")


def test_4_float64_spike_immunity() -> None:
    rng = np.random.default_rng(4)
    buf = rng.normal(0.0, 0.001, 220 * SR)
    buf[5 * SR] = 1.0e7
    pulse = _ricker()
    expected = [200.0 + k * 0.12 for k in range(6)]
    for tc in expected:
        _add_pulse(buf, tc, 0.05, pulse)
    t, _snr = pipeline.detect_clicks(buf, SR)
    assert sum(1 for tc in expected if np.any(np.abs(t - tc) <= 0.005)) == len(expected)
    print("PASS test_4_float64_spike_immunity")


def test_5_harp_rest_split_and_valid_flac_without_harp() -> None:
    raws = [(0.0, 75.0, 1000.0, 200000), (75.0, 150.0, 1195.0, 200000), (150.0, 225.0, 1270.0, 200000)]
    blocks = pipeline.split_harp_pieces(raws, 225.0)
    assert len(blocks) == 2 and abs(blocks[0][1] - 75.0) < 1e-6 and abs(blocks[1][0] - 75.0) < 1e-6
    with tempfile.NamedTemporaryFile(suffix=".flac") as tf:
        sf.write(tf.name, np.zeros(2000, dtype=np.float32), SR, format="FLAC")
        try:
            pipeline.parse_harp_blocks(pathlib.Path(tf.name))
            raise AssertionError("Expected valid FLAC without harp block to fail closed")
        except ValueError as exc:
            assert "missing_or_invalid_harp" in str(exc), exc
    print("PASS test_5_harp_rest_split_and_valid_flac_without_harp")


def test_6_t2994_two_whales_one_depth() -> None:
    """Exercise pipeline.extract_bridge_calls directly on two exact codas + bystander clicks."""
    rng = np.random.default_rng(6)
    buf = rng.normal(0.0, 0.001, 25 * SR)
    z_h, h_bot = 990.0, 10.0
    gaps_a = (95.0, 95.0, 95.0, 95.0, 95.0, 95.0)
    gaps_b = (95.0, 95.0, 95.0, 95.0, 95.0, 95.0)
    e_a = np.array([4.0 + sum(gaps_a[:i]) / 1000.0 for i in range(len(gaps_a) + 1)], dtype=np.float64)
    e_b = np.array([12.0 + sum(gaps_b[:i]) / 1000.0 for i in range(len(gaps_b) + 1)], dtype=np.float64)
    r_val = 2000.0
    z_val = 225.0 * 1.5 * 0.5 * math.sqrt(1.0 + (r_val ** 2) / (z_h ** 2 - (225.0 * 1.5 / 2.0) ** 2))
    _add_click_train(buf, e_a, np.full(len(e_a), r_val), np.full(len(e_a), z_val), z_h, h_bot, 2.60, False)
    _add_click_train(buf, e_b, np.full(len(e_b), r_val), np.full(len(e_b), z_val), z_h, h_bot, 4.10, False)
    dt_ms = (math.hypot(r_val, z_h + z_val) - math.hypot(r_val, z_h - z_val)) / 1.5
    d_off = math.hypot(r_val, z_h - z_val) / C
    # Add bystander clicks INSIDE the coda [t0, t0+0.9 s] (between coda clicks) that MUST NOT inflate n_dir_clean above 7!
    pulse = _ricker()
    t0_a = float(e_a[0] + d_off)
    for dt_extra in (0.045, 0.140, 0.330, 0.620):
        _add_pulse(buf, t0_a + dt_extra, 0.5, pulse)
    with tempfile.TemporaryDirectory() as td:
        fp = pathlib.Path(td) / "syn_bridge.flac"
        sf.write(str(fp), np.clip(buf, -0.99, 0.99).astype(np.float32), SR, format="FLAC")
        orig_parse = pipeline.parse_harp_blocks
        pipeline.parse_harp_blocks = lambda _p: [(0.0, 25.0, "2020-06-03T05:45:00Z", SR)]
        try:
            syn_calls = [
                ("syn_bridge.flac", "ex_syn", float(e_a[0] + d_off), dt_ms, "level", gaps_a),
                ("syn_bridge.flac", "ex_syn", float(e_b[0] + d_off), dt_ms, "level", gaps_b),
            ]
            rows = pipeline.extract_bridge_calls(fp, "sha", z_h, h_bot, calls=syn_calls)
        finally:
            pipeline.parse_harp_blocks = orig_parse
    assert len(rows) == 2
    for row in rows:
        assert int(row["n_dir_raw"]) <= 7 and int(row["n_dir_clean"]) <= 7, row
        assert float(row["dir_q"]) >= 2.0 and float(row["echo_q"]) >= 2.0, row
        assert abs(float(row["dir_ipi_ms"]) - float(row["echo_ipi_ms"])) <= 0.15, row
    ipis = [0.5 * (float(r["dir_ipi_ms"]) + float(r["echo_ipi_ms"])) for r in rows]
    assert abs(ipis[0] - ipis[1]) >= 0.30, ipis
    print("PASS test_6_t2994_two_whales_one_depth", [round(x, 3) for x in ipis], "clean:", [r["n_dir_clean"] for r in rows])


def test_7_burst_mask_fast_coda_echo_seabed() -> None:
    rng = np.random.default_rng(7)
    sig = rng.normal(0.0, 0.001, 25 * SR)
    pulse = _ricker()
    # HARP 12 ms disk burst (6 peaks, 5 consecutive gaps <= 16 ms) MUST be masked
    for k in range(6):
        _add_pulse(sig, 3.0 + k * 0.012, 0.08, pulse)
    # Fast 60 ms coda + 35 ms surface echo + 10.9 ms seabed bounce MUST survive
    coda_a = [10.0 + k * 0.060 for k in range(8)]
    for tc in coda_a:
        _add_pulse(sig, tc, 0.08, pulse)
        _add_pulse(sig, tc + 0.0109, 0.05, pulse)
        _add_pulse(sig, tc + 0.035, -0.06, pulse)
    # Fast 60 ms coda + 90 ms surface echo + 10.9 ms seabed bounce (interleaved 10.9/19.1 ms gaps!) MUST survive
    coda_b = [16.0 + k * 0.060 for k in range(8)]
    for tc in coda_b:
        _add_pulse(sig, tc, 0.08, pulse)
        _add_pulse(sig, tc + 0.0109, 0.05, pulse)
        _add_pulse(sig, tc + 0.090, -0.06, pulse)
        _add_pulse(sig, tc + 0.1009, -0.04, pulse)
    td, _ = pipeline.detect_clicks(sig, SR)
    assert not np.any((td >= 2.8) & (td <= 3.3)), f"HARP burst leaked: {td}"
    kept_a = [tc for tc in coda_a if np.any(np.abs(td - tc) <= 0.004)]
    kept_b = [tc for tc in coda_b if np.any(np.abs(td - tc) <= 0.004)]
    assert len(kept_a) == len(coda_a), f"Burst mask ate 60/35 ms coda: {len(kept_a)}/{len(coda_a)}"
    assert len(kept_b) == len(coda_b), f"Burst mask ate 60/90 ms coda: {len(kept_b)}/{len(coda_b)}"
    print("PASS test_7_burst_mask_fast_coda_echo_seabed")


def test_8_verdicts_and_score_check_parity() -> None:
    nz_ok = {"tested_4h": 10, "clear_4h": 1, "match_4h": 0, "low_match_4h": 0}
    st_base = {
        "n_e_clear": 12, "matched_4h": 10, "shifted_seabed": 0, "rate_among_e_clear": 10.0 / 12.0,
        "n_dates": 5, "n_deployments": 2, "decoy_n": 20, "excess_pp": 40.0, "perm_p": 0.002,
        "t3794_nom_union_excl": 10, "tested_4h_matched": 8,
    }
    assert score.decide_verdict(st_base, nz_ok) == "CONFIRMED"
    # Vacuous noise control on matched tracks (tested_4h_matched < max(1, m//2)) MUST block CONFIRMED even if other tracks had noise cuts
    assert score.decide_verdict({**st_base, "tested_4h_matched": 0}, nz_ok) == "UNDECIDED"
    assert score.decide_verdict({**st_base, "t3794_nom_union_excl": 2}, nz_ok) == "REFUTED"
    assert score.decide_verdict({**st_base, "t3794_nom_union_excl": 6}, nz_ok) == "UNDECIDED"
    assert score.decide_verdict({**st_base, "matched_4h": 6, "shifted_seabed": 6, "rate_among_e_clear": 0.5}, nz_ok) == "UNDECIDED"
    assert score.decide_verdict({**st_base, "matched_4h": 5, "shifted_seabed": 6, "rate_among_e_clear": 0.5}, nz_ok) == "REFUTED"
    assert score.decide_verdict({**st_base, "n_e_clear": 9}, nz_ok) == "UNDERPOWERED"
    assert score.decide_verdict(st_base, {"tested_4h": 10, "clear_4h": 1, "match_4h": 1, "low_match_4h": 1}) == "UNDECIDED"

    base = {k: "" for k in pipeline.TRACK_FIELDS}
    r1 = {**base, "stratum": "A", "basin": "Pacific", "deployment": "d1", "iso_week": "2020-W01", "date_utc": "2020-01-02", "block_utc": "2020-01-02T00:00:00Z", "track_start_s": "10.0", "track_class": "social", "z_h_m": "990.0", "h_bot_m": "10.0", "h_bot_source": "metadata_json", "dur_s": "40.0", "dt_med_ms": "150.0", "dt_drift_ms": "1.0", "bot_shift_pred_ms": "3.030", "d1_ipi_ms": "2.600", "d1_q": "4.0", "d1_p2_ratio": "3.0", "d2_ipi_ms": "2.620", "d2_q": "4.2", "d2_p2_ratio": "2.8", "e1_ipi_ms": "2.640", "e1_q": "3.9", "e1_p2_ratio": "2.5", "e1_shift_d1_q": "0.5", "e2_ipi_ms": "2.610", "e2_q": "3.8", "e2_p2_ratio": "2.7", "e2_shift_d2_q": "0.4", "d1_alt_ms": "2.600", "d1_alt_q": "3.5", "d2_alt_ms": "2.610", "d2_alt_q": "3.5", "e1_alt_ms": "2.620", "e1_alt_q": "3.5", "e2_alt_ms": "2.630", "e2_alt_q": "3.5", "d1_s9_ms": "2.600", "d1_s9_q": "3.0", "d2_s9_ms": "2.610", "d2_s9_q": "3.0", "e1_s9_ms": "2.620", "e1_s9_q": "3.0", "e2_s9_ms": "2.630", "e2_s9_q": "3.0", "noise_d1_n": "10", "noise_d1_ms": "5.000", "noise_d1_q": "2.5", "noise_d2_n": "10", "noise_d2_ms": "5.010", "noise_d2_q": "2.5", "noise_e1_n": "10", "noise_e1_ms": "5.020", "noise_e1_q": "2.5", "noise_e2_n": "10", "noise_e2_ms": "5.030", "noise_e2_q": "2.5"}
    # Shifted seabed row MUST stay in direct cohort denominator (D=2.60, E=5.60)
    r2 = {**r1, "deployment": "d2", "iso_week": "2020-W02", "date_utc": "2020-01-09", "block_utc": "2020-01-09T00:00:00Z", "e1_ipi_ms": "5.600", "e2_ipi_ms": "5.620"}
    # Fuzzy echo (q=1.1 < 2.0) with real whale IPI at 5.0 ms and strong seabed shift probe e1_shift_d1_q=3.2 MUST be shifted_seabed!
    r_fuzzy_shift = {**r1, "deployment": "d2", "iso_week": "2020-W02", "date_utc": "2020-01-10", "block_utc": "2020-01-10T00:00:00Z", "dt_med_ms": "79.0", "bot_shift_pred_ms": "1.596", "e1_ipi_ms": "5.000", "e1_q": "1.1", "e1_shift_d1_q": "3.2", "e2_ipi_ms": "5.020", "e2_q": "1.2", "e2_shift_d2_q": "2.9"}
    # Partial agree (E1 clear and matches D, E2 unclear) MUST be partial_agree and excluded from n_e_clear!
    r_partial = {**r1, "deployment": "d1", "iso_week": "2020-W01", "date_utc": "2020-01-03", "block_utc": "2020-01-03T00:00:00Z", "e2_q": "1.3"}
    # Two-half spread > 0.15 ms (D=2.60/2.60, E1=2.50, E2=2.70 -> spread 0.20) MUST be disagreed_other!
    r_spread = {**r1, "deployment": "d1", "iso_week": "2020-W01", "date_utc": "2020-01-04", "block_utc": "2020-01-04T00:00:00Z", "d1_ipi_ms": "2.600", "d2_ipi_ms": "2.600", "e1_ipi_ms": "2.500", "e2_ipi_ms": "2.700"}
    # Exact 0.150 ms float/Decimal boundary in direct_only_ab (D=2.400/2.420 -> mid 2.410, E1=2.260 -> diff 0.150)
    r_bdry = {**r1, "track_class": "foraging", "d1_ipi_ms": "2.400", "d2_ipi_ms": "2.420", "e1_ipi_ms": "2.260", "e2_q": "1.0"}
    # Edge-pinned row MUST be excluded
    r3 = {**r1, "iso_week": "2020-W03", "date_utc": "2020-01-16", "block_utc": "2020-01-16T00:00:00Z", "d1_ipi_ms": "2.200", "d2_ipi_ms": "2.200", "e1_ipi_ms": "2.200", "e2_ipi_ms": "2.200"}
    # Exact 4.000 vs 4.300 boundary tests float vs Decimal parity in Stratum C bridge
    b_rows = [
        {"file_name": "f", "file_sha256": "s", "exchange_id": "ex1", "call_start_s": "10.0", "echo_ms_t2994": "225.0", "way_t2994": "level", "z_h_m": "990.0", "h_bot_m": "14.5", "bot_shift_pred_ms": "6.59", "n_dir_raw": "8", "n_dir_clean": "8", "n_echo_clean": "8", "dir_ipi_ms": "4.000", "dir_q": "3.5", "dir_p2_ratio": "2.5", "echo_ipi_ms": "4.000", "echo_q": "3.2", "echo_p2_ratio": "2.3", "echo_shift_q": "0.5", "dir_s9_ms": "", "dir_s9_q": "0.0", "echo_s9_ms": "", "echo_s9_q": "0.0", "error": ""},
        {"file_name": "f", "file_sha256": "s", "exchange_id": "ex1", "call_start_s": "25.0", "echo_ms_t2994": "225.0", "way_t2994": "level", "z_h_m": "990.0", "h_bot_m": "14.5", "bot_shift_pred_ms": "6.59", "n_dir_raw": "8", "n_dir_clean": "8", "n_echo_clean": "8", "dir_ipi_ms": "4.300", "dir_q": "3.8", "dir_p2_ratio": "3.0", "echo_ipi_ms": "4.300", "echo_q": "3.4", "echo_p2_ratio": "2.8", "echo_shift_q": "0.3", "dir_s9_ms": "", "dir_s9_q": "0.0", "echo_s9_ms": "", "echo_s9_q": "0.0", "error": ""},
    ]
    p_rows = [
        {"stratum": "A", "deployment": "d1", "file_name": "f1", "file_sha256": "s1", "n_blocks": "1", "n_tracks": "4", "error": ""},
        {"stratum": "B", "deployment": "d2", "file_name": "f2", "file_sha256": "", "n_blocks": "0", "n_tracks": "0", "error": "http_500"},
    ]
    with tempfile.TemporaryDirectory() as td:
        tp = pathlib.Path(td) / "tracks.tsv"
        bp = pathlib.Path(td) / "bridge.tsv"
        pp = pathlib.Path(td) / "processed.tsv"
        pipeline.write_tsv(tp, pipeline.TRACK_FIELDS, [r1, r2, r_fuzzy_shift, r_partial, r_spread, r_bdry, r3])
        pipeline.write_tsv(bp, pipeline.BRIDGE_FIELDS, b_rows)
        pipeline.write_tsv(pp, ["stratum", "deployment", "file_name", "file_sha256", "n_blocks", "n_tracks", "error"], p_rows)
        res = score.score_files(tp, bp, pp, repo_root=pathlib.Path(td))
        al = res["stratum_a_social_low"]
        assert al["n_direct_cohort"] == 5 and al["n_e_clear"] == 4 and al["matched_4h"] == 1 and al["shifted_seabed"] == 2 and al["disagreed_other"] == 1 and al["partial_agree"] == 1, al
        assert abs(al["rate_among_e_clear"] - 0.25) < 1e-6
        assert al["tested_4h_matched"] == 1
        assert al["alt_match_4h"] == 1 and al["s9_match_4h"] == 1
        assert res["noise_a_social"]["tested_4h"] == 6
        assert res["n_stage_b_errors"] == 1 and res["n_stratum_c_errors"] == 0 and res["processed_checked"] is True
        assert res["stratum_c_bridge"]["ex1"]["distinct_pairs_ge_030"] == 1
        mismatches = check.verify_against_summary(tp, bp, res, pp, repo_root=pathlib.Path(td))
        assert not mismatches, f"Parity mismatch: {mismatches}"
        # check.py MUST fail closed if a supplied file path is missing!
        try:
            check.verify_against_summary(tp, pathlib.Path(td) / "missing_bridge.tsv", res, pp, repo_root=pathlib.Path(td))
            raise AssertionError("Expected FileNotFoundError on missing bridge path")
        except FileNotFoundError:
            pass
    print("PASS test_8_verdicts_and_score_check_parity")


def test_9_dense_codas_without_echo_negative_control() -> None:
    """Negative control: rapid social codas with ZERO surface echoes MUST produce 0 echo tracks."""
    rng = np.random.default_rng(9)
    buf = rng.normal(0.0, 0.002, 55 * SR)
    pulse = _ricker()
    # Irregular social codas (no constant surface echo)
    t_cur = 3.0
    for c_idx in range(10):
        gaps = [0.065 + 0.015 * ((k + c_idx) % 4) for k in range(7)]
        tc = t_cur
        for g in [0.0] + gaps:
            tc += g
            _add_pulse(buf, tc, 0.15, pulse)
        t_cur = tc + 3.5
    t, snr = pipeline.detect_clicks(buf, SR)
    tracks = pipeline.find_echo_tracks(t, snr, 55.0, z_h=990.0)
    assert len(tracks) == 0, f"Expected 0 tracks without surface echo, got {len(tracks)}: {tracks}"
    print("PASS test_9_dense_codas_without_echo_negative_control")


def test_10_pipeline_main_smoke() -> None:
    """Smoke-test pipeline.main() end-to-end on a header-only schedule (catches import/CLI wiring bugs)."""
    with tempfile.TemporaryDirectory() as td:
        sched = pathlib.Path(td) / "empty.tsv"
        out_dir = pathlib.Path(td) / "out"
        sched.write_text("stratum\tbasin\tdeployment\tz_h_m\th_bot_m\tiso_week\tdate_utc\tfile_name\tgcs_object\tsize_bytes\tgcs_md5\th_bot_source\n", encoding="utf-8")
        orig_argv = sys.argv
        sys.argv = ["pipeline.py", "--schedule", str(sched), "--out-dir", str(out_dir)]
        try:
            rc = pipeline.main()
        finally:
            sys.argv = orig_argv
        assert rc == 0 and (out_dir / "screen.tsv").is_file(), rc
    print("PASS test_10_pipeline_main_smoke")


def test_11_stage_b_filename_safety_and_private_dir() -> None:
    """Reject absolute/traversal schedule filenames and never delete unrelated files on failure."""
    for bad in ("", ".", "..", "../victim.flac", "/tmp/victim.flac", "sub/a.flac", "sub\\a.flac", "a\x00b.flac"):
        try:
            pipeline._safe_single_filename(bad)
            raise AssertionError(f"Expected ValueError for {bad!r}")
        except ValueError as exc:
            assert "invalid_schedule_filename" in str(exc), exc
    assert pipeline._safe_single_filename("PHR_A_04_110618_095000.x.flac") == "PHR_A_04_110618_095000.x.flac"

    with tempfile.TemporaryDirectory() as outer:
        outer_p = pathlib.Path(outer)
        victim = outer_p / "victim.flac"
        victim.write_bytes(b"keep-me")
        work_tmp = outer_p / "work"
        work_tmp.mkdir()
        base_row = {
            "stratum": "A", "basin": "Pacific", "deployment": "syn", "iso_week": "2026-W01",
            "date_utc": "2026-01-01", "gcs_object": "unused", "size_bytes": "10",
            "gcs_md5": "", "z_h_m": "990.0", "h_bot_m": "10.0", "h_bot_source": "metadata_json",
        }
        for bad_name in (str(victim), "../victim.flac"):
            proc, trs, brs = pipeline._stage_b_worker(({**base_row, "file_name": bad_name}, str(work_tmp), set()))
            assert "invalid_schedule_filename" in proc["error"] and trs == [] and brs == [], proc
            assert victim.is_file() and victim.read_bytes() == b"keep-me", "Unrelated file was modified or deleted!"
        # Verify per-task private dir isolation: pre-existing same-name file in work_tmp MUST survive
        sibling = work_tmp / "ok.x.flac"
        sibling.write_bytes(b"sibling-keep")
        orig_dl = pipeline.download_and_verify
        orig_proc = pipeline.process_local_flac
        seen_parents: list[pathlib.Path] = []
        def _fail_after_create(_obj, _sz, _md5, dst):
            seen_parents.append(dst.parent.resolve())
            dst.write_bytes(b"partial")
            raise OSError("simulated_download_failure")
        pipeline.download_and_verify = _fail_after_create
        try:
            proc, trs, brs = pipeline._stage_b_worker(({**base_row, "file_name": "ok.x.flac"}, str(work_tmp), set()))
            assert "simulated_download_failure" in proc["error"] and trs == [] and brs == [], proc
        finally:
            pipeline.download_and_verify = orig_dl
        assert seen_parents and seen_parents[-1] != work_tmp.resolve(), seen_parents
        assert sibling.is_file() and sibling.read_bytes() == b"sibling-keep", "Sibling file in shared tmp_dir was touched!"
        assert [p.name for p in work_tmp.iterdir()] == ["ok.x.flac"], f"Task temp dir leaked: {list(work_tmp.iterdir())}"
        # Verify successful _stage_b_worker path cleans its own private dir and preserves sibling
        def _ok_dl(_obj, _sz, _md5, dst):
            seen_parents.append(dst.parent.resolve())
            dst.write_bytes(b"mock-flac")
            return "deadbeef", 9
        pipeline.download_and_verify = _ok_dl
        pipeline.process_local_flac = lambda *_a, **_kw: ([{"mock": "1"}], 1)
        try:
            proc, trs, brs = pipeline._stage_b_worker(({**base_row, "file_name": "ok.x.flac"}, str(work_tmp), set()))
            assert proc["error"] == "" and proc["n_tracks"] == "1" and len(trs) == 1 and brs == [], proc
        finally:
            pipeline.download_and_verify = orig_dl
            pipeline.process_local_flac = orig_proc
        assert seen_parents[-1] != work_tmp.resolve() and [p.name for p in work_tmp.iterdir()] == ["ok.x.flac"]
        assert sibling.read_bytes() == b"sibling-keep"
        assert victim.is_file() and victim.read_bytes() == b"keep-me"
    print("PASS test_11_stage_b_filename_safety_and_private_dir")


if __name__ == "__main__":
    test_1_genuine_maternal_social_coda_and_quiet_noise()
    test_2_stationary_seabed_bounce_shifted_outcome()
    test_3_t3794_moving_bottom_and_dual_hbot()
    test_4_float64_spike_immunity()
    test_5_harp_rest_split_and_valid_flac_without_harp()
    test_6_t2994_two_whales_one_depth()
    test_7_burst_mask_fast_coda_echo_seabed()
    test_8_verdicts_and_score_check_parity()
    test_9_dense_codas_without_echo_negative_control()
    test_10_pipeline_main_smoke()
    test_11_stage_b_filename_safety_and_private_dir()
    print("ALL 11 OFFLINE TESTS PASSED")
