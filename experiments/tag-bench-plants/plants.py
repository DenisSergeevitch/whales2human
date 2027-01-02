"""Planted silence on the tag onset bench, under the nearer-side count.

The rules are in experiments/tag-bench-plants/plan.md. This file imports the bench,
the nearer-side count and the thinning run. It does not copy their bodies.

    python3 -I experiments/tag-bench-plants/test_plants.py
    python3 -I experiments/tag-bench-plants/plants.py --smoke 10 DIR
    python3 -I experiments/tag-bench-plants/plants.py --jobs 4

Each study is a function of its seed. checks.txt and plant.txt do not depend on
the number of workers. Smoke output is not a result.
"""

import os

# Before numpy, which the imported run loads. One thread keeps a sum in the same order.
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"
os.environ["NUMEXPR_NUM_THREADS"] = "1"

import re
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "experiments" / "tag-onset-bench"))
sys.path.insert(0, str(ROOT / "experiments" / "tag-bench-runs"))

import runs  # noqa: E402
import tag_onset_bench as tb  # noqa: E402

HERE = Path(__file__).resolve().parent
CHECKS_TXT = HERE / "checks.txt"
PLANT_TXT = HERE / "plant.txt"
NULL_PUBLISHED = ROOT / "experiments" / "tag-bench-runs" / "output.txt"
PLANT_PUBLISHED = ROOT / "experiments" / "tag-onset-bench" / "output.txt"

# The brief's gate. Two-sided 0.05 across eight rates, to three decimals.
GATE_Z = 2.734
CHANGE_Z = 3.29
NOMINAL_Z = 1.96
ZERO = ("Zb", "Zf", "Zs", "Zt")
BANDS = runs.BANDS + ("Mr",)
RESULT_COMPS = runs.PLANT_ORDER

_ONE_STUDY = runs.one_study


def null_cells():
    """The eight null cells the plants are cut against. Gap 120 is not one of them."""
    return [cell for cell in runs.null_cells() if cell["gap"] in (None, runs.MR_GAP)]


def result_ps(result, comp):
    """The p the result uses. A band uses the nearer side. Zt uses the t-test."""
    return result.p["buzz"][comp]["rank"]


def honest_hit(null_ps, planted_ps):
    """Count found at the honest cut. Missing when no cut keeps the null at 5%."""
    share, cut = tb.honest_cut(null_ps, planted_ps)
    if share is None:
        return None
    k = sum(p <= cut + 1e-12 for p in planted_ps)
    return k, len(planted_ps), cut, share


def holds_rate(k, n, z, rate=0.05):
    """True when the Wilson interval at z contains rate."""
    lo, hi = tb.wilson(k, n, z)
    return lo <= rate <= hi


def not_a_power(k, n):
    """The null's lower 95% Wilson limit lies above 5%."""
    lo, _hi = tb.wilson(k, n, NOMINAL_Z)
    return lo > 0.05


def pair_status(full_k, thin_k, n, z=CHANGE_Z):
    """How the thinned honest share sits against the unthinned one.

    An endpoint in common is an overlap. A missing share is not a change.
    """
    if full_k is None or thin_k is None:
        return "missing"
    lo_full, hi_full = tb.wilson(full_k, n, z)
    lo_thin, hi_thin = tb.wilson(thin_k, n, z)
    if hi_thin < lo_full:
        return "thinned-lower"
    if hi_full < lo_thin:
        return "thinned-higher"
    return "overlap"


def _fmt_wilson(k, n, z):
    lo, hi = tb.wilson(k, n, z)
    return f"Wilson z={z:.2f} {100 * lo:7.4f}-{100 * hi:7.4f}"


def _pct(k, n):
    return f"{k}/{n} {100.0 * k / n:6.2f}%"


