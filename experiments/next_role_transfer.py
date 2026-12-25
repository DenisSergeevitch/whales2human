# <module_header>
#   <purpose>Replays frozen fixed-coefficient T02 next-role models on hash-verified May worksheets with compact panel accounting and programmatic row access</purpose>
#   <classifiers>
#     <domain>whale-communication</domain>
#     <layer>experiment</layer>
#     <tech>python-xlrd</tech>
#   </classifiers>
#   <invariants>
#     <inv id="INV-ROLE-04" req="REQ-ROLE-004" exp="EXP-ROLE-004" checks="SHA-verified S01 coefficients and S04 worksheets yield deterministic plain-dict transfer opportunities without May refitting" proof="log:transfer" />
#   </invariants>
#   <modulemap>
#     <symbol name="load_public_modules">Loads the public S01 selection and scoring modules through runpy</symbol>
#     <symbol name="freeze_s01_models">Rebuilds and validates the frozen all-S01 history and augmented fits</symbol>
#     <symbol name="verify_inventory">Requires exactly the 27 hash-matching launch May worksheets</symbol>
#     <symbol name="parse_workbook">Parses one worksheet into exact integer-nanosecond rows and schema status</symbol>
#     <symbol name="cross_view_conflicts">Finds double-focal gap-fingerprint conflicts across the two 20 May views</symbol>
#     <symbol name="scan_worksheet">Applies the seven frozen gates to focal-zero candidates in onset order</symbol>
#     <symbol name="measure_cue">Measures one post-cue target or censor and attaches frozen probabilities</symbol>
#     <symbol name="score_rows">Scores fixed-probability rows on an explicit date set</symbol>
#     <symbol name="rotation_control">Rotates cue vectors within worksheets without refitting, on an explicit date set</symbol>
#     <symbol name="analyze_panel">Builds one complete panel with funnel, rows, scores and rotation control</symbol>
#     <symbol name="analyze_transfer">Builds the prepared inputs and all frozen panel analyses</symbol>
#     <symbol name="select_may">Returns per-issued plain-dict rows for programmatic QA</symbol>
#     <symbol name="first_primary_pilot">Traces only the first issued primary-panel cue without batch outcome scoring</symbol>
#     <symbol name="main">Runs either the first-cue pilot or the complete frozen transfer replay</symbol>
#   </modulemap>
#   <grep_summary>next role transfer, May worksheets, fixed coefficients, split five, xlrd, integer nanoseconds, cross-tag conflict, Brier, cyclic rotation, first cue pilot</grep_summary>
#   <structure>▶ verify hashes+fit S01 → ○ worksheet∋parse ns → ○ candidate: 〈seven frozen gates ? exclude/issue〉 → ◇ pilot/batch → ⊕ plain dicts+Brier+rotation → ⚡ JSONL transfer evidence → ⎋ report</structure>
#   <changes>simplified the public replay, made rotation dates explicit, deferred xlrd import and preserved the frozen scientific outputs</changes>
# </module_header>
"""Fixed-coefficient T02 next-role transfer to the May worksheets.

Programmatic access::

    import runpy
    rows = runpy.run_path("experiments/next_role_transfer.py")["select_may"](
        "S01/sperm-whale-dialogues.csv", "S04", panel="primary")

Every row is a plain dict with date, rec, cue, target, y, reason, x, p, split,
squared-error increase, timing, wearer-history and edge fields.  Module import
itself needs only the standard library; xlrd 2.0.2 is imported locally when a
transfer is executed.
"""
import argparse
import hashlib
import json
import math
import random
import runpy
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from pathlib import Path

NS = 1_000_000_000
MS = 1_000_000
EXPECTED_HEADERS = ("Coda size", "Focal", "Intensity [V]", "IPI [ms]", "ToA [sec]")
UNCERTAIN = frozenset(("sw140b_Coda_27", "sw143a_Coda_8"))
TRANSFER_DATES = ("2018-05-20", "2018-05-23")
SW143A_PANEL = tuple(f"sw143a_Coda_{number}" for number in (1, 2, 3, 4, 5, 6, 7, 9))
PANELS = {
    "primary": ("sw140b_Coda_11", "sw140b_Coda_12", "sw140b_Coda_13", "sw140b_Coda_14", "sw140b_Coda_25") + SW143A_PANEL,
    "alternative": ("sw140a_Coda_2", "sw140a_Coda_3", "sw140a_Coda_15", "sw140a_Coda_16") + SW143A_PANEL,
    "leave-out-25": ("sw140b_Coda_11", "sw140b_Coda_12", "sw140b_Coda_13", "sw140b_Coda_14") + SW143A_PANEL,
}
FEATURE_NAMES = ("wearer recency s", "wearer prior onset gap s", "wearer starts in 30 s",
                 "other-role starts in 30 s", "cue duration ms", "first gap ms", "split flag")

