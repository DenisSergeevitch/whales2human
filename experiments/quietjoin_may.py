"""T-789. S04, two dates. Times are integer samples on the receiver clock."""
import argparse
import csv
from collections import Counter, defaultdict
from dataclasses import dataclass
from hashlib import sha256
from itertools import accumulate, combinations, pairwise, product
from math import lcm
from pathlib import Path

import numpy as np
import soundfile as sf
import xlrd

MS = 60
BIN = 2000 * MS
DISPUTED = {"sw140b_Coda_27", "sw143a_Coda_8"}


@dataclass(frozen=True)
class Coda:
    clip: str
    row: int
    role: object
    ipi: int  # millionths of a millisecond
    t: tuple


def load(root):
    files = {}
    for manifest in ("inputs.sha256", "may-audio.sha256"):
        for line in Path(__file__).with_name(manifest).read_text().splitlines():
            h, name = line.split()
            if name.startswith("S04/"):
                p = root/name
                if sha256(p.read_bytes()).hexdigest() != h:
                    raise ValueError(name)
                files[p.stem, p.suffix] = p
    clips = {}
    for name, ext in sorted(files):
        if ext != ".xls":
            continue
        sheet = xlrd.open_workbook(str(files[name, ext])).sheet_by_index(0)
        rows = []
        for i in range(1, sheet.nrows):
            r = sheet.row_values(i)
            times = tuple(round(t*60000) for t in r[4:] if t != "")
            if len(times) != r[0] or sorted(set(times)) != list(times):
                raise ValueError((name, i+1))
            rows.append(Coda(name, i+1, r[1], round(r[3]*1e6), times))
        clips[name] = rows, files[name, ".flac"]
    if len(files) != 54 or len(clips) != 27:
        raise ValueError("Expected 27 pairs of May files")
    return clips


def duplicates(rows):
    bad = set()
    for a, b in combinations(rows, 2):
        if a.clip[:5] != b.clip[:5] or a.clip[5] == b.clip[5] or len(a.t) != len(b.t):
            continue
        if all(abs((j-i)-(l-k)) < 2*MS for (i, j), (k, l) in zip(pairwise(a.t), pairwise(b.t))):
            bad.update((a, b))
    return bad


def peak(x, t):
    if t < 20*MS or t+2*MS >= len(x):
        return None
    background = x[t-20*MS:t-5*MS]
    noise = background.std()
    start = t-2*MS
    signal = np.abs(x[start:t+2*MS+1] - background.mean())
    pos = int(signal.argmax())
    return start+pos if noise > 0 and signal[pos] >= 3*noise else None


def rotations(t):
    g = [b-a for a, b in pairwise(t)]
    return [list(accumulate(g[k:]+g[:k], initial=t[0])) for k in range(len(g))]


def scores(a, b):
    return [max(j-i for i, j in pairwise(sorted(x+y)))
            for x, y in product(rotations(a), rotations(b))]


def windows(clips, bad, offset):
    count = Counter()
    results = defaultdict(dict)
    for name, (rows, wav) in clips.items():
        x, rate = sf.read(wav)
        if rate != 60000 or x.ndim != 1 or any(r.t[-1] >= len(x) or r.t[0] < 0 for r in rows):
            raise ValueError(wav.name)
        for left in range(offset, len(x)-BIN+1, BIN):
            count["complete"] += 1
            parts = {r: [t for t in r.t if left <= t < left+BIN]
                     for r in rows if r.t[-1] >= left and r.t[0] < left+BIN}
            parts = {r: ts for r, ts in parts.items() if ts}
            if len(parts) != 2:
                count["not two rows"] += 1
                continue
            if {r.role for r in parts} != {0, 1}:
                count["not opposite"] += 1
                continue
            u, v = sorted(parts, key=lambda r: r.role, reverse=True)
            a, b = parts[u], parts[v]
            if min(len(a), len(b)) < 3:
                count["short"] += 1
                continue
            key = name, left, u.row, v.row
            broad = results["roles"][key] = scores(a, b)
            if name in DISPUTED or any(r.role not in (0, 1) for r in rows):
                count["sheet"] += 1
                continue
            results["selected"][key] = broad
            if u in bad or v in bad:
                count["duplicate"] += 1
                continue
            if max(a[0], b[0]) >= min(a[-1], b[-1]):
                count["no overlap"] += 1
                continue
            if any(abs(t-w) <= 5*MS for r, times in parts.items() for t in times
                   for q in rows if r != q for w in q.t):
                count["contested"] += 1
                continue
            count["tested marks"] += len(a+b)
            hits = {t: peak(x, t) for t in a+b}
            lagged = [peak(x, t+30*MS) is not None for t in a+b]
            count["supported marks"] += sum(vv is not None for vv in hits.values())
            count["delayed marks"] += sum(lagged)
            count["delayed windows"] += int(all(lagged))
            if None in hits.values():
                count["unsupported"] += 1
                continue
            results["primary"][key] = broad
            results["marks"][key] = a, b
            if abs(u.ipi-v.ipi) >= 500000:
                results["ipi"][key] = broad
            aa, bb = ([hits[t] for t in ts] for ts in (a, b))
            if any(i >= j for z in (aa, bb) for i, j in pairwise(z)):
                raise ValueError("Ambiguous peak order")
            results["peaks"][key] = scores(aa, bb)
    print("Offset (s)", offset/60000, dict(count))
    return results