def comparison_line(comp, null_ps, planted_ps):
    """One result line. Returns the line and the honest count, or None if missing."""
    n0 = len(null_ps)
    k0 = runs._hits(null_ps, 0.05)
    lo, hi, word = tb._rate_word(k0, n0, 0.05)
    n1 = len(planted_ps)
    k05 = runs._hits(planted_ps, 0.05)
    k10 = runs._hits(planted_ps, 0.10)
    mark = " not-a-power" if lo > 0.05 else ""
    line = (
        f"{comp} null {_pct(k0, n0)} Wilson z={NOMINAL_Z:.2f} {100 * lo:7.4f}-{100 * hi:7.4f} {word} "
        f"nominal05 {_pct(k05, n1)}{mark} nominal10 {_pct(k10, n1)}"
    )
    hit = honest_hit(null_ps, planted_ps)
    if hit is None:
        return line + " honest=missing", None
    k, _n, cut, share = hit
    line += (
        f" honest {_pct(k, n1)} cut={cut:.6f} "
        f"{_fmt_wilson(k, n1, NOMINAL_Z)} {_fmt_wilson(k, n1, CHANGE_Z)}"
    )
    # share is k/n from the same count. Keep the bench's formatting for check B.
    line_share = f"{100 * share:6.2f}%"
    if f"{100.0 * k / n1:6.2f}%" != line_share:
        raise RuntimeError(f"honest count {k}/{n1} does not match share {share}")
    return line, k


def _cell_header(result):
    cell = result.cell
    last = cell["base"] + cell["count"] - 1
    cues = sum(result.cues) / len(result.cues) if result.cues else 0.0
    share = "-" if cell["share"] is None else f"{cell['share']:.1f}"
    how = cell["how"] or "-"
    return (
        f"CELL world={cell['world']} size={cell['size']} gap={runs._gap_label(cell['gap'])} "
        f"how={how} share={share} studies={cell['count']} sets={cell['n_sets']} "
        f"seeds={cell['base']}-{last} cues={cues:.1f}"
    )


def _parts(line):
    return dict(piece.split("=", 1) for piece in line.split() if "=" in piece)


def parse_null_counts(path):
    """Found counts at .05 and .10 from the eight null cells of T-5632."""
    out = {}
    cell = None
    score = None
    band = re.compile(
        r"^(Ta|Tn|S20|S2|Ck|In|Me|Mp|Oh|Rf|Mr) plan (\d+)/\d+ .*? at10 (\d+)/\d+ "
        r".*? \| rank (\d+)/\d+ .*? at10 (\d+)/\d+"
    )
    zero = re.compile(r"^(Zb|Zf|Zs|Zt) (\d+)/\d+ .*? at10 (\d+)/\d+")
    for line in path.read_text().splitlines():
        if line.startswith("CELL "):
            parts = _parts(line)
            keep = (
                parts.get("how") == "-"
                and parts.get("share") == "-"
                and parts.get("gap") in ("none", "240")
                and parts.get("world") in ("W0", "W1")
                and parts.get("size") in ("7", "29")
            )
            cell = (parts["world"], int(parts["size"]), parts["gap"]) if keep else None
            score = None
            continue
        if cell is None or line.startswith("Zb-read"):
            continue
        if line.startswith("SCORE "):
            score = line.split()[1]
            continue
        if score is None:
            continue
        matched = band.match(line)
        if matched:
            out[cell + (score, matched.group(1))] = {
                "plan05": int(matched.group(2)),
                "plan10": int(matched.group(3)),
                "rank05": int(matched.group(4)),
                "rank10": int(matched.group(5)),
            }
            continue
        matched = zero.match(line)
        if matched:
            out[cell + (score, matched.group(1))] = {
                "plan05": int(matched.group(2)),
                "plan10": int(matched.group(3)),
            }
    return out


def parse_plant_counts(path):
    """Plan-count plants from T-5605: counts, honest text and cut, silence cells only."""
    out = {}
    cell = None
    score = None
    row = re.compile(
        r"^([A-Za-z0-9]+) at05 (\d+)/(\d+) .*? at10 (\d+)/(\d+) .*? "
        r"honest=(missing| *\d+\.\d\d%)(?: cut=([0-9.]+))?"
    )
    for line in path.read_text().splitlines():
        if line.startswith("CELL "):
            parts = _parts(line)
            keep = (
                parts.get("name") == "plant"
                and parts.get("how") == "silence"
                and parts.get("cue") == "buzz"
                and parts.get("exposure") == "no"
                and parts.get("world") in ("W0", "W1")
                and parts.get("size") in ("7", "29")
                and parts.get("share") in ("0.2", "0.5")
            )
            cell = (parts["world"], int(parts["size"]), parts["share"]) if keep else None
            score = None
            continue
        if cell is None:
            continue
        if line.startswith("SCORE "):
            score = line.split()[1]
            continue
        if score is None:
            continue
        matched = row.match(line)
        if not matched or matched.group(1) not in tb.COMPS:
            continue
        out[cell + (score, matched.group(1))] = {
            "k05": int(matched.group(2)),
            "n05": int(matched.group(3)),
            "k10": int(matched.group(4)),
            "n10": int(matched.group(5)),
            "honest": matched.group(6),
            "cut": matched.group(7),
        }
    return out


