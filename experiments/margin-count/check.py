"""Recount all reported rows using repeated maxima, no imports from measure.py."""
import csv
import hashlib
import sys
import wave
from array import array
from decimal import Decimal
from pathlib import Path

here = Path(__file__).resolve().parent
src, cache = map(Path, sys.argv[1:])
assert hashlib.sha256(src.read_bytes()).hexdigest() == "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
with src.open(encoding="utf-8-sig") as f:
    rows = dict(enumerate(csv.DictReader(f), 2))
with (here.parent/"recipient/wham.csv").open() as f:
    index = {x["clip"]: x for x in csv.DictReader(f)}
manifest = (here.parent/"stereo-caller-label.sha256").read_text()
cases = [x.split() for x in (here/"results.txt").read_text().splitlines()[2:22]]
assert len(set(x[0] for x in cases)) == 20
spans = sorted((Decimal(index[c]["start_s"]), Decimal(index[c]["end_s"]))
               for c, *_ in cases)
assert all(a[1] <= b[0] for a, b in zip(spans, spans[1:]))
totals = [0]*4
for clip, line, n, other, *report in cases:
    assert index[clip]["timing_anchor"] == line
    r = rows[int(line)]
    assert int(n) == int(r["nClicks"])
    times = [0]
    for j in range(1, int(n)):
        times.append(times[-1]+Decimal(r[f"ICI{j}"])*120000)
    path = cache/(clip+".wav")
    assert hashlib.sha256(path.read_bytes()).hexdigest()+"  S07/"+path.name in manifest
    with wave.open(str(path)) as f:
        assert (f.getframerate(), f.getnchannels(), f.getsampwidth()) == (120000, 2, 2)
        samples = array("h", f.readframes(f.getnframes()))
    if sys.byteorder == "big":
        samples.byteswap()
    full, cut = [], []
    for ch in range(2):
        x = samples[ch::2]
        diff = [(a-b)**2 for a, b in zip(x,x[1:])]
        energy = [sum(diff[:24])]
        for j in range(24, len(diff)):
            energy.append(energy[-1]+diff[j]-diff[j-24])
        threshold = (max(energy)+99)//100
        assert threshold > 0
        hits = []
        while max(energy) >= threshold:
            j = energy.index(max(energy))
            hits.append(j+12)
            lo, hi = max(0,j-1800), min(j+1801,len(energy))
            energy[lo:hi] = [0]*(hi-lo)
        full.append(sorted(hits))
        cut.append(sorted(p for p in hits if min(p,len(x)-p) >= 59760))
    checks = []
    for pair in (full, cut):
        count = all(len(p) == len(times) for p in pair)
        checks.extend([int(count), int(count and all(abs(v-p[0]-t) <= 240
                       for p in pair for v,t in zip(p,times)))])
    assert [*map(len,full+cut), *checks] == list(map(int,report))
    totals = [a+b for a,b in zip(totals, checks)]
print("Verified 20 clips:", *totals)
