"""Second program, written from the text of plan.md. Shares no code with five_six.py.

  python3 -I check.py CARIBBEAN.xlsx MEDITERRANEAN.csv
"""
import csv, math, random, statistics as st, sys, zipfile
from xml.dom import pulldom

random.seed(7)
CLAN = {**dict.fromkeys("14 7 18 7-18 8 A D DD F U F-U J N R T V T-V".split(), "EC1"),
        **dict.fromkeys("15 16 20-Y 21 22 4 5 EE H K P X".split(), "EC2")}
JOIN = {"F": "FU", "U": "FU", "F-U": "FU", "T": "TV", "V": "TV", "T-V": "TV", "7": "7+18", "18": "7+18", "7-18": "7+18"}


def cells(path):
    z = zipfile.ZipFile(path)
    words, now = [], None
    for ev, n in pulldom.parse(z.open("xl/sharedStrings.xml")):
        if ev == "START_ELEMENT" and n.tagName == "si":
            now = ""
        elif ev == "CHARACTERS" and now is not None:
            now += n.data
        elif ev == "END_ELEMENT" and n.tagName == "si":
            words.append(now)
            now = None
    row, ref, kind, val = {}, None, None, None
    for ev, n in pulldom.parse(z.open("xl/worksheets/sheet2.xml")):
        if ev == "START_ELEMENT":
            if n.tagName == "row":
                row = {}
            elif n.tagName == "c":
                ref, kind = n.getAttribute("r").rstrip("0123456789"), n.getAttribute("t")
            elif n.tagName == "v":
                val = ""
        elif ev == "CHARACTERS" and val is not None:
            val += n.data
        elif ev == "END_ELEMENT":
            if n.tagName == "v":
                row[ref], val = words[int(val)] if kind == "s" else val, None
            elif n.tagName == "row":
                yield row


def codas():
    it = cells(sys.argv[1])
    names = {v: k for k, v in next(it).items()}
    for r in it:
        g = lambda k: r.get(names[k], "")
        if g("FVUnit") in CLAN:
            v = [float(g(f"ICI{i}") or 0) for i in range(1, 41)]
            yield CLAN[g("FVUnit")], JOIN.get(g("FVUnit"), g("FVUnit")), ("C", g("Year"), g("Month"), g("Day")), int(float(g("NumClicks"))), v
    for r in csv.DictReader(open(sys.argv[2])):
        if r["loc"] == "HEL" and r["dialectname"] == "fast" and r["socunit"] and "UNK" not in r["socunit"]:
            yield "GR", r["socunit"], ("G", r["year"], r["month"], r["day"]), int(r["nclicks"]), [float(r[f"ICI{i}"]) for i in range(1, 10)]


lean, seen = {}, {}
for clan, group, date, n, v in codas():
    if n in (5, 6) and sum(a > 0 for a in v) == n - 1 and all(a > 0 for a in v[:n - 1]):
        g = v[:n - 1]
        if any(max(abs(a - b) for a, b in zip(g, h)) <= .002 for h in seen.setdefault((date, n), [])):
            continue
        seen[date, n].append(g)
        lean.setdefault((clan, group), {5: [], 6: []})[n].append((date, math.log(g[-1] / st.fmean(g[:-1]))))


def link(points):
    """points: (stratum, x, y)"""
    out = []
    for s in sorted({p[0] for p in points}):
        q = [p for p in points if p[0] == s]
        a, b = st.fmean(p[1] for p in q), st.fmean(p[2] for p in q)
        out += [(p[1] - a, p[2] - b) for p in q]
    return sum(a * b for a, b in out) / math.sqrt(sum(a * a for a, _ in out) * sum(b * b for _, b in out))


def chance(points, draws=4999):
    r, n = link(points), 0
    for _ in range(draws):
        w = []
        for s in sorted({p[0] for p in points}):
            q = [p for p in points if p[0] == s]
            w += [(s, p[1], y) for p, y in zip(q, random.sample([p[2] for p in q], len(q)))]
        n += abs(link(w)) >= abs(r) - 1e-12
    return r, (n + 1) / (draws + 1)


main = [(k[0], st.fmean(a for _, a in v[5]), st.fmean(a for _, a in v[6])) for k, v in lean.items() if min(map(len, v.values())) >= 10]
print("groups %d, link %+.3f, p %.4f" % (len(main), *chance(main)))
byday = []
for k, v in lean.items():
    d = {}
    for n in (5, 6):
        for date, a in v[n]:
            d.setdefault(date, {5: [], 6: []})[n].append(a)
    d = [(k, st.fmean(q[5]), st.fmean(q[6])) for q in d.values() if min(len(q[5]), len(q[6])) >= 5]
    byday += d if len(d) > 1 else []
print("dates inside groups, 5 or more of each: %d dates, %d groups, link %+.3f, p %.4f" % (len(byday), len({p[0] for p in byday}), *chance(byday)))
