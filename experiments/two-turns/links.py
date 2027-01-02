"""T-4935 follow-up. See links.md. No audio, new grouping or time calibration."""
from collections import Counter
from fractions import Fraction as F
from hashlib import file_digest
from itertools import product
from pathlib import Path
from statistics import median
import sys

import numpy as np


FILES = {
    "frame.py": "6e743e9db0a9d665b5a4f14c4eaa69ae7adfa6636e5665df7542dda027398a1c",
    "measure.py": "3a8c1748e852d0edba0c631b99f1a1b23313d0d36c4f4434012725ebe9b02f0a",
    "raw.py": "09c3bf8cc7971fd34f667e5b40e29d0ebc2deed5cc3b7cb8491e7f01cfac49ce",
    "tables.sha256": "507f5755da3726ee13e55867c70ab2f0e175e9076d453d4781da08bf38adfd23",
}
SITES = (384, 705)
STAMPS = ("20191030T100618Z", "20191030T095956Z")
LINKS = {(3, 7): "X", (1, 5): "Y"}
WIDTH = F(281000, 1500) + 4  # milliseconds


def pinned(root):
    lib = root / "experiments" / "two-clocks"
    for name, digest in FILES.items():
        with (lib / name).open("rb") as src:
            if file_digest(src, "sha256").hexdigest() != digest:
                raise ValueError("Use the pinned LF revision of " + name)
    for line in (lib / "tables.sha256").read_text().splitlines():
        digest, path = line.split()
        if Path(path).name in {
            "windows.csv", "cases.csv", "echo-pairs.csv", "echo-cases.txt",
            "recorders.csv", "moved.csv", "adeon-coupling-files.csv",
        }:
            with (root / path).open("rb") as src:
                if file_digest(src, "sha256").hexdigest() != digest:
                    raise ValueError("Changed table " + path)
    sys.path.insert(0, str(lib))
    import frame
    from measure import samples

    return frame, samples


def mask(block, ticks, radius):
    t = block[0]
    keep = np.ones(len(t), dtype=bool)
    for tick in ticks:
        keep &= np.abs(t - tick) > radius
    return tuple(a[keep] for a in block)


def unique(offers):
    # T-4535 constructs one bipartite graph without iterated deletion.
    left, right = Counter(i for i, j in offers), Counter(j for i, j in offers)
    return {(i, j): v for (i, j), v in offers.items() if left[i] == right[j] == 1}


def edges(f, a, b):
    out = {}
    for i, j in product(a, b):
        link = f.match(a[i], b[j])
        if link is not None:
            # match returns 384 minus 705 after alignment by -51 s.
            twice = link[0] * 2 * f.RATE
            assert abs(twice - round(twice)) < 1e-6
            out[i, j] = -51000 - F(1000 * round(twice), 2 * f.RATE)
    return out


def recount(a, b):
    """Check all decisions with integer differences and a separate two-pointer scan."""
    out = {}
    for i, j in product(a, b):
        x, y = a[i][0].tolist(), b[j][0].tolist()
        d = sorted(t - s for s in x for t in y if abs(t - s) < 32000)
        if len(d) < 12:
            continue
        # Earliest start among windows with the largest count.
        counts = []
        end = 0
        for left, lo in enumerate(d):
            while end < len(d) and d[end] < lo + 480:
                end += 1
            counts.append(end - left)
        best = max(counts)
        lo = d[counts.index(best)]
        if best < 12 or any(2*n > best and abs(lag-lo) > 1600 for lag, n in zip(d, counts)):
            continue
        p = q = 0
        hits = []
        while p < len(x) and q < len(y):
            dt = y[q] - x[p]
            if dt < lo:
                q += 1
            elif dt >= lo + 480:
                p += 1
            else:
                hits.append(dt)
                p += 1
                q += 1
        if len(hits) >= 12:
            out[i, j] = F(median(hits)) / 16 - 51000
    return out


def checks(f):
    # A planted delay of 10 ms at 705, twelve non-echo marks. Duplicate
    # either side to create ambiguity. Neither duplicate may survive.
    i = np.arange(12)
    t = 9000 * i
    v = np.tile([1., 0., 0.], (12, 1))
    # The initial regular example failed. A one-beat slip has 11 matches,
    # so the dominant-lag condition must reject this ambiguous sequence.
    assert not edges(f, {3: (t, v)}, {7: (t + 160, v)})
    t = t + 800 * i**2
    a, b = (t, v), (t + 160, v)
    assert unique(edges(f, {3: a}, {7: b})) == {(3, 7): -50990}
    assert not unique(edges(f, {3: a}, {7: b, 8: b}))
    assert not unique(edges(f, {3: a, 4: a}, {7: b}))
    assert not f.tracks((t[:11], np.ones(11), v[:11]), 0)
    assert mask((np.arange(12),), [4, 7], 2)[0].tolist() == [0, 1, 10, 11]
    print("Synthetic lag, duplicates, minimum count and closed masks passed")


