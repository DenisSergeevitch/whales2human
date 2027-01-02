"""Score the registered S02 comparison on the pinned annotation table."""

import argparse
from collections import Counter, defaultdict
import csv
from datetime import date
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
from random import Random
from statistics import mean, median

DIGEST = "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"
CLANS = {"FP", "PALI", "PO", "REG", "RI", "SH", "SI"}
MISSING = {"", "NA", "#N/A", "NaN"}
TOLERANCE = 1e-12


class Links:
    def __init__(self):
        self.parents = {}

    def root(self, node):
        self.parents.setdefault(node, node)
        while node != self.parents[node]:
            self.parents[node] = self.parents[self.parents[node]]
            node = self.parents[node]
        return node

    def join(self, a, b):
        self.parents[self.root(b)] = self.root(a)


def day_of(raw_date, raw_year):
    try:
        value = date.fromisoformat(raw_date)
        if value.isoformat() == raw_date and value.year == int(raw_year):
            return value
    except ValueError:
        pass
    return None


def read_source(path):
    if sha256(path.read_bytes()).hexdigest() != DIGEST:
        raise ValueError("Unexpected S02 v2 SHA-256")
    dated, unresolved, excluded = [], set(), defaultdict(list)
    links = Links()
    with path.open(encoding="utf-8-sig", newline="") as source:
        for line, raw in enumerate(csv.DictReader(source), 2):
            row = {key: value.strip() for key, value in raw.items()}
            day = day_of(row["date"], row["year"])
            repertoire = row["grpvar"]
            if day is None:
                excluded["unresolved_date"].append(line)
                if repertoire not in MISSING:
                    unresolved.add(repertoire)
            elif repertoire in MISSING:
                excluded["missing_repertoire"].append(line)
            else:
                links.join(("day", day), ("repertoire", repertoire))
                dated.append((line, day, row))
    bad = {links.root(("repertoire", group)) for group in unresolved}
    clean = []
    repertoires = defaultdict(set)
    campaigns = defaultdict(set)
    for line, day, row in dated:
        if links.root(("day", day)) in bad:
            excluded["linked_unresolved_date"].append(line)
            continue
        clean.append((line, day, row))
        place, clan = row["loc"], row["clan_name"]
        if place not in MISSING:
            campaigns[place, day.year].add(day)
            if clan in CLANS:
                repertoires[day, place, clan].add(row["grpvar"])
    for campaign, days in sorted(campaigns.items()):
        for day in sorted(days):
            links.join(("campaign", campaign), ("day", day))
    members = defaultdict(set)
    for campaign in campaigns:
        members[links.root(("campaign", campaign))].add(campaign)
    starts = {}
    for campaign, days in campaigns.items():
        root = links.root(("campaign", campaign))
        starts[root] = min(min(days), starts.get(root, date.max))
    blocks = {
        campaign: (starts[root].isoformat(), tuple(sorted(members[root])))
        for campaign in campaigns
        for root in [links.root(("campaign", campaign))]
    }

    unique_panels = {key for key, values in repertoires.items() if len(values) == 1}
    by_id = defaultdict(list)
    for line, day, row in clean:
        place, clan, label, call_id = (
            row[key] for key in ("loc", "clan_name", "coda_type", "coda_number")
        )
        panel = day, place, clan
        if place in MISSING or clan not in CLANS:
            excluded["invalid_panel_metadata"].append(line)
            continue
        if panel not in unique_panels:
            excluded["ambiguous_panel_repertoire"].append(line)
            continue
        if label in MISSING or call_id in MISSING:
            excluded["missing_type_or_call_id"].append(line)
            continue
        try:
            count = int(row["nclicks"])
        except ValueError:
            count = 0
        if not 3 <= count <= 10:
            excluded["invalid_click_count"].append(line)
            continue
        fields = [row[f"ICI{i}"] for i in range(1, 31)]
        try:
            gaps = tuple(Decimal(value) for value in fields[:count - 1])
            trailing = [Decimal(value) for value in fields[count - 1:] if value not in MISSING]
            valid = all(value.is_finite() and value > 0 for value in gaps)
            valid &= all(value.is_finite() and value == 0 for value in trailing)
        except InvalidOperation:
            valid = False
        if not valid:
            excluded["invalid_gaps"].append(line)
            continue
        by_id[day, row["grpvar"], call_id].append((line, panel, (count, label), gaps))

    rows = []
    for copies in by_id.values():
        if len({row[1:] for row in copies}) != 1:
            excluded["conflicting_id"].extend(row[0] for row in copies)
        else:
            rows.append(copies[0])
            excluded["repeated_id"].extend(row[0] for row in copies[1:])
    return sorted(rows), unique_panels, blocks, excluded


