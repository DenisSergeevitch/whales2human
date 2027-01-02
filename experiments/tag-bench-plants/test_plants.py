"""Made-up checks for the honest cut, the gate and the Wilson limits.

No extract. The cases are the ones fixed in experiments/tag-bench-plants/plan.md.
"""

import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import plants  # noqa: E402
import tag_onset_bench as tb  # noqa: E402


def check(name, got, want):
    if got != want:
        raise SystemExit(f"FAIL {name}: got {got!r}, want {want!r}")
    print(f"ok {name}")


def check_close(name, got, want):
    if abs(got[0] - want[0]) >= 1e-12 or abs(got[1] - want[1]) >= 1e-12:
        raise SystemExit(f"FAIL {name}: got {got!r}, want {want!r}")
    print(f"ok {name}")


# Decimal arithmetic, written here so the test does not call wilson to grade wilson.
WILSON = {
    (80, 2000, 1.96): (0.032256619446, 0.049507128746),
    (81, 2000, 1.96): (0.032704814866, 0.050057016209),
    (119, 2000, 1.96): (0.049952445965, 0.070736534641),
    (120, 2000, 1.96): (0.050411035472, 0.071276028017),
    (800, 1000, 1.96): (0.774080538909, 0.823623321939),
    (800, 1000, 3.29): (0.755270908703, 0.838304175231),
    (450, 1000, 1.96): (0.419414827696, 0.480967862163),
    (450, 1000, 3.29): (0.399051775955, 0.502019043390),
    (70, 2000, 2.734): (0.025384264399, 0.048078555274),
    (83, 2000, 2.734): (0.030917964149, 0.055496450518),
}