def _scores_printed(published, world, size, gap):
    return [score for score in ("buzz", "click") if (world, size, gap, score, "Zb") in published]


def check_published_nulls(results):
    """Check A. Same found counts as the thinned-run output, both thresholds, both counts."""
    published = parse_null_counts(NULL_PUBLISHED)
    lines = []
    matched = 0
    compared = 0
    for result in results:
        cell = result.cell
        gap = runs._gap_label(cell["gap"])
        for score in _scores_printed(published, cell["world"], cell["size"], gap):
            for comp in runs.ORDER:
                key = (cell["world"], cell["size"], gap, score, comp)
                compared += 1
                got_plan = (
                    runs._hits(result.p[score][comp]["plan"], 0.05),
                    runs._hits(result.p[score][comp]["plan"], 0.10),
                )
                pub = published.get(key)
                if pub is None:
                    lines.append(
                        f"CHECK A world={cell['world']} size={cell['size']} gap={gap} "
                        f"score={score} {comp} missing FAIL"
                    )
                    continue
                if comp in ZERO:
                    ok = got_plan == (pub["plan05"], pub["plan10"])
                    word = "PASS" if ok else "FAIL"
                    lines.append(
                        f"CHECK A world={cell['world']} size={cell['size']} gap={gap} "
                        f"score={score} {comp} plan05 {got_plan[0]}/{pub['plan05']} "
                        f"plan10 {got_plan[1]}/{pub['plan10']} {word}"
                    )
                else:
                    got_rank = (
                        runs._hits(result.p[score][comp]["rank"], 0.05),
                        runs._hits(result.p[score][comp]["rank"], 0.10),
                    )
                    ok = got_plan == (pub["plan05"], pub["plan10"]) and got_rank == (
                        pub["rank05"],
                        pub["rank10"],
                    )
                    word = "PASS" if ok else "FAIL"
                    lines.append(
                        f"CHECK A world={cell['world']} size={cell['size']} gap={gap} "
                        f"score={score} {comp} plan05 {got_plan[0]}/{pub['plan05']} "
                        f"plan10 {got_plan[1]}/{pub['plan10']} "
                        f"rank05 {got_rank[0]}/{pub['rank05']} rank10 {got_rank[1]}/{pub['rank10']} {word}"
                    )
                matched += int(ok)
    verdict = "PASS" if matched == compared and compared else "FAIL"
    lines.insert(0, f"CHECK A {matched}/{compared} {verdict}")
    return matched == compared and compared > 0, lines


def check_gate(results):
    """The eight Rf nearer-side rates at .05, Wilson z = 2.734."""
    lines = []
    passed_n = 0
    order = []
    for gap in (None, runs.MR_GAP):
        for world in ("W0", "W1"):
            for size in (7, 29):
                order.append((world, size, gap))
    index = {(r.cell["world"], r.cell["size"], r.cell["gap"]): r for r in results}
    for world, size, gap in order:
        ps = index[(world, size, gap)].p["buzz"]["Rf"]["rank"]
        k = runs._hits(ps, 0.05)
        lo, hi = tb.wilson(k, len(ps), GATE_Z)
        passed = lo <= 0.05 <= hi
        passed_n += int(passed)
        lines.append(
            f"CHECK gate world={world} size={size} gap={runs._gap_label(gap)} Rf "
            f"{k}/{len(ps)} Wilson z={GATE_Z:.3f} {100 * lo:7.4f}-{100 * hi:7.4f} "
            f"{'PASS' if passed else 'FAIL'}"
        )
    n = len(order)
    ok = passed_n == n and n > 0
    lines.insert(0, f"CHECK gate {passed_n}/{n} {'PASS' if ok else 'FAIL'}")
    return ok, lines


def _honest_text(null_ps, planted_ps):
    share, cut = tb.honest_cut(null_ps, planted_ps)
    if share is None:
        return "missing", None
    return f"{100 * share:6.2f}%", f"{cut:.6f}"


