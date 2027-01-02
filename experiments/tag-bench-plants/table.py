"""Read the planted-silence output and write the page tables.

Standard library only. The files it reads are plant.txt and checks.txt in
this folder. It writes tables.md beside them. It does not score a cell.

A line in checks.txt that contains FAIL stops the write. A planted cell or
a comparison that plant.txt does not carry stops the write. The same text
comes out on every run.

A comparison finds the silence when its honest share is at least 800 of the
1,000 planted studies. A missing honest share does not find it. Those are
the rules in plan.md, "What will be read".

    python3 -I experiments/tag-bench-plants/table.py
"""

import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PLANT_TXT = HERE / "plant.txt"
CHECKS_TXT = HERE / "checks.txt"
TABLES_MD = HERE / "tables.md"

COMPS = ("Ta", "Tn", "S2", "S20", "Ck", "In", "Me", "Mp", "Oh", "Rf", "Mr", "Zt")
WORLDS = ("W0", "W1")
SIZES = (7, 29)
GAPS = ("none", "240")
SHARES = ("0.2", "0.5")
FIND_AT = 800
CLASSES = ("thinned-lower", "thinned-higher", "overlap", "missing")

# The plan's predictions, judged as written. Oh is not given a direction.
HEADLINE = ("W0", 29, "none", "0.2")
TWIN = ("W0", 7, "none", "0.2")
EXPECT_FIND = ("Ta", "Tn", "S2", "S20", "Ck", "In", "Rf", "Zt", "Me", "Mp", "Mr")
EXPECT_FALL = EXPECT_FIND
MATCHED = ("Me", "Mp", "Mr")
BESIDE = ("Ta", "Tn", "S2", "S20", "Rf")

SHARE_LABEL = {"0.2": "one in five", "0.5": "one in two"}
GAP_LABEL = {"none": "as they are", "240": "thinned at 240 s"}

CELL_RE = re.compile(
    r"^CELL world=(W0|W1) size=(7|29) gap=(none|240) how=silence "
    r"share=(0\.2|0\.5) studies=1000 sets=200 seeds=(\d+)-(\d+) cues=([\d.]+)$"
)
COMP_RE = re.compile(
    r"^(Ta|Tn|S20|S2|Ck|In|Me|Mp|Oh|Rf|Mr|Zt) "
    r"null (\d+)/(\d+)\s+([\d.]+)%\s+"
    r"Wilson z=1\.96\s+([\d.]+)-\s*([\d.]+)\s+"
    r"(too-generous|holds|too-strict)\s+"
    r"nominal05 (\d+)/(\d+)\s+([\d.]+)%( not-a-power)?"
    r"\s+nominal10 (\d+)/(\d+)\s+([\d.]+)%\s+"
    r"(?:honest (\d+)/(\d+)\s+([\d.]+)%\s+cut=([\d.]+)\s+"
    r"Wilson z=1\.96\s+([\d.]+)-\s*([\d.]+)\s+"
    r"Wilson z=3\.29\s+([\d.]+)-\s*([\d.]+)"
    r"|honest=missing)$"
)
PAIRS_RE = re.compile(
    r"^PAIRS n=(\d+) changed=(\d+) thinned-lower=(\d+) "
    r"thinned-higher=(\d+) overlap=(\d+) missing=(\d+)$"
)
PAIR_RE = re.compile(
    r"^PAIR world=(W0|W1) size=(7|29) share=(0\.2|0\.5) "
    r"(Ta|Tn|S20|S2|Ck|In|Me|Mp|Oh|Rf|Mr|Zt) "
    r"full=(missing|\d+/1000) thin=(missing|\d+/1000) "
    r"(thinned-lower|thinned-higher|overlap|missing)$"
)
SUMMARY_RE = {
    "A": re.compile(r"^CHECK A (\d+)/(\d+) PASS$"),
    "gate": re.compile(r"^CHECK gate (\d+)/(\d+) PASS$"),
    "B": re.compile(r"^CHECK B (\d+)/(\d+) PASS$"),
}
GATE_RE = re.compile(
    r"^CHECK gate world=(W0|W1) size=(7|29) gap=(none|240) Rf "
    r"(\d+)/(\d+)\s+Wilson z=2\.734\s+([\d.]+)-\s*([\d.]+)\s+PASS$"
)
FAIL_RE = re.compile(r"\bFAIL\b")


