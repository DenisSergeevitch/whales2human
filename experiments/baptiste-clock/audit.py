"""Public text and filename checks. Does not open media or connect to a server."""
from collections import Counter
from datetime import date
from hashlib import sha256
from pathlib import Path
import re
import runpy
import sys
import unicodedata

import pymupdf
from pypdf import PdfReader

here = Path(__file__).resolve().parent
nursing = runpy.run_path(str(here.parent / "nursery-mew/audit.py"))
pins = {
    "report.pdf": "bbeac21b2cdcdf02f305291f433d57e3e5b0279e1fd65c588ce291f2002a3256",
    "alt.pdf": "fcd5d4d20e9f717827426c19895b31c105303f0977caf6d318e087a86ca7d605",
    "ipi.pdf": "dd569627061b8e657563d04d7b9e3f3c885226714631deb4959581b77e015862",
    "nursing.pdf": nursing["LANDSCAPE"],
    "paper.pdf": "61b7666a9f013664ace830879dd571d70a2847883910ed073e07596d6163bc0d",
}
subjects = ("Baptiste", "Germine", "Dos Calleux", "Issa", "Miss Tautou", "Eliot", "Tache blanche")


def check(ok, reason):
    if not ok:
        raise ValueError(reason)


def key(s):
    return re.sub("[^a-z0-9]", "", unicodedata.normalize("NFD", s.lower()))


def files(root):
    # No need to acquire or open a movie. Hash only the sorted hrefs to films.
    html = (root / "movies.html").read_text()
    links = re.findall(r'href="([^"]+[.]mp4)"', html, re.I)
    unique = sorted(set(links))
    digest = sha256("".join(n+"\n" for n in unique).encode()).hexdigest()
    print("MP4 links, unique", len(links), len(unique), digest)
    check(digest == "0af9098d48ccacca61700b6a8e2d9b4aab4b5f1d1a05220173fa1d7f61ab1541",
          "movie listing changed")
    days = []
    for name in unique:
        check(re.match(r"^\d{8}_", name), "check date convention manually")
        days.append(date.fromisoformat(name[:8]))
    print("year, filenames, dates", [(y, sum(t.year == y for t in days),
          len({t for t in days if t.year == y})) for y in sorted({t.year for t in days})])
    print("2017 earliest", min(d for d in days if d.year == 2017))
    print("date hits", sum(any(code in key(n) for code in
          ("20170314", "20170316", "14032017", "16032017")) for n in unique),
          "name hits", sum(any(key(s) in key(n) for s in subjects) for n in unique))
    return set(days)


def diary(root):
    markers = {3: ["Redolfi"], 4: ["Jason", "60 cm"], 5: ["Mardi 14", "11h50"],
               6: ["30 clics", "contraire", "Germine", "Jason", "12h35", "Issa"],
               7: ["Jeudi 16", "9h20", "Eliot"], 8: ["9h50", "11h25", "Vendredi 17"],
               11: ["Jason", "piles"], 12: ["Jason", "eau de mer"]}
    for filename in ["report.pdf", "alt.pdf"]:
        with pymupdf.open(root / filename) as doc:
            check(len(doc) == 21, "diary pagination")
            for page, anchors in markers.items():
                text = key(doc[page-1].get_text())
                check(all(key(s) in text for s in anchors), (page, anchors))
            # The Friday heading on p. 8 is below both columns of the
            # preceding entry. Text extraction order alone is ambiguous.
            def top(page, term):
                return min(box.y0 for box in doc[page-1].search_for(term))

            check(top(7, "Jeudi") < top(7, "9h20") < top(7, "Jason"), "Thursday block")
            check(top(8, "Jason") < top(8, "allaiter") < top(8, "9h50") < top(8, "Vendredi"),
                  "group and nursing before Friday")
            check(top(8, "11h25") < top(8, "Vendredi"), "hull before Friday")
            x_mid = doc[7].rect.width / 2
            check(doc[7].search_for("9h50")[0].x0 < x_mid < doc[7].search_for("11h25")[0].x0,
                  "read left column first")
            page6 = key(doc[5].get_text())
            check(page6.count("30clics") >= 2 and "baptisteseulemet" in page6
                  and "contrairelerappel" in page6 and "2couples" in page6,
                  "body, caption and other pair passage")
    print("both editions have diary anchors on pages", *markers)
    print("both editions: two mentions of the train on p6, nursing and 11:25 above Friday on p8")


