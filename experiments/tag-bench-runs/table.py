"""Read the null-cell output and write the page tables.

Standard library only. The files it reads are output.txt and checks.txt in
this folder. It writes tables.md beside them.

The outcome words holds, stays, middle and other are the rule in plan.md,
"What would count as which reading". A count from 81 to 119 holds. A count
outside that, inside the plan's stay window for that comparison and cell,
stays. A count of 120 or more that does neither is middle. Anything else is
other. Where a stay window overlaps 81 to 119, a count inside 81 to 119 is a
hold. Mr and Zt have no published share, so stays cannot apply to them.

The predictions are the nearer-side count, except Zb and Zt, which have one
count. The stay windows are copied from the plan.

    python3 -I experiments/tag-bench-runs/table.py
"""

import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT_TXT = HERE / "output.txt"
CHECKS_TXT = HERE / "checks.txt"
TABLES_MD = HERE / "tables.md"

ONE = ("Zb", "Zf", "Zs", "Zt")
BANDS = ("Ta", "Tn", "S2", "S20", "Ck", "In", "Me", "Mp", "Oh", "Rf", "Mr")
ORDER = ONE + BANDS
CELLS = (("W0", "7"), ("W0", "29"), ("W1", "7"), ("W1", "29"))
LISTS = (
    ("none", "as they are"),
    ("240", "thinned at 240 s"),
    ("120", "thinned at 120 s"),
)
LIST_LABEL = dict(LISTS)

# Inclusive. Copied from the plan's stay table. Keyed by comparison, world, size.
STAY = {
    "Me": {("W0", "7"): (239, 297), ("W0", "29"): (241, 299), ("W1", "7"): (254, 314), ("W1", "29"): (232, 290)},
    "Mp": {("W0", "7"): (143, 191), ("W0", "29"): (147, 195), ("W1", "7"): (219, 275), ("W1", "29"): (208, 264)},
    "Oh": {("W0", "7"): (164, 214), ("W0", "29"): (186, 240), ("W1", "7"): (129, 175), ("W1", "29"): (114, 156)},
    "In": {("W0", "7"): (100, 140), ("W0", "29"): (94, 134), ("W1", "7"): (146, 194), ("W1", "29"): (303, 367)},
    "Zb": {("W0", "7"): (258, 318), ("W0", "29"): (127, 173), ("W1", "7"): (244, 304), ("W1", "29"): (102, 144)},
}

# (comparison, gap or None for the cues as they are) -> four predicted words,
# in the order W0 7, W0 29, W1 7, W1 29.
PREDICT = [
    ("Mr", "none", ("holds", "holds", "holds", "holds")),
    ("Zt", "none", ("holds", "holds", "holds", "holds")),
    ("Zb", "none", ("stays", "stays", "stays", "stays")),
    ("Me", "240", ("holds", "holds", "holds", "holds")),
    ("Mp", "240", ("holds", "holds", "holds", "holds")),
    ("Oh", "240", ("middle", "middle", "holds", "holds")),
    ("In", "240", ("stays", "holds", "stays", "stays")),
    ("Mr", "240", ("holds", "holds", "holds", "holds")),
    ("Zt", "240", ("holds", "holds", "holds", "holds")),
    ("Zb", "240", ("stays", "stays", "stays", "stays")),
    ("Me", "120", ("middle", "middle", "middle", "middle")),
    ("Mp", "120", ("middle", "middle", "middle", "middle")),
    ("Oh", "120", ("middle", "middle", "holds", "holds")),
    ("In", "120", ("stays", "holds", "stays", "stays")),
    ("Mr", "120", ("holds", "holds", "holds", "holds")),
    ("Zt", "120", ("holds", "holds", "holds", "holds")),
    ("Zb", "120", ("stays", "stays", "stays", "stays")),
]