def pair_class(full, thin):
    """Class of a thinning pair from the two z = 3.29 intervals.

    full and thin are (low, high) or None when that honest share is missing.
    An endpoint in common is an overlap. A missing side is not a change.
    """
    if full is None or thin is None:
        return "missing"
    lo_full, hi_full = full
    lo_thin, hi_thin = thin
    if lo_full > hi_full or lo_thin > hi_thin:
        raise SystemExit(f"Wilson interval runs backwards: {full} {thin}")
    if hi_thin < lo_full:
        return "thinned-lower"
    if hi_full < lo_thin:
        return "thinned-higher"
    return "overlap"


def finds(row):
    """True when the honest share is at least 800 of 1,000."""
    if row["honest_k"] is None:
        return False
    if row["honest_n"] != 1000:
        raise SystemExit(f"honest share is not out of 1,000: {row['comp']}")
    return row["honest_k"] >= FIND_AT


def drop(row):
    """Nominal share at .05 minus the honest share, in studies. None if missing."""
    if row["honest_k"] is None:
        return None
    return row["nominal05_k"] - row["honest_k"]


def show_count(k, n):
    if k is None:
        return "missing"
    return f"{k}/{n}"


def show_nominal(row):
    text = show_count(row["nominal05_k"], row["nominal05_n"])
    if row["not_a_power"]:
        text += " not-a-power"
    return text


def show_honest(row):
    text = show_count(row["honest_k"], row["honest_n"])
    if row["honest_k"] is not None and finds(row):
        text += " finds"
    return text


def show_interval(row):
    if row["wilson_329"] is None:
        return "missing"
    lo, hi = row["wilson_329_text"]
    return f"{lo}-{hi}"


def show_cut(row):
    if row["cut"] is None:
        return "missing"
    return row["cut"]


def _interval(lo, hi):
    left = float(lo)
    right = float(hi)
    if left > right:
        raise SystemExit(f"Wilson interval runs backwards: {lo}-{hi}")
    return (left, right)


def parse_checks(text):
    """Summary counts, the eight gate lines, and a refusal when a line FAILs."""
    lines = text.splitlines()
    if not lines or lines[0] != "tag-bench-plants checks":
        raise SystemExit("checks.txt does not start with the checks header")
    for line in lines:
        if FAIL_RE.search(line):
            raise SystemExit("checks.txt has a FAIL line; tables.md was not written")
    summaries = {}
    details = {"A": 0, "gate": 0, "B": 0}
    gates = []
    for line in lines[1:]:
        matched = False
        for key, pattern in SUMMARY_RE.items():
            found = pattern.fullmatch(line)
            if found:
                if key in summaries:
                    raise SystemExit(f"checks.txt repeats CHECK {key}")
                got, total = int(found.group(1)), int(found.group(2))
                if got != total:
                    raise SystemExit(f"CHECK {key} counts {got}/{total} on a PASS line")
                summaries[key] = (got, total)
                matched = True
                break
        if matched:
            continue
        if line.startswith("CHECK A world="):
            if not line.endswith(" PASS"):
                raise SystemExit(f"CHECK A line is not PASS: {line}")
            details["A"] += 1
            continue
        if line.startswith("CHECK B world="):
            if not line.endswith(" PASS"):
                raise SystemExit(f"CHECK B line is not PASS: {line}")
            details["B"] += 1
            continue
        gate = GATE_RE.fullmatch(line)
        if gate:
            details["gate"] += 1
            gates.append({
                "world": gate.group(1),
                "size": int(gate.group(2)),
                "gap": gate.group(3),
                "k": int(gate.group(4)),
                "n": int(gate.group(5)),
                "lo": gate.group(6),
                "hi": gate.group(7),
            })
            continue
        raise SystemExit(f"unrecognised checks line: {line}")
    for key in ("A", "gate", "B"):
        if key not in summaries:
            raise SystemExit(f"checks.txt has no CHECK {key} summary")
        if details[key] != summaries[key][0]:
            raise SystemExit(
                f"CHECK {key} summary says {summaries[key][0]} "
                f"and the file has {details[key]} detail lines"
            )
    if len(gates) != 8:
        raise SystemExit(f"expected 8 gate lines, got {len(gates)}")
    return {"summaries": summaries, "gates": gates}


