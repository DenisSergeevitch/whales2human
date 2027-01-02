"""Rebuild the two-tag scan and independently verify every target match."""
from bisect import bisect_left, bisect_right
from csv import DictReader
from hashlib import sha256
from itertools import product
from pathlib import Path
import subprocess
import sys

import numpy as np
from scipy.ndimage import maximum_filter1d
import xlrd

BASE = Path(__file__).resolve().parents[1]
TABLE = BASE / "may-next-start" / "arrivals.tsv"
DIGEST = "203b60094856e54bfa96969676ca96e382be41b27cd3cc85b8afa62a6effcca4"
PAIRS = [("a15", "b19", 71400), ("a16", "b21", -1096800)]
LENGTH = dict(a15=10143647, b19=13445304, a16=8552487, b21=7292818)
SHIFTS = [0] + [s*m for m in (25, 50, 100, 150, 200, 300, 400, 500, 700, 1000)
                 for s in (-1, 1)]


def inputs(folder):
    manifest = {k: v for v, k in map(str.split, (BASE / "sensor-shape.sha256").read_text().splitlines())}
    paths = {}
    for tag in LENGTH:
        for ext in ("flac", "xls"):
            path = folder / f"sw140{tag[0]}_Coda_{tag[1:]}.{ext}"
            assert sha256(path.read_bytes()).hexdigest() == manifest[path.name], path
            paths[tag, ext] = path
    assert sha256(TABLE.read_bytes()).hexdigest() == DIGEST
    return paths


def scan(path, length):
    pcm = subprocess.check_output(["ffmpeg", "-nostdin", "-v", "error", "-i", str(path),
                                   "-f", "s16le", "-"])
    x = np.frombuffer(pcm, "<i2").astype(np.int64)
    assert len(x) == length
    d = np.diff(x, prepend=x[0])
    prefix = np.r_[0, np.cumsum(d*d)]
    peaks = []
    blocked = set()
    e = prefix[24::6] - prefix[:len(prefix)-24:6]
    for ix in np.flatnonzero(e == maximum_filter1d(e, 101)):
        pos = 12 + int(ix)*6
        if pos < 3000 or pos > length-3000 or e[ix] <= 0:
            continue
        if e[ix] <= e[ix-50:ix].max():
            continue
        noise = np.diff(prefix[pos-3000:pos+3001:24])
        if e[ix] < 16*max(1, np.median(noise)):
            continue
        peaks.append(pos)
        if np.abs(x[pos-30:pos+30]).max() >= 32760:
            blocked.add(pos)
    return peaks, blocked


def near(xs, lo, hi):
    return xs[bisect_left(xs, lo):bisect_right(xs, hi)]


def enumerate_triples(a, b, offset):
    pairs = [(x, y) for x in a for y in near(b, x+offset-720, x+offset+720)]
    # Walk the directed graph of pairs at coda-like spacings.
    edges = {}
    for i, (x, y) in enumerate(pairs):
        nxt = edges[x, y] = []
        j = i+1
        while j < len(pairs) and pairs[j][0] <= x+36000:
            u, v = pairs[j]
            if u-x >= 2400 and 2400 <= v-y <= 36000 and abs((v-u)-(y-x)) <= 30:
                nxt.append((u, v))
            j += 1
    return [(p, q, r) for p in pairs for q in edges[p] for r in edges[q]
            if abs((r[1]-r[0])-(p[1]-p[0])) <= 30]


def select(tag):
    with TABLE.open() as f:
        rows = [r for r in DictReader(f, delimiter="\t") if r["pair"] == tag
                and r["confirm"] == "1" and key(r) not in {"b19:12", "a16:8"}]
    rows.sort(key=lambda r: int(r["coreA"]))
    assert all(int(r["coreB"]) < int(s["coreB"]) for r, s in zip(rows, rows[1:]))
    for row in rows:
        if key(row) == "a15:14":
            row["b"] = "12"
        if key(row) == "b21:2":
            row["a"] = "8"
    links = []
    for side in "ab":
        visible = [i for i, r in enumerate(rows) if int(r[side])]
        col = "core" + side.upper()
        links += [(side, i, j) for i, j in zip(visible, visible[1:])
                  if 6000 <= int(rows[j][col])-int(rows[i][col]) < 480000]
    return rows, links


