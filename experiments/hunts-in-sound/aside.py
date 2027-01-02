"""The numbers in plan.md that count.py does not print: from the lists of the tags and from the practice.

python3 aside.py CLALL.txt SHEET2,SHEET3 S01.csv S02.csv PROCESSES practice.csv fading.csv drop.csv > aside.txt

The last three are practice tables of lay.py, the commands stand in plan.md. The other files are those of lay.py and count.py."""
import contextlib
import csv
import io
import sys
from collections import Counter, defaultdict
from multiprocessing import Pool

import numpy as np

import lay

count = lay.module("count_here", lay.HERE / "count.py")              # by its place, because own-clicks has a count.py, too
TESTS = 400                                                          # made-up tests from each practice table


def shares(name, rows, theirs):
    """How often W01 is right in rows from the tags, by the program of T-3316."""
    sure, by = [(tag, r.word == "right") for tag, g in rows if (r := theirs.read(tag, 1000 * g)) and r.word in ("right", "wrong")], defaultdict(list)
    for tag, right in sure:
        by[tag].append(right)
    n = sum(right for _, right in sure)
    print(f"{name}: W01 is right in {n} of {len(sure)}, {n / len(sure):.0%}; every tag alike {np.mean([np.mean(v) for v in by.values()]):.0%} ({len(by)} tags)")


def after_the_gap(sheets):
    """How much louder or fainter the next clicks, three at most, are than the nine before them, the last of which ends the wide gap."""
    out = []
    for t, db in lay.loud_rows(sheets):
        _, k, _ = lay.words.forecast(t)
        if k is not None and len(t) > k + 1:
            out.append(np.nanmedian(db[k + 1:k + 4]) - np.nanmedian(db[k - 8:k + 1]))
    return np.array(out)


def start(table, s01, s02):
    global READ, BESIDE
    READ, BESIDE = defaultdict(list), count.beside_them(s01, s02)
    for r in csv.DictReader(open(table)):
        READ[int(r["row"])].append(r)


def made_up_test(number):
    """The test lays every row twice again. Here each laying gets one of the two practice readings of the same row, drawn by lot. Then question 1 is asked as in count.py."""
    g = np.random.default_rng([1227, number])
    drawn = [READ[row][g.integers(len(READ[row]))] for row in sorted(READ) for _ in range(2)]
    with contextlib.redirect_stdout(io.StringIO()):
        return count.same_moment([r for r in drawn if r["counted"] != "0" and r["word"] in ("right", "wrong")], *BESIDE)[0]


if __name__ == "__main__":
    clicks, sheets, s01, s02, processes, *tables = sys.argv[1:]
    theirs = count.module("rows", lay.HERE.parent / "hunting-rows" / "rows.py")
    chosen = {tag for tag, _, _ in lay.hunts(clicks)}
    shares("Rows of T-3316, whole", [(tag, g / 1000) for tag, g, depth in theirs.tagged(clicks) if depth >= 100 and tag in chosen and theirs.opening(g) is not None], theirs)
    shares("Rows of T-3316, as we lay them", [(tag, g) for tag, g, _ in lay.hunts(clicks)], theirs)
    x = after_the_gap(sheets.split(","))
    print(f"S243C, the clicks after the one that ends the wide gap against the nine before them: louder in {np.mean(x > 0):.0%} of {len(x)} rows, 10 dB fainter or more in {np.mean(x <= -10):.0%}")
    for table in tables:
        with Pool(int(processes), start, (table, s01, s02)) as pool:
            answers = Counter(pool.map(made_up_test, range(TESTS), chunksize=2))
        print(f"{TESTS} made-up tests from {table.split('/')[-1]}: " + ", ".join(f"{a} {n}" for a, n in answers.most_common()))