def locate(samples, blocks):
    drops = {d: [] for d in SITES}
    roles = {}
    for kind, n, day, row, ticks in samples():
        if kind != "close" or n not in (1, 3):
            continue
        assert tuple(row[f"file{d}"] for d in SITES) == STAMPS
        w = next(d for d in SITES if d != int(row["target"]))
        ids = list(map(int, row["ids"].split("/")))
        links = [tuple(ids[i:i+2]) for i in (0, 2)]
        lookup = {p[0]: p if w == 384 else p[::-1] for p in links}
        assert set(lookup.values()) == LINKS.keys()
        for i, d in enumerate(SITES):
            pair = ticks[2*i:2*i+2]
            drops[d].extend(pair)
            if d == w:
                t, label, _ = blocks[d]
                (a,), (b,) = [label[t == tick].tolist() for tick in pair]
                roles[n] = LINKS[lookup[a]] + LINKS[lookup[b]]
                print(f"case {n} witness {w} IDs {a},{b} in A,B order {roles[n]}")
    assert roles == {1: "XY", 3: "YX"}
    assert all(len(set(t)) == 4 for t in drops.values())
    return drops


def limits(values):
    return max(values) - WIDTH, min(values) + WIDTH


def run(root, folder, *offsets):
    f, samples = pinned(Path(root).resolve())
    assert f.RATE == 16000 and f.MINUTE == 60 * f.RATE
    checks(f)
    held = {Path(r["path"]).name for r in f.table(f.HERE.parent / "adeon-coupling-files.csv")
            if r["split"] == "held"}
    assert all(f"AMAR{d}.{s}.flac" not in held for d, s in zip(SITES, STAMPS))
    minutes = sorted(int(r["minute"]) for r in f.table(f.TABLE)
                     if (r["A"], r["B"]) == STAMPS)
    assert minutes == [0, 1, 2]
    blocks = {d: f.blocks(Path(folder), d, {s})[s] for d, s in zip(SITES, STAMPS)}
    drops = locate(samples, blocks)
    clean = {d: mask(blocks[d], drops[d], 5 * f.RATE) for d in SITES}
    delta = f.timestamp(STAMPS[0]) - 51 - f.timestamp(STAMPS[1])
    values = []
    success = True
    print("minute | eligible ID:marks after mask on 384 then 705")
    print("edge 384-705 | median 705 minus 384 in ms | label")
    for m in minutes:
        starts = (m * f.MINUTE, m * f.MINUTE + delta * f.RATE)
        if m == 2:
            assert all(t < s - 10*f.RATE or t > s + f.MINUTE + 10*f.RATE
                       for d, s in zip(SITES, starts) for t in drops[d])
        a, b = [f.tracks(clean[d], s) for d, s in zip(SITES, starts)]
        print(m, *[" ".join(f"{i}:{len(t)}" for i, (t, _) in r.items()) for r in (a, b)], sep=" | ")
        offers = edges(f, a, b)
        retained = unique(offers)
        check = recount(a, b)
        assert check == offers
        assert retained == {
            (i, j): v for (i, j), v in check.items()
            if sum(k == i or h == j for k, h in check) == 1
        }
        for key, value in sorted(offers.items()):
            flag = "ambiguous" if key not in retained else LINKS.get(key, "other")
            print(f"  {key[0]}-{key[1]} | {float(value):.5f} | {flag}")
        if m < 2:
            success &= LINKS.keys() <= retained.keys()
        values.extend(retained.values())
    print("Both X and Y in both target minutes", success)
    if not values:
        print("No clock check")
        return
    lo, hi = limits(values)
    print(f"{len(values)} link medians. Common C in ms [{float(lo):.6f}, {float(hi):.6f}]")
    print("C (ms) | violations | passes")

    def test(c):
        misses = sum(abs(x - c) > WIDTH for x in values)
        assert (misses == 0) == (lo <= c <= hi)
        print(f"{float(c):.6f} | {misses} | {not misses}")

    test(F(-51000))
    for c in map(F, offsets):
        for dt in (0, -250, 250, -1000, 1000):
            test(c + dt)


if __name__ == "__main__":
    run(*sys.argv[1:])
