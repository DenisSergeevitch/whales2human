"""Independent reconstruction of the comparison in 8bb2a80a1. Python 3.11+, xlrd 2.0.2."""
import csv
import sys
from collections import Counter, defaultdict
from decimal import Decimal as D
from fractions import Fraction as F
from hashlib import sha256
from itertools import accumulate, pairwise, product
from pathlib import Path
from statistics import mean
from typing import NamedTuple

import xlrd

fit = "106a 114b 119b 061b 078a 085a 090b".split()
test = "091b 097a 100b 115b 133a 134a 140b 143a".split()
split = {"sw061b002", "sw061b003", "sw061b004", "sw100b003"}
tolerance = D(".002")


class Call(NamedTuple):
    time: D
    line: int
    focal: bool
    clicks: tuple
    disputed: bool = False


def read(root, manifest):
    paths = defaultdict(list)
    for line in manifest.read_text().splitlines():
        archive, digest, relative, _ = line.split("\t")
        path = root / relative
        if path.name.startswith("sw140a_"):
            continue
        if sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(relative)
        paths[archive].append(path)

    marks = defaultdict(list)
    with paths["S19A"][0].open() as handle:
        for row in csv.DictReader(handle):
            if row["Tag"] in ("sw061b", "sw100b"):
                marks[row["Tag"]].append((D(row["TsTo"]), int(row["Bout"])))

    groups = defaultdict(list)
    other = defaultdict(list)
    with paths["S01"][0].open() as handle:
        for line, row in enumerate(csv.DictReader(handle), 2):
            rec = row["REC"]
            tag = rec[2:6]
            gaps = tuple(D(row[f"ICI{k}"]) for k in range(1, int(row["nClicks"])))
            if tag in fit + test:
                clicks = tuple(accumulate(gaps, initial=D(row["TsTo"])))
                groups[rec].append(Call(clicks[0], line, row["Whale"] == "1", clicks))
            elif row["Whale"] == "1" and gaps:
                other[tag[:3], len(gaps)].append(gaps)
    for rec, stream in groups.items():
        for j, call in enumerate(stream):
            if call.focal:
                gaps = [b-a for a, b in pairwise(call.clicks)]
                if any(all(abs(x-y) <= tolerance for x, y in zip(gaps, candidate))
                       for candidate in other[rec[2:5], len(gaps)]):
                    stream[j] = call._replace(disputed=True)

    for path in paths["S04"]:
        if path.stem in ("sw140b_Coda_27", "sw143a_Coda_8"):
            continue
        sheet = xlrd.open_workbook(path).sheet_by_index(0)
        if set(sheet.col_values(1, 1)) - {0, 1}:
            continue
        for j in range(1, sheet.nrows):
            row = sheet.row_values(j)
            clicks = tuple(D(str(v)) for v in row[4:] if v != "")
            if not clicks or "" in row[4:4+len(clicks)] or any(a >= b for a,b in pairwise(clicks)):
                raise ValueError((path.name, j+1))
            groups[path.stem].append(Call(clicks[0], j+1, row[1] == 1, clicks))
    return groups, marks


class Trial(NamedTuple):
    tag: str
    group: tuple
    cell: tuple
    tempo: bool
    progress: bool
    early: bool
    near: bool
    uncertain: bool


def build(groups, marks, unsplit=False):
    streams = defaultdict(list)
    distant = Counter()
    for rec, calls in groups.items():
        for call in calls:
            label = 0
            if rec in split and not (unsplit and rec[2:6] in test):
                distance, label = min((abs(call.time-s), b) for s,b in marks[rec[:6]])
                distant[rec] += distance > tolerance
            streams[rec, label].append(call)
    print("Distant by REC", dict(distant))
    for group, calls in sorted(streams.items()):
        calls.sort()
        tag = group[0][2:6]
        count = Counter(c.time for c in calls)
        anchors = [j for j, c in enumerate(calls) if c.focal]
        for left, right in pairwise(anchors):
            if left+1 == right:
                continue
            b, a, ret = calls[left], calls[left+1], calls[right]
            age = a.time-b.time
            lag = ret.time-a.time
            if not (0 < age <= 8 and 1 < lag <= 8):
                continue
            if len(a.clicks) < 5 or a.clicks[4]-a.time > 1:
                continue
            if b.disputed or ret.disputed or any(count[c.time] > 1 for c in (b,a,ret)):
                continue
            cell = (age < 2, sum(a.time-8 <= c.time < a.time for c in calls) < 3)
            lead = a.time-b.clicks[4] if len(b.clicks) >= 5 else None
            near = any(abs(x-y) <= tolerance for c in (b,a,ret) for d in calls
                       if d != c for x in c.clicks for y in d.clicks)
            yield Trial(tag, group, cell, a.clicks[4]-a.time < D(".5"),
                        lead is not None and lead > 0, lag <= 3, near,
                        lead is None or abs(lead) <= D(".004"))


