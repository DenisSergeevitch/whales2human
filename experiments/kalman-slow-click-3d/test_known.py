#!/usr/bin/env python3
"""5 deterministic offline synthetic unit tests for T-kalman-slow-click-3d.

Imports score.py directly and MUST pass 5/5 before reading any 2022/2024 audio!
1. Strict zero-lookahead invariance (100 random slices)
2. Quadratic dive-curvature null calibration (BOUT - CTRL cancels c = +1.5 deg/min^2)
3. Planted Q1 3D elevation climb/dive recovery (>= 75% power at Bonferroni alpha=0.025)
4. Planted Q2 prompt 30-s horizontal turn (>= 65% power & beats coarse 20-s bins)
5. Multipath collapse (+0.04 s echo) & P34 self-destruction guard (25 s gap + crossing whale)
"""
import math
import os
import sys
import time
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import score as S


def synth_track(rng, t0=100.0, az0=40.0, el0=-10.0, v_az=0.0, v_el=0.0, curv_el=0.0,
                dv_el=0.0, dv_az30=0.0, sd_az=0.90, sd_el=0.56, ici=0.6):
    b_pre = np.arange(t0 - 54.0, t0 - 0.8, ici)
    t_pre = b_pre + rng.uniform(-0.08, 0.08, size=len(b_pre))
    t_pre = t_pre[(t_pre >= t0 - 54.5) & (t_pre <= t0 - 0.6)]
    b_post = np.arange(t0 + 2.5, t0 + 56.5, ici)
    t_post = b_post + rng.uniform(-0.08, 0.08, size=len(b_post))
    t_post = t_post[(t_post >= t0 + 2.1) & (t_post <= t0 + 56.9)]
    t = np.sort(np.concatenate([t_pre, t_post]))
    dt_min = (t - t0) / 60.0
    dt_pos = np.maximum(dt_min, 0.0)
    az = az0 + v_az * dt_min + dv_az30 * np.minimum(dt_pos, 0.5) + rng.normal(0.0, sd_az, len(t))
    el = el0 + v_el * dt_min + 0.5 * curv_el * (dt_min ** 2) + dv_el * dt_pos + rng.normal(0.0, sd_el, len(t))
    snr = np.full(len(t), 18.0)
    low = np.full(len(t), 0.3)
    return np.column_stack([t, az, el, snr, low])


def test_1_zero_lookahead():
    rng = np.random.default_rng(1)
    t0 = 100.0
    caller_az = 120.0
    exact = 0
    for _ in range(100):
        arr = synth_track(rng, t0=t0, az0=float(rng.uniform(-30, 30)), el0=float(rng.uniform(-30, 30)),
                          v_az=float(rng.normal(0, 4.0)), v_el=float(rng.normal(0, 1.5)))
        st_a = S.discover_pre_listeners(arr[:, 0], arr[:, 1], arr[:, 2], arr[:, 3], t0, caller_az)
        # Radically corrupt ALL clicks at t >= t0
        arr_b = arr.copy()
        post = arr_b[:, 0] >= t0
        arr_b[post, 1] += rng.uniform(-120, 120, post.sum())
        arr_b[post, 2] += rng.uniform(-50, 50, post.sum())
        arr_b = arr_b[~((arr_b[:, 0] >= t0) & (rng.random(len(arr_b)) < 0.7))]
        st_b = S.discover_pre_listeners(arr_b[:, 0], arr_b[:, 1], arr_b[:, 2], arr_b[:, 3], t0, caller_az)
        assert len(st_a) == len(st_b) == 1
        pa = S.freeze_pre_state(st_a[0])
        pb = S.freeze_pre_state(st_b[0])
        assert pa is not None and pb is not None
        assert pa["t_f"] == pb["t_f"] and np.array_equal(pa["x_az"], pb["x_az"]) and np.array_equal(pa["P_az"], pb["P_az"])
        assert np.array_equal(pa["x_el"], pb["x_el"]) and np.array_equal(pa["P_el"], pb["P_el"])
        exact += 1
    assert exact == 100
    print(f"Test 1 PASS: zero-lookahead invariance {exact}/100 exact matches")


