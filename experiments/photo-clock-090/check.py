"""Exploratory photo alignment on one date, no shared clicks in clock fit."""
import sys
from itertools import combinations, product
from pathlib import Path

root = Path(sys.argv[1])
here = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(here), str(here / "dive-order")]
import numpy as np
import clocks
import photographs
import paired_stay as ps


def align(photos, dives):
    # Ordered greedy matching maximizes cardinality for a common tolerance.
    def count(start):
        j = n = 0
        for pic in photos:
            while j < len(dives) and dives[j] + start < pic - 50:
                j += 1
            if j < len(dives) and dives[j] + start <= pic + 50:
                n += 1
                j += 1
        return n

    candidates = {t for p, d in product(photos, dives)
                  for t in range(int(p-d)-50, int(p-d)+51) if t % 10 == 0}
    scores = {t // 10: count(t) for t in candidates}
    best = max(scores.values(), default=0)
    if best < 3:
        raise ValueError("too few photo anchors")
    return best, sorted(t for t in scores if scores[t] == best)


photos = photographs.dives(photographs.rows(root / "photo.xlsx"))
starts, tags, raw, anchors = {}, {}, {}, {}
for name, ident in [("090a", "5560"), ("090b", "5151")]:
    tags[name] = ps.Tag(root, name, 15)
    raw[name] = ps.loadmat(root / "S06" / f"sw15_{name}prh10.mat",
                           variable_names=["p"])["p"].ravel().astype(float)
    raw[name][0] = raw[name][1]
    pics = [10*t for w, day, t, *_ in photos if day == "2015-03-31" and w == ident]
    dives = np.rint(10 * clocks.starts(root / "S06", "sw"+name)).astype(int)
    best, starts[name] = align(pics, dives)
    # Check via intersections of feasible intervals over ordered assignments.
    for n in range(min(len(pics), len(dives)), 2, -1):
        hits = set()
        for pp, dd in product(combinations(pics, n), combinations(dives, n)):
            diff = [int(p-d) for p, d in zip(pp, dd)]
            hits.update(range((max(diff)-50+9)//10, (min(diff)+50)//10+1))
        if hits:
            assert n == best and sorted(hits) == starts[name]
            break
    assert hits
    anchors[name] = (pics, dives)
    print(name, "photos, dives, matched, centers", len(pics), len(dives), best, len(starts[name]))

base = {a-b for a, b in product(starts["090a"], starts["090b"])}
extra = {x + sign*y for x, sign, y in product(base, [-1, 1], range(140, 160))}
rows = {r["row"]: r for r in ps.dialogues(root)}
lines = [2061, 2067, 2100, 2152, 2227, 2398, 2472]


def score(i, delta):
    row = rows[i]
    a = row["tag"]
    assert a == ("090a" if i < 2398 else "090b") and row["role"] == 1
    b, shift = ("090b", delta) if a == "090a" else ("090a", -delta)
    t, u = row["times"][0] + shift, row["times"][4] + shift
    tag = tags[b]
    k = ps.k(u)
    speed = tag.descending(t)
    if not tag.deep(k) or not tag.covered(k) or speed is None:
        return "-"
    stay = tag.away(k)
    # Second calculation on the raw trace without scipy's filter or convolution.
    p = raw[b]
    def depth(j):
        return sorted(p[j-4:j+1])[2]
    end = int(10*t)
    assert speed == (depth(end-10) - depth(end-60) >= 4.5)
    assert depth(int(10*u)) > 10
    x = p[k-4:k+12049]
    assert np.isfinite(x).all()
    shallow = np.median(np.lib.stride_tricks.sliding_window_view(x, 5), axis=1) <= 10
    edges = np.diff(np.r_[False, shallow, False].astype(int))
    lengths = np.flatnonzero(edges == -1) - np.flatnonzero(edges == 1)
    assert stay == (max(lengths, default=0) < 50)
    # Additional descriptive rival from #332.
    state = int(speed or depth(end-10) > 50)
    return f"{int(u-t < ps.Decimal('.5'))}{speed}{stay}{state}"


for label, offsets in [("same", base), ("earlier", {d for d in extra if d < min(base)}),
                       ("later", {d for d in extra if d > max(base)})]:
    results = {d: [score(i, d) for i in lines] for d in sorted(offsets)}
    print(label, len(offsets), min(offsets), max(offsets))
    for i, codes in zip(lines, zip(*results.values())):
        print(i, "fast/speed/stay/state", sorted(set(codes)))
    print("eligible lines", sorted({tuple(i for i, code in zip(lines, codes) if code != "-")
                                   for codes in results.values()}))
    for skip in [0, 1]:
        totals = set()
        for codes in results.values():
            good = [c for c in codes[skip:] if c != "-"]
            totals.add((len(good), *(sum(c[j] == c[2] for c in good) for j in (0, 1, 3))))
        print("omit2061", bool(skip), "n, sound, speed, state", sorted(totals))

# Post-score checks. Let each photo cluster use either camera.
mixed = set()
for gap in range(140, 160):
    possible = {}
    for name, (pics, dives) in anchors.items():
        fits = []
        for choices in product([0, gap*10], repeat=len(pics)):
            adjusted = sorted(p-c for p, c in zip(pics, choices))
            try:
                fits.append(align(adjusted, dives))
            except ValueError:
                continue
        top = max(n for n, times in fits)
        possible[name] = {t for n, times in fits if n == top for t in times}
    mixed.update(a-b for a, b in product(possible["090a"], possible["090b"]))
print("mixed offsets, extra beyond tested", len(mixed), sorted(mixed - base - extra))
assert mixed == base | extra

for i in lines:
    a = rows[i]["tag"]
    b = "090b" if a == "090a" else "090a"
    t = float(rows[i]["times"][0])
    counts = []
    for sa, sb in product(starts[a], starts[b]):
        pair = []
        for tag, start in [(a, sa), (b, sb)]:
            pics, dives = anchors[tag]
            pair.append(sum(any(abs(d+10*start-p) <= 50 and
                                max(d+10*start, p) < 10*(sa+t)
                                for d in dives) for p in pics))
        counts.append(tuple(pair))
    print(i, "earlier matches A,B", sorted(set(counts)))
    if i == 2061:
        for group in [base, {d for d in extra if d < min(base)},
                      {d for d in extra if d > max(base)}]:
            depth = tags[b].depth
            ix = [ps.k(rows[i]["times"][0]+d-1) for d in group]
            speed = [(depth[j]-depth[j-50])/5 for j in ix]
            print("shift, depth, speed", *[(round(float(min(x)), 2), round(float(max(x)), 2))
                                            for x in (group, depth[ix], speed)])
