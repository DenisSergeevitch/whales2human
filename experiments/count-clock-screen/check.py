"""Second count from workbook XML. No dependencies outside Python."""
import csv
import hashlib
import sys
from collections import defaultdict
from datetime import date, timedelta
from itertools import combinations
from pathlib import Path
from xml.etree import ElementTree as ET
from zipfile import ZipFile


def checked(path, digest):
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(path)
    return path


def table(path, digest):
    with checked(path, digest).open(encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def historical(path):
    with ZipFile(checked(path, "eafc86ec9aa42ecdfee20407cf0fd3b76e8719639d92e3a7e447365044d7bd29")) as z:
        strings = ["".join(s.itertext()) for s in ET.fromstring(z.read("xl/sharedStrings.xml"))]
        with z.open("xl/worksheets/sheet1.xml") as sheet:
            for _, row in ET.iterparse(sheet):
                if not row.tag.endswith("}row"):
                    continue
                cells = {}
                for c in row:
                    v = c.findtext("{*}v")
                    if v:
                        cells[c.get("r").rstrip("0123456789")] = (
                            strings[int(v)] if c.get("t") == "s" else v)
                row.clear()
                if cells.get("A") == "codaNUM2018":
                    header = cells
                    continue
                k = int(cells.get("A", 0))
                if not 1 <= k <= 4930:
                    continue
                x = {header[a]: v for a, v in cells.items() if a in header}
                assert not x.get("TsTo") and not x.get("Tag on + TsTo")
                day = date(1899, 12, 30) + timedelta(days=int(x["Date"]))
                assert 2005 <= day.year <= 2012 and x["REC"] and int(x["nClicks"]) > 0
                code = x.get("IDN", "")
                if code.isdigit() and int(code) not in (0, 9999):
                    yield k, day.isoformat(), x["REC"], int(code), int(x["nClicks"])


def allows(cues, returns):
    # A closer return requires a cue strictly on t's side of the midpoint.
    for p in set(returns):
        if returns.count(p) < 2:
            continue
        alternatives = [2*q for q in cues if q != p]
        if not alternatives:
            continue
        lo, hi = min(alternatives), max(alternatives)
        for t in set(returns):
            if (p < t and lo <= p+t < hi) or (p > t and lo < p+t <= hi):
                return True
    return False


def max_dates(pairs):
    # Try every subset of distinct date and unordered pair, largest first.
    choices = {(d, min(a, b), max(a, b)) for d, _, a, b in pairs}
    for n in range(len({x[0] for x in choices}), 0, -1):
        for subset in combinations(choices, n):
            if len({x[0] for x in subset}) == n and len({i for _, a, b in subset for i in (a, b)}) == 2*n:
                return n
    return 0


root = Path(sys.argv[1])
base = Path(__file__).resolve().parents[1]
s01 = table(root / "DominicaCodas.csv", "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45")
clips = table(base / "s07-join-audit/clip-rows.csv",
              "32e6191d3bbe28b43680dcec09abe1e69843de86059a2cb1be63a83ea081ba55")
mapped = {int(s01[int(x["line"])-2]["codaNUM2018"]): int(x["clip"]) for x in clips}
fragments = table(base / "borrow-links.csv",
                  "75e311fa035b751639f2c059e75b8bceae54cd90f30a138d79abc33cc378a466")
lookup = {int(x["uid"]): x["group"] for x in fragments if x["group"] and x["clip"]
          and mapped.get(int(x["uid"])) == int(x["clip"])}
wearers = {r["IDN"] for r in table(root / "codas.csv",
           "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856")
           if r["Focal"] and float(r["Focal"]) == 1}
named = list(historical(root / "Results.xlsx"))
assert len(named) == 1623
saved = defaultdict(set)
for line in Path(sys.argv[2]).read_text().splitlines():
    if line.startswith("pair\t"):
        _, mode, d, name, a, b = line.split("\t")
        saved[mode].add((d, name, int(a), int(b)))

for mode in ["primary", "check_roster", "check_mapped", "check_retained", "check_fragment"]:
    groups = defaultdict(lambda: defaultdict(list))
    for k, d, rec, who, n in named:
        if mode == "check_roster" and str(who) in wearers:
            continue
        if mode in ("check_mapped", "check_retained", "check_fragment") and k not in mapped:
            continue
        if mode in ("check_retained", "check_fragment"):
            j = mapped[k]
            if not (j <= 362 or 777 <= j <= 816 or j in (1202, 1203)):
                continue
        if mode == "check_fragment":
            if k not in lookup:
                continue
            rec = str((rec, lookup[k]))
        groups[d, rec][who].append(n)
    pairs = {(d, rec, a, b) for (d, rec), g in groups.items()
             for a in g for b in g if a != b and allows(g[a], g[b])}
    assert pairs == saved[mode]
    print(mode, len(pairs), len({d for d, *_ in pairs}), max_dates(pairs))
