"""Verify the published support counts without importing the score implementation."""
import hashlib
import json
import re
import sys
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations, product
from pathlib import Path
from xml.dom import minidom
from zipfile import ZipFile

DIGEST = "f5f1451094315f0519454965832c8535d3676bf40f776fcb998fbc7641a0fb85"


def read_design(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != DIGEST:
        raise SystemExit("Unexpected workbook digest")
    with ZipFile(path) as archive:
        def xml(filename):
            return minidom.parseString(archive.read(filename))

        strings = [
            "".join(t.firstChild.data for t in item.getElementsByTagName("t") if t.firstChild)
            for item in xml("xl/sharedStrings.xml").getElementsByTagName("si")
        ]
        rows = []
        for row in xml("xl/worksheets/sheet1.xml").getElementsByTagName("row")[1:]:
            fields = {}
            for cell in row.getElementsByTagName("c"):
                key = cell.getAttribute("r").rstrip("0123456789")
                value = cell.getElementsByTagName("v")
                if key in "ABDEFGPQT" and value and value[0].firstChild:
                    raw = value[0].firstChild.data
                    fields[key] = (strings[int(raw)] if cell.getAttribute("t") == "s" else raw).strip()
            rows.append(fields)
    if {row["A"] for row in rows} != {f"PB{i}" for i in range(1, 41)} or len(rows) != 40:
        raise ValueError("Unexpected trial IDs")
    return rows


def require(actual, expected, name):
    if actual != expected:
        raise SystemExit(f"{name}: recounted {actual!r}, published {expected!r}")


def receiver(row):
    return frozenset(row["D"].upper().split())


def familiar_enough(mate, ally):
    if mate.get("Q", "") in ("", "NA") or ally.get("Q", "") in ("", "NA"):
        return False
    return Fraction(ally["Q"]) >= Fraction(mate["Q"])


def mentions_female(text):
    return "female" in re.findall(r"\w+", text.casefold())


def count_complete(rows):
    total = 0
    for rect in combinations(rows, 4):
        receivers = {receiver(row) for row in rect}
        if len(receivers) != 2:
            continue
        a, b = receivers
        if not a or not b or a & b:
            continue
        callers = {row["B"].upper() for row in rect}
        if len(callers) == 2 and len({(receiver(row), row["B"].upper()) for row in rect}) == 4:
            total += 1
    return total


def reciprocal_pairs(mates, allies):
    oriented = defaultdict(list)
    for mate, ally in product(mates, allies):
        x, y = mate["B"].upper(), ally["B"].upper()
        people = receiver(mate)
        if x != y and people and people == receiver(ally):
            oriented[x, y].append((mate, ally))
    for x, y in sorted(oriented):
        if x >= y:
            continue
        for left, right in product(oriented[x, y], oriented.get((y, x), [])):
            if not receiver(left[0]) & receiver(right[0]):
                yield left, right


def verify(path, expected):
    rows = read_design(path)
    mates = [row for row in rows if row["P"] == "second"]
    allies = [row for row in rows if row["P"] == "third"]
    require(len(mates) + len(allies), len(rows), "classified rows")
    linked = [(m, a) for m, a in product(mates, allies) if familiar_enough(m, a)]
    reference = expected["audit"]["reference"]
    require(len(mates) * len(allies), reference["cross_status_pairs"], "reference pairs")
    require(len(linked), reference["reversals_or_equal"], "reference familiarity reversals")
    require(len({a["A"] for _, a in linked}), reference["distinct_other_reversal_trials"], "reference ally trials")
    tiers = expected["audit"]["tiers"]
    require(count_complete(rows), tiers["complete"]["rectangles"], "complete rectangles")

    masks = Counter()
    main = []
    any_context_strict = 0
    listed_with_order_and_reversal = 0
    for left, right in reciprocal_pairs(mates, allies):
        order = all(m["G"] == a["G"] for m, a in (left, right))
        reverse = all(familiar_enough(m, a) for m, a in (left, right))
        rect = left + right
        no_female = all(row["A"] != "PB33" and not mentions_female(row.get("E", "")) for row in rect)
        mask = "".join("1" if passed else "0" for passed in (order, no_female, reverse))
        masks[mask] += 1
        if reverse and all(Fraction(a["Q"]) > Fraction(m["Q"]) for m, a in (left, right)):
            any_context_strict += 1
        if order and reverse and all(mentions_female(row.get("E", "")) for row in rect):
            listed_with_order_and_reversal += 1
        if mask == "111":
            main.append(rect)

    audit = expected["audit"]
    require(sum(masks.values()), tiers["reciprocal"]["rectangles"], "reciprocal rectangles")
    require({f"{i:03b}": masks[f"{i:03b}"] for i in range(8)},
            audit["mask_pass_order_female_sri"], "all blocker masks")
    require(len(main), tiers["all_main_gates"]["rectangles"], "main coverage")
    require(any_context_strict, audit["sri_strict_any_context"], "strict familiarity reversals at both receivers")
    require(listed_with_order_and_reversal, audit["order_sri_all_female_listed"], "listed-female sensitivity")
    require(sum(all(not mentions_female(row.get("T", "")) for row in rect) for rect in main),
            audit["all_gates_no_female_note"], "all female mentions removed")
    if main:
        raise SystemExit("Published zero-support verdict requires no eligible rectangles")
    require(expected["durations"], {"scored": 0, "missing_duration": 0}, "duration abstention")
    print(f"Verified {tiers['complete']['rectangles']} complete, {sum(masks.values())} reciprocal, "
          f"{len(main)} eligible. Both enumerators agree on every blocker mask.")


if __name__ == "__main__":
    published = Path(__file__).with_name("output.json")
    verify(Path(sys.argv[1]), json.loads(published.read_text(encoding="utf-8")))
