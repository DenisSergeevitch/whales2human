"""Codas that stand twice in the Mediterranean tables: find them, or write a table without the second rows.

  python3 repeats.py find RAW.csv                the pairs, by the rule in plan.md
  python3 repeats.py write TABLE.csv OUT.csv     TABLE.csv without the second rows. The lines that stay are copied as they are
          --drop sure      only the pairs with equal gaps
          --drop first     the first rows go, not the second ones
          --drop sham1     as many other rows, drawn at random (sham1, sham2, sham3 in repeats.csv)

RAW.csv is data_MedSpermWhales_RawCodas.csv (S28M). TABLE.csv is that file, the analysed table (S782M) or IDcallR_SpermWhaleCodas.csv (S19).
Only the standard library is needed.
"""
import csv
import sys
from collections import defaultdict
from pathlib import Path

SAME, NEAR, LINKS = 0.2, 10.0, 3        # ms, ms, sure pairs that a file needs before its neighbours count
LIST = Path(__file__).with_name("repeats.csv")


def codas(path):
    """The rows of the raw table, by file and day in the order of codanum: (number, region, gaps in ms)."""
    found = defaultdict(list)
    with open(path, newline="", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            gaps = [float(r[f"ICI{k}"]) * 1000 for k in range(1, int(r["nclicks"]))]
            found[r["loc"], r["file"], r["year"], r["month"], r["day"]].append((int(r["codanum"]), r["loc"], gaps))
    return {k: sorted(v) for k, v in found.items()}


def apart(a, b):
    """The largest difference of a gap in ms, or infinity where the numbers of clicks differ."""
    return max(abs(x - y) for x, y in zip(a[2], b[2])) if len(a[2]) == len(b[2]) else float("inf")


def pairs(rows):
    """[(place of the first row, place of the second, ms, kind)] for one file and day."""
    n = len(rows)
    close = sorted((d, i, j) for i in range(n) for j in range(i + 1, n) if (d := apart(rows[i], rows[j])) <= NEAR)
    found, used = [], set()
    for d, i, j in close:
        if d <= SAME and not {i, j} & used:
            found.append((i, j, d, "sure"))
            used |= {i, j}
    enough, grown = len(found) >= LINKS, True
    while grown:                                                   # the neighbours of a pair, then their neighbours
        grown = False
        for d, i, j in close:
            beside = any(abs(i - a) in (1, 2) and abs(j - b) in (1, 2) and (i > a) == (j > b) for a, b, _, k in found if k != "open")
            if beside and not {i, j} & used:
                found.append((i, j, d, "place" if enough else "open"))
                used |= {i, j}
                grown = enough
                if grown:
                    break
    return sorted(found)


def find(path):
    everything = codas(path)
    print("first second kind clicks region ms")
    count = defaultdict(int)
    for key, rows in sorted(everything.items(), key=lambda x: x[1][0][0]):
        for i, j, d, kind in pairs(rows):
            print(rows[i][0], rows[j][0], kind, len(rows[i][2]) + 1, rows[i][1], f"{d:.2f}")
            count[kind, rows[i][1]] += 1
    print(dict(count))


def listed():
    with open(LIST, newline="") as f:
        return list(csv.DictReader(f))


def write(table, out, drop="second", quiet=False):
    """Only rows of the two regions go: in the table of S19 calls of other seas can have the same number."""
    gone = {("HEL" if r["region"] == "HEL" else "BAL", r[drop if drop != "sure" else "second"]) for r in listed() if drop != "sure" or r["kind"] == "sure"}
    lines = Path(table).read_bytes().splitlines(keepends=True)
    head = [h.lower() for h in next(csv.reader([lines[0].decode("utf-8-sig")]))]
    number, region = head.index("codanum"), head.index("loc" if "loc" in head else "recloc")
    cells = [next(csv.reader([x.decode("utf-8")])) for x in lines[1:]]
    kept = [lines[0]] + [x for x, c in zip(lines[1:], cells) if (c[region], c[number]) not in gone]
    Path(out).write_bytes(b"".join(kept))
    if not quiet:
        print(len(lines) - len(kept), "rows left out of", len(lines) - 1)


if __name__ == "__main__":
    words = sys.argv[1:]
    drop = words[words.index("--drop") + 1] if "--drop" in words[:-1] else "second"
    words = [w for w in words if w not in ("--drop", drop)]
    if words[:1] == ["find"] and len(words) == 2:
        find(words[1])
    elif words[:1] == ["write"] and len(words) == 3 and drop in ("second", "sure", "first", "sham1", "sham2", "sham3"):
        write(words[1], words[2], drop)
    else:
        sys.exit(__doc__ if words != ["--help"] else print(__doc__))
