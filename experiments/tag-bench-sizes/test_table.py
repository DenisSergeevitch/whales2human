"""Made-up lines for the size-table parser, the ladder and the verdicts.

No extract. The lines are not a result. A verdict test fails if the verdict is inverted.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import table  # noqa: E402


def check(name, got, want):
    if got != want:
        raise SystemExit(f"FAIL {name}: got {got!r}, want {want!r}")
    print(f"ok {name}")


def check_raises(name, fn):
    try:
        fn()
    except SystemExit as exc:
        print(f"ok {name}")
        return str(exc)
    raise SystemExit(f"FAIL {name}: no SystemExit")


def verdict_of(items, claim):
    found = [item for item in items if item["claim"] == claim]
    if len(found) != 1:
        raise SystemExit(f"claim not found once: {claim}")
    return found[0]["verdict"]


def comp_line(comp, null, word, nominal, honest, nom_lo, nom_hi):
    """One comparison line. honest is None for a missing honest share."""
    if honest is None:
        tail = "honest=missing"
    else:
        tail = f"honest {honest}/1000 {honest / 10:6.2f}% cut=0.040000"
    return (
        f"{comp} null {null}/2000 {null / 20:6.2f}% "
        f"Wilson z=1.96  4.0000- 6.0000 {word} "
        f"nominal05 {nominal}/1000 {nominal / 10:6.2f}% "
        f"Wilson z=1.96 {nom_lo}-{nom_hi} "
        f"nominal10 {nominal}/1000 {nominal / 10:6.2f}% {tail}"
    )


def base_nominal(share, world, size):
    """Counts that make the plan's directional predictions come out right."""
    planned = {
        ("0.2", "W0"): {"7": 100, "10": 200, "14": 300, "20": 850, "29": 900, "29r": 800},
        ("0.1", "W0"): {"7": 100, "10": 150, "14": 200, "20": 250, "29": 500, "29r": 1000},
        ("0.1", "W1"): {"7": 110, "10": 160, "14": 210, "20": 260, "29": 550, "29r": 400},
        ("0.2", "W1"): {"7": 100, "10": 850, "14": 900, "20": 950, "29": 990, "29r": 980},
    }
    if (share, world) in planned:
        return planned[(share, world)][size]
    return 900


def base_word(world, size):
    return "holds"


def base_wilson(share, world, size):
    """Headline 29 and 29r overlap. Every other interval is the same band."""
    if (share, world, size) == ("0.2", "W0", "29"):
        return ("80.0000", "90.0000")
    if (share, world, size) == ("0.2", "W0", "29r"):
        return ("70.0000", "85.0000")
    return ("10.0000", "20.0000")


def build(nominal=base_nominal, word=base_word, wilson=base_wilson, smallest_override=None):
    """A complete sizes.txt. The ladder is recomputed from the cells."""
    lines = []
    for share in table.SHARES:
        for world in table.WORLDS:
            for size in table.ALL_SIZES:
                lines.append(
                    f"CELL world={world} size={size} gap=none how=silence share={share} "
                    f"studies=1000 sets=200 seeds=1-1000 cues=10.0"
                )
                for comp in table.COMPS:
                    nominal_k = nominal(share, world, size) if comp == "Rf" else 400
                    this_word = word(world, size) if comp == "Rf" else "too-generous"
                    null_k = 100 if comp == "Rf" else 150
                    lo, hi = wilson(share, world, size) if comp == "Rf" else ("10.0000", "20.0000")
                    honest = None if comp == "In" and world == "W1" and size == "29" else 100
                    lines.append(comp_line(comp, null_k, this_word, nominal_k, honest, lo, hi))
    for share in table.SHARES:
        for world in table.WORLDS:
            points = [
                (size, nominal(share, world, size), word(world, size))
                for size in table.LADDER_SIZES
            ]
            flags, order, smallest = table.ladder_from_points(points)
            if smallest_override and smallest_override[0] == (share, world):
                smallest = smallest_override[1]
            parts = [f"LADDER world={world} share={share} Rf"]
            for flag in flags:
                parts.append(
                    f"{flag['size']}={flag['nominal_k']}/1000 {flag['usable']} {flag['enough']}"
                )
            parts.append(f"order={order} smallest={smallest}")
            lines.append(" ".join(parts))
    return "\n".join(lines) + "\n"


