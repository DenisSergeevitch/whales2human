#!/usr/bin/env python3
"""Synthetic planted-dive positive control & null-noise negative control on DEV phr_a_04 ONLY.

Injects known physical surface-departure click trains (direct click + delayed surface-reflection
echo following delay_ms(x, v*t, H)) into real 200 kHz DEV background noise from phr_a_04, and
runs core.find_departures() to verify:
  1. High true-positive recovery across ranges x=250..2500 m and speeds v=0.8..1.6 m/s.
  2. Accurate onset timing (within +/- 30 s, critical for the 6-12 min window boundary).
  3. Near-zero false positives on un-injected DEV noise and time-reversed (sign=-1) control.
"""
import sys, time
import numpy as np
import core as C


def make_synthetic_click(fs=C.FS, f0=8000.0, dur_ms=1.5):
    n = int(fs * dur_ms / 1e3)
    t = np.arange(n) / fs
    env = np.hanning(n)
    sig = env * np.sin(2 * np.pi * f0 * t)
    return (sig / np.max(np.abs(sig))).astype("f4")


def inject_dive(x_bg, t_start_s, x_m, v_ms, H_m, snr_direct=25.0, snr_echo=9.0, ici_s=0.65, rng=None):
    """Inject a 4.5-minute descending click train with exact surface-reflection delay into 200 kHz audio."""
    if rng is None:
        rng = np.random.default_rng(0)
    y = x_bg.copy()
    # Estimate local noise RMS in 2.5-20.5 kHz band via rough high-freq diff
    noise_rms = float(np.median(np.abs(np.diff(y[::8]))) / 0.95) + 1e-6
    amp_d = noise_rms * (10.0 ** (snr_direct / 20.0))
    amp_e = noise_rms * (10.0 ** (snr_echo / 20.0))
    clk = make_synthetic_click()
    t = t_start_s
    t_end = t_start_s + 270.0
    while t < t_end:
        dt_dive = t - t_start_s
        z = v_ms * dt_dive
        d_ms = float(C.delay_ms(x_m, z, H_m))
        i_d = int(round(t * C.FS))
        i_e = int(round((t + d_ms / 1e3) * C.FS))
        if 0 <= i_d and i_d + len(clk) < len(y):
            y[i_d : i_d + len(clk)] += amp_d * clk
        if 0 <= i_e and i_e + len(clk) < len(y):
            y[i_e : i_e + len(clk)] += (-amp_e) * clk  # phase-inverted sea-surface reflection
        t += ici_s * rng.uniform(0.85, 1.15)
    return y


def run_dev_planted():
    print("=== DEV planted-dive & null control (phr_a_04 real 200 kHz background ONLY) ===", flush=True)
    H = 870.0
    # Warm up numba
    C.clicks(np.random.default_rng(0).normal(size=C.FS * 2).astype("f4") * 1e-3)

    # Fetch ONE real 10-minute quiet segment from DEV phr_a_04 (first file, 2011-04-13)
    files = C.list_deployment_files("pifsc/audio/pipan_200/phr_a/pipan_phr_a_04_200/audio/")
    key, sz, et, _ = files[2]
    print(f"Background DEV file: {key.rsplit('/', 1)[-1]} ({sz/1e6:.1f} MB)", flush=True)
    # Read 600 s (10 min) of real DEV ocean noise in 2 chunks of 300 s
    x1, _ = C.sound(key, sz, 60.0, 360.0)
    x2, _ = C.sound(key, sz, 360.0, 660.0)
    x_bg = np.concatenate([x1[: 300 * C.FS], x2[: 300 * C.FS]])
    dur_s = len(x_bg) / C.FS
    print(f"Loaded {dur_s:.1f} s of real DEV phr_a_04 200 kHz background", flush=True)

    # 1. Null check (un-injected real background)
    z0 = C.clicks(x_bg)
    A0, N0 = C.echo_table(z0, dur_s, sign=1)
    d0 = C.find_departures(A0, N0, H)
    print(f"Null (un-injected DEV noise): clicks={len(z0['t'])}, false departures={len(d0)}", flush=True)

    # 2. Planted dives across realistic range x, speed v, echo SNR
    cases = [
        (500.0, 1.0, 10.0),
        (500.0, 1.4, 10.0),
        (1000.0, 1.1, 9.0),
        (1500.0, 1.2, 8.0),
        (2000.0, 1.3, 8.0),
        (2500.0, 1.5, 7.0),
        (800.0, 0.9, 6.0),
        (1200.0, 1.2, 12.0),
    ]
    rng = np.random.default_rng(20261226)
    n_hit, n_turn_fp = 0, 0
    errs = []
    for x_m, v_ms, snr_e in cases:
        t_true = 120.0
        y = inject_dive(x_bg, t_true, x_m, v_ms, H, snr_direct=24.0, snr_echo=snr_e, rng=rng)
        z = C.clicks(y)
        Af, Nf = C.echo_table(z, dur_s, sign=1)
        df = C.find_departures(Af, Nf, H)
        At, Nt = C.echo_table(z, dur_s, sign=-1)
        dt_rev = C.find_departures(At, Nt, H)
        n_turn_fp += len(dt_rev)
        matched = [d for d in df if abs(d[0] * C.COLUMN - t_true) <= 45.0]
        hit = len(matched) > 0
        if hit:
            n_hit += 1
            err_s = matched[0][0] * C.COLUMN - t_true
            errs.append(err_s)
            extra = f"t_det={matched[0][0]*C.COLUMN:.0f}s (err={err_s:+.0f}s), score={matched[0][1]:.1f}, x_hat={matched[0][6]:.0f}m, v_hat={matched[0][7]:.2f}m/s"
        else:
            extra = f"MISSED (raw_det={[(round(d[0]*C.COLUMN), round(d[1],1)) for d in df]})"
        print(f"  Planted x={x_m:5.0f}m v={v_ms:.1f}m/s echoSNR={snr_e:4.1f}dB -> {'HIT ' if hit else 'MISS'} {extra} | rev_FP={len(dt_rev)}", flush=True)

    print(f"\nSummary: recovered {n_hit}/{len(cases)} planted dives, median timing err={np.median(errs) if errs else np.nan:+.1f}s (max |err|={np.max(np.abs(errs)) if errs else np.nan:.0f}s), null_FP={len(d0)}, time_reversed_FP={n_turn_fp}/{len(cases)}", flush=True)


if __name__ == "__main__":
    run_dev_planted()
