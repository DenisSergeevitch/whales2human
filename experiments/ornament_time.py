"""Directional contrast on S01. Read a fixed binary mask without deserialization."""
from csv import DictReader
from decimal import Decimal
from fractions import Fraction
from hashlib import sha256
from io import StringIO
from pathlib import Path
import json
import sys

ONE = "106a 114b 119b 061b 078a 085a 090b 091a 097a 100a 115b 133a 134a".split()


def labels(raw):
    # This pinned file has exactly four chunks of one-byte 0/1 literals.
    assert len(raw) == 7694 and raw[:5] == bytes.fromhex("80035d7100")
    i = 5
    bits = []
    for n in (1000, 1000, 1000, 840):
        end = i + 2*n + 1
        assert raw[i] == 40 and raw[end] == 101 and raw[i+1:end:2] == b"K"*n
        bits.extend(raw[i+2:end:2])
        i = end+1
    assert raw[i:] == b"." and set(bits) == {0, 1}
    return bits


def read(csv, mask):
    raw, b = csv.read_bytes(), mask.read_bytes()
    assert sha256(raw).hexdigest() == "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
    assert sha256(b).hexdigest() == "8e37ba3e6ee9938286cc255be0a5fd07067fd8aa4b0393c8978e9968c1655f1d"
    blocks = []
    for row, bit in zip(DictReader(StringIO(raw.decode())), labels(b), strict=True):
        tag = row["REC"][2:6]
        t = Decimal(row["TsTo"])
        if not blocks or tag != blocks[-1][-1][0] or t - blocks[-1][-1][1] >= 12:
            blocks.append([])
        blocks[-1].append((tag, t, row["Whale"], bit))
    assert len(blocks) == 254
    data = [v for v in blocks if v[0][1] != v[-1][1]]
    assert len(data) == 234 and sum(map(len, data)) == 3820
    return data


def paths(v, distinct):
    """Intervals of calls connected by admissible edges, stop exclusive."""
    first = 0
    for j in range(1, len(v)):
        gap = v[j][1] - v[j-1][1]
        assert gap >= 0
        if gap >= 2 or (distinct and v[j][2] == v[j-1][2]):
            yield first, j
            first = j
    yield first, len(v)


def greedy(v, distinct, mirror=False):
    bits = [1]*len(v)
    for i, j in paths(v, distinct):
        if (j-i) % 2:
            bits[i if mirror else j-1] = 0
    return bits


def mark(v, bits, symmetric):
    n = len(v)
    for j, row in enumerate(v):
        window = v[max(0, j-4):min(n-1, j+4)]
        ok = row[3] or (bool(window) and not any(r[3] for r in window))
        if symmetric:
            d = min(j, n-1-j)
            band = 0 if not d else 1 if d <= 3 else 2
        elif j in (0, n-1):
            band = 0 if not j else 4
        else:
            band = 1 if j <= 3 else 3 if j >= n-5 else 2
        change = j == n-1 or (1-bits[j]) in bits[j+1:min(n-1, j+5)]
        yield ok, change, 2*band + bits[j]


def table(v, front, back, rule="common"):
    """Two directions, ten strata each, then a directional discordance count."""
    plus = list(mark(v, front, rule == "symmetric"))
    minus = list(mark(v[::-1], back[::-1], rule == "symmetric"))[::-1]
    result = [[0]*41 for _ in range(2)]
    for j, (row, a, b) in enumerate(zip(v, plus, minus)):
        if rule == "inside" and min(j, len(v)-1-j) < 5:
            continue
        if rule != "separate" and not (a[0] and b[0]):
            continue
        for direction, (ok, change, band) in enumerate((a, b)):
            if not ok:
                continue
            z = result[direction]
            i = 4*band
            z[i] += 1
            z[i+1] += row[3]
            z[i+2] += change
            z[i+3] += change * row[3]
            z[40] += row[3] * change * (not (a, b)[1-direction][1])
    return result


def add(x, y):
    return [a+b for a, b in zip(x, y, strict=True)]


def collect(blocks, distinct, rescan, rule):
    days = {}
    for v in blocks:
        bits = greedy(v, distinct)
        other = greedy(v, distinct, True) if rescan else bits
        d = v[0][0][:3]
        rows = days.setdefault(d, [[0]*41 for _ in range(2)])
        for k, row in enumerate(table(v, bits, other, rule)):
            rows[k] = add(rows[k], row)
    return days


def excess(v):
    total = Fraction()
    for i in range(0, 40, 4):
        n, o, h, z = v[i:i+4]
        if n:
            total += Fraction(z*n-o*h, n)
    return total


def describe(v):
    n, o, h, z = (sum(v[i:40:4]) for i in range(4))
    return dict(changed=z, ornaments=o, comparison_changes=h-z, comparisons=n-o,
                only=v[40], excess=float(excess(v)))


def reverse(days):
    """Enumerate all orientations. Update one date per move in Gray order."""
    f, b = [list(map(sum, zip(*(u[k] for u in days.values())))) for k in (0, 1)]
    observed = excess(f)-excess(b)
    report = dict(plus=describe(f), minus=describe(b), delta=float(observed))
    shifts = [[y-x for x, y in zip(l, r)] for l, r in days.values()]
    omitted = []
    for l, r in days.values():
        u, v = ([x-y for x, y in zip(a, c)] for a, c in ((f, l), (b, r)))
        omitted.append(float(excess(u)-excess(v)))
    target = abs(f[40]-b[40])
    raw = adjusted = 0
    for j in range(2**len(days)):
        if j:
            k = (j & -j).bit_length()-1
            sign = 1 if (j ^ (j >> 1)) & (1 << k) else -1
            for i, x in enumerate(shifts[k]):
                f[i] += sign*x
                b[i] -= sign*x
        adjusted += abs(excess(f)-excess(b)) >= abs(observed)
        raw += abs(f[40]-b[40]) >= target
    return dict(**report, raw=raw, adjusted=adjusted, total=2**len(days),
                omissions=[min(omitted), max(omitted)])


def test():
    v = [("a", i, str(i % 2), int(i == 2)) for i in range(5)]
    assert greedy(v, True) == [1, 1, 1, 1, 0]
    assert greedy(v, True, True) == [0, 1, 1, 1, 1]
    u = [(s, -t, a, o) for s, t, a, o in v[::-1]]
    assert collect([v], True, True, "common")["a"] == collect([u], True, True, "common")["a"][::-1]
    assert [r[1] for r in mark(v[:4], [0, 1, 1, 0], False)] == [True, False, False, True]
    print("Pairing, endpoint and reflection checks passed")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Require assertions")
    if sys.argv[1:] == ["--test"]:
        test()
    else:
        all_blocks = read(*map(Path, sys.argv[1:]))
        for roster in ("all", "one"):
            blocks = [v for v in all_blocks if roster == "all" or v[0][0] in ONE]
            for distinct in (False, True):
                for rescan in (False, True):
                    for rule in ("common", "separate", "symmetric", "inside"):
                        a = collect(blocks, distinct, rescan, rule)
                        print(json.dumps(dict(roster=roster, distinct=distinct, rescan=rescan, rule=rule,
                                              **reverse(a))), flush=True)
