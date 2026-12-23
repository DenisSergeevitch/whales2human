"""Run offline unless --fetch is explicitly supplied. No external dependencies."""
import csv
import hashlib
import sys
import urllib.request
import wave
from pathlib import Path
from struct import iter_unpack

root = Path(__file__).resolve().parents[1]
data = Path(sys.argv[1])
cache = Path(sys.argv[2])
revision = "a2e5d6dd02fc60343e1288c33314e14e8b7aa5be"


def verify(path, digest):
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f"wrong release: {path.name}")


index = root/"recipient/wham.csv"
manifest = root/"stereo-caller-label.sha256"
verify(data, "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2")
verify(index, "174da5e37dd2e53d43c804602d2522ee46a1c7b1fb1aa88a8c4013bc96cdf3a0")
verify(manifest, "1511145cda657fe198c5b96239d6ff5cba6b3770441ed182686dc362dab8f383")
hashes = {Path(p).name: h for h, p in (line.split() for line in manifest.read_text().splitlines())}
with data.open(encoding="utf-8-sig") as f:
    rows = dict(enumerate(csv.DictReader(f), 2))
with index.open() as f:
    clips = sorted(csv.DictReader(f), key=lambda r: (float(r["start_s"]), int(r["clip"])))
pilot, = [r for r in clips if r["clip"] == "1258"]


def overlap(a, b):
    return float(a["start_s"]) < float(b["end_s"]) and float(b["start_s"]) < float(a["end_s"])


pool = []
for r in clips:
    if r["group"] == pilot["group"] or overlap(r, pilot) or not r["timing_anchor"].isdigit():
        continue
    a = rows[int(r["timing_anchor"])]
    if not a["REC"].startswith("sw061b") or int(a["nClicks"]) < 5:
        continue
    if abs(float(a["TsTo"])-float(r["start_s"])-0.5) > 0.002:
        continue
    if not any(r["group"] == b["group"] or overlap(r, b) for b in pool):
        pool.append(r)
m = len(pool)
used = {1260,1263,1266,1269,1272,1339,1342,1414,1398,1418}
selected = [r for r in pool if int(r["clip"]) not in used]
k = len(selected)
print("index pool chosen", len(clips), m, k, [r["clip"] for r in selected], flush=True)
if "--select" in sys.argv:
    sys.exit()

patterns = {}
for i, row in rows.items():
    times = [0]
    for j in range(1, int(row["nClicks"])):
        times.append(times[-1]+round(float(row[f"ICI{j}"])*1e9))
    patterns[i] = times


def load(r):
    name = r["file"]
    assert name == str(int(r["clip"]))+".wav" and name in hashes
    path = cache/name
    if "--fetch" in sys.argv and not path.exists():
        url = f"https://huggingface.co/datasets/orrp/DSWP/resolve/{revision}/{name}"
        with urllib.request.urlopen(url, timeout=12) as response:
            raw = response.read(1800001)
        if len(raw) > 1800000 or hashlib.sha256(raw).hexdigest() != hashes[name]:
            raise ValueError(name)
        with path.open("xb") as f:
            f.write(raw)
    verify(path, hashes[name])
    with wave.open(str(path)) as f:
        assert (f.getnchannels(), f.getframerate(), f.getsampwidth()) == (2, 120000, 2)
        return tuple(zip(*iter_unpack("<hh", f.readframes(f.getnframes()))))


def ranked(x):
    sums = [0]
    for a, b in zip(x, x[1:]):
        sums.append(sums[-1]+(b-a)**2)
    e = [sums[i+12]-sums[i-12] for i in range(12, len(x)-12)]
    top = max(e)
    assert top > 0
    chosen = []
    for pos in sorted(range(len(e)), key=e.__getitem__, reverse=True):
        if all(abs(t-pos) > 1800 for t in chosen):
            chosen.append(pos)
            yield pos+12, e[pos]*100 >= top


def evaluate(pair, target):
    count = all(len(p) == len(target) for p in pair)
    aligned = count and all(abs((v-p[0])*25000-3*t) <= 6000000
                            for p in pair for v, t in zip(p, target))
    return int(count), int(aligned)


def detect(x):
    peaks = []
    for pos, above in ranked(x):
        if not above:
            break
        peaks.append(pos)
    return sorted(peaks)


print("clip line target other H_L H_R F_L F_R H_count H_time F_count F_time")
scores = []
for r in selected:
    line = int(r["timing_anchor"])
    target = patterns[line]
    channels = load(r)
    h = [detect(x) for x in channels]
    edge = 59760  # 498 ms at 120 kHz
    trimmed = [[v for v in p if edge <= v <= len(x)-edge] for p, x in zip(h, channels)]
    other = sum(i != line and row["REC"].startswith("sw061b") and
                float(r["start_s"]) <= float(row["TsTo"]) < float(r["end_s"])
                for i, row in rows.items())
    score = evaluate(h, target)+evaluate(trimmed, target)
    scores.append(score)
    print(r["clip"], line, len(target), other, *map(len, h+trimmed), *score, flush=True)

if len(scores) >= 15:
    a, b, c, d = map(sum, zip(*scores))
    print("counts and aligned, full then trimmed", a, b, c, d)
    print("wins losses", sum(i < j for i, _, j, _ in scores),
          sum(i > j for i, _, j, _ in scores))
    print("pass" if c-a >= 2 and d >= b else "fail")
else:
    print("inconclusive")
