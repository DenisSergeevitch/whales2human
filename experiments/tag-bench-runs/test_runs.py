"""Made-up numbers for the run rule, the rigid move, the t-test, and the replaced check.

No extract. The run cases are the ones fixed in experiments/tag-bench-runs/plan.md.
The check cases are the replaced check 3: the t-test interval, the reference line,
and the reading of a Zb count against a reference rate.
"""

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))

import runs  # noqa: E402


def check(name, got, want):
    if got != want:
        raise SystemExit(f"FAIL {name}: got {got!r}, want {want!r}")
    print(f"ok {name}")


def main():
    cues = [10, 250, 490, 731]
    runs240 = [row.tolist() for row in runs.group_runs(cues, 240)]
    check("run at 240", runs240, [[10, 250, 490], [731]])
    check("thin at 240", runs.thin(cues, 240).tolist(), [10, 731])
    check("thin at 120", runs.thin(cues, 120).tolist(), [10, 250, 490, 731])
    check(
        "sort then the same runs",
        [row.tolist() for row in runs.group_runs([490, 10, 731, 250], 240)],
        [[10, 250, 490], [731]],
    )
    check("empty", runs.thin([], 240).tolist(), [])
    check("one cue", [row.tolist() for row in runs.group_runs([5], 240)], [[5]])

    members = np.array([1000, 1100, 1250], dtype=np.int64)
    both = runs.legal_images(1000, members, [(1500, 1600), (4000, 4100)], 120, 9879)
    check("move keeps both intervals", both, [(1500, 1600), (4000, 4100)])
    images = runs.place_run(np.array([1500]), members)
    check("images keep the distances", images.tolist(), [[1500, 1600, 1750]])
    clipped = runs.legal_images(1000, members, [(1500, 1600), (4000, 4100)], 120, 4200)
    check("tail that would leave is refused", clipped, [(1500, 1600)])
    dropped = runs.legal_images(1000, np.array([1000, 9000]), [(1500, 1600)], 120, 2000)
    check("no legal second drops the run", dropped, [])

    p = runs.student_p([1, 2, 3, 4, 5])
    if abs(p - 0.01323559956368269) > 1e-12:
        raise SystemExit(f"FAIL textbook t: got {p!r}")
    print("ok textbook t")
    check("all zero", runs.student_p([0, 0, 0]), 1.0)
    check("all equal, not zero", runs.student_p([1, 1, 1]), 0.0)
    check("symmetric", runs.student_p([-2, -1, 0, 1, 2]), 1.0)
    check("one number", runs.student_p([5]), 1.0)
    check("none", runs.student_p([]), 1.0)

    check(
        "t-test seeds",
        (runs.ZT_SEED[7], runs.ZT_SEED[29], runs.ZT_N, runs.ZT_Z),
        (71007, 71029, 10000, 3.29),
    )
    check(
        "reference seeds",
        (runs.REF_SEED[7], runs.REF_SEED[29], runs.REF_N, runs.REF_Z),
        (72007, 72029, 100000, 1.96),
    )
    check("first counts", runs.FIRST_BOOT, {7: (1348, 10000), 29: (668, 10000)})
    check("exact 5% holds at z=3.29", runs.rate_word(500, 10000, 0.05, 3.29)[2], "holds")
    check(
        "800 of 10000 is too generous at z=3.29",
        runs.rate_word(800, 10000, 0.05, 3.29)[2],
        "too-generous",
    )
    check(
        "100 of 10000 is too strict at z=3.29",
        runs.rate_word(100, 10000, 0.05, 3.29)[2],
        "too-strict",
    )
    line, passed = runs.zt_line(7, 500)
    check("t-test line passes at 500", passed, True)
    check("t-test line names z=3.29", "z=3.29" in line and "target=5%" in line, True)
    check("t-test line ends PASS", line.endswith("PASS"), True)
    line, passed = runs.zt_line(29, 800)
    check("t-test line fails at 800", passed, False)
    check("failed t-test line ends FAIL", line.endswith("FAIL"), True)

    line = runs.ref_line(7, 13000)
    check("reference line carries the first count at 7", "first=1348/10000" in line, True)
    check("reference line names z=1.96", "z=1.96" in line, True)
    check("reference line is not a verdict", "PASS" not in line and "FAIL" not in line, True)
    line = runs.ref_line(29, 6500)
    check("reference line carries the first count at 29", "first=668/10000" in line, True)

    check("100 of 2000 holds a reference of 5%", runs.zb_against(100, 2000, 0.05)[2], "holds-reference")
    check("300 of 2000 lies above a reference of 5%", runs.zb_against(300, 2000, 0.05)[2], "above-reference")
    check("50 of 2000 lies below a reference of 15%", runs.zb_against(50, 2000, 0.15)[2], "below-reference")
    # A target equal to a limit still counts as inside the interval.
    lo, _hi, _word = runs.rate_word(300, 2000, 0.05, 1.96)
    check("touching the lower limit holds", runs.zb_against(300, 2000, lo)[2], "holds-reference")

    cell = {
        "world": "W0",
        "size": 7,
        "gap": 240,
        "how": None,
        "share": None,
        "base": 0,
        "count": 2,
        "n_sets": 200,
    }
    result = runs.CellResult(cell)

    def block(p):
        return {comp: {"plan": p, "rank": p, "mean": 0.0, "entered": 7} for comp in runs.ORDER}

    for p in (0.01, 0.20):
        result.add(
            {
                "cues": 10,
                "runs": 2,
                "cross": 0,
                "mr_kept": 9,
                "scored": {"buzz": block(p), "click": block(p)},
            }
        )
    text = "\n".join(runs.format_cell(result, ("buzz", "click"), {7: 0.05, 29: 0.06}))
    word = runs.zb_against(1, 2, 0.05)[2]
    check("format emits the buzz reading", f"Zb-read score=buzz size=7 1/2 " in text, True)
    check("format emits the click reading", f"Zb-read score=click size=7 1/2 " in text, True)
    check("format uses the reading of that count", f"ref=5.0000% {word}" in text, True)
    print("ok added")

    # Mr as a whole: every run is matched to the third of its own first cue.
    # One hunt from 1000 to 6999: thirds start at 1000, 3000 and 5000.
    class FakeTag:
        length = 10000
        segments = [(1000, 6999)]
        seg_of = np.full(10000, -1, dtype=np.int16)

    FakeTag.seg_of[1000:7000] = 0
    arr = np.full(10000, 10000.0)
    arr[1000:3100] = 1.0  # the first third, and the 100 s a second cue may reach past it
    arr[5000:7000] = 100.0  # the last third
    sets, kept = runs.mr_encounter(arr, [5500, 1300, 1200], FakeTag, np.random.default_rng(1), 300)
    check("Mr keeps every cue", kept.tolist(), [1200, 1300, 5500])
    check("Mr puts each run in its own third", sorted(set(sets.tolist())), [34.0])
    lone, kept_lone = runs.mr_encounter(arr, [5500], FakeTag, np.random.default_rng(1), 300)
    check("Mr of one cue stays in that cue's third", sorted(set(lone.tolist())), [100.0])
    none, kept_none = runs.mr_encounter(arr, [], FakeTag, np.random.default_rng(1), 5)
    check("Mr of no cue", (bool(np.all(np.isnan(none))), kept_none.size), (True, 0))
    return 0


if __name__ == "__main__":
    sys.exit(main())
