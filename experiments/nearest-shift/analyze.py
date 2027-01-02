"""Evaluate every file-wide sign vector in parallel as bits of an integer."""
import csv
import gzip
import hashlib
import io
import re
from collections import defaultdict
from datetime import date
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
PLAN = "609b9f48e33cd53b9b104ea1c8f7ce4bc022a8038075e5d553b7fe2d79745f31"


def read():
    plan = (HERE / "plan.md").read_bytes()
    if hashlib.sha256(plan).hexdigest() != PLAN:
        raise ValueError("plan changed")
    inputs = {}
    for digest, filename in re.findall(r"^([0-9a-f]{64})  (.+)$", plan.decode(), re.M):
        data = (HERE.parent / filename).read_bytes()
        if hashlib.sha256(data).hexdigest() != digest:
            raise ValueError(filename)
        inputs[Path(filename).name.split(".")[0]] = data
    if len(inputs) != 5:
        raise ValueError("missing input")

    def rows(blob):
        return csv.DictReader(io.StringIO(gzip.decompress(blob).decode()))

    files = defaultdict(lambda: defaultdict(dict))
    for r in rows(inputs.pop("pairs")):
        group = files[r["recorder"], r["recording"]]
        m, b, a = map(int, (r["minute"], r["whale_b"], r["whale_a"]))
        if min(a, b) < 0 or a == b or a in group[m, b]:
            raise ValueError("bad pair")
        group[m, b][a] = int(r["metres"]), Fraction(r["weight"])
    places = defaultdict(dict)
    for site, data in inputs.items():
        for r in rows(data):
            key = site, r["recording"]
            if key in files and r["range"] and r["depth"]:
                loc = places[key, int(r["whale"])]
                t = int(r["minute"])
                if t in loc:
                    raise ValueError("duplicate fix")
                loc[t] = int(r["range"]), int(r["depth"])
    return files, places


def prepare():
    files, places = read()
    blocks = {}
    previous = None
    for day in sorted({date.fromisoformat(key[1][:8]) for key in files}):
        if previous is None or (day - previous).days > 2:
            start = day.isoformat()
        blocks[day.strftime("%Y%m%d")] = start
        previous = day
    counts = [0, 0, len(files), len(blocks), len(set(blocks.values()))]
    single = tied = 0
    sample = {}
    for key, groups in sorted(files.items()):
        sample[key] = []
        for (m, b), candidates in sorted(groups.items()):
            counts[0] += len(candidates)
            counts[1] += 1
            ids = [b, *sorted(candidates, key=lambda i: (candidates[i][0], i))]
            fixes = {}
            same = True
            for i in ids:
                loc = places[key, i]
                t = min(loc, key=lambda u: (abs(u - m), u))
                if abs(t - m) > 5:
                    raise ValueError((key, i, m))
                fixes[i] = loc[t]
                same &= t == m
            if len(candidates) == 1:
                single += 1
            elif candidates[ids[1]][0] == candidates[ids[2]][0]:
                tied += 1
            else:
                sample[key].append((m, b, ids[1:], candidates, fixes, same))
    if counts != [10981, 6489, 448, 61, 41]:
        raise ValueError(counts)
    print("pairs decisions files dates encounters single tied", *counts, single, tied)
    return sample, blocks


def bounds(a, b, d, x, y):
    """Squared distances times 40000, x,y in percent and d in metres."""
    ra, za = a
    rb, zb = b
    shift = 4 * ((x - y) * (x * ra**2 - y * rb**2)
                 + (10000 - x * y) * (za - zb)**2)
    return (shift + x * y * max(0, 2 * d - 1)**2,
            shift + x * y * (2 * d + 1)**2)


def maximum(masks, full):
    # Bit-sliced addition, then keep assignments with the largest binary count.
    bits = []
    for value in masks:
        for j, old in enumerate(bits):
            if not value:
                break
            bits[j], value = old ^ value, old & value
        if value:
            bits.append(value)
    result = 0
    for plane in reversed(bits):
        result *= 2
        if full & plane:
            result += 1
            full &= plane
    return result