def checks_text(n_a=20, n_b=40, fail_line=None):
    lines = ["tag-bench-sizes checks"]
    for i in range(n_a):
        lines.append(f"CHECK A world=W0 size=7 Tn null {i}/2000 published={i}/2000 PASS")
    for i in range(n_b):
        lines.append(
            f"CHECK B world=W0 size=7 share=0.2 Tn at05 {i}/{i} "
            f"at10 {i}/{i} honest={i}/{i} cut=0.010000/0.010000 PASS"
        )
    if fail_line:
        lines.append(fail_line)
    return "\n".join(lines) + "\n"


ABOUT_CLAIMS = (
    'On the size-7 curve, size 20 is only a little above the bar, so this call can miss by one size.',
    'The headline curve gives about 524, 677 and 832 of 1,000 at 10, 14 and 20.',
    'The size-7 curve gives about 512, 654 and 804 of 1,000 at 10, 14 and 20.',
    'The size-7 curve gives about 924 of 1,000 at 29 draws with replacement.',
    'Half the one-in-five shift, on the headline curve, is about 400 of 1,000 at 29 encounters in W0.',
    '55% of that shift is about 470 of 1,000 at 29 encounters in W0.',
    'Half of the shift implied by the size-7 share is about 700 of 1,000 at size 29 in W1.',
    '55% of that shift is about 780 of 1,000 at size 29 in W1.',
    'Overlap of the 120 s windows makes one cue in ten a little more than half of one cue in five, not close to four fifths of it.',
    'The size-7 curve gives about 829 of 1,000 at 10 encounters.',
)


def claim_map(sizes_text):
    parsed = table.parse_sizes(sizes_text)
    return {item["claim"]: item["verdict"] for item in table.predictions(parsed)}


def test_parser():
    text = build()
    parsed = table.parse_sizes(text)
    table.require_complete(parsed)
    cell = table._cell(parsed, "0.2", "W0", "20")
    rf = cell["comps"]["Rf"]
    check("parsed nominal", rf["nominal_k"], 850)
    check("parsed null", (rf["null_k"], rf["null_n"], rf["word"]), (100, 2000, "holds"))
    check("parsed wilson", (rf["nom_lo"], rf["nom_hi"]), ("10.0000", "20.0000"))
    check("parsed seeds", cell["seeds"], "1-1000")
    missing = table._cell(parsed, "0.1", "W1", "29")["comps"]["In"]
    check("missing honest", missing["honest_k"], None)
    check("missing honest still has a null", missing["null_k"], 150)
    first = table.render_files(checks_text(), text)
    second = table.render_files(checks_text(), text)
    check("same bytes", first, second)
    check("render ends with a newline", first.endswith("\n"), True)
    check("beside table says not read", "Not read for the question." in first, True)
    check("missing honest is printed", "| missing |" in first, True)

    broken = text.replace(
        "CELL world=W0 size=7 gap=none how=silence share=0.1 ",
        "CELL world=W0 size=7 gap=none how=silence share=0.9 ",
        1,
    )
    check_raises("bad header", lambda: table.parse_sizes(broken))
    dropped = "\n".join(line for line in text.splitlines() if " size=14 " not in line) + "\n"
    check_raises("missing cell", lambda: table.parse_sizes(dropped))
    lines = text.splitlines()
    kept = []
    skipped = False
    for line in lines:
        if not skipped and line.startswith("Rf "):
            skipped = True
            continue
        kept.append(line)
    check_raises("missing comparison", lambda: table.parse_sizes("\n".join(kept) + "\n"))
    no_ladder = "\n".join(line for line in text.splitlines() if not line.startswith("LADDER ")) + "\n"
    check_raises("missing ladder", lambda: table.parse_sizes(no_ladder))
    moved = text.splitlines()
    ladders = [line for line in moved if line.startswith("LADDER ")]
    rest = [line for line in moved if not line.startswith("LADDER ")]
    # The last ladder first, then the cells, then the other ladders.
    shuffled = [ladders[-1]] + rest + ladders[:-1]
    check_raises("ladder out of place", lambda: table.parse_sizes("\n".join(shuffled) + "\n"))
    tampered = build(smallest_override=(("0.2", "W0"), "14"))
    check_raises("ladder smallest disagrees", lambda: table.parse_sizes(tampered))


