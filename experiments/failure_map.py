"""List failed-theory pages, join the reader's codes, and draw the map.

pages   write the script-read fields to failure-map-pages.csv
sheet   print text for coding (--opening uses the page, not the index row)
agree   compare the two coding passes
draw    print the tables used in theories/failure-map.md
"""
import argparse
import csv
import random
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FAILED = ROOT / "theories" / "failed"
HERE = Path(__file__).resolve().parent
PAGES, CODES, SECOND = (HERE / f"failure-map-{n}.csv" for n in ("pages", "codes", "second"))
QUESTIONS = "reply content movement hunting caller wearer identity method".split()
DEFEATS = "simpler control unstable sparse invalid contrary".split()


def plain(text):
    text = re.sub(r"!?\[([^\]]*)\]\([^)]*\)", r"\1", text)
    return re.sub(r"\s+", " ", re.sub(r"[*`#>]", "", text)).strip()


def index_rows():
    rows = defaultdict(list)
    for line in (FAILED / "README.md").read_text(encoding="utf-8").splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if line.startswith("|") and len(cells) >= 2:
            link = re.search(r"\]\(([\w.-]+\.md)[^)]*\)", cells[0])
            if link:
                rows[link.group(1)].append(cells)
    return rows


def pages():
    rows, out = index_rows(), []
    for path in sorted(FAILED.glob("*.md")):
        if path.name == "README.md":
            continue
        text = path.read_text(encoding="utf-8-sig")  # one page starts with a byte order mark
        title = re.search(r"^#\s+(.+)$", text, re.M)
        pr = re.search(r"whales2human/pull/(\d+)", text)
        sources = sorted({s.upper() for s in re.findall(r"SOURCES\.md#(s\d+[a-z]?)-", text)},
                         key=lambda s: (int(re.search(r"\d+", s).group()), s))
        out.append(dict(page=path.name, title=plain(title.group(1)) if title else "",
                        first_pr=pr.group(1) if pr else "", sources=" ".join(sources),
                        indexed=int(path.name in rows)))
    return out


def read(path):
    with path.open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def write(path, rows):
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, rows[0].keys(), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def sample():
    return random.Random(65).sample([r["page"] for r in read(PAGES)], 65)


def sheet(opening):
    rows = index_rows()
    todo = sample() if opening else [r["page"] for r in read(PAGES)]
    titles = {r["page"]: r["title"] for r in read(PAGES)}
    for page in todo:
        if opening or page not in rows:
            body = (FAILED / page).read_text(encoding="utf-8")
            body = plain(re.sub(r"^#\s+.+$", "", body, count=1, flags=re.M))
            text = body[:750 if opening else 420]
        else:
            text = " / ".join(plain(c)[:230] for c in rows[page][0][:2])
        print(f"{page[:-3]} | {titles[page][:110]} | {text}")


def agree():
    first, second = ({r["page"]: r for r in read(p)} for p in (CODES, SECOND))
    for field in ("question", "defeat"):
        same = sum(first[p][field] == second[p][field] for p in second)
        print(f"{field}: {same}/{len(second)} = {same / len(second):.1%}")
        for (a, b), n in Counter((first[p][field], second[p][field]) for p in second
                                 if first[p][field] != second[p][field]).most_common():
            print(f"  first {a}, second {b}: {n}")


def table(head, rows):
    print("| " + " | ".join(head) + " |")
    print("| --- |" + " ---: |" * (len(head) - 1))
    for r in rows:
        print("| " + " | ".join(str(x) for x in r) + " |")
    print()


def draw():
    info, codes = read(PAGES), {r["page"]: r for r in read(CODES)}
    names = {r["page"] for r in info}
    if names != set(codes) or len(info) != len(codes):
        raise SystemExit(f"Codes and pages differ: {sorted(names ^ set(codes))[:10]}")
    for r in codes.values():
        if r["question"] not in QUESTIONS or r["defeat"] not in DEFEATS:
            raise SystemExit(f"Unknown code: {r}")
    both, by_source, sources = Counter(), Counter(), Counter()
    for r in info:
        c = codes[r["page"]]
        both[c["question"], c["defeat"]] += 1
        for s in r["sources"].split():
            by_source[c["question"], s] += 1
            sources[s] += 1
    print(len(info), "pages,", sum(r["indexed"] == "0" for r in info), "not the first link of an index row,",
          sum(not r["sources"] for r in info), "without a linked source\n")
    table(["Question", "Pages", *DEFEATS],
          [[q, sum(both[q, d] for d in DEFEATS), *(both[q, d] for d in DEFEATS)] for q in QUESTIONS]
          + [["all", len(info), *(sum(both[q, d] for q in QUESTIONS) for d in DEFEATS)]])
    top = [s for s, _ in sources.most_common(12)]
    table(["Source", "Pages", *QUESTIONS],
          [[s, sources[s], *(by_source[q, s] for q in QUESTIONS)] for s in top])
    print("Not the first link of an index row:", " ".join(r["page"] for r in info if r["indexed"] == "0"))


def main():
    sys.stdout.reconfigure(encoding="utf-8")  # titles hold characters a Windows console code page lacks
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("step", choices=("pages", "sheet", "agree", "draw"))
    p.add_argument("--opening", action="store_true")
    a = p.parse_args()
    if a.step == "pages":
        write(PAGES, pages())
    elif a.step == "sheet":
        sheet(a.opening)
    else:
        {"agree": agree, "draw": draw}[a.step]()


if __name__ == "__main__":
    main()