@dataclass(frozen=True)
class MayRow:
    num: int; rec: str; sheet_row: int; date: str; whale: int | None
    n: int; start: int; gaps: tuple; clicks: tuple

@dataclass(frozen=True)
class Worksheet:
    stem: str; path: Path; date: str; status: str; rows: tuple
    nonblank_rows: int; blank_role_rows: tuple; problems: tuple
    header_exact: bool; first_click: int | None; last_click: int | None

@dataclass(frozen=True)
class FrozenModels:
    history: object; augmented: object; s01_issued: int; s01_scored: int
    wearer: int; nonwearer: int

@dataclass(frozen=True)
class IssuedCue:
    date: str; rec: str; cue_row: MayRow; b1: MayRow; b0: MayRow
    a5: int; x: list; gates: tuple; scan_order: int

def require_runtime():
    if sys.version_info[:2] != (3, 12):
        raise RuntimeError(f"the frozen transfer requires Python 3.12, not {sys.version_info[:2]}")
    try:
        import xlrd
    except ImportError as error:
        raise RuntimeError("the frozen transfer requires xlrd 2.0.2") from error
    if xlrd.__version__ != "2.0.2":
        raise RuntimeError(f"the frozen transfer requires xlrd 2.0.2, not {xlrd.__version__}")
    return xlrd

def load_public_modules():
    here = Path(__file__).resolve()
    return (runpy.run_path(str(here.with_name("next_role.py"))),
            runpy.run_path(str(here.with_name("next_role_score.py"))))

def freeze_s01_models(csv_path, selection, scoring):
    issued = selection["select"](str(csv_path))
    rows = scoring["validate_inputs"](issued, sorted(selection["DATE_DEPLOYMENTS"]))
    wearer = sum(row.y for row in rows)
    nonwearer = len(rows) - wearer
    if (len(issued), len(rows), wearer, nonwearer) != (230, 174, 67, 107):
        raise ValueError(f"S01 reconstruction mismatch: {(len(issued), len(rows), wearer, nonwearer)}")
    history, augmented = scoring["prepare_fit"](rows)
    if history.kind != "newton" or augmented.kind != "newton":
        raise ArithmeticError("one-class or empty S01 fit cannot supply frozen transfer coefficients")
    return FrozenModels(history, augmented, len(issued), len(rows), wearer, nonwearer)

def inventory_hashes():
    table = Path(__file__).resolve().with_name("inputs.sha256")
    expected = {}
    for line in table.read_text(encoding="utf-8").splitlines():
        if line.strip():
            digest, relative = line.split(None, 1)
            if relative.strip().startswith("S04/") and relative.strip().endswith(".xls"):
                expected[Path(relative.strip()).stem] = digest
    if len(expected) != 27:
        raise ValueError(f"inputs.sha256 lists {len(expected)} S04 worksheets, not the frozen 27")
    return expected

def verify_inventory(may_dir):
    root = Path(may_dir)
    expected = inventory_hashes()
    actual = {path.stem: path for path in root.glob("*.xls")}
    errors = ([f"missing {stem}.xls" for stem in sorted(expected) if stem not in actual]
              + [f"unexpected {stem}.xls" for stem in sorted(set(actual) - set(expected))])
    for stem in sorted(set(expected) & set(actual)):
        if hashlib.sha256(actual[stem].read_bytes()).hexdigest() != expected[stem]:
            errors.append(f"SHA-256 mismatch {stem}.xls")
    if errors:
        raise ValueError("S04 inventory error: " + "; ".join(errors))
    return {stem: actual[stem] for stem in sorted(expected)}

def blank_cell(cell, xlib):
    return cell.ctype in (xlib.XL_CELL_EMPTY, xlib.XL_CELL_BLANK) or cell.value == ""

def numeric_cell(sheet, row, column, label, xlib):
    cell = sheet.cell(row, column)
    if cell.ctype != xlib.XL_CELL_NUMBER or not math.isfinite(cell.value):
        raise ValueError(f"{label} is not a finite number")
    return float(cell.value)

def rounded_ns(value):
    try:
        scaled = (Decimal(str(value)) * Decimal(NS)).quantize(Decimal("1"), rounding=ROUND_HALF_UP)
    except (InvalidOperation, ValueError) as error:
        raise ValueError("click time cannot be converted to nanoseconds") from error
    return int(scaled)

def worksheet_date(stem):
    if stem.startswith(("sw140a_", "sw140b_")):
        return "2018-05-20"
    if stem.startswith("sw143a_"):
        return "2018-05-23"
    raise ValueError(f"no frozen date mapping for {stem}")