def _comparison(match):
    comp = match.group(1)
    # Groups: 15 honest count, 16 its denominator, 17 percent, 18 cut,
    # 21-22 the z = 3.29 limits. All five are None when the share is missing.
    honest_k = match.group(15)
    if honest_k is None:
        wilson = None
        wilson_text = None
        cut = None
        honest_n = None
        honest_pct = None
        honest_k_int = None
    else:
        honest_k_int = int(honest_k)
        honest_n = int(match.group(16))
        honest_pct = match.group(17)
        cut = match.group(18)
        wilson_text = (match.group(21), match.group(22))
        wilson = _interval(match.group(21), match.group(22))
    nominal_n = int(match.group(9))
    null_n = int(match.group(3))
    if null_n != 2000 or nominal_n != 1000:
        raise SystemExit(f"{comp} has an unexpected denominator")
    if honest_n not in (None, 1000):
        raise SystemExit(f"{comp} honest share is not out of 1,000")
    return {
        "comp": comp,
        "null_k": int(match.group(2)),
        "null_n": null_n,
        "null_word": match.group(7),
        "nominal05_k": int(match.group(8)),
        "nominal05_n": nominal_n,
        "not_a_power": match.group(11) is not None,
        "honest_k": honest_k_int,
        "honest_n": honest_n,
        "honest_pct": honest_pct,
        "cut": cut,
        "wilson_329": wilson,
        "wilson_329_text": wilson_text,
    }


def parse_plant(text):
    """Cells, comparison lines and the 96 pair lines. Missing pieces raise."""
    lines = text.splitlines()
    if not lines or lines[0] != "tag-bench-plants plants":
        raise SystemExit("plant.txt does not start with the plants header")
    for line in lines:
        if FAIL_RE.search(line):
            raise SystemExit("plant.txt has a FAIL line; nothing in it is a result")
    cells = {}
    order = []
    current = None
    seen = set()
    pairs = []
    summary = None
    for line in lines[1:]:
        if line == "":
            raise SystemExit("plant.txt has a blank line")
        cell_match = CELL_RE.fullmatch(line)
        if cell_match:
            world, size, gap, share, seed0, seed1, cues = cell_match.groups()
            key = (world, int(size), gap, share)
            if key in cells:
                raise SystemExit(f"duplicate cell {key}")
            current = {
                "world": world,
                "size": int(size),
                "gap": gap,
                "share": share,
                "seeds": f"{seed0}-{seed1}",
                "cues": cues,
                "comps": {},
                "order": [],
            }
            cells[key] = current
            order.append(key)
            seen = set()
            continue
        comp_match = COMP_RE.fullmatch(line)
        if comp_match:
            if current is None:
                raise SystemExit("comparison line before a cell")
            row = _comparison(comp_match)
            if row["comp"] in seen:
                raise SystemExit(f"duplicate {row['comp']} in {order[-1]}")
            seen.add(row["comp"])
            current["comps"][row["comp"]] = row
            current["order"].append(row["comp"])
            continue
        pairs_match = PAIRS_RE.fullmatch(line)
        if pairs_match:
            if summary is not None:
                raise SystemExit("plant.txt repeats the PAIRS line")
            summary = {
                "n": int(pairs_match.group(1)),
                "changed": int(pairs_match.group(2)),
                "thinned-lower": int(pairs_match.group(3)),
                "thinned-higher": int(pairs_match.group(4)),
                "overlap": int(pairs_match.group(5)),
                "missing": int(pairs_match.group(6)),
            }
            current = None
            continue
        pair_match = PAIR_RE.fullmatch(line)
        if pair_match:
            if summary is None:
                raise SystemExit("PAIR line before the PAIRS summary")
            pairs.append({
                "world": pair_match.group(1),
                "size": int(pair_match.group(2)),
                "share": pair_match.group(3),
                "comp": pair_match.group(4),
                "full": pair_match.group(5),
                "thin": pair_match.group(6),
                "klass": pair_match.group(7),
            })
            continue
        raise SystemExit(f"unrecognised plant line: {line}")
    if summary is None:
        raise SystemExit("plant.txt has no PAIRS line")
    for key, cell in cells.items():
        missing = [comp for comp in COMPS if comp not in cell["comps"]]
        if missing:
            raise SystemExit(f"cell {key} is missing {', '.join(missing)}")
        extra = [comp for comp in cell["order"] if comp not in COMPS]
        if extra:
            raise SystemExit(f"cell {key} has an unexpected comparison")
    return {"cells": cells, "order": order, "pairs": pairs, "summary": summary}


