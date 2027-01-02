"""Read the encounter-size output and write the page tables.

Standard library only. The files it reads are sizes.txt and checks.txt in
this folder. It writes tables.md beside them. It does not score a cell.

A line in checks.txt that contains FAIL stops the write. Fewer than 60
PASS lines stops the write. A planted cell, a comparison or a ladder that
sizes.txt does not carry stops the write. The same text comes out on every run.

The reading rules are plan.md, "What will be read". Rf is usable when its
null at .05 is not too generous. Too strict is usable. A size is enough when
Rf is usable and the nominal share at .05 is at least 800 of 1,000. The
ladder is 7, 10, 14, 20, 29. 29r is not on it. The smallest enough size is
the first that is enough, or not-by-29. An out-of-order ladder keeps every
size. A prediction that says "about" and gives no band is cannot be told.

    python3 -I experiments/tag-bench-sizes/table.py
"""

import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SIZES_TXT = HERE / "sizes.txt"
CHECKS_TXT = HERE / "checks.txt"
TABLES_MD = HERE / "tables.md"

COMPS = ("Tn", "In", "Zt", "Mp", "Rf")
BESIDE = ("Tn", "In", "Zt", "Mp")
WORLDS = ("W0", "W1")
SHARES = ("0.1", "0.2", "0.5")
LADDER_SIZES = ("7", "10", "14", "20", "29")
ALL_SIZES = LADDER_SIZES + ("29r",)
NEW_SIZES = ("10", "14", "20", "29r")
BAR = 800
WORDS = ("holds", "too-generous", "too-strict")

SHARE_LABEL = {"0.1": "one in ten", "0.2": "one in five", "0.5": "one in two"}

CELL_RE = re.compile(
    r"^CELL world=(W0|W1) size=(29r|7|10|14|20|29) gap=none how=silence "
    r"share=(0\.1|0\.2|0\.5) studies=1000 sets=200 seeds=(\d+)-(\d+) cues=([\d.]+)$"
)
COMP_RE = re.compile(
    r"^(Tn|In|Zt|Mp|Rf) null (\d+)/(\d+)\s+([\d.]+)%\s+"
    r"Wilson z=1\.96\s+([\d.]+)-\s*([\d.]+)\s+"
    r"(too-generous|holds|too-strict)\s+"
    r"nominal05 (\d+)/(\d+)\s+([\d.]+)%\s+"
    r"Wilson z=1\.96\s+([\d.]+)-\s*([\d.]+)\s+"
    r"nominal10 (\d+)/(\d+)\s+([\d.]+)%\s+"
    r"(?:honest (\d+)/(\d+)\s+([\d.]+)%\s+cut=([\d.]+)|honest=missing)$"
)
LADDER_RE = re.compile(
    r"^LADDER world=(W0|W1) share=(0\.1|0\.2|0\.5) Rf "
    r"7=(\d+)/(\d+) (usable|not-usable) (enough|not-enough) "
    r"10=(\d+)/(\d+) (usable|not-usable) (enough|not-enough) "
    r"14=(\d+)/(\d+) (usable|not-usable) (enough|not-enough) "
    r"20=(\d+)/(\d+) (usable|not-usable) (enough|not-enough) "
    r"29=(\d+)/(\d+) (usable|not-usable) (enough|not-enough) "
    r"order=(in|out) smallest=(not-by-29|7|10|14|20|29)$"
)
FAIL_RE = re.compile(r"\bFAIL\b")
PASS_RE = re.compile(r"\bPASS\b")


def usable(word):
    """Not too generous. Too strict still counts as usable."""
    if word not in WORDS:
        raise SystemExit(f"bad null word {word}")
    return word != "too-generous"


def enough(is_usable, nominal_k):
    """Usable, and at least 800 of 1,000. 799 is not enough. 800 is."""
    return bool(is_usable) and nominal_k >= BAR


def ladder_from_points(points):
    """Flags, order and smallest for the five ladder sizes, in that order.

    29r is not a ladder size. The smallest is the first enough size, including
    when a later size falls back under the bar. None enough is not-by-29.
    """
    sizes = tuple(size for size, _k, _word in points)
    if sizes != LADDER_SIZES:
        raise SystemExit(f"ladder sizes are {sizes}, not {LADDER_SIZES}")
    flags = []
    counts = []
    smallest = None
    for size, nominal_k, word in points:
        is_usable = usable(word)
        is_enough = enough(is_usable, nominal_k)
        flags.append(
            {
                "size": size,
                "nominal_k": nominal_k,
                "usable": "usable" if is_usable else "not-usable",
                "enough": "enough" if is_enough else "not-enough",
            }
        )
        counts.append(nominal_k)
        if is_enough and smallest is None:
            smallest = size
    order = "in" if all(counts[i] <= counts[i + 1] for i in range(4)) else "out"
    if smallest is None:
        smallest = "not-by-29"
    return flags, order, smallest


