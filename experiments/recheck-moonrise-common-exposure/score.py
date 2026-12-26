"""Recompute the T-2854 turn with common recorder-month exposure."""
import csv
import hashlib
import io
import json
import math
import subprocess
from collections import Counter, defaultdict

SOURCE = (
    "81602e3ff7b26fbbbe691744db5477ea72607e67:"
    "experiments/moonrise/results/cases.csv"
)
BLOB = "37fc4f15b838a6507d2ada4466693dff0291d12c"
EVENTS = ("rise", "set")
PANELS = ("both", "atlantic", "gulf")


def read_cases():
    raw = subprocess.check_output(["git", "show", SOURCE])
    blob_header = f"blob {len(raw)}\0".encode()
    if hashlib.sha1(blob_header + raw).hexdigest() != BLOB:
        raise ValueError("Published case blob differs from the plan")
    rows = list(csv.DictReader(io.StringIO(raw.decode("utf-8"))))
    seen = set()
    cells = defaultdict(lambda: defaultdict(list))
    for row in rows:
        if row["animal"] != "sperm" or row["time"] != "dark":
            continue
        sea, site, event = row["sea"], row["site"], row["event"]
        day = float(row["day"])
        observed, expected = float(row["after"]), float(row["expected"])
        key = (sea, site, event, day)
        if (sea not in PANELS[1:] or event not in EVENTS or not site
                or not math.isfinite(day) or key in seen
                or not 0 <= observed <= 1 or not 0 <= expected <= 1):
            raise ValueError(f"Invalid or duplicate case {key}")
        seen.add(key)
        month = math.floor((day - 5.6) / 29.530589)
        cells[sea, site, month][event].append(
            (observed, expected, math.floor(day + 0.5))
        )
    return rows, {
        key: {
            event: (
                len(cases),
                math.fsum(case[0] for case in cases),
                math.fsum(case[1] for case in cases),
                {case[2] for case in cases},
            )
            for event, cases in values.items()
        }
        for key, values in sorted(cells.items())
    }


def event_summary(cells, event):
    entries = [(key, values[event]) for key, values in cells.items() if event in values]
    return {
        "rows": sum(value[0] for _, value in entries),
        "sites": len({key[:2] for key, _ in entries}),
        "dates": len(set().union(*(value[3] for _, value in entries))),
        "months": len({key[2] for key, _ in entries}),
        "sea_months": len({(key[0], key[2]) for key, _ in entries}),
        "cells": len(entries),
        "observed": math.fsum(value[1] for _, value in entries),
        "expected": math.fsum(value[2] for _, value in entries),
    }


def difference(rise, setting):
    return None if rise is None or setting is None else (rise - setting) / 2


def compare(cells):
    full = {event: event_summary(cells, event) for event in EVENTS}
    common, excluded = {}, {"missing_crossing": Counter(), "zero_expected_sum": Counter()}
    for key, values in cells.items():
        if len(values) != len(EVENTS):
            reason = "missing_crossing"
        elif any(values[event][2] == 0 for event in EVENTS):
            reason = "zero_expected_sum"
        else:
            common[key] = values
            continue
        excluded[reason]["cells"] += 1
        for event, value in values.items():
            excluded[reason][event] += value[0]
    support = {event: event_summary(common, event) for event in EVENTS}
    overlap = {key: min(values[event][2] for event in EVENTS) for key, values in common.items()}
    total_overlap = math.fsum(overlap.values())
    weights = {key: value / total_overlap for key, value in overlap.items()}

    def turn_of(panel):
        changes = {
            event: value["observed"] / value["expected"] - 1 if value["expected"] else None
            for event, value in panel.items()
        }
        return {**changes, "turn": difference(changes["rise"], changes["set"])}

    def leverage(panel, totals):
        if any(totals[event]["expected"] == 0 for event in EVENTS):
            return None
        return math.fsum(
            abs(
                (values["rise"][2] if "rise" in values else 0) / totals["rise"]["expected"]
                - (values["set"][2] if "set" in values else 0) / totals["set"]["expected"]
            )
            for values in panel.values()
        ) / 2

    balanced = {
        event: math.fsum(
            weights[key] * (values[event][1] / values[event][2] - 1)
            for key, values in common.items()
        ) if common else None
        for event in EVENTS
    }
    balanced["turn"] = difference(balanced["rise"], balanced["set"])
    turns = {"full": turn_of(full), "common": turn_of(support), "balanced": balanced}
    full_leverage = leverage(cells, full)
    common_leverage = leverage(common, support)

    def largest(group):
        totals = Counter()
        for key, weight in weights.items():
            totals[group(key)] += weight
        return totals.most_common(1)[0] if totals else None

    full_turn, common_turn, balanced_turn = (turns[mode]["turn"] for mode in turns)
    return {
        "full": full,
        "common": support,
        "retained": {
            event: {
                metric: support[event][metric] / full[event][metric] if full[event][metric] else None
                for metric in ("rows", "expected")
            }
            for event in EVENTS
        },
        "excluded": {
            reason: {key: counts[key] for key in ("cells", *EVENTS)}
            for reason, counts in excluded.items()
        },
        "shared_cells": len(common),
        "largest_weights": {
            "cell": largest(lambda key: key),
            "site": largest(lambda key: key[:2]),
            "sea_month": largest(lambda key: (key[0], key[2])),
        },
        "effective_cells": 1 / math.fsum(w * w for w in weights.values()) if weights else None,
        "turns": turns,
        "support_contribution": None if common_turn is None else full_turn - common_turn,
        "weight_contribution": None if balanced_turn is None else common_turn - balanced_turn,
        "leverage": {"full": full_leverage, "common": common_leverage, "balanced": 0 if weights else None},
        "full_turn_nuisance_bound": abs(full_turn) / full_leverage if full_leverage else None,
    }


def influence(cells):
    sites = sorted({key[:2] for key in cells})
    months = sorted({(key[0], key[2]) for key in cells})
    by_station = [(f"{sea}/{site}", {k: v for k, v in cells.items() if k[:2] != (sea, site)})
                  for sea, site in sites]
    by_block = [(f"{sea}/{month}–{month + 3}", {
        k: v for k, v in cells.items() if k[0] != sea or not month <= k[2] < month + 4
    }) for sea, month in months]
    report = {}
    for kind, deletions in (("recorder", by_station), ("four_month_block", by_block)):
        recalculated = [(name, compare(panel)) for name, panel in deletions]
        outcomes = {
            "balanced_turn": [(name, score["turns"]["balanced"]["turn"]) for name, score in recalculated],
            "weight_contribution": [(name, score["weight_contribution"]) for name, score in recalculated],
        }
        report[kind] = {}
        for measure, values in outcomes.items():
            known = sorted((value, name) for name, value in values if value is not None)
            report[kind][measure] = {
                "min": known[0] if known else None,
                "max": known[-1] if known else None,
                "undefined": len(values) - len(known),
                "deletions": len(values),
            }
    return report


def main():
    rows, cells = read_cases()
    result = {"case_blob": BLOB, "csv_rows": len(rows), "panels": {}}
    for name in PANELS:
        panel = {key: values for key, values in cells.items() if name == "both" or key[0] == name}
        result["panels"][name] = compare(panel)
        result["panels"][name]["influence"] = influence(panel)
    print(json.dumps(result, indent=2, ensure_ascii=True, allow_nan=False))


if __name__ == "__main__":
    main()
