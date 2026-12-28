"""Second count for both plans. Shares no code with transfer.py or second.py.

Rebuilds the eligible calls of every table with its own readers, computes every
forecast with its own neighbour search and a different CRPS formula, and compares
the primary lines with the printed results.
"""

import csv
import hashlib
import re
import sys
import zipfile
import xml.etree.ElementTree as ET
from collections import defaultdict
from datetime import datetime
from pathlib import Path

import numpy as np

PINNED = {
    "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
    "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf",
    "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71",
    "7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d",
    "0fbb7f496d866284b99a27c052cfd535a8c3b37e035f9a6851c63679c4ff63c8",
}
TAGS = set("106a 114b 119a 061b 078a 085a 090a 091a 097a 100b 103a 115b 133a 134a".split())


def keep(gaps, n):
    gaps = [float(g) if g not in (None, "") else 0.0 for g in gaps][:max(n - 1, 0)]
    ok = (n >= 3 and len(gaps) == n - 1 and min(gaps) > 0
          and 0.015 <= gaps[0] <= 0.6 and 0.015 <= gaps[1] <= 0.6)
    return gaps if ok else None


def gap_columns(row):
    names = sorted((k for k in row if re.fullmatch(r"ICI\d+", k)), key=lambda k: int(k[3:]))
    return [row[k] for k in names]


