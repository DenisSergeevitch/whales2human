#!/usr/bin/env python3
"""Synthetic unit tests for experiments/caller-hunts-two-oceans/score.py.

ZERO real NOAA audio fetched or scored. Tests:
  1. Zero lookahead in Q2 causal eligibility (forward & reverse).
  2. Null calibration on 200 synthetic random-hunt studies (HELD FP rate <= 5%).
  3. Planted-effect recovery (+15% post-coda hunts pass p_shift and p_turn).
  4. Q3 Hilbert-envelope autocorrelation IPI accuracy on 3.5 ms and 5.2 ms clicks.
"""
import importlib.util
import pathlib
import sys
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("ch2_score", HERE / "score.py")
sc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sc)


def make_hunt_train(start_s, n_clicks, ici_s=0.65, jitter=0.02, rng=None):
    if rng is None:
        rng = np.random.default_rng(0)
    gaps = np.clip(ici_s + rng.normal(0.0, jitter, size=n_clicks - 1), 0.45, 1.5)
    return np.r_[start_s, start_s + np.cumsum(gaps)]


def test_causality():
    print("Test 1: Q2 strict zero-lookahead invariance (forward & reverse)...")
    rng = np.random.default_rng(101)
    n_checks = 0
    for trial in range(100):
        # Place a row at [100.0, 100.6], cutoff = 103.6
        ca, cz = 100.0, 100.6
        cutoff = cz + sc.FORECAST_DELAY_S
        base_clicks = np.sort(np.r_[
            rng.uniform(50.0, 99.0, size=int(rng.integers(0, 8))),
            rng.uniform(100.7, cutoff - 0.01, size=int(rng.integers(0, 4))),
        ])
        # Mutate clicks >= cutoff and add an unfinished row starting inside [102, 104]
        rows_a = [(ca, cz)]
        rows_b = [(ca, cz), (102.0, 104.0)]  # unfinished at cutoff 103.6!
        clicks_a = np.sort(np.r_[base_clicks, rng.uniform(cutoff, 200.0, size=10)])
        clicks_b = np.sort(np.r_[base_clicks, make_hunt_train(cutoff + 0.05, 12, rng=rng)])
        sil_a, _, _ = sc.eval_call_forward(clicks_a, rows_a, ca, cz, causal_rows_only=True)
        sil_b, _, _ = sc.eval_call_forward(clicks_b, rows_b, ca, cz, causal_rows_only=True)
        assert sil_a == sil_b, f"Forward causality violation on trial {trial}: {sil_a} vs {sil_b}"

        # Also test exact reverse symmetry
        rev_cut = ca - sc.FORECAST_DELAY_S
        r_base = np.sort(np.r_[
            rng.uniform(rev_cut + 0.01, 99.9, size=int(rng.integers(0, 4))),
            rng.uniform(101.0, 150.0, size=int(rng.integers(0, 8))),
        ])
        rc_a = np.sort(np.r_[r_base, rng.uniform(20.0, rev_cut, size=10)])
        rc_b = np.sort(np.r_[r_base, make_hunt_train(rev_cut - 10.0, 12, rng=rng)])
        rr_a = [(ca, cz)]
        rr_b = [(ca, cz), (95.0, 99.0)]  # unfinished in reverse time (starts < ca)
        rsil_a, _ = sc.eval_call_reverse(rc_a, rr_a, ca, cz, causal_rows_only=True)
        rsil_b, _ = sc.eval_call_reverse(rc_b, rr_b, ca, cz, causal_rows_only=True)
        assert rsil_a == rsil_b, f"Reverse causality violation on trial {trial}: {rsil_a} vs {rsil_b}"
        n_checks += 2

    # Specific edge case: click at z+2.90 is slow alone, non-slow if paired with click at z+3.15
    ca, cz = 100.0, 100.6
    c_only = np.array([103.50])  # 2.90 s after z
    c_with_late = np.array([103.50, 103.75])  # 3.15 s after z (AFTER cutoff 103.60)
    s1, _, _ = sc.eval_call_forward(c_only, [(ca, cz)], ca, cz, causal_rows_only=True)
    s2, _, _ = sc.eval_call_forward(c_with_late, [(ca, cz)], ca, cz, causal_rows_only=True)
    assert s1 is False and s2 is False, f"Slow-click lookahead edge case failed: {s1}, {s2}"
    print(f"  PASS ({n_checks} forward/reverse trials + slow-click edge case)")