def main():
    null = [0.01] * 4 + [0.02] * 2 + [0.20] * 94
    planted = [0.01] * 50 + [0.02] * 50
    check("tie at 0.02 stays out", tb.honest_cut(null, planted), (0.5, 0.01))
    check("tie count", plants.honest_hit(null, planted), (50, 100, 0.01, 0.5))

    null_fit = [0.01] * 3 + [0.02] * 2 + [0.50] * 95
    check("whole tie fits", tb.honest_cut(null_fit, [0.02] * 100), (1.0, 0.02))
    check("whole tie count", plants.honest_hit(null_fit, [0.02] * 100), (100, 100, 0.02, 1.0))

    none = tb.honest_cut([0.01] * 6 + [0.50] * 94, [0.01] * 10)
    check("no admissible p", none, (None, None))
    check("no admissible count", plants.honest_hit([0.01] * 6 + [0.50] * 94, [0.01] * 10), None)

    check("gate z is the brief's three decimals", plants.GATE_Z, 2.734)
    check("70 of 2000 fails the gate", plants.holds_rate(70, 2000, 2.734), False)
    check("83 of 2000 passes the gate", plants.holds_rate(83, 2000, 2.734), True)

    # The gate the full run calls, on made-up null cells: eight Rf lists of 2,000 p-values.
    from types import SimpleNamespace

    def null_cell(world, size, gap, hits):
        ps = [0.01] * hits + [0.50] * (2000 - hits)
        return SimpleNamespace(
            cell={"world": world, "size": size, "gap": gap},
            p={"buzz": {"Rf": {"rank": ps, "plan": [0.01] * 2000}}},
        )

    def cells(hits_of_first):
        out = []
        for gap in (None, plants.runs.MR_GAP):
            for world in ("W0", "W1"):
                for size in (7, 29):
                    out.append(null_cell(world, size, gap, 83))
        out[0] = null_cell("W0", 7, None, hits_of_first)
        return out

    ok, lines = plants.check_gate(cells(83))
    check("check_gate passes eight rates of 83", (ok, lines[0]), (True, "CHECK gate 8/8 PASS"))
    ok, lines = plants.check_gate(cells(70))
    check("check_gate fails on one rate of 70", (ok, lines[0]), (False, "CHECK gate 7/8 FAIL"))
    check("the failing line is the first cell", lines[1].endswith("FAIL") and "70/2000" in lines[1], True)
    check("check_gate reads the nearer side, not the plan's count", all("2000/2000" not in line for line in lines), True)
    for (k, n, z), want in WILSON.items():
        check_close(f"wilson {k}/{n} z={z}", tb.wilson(k, n, z), want)

    check("120 of 2000 is not a power", plants.not_a_power(120, 2000), True)
    check("119 of 2000 is not marked", plants.not_a_power(119, 2000), False)
    check("80 of 2000 is too strict", plants.not_a_power(80, 2000), False)

    generous, missing = plants.comparison_line(
        "Ta", [0.04] * 120 + [0.5] * 1880, [0.01] * 500 + [0.2] * 500
    )
    check("nominal share marked not-a-power", "not-a-power" in generous and missing is None, True)
    check("missing honest text", "honest=missing" in generous, True)

    held, found = plants.comparison_line(
        "Rf", [0.01] * 100 + [0.5] * 1900, [0.01] * 50 + [0.2] * 50
    )
    check("a null that holds is not marked", "not-a-power" in held, False)
    check("honest count of a held null", found, 50)
    check("cut of a held null", "cut=0.010000" in held, True)

    saved = tb.wilson

    def fake_wilson(k, n, z=1.96):
        return {
            (10, 100): (0.50, 0.80),
            (11, 100): (0.00, 0.50),
            (12, 100): (0.00, 0.49),
            (13, 100): (0.81, 0.95),
            (14, 100): (0.55, 0.70),
        }[(k, n)]

    tb.wilson = fake_wilson
    try:
        check("shared endpoint overlaps", plants.pair_status(10, 11, 100), "overlap")
        check("thinned-lower", plants.pair_status(10, 12, 100), "thinned-lower")
        check("thinned-higher", plants.pair_status(10, 13, 100), "thinned-higher")
        check("interior overlap", plants.pair_status(10, 14, 100), "overlap")
    finally:
        tb.wilson = saved
    check("missing full share", plants.pair_status(None, 10, 100), "missing")
    check("missing thinned share", plants.pair_status(10, None, 100), "missing")
    check("real intervals separate", plants.pair_status(900, 100, 1000), "thinned-lower")
    check("real intervals overlap", plants.pair_status(450, 460, 1000), "overlap")

    share_zero()
    parsers()
    tally()


def share_zero():
    """Share 0 deletes nothing and leaves the comparison streams alone."""
    buzz_count = [0.0] * 1000
    click_count = [0.0] * 1000
    for second in (200, 400, 600):
        buzz_count[second] = 1.0
    for second in range(200, 210):
        click_count[second] = 1.0
    tag = tb.Tag("made-up", 0, buzz_count, click_count, [(100.0, 900.0)], 0.0)
    cues = [300, 500]
    alt = [320, 520]
    rng = tb.generator(17, 0)
    planted_buzz, planted_click = tb.plant_counts(tag, cues, rng, "silence", 0.0)
    check("share 0 buzz", planted_buzz.tolist(), tag.buzz.tolist())
    check("share 0 click", planted_click.tolist(), tag.click.tolist())
    fresh = tb.generator(17, 0)
    fresh.random()
    fresh.random()
    check("share 0 draws once per cue", float(rng.random()), float(fresh.random()))

    def row(buzz, click):
        return tb.Row(tag, cues, buzz, click, [alt], None, "buzz", "other")

    base = tb.evaluate([row(tag.buzz, tag.click)], 17, 20)
    planted = tb.evaluate([row(planted_buzz, planted_click)], 17, 20)
    for score in ("buzz", "click"):
        for comp in tb.COMPS:
            check(
                f"share 0 {score} {comp}",
                planted[score][comp]["p"],
                base[score][comp]["p"],
            )


