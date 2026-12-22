#!/usr/bin/env python3
"""Geometry-free arrival-gap separation floor and direct-path rejection gate.

Given within-receiver arrival gaps g_i = arrival(N) - arrival(E) measured on each
receiver's own clock, subtracting any two gaps cancels both unknown emission interval
and constant clock offsets:

    D >= c_min * max(0, max(g) - min(g) - 2 * eps) / 2

Also evaluates:
1. Single-moving-source speed floor: v >= c_min * (M - m - 2 * eps) / (M + m)
2. Per-receiver cycle-slip enumeration (16 observed current/preceding and 81 nominal +/-1-cycle choices)
3. Mandatory #43 S06 file 005 direct-path rejection fixture (59.6667 ms > 80 m / 1400 m/s + 1 ms = 58.143 ms)
"""

from __future__ import annotations

import argparse
from itertools import product


def separation_floor_m(gaps_ms: tuple[float, ...], *, c_min: float = 1400.0, eps_ms: float = 10.0) -> float:
    """Minimum source separation D (meters) required by direct-path arrival gaps."""
    spread_s = max(0.0, (max(gaps_ms) - min(gaps_ms) - 2.0 * eps_ms) / 1000.0)
    return 0.5 * c_min * spread_s


def single_source_speed_floor_mps(gaps_ms: tuple[float, ...], *, c_min: float = 1400.0, eps_ms: float = 10.0) -> float:
    """Minimum average speed (m/s) required if one moving emitter produced all absolute gaps."""
    abs_g = [abs(g) for g in gaps_ms]
    hi, lo = max(abs_g), min(abs_g)
    if hi + lo <= 0:
        return 0.0
    return c_min * max(0.0, hi - lo - 2.0 * eps_ms) / (hi + lo)


def direct_path_allowed(span_ms: float, max_baseline_m: float, *, c_min: float = 1400.0, slack_ms: float = 1.0) -> bool:
    """Cross-sensor direct-path feasibility check (requires calibrated relative clocks)."""
    max_span_ms = (max_baseline_m / c_min) * 1000.0 + slack_ms
    return span_ms <= max_span_ms


def run_fixtures(*, verbose: bool = True) -> dict:
    current = (-214.78, 98.15, 96.84, 521.89)
    previous = (-891.5, -579.5, -580.4, -155.7)
    f01_jan2 = (280.24, 19.83, -348.94)

    d_current = separation_floor_m(current)
    d_previous = separation_floor_m(previous)
    d_f01 = separation_floor_m(f01_jan2)
    v_prev = single_source_speed_floor_mps(previous)

    # Mandatory #43 S06 file 005 negative control (39.195667 s): 59.6667 ms across <= 80 m
    pr43_pass = direct_path_allowed(59.6667, 80.0, c_min=1400.0, slack_ms=1.0)
    assert not pr43_pass, "#43 negative control must be rejected"

    observed = list(product(*zip(current, previous)))
    nominal = list(product(*[(x - 677.0, x, x + 677.0) for x in current]))

    obs_min_tuple = min(observed, key=lambda g: max(g) - min(g))
    obs_min_d = separation_floor_m(obs_min_tuple)
    nom_min_d = min(separation_floor_m(g) for g in nominal)

    obs_all_neg = any(max(g) < -10.0 for g in observed)
    obs_all_pos = any(min(g) > 10.0 for g in observed)
    nom_all_neg = any(max(g) < -10.0 for g in nominal)
    nom_all_pos = any(min(g) > 10.0 for g in nominal)

    assert round(d_current, 3) == 501.669
    assert round(d_previous, 3) == 501.060
    assert round(d_f01, 3) == 426.426
    assert round(obs_min_d, 3) == 205.051
    assert round(nom_min_d, 3) == 205.051
    assert obs_min_tuple == (*current[:3], previous[3])
    assert round(v_prev, 2) == 956.95
    assert nom_all_neg and nom_all_pos

    if verbose:
        print(f"#68 Dec 29 pooled A-D floor: {d_current:.3f} m")
        print(f"#68 Dec 29 all-preceding-N floor: {d_previous:.3f} m (single-emitter speed >= {v_prev:.2f} m/s)")
        print(f"F01 Jan 2 A/B/D floor: {d_f01:.3f} m")
        print(f"#68 observed 16-choice min floor: {obs_min_d:.3f} m (tuple={obs_min_tuple}, all_neg={obs_all_neg}, all_pos={obs_all_pos})")
        print(f"#68 nominal 81-choice min floor: {nom_min_d:.3f} m (all_neg={nom_all_neg}, all_pos={nom_all_pos})")
        print(f"#43 S06 file 005 direct-path gate (59.6667 ms across 80 m): rejected={not pr43_pass}")

    return {
        "d_current": d_current,
        "d_previous": d_previous,
        "d_f01": d_f01,
        "obs_min_d": obs_min_d,
        "nom_min_d": nom_min_d,
        "v_prev": v_prev,
        "pr43_rejected": not pr43_pass,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--self-test", action="store_true", help="Verify all frozen S09 and #43 fixtures")
    args = parser.parse_args()
    run_fixtures(verbose=True)
    if args.self_test:
        print("arrival_gap_floor self-test PASSED")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