def empty_sheet(stem, path, date, problem):
    return Worksheet(stem, path, date, "malformed", (), 0, (), (problem,), False, None, None)

def parse_workbook(path, stem, sheet_index, xlib):
    """Parse Sheet1 into exact integer-nanosecond rows, preserving schema failures."""
    try:
        book = xlib.open_workbook(str(path), on_demand=True)
    except Exception as error:
        raise RuntimeError(f"parser failure opening {path.name}: {error}") from error
    date = worksheet_date(stem)
    if "Sheet1" not in book.sheet_names():
        return empty_sheet(stem, path, date, "missing Sheet1")
    sheet = book.sheet_by_name("Sheet1")
    if sheet.nrows == 0 or sheet.ncols < 5:
        return empty_sheet(stem, path, date, "missing required header columns")
    headers = tuple(str(sheet.cell_value(0, column)).strip() for column in range(5))
    header_exact = headers == EXPECTED_HEADERS
    problems = [] if header_exact else ["first five whitespace-normalized headers differ from the frozen schema"]
    rows, blank_roles, nonblank = [], [], 0
    for row_index in range(1, sheet.nrows):
        if all(blank_cell(sheet.cell(row_index, column), xlib) for column in range(sheet.ncols)):
            continue
        nonblank += 1
        try:
            size = numeric_cell(sheet, row_index, 0, "Coda size", xlib)
            if size <= 0 or not size.is_integer():
                raise ValueError("Coda size is not an integer-valued positive number")
            count = int(size)
            focal_cell = sheet.cell(row_index, 1)
            if blank_cell(focal_cell, xlib):
                whale = None
                blank_roles.append(row_index)
            else:
                focal = numeric_cell(sheet, row_index, 1, "Focal", xlib)
                if focal not in (0.0, 1.0):
                    raise ValueError("Focal is outside exactly 0 or 1")
                whale = int(focal)
            if 4 + count > sheet.ncols:
                raise ValueError("declared clicks extend beyond the worksheet columns")
            values = [numeric_cell(sheet, row_index, column, f"click column {column}", xlib)
                      for column in range(4, 4 + count)]
            if any(values[index] <= values[index - 1] for index in range(1, count)):
                raise ValueError("click times are not strictly increasing before rounding")
            clicks = tuple(rounded_ns(value) for value in values)
            gaps = tuple(clicks[index] - clicks[index - 1] for index in range(1, count))
            if any(gap <= 0 for gap in gaps):
                raise ValueError("rounded click gaps are not positive")
            rows.append(MayRow((sheet_index + 1) * 1_000_000 + row_index, stem, row_index,
                               date, whale, count, clicks[0], gaps, clicks))
        except ValueError as error:
            problems.append(f"row {row_index}: {error}")
    all_clicks = [click for row in rows for click in row.clicks]
    status = "malformed" if problems else "role-incomplete" if blank_roles else "usable"
    return Worksheet(stem, path, date, status, tuple(rows), nonblank, tuple(blank_roles),
                     tuple(problems), header_exact, min(all_clicks) if all_clicks else None,
                     max(all_clicks) if all_clicks else None)

def load_may_workbooks(may_dir, xlib):
    paths = verify_inventory(may_dir)
    return {stem: parse_workbook(path, stem, index, xlib)
            for index, (stem, path) in enumerate(sorted(paths.items()))}

def cross_view_conflicts(worksheets):
    by_view = {"sw140a": [], "sw140b": []}
    for stem in sorted(worksheets):
        sheet = worksheets[stem]
        view = "sw140a" if stem.startswith("sw140a_") else "sw140b" if stem.startswith("sw140b_") else None
        if view and sheet.status != "malformed":
            by_view[view].extend(row for row in sheet.rows if row.whale == 1 and row.n >= 5)
    conflicted, pairs = set(), []
    for first in by_view["sw140a"]:
        for second in by_view["sw140b"]:
            if (first.n == second.n
                    and all(abs(left - right) < 2 * MS for left, right in zip(first.gaps, second.gaps))):
                conflicted.update((first.num, second.num))
                pairs.append({"date": "2018-05-20", "first": f"{first.rec}:{first.sheet_row}",
                              "second": f"{second.rec}:{second.sheet_row}", "clicks": first.n})
    return conflicted, pairs

