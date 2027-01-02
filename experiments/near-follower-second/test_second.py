# Tests for the second near-follower program. Made-up minutes only.
# No gzip tables, no closed program.

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import second


def _minute(recording, whale, minute, bearing, range_m, side=True, site="wil"):
    return {
        "season": "2017-2018",
        "recording": recording,
        "site": site,
        "whale": whale,
        "minute": minute,
        "bearing": float(bearing),
        "range_m": None if range_m is None else float(range_m),
        "has_side": side,
        "day": second.day_of(site, recording),
    }


REC = "AMAR1.20180101T000000Z"


def _pair(minutes_t, minutes_c, bearing_c=90.0, range_c=100.0, side_c=True):
    rows = []
    for minute, bearing, range_m, side in minutes_t:
        rows.append(_minute(REC, 1, minute, bearing, range_m, side))
    for minute in minutes_c:
        rows.append(_minute(REC, 2, minute, bearing_c, range_c, side_c))
    return rows


def test_day_of():
    assert second.day_of("wil", "AMAR384.20181107T114618Z") == "wil20181107"


def test_circular_median_branch_cut():
    # Arithmetic mean of 179 and -179 is 0. The unrolled median is 180.
    med = second.circular_median([179.0, -179.0])
    assert abs(med - 180.0) < 1e-9
    # Cluster crossing 0: 350, 10, 20 unrolls to 10, not the raw middle 20.
    med = second.circular_median([350.0, 10.0, 20.0])
    assert abs(med - 10.0) < 1e-9
    # Coincident bearings. The wrap gap is 360, so the cut is not used.
    assert abs(second.circular_median([10.0, 10.0, 10.0]) - 10.0) < 1e-9


def test_range_median_differs_on_a_flat_180():
    # Stored range is exactly 180, so C-range keeps the ordinary median.
    # C-always ties the interior gap with the wrap and cuts the interior.
    always = second.median_bearing([0.0, 180.0], "always")
    ranged = second.median_bearing([0.0, 180.0], "range")
    assert abs(always - 270.0) < 1e-9
    assert abs(ranged - 90.0) < 1e-9
    # A branch cut wider than 180 uses the unrolled median in both readings.
    both = second.median_bearing([179.0, -179.0], "range")
    assert abs(both - 180.0) < 1e-9
    assert abs(second.median_bearing([179.0, -179.0], "always") - 180.0) < 1e-9


def test_separation_boundary():
    assert second.separation(0.0, 15.0) == 15.0
    assert second.separation(0.0, 345.0) == 15.0
    assert second.separation(10.0, 20.0) == 10.0
    assert not (second.separation(0.0, 15.0) < 15.0)
    assert second.separation(0.0, 14.9) < 15.0


def test_circular_mean_not_arithmetic():
    mean = second.circular_mean([179.0, -179.0])
    assert abs(mean - 180.0) < 1e-6
    mean = second.circular_mean([10.0, 350.0])
    assert min(mean, 360.0 - mean) < 1e-6


def test_gap_minutes_change_which_m():
    # Side minutes 0 and 3 only. M-grid can sit in the hole. M-side cannot.
    minutes = _pair(
        [(0, 0.0, 100.0, True), (3, 0.0, 100.0, True)],
        [0, 3],
    )
    grid = second.build_forecasts(minutes, "grid", "side", "always")
    side = second.build_forecasts(minutes, "side", "side", "always")
    row = second.build_forecasts(minutes, "row", "side", "always")
    assert sorted(r["m"] for r in grid if r["whale_t"] == 1) == [1, 2]
    assert [r for r in side if r["whale_t"] == 1] == []
    assert [r for r in row if r["whale_t"] == 1] == []


def test_m_row_includes_a_minute_without_a_side():
    minutes = _pair(
        [
            (0, 0.0, 100.0, True),
            (1, 5.0, 100.0, False),
            (2, 0.0, 100.0, True),
            (3, 0.0, 100.0, True),
        ],
        [0, 1, 2, 3],
    )
    side = sorted(
        r["m"] for r in second.build_forecasts(minutes, "side", "side", "always") if r["whale_t"] == 1
    )
    row = sorted(
        r["m"] for r in second.build_forecasts(minutes, "row", "side", "always") if r["whale_t"] == 1
    )
    assert side == [2]
    assert row == [1, 2]


def test_empty_range_stays_in_the_full_set():
    minutes = _pair(
        [(0, 0.0, 100.0, True), (1, 0.0, 100.0, True), (2, 0.0, 100.0, True)],
        [0, 1],
        range_c=None,
    )
    rows = [r for r in second.build_forecasts(minutes, "side", "side", "always") if r["whale_t"] == 1]
    assert len(rows) == 1
    assert rows[0]["m"] == 1
    assert rows[0]["mean_range"] is None
    assert second.cut_rows(rows, 1200) == []


def test_cut_is_strict_and_weight_renormalizes():
    # Two companions at one minute. The far one leaves the cut.
    # The survivor's share was 1/2, so its recording weight becomes 1.
    # The companions have no future minute, so only whale 1 is a target.
    minutes = []
    for minute in (0, 1, 2):
        minutes.append(_minute(REC, 1, minute, 0.0, 100.0))
    for minute in (0, 1):
        minutes.append(_minute(REC, 2, minute, 90.0, 100.0))
        minutes.append(_minute(REC, 3, minute, 180.0, 5000.0))
    rows = second.build_forecasts(minutes, "side", "side", "always")
    at_1 = [r for r in rows if r["whale_t"] == 1 and r["m"] == 1]
    assert len(at_1) == 2
    assert all(abs(r["share"] - 0.5) < 1e-12 for r in at_1)
    near = second.cut_rows(rows, 1200)
    kept = [r for r in near if r["whale_t"] == 1 and r["m"] == 1]
    assert len(kept) == 1
    assert kept[0]["whale_c"] == 2
    assert abs(kept[0]["mean_range"] - 100.0) < 1e-9
    edge = [dict(r) for r in kept]
    edge[0]["mean_range"] = 1200.0
    assert second.cut_rows(edge, 1200) == []
    units = second._subset_units(minutes, kept)
    arr = second._row_arrays(kept, units)
    assert abs(arr["weight"][0] - 1.0) < 1e-12