def parsers():
    """The published line shapes, with made-up counts. Gap 120 and an early end are ignored."""
    null_text = "\n".join([
        "CELL world=W0 size=7 gap=none how=- share=- studies=2000 sets=200 seeds=0-1999 cues=1.0",
        "SCORE buzz",
        "Zb 10/2000   0.50% Wilson  0.2700- 0.9200 too-strict at10 20/2000   1.00% Wilson  0.6400- 1.5400 too-strict mean=+0.001000 entered=7.000",
        "Zb-read score=buzz size=7 10/2000 Wilson z=1.96  0.2700- 0.9200 ref=1.0000% holds-reference",
        "Zt 81/2000   4.05% Wilson  3.2700- 5.0000 holds at10 90/2000   4.50% Wilson  3.6700- 5.5000 holds mean=+0.001000 entered=7.000",
        "S20 plan 91/2000   4.55% Wilson  3.7200- 5.5600 holds at10 100/2000   5.00% Wilson  4.1200- 6.0600 holds | rank 85/2000   4.25% Wilson  3.4500- 5.2300 holds at10 95/2000   4.75% Wilson  3.9000- 5.7800 holds mean=+0.001000 entered=7.000",
        "S2 plan 98/2000   4.90% Wilson  4.0400- 5.9400 holds at10 110/2000   5.50% Wilson  4.5700- 6.6000 holds | rank 90/2000   4.50% Wilson  3.6800- 5.5000 holds at10 100/2000   5.00% Wilson  4.1200- 6.0600 holds mean=+0.001000 entered=7.000",
        "CELL world=W1 size=29 gap=120 how=- share=- studies=2000 sets=200 seeds=0-1999 cues=1.0",
        "SCORE buzz",
        "Zb 1/2000   0.05% Wilson  0.0100- 0.2800 too-strict at10 2/2000   0.10% Wilson  0.0300- 0.3600 too-strict mean=+0.001000 entered=29.000",
        "",
    ])
    plant_text = "\n".join([
        "CELL name=plant world=W0 size=29 cue=buzz exposure=no how=silence share=0.2 studies=1000 sets=200 seeds=102000-102999 cues=1.0",
        "SCORE buzz",
        "Zb at05 9/1000   0.90% Wilson  0.4700- 1.7000 too-strict at10 12/1000   1.20% Wilson  0.6900- 2.0900 too-strict mean=-0.010000 entered=29.000 honest=  6.60% cut=0.030000",
        "Mp at05 40/1000   4.00% Wilson  2.9500- 5.4000 holds at10 55/1000   5.50% Wilson  4.2500- 7.0900 holds mean=-0.020000 entered=100.000 honest=100.00% cut=0.074627",
        "Rf at05 4/1000   0.40% Wilson  0.1500- 1.0200 too-strict at10 8/1000   0.80% Wilson  0.4000- 1.5700 too-strict mean=-0.010000 entered=29.000 honest=missing",
        "SCORE click",
        "Zb at05 3/1000   0.30% Wilson  0.1000- 0.8800 too-strict at10 5/1000   0.50% Wilson  0.2100- 1.1600 too-strict mean=-0.001000 entered=29.000 honest=missing",
        "CELL name=plant world=W0 size=7 cue=buzz exposure=no how=end share=0.2 studies=1000 sets=200 seeds=1-1000 cues=1.0",
        "SCORE buzz",
        "Zb at05 1/1000   0.10% Wilson  0.0200- 0.5600 too-strict at10 2/1000   0.20% Wilson  0.0500- 0.7200 too-strict mean=+0.000000 entered=7.000 honest=missing",
        "",
    ])
    with tempfile.TemporaryDirectory() as directory:
        folder = Path(directory)
        null_path = folder / "null.txt"
        plant_path = folder / "plant.txt"
        null_path.write_text(null_text)
        plant_path.write_text(plant_text)
        nulls = plants.parse_null_counts(null_path)
        plants_got = plants.parse_plant_counts(plant_path)
    check("null parser keeps the cell", sorted(nulls), [
        ("W0", 7, "none", "buzz", "S2"),
        ("W0", 7, "none", "buzz", "S20"),
        ("W0", 7, "none", "buzz", "Zb"),
        ("W0", 7, "none", "buzz", "Zt"),
    ])
    check("S20 is not read as S2", nulls[("W0", 7, "none", "buzz", "S20")]["rank05"], 85)
    check("S2 rank", nulls[("W0", 7, "none", "buzz", "S2")]["rank05"], 90)
    check("Zb-read is not a count", ("W0", 7, "none", "buzz", "Zb-read") in nulls, False)
    check("gap 120 is not a cell", any(key[2] == "120" for key in nulls), False)
    check("silence honest text", plants_got[("W0", 29, "0.2", "buzz", "Zb")]["honest"], "  6.60%")
    check("silence cut", plants_got[("W0", 29, "0.2", "buzz", "Zb")]["cut"], "0.030000")
    check("honest 100 has no leading space", plants_got[("W0", 29, "0.2", "buzz", "Mp")]["honest"], "100.00%")
    check("honest missing has no cut", plants_got[("W0", 29, "0.2", "buzz", "Rf")]["cut"], None)
    check("click is kept", plants_got[("W0", 29, "0.2", "click", "Zb")]["k05"], 3)
    check("an early end is not a cell", ("W0", 7, "0.2", "buzz", "Zb") in plants_got, False)