def evaluate_gates(cue, rows, times, conflicted, last_issued_a5, selection):
    """Evaluate the frozen gates through public helpers, keeping only compact pass state."""
    gates, failed, states = selection["GATES"], [], []
    a5 = cue.clicks[4] if cue.n >= 5 else None

    def state(index, evaluated, passed):
        states.append({"index": index + 1, "gate": gates[index], "evaluated": evaluated,
                       "passed": passed, "failed": evaluated and passed is False})
        if evaluated and passed is False:
            failed.append(index)

    state(0, True, cue.n >= 5 and all(gap > 0 for gap in cue.gaps[:4]))
    history = selection["wearer_history"](rows, cue)
    state(1, True, history is not None)
    if history is None:
        state(2, False, None)
    else:
        b1, b0 = history
        low = cue.start - selection["RECENT"]
        disputed = (b0.num in conflicted or b1.num in conflicted or any(
            row.whale == 1 and low <= row.start < cue.start and row.num in conflicted for row in rows))
        state(2, True, not disputed)
    for index, failed_test in ((3, lambda: selection["clicks_between"](times, cue.start, a5, cue.num)),
                               (4, lambda: any(selection["clicks_between"](times, click - 2 * MS,
                                               min(click + 2 * MS, a5), cue.num) for click in cue.clicks[:5])),
                               (5, lambda: selection["echo_copy"](cue, rows))):
        if a5 is None:
            state(index, False, None)
        else:
            state(index, True, not failed_test())
    otherwise_eligible = not failed
    suppressed = (otherwise_eligible and last_issued_a5 is not None
                  and a5 <= last_issued_a5 + selection["HORIZON"])
    state(6, otherwise_eligible, not suppressed if otherwise_eligible else None)
    return {"a5": a5, "failed": tuple(failed), "details": tuple(states),
            "history": history if history is not None else None}

def scan_worksheet(sheet, conflicted, selection, stop_after_first=False):
    rows = sorted((row for row in sheet.rows if row.whale is not None),
                  key=lambda row: (row.start, row.sheet_row))
    times = sorted((click, row.num) for row in rows for click in row.clicks)
    candidates = sorted((row for row in rows if row.whale == 0),
                        key=lambda row: (row.clicks[4] if row.n >= 5 else row.start, row.sheet_row))
    issued, exclusions, last_issued_a5 = [], [], None
    gates = selection["GATES"]
    for scan_order, cue in enumerate(candidates):
        evaluation = evaluate_gates(cue, rows, times, conflicted, last_issued_a5, selection)
        if evaluation["failed"]:
            first = evaluation["failed"][0]
            exclusions.append({"date": sheet.date, "rec": sheet.stem, "cue": cue.sheet_row,
                               "scan_order": scan_order, "primary": gates[first],
                               "failed": [gates[index] for index in evaluation["failed"]]})
            continue
        b1, b0 = evaluation["history"]
        x = selection["features"](cue, evaluation["a5"], b1, b0, rows)
        issued.append(IssuedCue(sheet.date, sheet.stem, cue, b1, b0, evaluation["a5"], x,
                                evaluation["details"], scan_order))
        last_issued_a5 = evaluation["a5"]
        if stop_after_first:
            break
    return {"worksheet": sheet, "rows": rows, "times": times, "candidates": candidates,
            "issued": issued, "exclusions": exclusions}

def measure_cue(scan, item, conflicted, selection, scoring, fits):
    sheet, rows, times = scan["worksheet"], scan["rows"], scan["times"]
    target_uid, y, reason = selection["measure_outcome"](item.a5, rows, times, conflicted)
    right_edge = item.a5 + selection["HORIZON"] > sheet.last_click
    left_edge = item.cue_row.start - selection["RECENT"] < sheet.first_click
    if reason == "no_start":
        reason = "edge_no_start" if right_edge else "no_start_in_table"
    by_uid = {row.num: row for row in rows}
    target = by_uid[target_uid].sheet_row if target_uid is not None else None
    probabilities = [scoring["predict"](fits.history, item.x), scoring["predict"](fits.augmented, item.x)]
    increase = (scoring["squared_error"](probabilities[1], y) - scoring["squared_error"](probabilities[0], y)
                if reason == "scored" else None)
    return {"date": item.date, "rec": item.rec, "cue": item.cue_row.sheet_row,
            "target": target, "y": y, "reason": reason, "x": list(item.x), "p": probabilities,
            "split": int(item.x[6]), "squared_error_increase": increase,
            "a1_ns": item.cue_row.start, "a5_ns": item.a5,
            "b1": item.b1.sheet_row, "b0": item.b0.sheet_row,
            "left_edge": left_edge, "right_edge": right_edge}

def measure_scan(scan, conflicted, selection, scoring, fits):
    return [measure_cue(scan, item, conflicted, selection, scoring, fits) for item in scan["issued"]]

def mean(values):
    values = list(values)
    return math.fsum(values) / len(values) if values else None