def intervals_overlap(left, right):
    """Closed intervals. An endpoint in common is an overlap."""
    lo_a, hi_a = left
    lo_b, hi_b = right
    if lo_a > hi_a or lo_b > hi_b:
        raise SystemExit(f"Wilson interval runs backwards: {left} {right}")
    return lo_a <= hi_b and lo_b <= hi_a


def judge_match(got, expect):
    return "right" if got == expect else "wrong"


def judge_under(counts):
    """Each named share stays under 800. 800 does not."""
    return "right" if all(k < BAR for k in counts) else "wrong"


def judge_at_or_above(counts):
    return "right" if all(k >= BAR for k in counts) else "wrong"


def judge_crossing(k14, k20):
    """The share crosses 800 between size 14 and size 20."""
    return "right" if k14 < BAR and k20 >= BAR else "wrong"


def judge_lower(later, earlier):
    """Strictly lower. An equal share is not lower."""
    return "right" if later < earlier else "wrong"


def judge_both_under(k_w0, k_w1):
    return "right" if k_w0 < BAR and k_w1 < BAR else "wrong"


def judge_nearer(k_w1, k_w0):
    """W1 sits nearer 800 than W0 does. An equal distance is not nearer."""
    return "right" if abs(k_w1 - BAR) < abs(k_w0 - BAR) else "wrong"


def judge_all(words, accept):
    return "right" if words and all(word in accept for word in words) else "wrong"


def judge_about():
    """The plan said "about" and gave no band. The count is shown beside it."""
    return "cannot be told"


def _verdict(claim, verdict, numbers):
    if verdict not in ("right", "wrong", "cannot be told"):
        raise SystemExit(f"bad verdict {verdict}")
    return {"claim": claim, "verdict": verdict, "numbers": numbers}


def _count(k, n):
    return f"{k}/{n}"


def _interval(lo, hi):
    return f"{lo}-{hi}"


def _parse_cell_header(line):
    found = CELL_RE.fullmatch(line)
    if not found:
        raise SystemExit(f"bad cell header: {line}")
    return {
        "world": found.group(1),
        "size": found.group(2),
        "share": found.group(3),
        "seeds": f"{found.group(4)}-{found.group(5)}",
        "cues": found.group(6),
        "comps": {},
    }


def _parse_comp(line):
    found = COMP_RE.fullmatch(line)
    if not found:
        raise SystemExit(f"bad comparison line: {line}")
    null_n = int(found.group(3))
    nominal_n = int(found.group(9))
    nominal10_n = int(found.group(14))
    if null_n != 2000 or nominal_n != 1000 or nominal10_n != 1000:
        raise SystemExit(f"unexpected denominator: {line}")
    honest_k = found.group(16)
    honest_n = found.group(17)
    if honest_k is None:
        honest_k = honest_n = honest_pct = cut = None
    else:
        honest_k = int(honest_k)
        honest_n = int(honest_n)
        honest_pct = found.group(18)
        cut = found.group(19)
        if honest_n != 1000:
            raise SystemExit(f"honest share is not out of 1,000: {line}")
    return {
        "comp": found.group(1),
        "null_k": int(found.group(2)),
        "null_n": null_n,
        "null_pct": found.group(4),
        "null_lo": found.group(5),
        "null_hi": found.group(6),
        "word": found.group(7),
        "nominal_k": int(found.group(8)),
        "nominal_n": nominal_n,
        "nominal_pct": found.group(10),
        "nom_lo": found.group(11),
        "nom_hi": found.group(12),
        "nominal10_k": int(found.group(13)),
        "nominal10_n": nominal10_n,
        "honest_k": honest_k,
        "honest_n": honest_n,
        "honest_pct": honest_pct,
        "cut": cut,
    }


