"""Check the replay's 111 pairs against raw annotations with integer timing and SQL."""

import argparse
import csv
import hashlib
import json
import sqlite3
from collections import Counter
from pathlib import Path
from statistics import median
from xml.etree import ElementTree as ET
from zipfile import ZipFile

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("s19a", type=Path)
parser.add_argument("s82r", type=Path)
parser.add_argument("log", type=Path, help="Output of two_listeners.py --cases")
parser.add_argument("--context", type=Path, help="Optional data directory for S01, S06 and S07")
args = parser.parse_args()
if not __debug__:
    raise SystemExit("Run without -O so the checks are enabled.")


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


pins = {
    name: h
    for h, name in (
        line.split()
        for line in Path(__file__).with_name("inputs.sha256").read_text().splitlines()
        if line.strip() and not line.startswith("#")
    )
}
assert digest(args.s19a) == pins["retagged/dswp-2014-2016-retagged-maor-2025.csv"]
assert digest(args.s82r) == "eafc86ec9aa42ecdfee20407cf0fd3b76e8719639d92e3a7e447365044d7bd29"
cases = [
    json.loads(line[5:]) for line in args.log.read_text().splitlines() if line.startswith("case ")
]
assert len(cases) == 222 and cases[:111] == cases[111:]
cases = cases[:111]
with args.s19a.open(newline="") as src:
    rows = dict(enumerate(csv.DictReader(src), 2))


def ns(v):
    return round(float(v) * 1_000_000_000)


def gaps(row):
    return [ns(row[f"ICI{k}"]) for k in range(1, min(41, int(row["nClicks"])))]


t = {i: ns(m["TsTo"]) for i, m in rows.items()}
g = {i: gaps(m) for i, m in rows.items()}
end = {i: t[i] + sum(g[i]) for i in rows}
rec = {i: m["REC"] for i, m in rows.items()}


def same(i, j):
    return len(g[i]) == len(g[j]) and max(abs(a - b) for a, b in zip(g[i], g[j])) <= 2_000_000


# Independently inspect the actual worksheet cells for the keys used by the audit.
sheets = {k: rows[v]["codaNUM2018"] for c in cases for k, v in zip(c["sheets"], c["rows"])}
assert len(sheets) == 222 and None not in sheets
with ZipFile(args.s82r) as z:
    for _, row in ET.iterparse(z.open("xl/worksheets/sheet1.xml")):
        if not row.tag.endswith("}row"):
            continue
        n = int(row.get("r"))
        if n in sheets:
            assert row.findtext(f"{{*}}c[@r='A{n}']/{{*}}v") == sheets.pop(n)
            assert row.find(f"{{*}}c[@r='BF{n}']") is None
        row.clear()
assert not sheets

db = sqlite3.connect(":memory:")
db.execute("create table marks(id integer, rec text, t integer, e integer, wearer integer)")
db.executemany(
    "insert into marks values(?,?,?,?,?)",
    [
        (k, rec[k], t[k], end[k], int(x["Whale"] == "1" and x["Focal"] == "1.0"))
        for k, x in rows.items()
    ],
)
db.execute("create table pairs(i integer, j integer)")
db.executemany("insert into pairs values(?,?)", [c["rows"] for c in cases])


def wearers(k, condition, *values):
    return [
        a
        for (a,) in db.execute(
            "select id from marks where rec=? and wearer=1 and " + condition, (rec[k], *values)
        )
    ]


counts = Counter()
for c in cases:
    i, j = c["rows"]
    assert same(i, j)
    prev = db.execute(
        """select a.t-b.t from pairs p
      join marks a on p.i=a.id join marks b on p.j=b.id
      where a.rec=? and b.rec=? and a.e<? and b.e<? and a.t>=? and b.t>=?""",
        (rec[i], rec[j], t[i], t[j], t[i] - 120_000_000_000, t[j] - 120_000_000_000),
    ).fetchall()
    aligned = bool(prev) and abs(t[i] - t[j] - median(a for (a,) in prev)) <= 100_000_000
    assert aligned == c["aligned"]
    if not aligned:
        continue
    counts["aligned"] += 1
    early = [a for k in (i, j) for a in wearers(k, "t<? and e>=?", end[k] + 300_000_000, t[k])]
    assert sorted(early) == sorted(c["early"])
    if early:
        continue
    counts["clear"] += 1
    starts = [
        wearers(k, "t between ? and ?", end[k] + 300_000_000, end[k] + 3_000_000_000)
        for k in (i, j)
    ]
    assert starts == [list(map(int, s)) for s in c["starts"]]
    if not any(starts):
        continue
    counts["marked"] += 1
    # Compare every possible later match and check uniqueness on both sides.
    edges = db.execute(
        """select a.id,b.id from marks a cross join marks b
        where a.rec=? and b.rec=? and abs((a.t-b.t)-?)<=100000000""",
        (rec[i], rec[j], t[i] - t[j]),
    ).fetchall()
    links = [(a, b) for a, b in edges if len(g[a]) >= 3 and same(a, b)]
    degree = Counter(q for p in links for q in p)
    for a, b in links:
        if degree[a] == degree[b] == 1 and (
            (a in starts[0] and rows[b]["Focal"] == "0.0")
            or (b in starts[1] and rows[a]["Focal"] == "0.0")
        ):
            counts["supported"] += 1
            assert (i, j, a, b) == (2218, 2505, 2219, 2506)
            print("Local gaps in seconds", (t[a] - end[i]) / 1e9, (t[b] - end[j]) / 1e9)