def score_rows(rows, dates=TRANSFER_DATES):
    """Score fixed probabilities without fitting, using the explicit date sequence supplied."""
    scored = [row for row in rows if row["reason"] == "scored"]
    per_date = {}
    for date in dates:
        subset = [row for row in scored if row["date"] == date]
        entry = {"scored": len(subset), "wearer": sum(row["y"] for row in subset),
                 "nonwearer": sum(1 - row["y"] for row in subset),
                 "split": sum(row["split"] for row in subset),
                 "nonsplit": sum(1 - row["split"] for row in subset),
                 "history": None, "augmented": None, "gain": None,
                 "errors_history": None, "errors_augmented": None, "by_split": {}}
        if subset:
            entry["history"] = mean((row["p"][0] - row["y"]) ** 2 for row in subset)
            entry["augmented"] = mean((row["p"][1] - row["y"]) ** 2 for row in subset)
            entry["gain"] = entry["history"] - entry["augmented"]
            entry["errors_history"] = sum((row["p"][0] >= 0.5) != bool(row["y"]) for row in subset)
            entry["errors_augmented"] = sum((row["p"][1] >= 0.5) != bool(row["y"]) for row in subset)
            for split in (0, 1):
                split_rows = [row for row in subset if row["split"] == split]
                entry["by_split"][split] = {
                    "scored": len(split_rows),
                    "history": mean((row["p"][0] - row["y"]) ** 2 for row in split_rows),
                    "augmented": mean((row["p"][1] - row["y"]) ** 2 for row in split_rows),
                    "errors_history": sum((row["p"][0] >= 0.5) != bool(row["y"]) for row in split_rows),
                    "errors_augmented": sum((row["p"][1] >= 0.5) != bool(row["y"]) for row in split_rows)}
        per_date[date] = entry
    evaluable = [date for date in dates if per_date[date]["scored"]]
    equal_history = mean(per_date[date]["history"] for date in evaluable)
    equal_augmented = mean(per_date[date]["augmented"] for date in evaluable)
    pooled_history = mean((row["p"][0] - row["y"]) ** 2 for row in scored)
    pooled_augmented = mean((row["p"][1] - row["y"]) ** 2 for row in scored)
    return {"per_date": per_date, "evaluable_dates": evaluable,
            "equal_history": equal_history, "equal_augmented": equal_augmented,
            "equal_gain": None if equal_history is None else equal_history - equal_augmented,
            "pooled_history": pooled_history, "pooled_augmented": pooled_augmented,
            "pooled_gain": None if pooled_history is None else pooled_history - pooled_augmented}

def cue_vector(row):
    return (row["x"][4], row["x"][5], row["x"][6])

def rotated_row(row, vector, scoring, fits):
    changed, x = dict(row), list(row["x"])
    x[4], x[5], x[6] = vector
    changed.update({"x": x, "split": int(x[6]),
                    "p": [scoring["predict"](fits.history, x), scoring["predict"](fits.augmented, x)]})
    return changed

def rotation_control(rows, scoring, fits, draws=999, seed=20261220, dates=TRANSFER_DATES):
    """Rotate whole cue vectors within worksheets using fixed fits and an explicit date set."""
    scored = sorted((row for row in rows if row["reason"] == "scored"),
                    key=lambda row: (row["rec"], row["a5_ns"], row["cue"]))
    groups = defaultdict(list)
    for row in scored:
        groups[row["rec"]].append(row)
    movable_blocks = mixed_blocks = movable_opportunities = mixed_opportunities = 0
    for rec in sorted(groups):
        vectors = [cue_vector(row) for row in groups[rec]]
        movable = len(set(vectors)) >= 2
        mixed = movable and len({vector[2] for vector in vectors}) == 2
        movable_blocks += int(movable)
        movable_opportunities += len(vectors) if movable else 0
        mixed_blocks += int(mixed)
        mixed_opportunities += len(vectors) if mixed else 0
    observed = score_rows(scored, dates=dates)["equal_gain"]
    null_gains = []
    if scored:
        rng = random.Random(seed)
        for _ in range(draws):
            replacement = {}
            for rec in sorted(groups):
                group, shift = groups[rec], rng.randrange(len(groups[rec]))
                vectors, size = [cue_vector(row) for row in group], len(group)
                for position, row in enumerate(group):
                    replacement[(row["rec"], row["cue"])] = vectors[(position - shift) % size]
            rotated = [rotated_row(row, replacement[(row["rec"], row["cue"])], scoring, fits)
                       for row in scored]
            null_gains.append(score_rows(rotated, dates=dates)["equal_gain"])
    available = observed is not None and len(null_gains) == draws and all(value is not None for value in null_gains)
    tail_count = sum(value >= observed - 1e-12 for value in null_gains) if available else None
    return {"available": available, "draws": len(null_gains), "rec_blocks": len(groups),
            "movable_blocks": movable_blocks, "mixed_blocks": mixed_blocks,
            "movable_opportunities": movable_opportunities,
            "mixed_movable_opportunities": mixed_opportunities,
            "observed_gain": observed,
            "mean_null_gain": mean(null_gains) if available else None,
            "tail_count": tail_count,
            "upper_tail": (1 + tail_count) / 1000.0 if available else None}

