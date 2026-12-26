"""Replay the spent S2526P order audit. Pass the directory containing the release."""
import argparse
from collections import Counter, defaultdict
import csv
from decimal import Decimal
from hashlib import sha256
from itertools import accumulate
import json
import math
from pathlib import Path
from statistics import fmean
from xml.etree import ElementTree
from zipfile import ZipFile

FILES = {
    "Multi_male_pop_analysis.csv": "91c07b8798378ca399f3f566ab4828ffa23b46fc8322e89b5a660ebcec73369e",
    "Moore_et_al_localised_pop_data_for_Proc_B.xlsx": "43ef72e826876e0ba4a49ff9b94926316bf70fab9ed8dbbe02288d2c79e64ffc",
}
ZERO = Decimal(0)
GUARD = Decimal("0.001")


def load(folder):
    for name, digest in FILES.items():
        if sha256((folder / name).read_bytes()).hexdigest() != digest:
            raise ValueError(f"{name}: unexpected checksum")
    trains, blocks = {}, defaultdict(list)
    csv_name, workbook = FILES
    with (folder / csv_name).open(encoding="utf-8-sig", newline="") as source:
        for row in csv.DictReader(source):
            key = row["Alliance"], int(row["trains"])
            trains.setdefault(key, []).append((Decimal(row["male 1"]), Decimal(row["male 2"])))
    with ZipFile(folder / workbook) as book:
        strings = ElementTree.fromstring(book.read("xl/sharedStrings.xml"))
        shared = ["".join(t.text or "" for t in item.findall(".//{*}t")) for item in strings]
        sheet = ElementTree.fromstring(book.read("xl/worksheets/sheet3.xml"))
    previous_row = -1
    alliance = None
    for row in sheet.findall(".//{*}row"):
        number = int(row.get("r"))
        values = {}
        for cell in row.findall("{*}c"):
            value = cell.findtext("{*}v")
            if value is not None:
                values[cell.get("r").rstrip("0123456789")] = (
                    shared[int(value)] if cell.get("t") == "s" else value
                )
        role = values.get("C")
        try:
            bearing = Decimal(values.get("B", "NaN"))
        except ArithmeticError:
            continue
        if role not in ("A", "B") or not bearing.is_finite():
            continue
        label = values.get("A")
        if number != previous_row + 1 or (label and label != alliance):
            alliance = label
            word = []
            blocks[alliance].append((number, word))
        word.append(role)
        previous_row = number
    return trains, blocks


def intersect(times, word, first_role):
    """Intersect strict inequalities from consecutive marks in the order."""
    locations = [0, 0]
    order, lower, upper = {}, Decimal("-Infinity"), Decimal("Infinity")
    last = None
    for position, letter in enumerate(word):
        role = int(letter != first_role)
        pop = locations[role]
        locations[role] += 1
        moment = times[role][pop]
        order[role, pop] = position
        if last is not None:
            last_role, last_moment = last
            if (last_role, role) == (0, 1):
                lower = max(lower, last_moment - moment)
            if (last_role, role) == (1, 0):
                upper = min(upper, moment - last_moment)
        last = role, moment
    if lower < upper and lower.is_finite() and upper.is_finite():
        return lower, upper, order
    return None


def candidates(times, blocks, pairs):
    compatible = [(row, word) for row, word in blocks
                  if word.count("A") == pairs + 1 and word.count("B") == pairs + 1]
    matches = []
    for row, word in compatible:
        for first_role in ("A", "B"):
            match = intersect(times, word, first_role)
            if match is not None:
                matches.append((row, first_role, *match))
    return matches, len(compatible)


def signs(lo, hi):
    def classify(margin):
        if lo >= margin:
            return "earlier"
        if hi <= -margin:
            return "late"
        return "unresolved"

    return classify(ZERO), classify(GUARD)


def assess(times, matches, pop, source):
    target = 1 - source
    if not matches:
        return ["unresolved", "unresolved", None, None, "unresolved", "unresolved"]
    offset_free = times[target][pop] - times[source][pop]
    limits, options = [], set()
    for _, _, lower, upper, order in matches:
        if source == 0:
            limits.append((offset_free + lower, offset_free + upper))
        else:
            limits.append((offset_free - upper, offset_free - lower))
        deadline = order[target, pop]
        latest = max((k for k in range(1, len(times[source]))
                      if order[source, k] < deadline), default=0)
        phase = "none"
        if latest:
            phase = "before" if order[source, latest] < order[target, pop - 1] else "during"
        options.add((latest, phase))
    lo = min(low for low, _ in limits)
    hi = max(high for _, high in limits)
    status, guarded = signs(lo, hi)
    indexes = {latest for latest, _ in options}
    if len(indexes) != 1:
        prior, phase = "unresolved", "unresolved"
    else:
        index = next(iter(indexes))
        prior = str(index) if index else "none"
        phases = {phase for _, phase in options}
        phase = next(iter(phases)) if len(phases) == 1 else "unresolved"
    return [status, guarded, str(lo), str(hi), prior, phase]


def classify_prior(prior, index):
    if prior in ("none", "unresolved"):
        return prior
    return "paired" if int(prior) == index else "older" if int(prior) < index else "later-index"


