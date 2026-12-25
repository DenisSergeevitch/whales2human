"""Read private T-789 windows and check the longest pooled gap using rational arithmetic."""
import csv
import sys
from collections import defaultdict
from fractions import Fraction as Q
from itertools import pairwise, accumulate
from pathlib import Path
from statistics import mean


def parse(path):
    with open(path) as src:
        for row in csv.DictReader(src, delimiter="\t"):
            if "focal_samples" in row:
                day, rec = row["clip"][:5], row["clip"]
                fields = ("focal_samples", "remote_samples")
                scale = 60
            else:
                if Q(row["phase"]):
                    continue
                day, rec = row["date"], row["rec"]
                fields = ("x", "y")
                scale = 10_000
            x, y = [tuple(map(int, row[k].split(","))) for k in fields]
            if x[0] < y[-1] and y[0] < x[-1]:
                yield day, rec, x, y, scale


def largest(x, y, z):
    span = z[-1]-z[0]
    alpha = y[-1]-y[0]
    ticks = [v*span for v in x] + [y[0]*span+(v-z[0])*alpha for v in z]
    return Q(max(b-a for a,b in pairwise(sorted(ticks))), span)


def evaluate(windows, same=True):
    by_unit = defaultdict(list)
    pairs = 0
    for day, rec, x, y, scale in windows:
        null = [largest(x,y,z) for d,r,_,z,_ in windows
                if len(y) == len(z) and ((day == d and rec != r) if same else day != d)]
        if null:
            pairs += len(null)
            by_unit[day,rec].append((largest(x,y,y)/scale, mean(null)/scale))
    by_date = defaultdict(list)
    for (day, rec), vals in by_unit.items():
        by_date[day].append(tuple(map(mean, zip(*vals))))
    means = [tuple(map(mean, zip(*v))) for v in by_date.values()]
    observed, expected = map(mean, zip(*means))
    delete = [float(mean(b-a for j,(a,b) in enumerate(means) if j != i)) for i in range(len(means))]
    print("same" if same else "other", "eligible, used, units, dates, donor links",
          len(windows), sum(map(len,by_unit.values())),len(by_unit),len(by_date),pairs)
    print("observed, donor ms, gain, leave one score date out gain range",
          float(observed),float(expected),float(expected-observed),min(delete),max(delete))


def export(retag, path):
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import quietjoin_transfer as t
    tags = t.read(Path(retag))
    calls = {c.row: c for rows in tags.values() for c in rows}
    windows, _ = t.grid(*t.prepare(tags))
    with open(path, "x", newline="") as dest:
        out = csv.writer(dest, delimiter="\t")
        out.writerow(("phase", "date", "rec", "x", "y"))
        for w in windows:
            if not w.overlap:
                continue
            marks = []
            for i in w.rows:
                c = calls[i]
                u = [v-w.left for v in accumulate(c.steps, initial=c.start)
                     if w.left <= v < w.left+t.WIDTH]
                marks.append(u)
            assert tuple(map(len, marks)) == w.sizes
            out.writerow([0, w.day, w.rec, *[",".join(map(str,m)) for m in marks]])


if __name__ == "__main__":
    retag, output, may = sys.argv[1:]
    export(retag, output)
    for source in (output, may):
        rows = list(parse(source))
        evaluate(rows)
        evaluate(rows,False)
