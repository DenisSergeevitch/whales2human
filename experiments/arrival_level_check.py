"""Independent row replay and post-score checks for #530."""
import hashlib
from itertools import product
from math import dist, log10
from pathlib import Path
from statistics import mean, median
import sys

import soundfile as sf
import xlrd


def read(name):
    sheet = xlrd.open_workbook(str(root / (name+".xls"))).sheet_by_index(0)
    for i in range(1, sheet.nrows):
        r = sheet.row_values(i)
        calls[name, i+1] = (r[1], [round(v*60000) for v in r[4:] if v != ""])
    audio[name], rate = sf.read(root / (name+".flac"))
    assert rate == 60000


def contrast(name, row):
    def db(t):
        values = audio[name]
        # L2 norms have the same ratio as RMS for equal lengths.
        blocks = [dist(values[t-60-j:t+60-j], [0]*120) for j in range(0, 1320, 120)]
        return 20*log10(blocks[0]/median(blocks[1:]))
    return min(map(db, calls[name, row][1][:2]))


def links():
    candidates = []
    for left, right in product(calls, repeat=2):
        if not left[0].startswith("sw140a") or right[0] not in extra:
            continue
        x, y = calls[left][1], calls[right][1]
        if len(x) == len(y) >= 4:
            offsets = [b-a for a, b in zip(x, y)]
            if all(abs(u-v) <= 120 for u, v in zip(offsets, offsets[1:])):
                candidates.append((left, right, offsets[0]))
    unique = [(a, b, t) for a, b, t in candidates
              if sum(i == a or j == b for i, j, _ in candidates) == 1]
    for a, b, t in unique:
        others = [s for i, j, s in unique if i != a and i[0] == a[0] and j[0] == b[0]]
        if len(others) >= 3 and abs(t-median(others)) <= 900:
            yield a, b


def replay(lines):
    pairs = dict(links())
    print("cross-tag links", len(pairs))
    data = []
    linked = 0
    for line in lines:
        name, old, cue, new, *rest = line.split()
        rows = list(map(int, (old, cue, new)))
        (b, x), (a, y), (c, z) = [calls[name, i] for i in rows]
        assert (b, a, c) == (1, 0, 1) and x[1] < y[0] and 0 < z[0]-y[1]-60 <= 300000
        assert min(contrast(name, i) for i in rows) >= 6
        if name.startswith("sw140a"):
            for i in rows:
                other = pairs.get((name, i))
                if other:
                    linked += 1
                    print(name, i, other, "roles", calls[name, i][0], calls[other][0],
                          "other dB", contrast(*other))
        db = contrast(name, rows[1])
        assert abs(db-float(rest[3])) < 1e-7
        clipped = any(abs(v) >= .999 for t in y[:2] for v in audio[name][t-60:t+60])
        u, v, w = [t[1]-t[0] for t in (x, y, z)]

        def saving(percent):
            return (100*abs(w-u) - abs(100*w - (100-percent)*u - percent*v))/6000

        assert abs(saving(10 if db >= 15 else 2) - float(rest[-1])) < 1e-7
        data.append((name, db >= 15, saving(2), saving(10), clipped, saving(6),
                     x[-1] < y[0], (name, rows[1]) != ("sw143a_Coda_4", 5)))
    print("linked positions in scored triples", linked)
    return data


def audit(data):
    for tag in ("sw140", "sw143"):
        sample = [r for r in data if r[0].startswith(tag)]
        for label, subset in [
            ("all", sample), ("unclipped", [r for r in sample if not r[4]]),
            ("omit 143a/8", [r for r in sample if r[0] != "sw143a_Coda_8"]),
            ("old B ended", [r for r in sample if r[6]]),
            ("omit largest", [r for r in sample if r[7]])
        ]:
            print(tag, label, len(subset), mean(r[2+r[1]] for r in subset),
                  "constant", mean(r[5] for r in subset))
    choices = []
    for name in sorted({r[0] for r in data}):
        group = [r for r in data if r[0] == name]
        count = sum(r[0][:5] == name[:5] for r in data)
        offsets = range(len(group)) if len({r[1] for r in group}) > 1 else [0]
        choices.append([sum(r[2+group[i-k][1]] for i, r in enumerate(group))/(2*count)
                        for k in offsets])
    scores = [sum(v) for v in product(*choices)]
    print("exact rotations at least as good", sum(s >= scores[0]-1e-10 for s in scores),
          "of", len(scores))


if __name__ == "__main__":
    root = Path(sys.argv[1])
    lines = Path(sys.argv[2]).read_text().split("guard gain_ms\n")[1].splitlines()
    calls, audio, extra = {}, {}, set()
    # The main replay has checked the 27 launch pairs. Check companion views here.
    for line in Path(__file__).with_name("sensor-shape.sha256").read_text().splitlines():
        digest, file = line.split()
        assert hashlib.sha256((root/file).read_bytes()).hexdigest() == digest
        if file.startswith("sw140b"):
            extra.add(Path(file).stem)
        if file.endswith(".xls"):
            read(Path(file).stem)
    for name in {line.split()[0] for line in lines} - set(audio):
        read(name)
    audit(replay(lines))