def _sim_study(rng, n_enc, planted_prob=0.0):
    win_recs = []
    for e in range(n_enc):
        ca, cz = 180.0, 180.6
        rows = [(ca, cz)]
        # Plant 1 random background hunt somewhere in [40, 310]
        h_bg = float(rng.uniform(40.0, 310.0))
        clicks = make_hunt_train(h_bg, 25, ici_s=0.65, rng=rng)
        if planted_prob > 0 and rng.random() < planted_prob:
            clicks = np.sort(np.r_[clicks, make_hunt_train(cz + 6.0, 22, ici_s=0.65, rng=rng)])
        fs, fh, fsh = sc.shift_profile(clicks, rows, [(ca, cz)], False, False, 360.0)
        rs, rh, rsh = sc.shift_profile(clicks, rows, [(ca, cz)], False, True, 360.0)
        win_recs.append({
            "encounter_2d": f"E{e:03d}",
            "fwd_silent": fs, "fwd_hits": fh, "fwd_shifts": fsh,
            "rev_silent": rs, "rev_hits": rh, "rev_shifts": rsh,
        })
    return win_recs


def test_null_calibration():
    print("Test 2: Null calibration (200 synthetic null studies, 50 encs each)...")
    rng = np.random.default_rng(2026)
    old_s, old_t, old_b = sc.N_SHIFT_DRAWS, sc.N_SIGN_DRAWS, sc.N_BOOT_DRAWS
    sc.N_SHIFT_DRAWS, sc.N_SIGN_DRAWS, sc.N_BOOT_DRAWS = 499, 499, 400
    try:
        fps = 0
        for k in range(200):
            recs = _sim_study(rng, 50, planted_prob=0.0)
            res = sc.score_collection(recs, [1, k], [2, k], [3, k])
            held = (
                res["n_silent"] >= 20
                and res["p_shift"] <= 0.05
                and (res["ci_lo"] or -1.0) > 0.0
                and res["loo_min_share"] >= 0.5
                and res["p_turn"] <= 0.05
            )
            if held:
                fps += 1
        fp_rate = fps / 200.0
        print(f"  Null FP count: {fps}/200 ({fp_rate*100:.1f}%)")
        assert fp_rate <= 0.05, f"Null FP rate too high: {fp_rate:.3f}"
        print("  PASS")
    finally:
        sc.N_SHIFT_DRAWS, sc.N_SIGN_DRAWS, sc.N_BOOT_DRAWS = old_s, old_t, old_b


def test_planted_effect():
    print("Test 3: Planted +15% post-coda hunt recovery (50 encs)...")
    rng = np.random.default_rng(777)
    old_s, old_t, old_b = sc.N_SHIFT_DRAWS, sc.N_SIGN_DRAWS, sc.N_BOOT_DRAWS
    sc.N_SHIFT_DRAWS, sc.N_SIGN_DRAWS, sc.N_BOOT_DRAWS = 999, 999, 500
    try:
        recs = _sim_study(rng, 50, planted_prob=0.22)
        res = sc.score_collection(recs, [10, 0], [10, 1], [10, 2])
        print(f"  Planted: hits={res['n_hits']}/{res['n_silent']} usual={res['usual']:.2f} "
              f"excess={res['excess_rate']:+.3f} ci=[{res['ci_lo']}, {res['ci_hi']}] "
              f"p_shift={res['p_shift']} p_turn={res['p_turn']}")
        assert res["excess_rate"] > 0.08, "Excess too low"
        assert res["p_shift"] <= 0.05, "Failed p_shift"
        assert res["p_turn"] <= 0.05, "Failed p_turn"
        print("  PASS")
    finally:
        sc.N_SHIFT_DRAWS, sc.N_SIGN_DRAWS, sc.N_BOOT_DRAWS = old_s, old_t, old_b


