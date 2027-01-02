"""The ladders of Rf, read once more by a few lines of other code.

By the supervisor of the run, without table.py and without trusting the LADDER lines of the
program. It reads the CELL headers and the Rf lines of sizes.txt, and rebuilds for each world
and silence: the nominal share at .05 at sizes 7, 10, 14, 20 and 29, whether Rf is usable
there (the lower 95% Wilson limit of its null at or under 5%, by its own Wilson formula),
whether the size is enough (usable and at least 800 of 1,000), whether the counts are in order
(none lower than the one before), and the smallest size that is enough. "Agrees" means every
one of those equals what the LADDER line of the program printed: each count, each usable and
enough word, the order word and the smallest size. It also says whether the 95% Wilson
intervals of the shares at 29 and 29r overlap.

    python3 -I -B experiments/tag-bench-sizes/reread.py experiments/tag-bench-sizes/sizes.txt | diff experiments/tag-bench-sizes/reread.txt -
"""
import math
import re
import sys


def wilson(k, n, z=1.96):
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return c - h, c + h


cells, ladders, cur = {}, {}, None
for line in open(sys.argv[1]):
    m = re.match(r"CELL world=(\S+) size=(\S+) gap=none how=silence share=(\S+) ", line)
    if m:
        cur = m.groups()
        continue
    m = re.match(r"Rf null (\d+)/2000 .*? nominal05 (\d+)/1000 ", line)
    if m and cur:
        cells[cur] = (int(m.group(1)), int(m.group(2)))
    m = re.match(r"LADDER world=(\S+) share=(\S+) Rf (.*) order=(\S+) smallest=(\S+)$", line.rstrip("\n"))
    if m:
        steps = re.findall(r"(\d+)=(\d+)/1000 (usable|not-usable) (enough|not-enough)", m.group(3))
        if " ".join(f"{s}={k}/1000 {u} {e}" for s, k, u, e in steps) != m.group(3):
            raise SystemExit("a LADDER line has a part this reader does not know: " + line)
        ladders[(m.group(1), m.group(2))] = (steps, m.group(4), m.group(5))
SIZES = ("7", "10", "14", "20", "29")
for share in ("0.1", "0.2", "0.5"):
    for world in ("W0", "W1"):
        shown, rebuilt, smallest, last, in_order = [], [], None, None, True
        for size in SIZES:
            null, found = cells[(world, size, share)]
            usable = wilson(null, 2000)[0] <= 0.05
            enough = usable and found >= 800
            if enough and smallest is None:
                smallest = size
            if last is not None and found < last:
                in_order = False
            last = found
            shown.append(f"{size}={found}/1000{'' if usable else ' not-usable'}{' enough' if enough else ''}")
            rebuilt.append((size, str(found), "usable" if usable else "not-usable", "enough" if enough else "not-enough"))
        same = ladders[(world, share)] == (rebuilt, "in" if in_order else "out", smallest or "not-by-29")
        a, b = cells[(world, "29", share)][1], cells[(world, "29r", share)][1]
        ia, ib = wilson(a, 1000), wilson(b, 1000)
        overlap = ia[0] <= ib[1] and ib[0] <= ia[1]
        print(f"{world} share {share}: {' '.join(shown)} | smallest {smallest or 'not by 29'} | program's ladder {'agrees' if same else 'DIFFERS'} | 29 {a}/1000, 29r {b}/1000, intervals {'overlap' if overlap else 'apart'}")