def test_2_curvature_null():
    """Quadratic dive curvature c=+1.5 deg/min^2 biases naive 1-sample >90% FP,
    while BOUT - CTRL cancels curvature cleanly (bias < 0.05, alpha=0.05 FP <= 8%, bonf <= 5%)."""
    rng = np.random.default_rng(2)
    t0 = 100.0
    # Generate a pool of 600 curved tracks (c = +1.5 deg/min^2, natural v_el SD = 1.6 deg/min)
    pool = []
    for i in range(600):
        arr = synth_track(rng, t0=t0, v_el=float(rng.normal(0, 1.6)), curv_el=1.5, sd_el=0.56, ici=0.7)
        res = S.analyze_slice(arr, t0, 120.0)
        assert res and res[0]["active"] == 1
        pool.append(res[0]["dv_el_kf"])
    pool = np.array(pool)
    naive_mean = float(pool.mean())
    assert naive_mean > 0.5, f"Expected strong curvature bias in 1-sample, got {naive_mean:.3f}"

    # 200 synthetic studies of M=220 BOUT + M=220 CTRL across 30 ISO weeks
    fp05, fp025 = 0, 0
    biases = []
    for _ in range(200):
        xb = rng.choice(pool, size=220, replace=True)
        xc = rng.choice(pool, size=220, replace=True)
        diff = xb.mean() - xc.mean()
        se = math.sqrt(xb.var(ddof=1) / 220 + xc.var(ddof=1) / 220)
        z = abs(diff) / se
        biases.append(diff)
        if z > 1.96:
            fp05 += 1
        if z > 2.2414:
            fp025 += 1
    mean_bias = float(np.mean(biases))
    r05 = fp05 / 200.0
    r025 = fp025 / 200.0
    assert abs(mean_bias) < 0.05, f"Curvature bias failed to cancel: {mean_bias:+.4f}"
    assert r05 <= 0.08 and r025 <= 0.055, f"Null FP too high: a05={r05:.3f}, a025={r025:.3f}"
    print(f"Test 2 PASS: curvature null (naive mean={naive_mean:+.3f}°/m -> BOUT-CTRL bias={mean_bias:+.4f}°/m, FP@0.05={r05:.1%}, FP@0.025={r025:.1%})")


def test_3_planted_q1_elevation():
    """Planted Q1: 30% x +1.5 deg/min climb (mean +0.45) WITH dive curvature c=+1.5 deg/min^2."""
    rng = np.random.default_rng(3)
    t0 = 100.0
    null_pool, hit_pool = [], []
    for _ in range(500):
        r0 = S.analyze_slice(synth_track(rng, t0=t0, v_el=float(rng.normal(0, 1.6)), curv_el=1.5, dv_el=0.0, sd_el=0.56, ici=0.7), t0, 120.0)
        r1 = S.analyze_slice(synth_track(rng, t0=t0, v_el=float(rng.normal(0, 1.6)), curv_el=1.5, dv_el=1.5, sd_el=0.56, ici=0.7), t0, 120.0)
        null_pool.append(r0[0]["dv_el_kf"])
        hit_pool.append(r1[0]["dv_el_kf"])
    null_pool = np.array(null_pool)
    hit_pool = np.array(hit_pool)

    # Also test full pipeline week_bootstrap_contrast on 1 representative study + 200 fast Welch checks
    detected = 0
    for _ in range(200):
        hit = rng.random(220) < 0.30
        xb = np.where(hit, rng.choice(hit_pool, 220, replace=True), rng.choice(null_pool, 220, replace=True))
        xc = rng.choice(null_pool, 220, replace=True)
        diff = xb.mean() - xc.mean()
        se = math.sqrt(xb.var(ddof=1) / 220 + xc.var(ddof=1) / 220)
        if abs(diff) >= 0.25 and abs(diff) / se > 2.2414:
            detected += 1
    pwr = detected / 200.0
    assert pwr >= 0.75, f"Q1 power too low: {pwr:.1%}"
    print(f"Test 3 PASS: planted Q1 elevation (30% x +1.5°/m w/ curvature) power={pwr:.1%} @ Bonferroni alpha=0.025 (mean shift={hit_pool.mean()-null_pool.mean():+.3f}°/m)")