# Cue-list headers, as printed. The plan gave every figure of the lists as they are and thinned at 240,
# and the cues kept at 120. The other three figures of the 120 rows (runs at 240, crossings, cues Mr
# keeps) were read from output.txt after the run: for them this is a guard against a changed file,
# not a prediction.
EXPECT_CELL = {
    ("W0", "7", "none"): ("1226.0", "196.9", "30.4", "1223.4"),
    ("W0", "29", "none"): ("5091.1", "812.9", "126.1", "5079.1"),
    ("W1", "7", "none"): ("1414.1", "206.7", "0.0", "1412.0"),
    ("W1", "29", "none"): ("5846.6", "856.8", "0.0", "5837.3"),
    ("W0", "7", "240"): ("196.9", "196.9", "0.0", "196.9"),
    ("W0", "29", "240"): ("812.9", "812.9", "0.0", "812.9"),
    ("W1", "7", "240"): ("206.7", "206.7", "0.0", "206.7"),
    ("W1", "29", "240"): ("856.8", "856.8", "0.0", "856.8"),
    ("W0", "7", "120"): ("337.7", "262.3", "7.5", "337.7"),
    ("W0", "29", "120"): ("1396.2", "1084.3", "31.0", "1396.0"),
    ("W1", "7", "120"): ("356.4", "267.1", "0.0", "356.3"),
    ("W1", "29", "120"): ("1470.3", "1104.7", "0.0", "1470.1"),
}
EXPECT_GAPS = {
    "W0": ("1148", "199818", "65.0", "72.91", "84.45", "86"),
    "W1": ("1148", "231369", "53.0", "75.30", "85.84", "94"),
}

RATE_RE = re.compile(
    r"(\d+)/(\d+)\s+([\d.]+)%\s+Wilson\s+([\d.]+)-\s*([\d.]+)\s+"
    r"(holds|too-generous|too-strict)"
)
CELL_RE = re.compile(
    r"CELL world=(W0|W1) size=(7|29) gap=(none|240|120) how=- share=- "
    r"studies=2000 sets=200 seeds=\S+ "
    r"cues=([\d.]+) runs240=([\d.]+) cross=([\d.]+) mr_cues=([\d.]+)"
)
ZB_RE = re.compile(
    r"Zb-read score=(buzz|click) size=(7|29) (\d+)/(\d+)\s+"
    r"Wilson z=1\.96\s+([\d.]+)-\s*([\d.]+)\s+ref=([\d.]+)%\s+"
    r"(holds-reference|above-reference|below-reference)"
)
GAPS_RE = re.compile(
    r"COUNT gaps world=(W0|W1) pairs=(\d+) gaps=(\d+) median=([\d.]+) "
    r"le120=([\d.]+) le240=([\d.]+) zeros=(\d+)"
)
ZT_RE = re.compile(
    r"CHECK Zt n=(7|29) (\d+)/(\d+)\s+([\d.]+)% Wilson z=3\.29\s+"
    r"([\d.]+)-\s*([\d.]+) (holds|too-generous|too-strict) target=5% (PASS|FAIL)"
)
REF_RE = re.compile(
    r"REF boot n=(7|29) (\d+)/(\d+)\s+([\d.]+)% Wilson z=1\.96\s+"
    r"([\d.]+)-\s*([\d.]+)\s+first=(\d+)/(\d+)"
)
RF_RE = re.compile(
    r"CHECK Rf world=(W0|W1) size=(7|29) gap=(240|120) (plan|rank) "
    r"(\d+)/(\d+)\s+([\d.]+)% Wilson\s+([\d.]+)-\s*([\d.]+) "
    r"(holds|too-generous|too-strict) (PASS|FAIL)"
)


def bench_word(k):
    """The plan's window on 2,000 studies. 81 to 119 holds."""
    if k >= 120:
        return "too-generous"
    if k <= 80:
        return "too-strict"
    return "holds"


def outcome_word(comp, world, size, k):
    if 81 <= k <= 119:
        return "holds"
    window = STAY.get(comp, {}).get((world, size))
    if window is not None and window[0] <= k <= window[1]:
        return "stays"
    if k >= 120:
        return "middle"
    return "other"


def parse_rate(match):
    k = int(match.group(1))
    n = int(match.group(2))
    word = match.group(6)
    if n != 2000:
        raise SystemExit(f"expected 2,000 studies, got {match.group(0)}")
    if word != bench_word(k):
        raise SystemExit(f"word {word} does not match {k}/2000")
    return {
        "k": k,
        "n": n,
        "pct": match.group(3),
        "lo": match.group(4),
        "hi": match.group(5),
        "word": word,
    }


