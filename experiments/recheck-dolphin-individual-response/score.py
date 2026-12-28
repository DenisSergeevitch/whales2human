"""Audit individual visible-response bounds in King et al.'s published workbook."""
import argparse
from collections import Counter
from dataclasses import dataclass
from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path
import re
from xml.etree import ElementTree as ET
from zipfile import ZipFile

SHA = "f5f1451094315f0519454965832c8535d3676bf40f776fcb998fbc7641a0fb85"
NS = {"x": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
CLASSES = ("second", "third")
EXCEPTIONS = {"PB17": "field observation without video", "PB37": "other males nearby"}


@dataclass(frozen=True)
class Trial:
    key: str
    caller: str
    males: tuple[str, ...]
    female_listed: bool
    alliance: str
    order: int
    seen: int | None
    status: str


def load(path):
    if sha256(path.read_bytes()).hexdigest() != SHA:
        raise ValueError("Workbook SHA-256 mismatch")
    with ZipFile(path) as book:
        strings = [
            "".join(t.text or "" for t in item.findall(".//x:t", NS))
            for item in ET.fromstring(book.read("xl/sharedStrings.xml"))
        ]
        sheet = ET.fromstring(book.read("xl/worksheets/sheet1.xml"))
    trials = []
    alliances = {}
    for row in sheet.findall("x:sheetData/x:row", NS)[1:]:
        values = {}
        for cell in row.findall("x:c", NS):
            value = cell.findtext("x:v", None, NS)
            if value is not None:
                column = cell.attrib["r"].rstrip("0123456789")
                values[column] = strings[int(value)] if cell.get("t") == "s" else value
        key = values["A"].strip()
        caller = values["B"].strip().upper()
        males = tuple(sorted(values["D"].upper().split()))
        status = values["P"].strip()
        alliance = values["F"].strip()
        order = values["G"].strip()
        seen = values.get("I", "").strip()
        if (not caller or not males or len(males) != len(set(males)) or status not in CLASSES
                or alliance not in {"KS", "PD", "RR"} or order not in {"1", "2"}
                or seen not in {"0", "1", "", "NA"}):
            raise ValueError(f"Invalid trial fields in {key}")
        for male in males:
            if alliances.setdefault(male, alliance) != alliance:
                raise ValueError(f"Conflicting receiver alliance for {male}")
        female = re.search(r"\bfemale\b", values["E"], re.IGNORECASE) is not None
        trials.append(Trial(key, caller, males, female, alliance, int(order),
                            int(seen) if seen in {"0", "1"} else None, status))
    if len(trials) != 40 or {row.key for row in trials} != {f"PB{i}" for i in range(1, 41)}:
        raise ValueError("Expected one row for each PB1 through PB40")
    return trials


def constraint(row, scenario):
    if row.key in EXCEPTIONS or row.seen is None:
        return "free"
    if len(row.males) == 1:
        return "all one" if row.seen else "all zero"
    if row.seen:
        return "free" if scenario == "loose positive" else "some one"
    return "all zero" if scenario == "full negative" else "some zero"


def extremum(weights, rule, direction):
    if rule == "all one":
        return [1] * len(weights)
    if rule == "all zero":
        return [0] * len(weights)
    bits = [int(direction * weight > 0) for weight in weights]
    if rule == "some one" and not any(bits):
        bits[max(range(len(weights)), key=lambda i: direction * weights[i])] = 1
    if rule == "some zero" and all(bits):
        bits[min(range(len(weights)), key=lambda i: direction * weights[i])] = 0
    return bits


def weighted_sum(weights, bits):
    return sum((weight * bit for weight, bit in zip(weights, bits)), Fraction())


def render_interval(low, high):
    return [str(low), str(high)]


def audit(trials, scenario="main", omit_male=None, cases=None):
    counts = Counter((male, trial.status) for trial in trials for male in trial.males)
    males = sorted({male for male, _ in counts if male != omit_male and
                    all(counts[male, status] for status in CLASSES)})
    coverage = {
        "trials": {status: sum(row.status == status for row in trials) for status in CLASSES},
        "callers": len({row.caller for row in trials}),
        "alliances": len({row.alliance for row in trials}),
        "listed_males": len({male for male, _ in counts}),
        "eligible_males": len(males),
        "opportunities": {
            status: sum(counts[male, status] for male in males) for status in CLASSES
        },
        "rosters": dict(Counter(f"{row.status}/{len(row.males)}" for row in trials)),
    }
    if not males:
        return {"coverage": coverage, "bounds": None}
    male_weights = {
        (male, status): Fraction(1 if status == "second" else -1, len(males) * counts[male, status])
        for male in males for status in CLASSES
    }
    low = high = proxy_low = proxy_high = Fraction()
    by_size = {"singleton": [Fraction(), Fraction()], "multi": [Fraction(), Fraction()]}
    constraints = Counter()
    fixed = Counter()
    for row in trials:
        weights = [male_weights.get((male, row.status), Fraction()) for male in row.males]
        rule = constraint(row, scenario)
        low_bits = extremum(weights, rule, -1)
        high_bits = extremum(weights, rule, 1)
        lo, hi = weighted_sum(weights, low_bits), weighted_sum(weights, high_bits)
        low += lo
        high += hi
        size = "singleton" if len(row.males) == 1 else "multi"
        by_size[size][0] += lo
        by_size[size][1] += hi
        weight = sum(weights)
        choices = [Fraction(), weight] if row.seen is None else [weight * row.seen]
        proxy_low += min(choices)
        proxy_high += max(choices)
        constraints[f"{row.status}/{rule}"] += 1
        fixed[f"{row.status}/{'fixed' if rule.startswith('all ') else 'unresolved'}"] += sum(
            bool(w) for w in weights
        )
        if cases is not None:
            cases.append({
                "trial": row.key, "status": row.status, "males": row.males, "selected_score": row.seen,
                "constraint": rule,
                "reason": EXCEPTIONS.get(row.key, "score missing" if row.seen is None else rule),
                "weight": list(map(str, weights)), "lower_assignment": low_bits,
                "upper_assignment": high_bits, "contribution": render_interval(lo, hi),
            })
    return {
        "coverage": coverage, "constraints": dict(constraints), "fixed": dict(fixed),
        "bounds": render_interval(low, high), "proxy": render_interval(proxy_low, proxy_high),
        "contributions": {name: render_interval(*interval) for name, interval in by_size.items()},
    }


def summarize(trials, cases=None):
    counts = Counter(row.status for row in trials)
    low = high = Fraction()
    for row in trials:
        weight = Fraction(1 if row.status == "second" else -1, counts[row.status])
        choices = [Fraction(), weight] if row.seen is None else [weight * row.seen]
        low += min(choices)
        high += max(choices)
    results = {
        "trial_score": {
            "bounds": render_interval(low, high),
            "visible": {status: sum(row.seen == 1 and row.status == status for row in trials)
                        for status in CLASSES},
            "missing": {status: sum(row.seen is None and row.status == status for row in trials)
                        for status in CLASSES},
        },
        "main": audit(trials, cases=cases),
        "full_negative": audit(trials, "full negative"),
        "loose_positive": audit(trials, "loose positive"),
        "singletons": audit([row for row in trials if len(row.males) == 1 and row.key not in EXCEPTIONS]),
        "first": audit([row for row in trials if row.order == 1]),
        "female_screen": audit([row for row in trials if not row.female_listed and row.key != "PB33"]),
        "omit_alliance": {
            alliance: audit([row for row in trials if row.alliance != alliance])
            for alliance in sorted({row.alliance for row in trials})
        },
    }
    results["omit_male"] = sorted(
        (audit(trials, omit_male=male)["bounds"] for male in {m for row in trials for m in row.males}),
        key=lambda interval: (interval is None, list(map(Fraction, interval or []))),
    )
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("workbook", type=Path)
    parser.add_argument("--cases", type=Path, help="optional private JSON witness and coverage list")
    args = parser.parse_args()
    cases = [] if args.cases else None
    print(json.dumps(summarize(load(args.workbook), cases), indent=2, sort_keys=True))
    if args.cases:
        with args.cases.open("w", encoding="utf-8") as output:
            json.dump(cases, output, indent=2)


if __name__ == "__main__":
    main()
