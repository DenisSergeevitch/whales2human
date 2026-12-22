"""Recount the tables in theories/failure-map.md without failure_map.py, and check the links."""
import csv
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MAP = ROOT / "theories" / "failure-map.md"
INDEX = ROOT / "theories" / "failed" / "README.md"


def load(name):
    with open(ROOT / "experiments" / f"failure-map-{name}.csv", encoding="utf-8", newline="") as f:
        return {row["page"]: row for row in csv.DictReader(f)}


def main():
    pages, codes, second = load("pages"), load("codes"), load("second")
    text, wrong = MAP.read_text(encoding="utf-8"), []

    def expect(label, found, wanted):
        if found != wanted:
            wrong.append(f"{label}: page says {found}, recount gives {wanted}")

    expect("coded pages", set(codes), set(pages))
    tables, cells = [], 0
    for block in re.findall(r"(?:^\|.*\n)+", text, re.M):
        tables.append([[c.strip() for c in line.strip("|\n").split("|")] for line in block.splitlines()])
    expect("tables", len(tables), 2)
    for (head, _, *rows), by_source in zip(tables, (False, True)):
        for name, total, *counts in rows:
            if by_source:
                group = [p for p in pages if name in pages[p]["sources"].split()]
            else:
                group = [p for p in pages if name in ("all", codes[p]["question"])]
            field = "question" if by_source else "defeat"
            expect(name, int(total), len(group))
            for column, count in zip(head[2:], counts):
                expect(f"{name}/{column}", int(count), len([p for p in group if codes[p][field] == column]))
                cells += 1

    dominica = [p for p in pages if {"S01", "S19A"} & set(pages[p]["sources"].split())]
    norway = [p for p in pages if codes[p]["question"] == "hunting"
              and {"S148M", "S160W", "S101T", "S95T", "S164F", "S101B"} & set(pages[p]["sources"].split())]
    same = [sum(codes[p][f] == second[p][f] for p in second) for f in ("question", "defeat")]
    soft = [p for p in second if codes[p]["defeat"] == "unstable"]
    kept = sum(second[p]["defeat"] == "unstable" for p in soft)
    for phrase in (f"{len(dominica)} of {len(pages)} link the Dominica dialogues",
                   f"{len(norway)} of the 46 pages link", f"matched in {same[0]} (", f"reason in {same[1]} (",
                   f"On {len(second)} pages", f"only {kept} of its {len(soft)} pages",
                   f"{sum(not r['sources'] for r in pages.values())} pages link no source"):
        if phrase not in text:
            wrong.append(f"missing from the page: {phrase}")

    links = [t for t in re.findall(r"\]\(([^)#]+)[^)]*\)", text) if not t.startswith("http")]
    wrong += [f"broken link: {t}" for t in links if not (MAP.parent / t).exists()]
    index = INDEX.read_text(encoding="utf-8")
    wrong += [f"not linked anywhere in the index: {p}" for p in pages if not re.search(rf"\]\({re.escape(p)}[)#]", index)]
    print("\n".join(wrong) or f"OK: {cells} cells, {len(links)} links, all {len(pages)} pages reachable from the index")
    sys.exit(bool(wrong))


if __name__ == "__main__":
    main()