assert counts == dict(aligned=92, clear=73, marked=3, supported=1)
print("222 absent URN cells, SQL check", dict(counts))
for group in [cases, [c for c in cases if c["aligned"] and not c["early"]]]:
    pairs = [c["rows"] for c in group]
    print(
        "Windows, REC pairs, tags, dates, five-click pairs",
        len(group),
        len({(rec[i], rec[j]) for i, j in pairs}),
        len({rows[k]["Tag"] for pair in pairs for k in pair}),
        len({c["date"] for c in group}),
        sum(len(g[i]) == 4 for i, _ in pairs),
    )

# Relax the excerpt and timing limits for the two series in the surviving example.
for a, b in [(2218, 2505), (2219, 2506)]:
    for u, v in [(a, b), (b, a)]:
        assert [k for k, m in rows.items() if m["Tag"] == rows[v]["Tag"] and same(k, u)] == [v]
    print(
        "Unique across deployments",
        a,
        b,
        "max gap error in ms",
        max(abs(lft - rgt) for lft, rgt in zip(g[a], g[b])) / 1e6,
    )
print("Onset differences in seconds", (t[2219] - t[2218]) / 1e9, (t[2506] - t[2505]) / 1e9)
assert same(2059, 2344)
print(
    "Double credit max gap error in ms",
    max(abs(lft - rgt) for lft, rgt in zip(g[2059], g[2344])) / 1e6,
)

x, y = g[2126], g[2411]
# A missing interior click combines its two adjacent intervals.
variants = [[x[0] + x[1], x[2], x[3]], [x[0], x[1] + x[2], x[3]], [x[0], x[1], x[2] + x[3]], x[:3]]
errors = [max(abs(a - b) for a, b in zip(v, y)) for v in variants]
assert errors == [446881500, 211935500, 326300, 211742700]
fourth = t[2126] + sum(x[:3])
print("Omit clicks 2 through 5, max errors in ms", [e / 1e6 for e in errors])
print(
    "Earlier start in ms",
    (fourth - t[2127]) / 1e6,
    "mark separation in us",
    (t[2127] + g[2127][0] - fourth) / 1e3,
)
assert rows[2126]["IPI4"] == rows[2127]["IPI2"] == "3.45"

if args.context:
    import numpy as np
    from scipy.io import loadmat, wavfile

    path = args.context / "S01/sperm-whale-dialogues.csv"
    assert digest(path) == pins["S01/sperm-whale-dialogues.csv"]
    with path.open(newline="") as f:
        other = dict(enumerate(csv.DictReader(f), 2))
    for k in (2218, 2219, 2505, 2506, 2126, 2127, 2411, 2412):
        matches = [
            i
            for i, m in other.items()
            if m["REC"] == rec[k] and ns(m["TsTo"]) == t[k] and gaps(m) == g[k]
        ]
        assert len(matches) == 1
        print("S19A / S01", k, matches[0])
    for k in (2218, 2505):
        name = f"S06/sw15_{rows[k]['Tag'][2:]}prh10.mat"
        assert digest(args.context / name) == pins[name]
        obj = loadmat(args.context / name, variable_names=["p", "pitch", "fs"], squeeze_me=True)
        a, b = t[k] // 100_000_000, (end[k] + 3_000_000_000 + 99_999_999) // 100_000_000
        assert obj["fs"] == 10 and b < len(obj["p"]) and a >= 50
        assert all(np.isfinite(obj[f][a - 50 : b + 1]).all() for f in ("p", "pitch"))
        p = obj["p"]
        print("S19A row, depth m, prior m/s", k, round(p[a], 3), round((p[a] - p[a - 50]) / 5, 3))
    manifest = hashlib.sha256()
    wanted = [
        sum(g[k]) + 1_000_000_000
        for k in (2217, 2218, 2219, 2220, 2504, 2505, 2506, 2507, 2126, 2127, 2411, 2412)
    ]
    stereo = 0
    for i in range(1, 1502):
        f = args.context / "S07" / f"{i}.wav"
        manifest.update(f"{digest(f)}  {i}.wav\n".encode())
        fs, x = wavfile.read(f, mmap=True)
        if fs == 120000 and x.ndim == 2 and x.shape[1] == 2:
            stereo += 1
            assert all(abs(n * fs - len(x) * 1_000_000_000) > 1_000_000_000 for n in wanted)
    assert (
        manifest.hexdigest() == "de394d8e50f0e8d006387ed01a199932bff9f4c4e6337b57e891d2c211eac71d"
    )
    print("S07 stereo clips at 120 kHz", stereo, "length matches 0")