def audit(trains, blocks):
    totals = Counter(alliance for alliance, _ in trains)
    ranks = Counter()
    results = []
    for pos, ((alliance, train), pairs) in enumerate(trains.items(), 1):
        rank = ranks[alliance]
        ranks[alliance] += 1
        valid = all(v.is_finite() and v > 0 for pair in pairs for v in pair)
        directions = blocks[alliance]
        compatible_rank = directions[rank:rank + 1] if len(directions) == totals[alliance] else []
        matches, counts = {}, {}
        for panel, pool in (("rank", compatible_rank), ("count", directions)):
            matches[panel], counts[panel] = [], 0
            if valid:
                times = [list(accumulate(series, initial=ZERO)) for series in zip(*pairs)]
                matches[panel], counts[panel] = candidates(times, pool, len(pairs))
        if not valid:
            reason = "invalid intervals"
        elif not compatible_rank:
            reason = "alliance block total differs"
        elif not counts["rank"]:
            reason = "mark count differs"
        elif not matches["rank"]:
            reason = "no feasible order"
        else:
            reason = "resolved join"
        centered = [(0.0, 0.0)] * len(pairs)
        if valid:
            centered_logs = []
            for speaker in zip(*pairs):
                logs = [math.log(value) for value in speaker]
                mean = fmean(logs)
                centered_logs.append([value - mean for value in logs])
            centered = list(zip(*centered_logs))
        result = {
            "position": pos, "alliance": alliance, "train": train, "pairs": len(pairs),
            "rank_row": compatible_rank[0][0] if compatible_rank else None,
            "reason": reason, "count_compatible": counts["count"],
            "members": {panel: [[row, role, str(lo), str(hi)] for row, role, lo, hi, _ in items]
                        for panel, items in matches.items()},
            "records": [],
            "energy": [math.fsum(pair[side] ** 2 for pair in centered) for side in (0, 1)],
        }
        for index, (a, b) in enumerate(centered, 1):
            record = {}
            for panel, items in matches.items():
                record[panel] = [assess(times if valid else None, items, index, side) for side in (0, 1)]
                ends = [direction[0] for direction in record[panel]]
                if ends.count("earlier") > 1 or ends.count("late") > 1:
                    raise ValueError(f"contradictory same-index order: {train}, {index}, {panel}")
            record["product"] = a * b
            result["records"].append(record)
        results.append(result)
    return results


def summary(results, panel, guarded):
    scale = math.sqrt(math.prod(math.fsum(t["energy"][s] for t in results) for s in (0, 1)))
    side_counts = [Counter(), Counter()]
    products = [defaultdict(list), defaultdict(list)]
    priors = [Counter(), Counter()]
    phases = [Counter(), Counter()]
    for train in results:
        for index, record in enumerate(train["records"], 1):
            for side, values in enumerate(record[panel]):
                status = values[int(guarded)]
                side_counts[side][status] += 1
                products[side][status].append(record["product"])
                priors[side][classify_prior(values[4], index)] += 1
                phases[side][values[5]] += 1
    n = sum(t["pairs"] for t in results)
    groups = ("earlier", "late", "unresolved")
    correlation = math.fsum(r["product"] for t in results for r in t["records"]) / scale
    print(f"{n} pairs in {len(results)} trains, centered r {correlation:+.6f}")
    for side in (0, 1):
        count = "/".join(str(side_counts[side][key]) for key in groups)
        parts = "/".join(f"{math.fsum(products[side][key]) / scale:+.6f}" for key in groups)
        print(f"  {side+1}->{2-side}: earlier/late/unresolved {count}, r contributions {parts}")
        if not guarded:
            print(f"    latest {dict(sorted(priors[side].items()))}; opening {dict(sorted(phases[side].items()))}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("directory", type=Path)
    parser.add_argument("--cases", type=Path, help="write derived diagnostics to a private file")
    args = parser.parse_args()
    trains, blocks = load(args.directory)
    results = audit(trains, blocks)
    if args.cases == Path('-'):
        print(json.dumps(results))
        return
    print("Direction blocks:",
         {str(k): len(v) for k, v in sorted(blocks.items(), key=lambda x: str(x[0]))})
    print("Rank joins:", dict(Counter(train["reason"] for train in results)))
    for train in results:
        member_rows = {name: sorted({m[0] for m in members}) for name, members in train["members"].items()}
        print(f"  position {train['position']:02d}, {train['alliance']} train {train['train']}: "
              f"{train['pairs']} pairs, rank row {train['rank_row']}, {train['reason']}, "
              f"count-compatible {train['count_compatible']}, feasible rows {member_rows}")
    for panel, guarded in (("rank", False), ("rank", True), ("count", False), ("count", True)):
        print(f"\n{panel}, {'1 ms' if guarded else 'nominal'}")
        summary(results, panel, guarded)
    for alliance in sorted({t["alliance"] for t in results}):
        print(f"\n{alliance} only (rank nominal)")
        summary([t for t in results if t["alliance"] == alliance], "rank", False)
        print(f"\nWithout {alliance} (rank nominal)")
        summary([t for t in results if t["alliance"] != alliance], "rank", False)
    print("\nWithout train at position 14 (rank nominal)")
    summary([t for t in results if t["position"] != 14], "rank", False)
    if args.cases:
        args.cases.write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
