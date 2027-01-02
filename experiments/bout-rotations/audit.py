"""Audit T-1079 rotations on the original, uncorrected S19A."""
import csv
import hashlib
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path
from sys import argv

# First block of ../same-call/output.txt (--who), calls and exchanges.
EXPECTED = {
    "sw106a": (54, 4),
    "sw114b": (20, 2),
    "sw119b": (40, 3),
    "sw061b": (852, 16),
    "sw078a": (108, 4),
    "sw085a": (225, 10),
    "sw090b": (251, 11),
    "sw091b": (74, 4),
    "sw097a": (29, 1),
    "sw100b": (115, 4),
    "sw103a": (87, 6),
    "sw115b": (37, 1),
    "sw133b": (154, 8),
    "sw134a": (25, 2),
}
PIN = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"


def read(path):
    assert path.stat().st_size < 3000000
    assert hashlib.sha256(path.read_bytes()).hexdigest() == PIN
    tags = defaultdict(list)
    with path.open(newline="") as stream:
        for r in csv.DictReader(stream):
            w, b = r["Whale"], int(r["Bout"])
            other = w
            if r["REC"].startswith("sw061b") and int(w) != 1:
                other = f"{b}{int(w):02d}"
            assert (w == "1") == (other == "1")
            assert (float(w) == 1) == (float(other) == 1)
            assert (w == "1" or r["Focal"] == "1.0") == (
                float(w) == 1 or float(r["Focal"] or 0) == 1)
            tags[r["Tag"]].append((float(r["TsTo"]), b, w != "1" and r["Focal"] != "1.0"))
    return tags


def partition(rows, rounded):
    rows = sorted(rows, key=lambda x: x[0])
    blocks = [[]]
    all_bouts = defaultdict(set)
    block = run = kept = common = extra = missed = 0
    last = None
    for i, (start, bout, heard) in enumerate(rows):
        dt = start - rows[i-1][0]
        if i and (round(dt, 6) if rounded else dt) < .010:
            continue
        kept += 1
        if last:
            pause, cut = start-last[0] > 60, bout != last[1]
            block += pause
            run += pause or cut
            common += pause and cut
            extra += pause and not cut
            missed += cut and not pause
        last = start, bout
        if block == len(blocks):
            blocks.append([])
        all_bouts[block].add(bout)
        if heard:
            blocks[block].append((bout, run))
    joined = [g for i, g in enumerate(blocks) if len(all_bouts[i]) > 1]
    return (kept, common, extra, missed, len(blocks), len(joined), sum(map(len, joined))), blocks


def score(groups):
    cross = Fraction(0)
    mixed = affected = retained = pieces = 0
    for g in groups:
        counts = Counter(b for b, r in g)
        cross += len(g) - Fraction(sum(n*n for n in counts.values()), len(g))
        if len(counts) > 1:
            mixed += 1
            affected += len(g)
        for n in Counter(r for b, r in g).values():
            if n >= 5:
                retained += n
                pieces += 1
    return sum(map(len, groups)), len(groups), mixed, affected, retained, pieces, cross


def report(label, groups):
    n, m, mixed, affected, retained, pieces, cross = score(groups)
    print(label, n, m, mixed, affected, retained, pieces,
          f"{float(cross):.4f}", f"{float(cross/n):.6f}")


if __name__ == "__main__":
    tags = read(Path(argv[1]))
    print("rounded kept common pause_only bout_only exchanges joined candidates_in_joined")
    for rounded in (False, True):
        screens, blocks = zip(*(partition(rows, rounded) for rows in tags.values()))
        print("rounded", rounded, *map(sum, zip(*screens)))
        print("five before/after", sum(len(g) >= 5 for gs in blocks for g in gs),
              sum(n >= 5 for gs in blocks for g in gs for n in Counter(r for b, r in g).values()))
    roster = {}
    for tag, expected in EXPECTED.items():
        groups = [g for g in partition(tags[tag], False)[1] if len(g) >= 5]
        actual = sum(map(len, groups)), len(groups)
        if actual != expected:
            print("unresolved", tag, actual, expected)
        else:
            roster[tag] = groups
    assert roster.keys() == EXPECTED.keys()
    print("tag calls exchanges mixed affected retained pieces expected_cross fraction")
    for tag, groups in roster.items():
        report(tag, groups)
    report("all", sum(roster.values(), []))
    report("omit061b", [g for t in roster if t != "sw061b" for g in roster[t]])
