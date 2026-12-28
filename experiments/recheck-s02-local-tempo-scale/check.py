"""Independently rebuild the S02 test with graph traversal and decimal arithmetic."""

import argparse
from collections import Counter, defaultdict
from csv import reader
from datetime import date
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from hashlib import sha256
import json
from math import isclose
from pathlib import Path
from random import Random

EXPECTED = "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"
EMPTY = {"", "NA", "#N/A", "NaN"}


def connect(graph, a, b):
    graph[a].add(b)
    graph[b].add(a)


def components(graph):
    remaining = set(graph)
    while remaining:
        stack = [remaining.pop()]
        group = set(stack)
        while stack:
            node = stack.pop()
            neighbors = graph[node] & remaining
            remaining.difference_update(neighbors)
            group.update(neighbors)
            stack.extend(neighbors)
        yield group


def load(path):
    if sha256(path.read_bytes()).hexdigest() != EXPECTED:
        raise ValueError("Input digest does not match S02 v2")
    graph = defaultdict(set)
    rows, invalid, rejects = [], set(), defaultdict(list)
    with path.open(encoding="utf-8-sig", newline="") as handle:
        source = reader(handle)
        columns = next(source)
        fields = "date year grpvar loc clan_name coda_type coda_number nclicks ICI1"
        indices = [columns.index(name) for name in fields.split()]
        for number, tokens in enumerate(source, 2):
            raw, year, rep, place, clan, kind, identifier, n, start = indices
            stamp, yr, group, area, dialect, form, event, count = [
                tokens[index].strip() for index in (raw, year, rep, place, clan, kind, identifier, n)
            ]
            try:
                day = date.fromisoformat(stamp)
                resolved = day.isoformat() == stamp and day.year == int(yr)
            except ValueError:
                resolved = False
            repertoire = ("r", group)
            if not resolved:
                rejects["unresolved_date"].append(number)
                if group not in EMPTY:
                    invalid.add(repertoire)
                continue
            if group in EMPTY:
                rejects["missing_repertoire"].append(number)
                continue
            connect(graph, ("d", day), repertoire)
            rows.append((number, day, repertoire, area, dialect, form, count, event, tokens[start:]))

    bad_dates = {
        node[1]
        for component in components(graph)
        if component & invalid
        for node in component
        if node[0] == "d"
    }
    usable = [row for row in rows if row[1] not in bad_dates]
    rejects["linked_unresolved_date"] = [row[0] for row in rows if row[1] in bad_dates]
    panel_reps = defaultdict(set)
    clans = set("FP PALI PO REG RI SH SI".split())
    for _, day, group, area, dialect, *_ in usable:
        if area in EMPTY:
            continue
        connect(graph, ("d", day), ("c", (area, day.year)))
        if dialect in clans:
            panel_reps[day, area, dialect].add(group)
    campaigns = {}
    for component in components(graph):
        keys = sorted(node[1] for node in component if node[0] == "c")
        if keys:
            date0 = min(node[1] for node in component if node[0] == "d")
            campaigns.update((key, (date0.isoformat(), tuple(keys))) for key in keys)

    panels = {key for key in panel_reps if len(panel_reps[key]) == 1}
    events = defaultdict(list)
    for number, day, group, area, dialect, form, count, event, gaps in usable:
        panel = day, area, dialect
        if area in EMPTY or dialect not in clans:
            rejects["invalid_panel_metadata"].append(number)
        elif panel not in panels:
            rejects["ambiguous_panel_repertoire"].append(number)
        elif form in EMPTY or event in EMPTY:
            rejects["missing_type_or_call_id"].append(number)
        else:
            try:
                n = int(count)
            except ValueError:
                n = -1
            if n not in range(3, 11):
                rejects["invalid_click_count"].append(number)
                continue
            try:
                core = tuple(Decimal(gap.strip()) for gap in gaps[:n - 1])
                trailing = (Decimal(gap.strip()) for gap in gaps[n - 1:] if gap.strip() not in EMPTY)
                valid = min(core) > 0 and all(gap.is_finite() for gap in core)
                valid = valid and all(gap == 0 for gap in trailing)
            except InvalidOperation:
                valid = False
            if valid:
                events[day, group, event].append((number, panel, (n, form), core))
            else:
                rejects["invalid_gaps"].append(number)

    kept = []
    for views in events.values():
        if any(view[1:] != views[0][1:] for view in views[1:]):
            rejects["conflicting_id"].extend(view[0] for view in views)
        else:
            kept.append(views[0])
            rejects["repeated_id"].extend(view[0] for view in views[1:])
    return sorted(kept), panels, campaigns, {key: sorted(vals) for key, vals in rejects.items() if vals}


def average(values):
    values = list(values)
    return sum(values) / len(values)