def require_complete(plant):
    """Every planted cell and every thinning pair the plan named."""
    expected = [
        (world, size, gap, share)
        for share in SHARES
        for world in WORLDS
        for size in SIZES
        for gap in GAPS
    ]
    for key in expected:
        if key not in plant["cells"]:
            raise SystemExit(f"plant.txt is missing cell {key}")
    if len(plant["cells"]) != len(expected):
        raise SystemExit(f"expected {len(expected)} cells, got {len(plant['cells'])}")
    want_pairs = [
        (world, size, share, comp)
        for share in SHARES
        for world in WORLDS
        for size in SIZES
        for comp in COMPS
    ]
    got = [(p["world"], p["size"], p["share"], p["comp"]) for p in plant["pairs"]]
    if got != want_pairs:
        missing = [key for key in want_pairs if key not in got]
        raise SystemExit(f"plant.txt is missing pairs, first {missing[:3]}")
    _check_pairs(plant)


def _share_text(row):
    if row["honest_k"] is None:
        return "missing"
    return f"{row['honest_k']}/{row['honest_n']}"


def _check_pairs(plant):
    summary = plant["summary"]
    counts = {name: 0 for name in CLASSES}
    for pair in plant["pairs"]:
        full = plant["cells"][(pair["world"], pair["size"], "none", pair["share"])]
        thin = plant["cells"][(pair["world"], pair["size"], "240", pair["share"])]
        full_row = full["comps"][pair["comp"]]
        thin_row = thin["comps"][pair["comp"]]
        if pair["full"] != _share_text(full_row) or pair["thin"] != _share_text(thin_row):
            raise SystemExit(
                f"PAIR counts do not match the cell lines: "
                f"{pair['world']} {pair['size']} {pair['share']} {pair['comp']}"
            )
        got = pair_class(full_row["wilson_329"], thin_row["wilson_329"])
        if got != pair["klass"]:
            raise SystemExit(
                f"PAIR class {pair['klass']} does not match the z = 3.29 intervals "
                f"({got}) for {pair['world']} size {pair['size']} "
                f"share {pair['share']} {pair['comp']}"
            )
        counts[pair["klass"]] += 1
    if summary["n"] != len(plant["pairs"]):
        raise SystemExit("PAIRS n does not match the pair lines")
    for name in CLASSES:
        if counts[name] != summary[name]:
            raise SystemExit(f"PAIRS {name}={summary[name]} but the lines sum to {counts[name]}")
    changed = counts["thinned-lower"] + counts["thinned-higher"]
    if changed != summary["changed"]:
        raise SystemExit("PAIRS changed does not match thinned-lower plus thinned-higher")


def _cell(plant, key):
    try:
        return plant["cells"][key]
    except KeyError:
        raise SystemExit(f"plant.txt is missing cell {key}")


def _row(plant, world, size, gap, share, comp):
    cell = _cell(plant, (world, size, gap, share))
    try:
        return cell["comps"][comp]
    except KeyError:
        raise SystemExit(f"plant.txt is missing {comp} in {(world, size, gap, share)}")


