"""Usage: python3 -I experiments/hawaii_coda_effect_encounters.py TABLES [--check | --controls [--development]] [--moves N] [--procs N]
       python3 -I experiments/hawaii_coda_effect_encounters.py --workbook XLSX

Post hoc, asked for in review: the frozen scorer with the encounter as the unit in place of the date. Detections of one
ship belong to one encounter if less than HOURS pass between the end of one and the start of the next, and their first
positions are less than KM apart. An encounter with a development detection is development. TABLES is the folder that
hawaii_coda_effect_tables.py fills. --check runs the second scorer. --controls takes ordinary clicks and bursts by the rule for codas: none of the kind in the 30 s
before, counting every one. The frozen scorer looks back only to the last one it kept. --development does so on the
development dates, with the tables of #1171. --workbook joins the detections again from NOAA's
DetectionData.xlsx and compares with hawaii-coda-effect-detections.csv. Needs numpy and scipy.
"""

import argparse
import csv
import math
import re
import sys
import zipfile
from datetime import datetime, timedelta
from pathlib import Path
from xml.etree import ElementTree

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))

HOURS, KM = 6, 100
SPERM_WHALE = "46"
SHEET = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
# The detections that this project had used as whole encounters (#1090, #1171).
USED = {"1706": {"53", "58", "60", "62", "63", "121", "123", "287", "291"}, "1705": {"264", "266"}}


def listed():
    with Path(__file__).with_name("hawaii-coda-effect-detections.csv").open() as f:
        return list(csv.DictReader(f))


def detections(path):
    """(ship, number, start, end, latitude, longitude) of every detection of sperm whales, in order of time."""
    book = zipfile.ZipFile(path)
    texts = ["".join(t.text or "" for t in s.iter(SHEET + "t")) for s in ElementTree.fromstring(book.read("xl/sharedStrings.xml"))]
    out = []
    for n, sheet in enumerate(ElementTree.fromstring(book.read("xl/workbook.xml")).find(SHEET + "sheets"), 1):
        if "Odontocete" not in sheet.get("name"):
            continue
        for i, row in enumerate(ElementTree.fromstring(book.read(f"xl/worksheets/sheet{n}.xml")).iter(SHEET + "row")):
            c = {}
            for cell in row:
                if (v := cell.find(SHEET + "v")) is not None:
                    c[re.sub(r"\d", "", cell.get("r"))] = texts[int(v.text)] if cell.get("t") == "s" else v.text
            if i and SPERM_WHALE in (c.get("M"), c.get("N"), c.get("O")):
                start, end = (datetime(1899, 12, 30) + timedelta(days=float(c[k])) for k in "BC")
                out.append((sheet.get("name")[:4], c["D"], start, end, float(c["F"]), float(c["G"])))
    return sorted(out, key=lambda d: (d[0], d[2]))


def far(a, b):
    """Great circle in km."""
    p, q = math.radians(a[4]), math.radians(b[4])
    h = math.sin((q - p) / 2) ** 2 + math.cos(p) * math.cos(q) * math.sin(math.radians(b[5] - a[5]) / 2) ** 2
    return 2 * 6371 * math.asin(h**0.5)


def join(found):
    """{(ship, number): (encounter, role)}; an encounter is named after its first detection."""
    chains, last = [], None
    for d in found:
        near = last and d[0] == last[0] and d[2] - end < timedelta(hours=HOURS) and far(last, d) < KM
        end = max(end, d[3]) if near else d[3]
        if near:
            chains[-1].append(d)
        else:
            chains.append([d])
        last = d
    out = {}
    for chain in chains:
        role = "development" if any(d[1] in USED[d[0]] for d in chain) else "held out"
        out |= {(d[0], d[1]): (f"{chain[0][0]}-{chain[0][1]}", role) for d in chain}
    return out


def triggers(found, calls, what, least):
    """As hawaii_coda_effect.triggers, but quiet is measured from every earlier run of the kind."""
    import hawaii_coda_effect as frozen

    starts = np.array([c[0] for c in calls])
    kind = [(r[0], min(r[1], r[0] + 2.0), r[3], r[1]) for r in found if r[5] == what and r[2] >= least]
    after = frozen.WAIT + frozen.WIDE
    return [
        r[:3] for r in frozen.first(kind) if not ((starts > r[0] - frozen.QUIET) & (starts < r[3] + after)).any()
    ]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("tables", type=Path, nargs="?")
    ap.add_argument("--workbook", type=Path)
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--controls", action="store_true")
    ap.add_argument("--development", action="store_true")
    ap.add_argument("--moves", type=int, default=999)
    ap.add_argument("--procs", type=int, default=1)
    a = ap.parse_args()
    rows = listed()
    if a.workbook:
        now = join(detections(a.workbook))
        then = {(r["cruise"], r["detection"]): (r["encounter"], r["by_encounter"]) for r in rows}
        return print(f"{len(now)} detections, {len({v[0] for v in now.values()})} encounters, same as the list: {now == then}")
    unit = {f"{r['date']}-{r['detection']}": r["encounter"] for r in rows if r["by_encounter"] == "held out"}
    if a.check:
        import hawaii_coda_effect_check as second

        files = []
        for path in sorted(p for p in a.tables.glob("20*.npy") if p.stem in unit):
            t, z = (np.load(path, allow_pickle=False) / (1e5, 1e4)).T
            calls = second.coda_list(t, z)
            bouts = [c for i, c in enumerate(calls) if i == 0 or c[0] - calls[i - 1][0] > 30]
            files.append((unit[path.stem], [second.whale(t[i], z[i]) for i in second.chains(t, z)], bouts))
        second.compare(files, a.moves, False)
        return second.compare(files, a.moves, True)
    import hawaii_coda_effect as frozen

    if a.controls:
        frozen.triggers = triggers
    if a.development:
        return frozen.score(frozen.load(a.tables, False), a.procs, a.moves)
    some = [x | {"date": unit[x["name"]]} for x in frozen.load(a.tables, True) if x["name"] in unit]
    print(f"{len(some)} tables, {len({x['date'] for x in some})} encounters; every 'date' below is an encounter")
    if not a.controls:
        frozen.gate(some, a.procs, a.moves)
    frozen.score(some, a.procs, a.moves)


if __name__ == "__main__":
    main()