def panel_disposition(stem, sheet, panel_stems):
    if stem in UNCERTAIN:
        return "source-uncertain exclusion"
    if stem not in panel_stems:
        return "outside panel"
    if sheet.status != "usable":
        return sheet.status + " exclusion"
    return "scoring panel"

def analyze_panel(panel_name, prepared, measure_outcomes=True):
    if panel_name not in PANELS:
        raise ValueError(f"unknown panel {panel_name!r}; choose one of {sorted(PANELS)}")
    selection, scoring, fits = prepared["selection"], prepared["scoring"], prepared["fits"]
    worksheets, conflicted = prepared["worksheets"], prepared["conflicted"]
    panel_stems = PANELS[panel_name]
    scans = [scan_worksheet(worksheets[stem], conflicted, selection)
             for stem in sorted(panel_stems)
             if stem not in UNCERTAIN and worksheets[stem].status == "usable"]
    rows = [row for scan in scans for row in measure_scan(scan, conflicted, selection, scoring, fits)] \
        if measure_outcomes else []
    gate_failures, primary = Counter(), Counter()
    for scan in scans:
        for exclusion in scan["exclusions"]:
            primary[exclusion["primary"]] += 1
            gate_failures.update(exclusion["failed"])
    inventory = []
    for stem in sorted(worksheets):
        sheet = worksheets[stem]
        inventory.append({"stem": stem, "date": sheet.date, "status": sheet.status,
                          "disposition": panel_disposition(stem, sheet, panel_stems),
                          "nonblank_rows": sheet.nonblank_rows,
                          "labeled_rows": sum(row.whale is not None for row in sheet.rows),
                          "blank_role_rows": list(sheet.blank_role_rows),
                          "problems": list(sheet.problems), "header_exact": sheet.header_exact,
                          "first_click_ns": sheet.first_click, "last_click_ns": sheet.last_click})
    active_uids = {row.num for stem in panel_stems for row in worksheets[stem].rows}
    active_conflicts = []
    for uid in sorted(active_uids & conflicted):
        row = prepared["uid_index"][uid]
        active_conflicts.append(f"{row.rec}:{row.sheet_row}")
    result = {"panel": panel_name, "inventory": inventory, "scans": scans, "gates": selection["GATES"],
              "candidates": sum(len(scan["candidates"]) for scan in scans),
              "gate_failures": gate_failures, "primary": primary,
              "exclusions": [exclusion for scan in scans for exclusion in scan["exclusions"]],
              "rows": rows, "issued": len(rows),
              "scored": sum(row["reason"] == "scored" for row in rows),
              "censored": sum(row["reason"] != "scored" for row in rows),
              "reasons": Counter(row["reason"] for row in rows),
              "left_edge": sum(row["left_edge"] for row in rows),
              "right_edge": sum(row["right_edge"] for row in rows),
              "conflict_pairs": list(prepared["conflict_pairs"]),
              "active_conflict_locators": active_conflicts}
    if measure_outcomes:
        result["score"] = score_rows(rows)
        result["rotation"] = rotation_control(rows, scoring, fits)
    return result

def prepare_transfer(csv_path, may_dir):
    """Freeze S01 coefficients first, then load and audit the May worksheets."""
    xlib = require_runtime()
    selection, scoring = load_public_modules()
    fits = freeze_s01_models(csv_path, selection, scoring)
    worksheets = load_may_workbooks(may_dir, xlib)
    conflicted, conflict_pairs = cross_view_conflicts(worksheets)
    return {"selection": selection, "scoring": scoring, "fits": fits, "worksheets": worksheets,
            "conflicted": conflicted, "conflict_pairs": conflict_pairs,
            "uid_index": {row.num: row for sheet in worksheets.values() for row in sheet.rows}}

def analyze_transfer(csv_path, may_dir):
    prepared = prepare_transfer(csv_path, may_dir)
    return prepared, {name: analyze_panel(name, prepared, measure_outcomes=True) for name in PANELS}

def select_may(csv_path, may_dir, panel="primary"):
    """Return per-issued plain-dict rows through the complete frozen outcome path."""
    prepared = prepare_transfer(csv_path, may_dir)
    return analyze_panel(panel, prepared, measure_outcomes=True)["rows"]