def check_published_plants(nulls, planted):
    """Check B. Unthinned silence, plan's count, against T-5605's planted cells."""
    published = parse_plant_counts(PLANT_PUBLISHED)
    null_index = {
        (r.cell["world"], r.cell["size"], r.cell["gap"]): r for r in nulls
    }
    lines = []
    matched = 0
    compared = 0
    for result in planted:
        cell = result.cell
        if cell["gap"] is not None:
            continue
        null = null_index[(cell["world"], cell["size"], None)]
        share = f"{cell['share']:.1f}"
        for score in ("buzz", "click"):
            for comp in tb.COMPS:
                compared += 1
                key = (cell["world"], cell["size"], share, score, comp)
                pub = published.get(key)
                got05 = runs._hits(result.p[score][comp]["plan"], 0.05)
                got10 = runs._hits(result.p[score][comp]["plan"], 0.10)
                honest, cut = _honest_text(
                    null.p[score][comp]["plan"], result.p[score][comp]["plan"]
                )
                if pub is None:
                    lines.append(
                        f"CHECK B world={cell['world']} size={cell['size']} share={share} "
                        f"score={score} {comp} missing FAIL"
                    )
                    continue
                ok = (
                    got05 == pub["k05"]
                    and got10 == pub["k10"]
                    and pub["n05"] == len(result.p[score][comp]["plan"])
                    and honest == pub["honest"]
                    and cut == pub["cut"]
                )
                word = "PASS" if ok else "FAIL"
                cut_pub = "missing" if pub["cut"] is None else pub["cut"]
                cut_got = "missing" if cut is None else cut
                lines.append(
                    f"CHECK B world={cell['world']} size={cell['size']} share={share} "
                    f"score={score} {comp} at05 {got05}/{pub['k05']} at10 {got10}/{pub['k10']} "
                    f"honest={honest}/{pub['honest']} cut={cut_got}/{cut_pub} {word}"
                )
                matched += int(ok)
    verdict = "PASS" if matched == compared and compared else "FAIL"
    lines.insert(0, f"CHECK B {matched}/{compared} {verdict}")
    return matched == compared and compared > 0, lines


def _index(results):
    return {(r.cell["world"], r.cell["size"], r.cell["gap"], r.cell["share"]): r for r in results}


def plant_lines(nulls, planted):
    """Headers, comparison lines, then the 96 thinning pairs."""
    null_index = {(r.cell["world"], r.cell["size"], r.cell["gap"]): r for r in nulls}
    lines = ["tag-bench-plants plants"]
    honest = {}
    for result in planted:
        cell = result.cell
        lines.append(_cell_header(result))
        null = null_index[(cell["world"], cell["size"], cell["gap"])]
        for comp in RESULT_COMPS:
            line, k = comparison_line(comp, result_ps(null, comp), result_ps(result, comp))
            lines.append(line)
            honest[(cell["world"], cell["size"], cell["gap"], cell["share"], comp)] = k
    counts = {"thinned-lower": 0, "thinned-higher": 0, "overlap": 0, "missing": 0}
    pair_rows = []
    for share in (0.2, 0.5):
        for world in ("W0", "W1"):
            for size in (7, 29):
                for comp in RESULT_COMPS:
                    full_k = honest[(world, size, None, share, comp)]
                    thin_k = honest[(world, size, runs.MR_GAP, share, comp)]
                    # The denominator is the planted studies of that cell.
                    n_full = next(
                        r.cell["count"]
                        for r in planted
                        if (r.cell["world"], r.cell["size"], r.cell["gap"], r.cell["share"])
                        == (world, size, None, share)
                    )
                    status = pair_status(full_k, thin_k, n_full, CHANGE_Z)
                    counts[status] += 1
                    full_txt = "missing" if full_k is None else f"{full_k}/{n_full}"
                    thin_txt = "missing" if thin_k is None else f"{thin_k}/{n_full}"
                    pair_rows.append(
                        f"PAIR world={world} size={size} share={share:.1f} {comp} "
                        f"full={full_txt} thin={thin_txt} {status}"
                    )
    changed = counts["thinned-lower"] + counts["thinned-higher"]
    lines.append(
        f"PAIRS n={len(pair_rows)} changed={changed} "
        f"thinned-lower={counts['thinned-lower']} thinned-higher={counts['thinned-higher']} "
        f"overlap={counts['overlap']} missing={counts['missing']}"
    )
    lines.extend(pair_rows)
    return lines


def _write(path, lines):
    path.write_text("\n".join(lines) + "\n")


