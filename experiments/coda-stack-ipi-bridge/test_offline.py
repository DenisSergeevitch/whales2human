#!/usr/bin/env python3
"""Offline unit tests for v2 coda-stack-ipi-bridge (zero network)."""
from __future__ import annotations

import hashlib
import json
import math
import pathlib
import subprocess
import sys
import tempfile

import numpy as np
import soundfile as sf

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import check as chk
import eval_t2994 as ev
import posthoc_audit as ph
import stack_estimator as se
import validate as val


def test_coda_stack_accuracy_and_weak_p1() -> None:
    rng = np.random.default_rng(10)
    for true_ipi in (2.30, 3.74, 5.45):
        x, marks = val._synth_coda(rng, 990.0, 14.5, 226.0, true_ipi, 24.0, "single_clean", n_clicks=6)
        # Pass noisy nominal echo_ms (-3.5 ms offset, matching real 2184.3944 regime)
        c, _ = se.process_call_stack(x, val.SYNTH_SR, 0.0, marks, 222.5, 990.0, marks)
        assert c["status"] == "verified_dual", f"failed on {true_ipi}: {c}"
        assert abs(c["d_ipi_ms"] - true_ipi) <= 0.08
        assert abs(c["e_ipi_ms"] - true_ipi) <= 0.08

    # Off-axis weak P1 = 0.15 * P0 recovered on D at 28 dB SNR
    x, marks = val._synth_coda(rng, 1163.0, 14.5, 160.0, 2.55, 28.0, "offaxis_weak_p1", n_clicks=6)
    c, _ = se.process_call_stack(x, val.SYNTH_SR, 0.0, marks, 163.0, 1163.0, marks)
    assert c["d_conf"] == "confident" and abs(c["d_ipi_ms"] - 2.55) <= 0.08, c


def test_large_lag_seabed_caught_up_to_20ms() -> None:
    rng = np.random.default_rng(11)
    # 5.45 ms direct seabed bounce at PHR B (z_h=990, h_bot=14.5, dt=226) -> echo bounce at ~10.85 ms (> v1's 10.5 ms cap!)
    x, marks = val._synth_coda(rng, 990.0, 14.5, 226.0, None, 26.0, "large_lag_seabed", n_clicks=7)
    c, _ = se.process_call_stack(x, val.SYNTH_SR, 0.0, marks, 226.0, 990.0, marks)
    assert c["status"] == "shifted_seabed", c
    assert math.isfinite(c["e_probe_lag_ms"]) and c["e_probe_lag_ms"] > 10.5, c


def test_jackknife_rejects_spliced_coda_and_t3794_gates_verdict() -> None:
    def _c(med: float, st: str = "verified_dual", jk: int = 1, t3794: int = 1) -> dict:
        return {"in_exchange": 1, "status": st, "d_jk_ok": jk, "e_jk_ok": jk, "t3794_nom_union_excl": t3794, "d_ipi_ms": med}

    assert se.exchange_verdict([_c(2.60), _c(3.70)])["verdict"] == "multi_caller"
    assert se.exchange_verdict([_c(2.60), _c(3.70)], noise_ok=False)["verdict"] == "invalidated_by_noise_control"
    assert se.exchange_verdict([_c(2.60), _c(2.68)])["verdict"] == "single_consistent"
    assert se.exchange_verdict([_c(2.60, t3794=0), _c(3.70)])["verdict"] == "unresolved"
    assert se.exchange_verdict([_c(2.60, jk=0), _c(3.70)])["verdict"] == "unresolved"

    # Physical 3+2 spliced coda ([2.5 ms x 3, 4.5 ms x 2]) must NOT become confident
    rng = np.random.default_rng(12)
    x1, m1 = val._synth_coda(rng, 990.0, 14.5, 226.0, 2.50, 24.0, "single_clean", n_clicks=6)
    x2, m2 = val._synth_coda(rng, 990.0, 14.5, 226.0, 4.50, 24.0, "single_clean", n_clicks=6)
    cuts = [se.extract_click_cut(x1, val.SYNTH_SR, m1[i], 0.002) for i in range(3)] + [se.extract_click_cut(x2, val.SYNTH_SR, m2[i], 0.002) for i in range(2)]
    res = se.stack_coda_path([c for c in cuts if c is not None], val.SYNTH_SR)
    assert res["conf"] != "confident", f"spliced 3+2 coda passed confident: {res}"