def test_skill_and_adjustment():
    # Hand values: products 1, 2, 3, 0.4, 0.5, 0.6 and a zero share.
    base = (1.0, 2.0, 3.0, 0.4, 0.5, 0.6)
    assert second.adjust(*base, 0.0, 9.0, 8.0) == base
    oo, xx, yy, oy, xy, xo = base
    share, vx, vo = 0.2, 0.1, 0.3
    xy2 = xy + share * (xx - vx - xo)
    oy2 = oy + share * (xo - oo + vo)
    yy2 = yy + share * share * (xx - vx + oo - vo - 2.0 * xo) + 2.0 * share * (xy - oy)
    got = second.adjust(*base, share, vx, vo)
    assert got == (oo, xx, yy2, oy2, xy2, xo)
    own = yy2 - 2.0 * second.OWN * oy2 + second.OWN ** 2 * oo
    both = (
        yy2
        - 2.0 * second.BOTH_O * oy2
        - 2.0 * second.BOTH_X * xy2
        + second.BOTH_O ** 2 * oo
        + second.BOTH_X ** 2 * xx
        + 2.0 * second.BOTH_O * second.BOTH_X * xo
    )
    assert abs(second.skill_parts(*got) - (own - both) / yy2 * 100.0) < 1e-9


def test_window_variance():
    # (wrong/2)^2 * sum of (R/1000)^2 / n^2, then cos^2.
    got = second.window_var(2.0, 4.0, 2, 0.25)
    assert abs(got - 0.25) < 1e-12


def test_verdict_order():
    assert second._verdict(1.0, 0.0, 0.5) == "still"
    assert second._verdict(0.5, 0.5, 0.5) == "hidden"
    assert second._verdict(0.4, 0.6, 0.5) == "cannot"
    # Both arms true: still excluded wins.
    assert second._verdict(1.0, 0.0, 0.5) == "still"
    assert second._verdict(0.6, 0.4, 0.5) == "still"


def test_band():
    diff, _se, limit, word = second._band(0, 0)
    assert diff == 0 and limit == 4 and word == "AGREES"
    diff, _se, limit, word = second._band(0, 20)
    assert word == "DIFFERS"
    assert diff > limit


def test_size_second_moment():
    rng = np.random.default_rng(0)
    z_day = 0.25 * rng.standard_normal(200_000)
    z_track = 0.35 * rng.standard_normal(200_000)
    size2 = np.exp(2.0 * (z_day + z_track - second.SIZE_SHIFT))
    assert abs(size2.mean() - 1.0) < 0.01


def test_draw_does_not_follow_the_minutes():
    minutes = _pair(
        [(0, 0.0, 100.0, True), (1, 0.0, 200.0, True), (2, 0.0, 300.0, True)],
        [0, 1, 2],
    )
    rows = second.build_forecasts(minutes, "side", "side", "always")
    units = second._subset_units(minutes, rows)
    before = [row["range_m"] for row in units["minute_rows"]]
    rng = np.random.default_rng(1)
    true_a, measured_a = second._draw_copy(rng, units, 0.68)
    rng = np.random.default_rng(1)
    true_b, measured_b = second._draw_copy(rng, units, 0.68)
    assert np.allclose(true_a, true_b)
    assert np.allclose(measured_a, measured_b)
    assert [row["range_m"] for row in units["minute_rows"]] == before
    # The shift is applied to the window, not written back onto minutes.
    arr = second._row_arrays(rows, units)
    measured = measured_a.reshape(1, -1)
    y = second._win(measured, arr["y0"], arr["y1"], arr["n_y"])
    o = second._win(true_a.reshape(1, -1), arr["o0"], arr["o1"], arr["n_o"])
    p = second._win(true_a.reshape(1, -1), arr["p0"], arr["p1"], arr["n_p"])
    y_fol = second.followed(y, arr["cos"] * p, o, 0.2)
    assert np.allclose(y_fol, y + 0.2 * (arr["cos"] * p - o))
    assert not np.allclose(y_fol, y)
    # The follower closes the true gap. The measured windows do not enter the shift.
    assert second.followed(1.0, 2.0, 0.5, 0.2) == 1.0 + 0.2 * 1.5
    assert second.followed(1.0, 2.0, 0.5, 0.0) == 1.0
    import inspect

    body = inspect.getsource(second.run_trial)
    assert "followed(y_true_meas, x_true, o_true, share)" in body
    assert "followed(y_true_meas, x_meas" not in body


def test_bootstrap_seed_depends_only_on_the_day_count():
    a = second._boot_index(5)
    b = second._boot_index(5)
    assert a.shape == (4000, 5)
    assert np.array_equal(a, b)
    assert a.min() >= 0 and a.max() < 5


def main():
    tests = [value for name, value in globals().items() if name.startswith("test_")]
    failed = 0
    for test in tests:
        try:
            test()
        except Exception as exc:
            failed += 1
            print(f"FAIL {test.__name__}: {exc}")
        else:
            print(f"ok {test.__name__}")
    if failed:
        print(f"{failed} failed")
        return 1
    print(f"{len(tests)} passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
