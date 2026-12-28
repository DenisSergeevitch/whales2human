"""Replay the frozen reciprocal crossover audit on the pinned S2555K workbook."""
import hashlib
import json
import re
import sys
import zipfile
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal
from itertools import combinations, product
from pathlib import Path
from xml.etree import ElementTree

SHA256 = "f5f1451094315f0519454965832c8535d3676bf40f776fcb998fbc7641a0fb85"
FEMALE = re.compile(r"\bfemale\b", re.IGNORECASE)


@dataclass(frozen=True)
class Trial:
    id: str
    caller: str
    receiver: tuple
    alliance: str
    order: int
    teammate: bool
    sri: Decimal | None
    listed: bool
    noted: bool


def values(path, columns):
    with zipfile.ZipFile(path) as archive:
        shared = ElementTree.fromstring(archive.read("xl/sharedStrings.xml"))
        strings = ["".join(t.text or "" for t in item.findall(".//{*}t")) for item in shared]
        sheet = ElementTree.fromstring(archive.read("xl/worksheets/sheet1.xml"))
    for row in sheet.findall(".//{*}row")[1:]:
        cells = {}
        for cell in row:
            column = cell.attrib["r"].rstrip("0123456789")
            value = cell.find("{*}v")
            if column in columns and value is not None:
                raw = value.text
                cells[column] = (strings[int(raw)] if cell.get("t") == "s" else raw).strip()
        yield cells


def number(raw):
    return None if raw in ("", "NA") else Decimal(raw)


def read_trials(path):
    rows = []
    for cells in values(path, "ABDEFGPQT"):
        receiver = tuple(sorted(cells["D"].upper().split()))
        order = int(cells["G"])
        kind = cells["P"]
        sri = number(cells.get("Q", ""))
        if (not receiver or len(set(receiver)) != len(receiver) or order not in (1, 2)
                or kind not in ("second", "third") or not cells["B"] or not cells["F"]
                or (sri is not None and not 0 <= sri <= 1)):
            raise ValueError(f"Malformed design row {cells['A']}")
        rows.append(Trial(cells["A"], cells["B"].upper(), receiver, cells["F"], order,
                          kind == "second", sri, bool(FEMALE.search(cells.get("E", ""))),
                          bool(FEMALE.search(cells.get("T", "")))))
    if sorted(row.id for row in rows) != sorted(f"PB{i}" for i in range(1, 41)):
        raise ValueError("Expected exactly PB1 through PB40")
    return rows


def complete_rectangles(rows):
    cells = defaultdict(list)
    for row in rows:
        cells[row.receiver, row.caller].append(row)
    for left, right in combinations(sorted({r.receiver for r in rows}), 2):
        if set(left).intersection(right):
            continue
        common = {caller for receiver, caller in cells if receiver == left}
        common &= {caller for receiver, caller in cells if receiver == right}
        for x, y in combinations(sorted(common), 2):
            yield from product(cells[left, x], cells[left, y], cells[right, x], cells[right, y])


def ordered_as_teammates(rect):
    ax, ay, bx, by = rect
    pattern = tuple(row.teammate for row in rect)
    if pattern == (True, False, False, True):
        return ax, ay, by, bx
    if pattern == (False, True, True, False):
        return ay, ax, bx, by
    return None


def sri_gaps(rect):
    left, left_other, right, right_other = rect
    return tuple(other.sri - mate.sri if mate.sri is not None and other.sri is not None else None
                 for mate, other in ((left, left_other), (right, right_other)))


def blocker_mask(rect):
    a, a_other, b, b_other = rect
    order = a.order == a_other.order and b.order == b_other.order
    female = all(not row.listed and row.id != "PB33" for row in rect)
    reversal = all(gap is not None and gap >= 0 for gap in sri_gaps(rect))
    return f"{int(order)}{int(female)}{int(reversal)}"


def describe(rectangles):
    rows = {row for rect in rectangles for row in rect}
    return {
        "rectangles": len(rectangles),
        "caller_receiver_quartets": len({frozenset((r.receiver, r.caller) for r in rect)
                                        for rect in rectangles}),
        "trial_ids": len(rows),
        "receiver_sets": len({r.receiver for r in rows}),
        "callers": len({r.caller for r in rows}),
        "alliance_pairs": len({tuple(sorted((a.alliance, b.alliance)))
                               for a, _, b, _ in rectangles}),
    }