def center(rows, precision):
    tally = []
    for column in zip(*(row[1] for row in rows)):
        if precision:
            grid = Decimal("0.001")
            column = [max(grid, item.quantize(grid, rounding=ROUND_HALF_UP)) for item in column]
        ordered = sorted(column)
        tally.append((ordered[len(ordered) // 2] + ordered[(len(ordered) - 1) // 2]) / 2)
    return tally


def fit(panels, precision):
    source0, source1, target0, target1 = (center(rows, precision) for rows in panels)
    source0_sum, source1_sum = sum(source0), sum(source1)
    delta = (source1_sum - source0_sum) / len(source0)
    adjusted = [[], [], []]
    for gap in target0:
        adjusted[0].append(gap * source1_sum / source0_sum)
        adjusted[1].append(gap + delta)
        adjusted[2].append(gap)
    loss = [
        float(sum(abs(value - truth) for value, truth in zip(pred, target1)) / sum(target0))
        for pred in adjusted
    ]
    return {
        "rows": [[line for line, _ in rows] for rows in panels],
        "losses": loss,
        "observed": list(map(float, target1)),
        "forecasts": [list(map(float, pred)) for pred in adjusted],
        "nonpositive_additive": sum(gap <= 0 for gap in adjusted[1]),
    }


def reconstruct(eligible, panels, campaigns, retaining):
    annotation = defaultdict(lambda: defaultdict(list))
    seen = set()
    duplicates = []
    for line, panel, form, values in eligible:
        reference = panel[0], values
        if reference in seen:
            duplicates.append(line)
            if not retaining:
                continue
        annotation[panel][form].append((line, values))
        seen.add(reference)
    spans = defaultdict(dict)
    for panel in panels:
        day, area, clan = panel
        spans[area, day.year, clan][day] = annotation[panel]
    primary, split, rounded, inventory = {}, {}, {}, {}
    for (area, year, clan), sets in spans.items():
        block = campaigns[area, year]
        days = sorted(sets)
        for index, later in enumerate(days):
            for earlier in reversed(days[:index]):
                if (later - earlier).days > 7:
                    break
                pair = earlier.isoformat(), later.isoformat(), area, clan
                early, late = sets[earlier], sets[later]
                shared = early.keys() & late.keys()
                eligible_types = {form for form in shared if len(early[form]) >= 2 and len(late[form]) >= 2}
                n_primary = n_split = 0
                for target in eligible_types:
                    for donor in eligible_types:
                        if abs(target[0] - donor[0]) >= 2:
                            targets = early[donor], late[donor], early[target], late[target]
                            key = pair, block, target, donor
                            primary[key] = fit(targets, False)
                            if not retaining:
                                rounded[key] = fit(targets, True)
                            n_primary += 1
                    if len(early[target]) >= 4 and len(late[target]) >= 4:
                        n_split += 1
                        targets = (
                            early[target][::2], late[target][::2],
                            early[target][1::2], late[target][1::2],
                        )
                        split[pair, block, target, target] = fit(targets, False)
                inventory[pair] = (block, len(shared), len(eligible_types), n_primary, n_split)
    return primary, split, rounded, inventory, duplicates


def collapse(values):
    return tuple(average(column) for column in zip(*values))


def recount(cases):
    by_block = defaultdict(lambda: defaultdict(lambda: defaultdict(list)))
    count = Counter()
    for (pair, block, target, _), row in cases.items():
        by_block[block][pair][target].append(row["losses"])
        count[block] += 1
    if not by_block:
        return {"cases": 0, "blocks": 0, "date_pairs": 0}
    losses = {
        key: collapse(collapse(collapse(donors) for donors in targets.values()) for targets in pairs.values())
        for key, pairs in by_block.items()
    }
    roster = sorted(losses)
    largest = min(roster, key=lambda block: (-count[block], block))
    total = collapse(losses.values())

    def gain(row):
        return row[1] - row[0], row[2] - row[0]

    means = [gain(losses[block]) for block in roster]
    rng = Random(20261226)
    runs = [collapse(means[rng.randrange(len(roster))] for _ in roster) for _ in range(10000)]
    quantiles = []
    for column in zip(*runs):
        sorted_col = sorted(column)
        quantiles.append([sorted_col[124], sorted_col[9874]])
    leave_out = [
        gain(collapse(loss for block, loss in losses.items() if block != removed))
        for removed in roster
    ] if len(roster) >= 2 else []
    pair = {key[0] for key in cases}
    date_pairs = {key[:2] for key in pair}
    wins = []
    for comparison in (1, 2):
        outcome = Counter()
        for row in cases.values():
            scale, *alternatives = row["losses"]
            delta = alternatives[comparison - 1] - scale
            outcome[0 if delta > 1e-12 else 2 if delta < -1e-12 else 1] += 1
        wins.append([outcome[key] for key in range(3)])
    return {
        "cases": len(cases),
        "blocks": len(roster),
        "date_pairs": len(date_pairs),
        "dates": len({day for left, right in date_pairs for day in (left, right)}),
        "pair_clans": len(pair),
        "campaigns": len({(key[2], key[0][:4]) for key in pair}),
        "clans": dict(Counter(key[0][-1] for key in cases)),
        "losses": total,
        "gains": gain(total),
        "intervals": quantiles,
        "win_tie_loss": wins,
        "nonpositive_additive_cases": sum(row["nonpositive_additive"] > 0 for row in cases.values()),
        "busiest_cases": count[largest],
        "without_busiest": leave_out[roster.index(largest)] if leave_out else None,
        "leave_out_ranges": [[min(column), max(column)] for column in zip(*leave_out)],
        "leave_out": leave_out,
    }


def same(actual, expected, path="audit"):
    if isinstance(actual, dict):
        if actual.keys() != expected.keys():
            raise ValueError(f"Mismatched keys in {path}")
        for key, value in actual.items():
            same(value, expected[key], f"{path}.{key}")
    elif isinstance(actual, (list, tuple)):
        if len(actual) != len(expected):
            raise ValueError(f"Mismatched length in {path}")
        for index, (value, reference) in enumerate(zip(actual, expected)):
            same(value, reference, f"{path}[{index}]")
    elif isinstance(actual, float):
        if not isclose(actual, expected, rel_tol=0, abs_tol=1e-12):
            raise ValueError(f"Mismatched value in {path}")
    elif actual != expected:
        raise ValueError(f"Mismatched value in {path}")


def compare(source, summaries, panels, inventory, excluded):
    same(summaries, source["summary"], "summary")
    same(excluded, source["excluded_rows"], "excluded rows")
    expected_inventory = {}
    for row in source["candidate_pairs"]:
        first, rest = row["block"]
        expected_inventory[tuple(row["pair"])] = (
            (first, tuple(map(tuple, rest))), row["shared"], row["supported"], row["primary"], row["repeatable"]
        )
    same(inventory, expected_inventory, "candidate pairs")
    for name, cases in panels.items():
        expected = {}
        for row in source["cases"][name]:
            first, rest = row["block"]
            key = tuple(row["pair"]), (first, tuple(map(tuple, rest))), tuple(row["target"]), tuple(row["donor"])
            expected[key] = {
                field: row[field]
                for field in ("rows", "forecasts", "observed", "losses", "nonpositive_additive")
            }
        same(cases, expected, name)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("--compare-private-cases", "--cases", type=Path)
    args = parser.parse_args()
    eligible, contexts, campaigns, excluded = load(args.input)
    primary, calibration, rounded, inventory, equal = reconstruct(eligible, contexts, campaigns, False)
    retained, retained_calibration, *_ = reconstruct(eligible, contexts, campaigns, True)
    excluded["equal_vectors"] = equal
    overlap = {key[0] for key in primary}
    panels = {
        "primary": primary,
        "calibration": calibration,
        "calibration_overlap": {key: row for key, row in calibration.items() if key[0] in overlap},
        "calibration_additional": {key: row for key, row in calibration.items() if key[0] not in overlap},
        "retained_equal": retained,
        "retained_equal_calibration": retained_calibration,
        "rounded": rounded,
    }
    analysis = {name: recount(values) for name, values in panels.items()}
    result = analysis["primary"]
    if result["blocks"] < 8 or result["date_pairs"] < 12:
        verdict = "insufficient coverage"
    elif min(high for _, high in result["intervals"]) < 0.01:
        verdict = "useful scale transfer retired"
    elif (min(result["gains"]) >= 0.01 and min(result["without_busiest"]) >= 0.01
          and min(low for low, _ in result["intervals"]) > 0):
        verdict = "useful scale transfer"
    else:
        verdict = "inconclusive"
    summary = {
        "source_rows": len(eligible) + sum(map(len, excluded.values())) - len(equal),
        "accepted_rows": len(eligible) - len(equal),
        "panels": len(contexts),
        "exclusions": {name: len(lines) for name, lines in excluded.items()},
        "candidate_pair_clans": len(inventory),
        "no_common_form": sum(shared == 0 for _, shared, _, _, _ in inventory.values()),
        "common_form_without_two_each": sum(shared > 0 and supported == 0 for _, shared, supported, _, _ in inventory.values()),
        "no_separated_supported_forms": sum(supported > 0 and count == 0 for _, _, supported, count, _ in inventory.values()),
        "verdict": verdict,
        "analysis": analysis,
    }
    print(json.dumps(summary, indent=2))
    if args.compare_private_cases:
        source = json.loads(args.compare_private_cases.read_text(encoding="utf-8"))
        compare(source, summary, panels, inventory, excluded)
    print("VERIFY: PASS")


if __name__ == "__main__":
    main()
