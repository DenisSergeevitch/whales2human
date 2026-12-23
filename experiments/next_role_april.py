# <module_header>
#   <purpose>Replays frozen fixed-coefficient T02 next-role models on the separate sw103a April deployment without May data</purpose>
#   <classifiers>
#     <domain>whale-communication</domain>
#     <layer>experiment</layer>
#     <tech>python-stdlib-runpy</tech>
#   </classifiers>
#   <invariants>
#     <inv id="INV-ROLE-05" req="REQ-ROLE-005" exp="EXP-ROLE-005" checks="SHA-verified S01 and S22 sw103a inputs yield deterministic plain-dict rows with frozen probabilities, complete funnel accounting, Brier scores and fixed-model rotations" proof="log:april" />
#   </invariants>
#   <modulemap>
#     <symbol name="read_april">Parses only hash-verified sw103a rows into the public Row structure</symbol>
#     <symbol name="scan_rec">Applies the seven frozen gates in one exact REC through public helpers</symbol>
#     <symbol name="analyze_april">Builds the fixed S01 models, April rows, scores and rotation control</symbol>
#     <symbol name="select_april">Returns plain per-row dictionaries with features and both probabilities</symbol>
#     <symbol name="main">Runs the frozen two-argument CLI and prints the complete report</symbol>
#   </modulemap>
#   <grep_summary>next role april, sw103a, S22, fixed coefficients, split five, runpy, integer nanoseconds, Brier, rotation control</grep_summary>
#   <structure>▶ verify hashes+fit S01 → ○ sw103a REC∋candidate: 〈seven frozen gates ? exclude/issue〉 → ⊕ x+p plain dicts → ∑ Brier+999 rotations → ⚡ log:april → ⎋ report</structure>
#   <changes>uses the shared frozen S01 fit and gate evaluator while preserving the readable April replay outputs</changes>
# </module_header>
"""Fixed-coefficient T02 replay on S22 sw103a.

Programmatic access::
    rows = runpy.run_path("experiments/next_role_april.py")["select_april"](s01_csv, s22_csv)
Each row is a plain dict containing cue, target, y, reason, x features and p probabilities.
"""
import csv
import hashlib
import json
import math
import runpy
import sys
from collections import Counter, defaultdict
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP, localcontext
from pathlib import Path

NS = 1_000_000_000
MS = 1_000_000
S22_SHA256 = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
APRIL_DATE = "2016-04-12"
FEATURE_NAMES = (
    "wearer recency s", "wearer prior onset gap s", "wearer starts 30 s", "other starts 30 s",
    "cue duration ms", "first gap ms", "split flag",
)


def integer_decimal(text, positive=True):
    try:
        value = Decimal(text)
    except (InvalidOperation, TypeError, ValueError) as error:
        raise ValueError("not an integer-valued decimal") from error
    if not value.is_finite() or value != value.to_integral_value() or (positive and value <= 0):
        raise ValueError("invalid integer-valued decimal")
    return int(value)


def rounded_ns(text, positive=False):
    try:
        with localcontext() as context:
            context.prec = 50
            value = Decimal(text)
            scaled = (value * NS).quantize(Decimal("1"), rounding=ROUND_HALF_UP)
    except (InvalidOperation, TypeError, ValueError) as error:
        raise ValueError("not a finite decimal") from error
    if not value.is_finite() or (positive and (value <= 0 or scaled <= 0)):
        raise ValueError("invalid decimal seconds")
    return int(scaled)


def read_april(path, selection):
    path = Path(path)
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    if digest != S22_SHA256:
        raise ValueError(f"{path.name} differs from frozen S22 revision aab40e2")
    inventory = {}
    groups = defaultdict(list)
    total = 0
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for num, raw in enumerate(csv.DictReader(stream), 1):
            rec = raw.get("REC") or ""
            if not rec.startswith("sw103a"):
                continue
            total += 1
            entry = inventory.setdefault(rec, {"rows": 0, "valid": 0, "problems": []})
            entry["rows"] += 1
            try:
                n = integer_decimal(raw["nClicks"])
                whale = integer_decimal(raw["Whale"])
                focal = integer_decimal(raw["Focal"], positive=False)
                if focal not in (0, 1) or (whale == 1) != (focal == 1):
                    raise ValueError("Whale 1 is not equivalent to Focal 1")
                start = rounded_ns(raw["TsTo"])
                gaps = tuple(rounded_ns(raw[f"ICI{index}"], positive=True) for index in range(1, n))
            except (KeyError, TypeError, ValueError) as error:
                entry["problems"].append((num, str(error)))
                continue
            clicks = tuple(start + sum(gaps[:index]) for index in range(n))
            row = selection["Row"](num, rec, rec[:6], APRIL_DATE, whale, n, start, gaps, clicks)
            groups[rec].append(row)
            entry["valid"] += 1
    malformed = {rec: entry["problems"] for rec, entry in inventory.items() if entry["problems"]}
    groups = {
        rec: sorted(rows, key=lambda row: (row.start, row.num))
        for rec, rows in groups.items()
        if rec not in malformed
    }
    for rec, entry in inventory.items():
        entry["scanned"] = rec in groups
    return {"sha256": digest, "total": total, "inventory": inventory, "malformed": malformed, "groups": groups}