def max_disjoint(rectangles):
    possible = [frozenset(row.id for row in rect) for rect in rectangles]
    for size in range(min(10, len(possible)), 0, -1):
        for group in combinations(possible, size):
            if len(set().union(*group)) == 4 * size:
                return size
    return 0


def audit(rows):
    cross = list(product([r for r in rows if r.teammate], [r for r in rows if not r.teammate]))
    reversals = [(mate, other) for mate, other in cross
                 if mate.sri is not None and other.sri is not None and other.sri >= mate.sri]
    complete = list(complete_rectangles(rows))
    reciprocal = [oriented for rect in complete if (oriented := ordered_as_teammates(rect))]
    screened = [(rect, blocker_mask(rect)) for rect in reciprocal]
    masks = Counter(mask for _, mask in screened)
    main = [rect for rect, mask in screened if mask == "111"]
    reversal_only = [rect for rect, mask in screened if mask[2] == "1"]
    strict = lambda rectangles: sum(all(gap > 0 for gap in sri_gaps(rect)) for rect in rectangles)
    results = {
        "reference": {
            "trials": len(rows), "teammates": sum(r.teammate for r in rows),
            "cross_status_pairs": len(cross), "reversals_or_equal": len(reversals),
            "strict_reversals": sum(other.sri > mate.sri for mate, other in reversals),
            "distinct_other_reversal_trials": len({other.id for _, other in reversals}),
            "female_listed_other_reversal_trials": len({other.id for _, other in reversals if other.listed}),
            "dates_available": False,
        },
        "tiers": {
            "complete": describe(complete),
            "reciprocal": describe(reciprocal),
            "order": describe([rect for rect, mask in screened if mask[0] == "1"]),
            "order_and_no_pre_cue_female_annotation": describe(
                [rect for rect, mask in screened if mask.startswith("11")]),
            "all_main_gates": describe(main),
        },
        "mask_pass_order_female_sri": {f"{n:03b}": masks[f"{n:03b}"] for n in range(8)},
        "passes_pairs": {
            "order_female": sum(mask[:2] == "11" for _, mask in screened),
            "order_sri": sum(mask[0] == mask[2] == "1" for _, mask in screened),
            "female_sri": sum(mask[1:] == "11" for _, mask in screened),
        },
        "either_sri_tied": len(main) - strict(main),
        "both_sri_strict": strict(main),
        "sri_pass_any_context": len(reversal_only),
        "sri_strict_any_context": strict(reversal_only),
        "all_gates_no_female_note": sum(all(not r.noted for r in rect) for rect in main),
        "order_sri_all_female_listed": sum(
            mask[0] == mask[2] == "1" and all(r.listed for r in rect) for rect, mask in screened),
        "all_gates_video_only": sum(all(r.id != "PB17" for r in rect) for rect in main),
        "max_trial_disjoint_main": max_disjoint(main),
    }
    return results, main


def contrasts(path, rectangles):
    if not rectangles:
        return {"scored": 0, "missing_duration": 0}
    needed = {r.id for rect in rectangles for r in rect}
    seconds = {cells["A"]: number(cells.get("L", "")) for cells in values(path, "AL")
               if cells["A"] in needed}
    if any(value is not None and value < 0 for value in seconds.values()):
        raise ValueError("Negative duration")
    records = []
    scored = []
    for rect in rectangles:
        a, a_other, b, b_other = (seconds[r.id] for r in rect)
        if None in (a, a_other, b, b_other):
            continue
        d_a, d_b = a - a_other, b - b_other
        records.append({"trial_ids_teammate_first": [r.id for r in rect], "pair_seconds": [str(d_a), str(d_b)],
                        "mean_seconds_vs_zero": str((d_a + d_b) / 2)})
        scored.append(rect)
    return {
        "scored": len(scored),
        "missing_duration": len(rectangles) - len(scored),
        "records": records,
        "after_caller_deletion": {c: sum(all(r.caller != c for r in rect) for rect in scored)
                                  for c in sorted({r.caller for rect in rectangles for r in rect})},
        "after_receiver_deletion": {" ".join(s): sum(all(r.receiver != s for r in rect) for rect in scored)
                                    for s in sorted({r.receiver for rect in rectangles for r in rect})},
    }


if __name__ == "__main__":
    path = Path(sys.argv[1])
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA256:
        raise SystemExit("Workbook SHA-256 does not match pinned S2555K")
    report, main = audit(read_trials(path))
    print(json.dumps({"audit": report, "durations": contrasts(path, main)}, indent=2))