def _parse_ladder(line):
    found = LADDER_RE.fullmatch(line)
    if not found:
        raise SystemExit(f"bad ladder line: {line}")
    sizes = {}
    group = 3
    for size in LADDER_SIZES:
        k = int(found.group(group))
        n = int(found.group(group + 1))
        if n != 1000:
            raise SystemExit(f"ladder share is not out of 1,000: {line}")
        if size in sizes:
            raise SystemExit(f"repeated ladder size: {line}")
        sizes[size] = {
            "nominal_k": k,
            "nominal_n": n,
            "usable": found.group(group + 2),
            "enough": found.group(group + 3),
        }
        group += 4
    return {
        "world": found.group(1),
        "share": found.group(2),
        "sizes": sizes,
        "order": found.group(23),
        "smallest": found.group(24),
    }


def _finish_cell(cell):
    missing = [comp for comp in COMPS if comp not in cell["comps"]]
    if missing:
        key = (cell["share"], cell["world"], cell["size"])
        raise SystemExit(f"cell {key} is missing {missing}")


def parse_sizes(text):
    """Planted cells, then the six ladders. A gap in either stops the read."""
    cells = []
    ladders = []
    current = None
    for raw in text.splitlines():
        line = raw.strip()
        if not line:
            continue
        if line.startswith("CELL "):
            if current is not None:
                _finish_cell(current)
                cells.append(current)
            current = _parse_cell_header(line)
            continue
        if line.startswith("LADDER "):
            if current is not None:
                _finish_cell(current)
                cells.append(current)
                current = None
            ladders.append(_parse_ladder(line))
            continue
        if current is None:
            raise SystemExit(f"unrecognized line: {line}")
        row = _parse_comp(line)
        if row["comp"] in current["comps"]:
            raise SystemExit(
                f"repeated {row['comp']} in "
                f"{(current['share'], current['world'], current['size'])}"
            )
        current["comps"][row["comp"]] = row
    if current is not None:
        _finish_cell(current)
        cells.append(current)
    parsed = {"cells": cells, "ladders": ladders}
    require_complete(parsed)
    _nulls_agree(parsed)
    _ladders_agree(parsed)
    return parsed


def _index_cells(parsed):
    out = {}
    for cell in parsed["cells"]:
        key = (cell["share"], cell["world"], cell["size"])
        if key in out:
            raise SystemExit(f"repeated cell {key}")
        out[key] = cell
    return out


def _index_ladders(parsed):
    out = {}
    for ladder in parsed["ladders"]:
        key = (ladder["share"], ladder["world"])
        if key in out:
            raise SystemExit(f"repeated ladder {key}")
        out[key] = ladder
    return out


def require_complete(parsed):
    cells = _index_cells(parsed)
    ladders = _index_ladders(parsed)
    expect_cells = [
        (share, world, size)
        for share in SHARES
        for world in WORLDS
        for size in ALL_SIZES
    ]
    got_cells = [
        (cell["share"], cell["world"], cell["size"]) for cell in parsed["cells"]
    ]
    if got_cells != expect_cells:
        missing = [key for key in expect_cells if key not in cells]
        raise SystemExit(f"sizes.txt cells are missing or out of order: {missing or got_cells}")
    expect_ladders = [(share, world) for share in SHARES for world in WORLDS]
    got_ladders = [(ladder["share"], ladder["world"]) for ladder in parsed["ladders"]]
    if got_ladders != expect_ladders:
        missing = [key for key in expect_ladders if key not in ladders]
        raise SystemExit(
            f"sizes.txt ladders are missing or out of order: {missing or got_ladders}"
        )


def _nulls_agree(parsed):
    """The null does not depend on the silence. A split stops the write."""
    seen = {}
    for cell in parsed["cells"]:
        for comp, row in cell["comps"].items():
            key = (cell["world"], cell["size"], comp)
            stamp = (row["null_k"], row["null_n"], row["word"], row["null_lo"], row["null_hi"])
            if key not in seen:
                seen[key] = stamp
            elif seen[key] != stamp:
                raise SystemExit(f"null split across silences at {key}")