def _verdict(claim, verdict, numbers):
    if verdict not in ("right", "wrong", "cannot be told"):
        raise SystemExit(f"bad verdict {verdict}")
    return {"claim": claim, "verdict": verdict, "numbers": numbers}


def _judge_find(row, expect):
    got = finds(row)
    numbers = show_honest(row)
    if row["honest_k"] is None:
        numbers = "missing, which does not find"
    verdict = "right" if got == expect else "wrong"
    return verdict, numbers


def _judge_fall(full_row, thin_row, pair):
    if full_row["honest_k"] is None or thin_row["honest_k"] is None:
        return "cannot be told", f"{_share_text(full_row)} to {_share_text(thin_row)}, {pair['klass']}"
    fell = thin_row["honest_k"] < full_row["honest_k"]
    numbers = (
        f"{_share_text(full_row)} to {_share_text(thin_row)}, {pair['klass']}"
    )
    return ("right" if fell else "wrong"), numbers


def _judge_lose(matched_row, beside_rows):
    matched_drop = drop(matched_row)
    beside_drops = [drop(row) for row in beside_rows]
    beside_text = ", ".join(
        f"{row['comp']} {value}" for row, value in zip(beside_rows, beside_drops)
    )
    if matched_drop is None or any(value is None for value in beside_drops):
        return "cannot be told", f"drop missing; beside {beside_text}"
    numbers = f"drop {matched_drop}; beside {beside_text}"
    return ("right" if matched_drop > max(beside_drops) else "wrong"), numbers


def _judge_below(row):
    if row["honest_k"] is None:
        return "cannot be told", "honest share missing"
    below = row["honest_k"] < row["nominal05_k"]
    numbers = (
        f"nominal {row['nominal05_k']}/{row['nominal05_n']}, "
        f"honest {row['honest_k']}/{row['honest_n']}"
    )
    return ("right" if below else "wrong"), numbers


def predictions(plant):
    """One line per prediction in plan.md, with the count that decides it."""
    rows = []
    # The plan names the finders in this order, then Oh.
    for comp in EXPECT_FIND:
        row = _row(plant, *HEADLINE, comp)
        verdict, numbers = _judge_find(row, True)
        rows.append(_verdict(f"{comp} finds the silence in the headline cell", verdict, numbers))
    oh = _row(plant, *HEADLINE, "Oh")
    verdict, numbers = _judge_find(oh, False)
    rows.append(_verdict("Oh does not find the silence in the headline cell", verdict, numbers))
    for comp in COMPS:
        row = _row(plant, *TWIN, comp)
        verdict, numbers = _judge_find(row, False)
        rows.append(_verdict(
            f"{comp} does not find the silence in the 7-encounter twin", verdict, numbers,
        ))
    pair_index = {
        (p["world"], p["size"], p["share"], p["comp"]): p for p in plant["pairs"]
    }
    for key, label in ((HEADLINE, "the headline cell"), (TWIN, "the twin")):
        world, size, gap, share = key
        for comp in EXPECT_FALL:
            full_row = _row(plant, world, size, "none", share, comp)
            thin_row = _row(plant, world, size, "240", share, comp)
            pair = pair_index[(world, size, share, comp)]
            verdict, numbers = _judge_fall(full_row, thin_row, pair)
            claim = (
                f"On {label}, the honest share of {comp} falls "
                f"when the cues are thinned at 240 s"
            )
            rows.append(_verdict(claim, verdict, numbers))
    lower_7 = 0
    lower_29 = 0
    for comp in COMPS:
        for size, bucket in ((7, "seven"), (29, "twenty")):
            pair = pair_index[("W0", size, "0.2", comp)]
            if pair["klass"] == "thinned-lower":
                if size == 7:
                    lower_7 += 1
                else:
                    lower_29 += 1
    separate = "right" if lower_7 > lower_29 else "wrong"
    rows.append(_verdict(
        "More of the twelve size-7 pairs separate, thinned-lower, "
        "than of the twelve size-29 pairs",
        separate,
        f"W0, one cue in five: {lower_7} of 12 at 7 encounters, "
        f"{lower_29} of 12 at 29 encounters",
    ))
    for key, label in ((HEADLINE, "the headline cell"), (TWIN, "the twin")):
        world, size, gap, share = key
        beside_rows = [_row(plant, world, size, gap, share, comp) for comp in BESIDE]
        for comp in MATCHED:
            matched_row = _row(plant, world, size, gap, share, comp)
            verdict, numbers = _judge_lose(matched_row, beside_rows)
            claim = (
                f"In {label}, {comp} loses more, nominal at .05 minus honest, "
                f"than Ta, Tn, S2, S20 and Rf"
            )
            rows.append(_verdict(claim, verdict, numbers))
    for key, label in ((HEADLINE, "the headline cell"), (TWIN, "the twin")):
        world, size, gap, share = key
        row = _row(plant, world, size, gap, share, "Mp")
        verdict, numbers = _judge_below(row)
        claim = f"In {label}, Mp's honest share lies below its nominal share at .05"
        rows.append(_verdict(claim, verdict, numbers))
    return rows