def test_checks():
    parsed = table.parse_checks(checks_text())
    check("pass lines", parsed["pass_lines"], 60)
    check("check A lines", parsed["a"], 20)
    check("check B lines", parsed["b"], 40)
    message = check_raises("FAIL line refuses", lambda: table.parse_checks(
        checks_text(fail_line="NOTE the run FAIL")
    ))
    check("FAIL message", "FAIL" in message, True)
    short = check_raises("59 PASS lines refuse", lambda: table.parse_checks(checks_text(n_a=19)))
    check("59 is named", "59" in short, True)
    check_raises("bad header refuses", lambda: table.parse_checks("tag-bench-plants checks\n"))


def test_usable_and_enough():
    check("holds is usable", table.usable("holds"), True)
    check("too strict is usable", table.usable("too-strict"), True)
    check("too generous is not usable", table.usable("too-generous"), False)
    check("800 is enough", table.enough(True, 800), True)
    check("799 is not enough", table.enough(True, 799), False)
    check("a generous 900 is not enough", table.enough(False, 900), False)
    check("a too-strict 850 is enough", table.enough(True, 850), True)
    flags, order, smallest = table.ladder_from_points([
        ("7", 800, "too-generous"),
        ("10", 850, "holds"),
        ("14", 860, "holds"),
        ("20", 870, "holds"),
        ("29", 880, "holds"),
    ])
    check("generous size is skipped", smallest, "10")
    check("that ladder is in order", order, "in")
    check("size 7 is not usable", flags[0]["usable"], "not-usable")
    flags, order, smallest = table.ladder_from_points([
        ("7", 850, "too-strict"),
        ("10", 100, "holds"),
        ("14", 100, "holds"),
        ("20", 100, "holds"),
        ("29", 100, "holds"),
    ])
    check("too strict can be the smallest", smallest, "7")
    check("too strict flag is usable", flags[0]["usable"], "usable")


def test_smallest_and_order():
    flags, order, smallest = table.ladder_from_points([
        ("7", 300, "holds"),
        ("10", 850, "holds"),
        ("14", 700, "holds"),
        ("20", 860, "holds"),
        ("29", 900, "holds"),
    ])
    check("out of order is kept", order, "out")
    check("smallest is the first enough size", smallest, "10")
    check("the dip is still on the ladder", flags[2]["enough"], "not-enough")
    flags, order, smallest = table.ladder_from_points([
        (size, 799, "holds") for size in table.LADDER_SIZES
    ])
    check("799 is not-by-29", smallest, "not-by-29")
    check("flat 799 is in order", order, "in")
    check_raises(
        "29r is not a ladder size",
        lambda: table.ladder_from_points([
            ("7", 799, "holds"),
            ("10", 799, "holds"),
            ("14", 799, "holds"),
            ("20", 799, "holds"),
            ("29r", 1000, "holds"),
        ]),
    )
    # 1,000 at 29r does not pull a 799 ladder over the bar.
    def nominal(share, world, size):
        if share == "0.1" and world == "W0":
            return 1000 if size == "29r" else 799
        return base_nominal(share, world, size)

    parsed = table.parse_sizes(build(nominal=nominal))
    check("29r stays off the ladder", table._ladder(parsed, "0.1", "W0")["smallest"], "not-by-29")
    check(
        "not by 29 stays right when 29r clears the bar",
        verdict_of(table.predictions(parsed), "Not by 29 in W0."),
        "right",
    )


