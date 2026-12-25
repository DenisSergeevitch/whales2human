#!/usr/bin/env python3
"""Synthetic planted-signal validation for experiments/dual-viewpoint-ipi/pipeline.py.
Tests FIVE controlled synthetic 200 kHz scenarios BEFORE touching any blind data:
  1. Female/juvenile sperm whale (IPI = 3.60 ms) + drifting surface echo + 12 dB sign-flip + shifting 20 m seabed bounce
  2. Atlantic male sperm whale   (IPI = 5.80 ms) + drifting surface echo + 14 dB sign-flip + shifting 20 m seabed bounce
  3. Giant Pacific bull whale    (IPI = 8.50 ms) + drifting surface echo + 12 dB sign-flip + shifting 20 m seabed bounce
  4. NEGATIVE CONTROL (seabed bounce ONLY, ZERO internal IPI!): single-pulse click + 20 m seabed bounce shifting from 4.20 ms (direct) to 8.49 ms (surface echo)
  5. NEGATIVE CONTROL (ambient noise + HARP 75s disk-write burst + 40 kHz HF dolphin clicks): must yield 0 tracks!
"""
from __future__ import annotations

import math
import sys
import pathlib
import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import pipeline as pl
import score as sc


def make_pulse(sr: int, f0: float = 5500.0, bw: float = 3500.0) -> np.ndarray:
    """Short damped broadband sperm-whale-like single pulse (~0.8 ms)."""
    n = int(0.002 * sr)
    t = np.arange(n) / float(sr)
    env = np.exp(-t / 0.00025) * np.sin(np.pi * np.minimum(t / 0.0003, 1.0))
    sig = env * (np.sin(2.0 * np.pi * f0 * t) + 0.5 * np.sin(2.0 * np.pi * (f0 + bw * 0.6) * t + 0.7))
    return sig / (np.max(np.abs(sig)) + 1e-12)


def add_at(buf: np.ndarray, t_s: float, wav: np.ndarray, amp: float, sr: int):
    i0 = int(round(t_s * sr))
    i1 = i0 + len(wav)
    if 0 <= i0 and i1 < len(buf):
        buf[i0:i1] += amp * wav


def make_sperm_click(sr: int, ipi_ms: float, bot_ms: float, has_ipi: bool = True, p1_amp: float = 0.75, p2_amp: float = 0.45, bot_amp: float = 0.35) -> np.ndarray:
    p = make_pulse(sr)
    n_tot = int(0.032 * sr)
    w = np.zeros(n_tot, dtype=np.float64)
    add_at(w, 0.0, p, 1.0, sr)
    if has_ipi:
        add_at(w, ipi_ms * 1e-3, p, p1_amp, sr)
        add_at(w, 2.0 * ipi_ms * 1e-3, p, p2_amp, sr)
    if bot_ms > 0.0 and bot_amp > 0.0:
        # Seabed bounce copies the whole incoming click at +bot_ms!
        w_copy = w.copy()
        sh = int(round(bot_ms * 1e-3 * sr))
        if sh < n_tot:
            w[sh:] += bot_amp * w_copy[: n_tot - sh]
    return w


def synth_scene(
    seed: int, ipi_ms: float | None, dt0_ms: float, dt1_ms: float, z_h: float, h_bot: float,
    bot_dir_ms: float, n_clicks: int = 80, dur_s: float = 100.0,
) -> tuple[np.ndarray, int]:
    rng = np.random.default_rng(seed)
    sr = 200000
    x = rng.normal(0.0, 0.015, size=int(dur_s * sr)).astype(np.float64)
    # Generate regular foraging clicks with realistic wandering ICI ~0.85 s
    times = [10.0]
    while len(times) < n_clicks and times[-1] < dur_s - 10.0:
        times.append(times[-1] + float(rng.uniform(0.75, 0.98)))
    for k, tc in enumerate(times):
        frac = k / max(len(times) - 1, 1)
        dt_ms = dt0_ms + (dt1_ms - dt0_ms) * frac + float(rng.normal(0.0, 0.12))
        bot_dir_k = bot_dir_ms + 0.35 * frac + float(rng.normal(0.0, 0.12))
        bot_echo_ms = bot_dir_k + (2.0 * h_bot / z_h) * dt_ms
        # Realistic 14 dB viewpoint sign-flip: echo louder in first half (-7 dB), direct louder in second half (+7 dB)
        dsnr_db = -7.0 + 14.0 * frac
        amp_d = 0.45 * (10.0 ** (max(0.0, dsnr_db) / 20.0)) if dsnr_db > 0 else 0.45 * (10.0 ** (dsnr_db / 20.0))
        amp_e = 0.45 * (10.0 ** (max(0.0, -dsnr_db) / 20.0)) if dsnr_db < 0 else 0.45 * (10.0 ** (-dsnr_db / 20.0))
        amp_d = max(amp_d, 0.22)
        amp_e = max(amp_e, 0.22)
        if ipi_ms is not None:
            # Direct and surface echo have DIFFERENT P0/P1 relative amplitudes (different aspect angles!) but IDENTICAL IPI!
            w_d = make_sperm_click(sr, ipi_ms, bot_dir_k, has_ipi=True, p1_amp=0.80, p2_amp=0.45, bot_amp=0.25)
            w_e = make_sperm_click(sr, ipi_ms, bot_echo_ms, has_ipi=True, p1_amp=0.55, p2_amp=0.35, bot_amp=0.25)
        else:
            # Seabed-bounce-only negative control: ZERO internal IPI, strong seabed bounce!
            w_d = make_sperm_click(sr, 0.0, bot_dir_k, has_ipi=False, bot_amp=0.75)
            w_e = make_sperm_click(sr, 0.0, bot_echo_ms, has_ipi=False, bot_amp=0.75)
        add_at(x, tc, w_d, amp_d, sr)
        add_at(x, tc + dt_ms * 1e-3, -w_e, amp_e, sr)  # surface phase inversion
    return x.astype(np.float32), sr