def show_rate(rate):
    return f"{rate['k']}/{rate['n']} {rate['pct']}% {rate['word']}"


def parse_output(text):
    cells = {}
    reads = {}
    gaps = {}
    listeners = 0
    current = None
    score = None
    for line in text.splitlines():
        if line.startswith("COUNT listener "):
            listeners += 1
            continue
        gaps_match = GAPS_RE.fullmatch(line)
        if gaps_match:
            gaps[gaps_match.group(1)] = gaps_match.groups()[1:]
            continue
        cell_match = CELL_RE.fullmatch(line)
        if cell_match:
            world, size, gap, cues, runs, cross, mr = cell_match.groups()
            current = (world, size, gap)
            cells[current] = {
                "cues": cues,
                "runs": runs,
                "cross": cross,
                "mr": mr,
                "scores": {},
            }
            score = None
            continue
        if line.startswith("SCORE "):
            if current is None:
                raise SystemExit("SCORE before CELL")
            score = line.split()[1]
            if score not in ("buzz", "click"):
                raise SystemExit(f"unknown score {score}")
            cells[current]["scores"][score] = {}
            continue
        zb_match = ZB_RE.fullmatch(line)
        if zb_match:
            if current is None or score is None:
                raise SystemExit("Zb-read outside a score")
            got_score, got_size, k, n, lo, hi, ref, placed = zb_match.groups()
            if got_score != score or got_size != current[1] or int(n) != 2000:
                raise SystemExit(f"Zb-read does not match its cell: {line}")
            reads[(current[0], current[1], current[2], score)] = {
                "k": int(k),
                "n": int(n),
                "lo": lo,
                "hi": hi,
                "ref": ref,
                "placed": placed,
            }
            continue
        if score is None or not line or line.startswith("tag-bench-runs"):
            continue
        comp = line.split()[0]
        if comp not in ORDER:
            raise SystemExit(f"unknown comparison line: {line}")
        rates = list(RATE_RE.finditer(line))
        mean_match = re.search(r"mean=([+-][\d.]+)", line)
        if mean_match is None:
            raise SystemExit(f"no mean: {line}")
        if comp in ONE:
            if len(rates) < 1:
                raise SystemExit(f"no rate: {line}")
            plan = parse_rate(rates[0])
            rank = None
        else:
            if "|" not in line or len(rates) < 2:
                raise SystemExit(f"band line is short: {line}")
            plan = parse_rate(rates[0])
            # The nearer-side p <= .05 is the first rate after the bar.
            bar = line.index("|")
            rank_match = None
            for match in rates:
                if match.start() > bar:
                    rank_match = match
                    break
            if rank_match is None:
                raise SystemExit(f"no nearer-side rate: {line}")
            rank = parse_rate(rank_match)
        cells[current]["scores"][score][comp] = {
            "plan": plan,
            "rank": rank,
            "mean": mean_match.group(1),
        }
    return {"cells": cells, "reads": reads, "gaps": gaps, "listeners": listeners}


def parse_checks(text):
    zt = {}
    ref = {}
    rf = []
    reproduce = None
    reproduce_rows = 0
    rf_summary = None
    stop = None
    for line in text.splitlines():
        zt_match = ZT_RE.fullmatch(line)
        if zt_match:
            n, k, total, pct, lo, hi, word, flag = zt_match.groups()
            zt[n] = {
                "k": int(k),
                "n": int(total),
                "pct": pct,
                "lo": lo,
                "hi": hi,
                "word": word,
                "flag": flag,
            }
            continue
        ref_match = REF_RE.fullmatch(line)
        if ref_match:
            n, k, total, pct, lo, hi, first_k, first_n = ref_match.groups()
            ref[n] = {
                "k": int(k),
                "n": int(total),
                "pct": pct,
                "lo": lo,
                "hi": hi,
                "first_k": int(first_k),
                "first_n": int(first_n),
            }
            continue
        if line.startswith("CHECK reproduce "):
            if line.startswith("CHECK reproduce world="):
                reproduce_rows += 1
                if not line.endswith(" PASS"):
                    raise SystemExit(f"published cell did not pass: {line}")
            else:
                reproduce = line
            continue
        rf_match = RF_RE.fullmatch(line)
        if rf_match:
            rf.append(rf_match.groups())
            continue
        if line.startswith("CHECK Rf "):
            rf_summary = line
            continue
        if line.startswith("STOP "):
            stop = line
    return {
        "zt": zt,
        "ref": ref,
        "rf": rf,
        "reproduce": reproduce,
        "reproduce_rows": reproduce_rows,
        "rf_summary": rf_summary,
        "stop": stop,
    }


