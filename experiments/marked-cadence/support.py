"""Post hoc clocks, coverage and examples on the unchanged case CSVs."""
import argparse
import csv
import math
import sys
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean

sys.path.insert(0, str(Path(__file__).resolve().parent))
import events
from inputs import DEV, LATER


def read(path):
    with path.open(newline="") as f:
        return list(csv.DictReader(f))


def report(root, path, parent):
    rows = read(path)
    panel = DEV if rows[0]["tag"] in DEV else LATER
    data = events.read(root, panel)
    if parent:
        prior = {(r["u"], r["v"], r["return"]) for r in read(parent)}
        print("same parent triplets", sum((r["u"], r["v"], r["w"]) in prior for r in rows))
    bracketed = defaultdict(list)
    counts = Counter()
    for tag, cs in data.items():
        first, last = math.floor(cs[0].time), math.ceil(cs[-1].time)
        if tag not in panel:
            print("audit only", tag, len(cs), first, last)
            continue
        tr = events.load_track(root, tag)
        disputed, _, _ = events.audit(tag, data)
        own = [c.time for c in cs if c.role == 1 and c.line not in disputed]
        by_id = {c.line: c.time for c in cs}
        for row in rows:
            if row["tag"] != tag:
                continue
            u, v, w = [by_id[int(row[k])] for k in ("u", "v", "w")]
            before, near = tr.target(w-4), tr.target(w-2)
            counts[row["beat"], bool(near < before)] += 1
            if own and own[0] < w and w+4 < own[-1]:
                bracketed[tag].append(float(row["gain"]))
            if int(row["w"]) in (904, 2970, 3190, 3485, 3716, 3720):
                rates = [before, near, *[float(row[k]) for k in ("context", "updated", "y")]]
                print("case", row["w"], v-u, w-v, *(f"{math.expm1(r):.3f}" for r in rates))
        print(tag, len(cs), first, last, "sensor through", (len(tr.data)-1)/float(tr.fs),
              "bracketed", len(bracketed[tag]))
    print("beat, already slowing", dict(counts))
    print("bracketed", sum(map(len, bracketed.values())), "gain",
          f"{mean(mean(v) for v in bracketed.values() if v):+.9f}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("details", type=Path)
    parser.add_argument("--parent", type=Path)
    args = parser.parse_args()
    report(args.root, args.details, args.parent)