def scan_rec(rec, rows, selection, transfer):
    times = sorted((click, row.num) for row in rows for click in row.clicks)
    candidates = sorted(
        (row for row in rows if row.whale != 1),
        key=lambda row: (row.clicks[4] if row.n >= 5 else row.start, row.num),
    )
    issued = []
    exclusions = []
    last_a5 = None
    conflicted = set()
    for cue in candidates:
        evaluation = transfer["evaluate_gates"](cue, rows, times, conflicted, last_a5, selection)
        failed = list(evaluation["failed"])
        a5 = evaluation["a5"]
        if failed:
            exclusions.append({
                "rec": rec, "cue": cue.num, "primary": selection["GATES"][failed[0]],
                "failed": [selection["GATES"][index] for index in failed],
            })
            continue
        last_a5 = a5
        b1, b0 = evaluation["history"]
        target, y, reason = selection["measure_outcome"](a5, rows, times, conflicted)
        issued.append({
            "date": cue.date, "rec": rec, "cue": cue.num, "target": target, "y": y, "reason": reason,
            "x": selection["features"](cue, a5, b1, b0, rows), "a1_ns": cue.start, "a5_ns": a5,
        })
    return {"rec": rec, "rows": len(rows), "candidates": len(candidates), "issued": issued, "exclusions": exclusions}


def load_modules():
    here = Path(__file__).resolve()
    names = ("next_role.py", "next_role_score.py", "next_role_transfer.py")
    return tuple(runpy.run_path(str(here.with_name(name))) for name in names)


def mean(values):
    values = list(values)
    return math.fsum(values) / len(values) if values else None


def score_part(rows):
    if not rows:
        return None
    history = mean((row["p"][0] - row["y"]) ** 2 for row in rows)
    augmented = mean((row["p"][1] - row["y"]) ** 2 for row in rows)
    return {
        "n": len(rows), "wearer": sum(row["y"] for row in rows), "nonwearer": sum(1 - row["y"] for row in rows),
        "split": sum(row["split"] for row in rows), "nonsplit": sum(1 - row["split"] for row in rows),
        "history": history, "augmented": augmented, "gain": history - augmented,
        "errors_history": sum((row["p"][0] >= 0.5) != bool(row["y"]) for row in rows),
        "errors_augmented": sum((row["p"][1] >= 0.5) != bool(row["y"]) for row in rows),
    }


def summarize(rows):
    scored = [row for row in rows if row["reason"] == "scored"]
    return {
        "scored": len(scored), "overall": score_part(scored),
        "by_split": {str(split): score_part([row for row in scored if row["split"] == split]) for split in (0, 1)},
    }


def analyze_april(s01_csv, s22_csv):
    selection, scoring, transfer = load_modules()
    fits = transfer["freeze_s01_models"](s01_csv, selection, scoring)
    data = read_april(s22_csv, selection)
    scans = [scan_rec(rec, data["groups"][rec], selection, transfer) for rec in sorted(data["groups"])]
    rows = [row for scan in scans for row in scan["issued"]]
    for row in rows:
        row["p"] = [scoring["predict"](fits.history, row["x"]), scoring["predict"](fits.augmented, row["x"])]
        row["split"] = int(row["x"][6])
        row["squared_error_increase"] = None
        if row["reason"] == "scored":
            row["squared_error_increase"] = (row["p"][1] - row["y"]) ** 2 - (row["p"][0] - row["y"]) ** 2
    rotation = transfer["rotation_control"](rows, scoring, fits, dates=(APRIL_DATE,))
    return {
        "selection": selection, "fits": fits, "data": data, "scans": scans, "rows": rows,
        "score": summarize(rows), "rotation": rotation,
    }


def select_april(s01_csv, s22_csv):
    return analyze_april(s01_csv, s22_csv)["rows"]


def fmt(value):
    return "unavailable" if value is None else format(value, ".15g")


def funnel_accounting(result):
    exclusions = [item for scan in result["scans"] for item in scan["exclusions"]]
    all_failures = Counter()
    primary = Counter()
    for item in exclusions:
        primary[item["primary"]] += 1
        all_failures.update(item["failed"])
    gates = result["selection"]["GATES"]
    return {
        "candidates": sum(scan["candidates"] for scan in result["scans"]),
        "allFailures": {gate: all_failures[gate] for gate in gates},
        "primary": {gate: primary[gate] for gate in gates},
        "issued": len(result["rows"]), "scored": result["score"]["scored"],
        "censored": len(result["rows"]) - result["score"]["scored"],
    }