def main():
    print("=== PLANTED SYNTHETIC VALIDATION (ZERO BLIND DATA) ===")
    all_ok = True
    cases = [
        ("Female/juv 3.60ms", 101, 3.60, 65.0, 75.0, 932.0, 20.0, 2.1, True),
        ("Atl male   5.80ms", 102, 5.80, 110.0, 125.0, 932.0, 20.0, 1.9, True),
        ("Pac bull   8.50ms", 103, 8.50, 80.0, 92.0, 1310.0, 20.0, 1.5, True),
        ("SEABED-ONLY CTRL ", 104, None, 100.0, 110.0, 932.0, 20.0, 4.2, False),
    ]
    for label, seed, ipi, dt0, dt1, zh, hb, bdir, expect_match in cases:
        x, sr = synth_scene(seed, ipi, dt0, dt1, zh, hb, bdir)
        meta = {"ocean": "Synth", "deployment": "synth", "iso_week": "2026-W01", "date_utc": "2026-01-01", "file_name": f"synth_{seed}.flac", "file_sha256": "0" * 64}
        rows = pl.analyze_block(x, sr, zh, hb, meta, 0, "2026-01-01T00:00:00Z")
        assert len(rows) == 1, f"{label}: expected 1 track, got {len(rows)}"
        r = rows[0]
        sel = sc.select_cross_pair(r, q_min=sc.Q_MIN_PRIMARY, mode="primary")
        if expect_match:
            assert sel is not None, f"{label}: failed to reach q>=2.0 ({r})"
            a, b, qp, kind = sel
            err_a, err_b, diff = abs(a - ipi), abs(b - ipi), abs(a - b)
            ok = (err_a <= 0.08) and (err_b <= 0.08) and (diff <= 0.15) and (r["dsnr_sign_flip"] == 1)
            print(f"  PASS={ok} | {label} | n={r['n_pairs']} dt={r['dt_med_ms']:.1f}ms dr={r['dt_drift_ms']:.1f}ms sw={r['dsnr_swing_db']:.1f}dB(flip={r['dsnr_sign_flip']}) | {kind}: {a:.2f} vs {b:.2f} (q={qp:.1f}, Δ={diff:.2f}ms, true={ipi:.2f}ms)")
            all_ok = all_ok and ok
        else:
            # Seabed-bounce-only must NOT match within 0.15 ms!
            matched = (sel is not None) and (abs(sel[0] - sel[1]) <= 0.15)
            ok = not matched
            obs_str = f"{sel[0]:.2f} vs {sel[1]:.2f} (Δ={abs(sel[0]-sel[1]):.2f}ms)" if sel is not None else "unclear (q<2.0)"
            print(f"  PASS={ok} | {label} | n={r['n_pairs']} dt={r['dt_med_ms']:.1f}ms | {obs_str} [must NOT match within 0.15ms!]")
            all_ok = all_ok and ok

    # Case 5: Noise + HARP 75s disk-write burst + 40 kHz HF dolphin click train -> MUST yield 0 tracks!
    rng = np.random.default_rng(105)
    sr = 200000
    x5 = rng.normal(0.0, 0.015, size=100 * sr).astype(np.float64)
    # Plant HARP disk-write burst (18 impulses at 38 ms spacing at t=4s and t=79s)
    p_dw = make_pulse(sr, 4000.0, 2000.0)
    for t_base in (4.0, 79.0):
        for k in range(18):
            add_at(x5, t_base + k * 0.038, p_dw, 0.9, sr)
    # Plant 40 kHz HF dolphin clicks + 70 ms echo
    p_hf = make_pulse(sr, 40000.0, 10000.0)
    for k in range(80):
        tc = 12.0 + k * 0.85
        add_at(x5, tc, p_hf, 0.8, sr)
        add_at(x5, tc + 0.070, p_hf, 0.5, sr)
    meta5 = {"ocean": "Synth", "deployment": "synth", "iso_week": "2026-W01", "date_utc": "2026-01-01", "file_name": "synth_105.flac", "file_sha256": "0" * 64}
    rows5 = pl.analyze_block(x5.astype(np.float32), sr, 932.0, 20.0, meta5, 0, "2026-01-01T00:00:00Z")
    ok5 = len(rows5) == 0
    print(f"  PASS={ok5} | NOISE+BURST+40kHz | tracks={len(rows5)} (must be 0)")
    all_ok = all_ok and ok5

    assert all_ok, "One or more planted validation cases failed!"
    print("ALL 5 PLANTED VALIDATION CASES PASSED!")


if __name__ == "__main__":
    main()