def csv_rows(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        yield from csv.DictReader(f)


def dominica(path):
    out = []
    for r in csv_rows(path):
        if r["REC"][2:6] in TAGS:
            g = keep(gap_columns(r), int(r["nClicks"]))
            if g:
                out.append((r["REC"][2:6], g))
    return out


def pacific(path):
    return [(r["date"], g) for r in csv_rows(path) if len(r["date"]) == 10
            and (g := keep(gap_columns(r), int(r["nclicks"])))]


def mediterranean(path):
    return [(datetime.strptime(r["date"], "%m/%d/%Y").strftime("%Y-%m-%d"), g)
            for r in csv_rows(path) if r["codacontam"] == "clean"
            and (g := keep(gap_columns(r), int(r["nclicks"])))]


def galapagos(path):
    rows = list(csv_rows(path))
    firsts = sorted(float(r["ICI1"]) for r in rows if r["ICI1"] and float(r["ICI1"]) > 0)
    unit = 0.001 if firsts[len(firsts) // 2] > 5 else 1.0
    out = []
    for r in rows:
        g = [float(v) * unit for v in gap_columns(r) if v and float(v) > 0]
        g = keep(g, len(g) + 1)
        if g:
            out.append((r["date"], g))
    return out


def caribbean(path):
    main = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
    z = zipfile.ZipFile(path)
    strings = ["".join(t.text or "" for t in si.iter(main + "t"))
               for si in ET.fromstring(z.read("xl/sharedStrings.xml")).findall(main + "si")]
    book = ET.fromstring(z.read("xl/workbook.xml"))
    order = [s.get("name") for s in book.find(main + "sheets")]
    sheet = ET.fromstring(z.read(f"xl/worksheets/sheet{order.index('FULL') + 1}.xml"))
    table = []
    for row in sheet.iter(main + "row"):
        cells = {}
        for c in row.findall(main + "c"):
            letters = re.match(r"[A-Z]+", c.get("r")).group()
            i = 0
            for ch in letters:
                i = i * 26 + ord(ch) - 64
            v = c.find(main + "v")
            if v is not None:
                cells[i - 1] = strings[int(v.text)] if c.get("t") == "s" else v.text
        table.append(cells)
    head = {v: k for k, v in table[0].items()}
    first = head["ICI1"]
    width = max(table[0]) + 1
    calls, training = [], set()
    for cells in table[1:]:
        date = "%04d-%02d-%02d" % tuple(int(cells[head[k]]) for k in ("Year", "Month", "Day"))
        rec = cells.get(head["REC"], "") or ""
        if rec[:2] == "sw" and rec[2:6] in TAGS:
            training.add(date)
        g = keep([cells.get(i) for i in range(first, width)], int(cells[head["NumClicks"]]))
        if g:
            calls.append((date, g, cells.get(head["LocName"])))
    return [(d, g) for d, g, _ in calls if d not in training]


def arrays(calls):
    date = np.array([c[0] for c in calls])
    a = np.array([[c[1][0], c[1][1], sum(c[1][2:])] for c in calls])
    return date, np.log(a[:, :2]), np.log(a[:, 0] + a[:, 1]), a[:, 2]


def crps_few(values, truth):
    """Straight from the definition, for a small set of values per call."""
    first = np.abs(values - truth[:, None]).mean(axis=1)
    second = np.abs(values[:, :, None] - values[:, None, :]).mean(axis=(1, 2))
    return first - second / 2


def crps_pool(pool, truth):
    """Whole pool as the forecast, by prefix sums over the sorted pool."""
    v = np.sort(pool)
    m = len(v)
    prefix = np.concatenate([[0.0], np.cumsum(v)])
    c = np.searchsorted(v, truth, side="right")
    first = (truth * (2 * c - m) - 2 * prefix[c] + prefix[m]) / m
    second = 2 * (np.arange(1, m + 1) * v - prefix[1:]).sum() / (m * m)
    return first - second / 2


def neighbours(q, pool, k, q_date=None, pool_date=None):
    out = np.empty((len(q), k), dtype=int)
    q, pool = np.atleast_2d(q.T).T, np.atleast_2d(pool.T).T
    for i in range(0, len(q), 400):
        d = np.zeros((len(q[i:i + 400]), len(pool)))
        for j in range(q.shape[1]):
            d += np.subtract.outer(q[i:i + 400, j], pool[:, j]) ** 2
        if q_date is not None:
            d[q_date[i:i + 400, None] == pool_date[None, :]] = np.inf
        out[i:i + 400] = np.argsort(d, axis=1, kind="stable")[:, :k]
    return out


def summary(date, a, b):
    by = defaultdict(list)
    for d, x, y in zip(date, a, b):
        by[d].append((x, y))
    means = [(np.mean([p[0] for p in v]), np.mean([p[1] for p in v])) for v in by.values() if len(v) >= 10]
    fa, fb = np.mean([m[0] for m in means]), np.mean([m[1] for m in means])
    return fa, fb, 100 * (1 - fa / fb), sum(m[0] < m[1] for m in means), len(means)


def foreign(train, target):
    _, tx, ts, tr = train
    date, x, s, r = target
    full = crps_few(tr[neighbours(x, tx, 32)], r)
    return date, full, crps_pool(tr, r), crps_few(tr[neighbours(s, ts, 32)], r)


def local(target):
    date, x, s, r = target
    full = crps_few(r[neighbours(x, x, 32, date, date)], r)
    tempo = crps_few(r[neighbours(s, s, 32, date, date)], r)
    none = np.empty(len(r))
    for d in np.unique(date):
        none[date == d] = crps_pool(r[date != d], r[date == d])
    return date, full, none, tempo


def printed(text, header, label):
    block = text.split(header, 1)[1]
    m = re.search(re.escape(label) + r"[^:\n]*: ([\d.]+) against ([\d.]+) s, gain ([+-][\d.]+)%"
                  r"[^,\n]*(?:, | \([^)]*\), )better on (\d+) of (\d+)", block)
    return float(m[1]), float(m[2]), float(m[3]), int(m[4]), int(m[5])


def compare(name, mine, theirs):
    ok = (abs(mine[0] - theirs[0]) < 1e-6 and abs(mine[1] - theirs[1]) < 1e-6
          and abs(mine[2] - theirs[2]) < 0.006 and mine[3:] == theirs[3:])
    print(f"{'agree ' if ok else 'DIFFER'} {name}: {mine[0]:.6f} against {mine[1]:.6f} s, "
          f"gain {mine[2]:+.2f}%, better on {mine[3]} of {mine[4]} dates")
    return ok


def main():
    s19a, s02, s782m, s03, s28v, results = map(Path, sys.argv[1:7])
    for path in (s19a, s02, s782m, s03, s28v):
        if hashlib.sha256(path.read_bytes()).hexdigest() not in PINNED:
            raise SystemExit(f"{path.name} is not one of the five pinned tables")
    first = (results / "score.txt").read_text()
    second = (results / "second.txt").read_text()
    train = arrays(dominica(s19a))
    tables = {"S02 Pacific": arrays(pacific(s02)), "S782M Mediterranean": arrays(mediterranean(s782m)),
              "S03 Galápagos 2023": arrays(galapagos(s03))}
    carib = arrays(caribbean(s28v))
    print("calls:", len(train[0]), {k: len(v[0]) for k, v in tables.items()}, "S28V", len(carib[0]))
    ok = True
    for name, target in tables.items():
        date, full, none, tempo = foreign(train, target)
        ok &= compare(f"first plan, {name}, no opening", summary(date, full, none),
                      printed(first, f"== {name}", "Full against no opening"))
        ok &= compare(f"first plan, {name}, tempo", summary(date, full, tempo),
                      printed(first, f"== {name}", "Full against tempo"))
    date, full, none, tempo = foreign(train, carib)
    ok &= compare("second plan A, no opening", summary(date, full, none),
                  printed(second, "== A.", "Full against no opening"))
    ok &= compare("second plan A, tempo", summary(date, full, tempo),
                  printed(second, "== A.", "Full against tempo"))
    for name, target in dict(tables, **{"S28V Caribbean": carib}).items():
        date, full, none, tempo = local(target)
        head = f"== B. Learned on other dates of the same table, {name}"
        ok &= compare(f"second plan B, {name}, local no opening", summary(date, full, none),
                      printed(second, head, "Local full against local, no opening"))
        ok &= compare(f"second plan B, {name}, local tempo", summary(date, full, tempo),
                      printed(second, head, "Local full against local tempo"))
    print("ALL AGREE" if ok else "DISAGREEMENT")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