def summary(label, table, randomize=False):
    n = Counter(key[0] for key in table)
    d = Counter(name[:5] for name in n)
    if not n:
        print(label, "no data")
        return
    # Equal dates, equal clips within a date, equal windows within a clip.
    denom = [n[name]*d[name[:5]] for name, *_ in table]
    scale = lcm(*denom)
    weights = [scale//k for k in denom]
    assert sum(weights) == len(d)*scale
    obs = sum(w*r[0] for w, r in zip(weights, table.values()))
    null = sum(w*sum(r)/len(r) for w, r in zip(weights, table.values()))
    div = sum(weights)*MS
    print(label, f"{len(table)} bins {len(n)} clips {len(d)} dates",
          f"{obs/div:.6f} vs {null/div:.6f} ms, reduction {100*(1-obs/null):.4f}%")
    if randomize:
        rng = np.random.default_rng(789)
        sim = sum(w*rng.choice(r, 9999) for w, r in zip(weights, table.values()))
        at_most = int((sim <= obs).sum())
        print("draws <= observed", at_most, "plus-one tail", (at_most+1)/10000)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--details", type=Path, required=True)
    parser.add_argument("--marks", type=Path, help="Private local replay. Do not redistribute.")
    args = parser.parse_args()
    clips = load(args.root)
    rows = [r for rs, _ in clips.values() for r in rs]
    bad = duplicates(rows)
    print(len(rows), "rows", sum(len(r.t) for r in rows), "marks", len(bad), "duplicate flags")
    table = windows(clips, bad, 0)
    primary = table["primary"]
    for label in ("roles", "selected", "primary", "ipi", "peaks"):
        summary(label, table[label], label == "primary")
    with args.details.open("x", newline="") as stream:
        writer = csv.writer(stream, delimiter="\t", lineterminator="\n")
        writer.writerow("clip bin_s focal_row remote_row observed_samples rotation_sum rotations ipi_pass peak_observed peak_sum".split())
        for key, r in primary.items():
            clip, left, i, j = key
            q = table["peaks"][key]
            writer.writerow((clip, left//60000, i, j, r[0], sum(r), len(r),
                             int(key in table["ipi"]), q[0], sum(q)))
    if args.marks:
        with args.marks.open("x", newline="") as stream:
            writer = csv.writer(stream, delimiter="\t", lineterminator="\n")
            writer.writerow("clip bin_s focal_row remote_row focal_samples remote_samples".split())
            for (clip, left, i, j), (a, b) in table["marks"].items():
                writer.writerow((clip, left//60000, i, j,
                                 ",".join(map(str, a)), ",".join(map(str, b))))
    for name in sorted({key[0] for key in primary}):
        summary("omit "+name, {k:r for k, r in primary.items() if k[0] != name})
    for day in ("sw140", "sw143"):
        summary("only "+day, {k:r for k, r in primary.items() if k[0].startswith(day)})
    for i in range(1, 8):
        summary(f"shift {i/4}", windows(clips, bad, 15000*i)["primary"])


if __name__ == "__main__":
    main()
