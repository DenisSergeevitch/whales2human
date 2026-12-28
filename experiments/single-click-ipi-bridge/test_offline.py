#!/usr/bin/env python3
"""Offline unit tests for T261227-c510 single-click waveform/envelope IPI bridge (zero network)."""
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
import estimator as est
import validate as val


def test_single_click_accuracy_and_ipi_half_guard() -> None:
    rng = np.random.default_rng(1)
    for true_ipi in (2.60, 3.74, 6.50):
        x, marks, _echo, _dur = val._synth_coda(rng, 990.0, 14.5, 160.0, true_ipi, 22.0, "single_clean", n_clicks=6)
        ests = []
        for tm in marks:
            r = est.extract_click(x, val.SYNTH_SR, tm)
            if r is not None and r["conf"] == "confident":
                assert abs(r["ipi_ms"] - true_ipi) <= 0.08, f"{r['ipi_ms']} vs {true_ipi}"
                ests.append(r["ipi_ms"])
        assert len(ests) >= 4, f"too few confident clicks on {true_ipi}: {len(ests)}/6"
        assert max(ests) - min(ests) < 0.15


def test_seabed_bounce_rejected_and_probe_clean() -> None:
    rng = np.random.default_rng(2)
    for h_bot in (10.0, 14.5):
        x, marks, echo_marks, dur_s = val._synth_coda(rng, 990.0, h_bot, 226.0, None, 20.0, "single_pulse_seabed", n_clicks=6)
        c = val._run_synth_call(x, marks, echo_marks, 226.0, 990.0, dur_s)
        assert c["status"] != "verified_dual", f"seabed bounce spoofed verified_dual at h={h_bot}: {c}"

    d_ipi = 2.98
    ac_fake = np.zeros(2400, dtype=np.float64)
    ac_fake[int(round(2.0 * d_ipi * 1e-3 * 200000))] = 0.65
    assert est.check_seabed_shift(d_ipi, None, False, ac_fake, 18.0, 200000, 155.0, 1163.0, 10.0, 14.5)[0] is False

    ac_dc = np.full(2400, 0.25, dtype=np.float64)
    ac_dc[int(round(5.6 * 1e-3 * 200000))] = 0.29
    assert est.check_seabed_shift(d_ipi, None, False, ac_dc, 12.0, 200000, 155.0, 1163.0, 10.0, 14.5)[0] is False


def test_exchange_verdict_guards_t3794_and_bimodal() -> None:
    def _c(med: float, st: str = "verified_dual", bim: int = 0, t3794: int = 1) -> dict:
        return {"in_exchange": 1, "status": st, "bimodal_call": bim, "t3794_nom_union_excl": t3794, "d_med_ms": med}

    assert est.exchange_verdict([_c(2.60), _c(3.70)])["verdict"] == "multi_caller"
    assert est.exchange_verdict([_c(2.60), _c(2.68)])["verdict"] == "single_consistent"
    # T-3794 abstention/non-exclusion blocks multi_caller
    assert est.exchange_verdict([_c(2.60, t3794=0), _c(3.70, t3794=1)])["verdict"] == "unresolved"
    # Bimodal spliced call blocks multi_caller
    assert est.exchange_verdict([_c(2.60, bim=1), _c(3.70, bim=0)])["verdict"] == "unresolved"
    # Non-dual direct_only_conf is never eligible
    assert est.exchange_verdict([_c(2.60), _c(4.00, st="direct_only_conf")])["verdict"] == "unresolved"

    spliced = [
        {"d_conf": "confident", "d_ipi_ms": 2.60, "e_conf": "confident", "e_ipi_ms": 2.61, "echo_lag_ms": 155.0, "seabed_shift": 0, "click_dual": 1},
        {"d_conf": "confident", "d_ipi_ms": 4.20, "e_conf": "confident", "e_ipi_ms": 4.18, "echo_lag_ms": 155.0, "seabed_shift": 0, "click_dual": 1},
    ]
    assert est.summarize_call(spliced, 155.0, 1163.0, 0.5)["bimodal_call"] == 1


def test_neighbor_collision_direct_and_echo_exact() -> None:
    cat = [1.000, 1.003, 1.200]
    # Tight ignore_tol=1e-5 catches foreign click at +3 ms (old 4 ms tolerance hid it!)
    assert est.has_neighbor_collision(1.000, cat, ignore_time=1.000) is True
    assert est.has_neighbor_collision(1.200, cat, ignore_time=1.200) is False
    # Self-echo landing +3.6 ms after direct click 2 contaminates direct click 2
    x = np.zeros(200000, dtype=np.float64)
    crows = est.process_call_clicks(x, 200000, 0.0, [0.100, 0.240, 0.323], 226.6, 990.0, [0.100, 0.240, 0.323])
    # Echo of click 0 lands at 0.3266 s (+3.6 ms after click 2 at 0.323 s)
    assert crows[2]["d_collision"] == 1


