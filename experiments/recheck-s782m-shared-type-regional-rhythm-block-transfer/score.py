"""Run the registered S782M regional and visit-level tests."""
import argparse
import csv
import hashlib
import json
import random
import re
from collections import Counter, defaultdict
from datetime import date
from decimal import Decimal
from functools import lru_cache
from itertools import combinations, product
from math import log
from pathlib import Path
from statistics import mean

SHA = "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71"
UNITS = set("Antikythira Bestend Casper Chromo Falasa Ippolyti Keri Kythira Lakon Palaio Pylos Veneti Zak Zakpylos Zante".split())


def names(unit):
    return tuple(re.findall(r"[A-Z][a-z]*", unit.removesuffix("UNK")))


def connected(edges):
    groups = {}
    for edge in edges:
        joined = set(edge)
        for item in edge:
            joined.update(groups.get(item, ()))
        for item in joined:
            groups[item] = joined
    return {item: tuple(sorted(group)) for item, group in groups.items()}


def prior_dates(rows, four_only):
    seen = defaultdict(list)
    for row in rows:
        day, area, repertoire, file, label, count, gaps, clean = row[:8]
        if not (day and area and repertoire and file and label and 3 <= count <= 10 and gaps):
            continue
        if not four_only or count == 4:
            seen[day, area, gaps].append(row)
    cells = defaultdict(lambda: defaultdict(Counter))
    for items in seen.values():
        if len(items) != 1:
            continue
        day, area, repertoire, file, label, count, _, clean = items[0][:8]
        if not four_only or clean == "clean":
            cells[day, area, repertoire][file][label, count] += 1
    minimum = 2 if four_only else 1
    return {
        visit[0]
        for visit, files in cells.items()
        if any(sum(a[k] >= minimum and b[k] >= minimum for k in a.keys() & b.keys()) >= 2
               for a, b in combinations(files.values(), 2))
    }