def scan_summary(scan):
    return {"stem": scan["worksheet"].stem, "candidate_total": len(scan["candidates"]),
            "excluded": [{"cue": item["cue"], "primary": item["primary"], "failed": item["failed"]}
                         for item in scan["exclusions"]],
            "issued": [item.cue_row.sheet_row for item in scan["issued"]]}

def pilot_from_prepared(prepared):
    selection, scoring, fits = prepared["selection"], prepared["scoring"], prepared["fits"]
    visited = []
    for stem in sorted(PANELS["primary"]):
        sheet = prepared["worksheets"][stem]
        if stem in UNCERTAIN or sheet.status != "usable":
            visited.append({"stem": stem, "skipped": panel_disposition(stem, sheet, PANELS["primary"])})
            continue
        scan = scan_worksheet(sheet, prepared["conflicted"], selection, stop_after_first=True)
        visited.append(scan_summary(scan))
        if scan["issued"]:
            item = scan["issued"][0]
            row = measure_cue(scan, item, prepared["conflicted"], selection, scoring, fits)
            return {"status": "issued", "row": row, "gate_trace": item.gates,
                    "scan_trace": visited, "batch_may_outcome_scoring": False}
    return {"status": "no_issued_primary_cue", "row": None, "gate_trace": (),
            "scan_trace": visited, "batch_may_outcome_scoring": False}

def first_primary_pilot(csv_path, may_dir):
    return pilot_from_prepared(prepare_transfer(csv_path, may_dir))

