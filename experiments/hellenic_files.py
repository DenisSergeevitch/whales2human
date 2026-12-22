"""T-855. Two-file reference draws in S782M (Python 3.11+)."""
import csv
import hashlib
import random
import sys
from collections import Counter, defaultdict
from datetime import date
from math import comb
from pathlib import Path
from statistics import fmean

SHA = "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71"


def load(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA:
        raise ValueError("Use S782M analyzed codas")
    groups = defaultdict(list)
    seen, files = set(), {}
    with path.open(newline="", encoding="utf-8-sig") as stream:
        for row in csv.DictReader(stream):
            key = row["codanum"]
            assert key and key not in seen
            seen.add(key)
            if row["loc"] != "HEL" or not row["socunit"]:
                continue
            n = int(row["nclicks"])
            if row["codatype"] in ("", "NA") or any(
                    float(row[f"ICI{i}"]) <= 0 for i in range(1, n)):
                continue
            d = date(*(int(row[f]) for f in ("year", "month", "day")))
            rec = row["loc"], row["grpvar"], row["file"]
            unit = row["socunit"]
            assert files.setdefault(rec, (unit, d)) == (unit, d)
            groups[unit, d].append((rec, n, row["codatype"]))
    print("rows, used, files, unit-days", len(seen), sum(map(len, groups.values())),
          len(files), len(groups))
    return groups


def allocate(rows, rng=None, fixed=True):
    blocks = defaultdict(list)
    for f, n, label in rows:
        blocks[n if fixed else 0].append((f, label))
    files = defaultdict(Counter)
    for block in blocks.values():
        labels = [t for _, t in block]
        if rng:
            rng.shuffle(labels)
        for (f, _), label in zip(block, labels):
            files[f][label] += 1
    return [c for c in files.values() if c.total() >= 5]


def miss(c, label, n=5):
    return comb(c.total()-c[label], n) / comb(c.total(), n)


def whole(a, b, target):
    across = within = 0.
    for t, count in target.items():
        w = count/target.total()
        across += w*(1-miss(a, t)*miss(b, t))
        within += w*(1-miss(b, t, 10))
    return across, within


def paired(old, recent, target):
    # Average over ordered pairs of distinct recent files via a sum of products.
    across = within = 0.
    n = len(recent)
    for t, count in target.items():
        w = count/target.total()
        x = fmean(miss(c, t) for c in old)
        y = [miss(c, t) for c in recent]
        across += w*(1-x*fmean(y))
        within += w*(1-(sum(y)**2-sum(v*v for v in y))/(n*(n-1)))
    return across, within


def average(rows):
    dates = defaultdict(list)
    for (_, day, _, _), values in rows.items():
        dates[day].append(values)
    means = [list(map(fmean, zip(*v))) for v in dates.values()]
    return tuple(map(fmean, zip(*means)))


def display(name, rows):
    if rows:
        x, y = average(rows)
        print(name, len(rows), len({k[1] for k in rows}),
              *(round(z*100, 6) for z in (x, y, x-y)))
    else:
        print(name, "no cases")


def shuffle(groups, targets, keep_count):
    rng = random.Random(845848)
    donors = sorted({(u, d) for u, _, a, b in targets for d in (a, b)})
    for _ in range(4999):
        refs = {k: allocate(groups[k], rng, keep_count) for k in donors}
        yield average({(u, d, a, b): paired(refs[u, a], refs[u, b], t)
                       for (u, d, a, b), t in targets.items()})


def run(groups):
    history = defaultdict(list)
    by_file = {k: allocate(rows) for k, rows in groups.items()}
    by_day = {k: Counter(t for _, _, t in rows) for k, rows in groups.items()}
    full, matched, targets = {}, {}, {}
    print("unit target older recent target_n old_files recent_files",
          "day_split day_latest file_across file_within")
    for (u, d), t in sorted(by_day.items()):
        if len(history[u]) >= 2:
            a, b = history[u][-2:]
            k = u, d, a, b
            x, y = by_file[u, a], by_file[u, b]
            full[k] = whole(by_day[u, a], by_day[u, b], t)
            if x and len(y) >= 2:
                targets[k] = t
                matched[k] = paired(x, y, t)
            print(*k, t.total(), len(x), len(y), *full[k], *matched.get(k, ()))
        if t.total() >= 10:
            history[u].append(d)
    print("target counts", sum(by_day[k[:2]].total() for k in full),
          sum(t.total() for t in targets.values()))
    display("whole", full)
    display("whole on matched", {k: full[k] for k in matched})
    display("whole on excluded", {k: v for k, v in full.items() if k not in matched})
    display("two files", matched)
    for u in sorted({k[0] for k in matched}):
        display("omit "+u, {k: v for k, v in matched.items() if k[0] != u})
    for y in sorted({d.year for k in matched for d in k[1:]}):
        display("omit "+str(y), {k: v for k, v in matched.items()
                                if y not in {d.year for d in k[1:]}})
    display("omit both", {k: v for k, v in matched.items()
                          if k[0] not in ("Bestend", "Chromo")})
    x, y = average(matched)
    for keep in (True, False):
        draws = list(shuffle(groups, targets, keep))
        diff = sorted(a-b for a, b in draws)
        print("fixed lengths", keep, "means", *map(fmean, zip(*draws)),
              "delta interval", diff[124], diff[4874],
              "tails", (1+sum(s <= x-y+1e-12 for s in diff))/5000,
              (1+sum(s >= x-y-1e-12 for s in diff))/5000)


if __name__ == "__main__":
    run(load(Path(sys.argv[1])))