def losses(r):
    p = history[r.cell]
    def update(flag):
        return min(1, max(0, p + F(1 if flag else -1, 10)))
    return [(v-r.early)**2 for v in (p, update(r.tempo), update(r.progress))]


def report(label, rows, disagreements=True):
    dates = {}
    for tag in test:
        sample = [r for r in rows if r.tag == tag and (not disagreements or r.tempo != r.progress)]
        if sample:
            dates[tag] = [mean(col) for col in zip(*map(losses, sample))]
            if label == "primary":
                print(tag, len(sample), sum(r.tempo == r.early for r in sample), *dates[tag])
    gains = {tag: b-a for tag, (_,a,b) in dates.items()}
    observed = sum(gains.values())
    signs = list(product((-1,1), repeat=len(gains)))
    tail = F(sum(sum(x*s for x,s in zip(gains.values(), sign)) >= observed
                 for sign in signs), len(signs))
    print(label, len(dates), *map(mean, zip(*dates.values())), "gain", mean(gains.values()),
          "upper", tail, "floor", F(1, 2**sum(bool(v) for v in gains.values())))
    trials = [r for r in rows if not disagreements or r.tempo != r.progress]
    print("cases", len(trials), "pooled", *map(mean, zip(*map(losses, trials))))
    if label == "primary":
        print("Archive gains", *(mean(gains[tag] for tag in tags if tag in gains)
                                 for tags in (test[:6], test[6:])))
        for tag, delta in gains.items():
            print("omit", tag, (observed-delta)/(len(gains)-1))


def rotations(rows):
    strata = defaultdict(list)
    for r in rows:
        strata[r.group, r.cell].append(r)
    law = Counter({F(0): 1})
    variable = 0
    for group in strata.values():
        flags = [r.tempo for r in group]
        local = Counter()
        for k in range(len(flags)):
            change = F(0)
            for r, f in zip(group, flags[k:]+flags[:k]):
                change += losses(r)[1]-losses(r._replace(tempo=f))[1]
            local[change/counts[group[0].tag]] += 1
        variable += len(group) if len(local) > 1 else 0
        if len(local) > 1:
            updated = Counter()
            for a,n in local.items():
                for b,m in law.items():
                    updated[a+b] += n*m
            law = updated
    print("Rotation", variable, F(sum(n for x,n in law.items() if x >= 0), law.total()))


manifest = Path(__file__).resolve().parents[1] / "lead-runs/inputs.tsv"
if sha256(manifest.read_bytes()).hexdigest() != "3d992d1c477052c1b1548223c45b76db4cfd07b827480d3f69cd32fdf466183a":
    raise ValueError("Unexpected input manifest")
groups, marks = read(Path(sys.argv[1]), manifest)
cases = list(build(groups, marks))
train = [r for r in cases if r.tag in fit]
score = [r for r in cases if r.tag in test]
counts = Counter(r.tag for r in score)
if len(train) != 103 or (counts["140b"], counts["143a"]) != (23,7):
    raise ValueError((len(train), counts))
history = {}
for cell in product((False, True), repeat=2):
    outcomes = [r.early for r in train if r.cell == cell]
    history[cell] = F(1+sum(outcomes), 2+len(outcomes))
    print(cell, len(outcomes), sum(outcomes), history[cell])
print("Scored", counts)
report("primary", score)
report("all", score, False)
report("no near", [r for r in score if not r.near])
report("secure B", [r for r in score if not r.uncertain])
report("unsplit", [r for r in build(groups, marks, True) if r.tag in test])
rotations(score)
