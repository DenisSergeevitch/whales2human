"""T-187. Replay fixed-window ratios from S04 first worksheets and mono FLACs."""
import argparse
from collections import Counter
from dataclasses import dataclass
from hashlib import sha256
from itertools import pairwise
from math import log10
from pathlib import Path
from statistics import median
import struct
import subprocess

import xlrd


HERE = Path(__file__).resolve().parent
# Frozen before this audit. These locators only identify the old descriptive sample.
OLD = {11: {4, 20, 21, 22, 26}, 13: {2, 4, 7, 16}, 25: {7, 74},
       27: {21, 23, 28, 30, 31, 32, 33, 35, 36, 38, 82, 83}}


def inputs(root, manifest):
    for line in (HERE / manifest).read_text().splitlines():
        digest, name = line.split()
        if not name.startswith("S04/"):
            continue
        path = root / Path(name).name
        if not path.exists():
            path = root / ("labels" if path.suffix == ".xls" else "data") / path.name
        if sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(f"Input mismatch: {path.name}")
        tag, _, number = path.stem.split("_")
        yield (tag, int(number)), path


@dataclass
class Coda:
    tag: str
    file: int
    row: int
    focal: object
    spacing: object
    times: tuple

    @property
    def key(self):
        return f"{self.tag}/{self.file}/{self.row}"

    def matches(self, other):
        return (self.tag[:5] == other.tag[:5] and len(self.times) == len(other.times)
                and all(abs((b-a) - (d-c)) < .002 for (a, b), (c, d)
                        in zip(pairwise(self.times), pairwise(other.times))))


def worksheets(root):
    rows = []
    for (tag, number), path in sorted(inputs(root, "inputs.sha256")):
        sheet = xlrd.open_workbook(str(path)).sheet_by_index(0)
        for i in range(1, sheet.nrows):
            cells = sheet.row_values(i)
            times = tuple(float(t) for t in cells[4:] if t != "")
            if len(times) != cells[0] or any(a >= b for a, b in pairwise(times)):
                raise ValueError(f"Check marks in {path.name} row {i+1}")
            rows.append(Coda(tag, number, i+1, cells[1], cells[3], times))
    return rows


def measure(pcm, coda, marks, flags):
    # Samples at 60 kHz. Windows have 120 samples, with the right edge excluded.
    spacing = 3.35 if coda.tag == "sw140b" else coda.spacing
    if not isinstance(spacing, (float, int)) or not 2 <= spacing <= 8:
        flags.add("spacing")
        return None
    centers = [180 + round(i * spacing * 60) for i in range(3)]
    values = []
    for time in coda.times:
        start = round(time * 60000) - 180
        if start < 0 or 2 * (start + 1200) > len(pcm):
            flags.add("edge")
            return None
        samples = struct.unpack_from("<1200h", pcm, 2 * start)
        if min(samples) == -32768 or max(samples) == 32767:
            flags.add("rail")
        if sum(abs(t-time) < .020 for t in marks) > 1:
            flags.add("close")
        mean = sum(samples) / len(samples)

        def power(k, radius=60):
            return sum((x-mean)**2 for x in samples[k-radius:k+radius])

        p = [power(k) for k in centers]
        if min(p) <= 0:
            flags.add("zero")
            return None
        first, second, third = (10 * log10(v) for v in p)
        metrics = [third-first, second-first, third-second]
        if len(coda.times) == 7:
            offset = max(range(-30, 31), key=lambda d: power(180+d, 15))
            if centers[-1] + offset + 60 > len(samples):
                raise ValueError(f"Aligned window out of bounds for {coda.key}")
            aligned = [power(k+offset) for k in centers]
            metrics.extend([10 * log10(aligned[2]/aligned[0]), first, third])
        values.append(metrics)
    return list(zip(*values))


def margins(x):
    # Fractional indices 3/6 and 4/6 of the way from first to last.
    positions = {(k * (len(x)-1) + 3) // 6 for k in (3, 4)}
    middle = sum(x[i] for i in positions) / len(positions)
    return x[0]-middle, x[-1]-middle


def hit(x):
    return min(margins(x)) > 0


def rotations(x):
    return sum(hit(x[i:]+x[:i]) for i in range(len(x))) / len(x)


def report(name, cases, ratio=0):
    xs = [v[ratio] for c, v in cases]
    if not xs:
        print(name, "no eligible codas")
        return
    left, right = zip(*(margins(x) for x in xs))
    hits = sum(map(hit, xs))
    reverse = (hits + sum(hit(x[::-1]) for x in xs)) / 2
    print(f"{name}: {hits}/{len(xs)}, shift {sum(map(rotations, xs)):.2f}, "
          f"reversal {reverse:.1f}, >0.5 dB {sum(min(margins(x)) > .5 for x in xs)}, "
          f"median margins {median(left):+.3f}, {median(right):+.3f} dB")


def replay(root):
    rows = worksheets(root)
    paths = dict(inputs(root, "third-pulse-audio.sha256"))
    for tag, n in [("sw140b", 7), ("sw140a", 7), ("sw143a", 7),
                   ("sw140b", 4), ("sw140b", 5), ("sw140b", 6)]:
        candidates = [c for c in rows if c.tag == tag and c.focal == 1 and len(c.times) == n]
        print(f"\n{tag} length {n}: {len(candidates)} candidates")
        print("tag/file/row status first-minus-middle/last-minus-middle (dB) for",
              "3/1 2/1 3/2", "aligned-3/1 first third" if n == 7 else "")
        old, raw, clean = [], [], []
        current = None
        for j, c in enumerate(candidates):
            flags = set()
            if current != c.file:
                current = c.file
                marks = [t for r in rows if (r.tag, r.file) == (tag, current) for t in r.times]
                pcm = subprocess.check_output(["ffmpeg", "-nostdin", "-v", "error", "-xerror",
                                               "-i", str(paths[tag, current]), "-f", "s16le", "-"])
            for r in rows:
                if r.tag != tag and c.matches(r):
                    print(c.key, "alternate", r.key, "Focal", repr(r.focal))
                    if r.focal == 1:
                        flags.add("conflict")
            if any(c.matches(other) for other in candidates[:j]):
                flags.add("repeat")
            values = measure(pcm, c, marks, flags)
            if values:
                raw.append((c, values))
                if tag == "sw140b" and n == 7 and c.row in OLD.get(c.file, set()):
                    old.append((c, values))
                if not flags:
                    clean.append((c, values))
            status = ",".join(sorted(flags)) or "keep"
            detail = " ".join(f"{a:+.3f}/{b:+.3f}" for a, b in map(margins, values or []))
            print(c.key, status, detail)
        if tag == "sw140b" and n == 7:
            if len(old) != 23:
                raise ValueError("Could not reconstruct all 23 old locators")
            report("old", old)
        report("unfiltered", raw)
        report("3/1", clean)
        report("2/1", clean, 1)
        report("3/2", clean, 2)
        if n == 7 and clean:
            levels = [v[0] for c, v in clean]
            print("Median 3/1 relative to click one (dB):",
                  *(f"{median(x[i]-x[0] for x in levels):+.2f}" for i in range(n)))
            report("aligned 3/1", clean, 3)
            report("first alone", clean, 4)
            report("third alone", clean, 5)
        for file, count in Counter(c.file for c, v in clean).most_common():
            report(f"omit {file} ({count})", [(c, v) for c, v in clean if c.file != file])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("s04", type=Path)
    replay(parser.parse_args().s04)