def _ladders_agree(parsed):
    """The LADDER line has to match the Rf lines it summarizes."""
    cells = _index_cells(parsed)
    for ladder in parsed["ladders"]:
        points = []
        for size in LADDER_SIZES:
            row = cells[(ladder["share"], ladder["world"], size)]["comps"]["Rf"]
            points.append((size, row["nominal_k"], row["word"]))
        flags, order, smallest = ladder_from_points(points)
        for flag in flags:
            printed = ladder["sizes"][flag["size"]]
            if printed["nominal_k"] != flag["nominal_k"]:
                raise SystemExit(
                    f"ladder count disagrees with the cell at "
                    f"{(ladder['share'], ladder['world'], flag['size'])}"
                )
            if printed["usable"] != flag["usable"] or printed["enough"] != flag["enough"]:
                raise SystemExit(
                    f"ladder flag disagrees with the cell at "
                    f"{(ladder['share'], ladder['world'], flag['size'])}"
                )
        if ladder["order"] != order or ladder["smallest"] != smallest:
            raise SystemExit(
                f"ladder order or smallest disagrees at "
                f"{(ladder['share'], ladder['world'])}: "
                f"line {ladder['order']} {ladder['smallest']}, cells {order} {smallest}"
            )


def parse_checks(text):
    """Refuse a FAIL line, and refuse fewer than 60 PASS lines."""
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    if not lines or lines[0] != "tag-bench-sizes checks":
        raise SystemExit("checks.txt does not start with the checks header")
    for line in lines:
        if FAIL_RE.search(line):
            raise SystemExit("checks.txt has a FAIL line; tables.md was not written")
    pass_lines = [line for line in lines if PASS_RE.search(line)]
    if len(pass_lines) < 60:
        raise SystemExit(
            f"checks.txt has {len(pass_lines)} PASS lines; tables.md was not written"
        )
    check_a = [line for line in lines if line.startswith("CHECK A ")]
    check_b = [line for line in lines if line.startswith("CHECK B ")]
    if len(check_a) != 20 or len(check_b) != 40:
        raise SystemExit(
            f"checks.txt has {len(check_a)} CHECK A lines and {len(check_b)} CHECK B lines"
        )
    for line in check_a + check_b:
        if not line.endswith(" PASS"):
            raise SystemExit(f"check line is not PASS: {line}")
    known = {lines[0], *check_a, *check_b}
    for line in lines:
        if line not in known:
            raise SystemExit(f"unrecognized checks line: {line}")
    return {"pass_lines": len(pass_lines), "a": len(check_a), "b": len(check_b)}


def _cell(parsed, share, world, size):
    for cell in parsed["cells"]:
        if (cell["share"], cell["world"], cell["size"]) == (share, world, size):
            return cell
    raise SystemExit(f"missing cell {(share, world, size)}")


def _rf(parsed, share, world, size):
    return _cell(parsed, share, world, size)["comps"]["Rf"]


def _ladder(parsed, share, world):
    for ladder in parsed["ladders"]:
        if (ladder["share"], ladder["world"]) == (share, world):
            return ladder
    raise SystemExit(f"missing ladder {(share, world)}")


def _show_share(k, n):
    if k is None:
        return "missing"
    return _count(k, n)


def _wilson_pair(row):
    return (float(row["nom_lo"]), float(row["nom_hi"]))