def _payload(seed, p):
    block = {}
    for comp in ("Zb", "Zf", "Zs", "Zt"):
        block[comp] = {"plan": p, "rank": None, "mean": 0.0, "entered": 1}
    for comp in ("Ta", "Tn", "S2", "S20", "Ck", "In", "Me", "Mp", "Oh", "Rf", "Mr"):
        block[comp] = {"plan": p, "rank": p, "mean": 0.0, "entered": 1, "kept": 1}
    return {
        "seed": seed,
        "scored": {"buzz": block, "click": block},
        "cues": 10,
        "runs": 2,
        "cross": 0,
        "mr_kept": 10,
    }


def _fill(cell, values):
    result = plants.runs.CellResult(cell)
    for i, p in enumerate(values):
        result.add(_payload(cell["base"] + i, p))
    return result


def tally():
    """96 made-up pairs. The thinned honest count sits below the unthinned one."""
    nulls = []
    planted = []
    null_ps = [0.01] * 5 + [0.5] * 95
    full_ps = [0.01] * 90 + [0.5] * 10
    thin_ps = [0.01] * 10 + [0.5] * 90
    n = 0
    for world in ("W0", "W1"):
        for size in (7, 29):
            for gap in (None, plants.runs.MR_GAP):
                nulls.append(_fill({
                    "world": world, "size": size, "gap": gap, "share": None, "how": None,
                    "base": n, "count": 100, "n_sets": 20,
                }, null_ps))
                n += 100
    for share in (0.2, 0.5):
        for world in ("W0", "W1"):
            for size in (7, 29):
                for gap in (None, plants.runs.MR_GAP):
                    values = full_ps if gap is None else thin_ps
                    planted.append(_fill({
                        "world": world, "size": size, "gap": gap, "share": share, "how": "silence",
                        "base": 100000 + n, "count": 100, "n_sets": 20,
                    }, values))
                    n += 100
    lines = plants.plant_lines(nulls, planted)
    summary = next(line for line in lines if line.startswith("PAIRS "))
    check(
        "96 pairs all thinned-lower",
        summary,
        "PAIRS n=96 changed=96 thinned-lower=96 thinned-higher=0 overlap=0 missing=0",
    )
    check("one header per planted cell", sum(line.startswith("CELL ") for line in lines), 16)
    check("twelve comparisons a cell", sum(line.startswith("Ta ") for line in lines), 16)


if __name__ == "__main__":
    main()
