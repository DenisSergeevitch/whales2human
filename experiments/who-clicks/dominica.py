"""dominica.py S19A.csv: is a coda nearer in spacing to the last one of its own label or of the other? A rule of @storozhukkk, counted again from their words after the score. No vote"""
import csv
import hashlib
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

raw = Path(sys.argv[1]).read_bytes()
assert hashlib.sha256(raw).hexdigest() == "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856", "not the version in SOURCES.md"
MONTH = {"מרץ": "03", "מאי": "05"}


def day(r):
    d, m, y = r["Date"].split("-")
    return f"{y}-{MONTH.get(m, m)}-{d}"


def spacing(r):
    """The middle of the published spacings, None if the coda has fewer than four clicks or three spacings of 2 to 6.5 ms"""
    x = [y for k in range(1, 41) if 2 <= (y := float(r[f"IPI{k}"] or 0)) <= 6.5]
    return np.median(x) if len(x) >= 3 and float(r["nClicks"]) >= 4 else None


rows = [r for r in csv.DictReader(raw.decode("utf-8-sig").splitlines()) if r["Tag"] != "sw133b"]
tag, records = {}, defaultdict(list)
for r in rows:
    tag[day(r)] = min(tag.get(day(r), r["Tag"]), r["Tag"])
for r in rows:
    if r["Focal"] and r["Tag"] == tag[day(r)]:
        records[r["Tag"], r["REC"]].append(r)
records = {k: x for k, x in records.items() if {r["Whale"] for r in x} == {"1", "2"}}
print(f"{len(records)} recordings with the labels 1 (the wearer) and 2, {sum(map(len, records.values()))} codas")

cases, together, equal = [], 0, 0
for k, x in records.items():
    codas = sorted(((float(r["TsTo"]), float(r["TsTo"]) + float(r["Duration"]), r["Whale"], spacing(r)) for r in x), key=lambda c: c[:3])
    for t, _, who, y in codas:
        past = [c for c in codas if c[1] < t]
        own, other = ([c for c in past if c[3] and c[0] >= t - 60 and (c[2] == who) == same] for same in (True, False))
        if not y or not own or not other or round(abs(own[-1][3] - other[-1][3]), 3) < .1:
            continue
        near = abs(y - other[-1][3]) - abs(y - own[-1][3])
        together += own[-1][0] == other[-1][0]
        equal += near == 0
        if near and own[-1][0] != other[-1][0]:
            cases.append((day(x[0]), k, who, near > 0, own[-1][0] > other[-1][0], past[-1][2] == who))
date, record, who, voice, last, every = (np.array(c) if n != 1 else c for n, c in enumerate(zip(*cases)))
dates = sorted(set(date))
print(f"spacing right in {voice.sum()} of {len(cases)} ({voice.mean():.1%}), the last readable caller in {last.sum()} ({last.mean():.1%}), the last caller with every coda in {every.sum()} ({every.mean():.1%}); "
      f"left out {together} where both earlier codas begin together, {equal} equally near to both")
print(f"each of {len(dates)} dates once: spacing {np.mean([voice[date == d].mean() for d in dates]):.1%}, the last readable caller {np.mean([last[date == d].mean() for d in dates]):.1%}")
print("by date, spacing and the last readable caller:", ", ".join(f"{d} {voice[date == d].sum()} and {last[date == d].sum()} of {np.sum(date == d)}" for d in dates))
print(f"where the last readable caller is wrong, the spacing is right in {voice[~last].sum()} of {np.sum(~last)}; where the last caller with every coda is wrong, in {voice[~every].sum()} of {np.sum(~every)}")
print(f"codas of the wearer {voice[who == '1'].sum()} of {np.sum(who == '1')}, of the other whale {voice[who == '2'].sum()} of {np.sum(who == '2')}")
first = [record.index(k) for k in dict.fromkeys(record)]
print(f"only the first case of each recording: spacing {voice[first].sum()} of {len(first)}, the last readable caller {last[first].sum()}")