def predictions(parsed):
    """One line per claim of the plan's predictions, paragraph by paragraph.

    Inside a paragraph a figure of the curve comes after the call it supports, so the
    order is not always the plan's. A sentence with two claims is two lines.
    """
    rows = []
    head = _ladder(parsed, "0.2", "W0")
    head_counts = [head["sizes"][size]["nominal_k"] for size in LADDER_SIZES]
    head_text = ", ".join(_count(k, 1000) for k in head_counts)
    scope = "W0, one cue in five"

    rows.append(_verdict(
        "The nominal shares of Rf rise with size, so the ladder is in order.",
        judge_match(head["order"], "in"),
        f"{scope}: {head_text}, order={head['order']}",
    ))
    rows.append(_verdict(
        "Sizes 7, 10 and 14 stay under 800 of 1,000.",
        judge_under(head_counts[:3]),
        f"{scope}: " + ", ".join(_count(k, 1000) for k in head_counts[:3]),
    ))
    rows.append(_verdict(
        "Sizes 20 and 29 are at or above 800 of 1,000.",
        judge_at_or_above(head_counts[3:]),
        f"{scope}: " + ", ".join(_count(k, 1000) for k in head_counts[3:]),
    ))
    rows.append(_verdict(
        "The smallest enough size is 20.",
        judge_match(head["smallest"], "20"),
        f"{scope}: smallest={head['smallest']}",
    ))
    rows.append(_verdict(
        "Both curves put the crossing between 14 and 20.",
        judge_crossing(head_counts[2], head_counts[3]),
        f"{scope}: 14 is {_count(head_counts[2], 1000)}, "
        f"20 is {_count(head_counts[3], 1000)}",
    ))
    size20 = _rf(parsed, "0.2", "W0", "20")
    rows.append(_verdict(
        "On the size-7 curve, size 20 is only a little above the bar, "
        "so this call can miss by one size.",
        judge_about(),
        f"{scope}: size 20 is {_count(size20['nominal_k'], 1000)}, "
        f"smallest={head['smallest']}. "
        "No band was stated, and 'can miss' is not a claim that it misses.",
    ))
    rows.append(_verdict(
        "The headline curve gives about 524, 677 and 832 of 1,000 at 10, 14 and 20.",
        judge_about(),
        f"about 524, 677, 832; came out "
        f"{_count(head_counts[1], 1000)}, {_count(head_counts[2], 1000)}, "
        f"{_count(head_counts[3], 1000)}. No band was stated.",
    ))
    rows.append(_verdict(
        "The size-7 curve gives about 512, 654 and 804 of 1,000 at 10, 14 and 20.",
        judge_about(),
        f"about 512, 654, 804; came out "
        f"{_count(head_counts[1], 1000)}, {_count(head_counts[2], 1000)}, "
        f"{_count(head_counts[3], 1000)}. No band was stated.",
    ))
    draw29 = _rf(parsed, "0.2", "W0", "29r")
    rows.append(_verdict(
        "The size-7 curve gives about 924 of 1,000 at 29 draws with replacement.",
        judge_about(),
        f"about 924; came out {_count(draw29['nominal_k'], 1000)} at 29r, {scope}. "
        "No band was stated.",
    ))

    ten_w0 = _ladder(parsed, "0.1", "W0")
    ten_w1 = _ladder(parsed, "0.1", "W1")
    k_w0_29 = ten_w0["sizes"]["29"]["nominal_k"]
    k_w1_29 = ten_w1["sizes"]["29"]["nominal_k"]
    rows.append(_verdict(
        "Not by 29 in W0.",
        judge_match(ten_w0["smallest"], "not-by-29"),
        f"one cue in ten, W0: {_count(k_w0_29, 1000)} at 29, smallest={ten_w0['smallest']}",
    ))
    rows.append(_verdict(
        "Not by 29 in W1.",
        judge_match(ten_w1["smallest"], "not-by-29"),
        f"one cue in ten, W1: {_count(k_w1_29, 1000)} at 29, smallest={ten_w1['smallest']}",
    ))
    rows.append(_verdict(
        "Half the one-in-five shift, on the headline curve, is about 400 of 1,000 "
        "at 29 encounters in W0.",
        judge_about(),
        f"about 400; came out {_count(k_w0_29, 1000)}. No band was stated.",
    ))
    rows.append(_verdict(
        "55% of that shift is about 470 of 1,000 at 29 encounters in W0.",
        judge_about(),
        f"about 470; came out {_count(k_w0_29, 1000)}. No band was stated.",
    ))
    rows.append(_verdict(
        "Half of the shift implied by the size-7 share is about 700 of 1,000 "
        "at size 29 in W1.",
        judge_about(),
        f"about 700; came out {_count(k_w1_29, 1000)}. No band was stated.",
    ))
    rows.append(_verdict(
        "55% of that shift is about 780 of 1,000 at size 29 in W1.",
        judge_about(),
        f"about 780; came out {_count(k_w1_29, 1000)}. No band was stated.",
    ))
    rows.append(_verdict(
        "Both worlds stay under 800.",
        judge_both_under(k_w0_29, k_w1_29),
        f"one cue in ten at 29: W0 {_count(k_w0_29, 1000)}, W1 {_count(k_w1_29, 1000)}",
    ))
    rows.append(_verdict(
        "W1 is the one that sits nearer the bar.",
        judge_nearer(k_w1_29, k_w0_29),
        f"one cue in ten at 29: W1 {_count(k_w1_29, 1000)} is {abs(k_w1_29 - BAR)} from 800, "
        f"W0 {_count(k_w0_29, 1000)} is {abs(k_w0_29 - BAR)} from 800",
    ))
    five_w1_29 = _rf(parsed, "0.2", "W1", "29")["nominal_k"]
    five_w0_29 = _rf(parsed, "0.2", "W0", "29")["nominal_k"]
    rows.append(_verdict(
        "Overlap of the 120 s windows makes one cue in ten a little more than half "
        "of one cue in five, not close to four fifths of it.",
        judge_about(),
        "No distance was stated, and this run does not count how many windows overlap. "
        f"At 29 the nominal shares are W0 {_count(k_w0_29, 1000)} against "
        f"{_count(five_w0_29, 1000)}, and W1 {_count(k_w1_29, 1000)} against "
        f"{_count(five_w1_29, 1000)}.",
    ))

    k29 = head_counts[4]
    k29r = draw29["nominal_k"]
    rows.append(_verdict(
        "On the headline, the 29r nominal share comes out lower than the size-29 share.",
        judge_lower(k29r, k29),
        f"{scope}: 29r {_count(k29r, 1000)}, 29 {_count(k29, 1000)}",
    ))
    row29 = _rf(parsed, "0.2", "W0", "29")
    overlap = intervals_overlap(_wilson_pair(row29), _wilson_pair(draw29))
    rows.append(_verdict(
        "The two 95% Wilson intervals overlap.",
        "right" if overlap else "wrong",
        f"{scope}: 29 is {_interval(row29['nom_lo'], row29['nom_hi'])}, "
        f"29r is {_interval(draw29['nom_lo'], draw29['nom_hi'])}",
    ))

    words = [_rf(parsed, "0.2", world, size)["word"] for world in WORLDS for size in ALL_SIZES]
    new_bits = []
    new_words = []
    for world in WORLDS:
        for size in NEW_SIZES:
            row = _rf(parsed, "0.2", world, size)
            new_words.append(row["word"])
            new_bits.append(
                f"{world}, size {size}, {_count(row['null_k'], row['null_n'])}, {row['word']}"
            )
    too_strict = [
        f"{world}, size {size}, {_count(_rf(parsed, '0.2', world, size)['null_k'], 2000)}"
        for world in WORLDS
        for size in ALL_SIZES
        if _rf(parsed, "0.2", world, size)["word"] == "too-strict"
    ]
    too_generous = [
        f"{world}, size {size}, {_count(_rf(parsed, '0.2', world, size)['null_k'], 2000)}"
        for world in WORLDS
        for size in ALL_SIZES
        if _rf(parsed, "0.2", world, size)["word"] == "too-generous"
    ]
    odd = [f"{bit}, too-generous, which is not usable" for bit in too_generous]
    odd += [f"{bit}, too-strict, which is usable" for bit in too_strict]
    rows.append(_verdict(
        "Rf stays usable at every size in both worlds, including 29r.",
        judge_all(words, ("holds", "too-strict")),
        "12 nulls. " + ("; ".join(odd) if odd else "None is too-generous, and none is too-strict."),
    ))
    rows.append(_verdict(
        "I expect every new null to hold.",
        judge_all(new_words, ("holds",)),
        "new nulls: " + "; ".join(new_bits),
    ))
    rows.append(_verdict(
        "I do not expect too strict either.",
        judge_all(new_words, ("holds", "too-generous")),
        "new nulls: " + ("; ".join(
            bit for bit in new_bits if bit.endswith("too-strict")
        ) or "none is too-strict"),
    ))

    w1 = _ladder(parsed, "0.2", "W1")
    rows.append(_verdict(
        "I expect the smallest enough size there to be 10.",
        judge_match(w1["smallest"], "10"),
        "W1, one cue in five: "
        + ", ".join(
            f"{size}={_count(w1['sizes'][size]['nominal_k'], 1000)} {w1['sizes'][size]['enough']}"
            for size in LADDER_SIZES
        )
        + f", smallest={w1['smallest']}",
    ))
    at10 = w1["sizes"]["10"]["nominal_k"]
    rows.append(_verdict(
        "The size-7 curve gives about 829 of 1,000 at 10 encounters.",
        judge_about(),
        f"W1, one cue in five: about 829; came out {_count(at10, 1000)}. No band was stated.",
    ))
    return rows