def test_widened_collision_guard_and_harp_fail_closed() -> None:
    # Self-echo 12 ms before direct click is caught by widened [-14, +24] ms window
    assert se.has_neighbor_collision(1.000, [0.988, 1.000], ignore_time=1.000) is True
    assert se.has_neighbor_collision(1.000, [0.980, 1.000], ignore_time=1.000) is False
    # Foreign click at +3 ms caught by tight ignore_tol=1e-5
    assert se.has_neighbor_collision(1.000, [1.000, 1.003], ignore_time=1.000) is True

    raws = [(0.0, 75.0, 1000.0, 200000), (75.0, 150.0, 1075.0, 200000), (150.0, 225.0, 1200.0, 200000)]
    blks = se.split_harp_pieces(raws, 225.0)
    assert len(blks) == 2 and math.isclose(blks[0][1], 150.0)
    with tempfile.TemporaryDirectory() as td:
        fp = pathlib.Path(td) / "plain.flac"
        sf.write(str(fp), np.zeros(2000, dtype=np.float32), 200000, format="FLAC")
        try:
            se.parse_harp_blocks(fp)
            raise AssertionError("expected ValueError")
        except ValueError as exc:
            assert "missing_or_invalid_harp" in str(exc)


def test_decaying_ac_edge_bias_and_posthoc_fix() -> None:
    """Verify frozen median_filter(reflect) biases 1.80 ms on monotonic decay and posthoc mode='nearest' removes it."""
    decay = np.exp(-(se.LAG_GRID - se.LAG_LO_MS) / 2.5)
    fake_cuts = [{"ac_exc": decay - float(np.median(decay))} for _ in range(4)]
    in_r = (se.LAG_GRID >= se.SEARCH_LO_MS) & (se.LAG_GRID <= se.SEARCH_HI_MS)
    lr = se.LAG_GRID[in_r]

    rb_frozen = se._stacked_rbar(fake_cuts)[in_r]
    rb_fixed = ph.stacked_rbar_unbiased(fake_cuts)[in_r]
    assert rb_frozen[0] > 0.02, f"expected reflect boundary bias at 1.80 ms, got {rb_frozen[0]}"
    assert abs(rb_fixed[0]) < 1e-12, f"expected zero bias with mode='nearest', got {rb_fixed[0]}"

    # Add a moderate interior cepstrum peak at 3.20 ms: frozen picks 1.80 ms edge, edge-fixed recovers 3.20 ms
    q_v = np.ones_like(lr)
    q_v += 4.0 * np.exp(-0.5 * ((lr - 3.20) / 0.08) ** 2)
    ipi_frozen = se._pick_joint(rb_frozen, q_v, lr)[0]
    ipi_fixed = ph.pick_joint_interior(rb_fixed, q_v, lr)[0]
    assert ipi_frozen == se.SEARCH_LO_MS, f"expected frozen reflect bias to hit 1.80 ms, got {ipi_frozen}"
    assert abs(ipi_fixed - 3.20) <= 0.04, f"expected edge-fixed interior peak at 3.20 ms, got {ipi_fixed}"