def key(r):
    return r["source"] + ":" + r["row"]


def recount(a, b, offset, side, targets):
    # Invert the search. Start with the marked times, without consulting
    # the graph, then intersect the three admissible delay ranges directly.
    pools = []
    for t in targets:
        if side == 0:
            pairs = [(x, y) for x in a if abs(x-t) <= 180
                     for y in b if abs(y-x-offset) <= 720]
        else:
            pairs = [(x, y) for y in b if abs(y-t) <= 180
                     for x in a if abs(y-x-offset) <= 720]
        pools.append(pairs)
    out = set()
    for candidate in product(*pools):
        if any(not 2400 <= q[k]-p[k] <= 36000
               for k in range(2) for p, q in zip(candidate, candidate[1:])):
            continue
        lags = [y-x for x, y in candidate]
        if max(lags)-min(lags) <= 30:
            out.add(candidate)
    return out


def joint(*pools):
    for assignment in product(*pools):
        if all(len({p[k] for c in assignment for p in c}) == 3*len(pools) and
               all(c[0][k] < d[0][k] for c, d in zip(assignment, assignment[1:]))
               for k in (0, 1)):
            return True
    return False


def score(rows, links, books, a, b, offset, triples, show):
    matched = []
    covered = 0
    for row in rows:
        source = row["source"]
        other = next(tag for left, right, _ in PAIRS if source in (left, right)
                     for tag in (left, right) if tag != source)
        side = int(source.startswith("b"))
        cells = books[source].row_values(int(row["row"])-1)[4:]
        marks = [round(float(v)*60000) for v in cells if v != ""][:3]
        assert len(marks) == 3
        delta = -offset if side else offset
        options = set()
        if all(3180 <= t <= LENGTH[source]-3180 and
               3900 <= t+delta <= LENGTH[other]-3900 for t in marks):
            covered += 1
            options = {c for c in triples if all(abs(p[side]-t) <= 180
                                                for p, t in zip(c, marks))}
            assert options == recount(a, b, offset, side, marks), key(row)
        if not show and options:
            print("displaced hit", key(row), "offset in samples", offset, "options", len(options))
        matched.append(options)
    ends = sum(joint(matched[i], matched[j]) for _, i, j in links)
    changes = 0
    if show:
        print("triple options", " ".join(f"{key(r)}={len(m)}"
                                         for r, m in zip(rows, matched)))
    for side, i, j in links:
        if j > i+1:
            assert j == i+2
            hit = joint(*matched[i:j+1])
            changes += hit
            if show:
                print("interruption", side, *(key(r) for r in rows[i:j+1]), int(hit))
    return covered, sum(map(bool, matched)), ends, changes


def main(folder):
    paths = inputs(folder)
    peaks = {tag: scan(paths[tag, "flac"], n) for tag, n in LENGTH.items()}
    for tag, (all_peaks, blocked) in peaks.items():
        print(tag, "peaks", len(all_peaks), "at rail", len(blocked))
    scans = {}
    for left, right, base in PAIRS:
        for shift in [*SHIFTS, None]:
            a, b = ([x for x in peaks[tag][0] if shift is not None or x not in peaks[tag][1]]
                    for tag in (left, right))
            offset = base + (shift or 0)*60
            scans[left, shift] = a, b, offset, enumerate_triples(a, b, offset)

    books = {tag: xlrd.open_workbook(str(paths[tag, "xls"])).sheet_by_index(0)
             for tag in LENGTH}
    lists = {left: select(left) for left, _, _ in PAIRS}
    assert sum(len(r) for r, _ in lists.values()) == 34
    assert sum(len(links) for _, links in lists.values()) == 46
    assert sum(j > i+1 for _, links in lists.values() for _, i, j in links) == 3
    print("pair shift_ms triples first_pairs covered matched both_ends complete_changes")
    for shift in [*SHIFTS, None]:
        for left, (rows, links) in lists.items():
            a, b, offset, triples = scans[left, shift]
            result = score(rows, links, books, a, b, offset, triples, shift in (0, None))
            print(left, "noRail" if shift is None else shift, len(triples),
                  len({c[0] for c in triples}), *result)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O so that all input and verification checks run.")
    main(Path(sys.argv[1]))