def _timed(spec):
    """one_study plus its own seconds. The seconds are not a result."""
    started = time.perf_counter()
    payload = _ONE_STUDY(spec)
    payload["seconds"] = time.perf_counter() - started
    return payload


def _run_timed(specs, jobs):
    runs.one_study = _timed
    try:
        return runs.run_list(specs, jobs)
    finally:
        runs.one_study = _ONE_STUDY


def _study_line(payload):
    block = payload["scored"]["buzz"]
    parts = [f"seed={payload['seed']}", f"seconds={payload['seconds']:.6f}"]
    for comp in ZERO:
        parts.append(f"{comp}={block[comp]['plan']:.6f}")
    for comp in BANDS:
        parts.append(f"{comp}={block[comp]['plan']:.6f}/{block[comp]['rank']:.6f}")
    return " ".join(parts)


def smoke(n, directory, jobs):
    """First n seeds of every null cell and every planted cell."""
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=True)
    cells = null_cells() + runs.plant_cells()
    specs = []
    for cell in cells:
        specs.extend(runs._specs(cell)[:n])
    payloads = _run_timed(specs, jobs)
    if len(payloads) != len(specs):
        raise RuntimeError("smoke study count does not match the cells")
    blocks = ["SMOKE studies=%d" % n]
    timing = ["SMOKE timing studies=%d" % n]
    cursor = 0
    for cell in cells:
        count = min(n, cell["count"])
        got = payloads[cursor:cursor + count]
        cursor += count
        got.sort(key=lambda payload: payload["seed"])
        last = cell["base"] + count - 1
        share = "-" if cell["share"] is None else f"{cell['share']:.1f}"
        header = (
            f"CELL world={cell['world']} size={cell['size']} gap={runs._gap_label(cell['gap'])} "
            f"how={cell['how'] or '-'} share={share} studies={count} seeds={cell['base']}-{last}"
        )
        blocks.append(header)
        seconds = []
        for payload in got:
            blocks.append(_study_line(payload))
            seconds.append(payload["seconds"])
        mean = sum(seconds) / len(seconds) if seconds else 0.0
        timing.append(header)
        timing.append(f"MEAN seconds={mean:.6f} studies={count} total={sum(seconds):.6f}")
    _write(directory / "studies.txt", blocks)
    _write(directory / "timing.txt", timing)
    print("\n".join(timing), flush=True)
    return 0


def full_run(jobs):
    """Checks A and the gate, then the plants, then check B."""
    nulls = runs._execute(null_cells(), jobs)
    a_ok, a_lines = check_published_nulls(nulls)
    g_ok, g_lines = check_gate(nulls)
    check_lines = ["tag-bench-plants checks"] + a_lines + g_lines
    if not (a_ok and g_ok):
        check_lines.append("STOP a null check failed; planted cells were not run")
        _write(CHECKS_TXT, check_lines)
        print("\n".join(check_lines), flush=True)
        return 2
    planted = runs._execute(runs.plant_cells(), jobs)
    b_ok, b_lines = check_published_plants(nulls, planted)
    check_lines.extend(b_lines)
    _write(CHECKS_TXT, check_lines)
    body = plant_lines(nulls, planted)
    if not b_ok:
        failed = [line for line in b_lines if line.endswith("FAIL")]
        body = ["CHECK B FAIL"] + failed + body
    _write(PLANT_TXT, body)
    print("\n".join(check_lines), flush=True)
    return 0 if b_ok else 2


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    jobs = None
    smoke_n = None
    smoke_dir = None
    i = 0
    while i < len(argv):
        if argv[i] == "--jobs":
            i += 1
            jobs = max(1, int(argv[i]))
        elif argv[i] == "--smoke":
            i += 1
            smoke_n = int(argv[i])
            i += 1
            smoke_dir = argv[i]
        else:
            raise SystemExit("usage: plants.py --smoke N DIR [--jobs K] | plants.py --jobs K")
        i += 1
    if smoke_n is not None:
        if smoke_n < 1:
            raise SystemExit("smoke N is at least 1")
        return smoke(smoke_n, smoke_dir, 1 if jobs is None else jobs)
    if jobs is None:
        raise SystemExit("usage: plants.py --smoke N DIR [--jobs K] | plants.py --jobs K")
    return full_run(jobs)


if __name__ == "__main__":
    sys.exit(main())
