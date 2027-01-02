"""Enumerate matched full-level recovery tables allowed by #3704's margins."""

from fractions import Fraction
from hashlib import sha256
from itertools import chain, product
from math import log
from pathlib import Path

SOURCE = Path(__file__).resolve().parents[1] / "remote-phase" / "output.txt"
DIGEST = "4897e375e8708afa2308c901140e5c373fc821f6d7dfcef29c5e617ad5efe6a7"
BLOCKS = {
    "01": "027",
    "02": "037",
    "06": "109",
    "08": "157 164",
    "09": "184",
    "10": "203 203b 205 213 222 223 224 225",
    "11": "232 239",
}
TOTAL = (32, 31, 23, 12)  # both, exposed only, control only, neither


def margins():
    data = SOURCE.read_bytes()
    if sha256(data).hexdigest() != DIGEST:
        raise ValueError("unexpected recovery output")
    rows = {}
    for line in data.decode().split("perfect grouping\n")[1].splitlines():
        if line.startswith("CETI"):
            name, _, _, n, c, e, *_ = line.split()
            rows[name] = int(n), int(e), int(c)
    groups = {}
    for block, suffixes in BLOCKS.items():
        prefix = "CETI22-" if block == "01" else "CETI23-"
        groups[block] = [rows.pop(prefix + key) for key in suffixes.split()]
    assert not rows and tuple(map(sum, zip(*chain.from_iterable(groups.values())))) == (
        98,
        63,
        55,
    )
    return groups


def retained():
    """Choose inside controls first, then exposed overlaps on distinct pairs."""
    for both, plus in product(range(15), range(21)):
        removed = (both, plus, 14 - both, 20 - plus)
        left = tuple(t - d for t, d in zip(TOTAL, removed))
        if min(left) < 0:
            continue
        for shared in range(min(3, both + plus) + 1):
            for extra in range(4 - shared):
                clean = (left[0] - extra, left[1] - (3 - shared - extra), *left[2:])
                if min(clean) >= 0:
                    yield clean


def held_tables(test, train):
    # Sums of contiguous integer intervals are themselves contiguous.
    def limits(rows):
        return (
            sum(max(0, e + c - n) for n, e, c in rows),
            sum(min(e, c) for n, e, c in rows),
        )

    lo, hi = limits(test)
    a, b = limits(train)
    n, e, c = map(sum, zip(*test))
    for both in range(max(lo, 32 - b), min(hi, 32 - a) + 1):
        yield both, e - both, c - both, n - e - c + both


def hits(table):
    return table[0] + table[1], table[0] + table[2]


def splits(test, train, clean):
    # Once the held raw cells are known, split survivors of each cell
    # freely between held and training up to their respective capacities.
    for raw in held_tables(test, train):
        for kept in clean:
            choices = [
                range(max(0, k - (t - h)), min(k, h) + 1)
                for k, t, h in zip(kept, TOTAL, raw)
            ]
            # Neither-hit pairs change no score. Keep one feasible count.
            for cells in product(*choices[:3]):
                e, c = hits(cells)
                E, C = hits(kept)
                yield (E - e, C - c, e, c), (raw, kept, (*cells, choices[3].start))


def score(E, C, e, c):
    r = (2 * E + 1) / (2 * C + 1)
    gain = e * log(2 * r / (1 + r)) + c * log(2 / (1 + r))
    return r, gain, (e - c) * log(r)


def show(label, test, train, clean):
    n, e, c = map(sum, zip(*test))
    base = score(63 - e, 55 - c, e, c)
    print(label, "pairs", n, "E/C", e, c, "all", *(round(x, 6) for x in base))
    if not n:
        print(" no held pairs, training limits equal pooled limits")
        return
    cases = dict(splits(test, train, clean))
    supported = {k: score(*k) for k in cases if k[1] and sum(k[2:])}
    print(" supported / distinct hit tables", len(supported), len(cases))
    print(
        " possible abstentions: no training C",
        any(not k[1] for k in cases),
        "no held hits",
        any(not sum(k[2:]) for k in cases),
    )
    ratios = [score(*k)[0] for k in cases if k[1]]
    print(" training r", round(min(ratios), 6), round(max(ratios), 6))
    if not supported:
        return
    for name, col in zip(("gain", "over reversal"), list(zip(*supported.values()))[1:]):
        print(" " + name, round(min(col), 6), round(max(col), 6))
    wins = [k for k, (_, g, d) in supported.items() if g > 0 and d > 0]
    print(" joint win possible", bool(wins), "universal", len(wins) == len(cases))
    if label == "10":
        for key in (
            min(supported, key=lambda k: supported[k][1]),
            max(supported, key=lambda k: supported[k][1]),
        ):
            print(
                " train E/C, held E/C",
                key,
                "held raw, pooled kept, held kept",
                cases[key],
                "scores",
                *(round(x, 6) for x in supported[key]),
            )


def main():
    groups = margins()
    clean = sorted(set(retained()))
    print("matched pairs", min(map(sum, clean)), max(map(sum, clean)))
    for add in (1, 0):

        def ratio(table, add=add):
            e, c = hits(table)
            return Fraction(2 * e + add, 2 * c + add)

        print("half count", add / 2, "all", ratio(TOTAL))
        for table in (min(clean, key=ratio), max(clean, key=ratio)):
            print(
                " retained",
                table,
                "E/C",
                hits(table),
                "r",
                ratio(table),
                "decimal",
                round(float(ratio(table)), 6),
            )
    print("all columns: training r, gain over equal, gain over reversed (nats)")
    for name, rows in groups.items():
        rest = [r for key, block in groups.items() if key != name for r in block]
        show(name, rows, rest, clean)
        if name == "01":
            show("2023", rest, rows, clean)


if __name__ == "__main__":
    main()
