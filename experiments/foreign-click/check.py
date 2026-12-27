"""Recount the planned score from the source rows with separate code.

Usage: python -I check.py RETAG_CSV BIRTH_CSV_OR_XLSX
Shares nothing with entry.py. Works in whole microseconds.
"""

import csv
import sys
import zipfile
from collections import defaultdict
from math import log, sqrt
from xml.dom import pulldom

US = 1_000_000


def rows_of(path):
    """Yield (clock, unit, voice, wearer, start, gaps) in microseconds."""
    if path.endswith(".csv"):
        with open(path, encoding="utf-8-sig", newline="") as f:
            for r in csv.DictReader(f):
                n = int(float(r["nClicks"]))
                gaps = [
                    round(float(r["ICI" + str(i + 1)] or 0) * US)
                    for i in range(min(n - 1, 40))
                ]
                day = (
                    r["Date"]
                    .replace("/", "-")
                    .replace("מרץ", "03")
                    .replace("אפר", "04")
                    .replace("מאי", "05")
                )
                yield (
                    r["Tag"],
                    day,
                    r["Whale"],
                    r["Focal"] in ("1", "1.0"),
                    round(float(r["TsTo"]) * US),
                    gaps,
                )
        return
    with zipfile.ZipFile(path) as z:
        text = z.read("xl/sharedStrings.xml").decode()
        names = [s.split("</t>")[0].split(">")[-1] for s in text.split("<si>")[1:]]
        doc = pulldom.parse(z.open("xl/worksheets/sheet1.xml"))
        for event, node in doc:
            if event != "START_ELEMENT" or node.tagName != "row":
                continue
            doc.expandNode(node)
            if int(node.getAttribute("r")) < 3:
                continue
            val = []
            for c in node.getElementsByTagName("c"):
                v = c.getElementsByTagName("v")
                x = "".join(p.data for p in v[0].childNodes) if v else "0"
                val.append(names[int(x)] if c.getAttribute("t") == "s" else x)
            if len(val) < 5:
                continue
            gaps = []
            for x in val[4:43]:
                if float(x) <= 0:
                    break
                gaps.append(round(float(x) * US))
            yield val[0], val[0], val[1], True, round(float(val[3]) * US), gaps


def middle(v):
    v = sorted(v)
    h = len(v) // 2
    return v[h] if len(v) % 2 else (v[h - 1] + v[h]) / 2


def run(path):
    calls = []
    for clock, unit, voice, wearer, start, gaps in rows_of(path):
        if gaps and min(gaps) > 1000:
            t = [start]
            for g in gaps:
                t.append(t[-1] + g)
            calls.append((clock, unit, voice, wearer, t, gaps))
    clocks = defaultdict(list)
    for i, c in enumerate(calls):
        clocks[c[0]].append(i)
    alone, cases = defaultdict(list), []
    for i, (clock, unit, voice, wearer, t, gaps) in enumerate(calls):
        if not wearer or len(t) < 5:
            continue
        others = [
            calls[j]
            for j in clocks[clock]
            if j != i
            and calls[j][4][0] - t[-1] <= US // 4
            and t[0] - calls[j][4][-1] <= US // 4
        ]
        if not others:
            alone[unit, len(gaps)].append((i, gaps))
            continue
        if voice in [o[2] for o in others]:
            continue
        x = min(o[4][0] for o in others)
        if not t[0] < x < t[-1]:
            continue
        if any(abs(p - q) < 3000 for o in others for p in o[4] for q in t):
            continue
        k = max(j for j in range(len(gaps)) if t[j] < x)
        if 0 < k < len(gaps) - 1 and x - t[k] >= 20000 and t[k + 1] - x >= 20000:
            cases.append((unit, k, gaps))
    units = defaultdict(list)
    for unit, k, gaps in cases:
        rank = []
        for i, other in alone[unit, len(gaps)]:
            off = [
                abs(log(a / b))
                for j, (a, b) in enumerate(zip(gaps, other, strict=True))
                if abs(j - k) != 1
            ]
            rank.append((sum(off) / len(off), i, other))
        best = [o for d, _, o in sorted(rank)[:8] if d <= 0.15]
        if len(best) < 3:
            continue
        side = [
            log(gaps[j]) - middle([log(o[j]) for o in best]) for j in (k - 1, k + 1)
        ]
        if max(map(abs, side)) <= 0.4:
            units[unit].append(side[1] - side[0])
    w = {u: sqrt(len(v)) for u, v in units.items()}
    score = sum(w[u] * sum(v) / len(v) for u, v in units.items()) / sum(w.values())
    n = sum(map(len, units.values()))
    print(
        f"{n} cases, {len(units)} units, difference {100 * score:+.2f}%, longer in {sum(x > 0 for v in units.values() for x in v)}"
    )


if __name__ == "__main__":
    for name in sys.argv[1:]:
        run(name)