def file_test(key, queries, pct):
    tracks = sorted({i for _, b, ids, *_ in queries for i in [b, *ids]})
    n = 1 << len(tracks)
    full = (1 << n) - 1
    signs = (100 - pct, 100 + pct)
    # Assignment j puts track i high iff bit i of j is set.
    choices = {}
    # Dividing the all-ones pattern gives alternating blocks of ones and zeros.
    for bit, track in enumerate(tracks):
        half = 1 << bit
        low = full // ((1 << half) + 1)
        choices[track] = ((signs[0], low), (signs[1], full ^ low))
    common = 1 | (1 << (n - 1))
    masks = [[], []]
    expected = [Fraction(0)] * 4
    weights = [Fraction(0)] * 5
    witness = None
    for m, b, ids, pairs, fix, _ in queries:
        a = ids[0]
        d, weight = pairs[a]
        weights[0] += weight
        switch = [0, 0]
        for c in ids[1:]:
            for scale in signs:
                # Scaling depth differences too preserves the printed order.
                if scale * (2 * pairs[c][0] + 1) < scale * max(0, 2 * d - 1):
                    raise ValueError("common 3D scaling control")
        for y, bm in choices[b]:
            for x, am in choices[a]:
                lo, hi = bounds(fix[a], fix[b], d, x, y)
                for c in ids[1:]:
                    e = pairs[c][0]
                    for z, cm in choices[c]:
                        left, right = bounds(fix[c], fix[b], e, z, y)
                        if left <= hi:
                            switch[1] |= bm & am & cm
                        if right < lo:
                            switch[0] |= bm & am & cm
                            if witness is None:
                                witness = (*key, m, b, a, c, d, e, y, x, z, lo, right)
        if switch[0] & ~switch[1]:
            raise ValueError("inverted interval")
        for j, value in enumerate(switch):
            masks[j].append(value)
            for k, rate in [(j, Fraction(value.bit_count(), n)),
                            (j + 2, Fraction((value & common).bit_count(), 2))]:
                expected[k] += rate
                weights[k + 1] += weight * rate
    maxima = [maximum(seq, full) for seq in masks]
    for seq in masks:
        maxima.append(max(sum(bool(v & mask) for v in seq)
                          for mask in (1, 1 << (n - 1))))
    return [len(queries), *expected, *maxima], weights, witness


def total(rows):
    return [sum(column) for column in zip(*rows)]


def contrast(row):
    n, lo, hi, cl, cu = row[:5]
    return 100 * (lo - cu) / n, 100 * (hi - cl) / n


def points(x):
    return f"{float(x):.6f}"


def run(sample, blocks, pct, mode):
    contributions = defaultdict(list)
    deployments = defaultdict(list)
    weights = []
    example = None
    for key, queries in sample.items():
        site, rec = key
        if mode == "clean" and site.endswith(("501", "384")):
            continue
        use = [q for q in queries if mode != "current" or q[-1]]
        if not use:
            continue
        row, w, first = file_test(key, use, pct)
        example = example or first
        contributions[blocks[rec[:8]]].append(row)
        deployments[site].append(row)
        weights.append(w)
    by_group = {g: total(v) for g, v in contributions.items()}
    pooled = total(by_group.values())
    if pct == 0 and any(pooled[i] for i in (1, 3, 5, 7)):
        raise ValueError("zero error control")
    print("test", pct, mode, "files", len(weights), "groups", len(by_group),
          *pooled, *map(points, contrast(pooled)))
    if (pct, mode) != (15, "all"):
        return
    for k, v in sorted(deployments.items()):
        print("recorder", k, *total(v))
    for g, v in sorted(by_group.items()):
        print("encounter", g, *v)
    print("witness", *(example or ["none"]))
    w, *lost = total(weights)
    print("weights", w, *lost, *[points(100 * x / w) for x in lost])
    equal = total(contrast(row) for row in by_group.values())
    print("equal", *[points(x / len(by_group)) for x in equal])
    drops = [contrast([x - y for x, y in zip(pooled, row)])
             for row in by_group.values() if row[0] < pooled[0]]
    if drops:
        print("omissions", *[points(x) for column in zip(*drops)
                             for x in (min(column), max(column))])
    lo, hi = contrast(pooled)
    verdict = "inconclusive"
    if pooled[0] >= 100 and len(by_group) >= 5:
        if lo >= 10 and min(row[0] for row in drops) >= 10:
            verdict = "supported"
        elif hi < 10:
            verdict = "failed"
    print("verdict", verdict)


if __name__ == "__main__":
    data, days = prepare()
    print("columns N E_low E_high common_low common_high max_low max_high common_max_low common_max_high")
    for error in (0, 5, 10, 15):
        run(data, days, error, "all")
    for selection in ("clean", "current"):
        run(data, days, 15, selection)
