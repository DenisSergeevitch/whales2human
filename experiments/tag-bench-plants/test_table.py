"""Made-up lines for the plant-table parser and the thinning classes.

No extract. The lines are not a result.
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


def comparison(comp, null, nominal, honest, cut, wilson, mark=""):
    """One comparison line. honest is None for a missing honest share."""
    nominal_text = f"nominal05 {nominal}/1000 {nominal / 10:6.2f}%{mark}"
    if honest is None:
        tail = "honest=missing"
    else:
        lo, hi = wilson
        tail = (
            f"honest {honest}/1000 {honest / 10:6.2f}% cut={cut:.6f} "
            f"Wilson z=1.96 {lo:7.4f}-{hi:7.4f} "
            f"Wilson z=3.29 {lo:7.4f}-{hi:7.4f}"
        )
    return (
        f"{comp} null {null}/2000 {null / 20:6.2f}% "
        f"Wilson z=1.96 {null / 20:7.4f}-{null / 20 + 1:7.4f} too-generous "
        f"{nominal_text} nominal10 {nominal}/1000 {nominal / 10:6.2f}% {tail}"
    )


def cell_header(world, size, gap, share):
    return (
        f"CELL world={world} size={size} gap={gap} how=silence share={share} "
        f"studies=1000 sets=200 seeds=1-1000 cues=10.0"
    )


def one_cell(world="W0", size=7, gap="none", share="0.2", honest=100, mark=""):
    lines = [cell_header(world, size, gap, share)]
    for index, comp in enumerate(table.COMPS):
        lines.append(comparison(
            comp, 100 + index, 400, None if honest is None else honest + index,
            0.01, (10.0, 20.0), mark,
        ))
    return lines


def test_classes():
    check("thinned-lower", table.pair_class((30.0, 40.0), (10.0, 20.0)), "thinned-lower")
    check("thinned-higher", table.pair_class((10.0, 20.0), (30.0, 40.0)), "thinned-higher")
    check("overlap", table.pair_class((10.0, 25.0), (20.0, 30.0)), "overlap")
    check("endpoint is overlap", table.pair_class((10.0, 20.0), (20.0, 30.0)), "overlap")
    check("missing full", table.pair_class(None, (10.0, 20.0)), "missing")
    check("missing thin", table.pair_class((10.0, 20.0), None), "missing")
    check_raises("backwards interval", lambda: table.pair_class((20.0, 10.0), (1.0, 2.0)))


def test_parser():
    text = "\n".join(
        ["tag-bench-plants plants"]
        + one_cell(mark=" not-a-power")
        + ["PAIRS n=0 changed=0 thinned-lower=0 thinned-higher=0 overlap=0 missing=0"]
    ) + "\n"
    parsed = table.parse_plant(text)
    row = parsed["cells"][("W0", 7, "none", "0.2")]["comps"]["Ta"]
    check("parsed null count", row["null_k"], 100)
    check("not-a-power mark kept", row["not_a_power"], True)
    check("honest count", row["honest_k"], 100)
    check("finds at 800", table.finds(row), False)
    unmarked = table.parse_plant("\n".join(
        ["tag-bench-plants plants"]
        + one_cell(honest=800)
        + ["PAIRS n=0 changed=0 thinned-lower=0 thinned-higher=0 overlap=0 missing=0"]
    ) + "\n")
    held = unmarked["cells"][("W0", 7, "none", "0.2")]["comps"]["Ta"]
    check("unmarked nominal", held["not_a_power"], False)
    check("800 finds", table.finds(held), True)
    check("799 would not", table.finds({**held, "honest_k": 799}), False)

    missing = table.parse_plant("\n".join(
        ["tag-bench-plants plants", cell_header("W0", 7, "none", "0.2")]
        + [
            comparison(comp, 100, 400, None, 0.01, (10.0, 20.0), " not-a-power")
            for comp in table.COMPS
        ]
        + ["PAIRS n=0 changed=0 thinned-lower=0 thinned-higher=0 overlap=0 missing=0"]
    ) + "\n")
    lost = missing["cells"][("W0", 7, "none", "0.2")]["comps"]["Mr"]
    check("missing honest", lost["honest_k"], None)
    check("missing does not find", table.finds(lost), False)
    check("missing cut", lost["cut"], None)
    check("drop of a missing share", table.drop(lost), None)

    short = "\n".join(
        ["tag-bench-plants plants", cell_header("W0", 7, "none", "0.2")]
        + [comparison(comp, 100, 400, 100, 0.01, (10.0, 20.0)) for comp in table.COMPS if comp != "Zt"]
        + ["PAIRS n=0 changed=0 thinned-lower=0 thinned-higher=0 overlap=0 missing=0"]
    ) + "\n"
    check_raises("missing comparison", lambda: table.parse_plant(short))
    check_raises(
        "missing cell on a complete read",
        lambda: table.require_complete(parsed),
    )


def _pair_line(world, size, share, comp, full, thin, klass):
    full_text = "missing" if full is None else f"{full}/1000"
    thin_text = "missing" if thin is None else f"{thin}/1000"
    return (
        f"PAIR world={world} size={size} share={share} {comp} "
        f"full={full_text} thin={thin_text} {klass}"
    )


def _finished(interval_for):
    """Sixteen cells and 96 pairs. interval_for(world, size, gap, share, comp) -> (lo, hi) or None."""
    lines = ["tag-bench-plants plants"]
    counts = {name: 0 for name in table.CLASSES}
    pair_lines = []
    for share in table.SHARES:
        for world in table.WORLDS:
            for size in table.SIZES:
                stored = {}
                for gap in table.GAPS:
                    lines.append(cell_header(world, size, gap, share))
                    for index, comp in enumerate(table.COMPS):
                        interval = interval_for(world, size, gap, share, comp)
                        if interval is None:
                            honest = None
                            wilson = (0.0, 1.0)
                        else:
                            honest = 100 + index
                            wilson = interval
                        stored[(gap, comp)] = (honest, interval)
                        lines.append(comparison(
                            comp, 90, 400, honest, 0.02, wilson,
                            " not-a-power" if gap == "none" else "",
                        ))
                for comp in table.COMPS:
                    full_k, full_iv = stored[("none", comp)]
                    thin_k, thin_iv = stored[("240", comp)]
                    klass = table.pair_class(full_iv, thin_iv)
                    counts[klass] += 1
                    pair_lines.append(_pair_line(world, size, share, comp, full_k, thin_k, klass))
    changed = counts["thinned-lower"] + counts["thinned-higher"]
    lines.append(
        f"PAIRS n={len(pair_lines)} changed={changed} "
        f"thinned-lower={counts['thinned-lower']} thinned-higher={counts['thinned-higher']} "
        f"overlap={counts['overlap']} missing={counts['missing']}"
    )
    lines.extend(pair_lines)
    return "\n".join(lines) + "\n", counts


def _fixed_interval(world, size, gap, share, comp):
    """A pattern of classes a reader can check by hand on Ta."""
    if comp == "Ta" and world == "W0" and size == 7 and share == "0.2":
        if gap == "none":
            return (40.0, 50.0)
        return (10.0, 20.0)
    if comp == "Tn" and world == "W0" and size == 7 and share == "0.2":
        if gap == "none":
            return (10.0, 20.0)
        return (40.0, 50.0)
    if comp == "Mr" and world == "W1" and size == 29 and share == "0.5":
        return None
    if gap == "none":
        return (30.0, 50.0)
    return (40.0, 60.0)


def test_complete_and_classes():
    text, counts = _finished(_fixed_interval)
    parsed = table.parse_plant(text)
    table.require_complete(parsed)
    ta = next(
        pair for pair in parsed["pairs"]
        if (pair["world"], pair["size"], pair["share"], pair["comp"]) == ("W0", 7, "0.2", "Ta")
    )
    tn = next(
        pair for pair in parsed["pairs"]
        if (pair["world"], pair["size"], pair["share"], pair["comp"]) == ("W0", 7, "0.2", "Tn")
    )
    mr = next(
        pair for pair in parsed["pairs"]
        if (pair["world"], pair["size"], pair["share"], pair["comp"]) == ("W1", 29, "0.5", "Mr")
    )
    check("made-up Ta is thinned-lower", ta["klass"], "thinned-lower")
    check("made-up Tn is thinned-higher", tn["klass"], "thinned-higher")
    check("made-up Mr is missing", mr["klass"], "missing")
    check("class totals add", sum(counts.values()), 96)
    first = table.render_files(_checks(), text)
    second = table.render_files(_checks(), text)
    check("same bytes", first, second)
    check("render ends with a newline", first.endswith("\n"), True)

    broken = text.replace(
        "PAIR world=W0 size=7 share=0.2 Ta full=100/1000 thin=100/1000 thinned-lower",
        "PAIR world=W0 size=7 share=0.2 Ta full=100/1000 thin=100/1000 overlap",
        1,
    )
    check_raises("class that disagrees with the intervals", lambda: table.render_files(_checks(), broken))


def test_verdicts():
    def row(comp, nominal, honest):
        return {
            "comp": comp, "nominal05_k": nominal, "nominal05_n": 1000,
            "honest_k": honest, "honest_n": None if honest is None else 1000,
        }

    lower = {"klass": "thinned-lower"}
    check("a share of 800 finds", table._judge_find(row("Ta", 900, 800), True)[0], "right")
    check("a share of 799 does not find", table._judge_find(row("Ta", 900, 799), True)[0], "wrong")
    check("a predicted miss that finds is wrong", table._judge_find(row("Oh", 900, 894), False)[0], "wrong")
    check("a missing share does not find", table._judge_find(row("In", 900, None), False)[0], "right")
    check("a fall is right", table._judge_fall(row("Ta", 0, 934), row("Ta", 0, 601), lower)[0], "right")
    check("a rise is wrong", table._judge_fall(row("Ta", 0, 601), row("Ta", 0, 934), lower)[0], "wrong")
    check("an equal share is not a fall", table._judge_fall(row("Ta", 0, 700), row("Ta", 0, 700), lower)[0], "wrong")
    check("a missing share cannot be told", table._judge_fall(row("Ta", 0, None), row("Ta", 0, 601), lower)[0], "cannot be told")
    beside = [row("Ta", 947, 934), row("S20", 950, 914)]
    check("losing more than every one beside is right", table._judge_lose(row("Me", 972, 904), beside)[0], "right")
    check("losing more than only the smallest is wrong", table._judge_lose(row("Mp", 940, 920), beside)[0], "wrong")
    check("losing less than all is wrong", table._judge_lose(row("Mp", 996, 989), beside)[0], "wrong")
    check("honest below nominal is right", table._judge_below(row("Mp", 996, 989))[0], "right")
    check("honest above nominal is wrong", table._judge_below(row("Mp", 572, 630))[0], "wrong")


def _checks():
    lines = ["tag-bench-plants checks", "CHECK A 2/2 PASS"]
    lines.append("CHECK A world=W0 size=7 gap=none score=buzz Ta plan05 1/1 PASS")
    lines.append("CHECK A world=W0 size=7 gap=none score=buzz Tn plan05 1/1 PASS")
    lines.append("CHECK gate 8/8 PASS")
    for world in ("W0", "W1"):
        for size in (7, 29):
            for gap in ("none", "240"):
                lines.append(
                    f"CHECK gate world={world} size={size} gap={gap} Rf "
                    f"100/2000 Wilson z=2.734  4.0000- 6.0000 PASS"
                )
    lines.append("CHECK B 1/1 PASS")
    lines.append("CHECK B world=made-up PASS")
    return "\n".join(lines) + "\n"


def test_checks():
    parsed = table.parse_checks(_checks())
    check("check A count", parsed["summaries"]["A"], (2, 2))
    check("gate count", parsed["summaries"]["gate"], (8, 8))
    check("eight gate rows", len(parsed["gates"]), 8)
    failed = _checks().replace("CHECK B 1/1 PASS", "CHECK B 0/1 FAIL")
    check_raises("FAIL line refuses", lambda: table.parse_checks(failed))
    planted = _checks().replace("CHECK A 2/2 PASS", "CHECK A 2/2 PASS\nCHECK B FAIL")
    check_raises("a FAIL token anywhere", lambda: table.parse_checks(planted))


def main():
    test_classes()
    test_parser()
    test_checks()
    test_complete_and_classes()
    test_verdicts()
    print("ok all")


if __name__ == "__main__":
    main()
