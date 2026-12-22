"""Second calculation for longer-faster-transfer-plan.md, sharing no code with the first, plus checks added after the score.

  python -I longer_faster_transfer_check.py rsos211737_si_002.xlsx

Standard library only. The workbook's XML is read directly.
"""
import itertools
import math
import random
import re
import statistics as st
import sys
import xml.etree.ElementTree as ET
import zipfile
from collections import Counter, defaultdict

NS = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
REL = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id"


def cells(path, wanted):
    """Yield each row of a sheet as {column letters: text}."""
    book = zipfile.ZipFile(path)
    shared = ["".join(t.text or "" for t in s.iter(NS + "t")) for s in ET.fromstring(book.read("xl/sharedStrings.xml"))]
    links = {r.get("Id"): r.get("Target") for r in ET.fromstring(book.read("xl/_rels/workbook.xml.rels"))}
    sheet = next(s for s in ET.fromstring(book.read("xl/workbook.xml")).iter(NS + "sheet") if s.get("name") == wanted)
    for _, row in ET.iterparse(book.open("xl/" + links[sheet.get(REL)].removeprefix("/xl/"))):
        if row.tag == NS + "row":
            out = {}
            for c in row:
                v = c.find(NS + "v")
                if v is not None and v.text:
                    out[re.match("[A-Z]+", c.get("r")).group()] = shared[int(v.text)] if c.get("t") == "s" else v.text
            yield out
            row.clear()


def read(path):
    """(place, date, clicks, gaps in seconds, unit, recording), and the number of rows left out for each reason."""
    rows, why = [], Counter()
    table = cells(path, "FULL")
    name = {title: col for col, title in next(table).items()}
    for r in table:
        get = lambda title: r.get(name[title], "")
        year = int(float(get("Year")))
        if 1995 < year < 2018:
            why["2005-2016"] += 1
            continue
        gaps = [g for g in (float(get(f"ICI{k}") or 0) for k in range(1, 41)) if g > 0]
        clicks = int(float(get("NumClicks")))
        if not 3 <= clicks <= 10:
            why["not 3 to 10 clicks"] += 1
        elif len(gaps) + 1 != clicks:
            why["gaps do not match clicks"] += 1
        elif not get("LocName"):
            why["no place"] += 1
        else:
            rows.append((get("LocName"), (year, int(float(get("Month"))), int(float(get("Day")))), clicks, gaps, get("FVUnit"), get("REC")))
    return rows, why


def dates(rows):
    """{place: [(date, slope, codas)]} for dates with 20 codas, 5 outside the commonest count, and places with 8 dates."""
    pool, out = defaultdict(list), defaultdict(list)
    for r in rows:
        pool[r[:2]].append((math.log(r[2] - 1), math.log(sum(r[3]) / len(r[3])), r[2]))
    for (place, date), v in sorted(pool.items()):
        if len(v) >= 20 and len(v) - max(Counter(n for *_, n in v).values()) >= 5:
            x, y, _ = zip(*v)
            out[place].append((date, st.covariance(x, y) / st.variance(x), len(v)))
    return {k: v for k, v in out.items() if len(v) >= 8}


def flip(b):
    """Two-sided sign-flip p: every sign pattern up to 16 dates, 200,000 random ones beyond."""
    total = abs(sum(b)) - 1e-9
    if len(b) <= 16:
        return st.fmean(abs(sum(s * x for s, x in zip(signs, b))) >= total for signs in itertools.product((-1, 1), repeat=len(b)))
    rng = random.Random(1489)
    hits = 0
    for _ in range(200_000):
        bits = rng.getrandbits(len(b))
        hits += abs(sum(x if bits >> i & 1 else -x for i, x in enumerate(b))) >= total
    return (hits + 1) / 200_001


def report(title, rows):
    print(title)
    result = {k: ([s for _, s, _ in v], sum(n for *_, n in v)) for k, v in dates(rows).items()}
    p = {k: flip(b) for k, (b, _) in result.items()}
    worst = 0
    for i, k in enumerate(sorted(p, key=p.get)):
        worst = max(worst, min(1, p[k] * (len(p) - i)))
        b, n = result[k]
        print(f"  {k} {len(b)} dates {n} codas  slope {st.fmean(b):+.3f}  p {p[k]:.5f}  adjusted {worst:.5f}")


def copies(rows, near):
    """Rows whose gaps repeat an earlier row of the same day, at any place, within `near` seconds each."""
    seen, repeated = defaultdict(list), []
    for i, r in enumerate(rows):
        same = seen[r[1], r[2]]
        if any(all(abs(a - b) <= near for a, b in zip(r[3], g)) for g in same):
            repeated.append(i)
        else:
            same.append(r[3])
    return repeated


def main():
    rows, why = read(sys.argv[1])
    print("rows kept", len(rows), " left out", dict(why))
    report("PLANNED, second program", rows)
    print("\nEverything below was added after the score")
    for near, label in ((1e-7, "identical gaps"), (.002, "every gap within 2 ms")):
        bad = set(copies(rows, near))
        tested = Counter(rows[i][0] for i in bad)
        print(f"repeats inside a day, {label}: {len(bad)}", {k: tested[k] for k in ("DOM", "MAR", "SLU")})
        report("  without them", [r for i, r in enumerate(rows) if i not in bad])
    print("slope of each date (date, slope, codas, commonest unit)")
    units = defaultdict(Counter)
    for r in rows:
        units[r[:2]][r[4]] += 1
    found = dates(rows)
    for place, v in found.items():
        print(f"  {place}: median {st.median(s for _, s, _ in v):+.3f}")
        for date, s, n in v:
            print("    {}-{:02}-{:02}".format(*date), f"{s:+.3f} {n:4d} {units[place, date].most_common(1)[0][0]}")
    for lo, hi in ((1981, 1995), (2018, 2020)):
        b = [s for d, s, _ in found["DOM"] if lo <= d[0] <= hi]
        print(f"  DOM {lo}-{hi}: {len(b)} dates, slope {st.fmean(b):+.3f}, median {st.median(b):+.3f}")


if __name__ == "__main__":
    main()