def test_overlap():
    check("overlap", table.intervals_overlap((10.0, 25.0), (20.0, 30.0)), True)
    check("endpoint is overlap", table.intervals_overlap((10.0, 20.0), (20.0, 30.0)), True)
    check("apart", table.intervals_overlap((10.0, 20.0), (21.0, 30.0)), False)
    check("identical overlaps", table.intervals_overlap((10.0, 20.0), (10.0, 20.0)), True)
    check_raises("backwards interval", lambda: table.intervals_overlap((20.0, 10.0), (1.0, 2.0)))


def test_verdicts_invert():
    """Each directional verdict has a made-up file where it is right and one where it flips."""
    base = claim_map(build())
    check("base ladder in order", base[
        "The nominal shares of Rf rise with size, so the ladder is in order."
    ], "right")
    check("base sizes under", base["Sizes 7, 10 and 14 stay under 800 of 1,000."], "right")
    check("base sizes over", base["Sizes 20 and 29 are at or above 800 of 1,000."], "right")
    check("base smallest is 20", base["The smallest enough size is 20."], "right")
    check("base crossing", base["Both curves put the crossing between 14 and 20."], "right")
    check("base not by 29 in W0", base["Not by 29 in W0."], "right")
    check("base not by 29 in W1", base["Not by 29 in W1."], "right")
    check("base both under", base["Both worlds stay under 800."], "right")
    check("base nearer", base["W1 is the one that sits nearer the bar."], "right")
    check("base 29r lower", base[
        "On the headline, the 29r nominal share comes out lower than the size-29 share."
    ], "right")
    check("base intervals overlap", base["The two 95% Wilson intervals overlap."], "right")
    check("base usable", base[
        "Rf stays usable at every size in both worlds, including 29r."
    ], "right")
    check("base nulls hold", base["I expect every new null to hold."], "right")
    check("base not too strict", base["I do not expect too strict either."], "right")
    check("base smallest is 10", base["I expect the smallest enough size there to be 10."], "right")

    about_claims = sorted(claim for claim in base if base[claim] == "cannot be told")
    check("the ten lines without a band are cannot be told", about_claims, sorted(ABOUT_CLAIMS))
    check("the other fifteen are right on the base", sorted(base.values()).count("right"), 15)

    def dip(share, world, size):
        dipped = {"7": 300, "10": 850, "14": 700, "20": 860, "29": 900, "29r": 800}
        if (share, world) == ("0.2", "W0"):
            return dipped[size]
        return base_nominal(share, world, size)

    dipped = claim_map(build(nominal=dip))
    check("out of order is wrong", dipped[
        "The nominal shares of Rf rise with size, so the ladder is in order."
    ], "wrong")
    check("first enough size is not 20", dipped["The smallest enough size is 20."], "wrong")
    check("a middle size over the bar is not under", dipped[
        "Sizes 7, 10 and 14 stay under 800 of 1,000."
    ], "wrong")
    check("20 and 29 still clear the bar", dipped[
        "Sizes 20 and 29 are at or above 800 of 1,000."
    ], "right")
    check("14 under and 20 over still crosses", dipped[
        "Both curves put the crossing between 14 and 20."
    ], "right")

    def cross_early(share, world, size):
        if (share, world) == ("0.2", "W0"):
            return {"7": 100, "10": 200, "14": 850, "20": 860, "29": 900, "29r": 800}[size]
        return base_nominal(share, world, size)

    early = claim_map(build(nominal=cross_early))
    check("crossing at 14 is wrong", early[
        "Both curves put the crossing between 14 and 20."
    ], "wrong")

    def w1_clears(share, world, size):
        if share == "0.1" and world == "W1" and size == "29":
            return 850
        return base_nominal(share, world, size)

    cleared = claim_map(build(nominal=w1_clears))
    check("not by 29 flips when 29 clears", cleared["Not by 29 in W1."], "wrong")
    check("both under flips when W1 clears", cleared["Both worlds stay under 800."], "wrong")
    check("W0 not by 29 does not flip", cleared["Not by 29 in W0."], "right")

    def nearer_flips(share, world, size):
        if share == "0.1" and size == "29" and world == "W0":
            return 790
        if share == "0.1" and size == "29" and world == "W1":
            return 700
        return base_nominal(share, world, size)

    far = claim_map(build(nominal=nearer_flips))
    check("equal-or-farther W1 is not nearer", far[
        "W1 is the one that sits nearer the bar."
    ], "wrong")
    check("both still under when nearer flips", far["Both worlds stay under 800."], "right")

    def equal_share(share, world, size):
        if (share, world, size) == ("0.2", "W0", "29r"):
            return 900
        return base_nominal(share, world, size)

    tied = claim_map(build(nominal=equal_share))
    check("an equal 29r share is not lower", tied[
        "On the headline, the 29r nominal share comes out lower than the size-29 share."
    ], "wrong")

    def apart(share, world, size):
        if (share, world, size) == ("0.2", "W0", "29r"):
            return ("91.0000", "95.0000")
        return base_wilson(share, world, size)

    separated = claim_map(build(wilson=apart))
    check("apart intervals are wrong", separated[
        "The two 95% Wilson intervals overlap."
    ], "wrong")
    check("lower share does not flip with the interval", separated[
        "On the headline, the 29r nominal share comes out lower than the size-29 share."
    ], "right")

    def too_strict(world, size):
        if (world, size) == ("W1", "14"):
            return "too-strict"
        return "holds"

    strict = claim_map(build(word=too_strict))
    check("too strict stays usable", strict[
        "Rf stays usable at every size in both worlds, including 29r."
    ], "right")
    check("too strict does not hold", strict["I expect every new null to hold."], "wrong")
    check("too strict was not expected", strict["I do not expect too strict either."], "wrong")

    def too_generous(world, size):
        if (world, size) == ("W1", "14"):
            return "too-generous"
        return "holds"

    generous = claim_map(build(word=too_generous))
    said = {
        item["claim"]: item["numbers"]
        for item in table.predictions(table.parse_sizes(build(word=too_generous)))
    }["Rf stays usable at every size in both worlds, including 29r."]
    check(
        "a too generous null is named beside the verdict",
        ("too-generous, which is not usable" in said, "None is too-generous" in said),
        (True, False),
    )
    check("too generous is not usable", generous[
        "Rf stays usable at every size in both worlds, including 29r."
    ], "wrong")
    check("too generous is not 'too strict'", generous[
        "I do not expect too strict either."
    ], "right")

    def on_the_number(share, world, size):
        if (share, world) == ("0.2", "W0"):
            return {"7": 100, "10": 524, "14": 677, "20": 832, "29": 900, "29r": 924}[size]
        return base_nominal(share, world, size)

    named = claim_map(build(nominal=on_the_number))
    curve = "The headline curve gives about 524, 677 and 832 of 1,000 at 10, 14 and 20."
    check("a count equal to 'about' is still cannot be told", named[curve], "cannot be told")
    check("a count far from 'about' is cannot be told", base[curve], "cannot be told")
    hedge = (
        "On the size-7 curve, size 20 is only a little above the bar, "
        "so this call can miss by one size."
    )
    check("the hedge is cannot be told when the call hits", base[hedge], "cannot be told")
    check("the hedge is cannot be told when the count is the named one", named[hedge], "cannot be told")
    # The dip moves the call to size 10. 'Can miss' still has no band.
    check("the hedge does not become wrong when the call misses", dipped[hedge], "cannot be told")


def main():
    test_parser()
    test_checks()
    test_usable_and_enough()
    test_smallest_and_order()
    test_overlap()
    test_verdicts_invert()
    print("ok all")


if __name__ == "__main__":
    main()