def require(condition, message):
    if not condition:
        raise SystemExit(message)


def validate(data, checks):
    require(data["listeners"] == 58, f"listener lines {data['listeners']}")
    require(data["gaps"] == EXPECT_GAPS, f"gap lines {data['gaps']}")
    require(set(data["cells"]) == set(EXPECT_CELL), "cell set")
    for key, expected in EXPECT_CELL.items():
        cell = data["cells"][key]
        got = (cell["cues"], cell["runs"], cell["cross"], cell["mr"])
        require(got == expected, f"header {key}: {got}")
        require("buzz" in cell["scores"], f"no buzz in {key}")
        require(set(cell["scores"]["buzz"]) == set(ORDER), f"buzz comps {key}")
        world, size, gap = key
        if world == "W0":
            require("click" in cell["scores"], f"no click in {key}")
            require(set(cell["scores"]["click"]) == set(ORDER), f"click comps {key}")
        else:
            require("click" not in cell["scores"], f"W1 click was printed in {key}")
        for score in cell["scores"]:
            read = data["reads"].get((world, size, gap, score))
            require(read is not None, f"no Zb-read for {key} {score}")
            zb = cell["scores"][score]["Zb"]["plan"]
            require(read["k"] == zb["k"], f"Zb-read count {key} {score}")
            require(read["lo"] == zb["lo"] and read["hi"] == zb["hi"], f"Zb-read interval {key}")

    require(set(checks["zt"]) == {"7", "29"}, "Zt checks")
    for n, row in checks["zt"].items():
        require(row["n"] == 10000 and row["flag"] == "PASS" and row["word"] == "holds", f"Zt {n}")
    require(set(checks["ref"]) == {"7", "29"}, "reference lines")
    require(checks["ref"]["7"]["k"] == 12861 and checks["ref"]["7"]["n"] == 100000, "ref 7")
    require(checks["ref"]["29"]["k"] == 6621 and checks["ref"]["29"]["n"] == 100000, "ref 29")
    require(checks["ref"]["7"]["first_k"] == 1348 and checks["ref"]["7"]["first_n"] == 10000, "first 7")
    require(checks["ref"]["29"]["first_k"] == 668 and checks["ref"]["29"]["first_n"] == 10000, "first 29")
    for n, row in checks["ref"].items():
        printed = f"{100.0 * row['k'] / row['n']:.4f}"
        for key, read in data["reads"].items():
            if key[1] == n:
                require(read["ref"] == printed, f"ref {printed} vs {read['ref']} at {key}")
    require(checks["reproduce"] == "CHECK reproduce 104/104 PASS", checks["reproduce"])
    require(checks["reproduce_rows"] == 104, f"reproduce rows {checks['reproduce_rows']}")
    require(len(checks["rf"]) == 16, f"Rf lines {len(checks['rf'])}")
    fails = [row for row in checks["rf"] if row[-1] == "FAIL"]
    require(len(fails) == 1, f"Rf failures {fails}")
    require(
        fails[0][:4] == ("W1", "29", "120", "plan") and fails[0][4] == "79",
        f"unexpected Rf failure {fails[0]}",
    )
    require(checks["rf_summary"] == "CHECK Rf 16 FAIL", checks["rf_summary"])
    require(
        checks["stop"] == "STOP Rf after thinning did not hold; plants were not run",
        checks["stop"],
    )


def table(headers, rows):
    lines = [
        "| " + " | ".join(headers) + " |",
        "| " + " | ".join("---" for _ in headers) + " |",
    ]
    for row in rows:
        lines.append("| " + " | ".join(row) + " |")
    return lines


def rate_grid(data, score, worlds, which, comps):
    """which is 'plan' or 'rank'."""
    blocks = []
    for gap, label in LISTS:
        rows = []
        for comp in comps:
            row = [comp]
            for world, size in worlds:
                block = data["cells"][(world, size, gap)]["scores"][score][comp]
                rate = block[which]
                row.append(show_rate(rate))
            rows.append(row)
        headers = ["Comparison"] + [f"{world}, {size}" for world, size in worlds]
        blocks.append(f"#### {label}")
        blocks.append("")
        blocks.extend(table(headers, rows))
        blocks.append("")
    return blocks