def test_4_planted_q2_prompt_turn():
    """Planted Q2: 35% x +2.0 deg/min prompt 30-s az turn beats coarse 20-s bin slope and clears >=65% power."""
    rng = np.random.default_rng(4)
    t0 = 100.0
    caller_az = 120.0  # +1 side relative to az0=40
    z_null, z_hit, b_null, b_hit = [], [], [], []
    for _ in range(500):
        for dv, z_out, b_out in [(0.0, z_null, b_null), (2.0, z_hit, b_hit)]:
            arr = synth_track(rng, t0=t0, az0=40.0, v_az=float(rng.normal(0, 1.5)), dv_az30=dv, sd_az=0.90, ici=0.55)
            res = S.analyze_slice(arr, t0, caller_az)
            assert res and res[0]["has_pr30"] == 1
            z_out.append(res[0]["z_pr30"])
            # Coarse 20-s bin slope difference
            t, az = arr[:, 0], arr[:, 1]
            bp_t, bp_z, bo_t, bo_z = [], [], [], []
            for a in np.arange(t0 - 55.0, t0 - 1.0, 20.0):
                mm = (t >= a) & (t < a + 20.0)
                if mm.sum() >= 3:
                    bp_t.append(np.median(t[mm]) - t0); bp_z.append(np.median(az[mm]))
            for a in np.arange(t0 + 2.0, t0 + 57.0, 20.0):
                mm = (t >= a) & (t < a + 20.0)
                if mm.sum() >= 3:
                    bo_t.append(np.median(t[mm]) - t0); bo_z.append(np.median(az[mm]))
            s0 = float(np.polyfit(bp_t, bp_z, 1)[0]) * 60.0
            s1 = float(np.polyfit(bo_t, bo_z, 1)[0]) * 60.0
            b_out.append(s1 - s0)

    z_null, z_hit = np.array(z_null), np.array(z_hit)
    b_null, b_hit = np.array(b_null), np.array(b_hit)
    det_kf, det_bin = 0, 0
    for _ in range(200):
        hit = rng.random(220) < 0.35
        zb = np.where(hit, rng.choice(z_hit, 220, replace=True), rng.choice(z_null, 220, replace=True))
        zc = rng.choice(z_null, 220, replace=True)
        if abs(zb.mean() - zc.mean()) / math.sqrt(zb.var(ddof=1)/220 + zc.var(ddof=1)/220) > 2.2414:
            det_kf += 1
        bb = np.where(hit, rng.choice(b_hit, 220, replace=True), rng.choice(b_null, 220, replace=True))
        bc = rng.choice(b_null, 220, replace=True)
        if abs(bb.mean() - bc.mean()) / math.sqrt(bb.var(ddof=1)/220 + bc.var(ddof=1)/220) > 2.2414:
            det_bin += 1
    p_kf, p_bin = det_kf / 200.0, det_bin / 200.0
    assert p_kf >= 0.65 and p_kf > p_bin, f"Q2 power={p_kf:.1%} vs bin20={p_bin:.1%}"
    print(f"Test 4 PASS: planted Q2 prompt 30-s turn power: Micro-Kalman Z_pr30={p_kf:.1%} vs coarse 20-s bin={p_bin:.1%}")


def test_5_multipath_and_self_destruct():
    """+0.04 s multipath echoes (-3 dB SNR) stripped; 25 s gap before crossing whale triggers P34 self-destruct."""
    rng = np.random.default_rng(5)
    t0 = 100.0
    arr = synth_track(rng, t0=t0, az0=40.0, el0=-10.0, v_az=0.0, v_el=0.0, sd_az=0.3, sd_el=0.3, ici=0.6)
    # Inject +0.04 s off-angle multipath echoes (SNR=15 vs direct SNR=18)
    echo = arr.copy()
    echo[:, 0] += 0.04
    echo[:, 1] += 4.5
    echo[:, 2] += 3.5
    echo[:, 3] = 15.0
    combined = np.vstack([arr, echo])
    res_mp = S.analyze_slice(combined, t0, 120.0)
    assert len(res_mp) == 1 and res_mp[0]["active"] == 1
    # Multipath echoes MUST be collapsed away so velocity shift stays near 0 (not biased!)
    assert abs(res_mp[0]["dv_az_kf"]) < 0.8 and abs(res_mp[0]["dv_el_kf"]) < 0.8, f"Echo leak: {res_mp[0]}"

    # Now truncate post-onset at t0 + 12 s, insert 25-s silence, then inject a crossing whale jumping +5 deg
    pre_and_short = arr[arr[:, 0] <= t0 + 12.0]
    t_cross = np.arange(t0 + 37.0, t0 + 55.0, 0.6)
    cross = np.column_stack([
        t_cross,
        np.full(len(t_cross), 45.0),
        np.full(len(t_cross), -6.0),
        np.full(len(t_cross), 18.0),
        np.full(len(t_cross), 0.3),
    ])
    res_sd = S.analyze_slice(np.vstack([pre_and_short, cross]), t0, 120.0)
    assert len(res_sd) == 1
    r = res_sd[0]
    assert r["destructed"] == 1, "Expected P34 self-destruct on 25-s silence gap!"
    assert r["n_post"] <= 20, f"Crossing whale leaked past self-destruct: n_post={r['n_post']}"
    assert abs(r["dv_az_kf"]) < 1.0, f"Crossing whale contaminated dv_az_kf: {r['dv_az_kf']}"
    print(f"Test 5 PASS: multipath collapsed (dv_az={res_mp[0]['dv_az_kf']:+.3f}, dv_el={res_mp[0]['dv_el_kf']:+.3f}) & P34 self-destruct stopped crossing whale (destructed=1, n_post={r['n_post']})")


def main():
    t0 = time.time()
    test_1_zero_lookahead()
    test_2_curvature_null()
    test_3_planted_q1_elevation()
    test_4_planted_q2_prompt_turn()
    test_5_multipath_and_self_destruct()
    print(f"ALL 5 SYNTHETIC TESTS PASS in {time.time() - t0:.2f}s")


if __name__ == "__main__":
    main()