def read(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA:
        raise ValueError("Incorrect analyzed-codas release")
    rows = []
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for index, row in enumerate(csv.DictReader(stream), 2):
            try:
                day = date(*(int(row[k]) for k in ("year", "month", "day")))
            except ValueError:
                day = None
            count = int(row["nclicks"])
            gaps = tuple(Decimal(row[f"ICI{n}"] or "NaN") for n in range(1, count)) if 3 <= count <= 10 else ()
            if not all(g.is_finite() and g > 0 for g in gaps):
                gaps = ()
            rows.append((day, row["loc"], row["grpvar"], row["file"], row["codatype"],
                         count, gaps, row["codacontam"], row["socunit"].strip(), index))
    return rows


def eligible(rows, spent):
    areas = defaultdict(set)
    east_day, east_rep, west_rep = (defaultdict(set) for _ in range(3))
    west_days = set()
    seen = Counter()
    for day, area, repertoire, file, label, count, gaps, _, unit, _ in rows:
        if day:
            areas[day].add(area)
            if area == "HEL":
                known = set(names(unit)) & UNITS
                east_day[day].update(known)
                if repertoire:
                    east_rep[repertoire].update(known)
            if area == "BAL":
                west_days.add(day)
                if repertoire:
                    west_rep[repertoire].add(day)
        if count == 4 and all((day, area, repertoire, file, label, gaps)):
            seen[day, area, gaps] += 1
    eastern = connected([("Zak", "Zante", "Zakpylos", "Pylos"),
                         *east_day.values(), *east_rep.values()])
    west_days = sorted(west_days)
    western = connected([*((day,) for day in west_days),
                         *((a, b) for a, b in zip(west_days, west_days[1:]) if (b-a).days <= 30),
                         *west_rep.values()])

    calls, exclusions = [], defaultdict(list)
    for day, area, repertoire, file, label, count, gaps, clean, unit, index in rows:
        why = None
        if day not in spent:
            why = "unverified_date"
        elif count != 4:
            why = "other_click_count"
        elif area not in {"BAL", "HEL"} or not all((repertoire, file, label, gaps)):
            why = "invalid_metadata_or_gaps"
        elif seen[day, area, gaps] > 1:
            why = "duplicate"
        elif label.strip().upper() in {"", "NA", "NAN", "#N/A"}:
            why = "unassigned_type"
        elif clean.strip().lower() != "clean":
            why = "flagged"
        elif {"BAL", "HEL"} <= areas[day]:
            why = "cross_area_date"
        if why:
            exclusions[why].append(index)
            continue
        block = None
        units = names(unit)
        if area == "BAL":
            block = tuple(d.isoformat() for d in western[day])
        elif units and "".join(units) == unit and set(units) <= UNITS:
            block = eastern[units[0]]
        if block is None:
            exclusions["primary_uncertain_unit"].append(index)
        if day.month not in (7, 8):
            exclusions["primary_outside_season"].append(index)
        logs = tuple(log(float(gap)) for gap in gaps)
        profile = tuple(value - mean(logs) for value in logs)
        band = int(log(float(sum(gaps))) // log(1.15))
        calls.append((day, area, repertoire, file, (label.strip(), band), block, profile, index))
    return calls, dict(exclusions)


def vector_mean(vectors):
    return tuple(map(mean, zip(*vectors)))


def centers(calls, *, for_local=False):
    by_file = defaultdict(list)
    for day, area, rep, file, key, block, profile, index in calls:
        by_file[day, area, rep, file, key, None if for_local else block].append((profile, index))
    return {k: (vector_mean(v for v, _ in group), [i for _, i in group])
            for k, group in by_file.items()}


def make_blocks(files):
    by_day, metadata = defaultdict(list), defaultdict(list)
    for (day, area, rep, file, key, block), (profile, indices) in files.items():
        if block is None or day.month not in (7, 8):
            continue
        identity = (area, block)
        by_day[identity, day, key].append((profile, indices))
        metadata[identity].append((day, rep))
    by_year = defaultdict(list)
    for (identity, day, key), group in by_day.items():
        by_year[identity, day.year, key].append((vector_mean(v for v, _ in group),
                                                [i for _, ids in group for i in ids]))
    result = defaultdict(lambda: defaultdict(dict))
    for (identity, year, key), group in by_year.items():
        result[identity[0]][(*min(metadata[identity]), identity[1])][year, key] = (
            vector_mean(v for v, _ in group), sorted(i for _, ids in group for i in ids))
    return result


def match_blocks(east, west):
    left, right = sorted(east), sorted(west)
    shared = {(a, b): east[a].keys() & west[b].keys() for a in left for b in right}
    edges = [(a, b) for (a, b), keys in shared.items() if keys]
    neighbor = {a: [(j, b) for j, b in enumerate(right) if shared[a, b]] for a in left}

    @lru_cache(None)
    def best(i, mask):
        if i == len(left):
            return 0, 0, ()
        a = left[i]
        candidates = [best(i + 1, mask)]
        for j, b in neighbor[a]:
            if mask & (1 << j):
                continue
            n, weight, links = best(i + 1, mask | (1 << j))
            candidates.append((n + 1, weight + len(shared[a, b]), ((a, b),) + links))
        return min(candidates, key=lambda item: (-item[0], -item[1], item[2]))

    pairs = []
    for a, b in best(0, 0)[2]:
        by_key = defaultdict(list)
        rows = []
        for year, key in sorted(shared[a, b]):
            e, e_indices = east[a][year, key]
            w, w_indices = west[b][year, key]
            by_key[key].append(tuple(x - y for x, y in zip(e, w)))
            rows.append([year, key, e_indices, w_indices])
        pairs.append({"east": a, "west": b, "cells": rows,
                      "vectors": {key: vector_mean(v) for key, v in by_key.items()}})
    return pairs, len(edges)


def assign(pairs, signs, omit=None):
    scores, details = [], []
    for i, pair in enumerate(pairs):
        if i == omit:
            continue
        type_scores = defaultdict(list)
        strata = []
        for key, held in sorted(pair["vectors"].items()):
            donors = [tuple(signs[j] * x for x in other["vectors"][key])
                      for j, other in enumerate(pairs) if j not in (i, omit) and key in other["vectors"]]
            if len(donors) < 2:
                strata.append([key, len(donors), None])
                continue
            dot = signs[i] * sum(a * b for a, b in zip(held, vector_mean(donors)))
            value = 0.5 if abs(dot) <= 1e-12 else float(dot > 0)
            strata.append([key, len(donors), value])
            type_scores[key[0]].append(value)
        score = mean(map(mean, type_scores.values())) if type_scores else None
        details.append({"pair": i, "score": score, "strata": strata})
        if score is not None:
            scores.append(score)
    return scores, details


def interval(values, seed):
    if not values:
        return None
    rng = random.Random(seed)
    n = len(values)
    ranked = sorted(mean(values[rng.randrange(n)] for _ in values) for _ in range(10000))
    return [ranked[249], ranked[9749]]


def within_area(files):
    by_date = defaultdict(list)
    for (day, area, rep, file, key, _), value in files.items():
        by_date[area, day].append((rep, file, key, value))
    candidates, no_local, no_remote = [], [], []
    for (area, first), (other_area, second) in combinations(sorted(by_date), 2):
        if area != other_area or first.year != second.year or (first.month-1)//3 != (second.month-1)//3:
            continue
        sides = []
        for source, other in ((first, second), (second, first)):
            same, foreign = by_date[area, source], by_date[area, other]
            cases = []
            for rep, file, key, (target, indices) in sorted(same):
                local = [v for r, f, k, v in same if r == rep and f != file and k == key]
                remote = [v for r, _, k, v in foreign if r != rep and k == key]
                if not local:
                    no_local.append([source, other, indices])
                    continue
                if not remote:
                    no_remote.append([source, other, indices])
                    continue
                cases.append({"key": key, "rows": indices,
                              "local": [v[1] for v in local], "remote": [v[1] for v in remote],
                              "losses": [mean(mean(abs(a-b) for a, b in zip(target, ref))
                                              for ref, _ in side) for side in (local, remote)]})
            if cases:
                sides.append({"target_date": source, "cases": cases})
        if sides:
            candidates.append((area, first, second, sides))
    used, chosen, rejected = set(), [], []
    for area, first, second, sides in sorted(candidates, key=lambda c: (
            -sum(len(side["cases"]) for side in c[3]), (c[2]-c[1]).days, *c[:3])):
        if first in used or second in used:
            rejected.append([area, first, second, sides])
            continue
        used.update((first, second))
        direction_losses = []
        for side in sides:
            per_key = defaultdict(list)
            for case in side["cases"]:
                per_key[case["key"]].append(case["losses"])
            per_label = defaultdict(list)
            for (label, _), values in per_key.items():
                per_label[label].append(vector_mean(values))
            direction_losses.append(vector_mean(vector_mean(v) for v in per_label.values()))
        chosen.append({"area": area, "first": first, "second": second,
                       "sides": sides, "losses": vector_mean(direction_losses)})
    coverage = {"candidate_pairs": len(candidates), "unpaired_edges": rejected,
                "no_local": no_local, "no_other_date": no_remote}
    return chosen, coverage


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("--cases", type=Path)
    args = parser.parse_args()
    rows = read(args.input)
    prior = [prior_dates(rows, four_only) for four_only in (False, True)]
    if list(map(len, prior)) != [57, 22]:
        raise ValueError("Published date inventories did not reproduce")
    calls, excluded = eligible(rows, prior[0] | prior[1])
    files = centers(calls)
    blocks = make_blocks(files)
    primary, edges = match_blocks(blocks["HEL"], blocks["BAL"])
    signs = [1] * len(primary)
    values, details = assign(primary, signs)
    primary_result = {"blocks": {area: len(items) for area, items in blocks.items()},
                      "candidate_edges": edges, "matched": len(primary), "scored": len(values),
                      "score": mean(values) if values else None, "reference_tail": None,
                      "interval": interval(values, 782), "omissions": [], "decision": "insufficient"}
    if values:
        scores = [mean(assign(primary, s)[0]) for s in product((-1, 1), repeat=len(primary))]
        score = mean(values)
        tail = mean(s >= score - 1e-12 for s in scores)
        omissions = [assign(primary, signs, i)[0] for i in range(len(primary))]
        primary_result.update(reference_tail=tail, omissions=[
            [len(v), mean(v) if v else None] for v in omissions])
        if len(values) >= 6:
            decision = "unresolved"
            if score >= .60 and tail <= .05 and all(v and mean(v) > .5 for v in omissions):
                decision = "recurrent"
            elif primary_result["interval"][1] < .60:
                decision = "practical_target_failed"
            primary_result["decision"] = decision

    local, local_coverage = within_area(centers(calls, for_local=True))
    ordered = sorted(local, key=lambda item: (item["area"], item["first"], item["second"]))
    gains = [p["losses"][1] - p["losses"][0] for p in ordered]
    aggregate = vector_mean(p["losses"] for p in ordered) if gains else None
    local_result = {"pairs": len(local), "directions": sum(len(p["sides"]) for p in local),
                    "candidate_pairs": local_coverage["candidate_pairs"],
                    "targets": sum(len(d["cases"]) for p in local for d in p["sides"]),
                    "losses": aggregate, "interval": interval(gains, 2782),
                    "omissions": [mean(gains[:i] + gains[i+1:]) for i in range(len(gains))] if len(gains) > 1 else [],
                    "reference_tail": None, "decision": "insufficient", "regions": {}}
    if gains:
        gain = mean(gains)
        rng = random.Random(1782)
        signs_iter = (product((-1, 1), repeat=len(gains)) if len(gains) <= 16 else
                      (tuple(rng.choice((-1, 1)) for _ in gains) for _ in range(10000)))
        extremes = sum(mean(s*x for s, x in zip(signs, gains)) >= gain - 1e-12 for signs in signs_iter)
        local_result["reference_tail"] = extremes / (2 ** len(gains)) if len(gains) <= 16 else (extremes+1)/10001
        local_result["gain"] = gain
        if len(gains) >= 8:
            lo, hi = local_result["interval"]
            local_result["decision"] = ("visit_locality" if gain >= .01 and lo > 0 else
                                        "practical_target_failed" if hi < .01 else "unresolved")
        for area in ("BAL", "HEL"):
            sample = [p["losses"] for p in ordered if p["area"] == area]
            local_result["regions"][area] = [len(sample), vector_mean(sample) if sample else None]

    summary = {"prior_dates": [len(p) for p in prior], "spent_dates": len(prior[0] | prior[1]),
               "rows": len(rows), "eligible_calls": len(calls),
               "eligible_dates": len({row[0] for row in calls}),
               "eligible_files": len({k[:4] for k in files}), "exclusions": {k: len(v) for k, v in excluded.items()},
               "primary": primary_result, "local": local_result}
    print(json.dumps(summary, indent=2))
    if args.cases:
        for pair in primary:
            del pair["vectors"]
        case_data = {"summary": summary, "prior_dates": [sorted(p) for p in prior], "excluded": excluded,
                     "eligible_rows": [r[-1] for r in calls], "primary_pairs": primary,
                     "primary_details": details, "local_pairs": ordered, "local_coverage": local_coverage}
        args.cases.write_text(json.dumps(case_data, default=str, separators=(",", ":")) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