def table(headers, rows):
    lines = [
        "| " + " | ".join(headers) + " |",
        "| " + " | ".join("---" for _ in headers) + " |",
    ]
    for row in rows:
        lines.append("| " + " | ".join(str(cell) for cell in row) + " |")
    return lines


def _ladder_table(parsed, share, world):
    ladder = _ladder(parsed, share, world)
    rows = []
    for size in LADDER_SIZES:
        rf = _rf(parsed, share, world, size)
        rows.append([
            size,
            _count(rf["nominal_k"], rf["nominal_n"]),
            _interval(rf["nom_lo"], rf["nom_hi"]),
            f"{_count(rf['null_k'], rf['null_n'])} {rf['word']}",
            ladder["sizes"][size]["usable"],
            ladder["sizes"][size]["enough"],
        ])
    lines = table(
        ["Size", "Nominal at .05", "Wilson, z = 1.96", "Null at .05", "Usable", "Enough"],
        rows,
    )
    lines.append("")
    lines.append(
        f"Order: {ladder['order']}. Smallest enough size: {ladder['smallest']}."
    )
    return lines


def _honest_table(parsed, share, world):
    rows = []
    for size in ALL_SIZES:
        rf = _rf(parsed, share, world, size)
        rows.append([
            size,
            _count(rf["nominal_k"], rf["nominal_n"]),
            _show_share(rf["honest_k"], rf["honest_n"]),
            "missing" if rf["cut"] is None else rf["cut"],
        ])
    return table(["Size", "Nominal at .05", "Honest share", "Cut"], rows)


