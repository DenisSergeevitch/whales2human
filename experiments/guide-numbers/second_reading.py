"""Check the record of the second reading: the draw, the first reader's kinds and the count of equal kinds.

Usage, from the repository root:
    python3 -I experiments/guide-numbers/second_reading.py

Reads accepted.txt and second-reading.csv beside this file. Standard library only. Nothing is written.
"""
import csv
import random
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
LINE = re.compile(r"  line (\d+): (\S+) not on (.*?): (\w+), row (\d+) of the list\. ")


def listed() -> list[tuple[str, ...]]:
    """The 102 numbers of accepted.txt in its order: guide, line, number, files, kind, row."""
    out, guide = [], ""
    for text in (HERE / "accepted.txt").read_text(encoding="utf-8").splitlines():
        if text and not text.startswith(" "):
            guide = text
        m = LINE.match(text)
        if m:
            line, number, files, kind, row = m.groups()
            out.append((guide, line, number, files, kind, row))
    return out


def draw(items: list[tuple[str, ...]]) -> list[tuple[str, ...]]:
    """Two numbers of each guide, or its only one, then others from all guides up to 40. Seed 2796."""
    rng = random.Random(2796)
    guides: dict[str, list[tuple[str, ...]]] = {}
    for item in items:
        guides.setdefault(item[0], []).append(item)
    picked = []
    for of_guide in guides.values():
        picked += rng.sample(of_guide, min(2, len(of_guide)))
    rest = [item for item in items if item not in picked]
    picked += rng.sample(rest, 40 - len(picked))
    return sorted(picked, key=items.index)


def main() -> None:
    items = listed()
    with (HERE / "second-reading.csv").open(encoding="utf-8", newline="") as handle:
        record = list(csv.DictReader(handle))
    kept = [tuple(r[c] for c in ("guide", "line", "number", "looked_on", "first_kind", "row")) for r in record]
    print(f"{len(items)} numbers in accepted.txt, {len(record)} in the sample")
    print(f"the draw gives the same {len(record)}, with the same first kinds: {'yes' if draw(items) == kept else 'NO'}")
    same = [r for r in record if r["first_kind"] == r["second_kind"]]
    print(f"same kind: {len(same)} of {len(record)}")
    for r in record:
        if r not in same:
            print(f"  row {r['row']}, {r['number']} of {r['guide']}, line {r['line']}: first {r['first_kind']}, second {r['second_kind']}")
    if draw(items) != kept:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