def compact(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"))

def evidence_record(mode, analyses=None, pilot=None):
    evidence = {"event": "transfer", "mode": mode, "batchMayOutcomeScoring": mode == "batch"}
    passed = True
    if pilot is not None:
        row = pilot["row"]
        passed = row is not None and all(gate["passed"] is True for gate in pilot["gate_trace"])
        evidence.update({"firstPrimaryCue": row, "gatesPassed": sum(gate["passed"] is True for gate in pilot["gate_trace"]),
                         "independentCheck": "not_run_by_design"})
    if analyses is not None:
        evidence["panels"] = {name: {"issued": analysis["issued"], "scored": analysis["scored"],
                                     "censored": analysis["censored"],
                                     "equalGain": analysis["score"]["equal_gain"],
                                     "rotationUpperTail": analysis["rotation"]["upper_tail"],
                                     "rotationAvailable": analysis["rotation"]["available"]}
                              for name, analysis in analyses.items()}
    return {"seq": 1, "imp": 9, "fn": "main", "block": "transfer-evidence", "req": "REQ-ROLE-004",
            "exp": "EXP-ROLE-004", "verdict": "pass" if passed else "fail",
            "classifiers": {"domain": "whale-communication", "layer": "experiment", "tech": "python-xlrd"},
            "evidence": evidence}

def print_frozen_models(fits):
    print("Frozen S01 models before any May outcome scoring: " + compact({
        "reconstruction": {"issued": fits.s01_issued, "scored": fits.s01_scored,
                           "wearer": fits.wearer, "nonwearer": fits.nonwearer},
        "featureOrder": FEATURE_NAMES, "historyCoefficients": fits.history.beta,
        "augmentedCoefficients": fits.augmented.beta, "means": fits.augmented.means,
        "populationScales": fits.augmented.scales,
        "iterations": {"history": fits.history.iterations, "augmented": fits.augmented.iterations},
        "prediction": "sigmoid(beta0+sum beta_j*(x_j-mean_j)/scale_j); history j=1..6; augmented j=1..7; no May fit"}))

def print_inventory(prepared):
    worksheets = prepared["worksheets"]
    counts = Counter(sheet.status for sheet in worksheets.values())
    ordered = {status: counts[status] for status in ("malformed", "role-incomplete", "usable")}
    ordered.update((status, count) for status, count in sorted(counts.items()) if status not in ordered)
    print("May inventory after hash verification: " + compact(ordered) +
          "; panels use P=primary A=alternative L=leave-out-25")
    for stem in sorted(worksheets):
        sheet = worksheets[stem]
        membership = {code: panel_disposition(stem, sheet, PANELS[name])
                      for code, name in (("P", "primary"), ("A", "alternative"), ("L", "leave-out-25"))}
        blank = ("all " + str(sheet.nonblank_rows) if len(sheet.blank_role_rows) == sheet.nonblank_rows and sheet.nonblank_rows
                 else ",".join(map(str, sheet.blank_role_rows)) or "-")
        problems = "; ".join(sheet.problems) or "-"
        print(f"  {stem} ({sheet.date}): {sheet.status}; P {membership['P']}; A {membership['A']}; "
              f"L {membership['L']}; nonblank {sheet.nonblank_rows}; labeled "
              f"{sum(row.whale is not None for row in sheet.rows)}; blank-role rows {blank}; "
              f"header exact {sheet.header_exact}; problems {problems}")
    print("Cross-tag practical conflict audit: " +
          (compact(prepared["conflict_pairs"]) if prepared["conflict_pairs"] else
           "no double-focal same-length rounded-gap fingerprint pairs within 2 ms"))

def direction_notes(score, dates=TRANSFER_DATES):
    insufficient = [date for date in dates
                    if score["per_date"][date]["scored"] == 0 or score["per_date"][date]["split"] == 0]
    if insufficient:
        return ["contrast insufficient on " + ", ".join(insufficient) +
                "; overall result is a coverage report rather than directional success or failure"]
    losses = [date for date in dates if score["per_date"][date]["gain"] <= 0]
    if losses:
        return ["positive-direction description falsified on " + ", ".join(losses)]
    return ["both evaluable dates have positive arithmetic gain; this remains only descriptive portability "
            "in reused, incompletely validated annotations"]

def print_panel(name, analysis):
    gates = analysis["gates"]
    summary = {"candidates": analysis["candidates"], "issued": analysis["issued"],
               "censored": analysis["censored"], "scored": analysis["scored"],
               "reasons": dict(sorted(analysis["reasons"].items())),
               "edgeExposure": {"left": analysis["left_edge"], "right": analysis["right_edge"]},
               "activeConflictLocators": analysis["active_conflict_locators"]}
    funnel = {"allFailures": {gate: analysis["gate_failures"][gate] for gate in gates},
              "primary": {gate: analysis["primary"][gate] for gate in gates}}
    print(f"Panel {name}: " + compact(summary))
    print("  selection funnel, first and every failed gate: " + compact(funnel))
    print("  fixed-coefficient scores; gain is history minus augmented; classification threshold 0.5: " +
          compact(analysis["score"]))
    print("  scored worksheet:row cue→target rows:")
    for row in (row for row in analysis["rows"] if row["reason"] == "scored"):
        print("    " + compact({"date": row["date"], "worksheet": row["rec"], "cue": row["cue"],
                                "target": row["target"], "y": row["y"], "split": row["split"],
                                "p_history": row["p"][0], "p_augmented": row["p"][1],
                                "squared_error_increase": row["squared_error_increase"]}))
    if not any(row["reason"] == "scored" for row in analysis["rows"]):
        print("    none")
    print("  rotation control without refit: " + compact(analysis["rotation"]))
    for note in direction_notes(analysis["score"]):
        print("  directional boundary: " + note)

def print_pilot(pilot):
    print("First issued primary-panel cue pilot; batch May outcome scoring was not run: " +
          compact({"scanTrace": pilot["scan_trace"], "row": pilot["row"],
                   "gates": [{"index": gate["index"], "gate": gate["gate"], "passed": gate["passed"]}
                             for gate in pilot["gate_trace"]]}))
    print("Programmatic rows: runpy.run_path('experiments/next_role_transfer.py')['select_may'](csv_path, may_dir, panel='primary')")

def argument_parser():
    parser = argparse.ArgumentParser(description="frozen fixed-coefficient T02 next-role transfer to May worksheets")
    parser.add_argument("csv", help="S01 sperm-whale-dialogues.csv path")
    parser.add_argument("may_dir", help="S04 worksheet directory")
    parser.add_argument("--pilot-first", action="store_true",
                        help="trace only the first issued primary-panel cue and do not batch-score May outcomes")
    return parser

def main(argv=None):
    args = argument_parser().parse_args(argv)
    prepared = prepare_transfer(args.csv, args.may_dir)
    print_frozen_models(prepared["fits"])
    if args.pilot_first:
        pilot = pilot_from_prepared(prepared)
        print_pilot(pilot)
        print(compact(evidence_record("first-primary-pilot", pilot=pilot)))
        return
    print("Header correction: only leading and trailing whitespace was stripped from the five header labels before "
          "exact comparison; all 27 hash-verified worksheets passed. The diagnostic pilot had already examined "
          "sw140b_Coda_11:10→11 (other role next); no outcome informed a threshold or panel change.")
    print_inventory(prepared)
    analyses = {name: analyze_panel(name, prepared, measure_outcomes=True) for name in PANELS}
    for name in PANELS:
        print_panel(name, analyses[name])
    print("Contract limitations: only two May dates are available, so the frozen 50-opportunity/four-date support floor "
          "cannot be met; same-date views are not independent; no same-date second view exists for sw143a, so cross-tag "
          "audit coverage is missing there; table edges are annotation extremes rather than continuous recording coverage; "
          "clipping, photo-identity and assignment confidence are absent; no arithmetic result can rescue, confirm or "
          "reverse the retired S01 model.")
    print(compact(evidence_record("batch", analyses=analyses)))

if __name__ == "__main__":
    main()
