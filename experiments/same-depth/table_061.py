"""The pair 061b/c of 2 March 2015 without the 31 MB file, asked for in review of #1528.

table_061.py S06 > dives-061.csv          writes the table
table_061.py --check dives-061.csv        the pair's score from the table alone, plain Python
"""
import csv
import math
import sys

PAIR = ("sw15_061b", "sw15_061c")


def write(folder):
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import same_depth as s
    tags = s.load(folder)
    out = csv.writer(sys.stdout, lineterminator="\n")
    out.writerow(["tag", "dive", "start_s", "end_s", "hunting_depth_m"])
    for t in PAIR:
        for n, (a, b, z) in enumerate(tags[t], 1):
            out.writerow([t, n, f"{a:.1f}", f"{b:.1f}", f"{z:.2f}"])


def check(path):
    d = {t: [] for t in PAIR}
    for r in csv.DictReader(open(path)):
        d[r["tag"]].append((float(r["start_s"]), float(r["end_s"]), math.log(float(r["hunting_depth_m"]))))
    u, v = (d[t] for t in PAIR)
    o = lambda a, b: (min(a[1], b[1]) - max(a[0], b[0])) / min(a[1] - a[0], b[1] - b[0])
    got = []
    for i, a in enumerate(u):
        j = max(range(len(v)), key=lambda k: o(a, v[k]))
        if o(a, v[j]) < .5 or max(range(len(u)), key=lambda k: o(u[k], v[j])) != i:
            continue
        far = [abs(a[2] - v[k][2]) for k in (j - 1, j + 1) if 0 <= k < len(v)] + [abs(u[k][2] - v[j][2]) for k in (i - 1, i + 1) if 0 <= k < len(u)]
        got.append(abs(a[2] - v[j][2]) - sum(far) / len(far))
    print(f"{len(got)} cases, now less beside {sum(got) / len(got):+.3f} log units")


if __name__ == "__main__":
    check(sys.argv[2]) if sys.argv[1] == "--check" else write(sys.argv[1])
