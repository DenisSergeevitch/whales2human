"""Recount the CCES level test from derived timings. Pass D to regenerate the CSV."""
import csv
import hashlib
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean, median
import sys

HERE = Path(__file__).resolve().parent
TABLE = HERE / "beam-trials.csv"
PINS = HERE / "beam-cces.sha256"
FS = 96000


def export(folder):
    import numpy as np
    out = csv.writer(sys.stdout, lineterminator="\n")
    out.writerow("file status a1 a2 a3 a4 b1 b2 b3 b4 hit peak_a1 peak_a2 peak_b1 peak_b2 rise1_db rise2_db".split())
    active = None
    for line in (folder / "cces.log").read_text().splitlines():
        p = line.split()
        if p[0] != "trial" or p[2] != "1":
            continue
        if p[1] != active:
            active = p[1]
            with np.load(folder / (active + ".npz")) as data:
                assert int(data["fs"]) == FS
                levels = {int(r[0]): r[3:5] for r in data["pulses"]}
        a = [levels[int(i)] for i in p[7:11]]
        rises = a[-1] - np.median(a[:3], axis=0)
        assert int(np.all(rises >= 6)) == int(p[4])
        peaks = [round(float(x) * FS / 1000) for x in p[16:20]]
        out.writerow([active, p[3], *p[7:16], *peaks, *(f"{x:.8f}" for x in rises)])


def recount():
    for line in (HERE / "beam-review.sha256").read_text().splitlines():
        digest, name = line.split()
        if hashlib.sha256((HERE / name).read_bytes()).hexdigest() != digest:
            raise ValueError(name)
    files = {Path(row.split()[1]).stem for row in PINS.read_text().splitlines()}
    daily, counts, seen = defaultdict(list), Counter(), set()
    with TABLE.open() as stream:
        for r in csv.DictReader(stream):
            a, b = ([int(r[k+str(i)]) for i in range(1, 5)] for k in "ab")
            key = r["file"], b[3]
            assert key not in seen and key[0] in files
            seen.add(key)
            x, y, u, v = (int(r["peak_"+i]) for i in ("a1", "a2", "b1", "b2"))
            assert max(abs(x-y), abs(u-v)) <= 19 and min(abs(x-u), abs(y-v)) >= 48
            warn = min(float(r["rise1_db"]), float(r["rise2_db"])) >= 6
            counts[r["status"]] += 1
            if r["status"] != "scored":
                continue
            actual = int(r["hit"]) - b[3]
            assert .05*FS < actual <= 1.5*FS
            last = b[3] - b[2]
            shared = last + sum(h[2] - 2*h[1] + h[0] for h in (a, b))/8
            rule = shared - (.02*last if warn else 0)
            losses = [abs(actual-p)*1000/FS for p in (last, shared, rule)]
            daily[key[0][10:18]].append((int(warn), int(losses[2] < losses[1]), *losses))
    print("screened", dict(counts))
    print("date n warned helped Last Shared Shorten (ms)")
    dates = []
    for day, rows in sorted(daily.items()):
        warn, helped, *errors = zip(*rows)
        dates.append(tuple(map(mean, errors)))
        print(day, len(rows), sum(warn), sum(helped), *(round(x, 6) for x in dates[-1]))
    totals = [sum(x[i] for rows in daily.values() for x in rows) for i in (0, 1)]
    print("all", counts["scored"], *totals, *(round(mean(x), 6) for x in zip(*dates)))


if __name__ == "__main__":
    if len(sys.argv) == 1:
        recount()
    else:
        export(Path(sys.argv[1]))