def profile(rows, rounded):
    def gap(value):
        if rounded:
            unit = Decimal("0.001")
            value = max(value.quantize(unit, rounding=ROUND_HALF_UP), unit)
        return float(value)

    return [median(map(gap, column)) for column in zip(*(gaps for _, gaps in rows))]


def make_case(pair, block, target, donor, samples, rounded):
    early_donor, late_donor, early_target, late_target = [
        profile(rows, rounded) for rows in samples
    ]
    a, b = mean(early_donor), mean(late_donor)
    forecasts = [
        [value * (b / a) for value in early_target],
        [value + (b - a) for value in early_target],
        early_target,
    ]
    reference = mean(early_target)
    losses = [
        mean(abs(prediction - observed) for prediction, observed in zip(vector, late_target))
        / reference
        for vector in forecasts
    ]
    return {
        "pair": [pair[0].isoformat(), pair[1].isoformat(), *pair[2:]],
        "block": block,
        "target": target,
        "donor": donor,
        "rows": [[line for line, _ in rows] for rows in samples],
        "observed": late_target,
        "forecasts": forecasts,
        "losses": losses,
        "nonpositive_additive": sum(value <= 0 for value in forecasts[1]),
    }


def build(rows, unique_panels, blocks, keep_equal=False):
    cells = defaultdict(lambda: defaultdict(list))
    seen, equal = set(), []
    for line, panel, form, gaps in rows:
        key = panel[0], gaps
        if key in seen and not keep_equal:
            equal.append(line)
            continue
        seen.add(key)
        cells[panel][form].append((line, gaps))

    dates = defaultdict(list)
    for day, place, clan in sorted(unique_panels):
        dates[place, day.year, clan].append(day)
    primary, calibration, rounded, inventory = [], [], [], []
    for (place, year, clan), days in sorted(dates.items()):
        block = blocks[place, year]
        for before, after in combinations(days, 2):
            if (after - before).days > 7:
                continue
            pair = before, after, place, clan
            early, late = cells[before, place, clan], cells[after, place, clan]
            matched = sorted(early.keys() & late.keys())
            shared = [form for form in matched if min(len(early[form]), len(late[form])) >= 2]
            repeatable = [form for form in shared if min(len(early[form]), len(late[form])) >= 4]
            n_primary = 0
            for target in shared:
                for donor in shared:
                    if abs(target[0] - donor[0]) < 2:
                        continue
                    samples = early[donor], late[donor], early[target], late[target]
                    primary.append(make_case(pair, block, target, donor, samples, False))
                    if not keep_equal:
                        rounded.append(make_case(pair, block, target, donor, samples, True))
                    n_primary += 1
            for form in repeatable:
                samples = early[form][::2], late[form][::2], early[form][1::2], late[form][1::2]
                calibration.append(make_case(pair, block, form, form, samples, False))
            inventory.append({
                "pair": [before.isoformat(), after.isoformat(), place, clan],
                "block": block,
                "shared": len(matched),
                "supported": len(shared),
                "primary": n_primary,
                "repeatable": len(repeatable),
            })
    return primary, calibration, rounded, inventory, equal


def means(vectors):
    return [mean(column) for column in zip(*vectors)]


def gains(losses):
    return [loss - losses[0] for loss in losses[1:]]