def render(checks, parsed):
    lines = [
        "Tables read from `sizes.txt` and `checks.txt`.",
        "Rf is usable at a world and a size when its null at .05 is not too generous. "
        "Too strict is usable. Too generous is not.",
        "A size is enough for a silence in a world when Rf is usable there and its "
        "nominal share at .05 is at least 800 of 1,000.",
        "The ladder is the sizes 7, 10, 14, 20 and 29, in that order. "
        "29r is not on the ladder. The smallest enough size is the first that is enough, "
        "or not-by-29 when none is. The ladder is in order when each nominal count is "
        "at least the count of the size before it. An out-of-order ladder keeps every size.",
        "Two 95% Wilson intervals overlap when they have a point in common, "
        "an endpoint included.",
        "Tn, In, Zt and Mp are printed beside Rf and are not read for the question.",
        "The verdicts apply the predictions in `plan.md` as written. "
        "Right, wrong, or cannot be told. A prediction that says about, and gives no band, "
        "is cannot be told. The named number is shown beside the count that came out.",
        "",
        "## Checks",
        "",
        "Check A is the four kept null cells, five comparisons. "
        "Check B is the eight kept planted cells, five comparisons.",
        "",
    ]
    lines.extend(table(
        ["Check", "Lines", "Result"],
        [
            ["Check A", f"{checks['a']}/{checks['a']}", "PASS"],
            ["Check B", f"{checks['b']}/{checks['b']}", "PASS"],
        ],
    ))
    lines.append("")
    lines.append(f"PASS lines: {checks['pass_lines']}.")
    lines.append("")
    lines.append("## Cells")
    lines.append("")
    lines.append(
        "Thirty-six planted cells. Each cell is 1,000 studies and 200 chance sets. "
        "The cue figure is the mean over those studies, from the cell header."
    )
    lines.append("")
    cell_rows = []
    for cell in parsed["cells"]:
        cell_rows.append([
            SHARE_LABEL[cell["share"]],
            cell["world"],
            cell["size"],
            cell["seeds"],
            cell["cues"],
        ])
    lines.extend(table(
        ["Silence", "World", "Size", "Seeds", "Cues"],
        cell_rows,
    ))
    lines.append("")
    lines.append("## Ladders of Rf")
    lines.append("")
    lines.append(
        "Nominal share at .05, with the bench's 95% Wilson limits on that count. "
        "The null is the null of that world and size. It does not depend on the silence."
    )
    for share in SHARES:
        for world in WORLDS:
            lines.append("")
            lines.append(f"### {world}, {SHARE_LABEL[share]}")
            lines.append("")
            lines.extend(_ladder_table(parsed, share, world))
    lines.append("")
    lines.append("## 29r beside 29")
    lines.append("")
    lines.append(
        "Both are Rf, nominal share at .05, same world and silence. "
        "29r draws 29 encounters with replacement. Size 29 takes each encounter once. "
        "Overlap is the two nominal 95% Wilson intervals."
    )
    lines.append("")
    pair_rows = []
    for share in SHARES:
        for world in WORLDS:
            at29 = _rf(parsed, share, world, "29")
            at29r = _rf(parsed, share, world, "29r")
            overlap = intervals_overlap(_wilson_pair(at29), _wilson_pair(at29r))
            pair_rows.append([
                SHARE_LABEL[share],
                world,
                _count(at29["nominal_k"], at29["nominal_n"]),
                _interval(at29["nom_lo"], at29["nom_hi"]),
                _count(at29r["nominal_k"], at29r["nominal_n"]),
                _interval(at29r["nom_lo"], at29r["nom_hi"]),
                "yes" if overlap else "no",
            ])
    lines.extend(table(
        ["Silence", "World", "29", "29 Wilson", "29r", "29r Wilson", "Overlap"],
        pair_rows,
    ))
    lines.append("")
    lines.append("## Is Rf usable")
    lines.append("")
    lines.append(
        "Twelve nulls, one per world and size. The three silences print the same null. "
        "Usable means the word is not too-generous."
    )
    lines.append("")
    usable_rows = []
    for world in WORLDS:
        for size in ALL_SIZES:
            rf = _rf(parsed, "0.2", world, size)
            usable_rows.append([
                world,
                size,
                _count(rf["null_k"], rf["null_n"]),
                _interval(rf["null_lo"], rf["null_hi"]),
                rf["word"],
                "usable" if usable(rf["word"]) else "not-usable",
            ])
    lines.extend(table(
        ["World", "Size", "Null at .05", "Wilson, z = 1.96", "Word", "Usable"],
        usable_rows,
    ))
    lines.append("")
    lines.append("## Nulls of the five comparisons")
    lines.append("")
    lines.append(
        "Count of 2,000 at .05, and the bench's word. "
        "The null does not depend on the silence. "
        "Tn, In, Zt and Mp are printed beside Rf and are not read for the question."
    )
    lines.append("")
    null_rows = []
    for world in WORLDS:
        for size in ALL_SIZES:
            row = [world, size]
            for comp in COMPS:
                item = _rf_comp(parsed, world, size, comp)
                row.append(f"{_count(item['null_k'], item['null_n'])} {item['word']}")
            null_rows.append(row)
    lines.extend(table(
        ["World", "Size", "Tn", "In", "Zt", "Mp", "Rf"],
        null_rows,
    ))
    lines.append("")
    lines.append("## Rf nominal and honest")
    lines.append("")
    lines.append(
        "The find rule does not read the honest share. "
        "It is printed so the nominal cut can be set beside a cut that holds 5%."
    )
    for share in SHARES:
        for world in WORLDS:
            lines.append("")
            lines.append(f"### {world}, {SHARE_LABEL[share]}")
            lines.append("")
            lines.extend(_honest_table(parsed, share, world))
    lines.append("")
    lines.append("## Printed beside, not read")
    lines.append("")
    lines.append(
        "Tn, In, Zt and Mp. Nominal share at .05 and honest share, "
        "at each size, world and silence. Not read for the question."
    )
    lines.append("")
    beside_rows = []
    for share in SHARES:
        for world in WORLDS:
            for size in ALL_SIZES:
                row = [SHARE_LABEL[share], world, size]
                cell = _cell(parsed, share, world, size)
                for comp in BESIDE:
                    item = cell["comps"][comp]
                    row.append(_count(item["nominal_k"], item["nominal_n"]))
                    row.append(_show_share(item["honest_k"], item["honest_n"]))
                beside_rows.append(row)
    lines.extend(table(
        [
            "Silence", "World", "Size",
            "Tn nominal", "Tn honest",
            "In nominal", "In honest",
            "Zt nominal", "Zt honest",
            "Mp nominal", "Mp honest",
        ],
        beside_rows,
    ))
    lines.append("")
    lines.append("## Predictions")
    lines.append("")
    lines.append(
        "Each line is one claim of the predictions in `plan.md`, paragraph by paragraph. "
        "Inside a paragraph a figure of the curve comes after the call it supports, "
        "so the order is not always the plan's, and a sentence with two claims is two lines. "
        "The headline is W0, one cue in five. "
        "One cue in ten follows. Then 29r on the headline, then the nulls, "
        "then W1 at one cue in five. "
        "One cue in two was not a prediction. "
        "A line that says about is cannot be told, because no band was stated."
    )
    lines.append("")
    verdict_rows = []
    tallies = {"right": 0, "wrong": 0, "cannot be told": 0}
    decided = predictions(parsed)
    for item in decided:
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


def _rf_comp(parsed, world, size, comp):
    """The null is the same on every silence. Read it from share 0.2."""
    return _cell(parsed, "0.2", world, size)["comps"][comp]


def render_files(checks_text, sizes_text):
    checks = parse_checks(checks_text)
    parsed = parse_sizes(sizes_text)
    text = render(checks, parsed)
    if not text.endswith("\n"):
        text += "\n"
    return text


def main():
    text = render_files(CHECKS_TXT.read_text(), SIZES_TXT.read_text())
    TABLES_MD.write_text(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