def rec_accounting(result):
    gates = result["selection"]["GATES"]
    accounting = []
    for scan in result["scans"]:
        accounting.append({
            "rec": scan["rec"], "rows": scan["rows"], "candidates": scan["candidates"],
            "issued": len(scan["issued"]),
            "scored": sum(row["reason"] == "scored" for row in scan["issued"]),
            "censored": sum(row["reason"] != "scored" for row in scan["issued"]),
            "excluded": {
                gate: [item["cue"] for item in scan["exclusions"] if item["primary"] == gate]
                for gate in gates
            },
        })
    return accounting


def print_report(result):
    fits = result["fits"]
    data = result["data"]
    rows = result["rows"]
    print("Frozen fixed-model T02 next-role replay on S22 sw103a (12 April 2016); exploratory, separate from May")
    model_report = {
        "reconstruction": {"issued": fits.s01_issued, "scored": fits.s01_scored, "wearer": fits.wearer, "nonwearer": fits.nonwearer},
        "s01Sha256": result["selection"]["SHA256"],
        "featureOrder": FEATURE_NAMES,
        "historyCoefficients": fits.history.beta,
        "augmentedCoefficients": fits.augmented.beta,
        "means": fits.augmented.means,
        "populationScales": fits.augmented.scales,
    }
    print("Frozen S01 models: " + json.dumps(model_report, sort_keys=True))
    print(f"S22 SHA-256 verified: {data['sha256']}; sw103a rows {data['total']}; "
          f"RECs {len(data['inventory'])}; malformed RECs excluded {len(data['malformed'])}")
    print("Inventory: " + json.dumps(dict(sorted(data["inventory"].items())), sort_keys=True))
    print("Cross-tag audit: unavailable because sw103a is the only tag on this date; no conflicts are inferred.")
    print("Censoring: no_start means no annotated start in the horizon, not silence; table edges are not continuous coverage.")
    print("Selection funnel: " + json.dumps(funnel_accounting(result), sort_keys=True))
    print("Exact-REC accounting and primary exclusion locators: " + json.dumps(rec_accounting(result), sort_keys=True))
    print("Issued rows as JSON; every row carries original source-row locators, x features and p probabilities:")
    for row in rows:
        print("  " + json.dumps(row, sort_keys=True, separators=(",", ":")))
    print("Brier scores using frozen coefficients; overall is also the one-date equal-date value; gain is history minus augmented: "
          + json.dumps(result["score"], sort_keys=True))
    scored = [row for row in rows if row["reason"] == "scored"]
    misses = {
        name: [
            f"{row['rec']}:{row['cue']}->{row['target']}"
            for row in scored
            if (row["p"][index] >= 0.5) != bool(row["y"])
        ]
        for name, index in (("history", 0), ("augmented", 1))
    }
    print("Misses at 0.5: " + json.dumps(misses, sort_keys=True))
    print("Fixed-model rotation control within exact REC, seed 20261220: "
          + json.dumps(result["rotation"], sort_keys=True))
    overall = result["score"]["overall"]
    contrast = bool(overall and overall["split"] and overall["nonsplit"] and overall["wearer"] and overall["nonwearer"])
    if not contrast:
        decision = "coverage only: scored rows lack both opening classes or both outcome classes"
    elif overall["gain"] <= 0:
        decision = f"nonpositive gain {fmt(overall['gain'])} with full contrast contradicts descriptive improvement here"
    else:
        decision = f"positive arithmetic gain {fmt(overall['gain'])} is descriptive portability only, not confirmation"
    print("Interpretation boundary: " + decision)
    print("  one date cannot meet the four-date floor, establish hearing, validate identity or rehabilitate the retired S01 forecast")
    print("Callable access: runpy.run_path('experiments/next_role_april.py')['select_april'](s01_csv, s22_csv)")
    complete = all(
        len(row["x"]) == 7 and len(row["p"]) == 2 and all(math.isfinite(value) for value in row["p"])
        for row in rows
    )
    evidence = {
        "seq": 1, "imp": 9, "fn": "main", "block": "april-evidence", "req": "REQ-ROLE-005", "exp": "EXP-ROLE-005",
        "verdict": "pass" if complete else "fail",
        "classifiers": {"domain": "whale-communication", "layer": "experiment", "tech": "python-stdlib-runpy"},
        "evidence": {
            "event": "april", "s22Sha256": data["sha256"], "sw103aRows": data["total"],
            "recs": len(data["inventory"]), "malformedRecs": len(data["malformed"]),
            "issued": len(rows), "scored": result["score"]["scored"],
            "equalGain": None if overall is None else overall["gain"],
            "rotationDraws": result["rotation"]["draws"], "rotationAvailable": result["rotation"]["available"],
            "rowProbabilityContract": complete, "mayRowsScored": 0,
        },
    }
    print(json.dumps(evidence, sort_keys=True, separators=(",", ":")))


def main():
    if len(sys.argv) != 3:
        raise SystemExit(f"usage: python3.12 -I {Path(__file__).as_posix()} S01_CSV S22_CSV")
    if sys.version_info[:2] != (3, 12):
        raise RuntimeError(f"the frozen April replay requires Python 3.12, not {sys.version_info[:2]}")
    print_report(analyze_april(sys.argv[1], sys.argv[2]))


if __name__ == "__main__":
    main()