def table(headers, rows):
    lines = [
        "| " + " | ".join(headers) + " |",
        "| " + " | ".join("---" for _ in headers) + " |",
    ]
    for row in rows:
        lines.append("| " + " | ".join(row) + " |")
    return lines


def _column_keys():
    keys = []
    for world in WORLDS:
        for size in SIZES:
            for gap in GAPS:
                keys.append((world, size, gap))
    return keys


def _column_headers():
    headers = []
    for world, size, gap in _column_keys():
        headers.append(f"{world}, {size}, {GAP_LABEL[gap]}")
    return headers


def _class_counts(pairs):
    counts = {name: 0 for name in CLASSES}
    for pair in pairs:
        counts[pair["klass"]] += 1
    return counts


def render(checks, plant):
    """The tables, in a fixed order. No clock and no path."""
    lines = [
        "Tables read from `plant.txt` and `checks.txt`.",
        "A comparison finds the silence when its honest share is at least 800 of the 1,000 planted studies. A missing honest share does not find it.",
        "The mark `not-a-power` is on a nominal share at .05 whose null has its lower 95% Wilson limit above 5%. That nominal share is not a power. The honest share of the same line is what the find rule reads.",
        "A thinning pair is the cues as they are against the cues thinned at 240 s. The class is printed in `plant.txt` from the Wilson intervals at z = 3.29. An endpoint in common is an overlap. A missing honest share on either side is missing, and it is not a change.",
        "The verdicts apply the predictions in `plan.md` as written. Right, wrong, or cannot be told.",
        "",
        "## Checks",
        "",
    ]
    labels = {"A": "Check A", "gate": "Gate", "B": "Check B"}
    check_rows = []
    for key in ("A", "gate", "B"):
        got, total = checks["summaries"][key]
        check_rows.append([labels[key], f"{got}/{total}", "PASS"])
    lines.extend(table(["Check", "Lines", "Result"], check_rows))
    lines.append("")
    lines.append("The gate is the eight nearer-side rates of `Rf` at .05, Wilson interval at z = 2.734.")
    lines.append("")
    gate_rows = []
    for gate in checks["gates"]:
        gate_rows.append([
            gate["world"],
            str(gate["size"]),
            GAP_LABEL[gate["gap"]],
            f"{gate['k']}/{gate['n']}",
            f"{gate['lo']}-{gate['hi']}",
            "PASS",
        ])
    lines.extend(table(
        ["World", "Size", "Cue list", "Rf at .05", "Wilson, z = 2.734", "Gate"],
        gate_rows,
    ))
    lines.append("")

    lines.append("## Cells")
    lines.append("")
    lines.append("Sixteen planted cells. Each cell is 1,000 studies. The cue figure is the mean over those studies, from the cell header.")
    lines.append("")
    cell_rows = []
    for share in SHARES:
        for world in WORLDS:
            for size in SIZES:
                for gap in GAPS:
                    cell = plant["cells"][(world, size, gap, share)]
                    cell_rows.append([
                        SHARE_LABEL[share],
                        world,
                        str(size),
                        GAP_LABEL[gap],
                        cell["seeds"],
                        cell["cues"],
                    ])
    lines.extend(table(
        ["Silence", "World", "Size", "Cue list", "Seeds", "Cues"],
        cell_rows,
    ))
    lines.append("")

    lines.append("## Headline cell and its 7-encounter twin")
    lines.append("")
    lines.append("W0, one cue in five, cues as they are. The headline cell is 29 encounters. The twin is 7.")
    lines.append("")
    for key, title in (
        (HEADLINE, "### Headline cell, W0, 29 encounters"),
        (TWIN, "### Twin, W0, 7 encounters"),
    ):
        lines.append(title)
        lines.append("")
        world, size, gap, share = key
        body = []
        for comp in COMPS:
            row = _row(plant, world, size, gap, share, comp)
            body.append([
                comp,
                f"{row['null_k']}/{row['null_n']} {row['null_word']}",
                show_nominal(row),
                show_honest(row),
                show_cut(row),
                "yes" if finds(row) else "no",
            ])
        lines.extend(table(
            ["Comparison", "Null at .05", "Nominal at .05", "Honest share", "Cut", "Finds"],
            body,
        ))
        lines.append("")

    lines.append("## Honest share in every cell")
    lines.append("")
    lines.append("One table per silence. A cell that finds the silence is marked. `missing` does not find it.")
    lines.append("")
    for share in SHARES:
        lines.append(f"### {SHARE_LABEL[share].capitalize()}")
        lines.append("")
        body = []
        found_counts = [0] * len(_column_keys())
        for comp in COMPS:
            row_cells = [comp]
            for index, (world, size, gap) in enumerate(_column_keys()):
                row = _row(plant, world, size, gap, share, comp)
                row_cells.append(show_honest(row))
                if finds(row):
                    found_counts[index] += 1
            body.append(row_cells)
        body.append(["Finds of 12"] + [str(count) for count in found_counts])
        lines.extend(table(["Comparison"] + _column_headers(), body))
        lines.append("")

    lines.append("## How many of the twelve find the silence")
    lines.append("")
    found_rows = []
    for share in SHARES:
        for world in WORLDS:
            for size in SIZES:
                for gap in GAPS:
                    count = sum(
                        1 for comp in COMPS
                        if finds(_row(plant, world, size, gap, share, comp))
                    )
                    found_rows.append([
                        SHARE_LABEL[share],
                        world,
                        str(size),
                        GAP_LABEL[gap],
                        f"{count}/12",
                    ])
    lines.extend(table(
        ["Silence", "World", "Size", "Cue list", "Find the silence"],
        found_rows,
    ))
    lines.append("")

    lines.append("## Thinning pairs")
    lines.append("")
    lines.append("Ninety-six pairs. Twelve comparisons, two worlds, two sizes, two silences. The intervals are the Wilson intervals of the honest shares at z = 3.29, as printed.")
    lines.append("")
    pair_rows = []
    for pair in plant["pairs"]:
        full_row = _row(plant, pair["world"], pair["size"], "none", pair["share"], pair["comp"])
        thin_row = _row(plant, pair["world"], pair["size"], "240", pair["share"], pair["comp"])
        pair_rows.append([
            pair["world"],
            str(pair["size"]),
            SHARE_LABEL[pair["share"]],
            pair["comp"],
            show_count(full_row["honest_k"], full_row["honest_n"]),
            show_interval(full_row),
            show_count(thin_row["honest_k"], thin_row["honest_n"]),
            show_interval(thin_row),
            pair["klass"],
        ])
    lines.extend(table(
        [
            "World", "Size", "Silence", "Comparison",
            "Honest, as they are", "Wilson z = 3.29",
            "Honest, thinned", "Wilson z = 3.29", "Class",
        ],
        pair_rows,
    ))
    lines.append("")
    lines.append("### Totals by class")
    lines.append("")
    summary = plant["summary"]
    class_rows = [[name, str(summary[name])] for name in CLASSES]
    class_rows.append(["pairs", str(summary["n"])])
    lines.extend(table(["Class", "Pairs"], class_rows))
    lines.append("")
    lines.append("### Totals by size")
    lines.append("")
    size_rows = []
    for size in SIZES:
        chosen = [pair for pair in plant["pairs"] if pair["size"] == size]
        counts = _class_counts(chosen)
        size_rows.append(
            [str(size)] + [str(counts[name]) for name in CLASSES] + [str(len(chosen))]
        )
    lines.extend(table(
        ["Size", "thinned-lower", "thinned-higher", "overlap", "missing", "Pairs"],
        size_rows,
    ))
    lines.append("")
    lines.append("### Totals by size and silence")
    lines.append("")
    split_rows = []
    for size in SIZES:
        for share in SHARES:
            chosen = [
                pair for pair in plant["pairs"]
                if pair["size"] == size and pair["share"] == share
            ]
            counts = _class_counts(chosen)
            split_rows.append(
                [str(size), SHARE_LABEL[share]]
                + [str(counts[name]) for name in CLASSES]
                + [str(len(chosen))]
            )
    lines.extend(table(
        ["Size", "Silence", "thinned-lower", "thinned-higher", "overlap", "missing", "Pairs"],
        split_rows,
    ))
    lines.append("")
    lines.append("### Totals by world, size and silence")
    lines.append("")
    world_rows = []
    for world in WORLDS:
        for size in SIZES:
            for share in SHARES:
                chosen = [
                    pair for pair in plant["pairs"]
                    if pair["world"] == world and pair["size"] == size and pair["share"] == share
                ]
                counts = _class_counts(chosen)
                world_rows.append(
                    [world, str(size), SHARE_LABEL[share]]
                    + [str(counts[name]) for name in CLASSES]
                    + [str(len(chosen))]
                )
    lines.extend(table(
        ["World", "Size", "Silence", "thinned-lower", "thinned-higher", "overlap", "missing", "Pairs"],
        world_rows,
    ))
    lines.append("")

    lines.append("## Nominal minus honest")
    lines.append("")
    lines.append(
        "Studies out of 1,000. The drop is the nominal share at .05 minus the honest share. "
        "`Me`, `Mp` and `Mr` sit beside `Ta`, `Tn`, `S2`, `S20` and `Rf`, "
        "in the headline cell and in the twin."
    )
    lines.append("")
    drop_rows = []
    for comp in MATCHED + BESIDE:
        cells = []
        for key in (HEADLINE, TWIN):
            world, size, gap, share = key
            row = _row(plant, world, size, gap, share, comp)
            value = drop(row)
            cells.append(show_nominal(row))
            cells.append(show_count(row["honest_k"], row["honest_n"]))
            cells.append("missing" if value is None else str(value))
        drop_rows.append([comp] + cells)
    lines.extend(table(
        [
            "Comparison",
            "Headline nominal", "Headline honest", "Headline drop",
            "Twin nominal", "Twin honest", "Twin drop",
        ],
        drop_rows,
    ))
    lines.append("")

    lines.append("## Predictions")
    lines.append("")
    lines.append("Each line is one prediction from `plan.md`. The plan gave `Oh` no direction under thinning, so `Oh` has no fall line.")
    lines.append("")
    verdict_rows = []
    tallies = {"right": 0, "wrong": 0, "cannot be told": 0}
    for item in predictions(plant):
        tallies[item["verdict"]] += 1
        verdict_rows.append([item["claim"], item["verdict"], item["numbers"]])
    lines.append(
        f"{tallies['right']} right, {tallies['wrong']} wrong, "
        f"{tallies['cannot be told']} cannot be told, {len(verdict_rows)} predictions."
    )
    lines.append("")
    lines.extend(table(["Prediction", "Verdict", "Numbers"], verdict_rows))
    lines.append("")
    return "\n".join(lines)


def render_files(checks_text, plant_text):
    checks = parse_checks(checks_text)
    plant = parse_plant(plant_text)
    require_complete(plant)
    text = render(checks, plant)
    if not text.endswith("\n"):
        text += "\n"
    return text


def main():
    text = render_files(CHECKS_TXT.read_text(), PLANT_TXT.read_text())
    TABLES_MD.write_text(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