def summarise(cases):
    if not cases:
        return {"cases": 0, "blocks": 0, "date_pairs": 0}
    cv = defaultdict(list)
    for case in cases:
        cv[case["block"], tuple(case["pair"]), case["target"]].append(case["losses"])
    pv = defaultdict(list)
    for (block, pair, _), losses in cv.items():
        pv[block, pair].append(means(losses))
    bv = defaultdict(list)
    for (block, _), losses in pv.items():
        bv[block].append(means(losses))
    block_loss = {block: means(dates) for block, dates in bv.items()}
    counts = Counter(case["block"] for case in cases)
    blocks = sorted(counts)
    worst = min(blocks, key=lambda block: (-counts[block], block))
    overall = means(block_loss[block] for block in blocks)
    rng = Random(20261226)
    paired = [gains(block_loss[block]) for block in blocks]
    draws = []
    for _ in range(10000):
        draws.append(means(paired[rng.randrange(len(paired))] for _ in paired))
    intervals = [[values[124], values[9874]] for values in map(sorted, zip(*draws))]
    leave_out = [
        gains(means(loss for block, loss in block_loss.items() if block != omit))
        for omit in blocks
    ] if len(blocks) > 1 else []
    comparisons = []
    for other in (1, 2):
        diffs = [case["losses"][other] - case["losses"][0] for case in cases]
        better = sum(value > TOLERANCE for value in diffs)
        worse = sum(value < -TOLERANCE for value in diffs)
        comparisons.append([better, len(diffs) - better - worse, worse])
    date_pairs = {tuple(case["pair"][:2]) for case in cases}
    return {
        "cases": len(cases),
        "blocks": len(blocks),
        "date_pairs": len(date_pairs),
        "dates": len({day for pair in date_pairs for day in pair}),
        "pair_clans": len(pv),
        "campaigns": len({(case["pair"][2], case["pair"][0][:4]) for case in cases}),
        "clans": dict(sorted(Counter(case["pair"][-1] for case in cases).items())),
        "losses": overall,
        "gains": gains(overall),
        "intervals": intervals,
        "win_tie_loss": comparisons,
        "nonpositive_additive_cases": sum(case["nonpositive_additive"] > 0 for case in cases),
        "busiest_cases": counts[worst],
        "without_busiest": leave_out[blocks.index(worst)] if leave_out else None,
        "leave_out_ranges": [[min(col), max(col)] for col in zip(*leave_out)],
        "leave_out": leave_out,
    }


def verdict(summary):
    if summary["blocks"] < 8 or summary["date_pairs"] < 12:
        return "insufficient coverage"
    if any(interval[1] < 0.01 for interval in summary["intervals"]):
        return "useful scale transfer retired"
    if (all(value >= 0.01 for value in summary["gains"])
        and all(interval[0] > 0 for interval in summary["intervals"])
        and all(value >= 0.01 for value in summary["without_busiest"])):
        return "useful scale transfer"
    return "inconclusive"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("--private-cases", "--cases", type=Path)
    args = parser.parse_args()
    rows, panels, blocks, excluded = read_source(args.input)
    main_cases, calibration, rounded, inventory, equal = build(rows, panels, blocks)
    retained, retained_calibration, _, _, _ = build(rows, panels, blocks, keep_equal=True)
    active = {tuple(case["pair"]) for case in main_cases}
    case_panels = {
        "primary": main_cases,
        "calibration": calibration,
        "calibration_overlap": [case for case in calibration if tuple(case["pair"]) in active],
        "calibration_additional": [case for case in calibration if tuple(case["pair"]) not in active],
        "retained_equal": retained,
        "retained_equal_calibration": retained_calibration,
        "rounded": rounded,
    }
    analysis = {key: summarise(cases) for key, cases in case_panels.items()}
    excluded = {name: lines for name, lines in excluded.items() if lines}
    excluded["equal_vectors"] = equal
    rows_total = len(rows) + sum(len(lines) for reason, lines in excluded.items() if reason != "equal_vectors")
    summary = {
        "source_rows": rows_total,
        "accepted_rows": len(rows) - len(equal),
        "panels": len(panels),
        "exclusions": {name: len(lines) for name, lines in sorted(excluded.items())},
        "candidate_pair_clans": len(inventory),
        "no_common_form": sum(item["shared"] == 0 for item in inventory),
        "common_form_without_two_each": sum(item["shared"] > 0 and item["supported"] == 0 for item in inventory),
        "no_separated_supported_forms": sum(item["supported"] > 0 and item["primary"] == 0 for item in inventory),
        "verdict": verdict(analysis["primary"]),
        "analysis": analysis,
    }
    print(json.dumps(summary, indent=2))
    if args.private_cases:
        audit = {
            "summary": summary,
            "cases": case_panels,
            "candidate_pairs": inventory,
            "excluded_rows": {name: sorted(lines) for name, lines in excluded.items()},
        }
        args.private_cases.write_text(json.dumps(audit, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
