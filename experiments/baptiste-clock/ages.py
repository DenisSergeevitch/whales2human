"""Compare two readings of the age axes. No image or source table exported."""
from datetime import date, timedelta
from hashlib import sha256
from pathlib import Path
import re
import runpy
import sys

import pymupdf

source = runpy.run_path(str(Path(__file__).resolve().parents[1] / "juvenile_voice.py"))
check = source["require"]


def read_again(pdf):
    """Use native PDF geometry and measure axis ticks, without the SVG transforms."""
    with pymupdf.open(pdf) as doc:
        paths = doc[4].get_drawings()
    scales = []
    for y, count, years in [(235.53, 11, 50), (219.15, 9, 8)]:
        ticks = sorted(d["rect"].x0 for d in paths
                       if abs(d["rect"].y0 - y) < .02 and d["rect"].width < .001
                       and 2.8 < d["rect"].height < 3 and d["type"] in ("s", "fs"))
        check(len(ticks) == count, "tick count")
        step = (ticks[-1] - ticks[0]) / (count - 1)
        check(max(abs(t - ticks[0] - i * step) for i, t in enumerate(ticks)) < .003,
              "uneven ticks")
        scales.append((ticks[0], years / (ticks[-1] - ticks[0])))
    # Isolated vertical bars. Adult paths also have horizontal lines.
    # The first twelve series precede the inset in the drawing order.
    result = [{}, {}]
    for d in paths:
        if d["rect"].y0 >= 235 or d["type"] != "s" or abs(d["width"] - .41) > .001:
            continue
        if not all(i[0] == "l" and i[1].x == i[2].x for i in d["items"]):
            continue
        color = "".join(f"{round(c*255):02x}" for c in d["color"])
        name = source["LEGEND"][color]
        panel = int(name in result[0])
        check(name not in result[panel], "extra series")
        origin, slope = scales[panel]
        result[panel][name] = sorted((i[1].x - origin) * slope for i in d["items"])
    return result


def main(root):
    paper, supp = root / "paper.pdf", root / "ipi.pdf"
    for path, key in [(paper, "ARTICLE"), (supp, "SUPPLEMENT")]:
        check(sha256(path.read_bytes()).hexdigest() == source[key], "input changed")
    animals = source["table"](supp)
    rows = pymupdf.open(supp)[1].get_text().splitlines()
    singles = {name for name in animals if rows[rows.index(name)+5] == "1"}
    raw = source["bars"](paper)
    svg = [{k: [v[0] for v in group] for k, group in p.items()} for p in raw]
    native = read_again(paper)
    ranges = {n: [] for n in singles}
    across = []
    for label, panels in [("Poppler", svg), ("MuPDF", native)]:
        full, inset = panels
        check(full.keys() == inset.keys() == animals.keys(), "names")
        diffs = []
        for name, (born, _, years) in animals.items():
            for value, year in zip(full[name], years, strict=True):
                age_year = born.year + (born.timetuple().tm_yday - 1) / 365.25 + value
                check(year <= age_year < year+1, "wrong observation year")
            visible = [a for a in full[name] if a < 8.6]  # T-249
            diffs += [abs(a-b)*365.25 for a, b in zip(visible, inset[name], strict=True)]
        n = sum(map(len, full.values()))
        print(label, "juveniles", len(full), "full", n, "inset", len(diffs),
              "missing", n-len(diffs), "max panel gap days", f"{max(diffs):.5f}")
        for tag, panel in zip(("full", "inset"), panels):
            (age, who), (second, _) = sorted((a, k) for k, v in panel.items() for a in v)[:2]
            check(who == "Baptiste" and age < second, "youngest")
            days = [age * factor for factor in (365, 365.25, 366)]
            print(label, tag, who, "days", *(f"{v:.5f}" for v in days))
            check(all(int(v+.5) == 7 for v in days), "minimum in prose")
        for who in sorted(singles):
            birth, _, years = animals[who]
            check(len(years) == 1, "single file spans years")
            ranges[who].extend(int(panel[who][0]*factor+.5)
                               for panel in panels for factor in (365, 365.25, 366))
            print(label, "one file", who, years[0], "rounded days at 365.25",
                  *(int(panel[who][0]*365.25+.5) for panel in panels))
    for one, two in zip(svg, native):
        for name in animals:
            across += [abs(a-b)*365.25 for a, b in zip(one[name], two[name], strict=True)]
    print("matched positions", len(across), "max engine gap days", f"{max(across):.5f}")
    refs = sorted(set(re.findall(r'href="([^"]+[.]mp4)"', (root / "movies.html").read_text(), re.I)))
    digest = sha256("".join(n+"\n" for n in refs).encode()).hexdigest()
    check(digest == "0af9098d48ccacca61700b6a8e2d9b4aab4b5f1d1a05220173fa1d7f61ab1541",
          "movie listing changed")
    movies = {date.fromisoformat(n[:8]) for n in refs}
    for who in sorted(singles):
        born = animals[who][0]
        central = born + timedelta(days=int(svg[0][who][0]*365.25+.5))
        lo = born + timedelta(days=min(ranges[who]))
        hi = born + timedelta(days=max(ranges[who]))
        print(who, "calendar", central, "range", lo, hi, "distinct dates in index",
              sum(lo <= t <= hi for t in movies), "central date listed", central in movies)
    middle = animals["Baptiste"][0] + timedelta(days=7)
    for shift in range(4):
        dt = timedelta(days=shift)
        print("birth sensitivity +/-", shift, middle-dt, "through", middle+dt)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