def test_ipi_extractor():
    print("Test 4: Q3 Hilbert-envelope autocorrelation IPI extractor...")
    fs = 200000.0
    rng = np.random.default_rng(99)
    for target_ms in (3.5, 5.2):
        dur = 0.05
        t = np.arange(int(dur * fs)) / fs
        x = rng.normal(0.0, 0.005, size=len(t))
        t0 = 0.020
        for amp, lag_ms in [(1.0, 0.0), (0.65, target_ms), (0.35, 2 * target_ms)]:
            tc = t0 + lag_ms * 1e-3
            pulse = amp * np.exp(-0.5 * ((t - tc) / 0.00012) ** 2) * np.cos(2 * np.pi * 8000.0 * (t - tc))
            x += pulse
        est = sc.extract_click_ipi_ms(x.astype(np.float32), fs, t0)
        assert est is not None, f"IPI returned None for {target_ms} ms"
        err = abs(est - target_ms)
        print(f"  target={target_ms:.2f} ms -> est={est:.4f} ms (err={err:.4f} ms)")
        assert err <= 0.05, f"IPI error {err:.4f} > 0.05 ms"
    print("  PASS")


def test_fast_coda_and_echo_collapse():
    print("Test 5: Fast-coda IPI preservation & multipath copy collapse in steady_window_flags...")
    fs = 200000.0
    rng = np.random.default_rng(123)
    # 5-click fast coda with 50 ms gaps (0.000, 0.050, 0.100, 0.150, 0.200 s) and 3.50 ms IPI
    coda_times = np.array([10.00, 10.05, 10.10, 10.15, 10.20])
    dur = 0.5
    t = np.arange(int(dur * fs)) / fs
    x = rng.normal(0.0, 0.005, size=len(t))
    for ct in coda_times:
        t0 = ct - 9.9
        for amp, lag_ms in [(1.0, 0.0), (0.65, 3.5), (0.35, 7.0)]:
            tc = t0 + lag_ms * 1e-3
            x += amp * np.exp(-0.5 * ((t - tc) / 0.00012) ** 2) * np.cos(2 * np.pi * 8000.0 * (t - tc))
    t_prim, _, x_hp = sc.detect_clicks_in_window(x.astype(np.float32), fs)
    t_prim_abs = t_prim + 9.9
    in_coda_raw = t_prim_abs[(t_prim_abs >= 9.99) & (t_prim_abs <= 10.32)]
    in_coda, _ = sc._collapse_copies(in_coda_raw, sc.IPI_CLICK_COLLAPSE_S)
    assert len(in_coda) == 5, f"Expected all 5 fast-coda clicks after 20 ms pulse collapse, got {len(in_coda)}: {in_coda}"
    c_vals = [v for tc in in_coda if (v := sc.extract_click_ipi_ms(x_hp, fs, float(tc - 9.9))) is not None]
    assert len(c_vals) >= 4, f"Expected >=4 IPI clicks from fast coda, got {len(c_vals)}"
    med_ipi = sc.summarize_ipi(c_vals)
    assert med_ipi is not None and abs(med_ipi - 3.5) <= 0.05, f"Fast-coda IPI mismatch: {med_ipi}"

    # Hunting train at 0.65 s ICI with +50 ms multipath echo copy after EVERY click
    base_hunt = make_hunt_train(50.0, 20, ici_s=0.65, jitter=0.01, rng=rng)
    hunt_with_echoes = np.sort(np.r_[base_hunt, base_hunt + 0.050])
    flags_clean = sc.steady_window_flags(base_hunt, win_len=120.0)
    flags_echo = sc.steady_window_flags(hunt_with_echoes, win_len=120.0)
    assert np.array_equal(flags_clean, flags_echo), "Multipath +50 ms echo copies altered steady_window_flags!"
    print(f"  PASS (fast coda retained {len(in_coda)}/5 clicks, med_ipi={med_ipi:.4f} ms; echoed steady flags exact match)")


if __name__ == "__main__":
    test_causality()
    test_null_calibration()
    test_planted_effect()
    test_ipi_extractor()
    test_fast_coda_and_echo_collapse()
    print("\nALL SYNTHETIC TESTS PASS")