def test_eval_targets_and_roles_match_checker() -> None:
    roles = ev._classify_exchange_roles(ev.TARGETS)
    got_targets = {}
    for st, fname, ex_id, cs, ems, _way, _eye, zh in ev.TARGETS:
        in_ex, _role = roles[(fname, cs)]
        got_targets[(st, fname, f"{cs:.4f}", ex_id, in_ex)] = (chk.D(f"{zh:.1f}"), chk.D(f"{ems:.1f}"))
    assert got_targets == chk.EXPECTED_TARGETS, "eval_t2994.TARGETS/roles diverged from check.EXPECTED_TARGETS"
    got_ex = {
        st: {ex_id for (s, _fn, _cs, ex_id, in_ex) in got_targets if s == st and in_ex == 1}
        for st in chk.EXPECTED_EXCHANGES
    }
    assert got_ex == chk.EXPECTED_EXCHANGES, f"{got_ex} != {chk.EXPECTED_EXCHANGES}"


def test_check_py_full_23_targets_and_mutations() -> None:
    real_res = HERE / "results"
    assert (real_res / "val_summary.json").is_file()
    etw_map = ev._load_echo_tells_who()
    with tempfile.TemporaryDirectory() as td:
        rd = pathlib.Path(td) / "results"
        rd.mkdir()

        def _sync_readme(d: pathlib.Path) -> None:
            lines = [f"{fp.name}: {hashlib.sha256(fp.read_bytes()).hexdigest()}" for fp in sorted(d.iterdir()) if fp.is_file()]
            (d.parent / "README.md").write_text("\n".join(lines) + "\n", encoding="utf-8")

        for fn in ("val_summary.json", "val_s07_views.tsv", "val_synth_trials.tsv"):
            (rd / fn).write_bytes((real_res / fn).read_bytes())

        calls, clicks, noise = [], [], []
        for (st, fname, cs_s, ex_id, in_ex), (z_h_d, echo_d) in sorted(chk.EXPECTED_TARGETS.items()):
            z_h, echo_ms = float(z_h_d), float(echo_d)
            ipi = 3.72 if cs_s in ("2181.0738", "772.0029") else 2.60
            parts = fname.split("_")
            stamp = f"20{parts[3]}_{parts[4].split('.')[0]}"
            etw_sp = etw_map[(stamp, round(float(cs_s), 4))][0]
            for ci in range(4):
                clicks.append({
                    "stratum": st, "file_name": fname, "exchange_id": ex_id, "call_start_s": cs_s,
                    "click_idx": ci, "t_mark_s": f"{float(cs_s)+0.1*ci:.4f}",
                    "d_collision": 0, "e_collision": 0, "d_snr_db": "22.0000", "e_snr_db": "18.0000",
                    "echo_lag_ms": f"{echo_ms:.3f}",
                })
            t3794_n = se.check_t3794_dual(ipi, ipi, ipi + 0.01, ipi + 0.01, z_h, 0.7, echo_ms, 1.0, (10.0, 14.5), False)
            t3794_s = se.check_t3794_dual(ipi, ipi, ipi + 0.01, ipi + 0.01, z_h, 0.7, echo_ms, 1.0, (10.0, 14.5), True)
            calls.append({
                "stratum": st, "file_name": fname, "exchange_id": ex_id, "call_start_s": cs_s, "in_exchange": in_ex,
                "echo_ms_t2994": f"{echo_ms:.1f}", "z_h_m": f"{z_h:.1f}", "dur_s": "0.700", "dt_drift_ms": "1.000",
                "n_clicks": 4, "n_d_col": 0, "n_e_col": 0, "n_d_valid": 4, "n_e_valid": 4,
                "d_ipi_ms": f"{ipi:.4f}", "d_q_ac": "2.50", "d_q_cep": "4.00", "d_ac_pk": "0.120",
                "d_loo_ms": "0.0200", "d_jk_ok": 1, "d_conf": "confident", "d_reason": "ok",
                "e_ipi_ms": f"{ipi + 0.01:.4f}", "e_q_ac": "2.50", "e_q_cep": "4.00", "e_ac_pk": "0.120",
                "e_loo_ms": "0.0200", "e_jk_ok": 1, "e_conf": "confident", "e_reason": "ok",
                "e_probe_ac": "", "e_probe_q": "", "seabed_shift": 0, "status": "verified_dual",
                "etw_spacing_ms": f"{etw_sp:.2f}", "d_minus_etw_ms": f"{ipi - etw_sp:.4f}",
                "d1_ms": f"{ipi:.4f}", "d2_ms": f"{ipi:.4f}", "e1_ms": f"{ipi + 0.01:.4f}", "e2_ms": f"{ipi + 0.01:.4f}",
                "t3794_nom_abstain": int(t3794_n["abstain"]),
                "t3794_nom_union_excl": int(t3794_n["union_same_half"]),
                "t3794_str_union_excl": int(t3794_s["union_same_half"]),
            })
            noise.append({
                "stratum": st, "file_name": fname, "exchange_id": ex_id, "call_start_s": cs_s,
                "n_quiet": 4, "d_conf": "low", "d_ipi_ms": "", "e_conf": "low", "e_ipi_ms": "",
                "noise_verified_dual": 0,
            })

        val._write_tsv(rd / "t2994_calls.tsv", list(calls[0].keys()), calls)
        val._write_tsv(rd / "t2994_click_lags.tsv", list(clicks[0].keys()), clicks)
        val._write_tsv(rd / "t2994_noise_calls.tsv", list(noise[0].keys()), noise)
        calls_num = [{**r, "d_ipi_ms": float(r["d_ipi_ms"])} for r in calls]
        val_st = json.loads((real_res / "val_summary.json").read_text(encoding="utf-8"))["validation_status"]
        strata = {}
        for st_name, ex_set in chk.EXPECTED_EXCHANGES.items():
            sub = [r for r in calls_num if r["stratum"] == st_name]
            prim = [r for r in sub if r["in_exchange"] == 1]
            etw_ag = sum(1 for r in sub if abs(float(r["d_minus_etw_ms"])) <= se.MATCH_TOL_MS)
            strata[st_name] = {
                "n_exchange_calls": len(prim), "n_non_exchange_calls": len(sub) - len(prim),
                "n_all_verified_dual": len(sub),
                "n_ex_verified_dual": len(prim), "n_ex_shifted_seabed": 0, "n_ex_disagreed_other": 0,
                "n_ex_direct_only_conf": 0, "n_ex_unclear": 0,
                "n_vd_etw_agree_015": etw_ag,
                "n_noise_calls": len(sub), "n_noise_usable": len(sub), "n_noise_verified_dual": 0, "noise_control_passed": True,
                "exchanges": {ex: se.exchange_verdict([r for r in sub if r["exchange_id"] == ex]) for ex in sorted(ex_set)},
            }
        summary = {"validation_status": val_st, "strata": strata}
        (rd / "t2994_summary.json").write_text(json.dumps(summary), encoding="utf-8")

        # Synthetic posthoc set matching the synthetic 23 calls (required whenever t2994_summary.json exists)
        ph_calls = [
            {
                "stratum": r["stratum"], "file_name": r["file_name"], "exchange_id": r["exchange_id"],
                "call_start_s": r["call_start_s"], "in_exchange": r["in_exchange"],
                "ef_d_ipi_ms": r["d_ipi_ms"], "ef_d_q_ac": "2.50", "ef_d_q_cep": "4.00", "ef_d_ac_pk": "0.120",
                "ef_d_jk_ok": 1, "ef_d_conf": "confident",
                "ef_e_ipi_ms": r["e_ipi_ms"], "ef_e_q_ac": "2.50", "ef_e_q_cep": "4.00", "ef_e_ac_pk": "0.120",
                "ef_e_jk_ok": 1, "ef_e_conf": "confident", "ef_verified_dual": 1,
                "d_cep_lag_ms": r["d_ipi_ms"], "d_cep_val": "20.00", "d_cep_q": "4.00",
                "e_cep_lag_ms": r["e_ipi_ms"], "e_cep_val": "4.00", "e_cep_q": "1.20",
                "e_at_dcep_val": "3.00", "e_at_dcep_q": "1.00",
                "etw_spacing_ms": r["etw_spacing_ms"], "e_at_etw_val": "3.00", "e_at_etw_q": "1.00",
            }
            for r in calls
        ]
        ph_noise = [
            {
                "stratum": r["stratum"], "file_name": r["file_name"], "exchange_id": r["exchange_id"],
                "call_start_s": r["call_start_s"], "n_quiet": 4,
                "ef_d_conf": "low", "ef_e_conf": "low", "ef_noise_verified_dual": 0,
                "noise_both_non_abstain": 1, "noise_e_cep_val": "5.00", "noise_e_at_dcep_val": "4.00",
            }
            for r in calls
        ]
        real_val = json.loads((real_res / "val_summary.json").read_text(encoding="utf-8"))
        ph_sum = {
            "edge_fixed_validation": {
                "validation_status": real_val["validation_status"],
                "gate_checks": real_val["gate_checks"],
                "s07_sw061b": real_val["s07_sw061b"],
                "synthetic_phr_b": real_val["synthetic_phr_b"],
            },
            "t2994_posthoc": {
                "n_calls": len(ph_calls),
                "n_exchange_calls": sum(int(r["in_exchange"]) for r in ph_calls),
                "n_ef_d_conf": len(ph_calls), "n_ef_e_conf": len(ph_calls), "n_ef_verified_dual": len(ph_calls),
                "n_ef_noise_verified_dual": 0,
                "n_calls_med_valid_e_snr_ge12": len(ph_calls),
                "n_calls_med_valid_e_snr_ge15_8": len(ph_calls),
                "n_calls_med_valid_e_snr_ge18": len(ph_calls),
                "quiet_echo_null": {"n_eval": len(ph_noise), "global_max_median": 5.0, "global_max_max": 5.0, "at_dcep_median": 4.0, "at_dcep_max": 4.0},
                "n_below_quiet_null_at_dcep_all": len(ph_calls),
                "n_below_quiet_null_at_dcep_ex": sum(int(r["in_exchange"]) for r in ph_calls),
                "n_below_quiet_null_global_all": len(ph_calls),
                "above_quiet_null_at_dcep_calls": [], "above_quiet_null_global_calls": [],
                "n_pure_cep_at_dcep_q_ge2": 0, "n_pure_cep_at_dcep_q_ge1_5": 0, "n_pure_cep_at_etw_q_ge2": 0,
                "effective_noise_coverage": {
                    "exploratory_reanalysis": {"n_calls": 12, "n_quiet_ge3": 12, "n_both_non_abstain": 12, "both_half_met": True},
                    "unopened_in_task": {"n_calls": 11, "n_quiet_ge3": 11, "n_both_non_abstain": 11, "both_half_met": True},
                },
            },
        }
        val._write_tsv(rd / "posthoc_t2994_audit.tsv", list(ph_calls[0].keys()), ph_calls)
        val._write_tsv(rd / "posthoc_noise_audit.tsv", list(ph_noise[0].keys()), ph_noise)
        (rd / "posthoc_summary.json").write_text(json.dumps(ph_sum), encoding="utf-8")
        _sync_readme(rd)

        res_ok = subprocess.run([sys.executable, "-I", str(HERE / "check.py"), str(rd)], capture_output=True, text=True)
        assert res_ok.returncode == 0, res_ok.stderr

        # Mutation 1: tamper dt_drift_ms -> must FAIL
        bad_c = [dict(r) for r in calls]
        bad_c[0]["dt_drift_ms"] = "0.500"
        val._write_tsv(rd / "t2994_calls.tsv", list(calls[0].keys()), bad_c)
        _sync_readme(rd)
        assert subprocess.run([sys.executable, "-I", str(HERE / "check.py"), str(rd)], capture_output=True).returncode != 0
        val._write_tsv(rd / "t2994_calls.tsv", list(calls[0].keys()), calls)

        # Mutation 2: tamper span_ms -> must FAIL
        bad_s = json.loads(json.dumps(summary))
        bad_s["strata"]["unopened_in_task"]["exchanges"]["enc35_20200623_0246"]["span_ms"] = 1.0
        (rd / "t2994_summary.json").write_text(json.dumps(bad_s), encoding="utf-8")
        _sync_readme(rd)
        assert subprocess.run([sys.executable, "-I", str(HERE / "check.py"), str(rd)], capture_output=True).returncode != 0

        # Mutation 3: forged noise_verified_dual=0 when d_conf==e_conf==confident & matching -> must FAIL
        (rd / "t2994_summary.json").write_text(json.dumps(summary), encoding="utf-8")
        bad_n = [dict(r) for r in noise]
        bad_n[0].update({"d_conf": "confident", "d_ipi_ms": "3.0000", "e_conf": "confident", "e_ipi_ms": "3.0200", "noise_verified_dual": 0})
        val._write_tsv(rd / "t2994_noise_calls.tsv", list(noise[0].keys()), bad_n)
        _sync_readme(rd)
        assert subprocess.run([sys.executable, "-I", str(HERE / "check.py"), str(rd)], capture_output=True).returncode != 0

        # Mutation 4: forged etw_spacing_ms -> must FAIL
        val._write_tsv(rd / "t2994_noise_calls.tsv", list(noise[0].keys()), noise)
        bad_e = [dict(r) for r in calls]
        bad_e[0]["etw_spacing_ms"] = "9.99"
        bad_e[0]["d_minus_etw_ms"] = f"{float(bad_e[0]['d_ipi_ms']) - 9.99:.4f}"
        val._write_tsv(rd / "t2994_calls.tsv", list(calls[0].keys()), bad_e)
        _sync_readme(rd)
        assert subprocess.run([sys.executable, "-I", str(HERE / "check.py"), str(rd)], capture_output=True).returncode != 0

        # Mutation 5: forged d_conf='confident' when d_q_ac/d_q_cep fail thresholds -> must FAIL
        bad_q = [dict(r) for r in calls]
        bad_q[0]["d_q_ac"] = "0.50"
        bad_q[0]["d_q_cep"] = "1.00"
        val._write_tsv(rd / "t2994_calls.tsv", list(calls[0].keys()), bad_q)
        _sync_readme(rd)
        assert subprocess.run([sys.executable, "-I", str(HERE / "check.py"), str(rd)], capture_output=True).returncode != 0
        val._write_tsv(rd / "t2994_calls.tsv", list(calls[0].keys()), calls)

        # Mutation 6: deleting posthoc_summary.json while t2994_summary.json exists -> must FAIL
        (rd / "posthoc_summary.json").unlink()
        _sync_readme(rd)
        assert subprocess.run([sys.executable, "-I", str(HERE / "check.py"), str(rd)], capture_output=True).returncode != 0
        (rd / "posthoc_summary.json").write_text(json.dumps(ph_sum), encoding="utf-8")

        # Mutation 7: injecting forbidden invertible S19A column abs_err_ms -> must FAIL
        raw_s07 = (real_res / "val_s07_views.tsv").read_text(encoding="utf-8").splitlines()
        tampered_s07 = "\n".join([raw_s07[0] + "\tabs_err_ms"] + [ln + "\t0.0100" for ln in raw_s07[1:]]) + "\n"
        (rd / "val_s07_views.tsv").write_text(tampered_s07, encoding="utf-8")
        _sync_readme(rd)
        assert subprocess.run([sys.executable, "-I", str(HERE / "check.py"), str(rd)], capture_output=True).returncode != 0
        (rd / "val_s07_views.tsv").write_bytes((real_res / "val_s07_views.tsv").read_bytes())

        # Mutation 8 & 9: committed posthoc_summary.json null-count & edge_fixed_validation status tamper -> must FAIL
        if (real_res / "posthoc_summary.json").is_file():
            for fn in ("posthoc_t2994_audit.tsv", "posthoc_noise_audit.tsv", "posthoc_summary.json", "t2994_click_lags.tsv", "t2994_calls.tsv", "t2994_noise_calls.tsv", "t2994_summary.json"):
                (rd / fn).write_bytes((real_res / fn).read_bytes())
            _sync_readme(rd)
            assert subprocess.run([sys.executable, "-I", str(HERE / "check.py"), str(rd)], capture_output=True).returncode == 0
            bad_ph = json.loads((rd / "posthoc_summary.json").read_text(encoding="utf-8"))
            bad_ph["t2994_posthoc"]["n_below_quiet_null_at_dcep_all"] -= 1
            (rd / "posthoc_summary.json").write_text(json.dumps(bad_ph), encoding="utf-8")
            _sync_readme(rd)
            assert subprocess.run([sys.executable, "-I", str(HERE / "check.py"), str(rd)], capture_output=True).returncode != 0

            bad_ef = json.loads((real_res / "posthoc_summary.json").read_text(encoding="utf-8"))
            bad_ef["edge_fixed_validation"]["validation_status"] = "VALIDATED"
            (rd / "posthoc_summary.json").write_text(json.dumps(bad_ef), encoding="utf-8")
            _sync_readme(rd)
            assert subprocess.run([sys.executable, "-I", str(HERE / "check.py"), str(rd)], capture_output=True).returncode != 0
            (rd / "posthoc_summary.json").write_bytes((real_res / "posthoc_summary.json").read_bytes())

        # Mutation 10: README SHA-256 mismatch and missing README -> must FAIL
        _sync_readme(rd)
        assert subprocess.run([sys.executable, "-I", str(HERE / "check.py"), str(rd)], capture_output=True).returncode == 0
        (rd.parent / "README.md").write_text("tampered\n", encoding="utf-8")
        assert subprocess.run([sys.executable, "-I", str(HERE / "check.py"), str(rd)], capture_output=True).returncode != 0
        (rd.parent / "README.md").unlink()
        assert subprocess.run([sys.executable, "-I", str(HERE / "check.py"), str(rd)], capture_output=True).returncode != 0

        # Mutation 11: deleting all t2994_* & posthoc_* -> default check.py must FAIL; --pre-scoring must PASS
        for fn in ("t2994_summary.json", "t2994_calls.tsv", "t2994_click_lags.tsv", "t2994_noise_calls.tsv",
                   "posthoc_summary.json", "posthoc_t2994_audit.tsv", "posthoc_noise_audit.tsv"):
            if (rd / fn).exists():
                (rd / fn).unlink()
        assert subprocess.run([sys.executable, "-I", str(HERE / "check.py"), str(rd)], capture_output=True).returncode != 0
        assert subprocess.run([sys.executable, "-I", str(HERE / "check.py"), "--pre-scoring", str(rd)], capture_output=True).returncode == 0


def main() -> int:
    tests = [
        test_coda_stack_accuracy_and_weak_p1,
        test_large_lag_seabed_caught_up_to_20ms,
        test_jackknife_rejects_spliced_coda_and_t3794_gates_verdict,
        test_widened_collision_guard_and_harp_fail_closed,
        test_decaying_ac_edge_bias_and_posthoc_fix,
        test_eval_targets_and_roles_match_checker,
        test_check_py_full_23_targets_and_mutations,
    ]
    for fn in tests:
        fn()
        print(f"PASS {fn.__name__}")
    print(f"ALL {len(tests)} OFFLINE TESTS PASSED")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