def render(data, checks):
    lines = [
        "Tables read from `output.txt` and `checks.txt`.",
        "Found means p ≤ .05. Each cell is the count out of 2,000 studies, the printed percent, and the bench's word.",
        "A reading against zero has one count. A band has the plan's count and the nearer-side count.",
        "The outcome column applies the plan's rule. It is not a second bench word.",
        "`Mr` and `Zt` have no published share, so stays cannot apply to them. A count of 120 or more is then middle, and a count of 80 or fewer is other.",
        "",
        "## Checks",
        "",
    ]
    zt_rows = []
    for n in ("7", "29"):
        row = checks["zt"][n]
        zt_rows.append([
            n,
            f"{row['k']}/{row['n']}",
            f"{row['pct']}%",
            f"{row['lo']}-{row['hi']}",
            row["word"],
            row["flag"],
        ])
    lines.extend(table(
        ["Units", "Found", "Percent", "Wilson, z = 3.29", "Word", "Check"],
        zt_rows,
    ))
    lines.append("")
    ref_rows = []
    for n in ("7", "29"):
        row = checks["ref"][n]
        ref_rows.append([
            n,
            f"{row['k']}/{row['n']}",
            f"{row['pct']}%",
            f"{row['lo']}-{row['hi']}",
            f"{row['first_k']}/{row['first_n']}",
        ])
    lines.extend(table(
        ["Units", "Reference", "Percent", "Wilson, z = 1.96", "First run"],
        ref_rows,
    ))
    lines.append("")
    lines.append(f"Published cells: {checks['reproduce']}. Detail lines: {checks['reproduce_rows']}.")
    lines.append("")
    lines.append(f"Fresh stranger after thinning: `{checks['rf_summary']}`.")
    lines.append("")
    rf_rows = []
    for world, size, gap, count, k, n, pct, lo, hi, word, flag in checks["rf"]:
        rf_rows.append([
            world,
            size,
            gap,
            "plan's count" if count == "plan" else "nearer side",
            f"{k}/{n}",
            f"{pct}%",
            f"{lo}-{hi}",
            word,
            flag,
        ])
    lines.extend(table(
        ["World", "Size", "Gap", "Count", "Found", "Percent", "Wilson", "Word", "Check"],
        rf_rows,
    ))
    lines.append("")
    lines.append(f"`{checks['stop']}`")
    lines.append("")

    lines.append("## Cues per study")
    lines.append("")
    lines.append("Means over 2,000 studies. A run is counted at 240 s even when the cell thinned at 120 s.")
    lines.append("")
    cue_rows = []
    for gap, label in LISTS:
        for world, size in CELLS:
            cell = data["cells"][(world, size, gap)]
            cue_rows.append([
                label,
                world,
                size,
                cell["cues"],
                cell["runs"],
                cell["cross"],
                cell["mr"],
            ])
    lines.extend(table(
        ["Cue list", "World", "Size", "Cues", "Runs at 240 s", "Runs that cross a segment", "Cues Mr keeps"],
        cue_rows,
    ))
    lines.append("")
    lines.append("## Gaps between consecutive mapped cues")
    lines.append("")
    gap_rows = []
    for world in ("W0", "W1"):
        pairs, gaps, median, le120, le240, zeros = data["gaps"][world]
        gap_rows.append([world, pairs, gaps, f"{median} s", f"{le120}%", f"{le240}%", zeros])
    lines.extend(table(
        ["World", "Pairs of tags", "Gaps", "Median gap", "Share ≤ 120 s", "Share ≤ 240 s", "Gaps of 0"],
        gap_rows,
    ))
    lines.append("")

    lines.append("## Mean of the encounter means, buzz score")
    lines.append("")
    lines.append("Taken from the `Zb` line. `Mp` weights cues and can differ. Its mean stays on that line in `output.txt`.")
    lines.append("")
    mean_rows = []
    for gap, label in LISTS:
        row = [label]
        for world, size in CELLS:
            row.append(data["cells"][(world, size, gap)]["scores"]["buzz"]["Zb"]["mean"])
        mean_rows.append(row)
    lines.extend(table(
        ["Cue list"] + [f"{world}, {size}" for world, size in CELLS],
        mean_rows,
    ))
    lines.append("")

    lines.append("## Buzz score")
    lines.append("")
    lines.append("### Readings against zero, one count")
    lines.append("")
    lines.extend(rate_grid(data, "buzz", CELLS, "plan", ONE))
    lines.append("### Plan's count")
    lines.append("")
    lines.extend(rate_grid(data, "buzz", CELLS, "plan", BANDS))
    lines.append("### Nearer side")
    lines.append("")
    lines.extend(rate_grid(data, "buzz", CELLS, "rank", BANDS))

    lines.append("## Zb against the reference")
    lines.append("")
    lines.append("The reference is the measured bootstrap rate on normal samples, from `checks.txt`. The interval is the plan's Wilson interval at z = 1.96.")
    lines.append("")
    read_rows = []
    for score in ("buzz", "click"):
        worlds = CELLS if score == "buzz" else (("W0", "7"), ("W0", "29"))
        for gap, label in LISTS:
            for world, size in worlds:
                read = data["reads"][(world, size, gap, score)]
                read_rows.append([
                    score,
                    label,
                    world,
                    size,
                    f"{read['k']}/{read['n']}",
                    f"{read['lo']}-{read['hi']}",
                    f"{read['ref']}%",
                    read["placed"],
                ])
    lines.extend(table(
        ["Score", "Cue list", "World", "Size", "Found", "Wilson", "Reference", "Reading"],
        read_rows,
    ))
    lines.append("")

    lines.append("## Click score in W0")
    lines.append("")
    w0 = (("W0", "7"), ("W0", "29"))
    lines.append("### Readings against zero, one count")
    lines.append("")
    lines.extend(rate_grid(data, "click", w0, "plan", ONE))
    lines.append("### Plan's count")
    lines.append("")
    lines.extend(rate_grid(data, "click", w0, "plan", BANDS))
    lines.append("### Nearer side")
    lines.append("")
    lines.extend(rate_grid(data, "click", w0, "rank", BANDS))

    lines.append("## Click score in W0, mean of the encounter means")
    lines.append("")
    click_means = []
    for gap, label in LISTS:
        row = [label]
        for world, size in w0:
            row.append(data["cells"][(world, size, gap)]["scores"]["click"]["Zb"]["mean"])
        click_means.append(row)
    lines.extend(table(["Cue list", "W0, 7", "W0, 29"], click_means))
    lines.append("")

    lines.append("## Predictions and what came out")
    lines.append("")
    lines.append("Nearer side for a band. One count for `Zb` and `Zt`. The predicted word is the plan's. The outcome is the plan's rule on the count in `output.txt`.")
    lines.append("")
    pred_rows = []
    same = 0
    for comp, gap, labels in PREDICT:
        for (world, size), predicted in zip(CELLS, labels):
            block = data["cells"][(world, size, gap)]["scores"]["buzz"][comp]
            rate = block["plan"] if comp in ONE else block["rank"]
            came = outcome_word(comp, world, size, rate["k"])
            if came == predicted:
                same += 1
            pred_rows.append([
                comp,
                LIST_LABEL[gap],
                f"{world}, {size}",
                predicted,
                f"{rate['k']}/{rate['n']}",
                rate["word"],
                came,
                "same" if came == predicted else "not the same",
            ])
    lines.extend(table(
        ["Comparison", "Cue list", "Cell", "Predicted", "Found", "Bench word", "Outcome", "As predicted"],
        pred_rows,
    ))
    lines.append("")
    lines.append(f"Same: {same} of {len(pred_rows)}.")
    lines.append("")
    return "\n".join(lines)


def main():
    data = parse_output(OUT_TXT.read_text())
    checks = parse_checks(CHECKS_TXT.read_text())
    validate(data, checks)
    text = render(data, checks)
    TABLES_MD.write_text(text)
    same_line = [line for line in text.splitlines() if line.startswith("Same:")]
    print(same_line[0])
    print(f"wrote {TABLES_MD.name} ({len(text.splitlines())} lines)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