def test_harp_rest_split_and_fail_closed() -> None:
    raws = [(0.0, 75.0, 1000.0, 200000), (75.0, 150.0, 1075.0, 200000), (150.0, 225.0, 1200.0, 200000)]
    blks = est.split_harp_pieces(raws, 225.0)
    assert len(blks) == 2 and math.isclose(blks[0][1], 150.0) and math.isclose(blks[1][0], 150.0)
    with tempfile.TemporaryDirectory() as td:
        fp = pathlib.Path(td) / "plain.flac"
        sf.write(str(fp), np.zeros(2000, dtype=np.float32), 200000, format="FLAC")
        try:
            est.parse_harp_blocks(fp)
            raise AssertionError("expected ValueError for headerless FLAC")
        except ValueError as exc:
            assert "missing_or_invalid_harp" in str(exc)


def test_check_py_full_targets_and_mutations() -> None:
    real_res = HERE / "results"
    assert (real_res / "val_summary.json").is_file()
    with tempfile.TemporaryDirectory() as td:
        rd = pathlib.Path(td) / "results"
        rd.mkdir()

        def _sync_readme(d: pathlib.Path) -> None:
            lines = [f"{fp.name}: {hashlib.sha256(fp.read_bytes()).hexdigest()}" for fp in sorted(d.iterdir()) if fp.is_file()]
            (d.parent / "README.md").write_text("\n".join(lines) + "\n", encoding="utf-8")

        for fn in ("val_summary.json", "val_s07_clicks.tsv", "val_s07_views.tsv", "val_synth_trials.tsv"):
            (rd / fn).write_bytes((real_res / fn).read_bytes())

        crows, calls = [], []
        for (fname, cs_s, ex_id, in_ex), (z_h_d, echo_d) in sorted(chk.EXPECTED_TARGETS.items()):
            z_h, echo_ms = float(z_h_d), float(echo_d)
            ipi = 3.72 if cs_s == "2181.0738" else 2.60
            sub = []
            for i in range(4):
                row = {
                    "file_name": fname, "call_start_s": cs_s, "in_exchange": in_ex, "click_idx": i,
                    "d_conf": "confident", "d_ipi_ms": ipi, "e_conf": "confident", "e_ipi_ms": ipi + 0.01,
                    "echo_lag_ms": echo_ms, "seabed_shift": 0, "click_dual": 1,
                }
                sub.append(row)
                crows.append(row)
            sm = est.summarize_call(sub, echo_ms, z_h, 0.7)
            calls.append({
                "file_name": fname, "exchange_id": ex_id, "call_start_s": cs_s, "in_exchange": in_ex,
                "echo_ms_t2994": f"{echo_ms:.1f}", "z_h_m": f"{z_h:.1f}", "dur_s": "0.700",
                "dt_drift_ms": f"{sm['dt_drift_ms']:.3f}", "n_clicks": sm["n_clicks"],
                "d_med_ms": f"{sm['d_med_ms']:.4f}", "e_med_ms": f"{sm['e_med_ms']:.4f}",
                "bimodal_call": sm["bimodal_call"], "seabed_shift": sm["seabed_shift"], "status": sm["status"],
                "t3794_nom_abstain": sm["t3794_nom_abstain"], "t3794_nom_union_excl": sm["t3794_nom_union_excl"],
                "t3794_str_union_excl": sm["t3794_str_union_excl"],
            })

        val._write_tsv(rd / "t2994_clicks.tsv", list(crows[0].keys()), crows)
        val._write_tsv(rd / "t2994_calls.tsv", list(calls[0].keys()), calls)
        val._write_tsv(rd / "t2994_noise_clicks.tsv", ["conf"], [{"conf": "abstain"}])
        calls_num = [{**r, "d_med_ms": float(r["d_med_ms"])} for r in calls]
        prim = [r for r in calls if r["in_exchange"] == 1]
        val_st = json.loads((real_res / "val_summary.json").read_text(encoding="utf-8"))["validation_status"]
        summary = {
            "validation_status": val_st,
            "n_exchange_calls": len(prim), "n_diag_calls": len(calls) - len(prim),
            "n_verified_dual": sum(1 for r in prim if r["status"] == "verified_dual"),
            "n_shifted_seabed": 0, "n_disagreed_other": 0, "n_direct_only_conf": 0, "n_unclear": 0,
            "n_bimodal_calls": 0, "n_noise_tested": 1, "n_noise_confident": 0,
            "exchanges": {ex: est.exchange_verdict([r for r in calls_num if r["exchange_id"] == ex]) for ex in sorted(chk.EXPECTED_EXCHANGES)},
        }
        (rd / "t2994_summary.json").write_text(json.dumps(summary), encoding="utf-8")
        _sync_readme(rd)
        assert subprocess.run([sys.executable, "-I", str(HERE / "check.py"), str(rd)], capture_output=True).returncode == 0

        # Mutation 1: tamper d_med_ms in calls.tsv while keeping status identical -> must FAIL
        bad_calls = [dict(r) for r in calls]
        bad_calls[0]["d_med_ms"] = "3.7000"
        val._write_tsv(rd / "t2994_calls.tsv", list(calls[0].keys()), bad_calls)
        _sync_readme(rd)
        assert subprocess.run([sys.executable, "-I", str(HERE / "check.py"), str(rd)], capture_output=True).returncode != 0
        val._write_tsv(rd / "t2994_calls.tsv", list(calls[0].keys()), calls)

        # Mutation 2: omit one exchange from summary -> must FAIL
        bad_sum = json.loads(json.dumps(summary))
        del bad_sum["exchanges"]["enc32_20200603_0558"]
        (rd / "t2994_summary.json").write_text(json.dumps(bad_sum), encoding="utf-8")
        _sync_readme(rd)
        assert subprocess.run([sys.executable, "-I", str(HERE / "check.py"), str(rd)], capture_output=True).returncode != 0
        (rd / "t2994_summary.json").write_text(json.dumps(summary), encoding="utf-8")

        # Mutation 3: tamper validation gate_checks -> must FAIL
        vr = json.loads((rd / "val_summary.json").read_text(encoding="utf-8"))
        vr["gate_checks"]["synth_two_whales_sep_ge_70pct"] = not vr["gate_checks"]["synth_two_whales_sep_ge_70pct"]
        (rd / "val_summary.json").write_text(json.dumps(vr), encoding="utf-8")
        _sync_readme(rd)
        assert subprocess.run([sys.executable, "-I", str(HERE / "check.py"), str(rd)], capture_output=True).returncode != 0
        (rd / "val_summary.json").write_bytes((real_res / "val_summary.json").read_bytes())

        # Mutation 4: inject forbidden invertible S19A column abs_err_ms -> must FAIL
        for fn in ("val_s07_clicks.tsv", "val_s07_views.tsv"):
            raw = (real_res / fn).read_text(encoding="utf-8").splitlines()
            tampered = "\n".join([raw[0] + "\tabs_err_ms"] + [ln + "\t0.0100" for ln in raw[1:]]) + "\n"
            (rd / fn).write_text(tampered, encoding="utf-8")
            _sync_readme(rd)
            assert subprocess.run([sys.executable, "-I", str(HERE / "check.py"), str(rd)], capture_output=True).returncode != 0
            (rd / fn).write_bytes((real_res / fn).read_bytes())

        # Mutation 5: README SHA-256 mismatch and missing README -> must FAIL
        _sync_readme(rd)
        assert subprocess.run([sys.executable, "-I", str(HERE / "check.py"), str(rd)], capture_output=True).returncode == 0
        (rd.parent / "README.md").write_text("tampered\n", encoding="utf-8")
        assert subprocess.run([sys.executable, "-I", str(HERE / "check.py"), str(rd)], capture_output=True).returncode != 0
        (rd.parent / "README.md").unlink()
        assert subprocess.run([sys.executable, "-I", str(HERE / "check.py"), str(rd)], capture_output=True).returncode != 0

        # Mutation 6: deleting all t2994_* files -> default check.py must FAIL; --pre-scoring must PASS
        _sync_readme(rd)
        for fn in ("t2994_summary.json", "t2994_calls.tsv", "t2994_clicks.tsv", "t2994_noise_clicks.tsv"):
            (rd / fn).unlink()
        assert subprocess.run([sys.executable, "-I", str(HERE / "check.py"), str(rd)], capture_output=True).returncode != 0
        assert subprocess.run([sys.executable, "-I", str(HERE / "check.py"), "--pre-scoring", str(rd)], capture_output=True).returncode == 0


def main() -> int:
    tests = [
        test_single_click_accuracy_and_ipi_half_guard,
        test_seabed_bounce_rejected_and_probe_clean,
        test_exchange_verdict_guards_t3794_and_bimodal,
        test_neighbor_collision_direct_and_echo_exact,
        test_harp_rest_split_and_fail_closed,
        test_check_py_full_targets_and_mutations,
    ]
    for fn in tests:
        fn()
        print(f"PASS {fn.__name__}")
    print(f"ALL {len(tests)} OFFLINE TESTS PASSED")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