def film_check(path):
    table = nursing["two_parses"](path)
    # Third reading without the coordinate map or Poppler layout.
    pages = PdfReader(path).pages[23:27]
    rows = [" ".join(line.upper().split()) for p in pages for line in
            p.extract_text(extraction_mode="layout", layout_mode_space_vertically=False).splitlines()
            if re.match(r"^\s*20[12]\d ", line)]
    check(rows == [" ".join(" ".join(row).split()) for row in table], "nursing readings")
    focus = [r for r in table if r[0] == "2017" and "BAPTISTE" in r[2].split()]
    print("nursing rows", len(rows), "Baptiste 2017", len(focus), "dates",
          len({r[1] for r in focus}), "shared calf rows", sum(" AND " in r[2] for r in focus))
    for day, other, start, end in [("03 14", "GERMINE", 710, 755),
                                   ("03 16", "DOS CALLEUX", 560, 590)]:
        same = [r for r in table if r[:2] == ("2017", day)]
        b = [r for r in focus if r[1] == day]
        print(day, "all, calf, pair", len(same), len(b), sum(r[3] == other for r in b))
        hits = Counter()
        for row in b:
            t = nursing["minutes"](row[7])
            # Non-empty intersection of [t+d, t+d+60) and [start, end), in seconds.
            lo, hi = 60*(start-t)-59, 60*(end-t)-1
            shift = max(lo, -hi, 0)
            brute = min(abs(60*(t-i) + j) for i in range(start, end)
                        for j in range(-59, 60))
            check(brute == shift, "shift")
            print("adult", row[3], "minute", f"{t//60:02}:{t%60:02}", "min |shift| s", shift)
            for margin in (0, 60):
                hits[margin] += int(shift <= margin)
        print("compatible starts, +/-0 and +/-60 s", hits[0], hits[60])


def intervals(path):
    raw = pymupdf.open(path)[1].get_text().splitlines()
    lines = PdfReader(path).pages[1].extract_text().splitlines()
    words = " ".join(" ".join(lines).split())
    years = list(map(int, raw[8:16]))
    entries = {}
    for i in range(16, raw.index("Total"), 16):
        row = raw[i:i+16]
        check(" ".join(row) in words, row[0])
        counts = dict(zip(years, map(int, row[8:]), strict=True))
        check(sum(counts.values()) == int(row[6]), row[0])
        entries[key(row[0])] = (int(row[5]), row[6], row[7], counts)
    print("animals, sum of per-animal files, intervals", len(entries),
          sum(v[0] for v in entries.values()), sum(int(v[1]) for v in entries.values()))
    print("animal, files, IPI, %JASON, 2017 IPI, nonzero years")
    for subject in subjects:
        if key(subject) not in entries:
            print(subject, "absent")
            continue
        count, ipi, percent, cells = entries[key(subject)]
        print(subject, count, ipi, percent, cells[2017], *(yr for yr in years if cells[yr]))


def recordings(path):
    a = pymupdf.open(path)[3].get_text()
    b = PdfReader(path).pages[3].extract_text()
    totals = []
    for page in [a, b]:
        text = " ".join(page.split())
        stated = re.search(r"total number of (\d+) videos", text).group(1)
        annual = re.findall(r"(20\d\d) (\d+) GoPro Hero", text)
        totals.append((stated, annual))
    check(totals[0] == totals[1] and len(annual) == 8, "paper table")
    print("videos, prose, Table 2 sum, 2017", stated, sum(int(n) for _, n in annual),
          dict(annual)["2017"])


def main(root):
    for filename, pin in pins.items():
        check(sha256((root / filename).read_bytes()).hexdigest() == pin, filename)
    diary(root)
    film_check(root / "nursing.pdf")
    intervals(root / "ipi.pdf")
    recordings(root / "paper.pdf")
    files(root)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
