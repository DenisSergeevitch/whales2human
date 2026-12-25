"""Two frozen extensions. Run from this checkout with -I."""
import csv
import hashlib
import runpy
import sys
from collections import Counter, defaultdict
from decimal import Decimal as D
from pathlib import Path
from statistics import mean

base = runpy.run_path(str(Path(__file__).with_name("score.py")))
SHA19 = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
details = "--details" in sys.argv


def transfer(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA19:
        raise ValueError("S19A version mismatch")
    groups = defaultdict(list)
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for line, r in enumerate(csv.DictReader(stream), 2):
            if r["Tag"] != "sw103a":
                continue
            role = int(r["Whale"])
            assert D(r["Focal"]) == int(role == 1)
            assert r["Date"] == "12-04-2016" and r["REC"].startswith("sw103a")
            groups[r["REC"]].append(base["Row"](D(r["TsTo"])*1000, line, role,
                                               D(r["ICI1"])*1000))
    assert len(groups) == 14 and sum(map(len, groups.values())) == 134
    return groups


def segments(rows, counts):
    # A crossing a boundary cannot be issued, but its onset still matters
    # for overlap/order checks of earlier decisions. Filter after collect.
    cuts = sorted({r.t for r in rows if r.gap <= 0})
    counts["at_boundary"] += sum(r.role == 2 and r.t in cuts for r in rows)
    for lo, hi in zip([D("-Infinity")]+cuts, cuts+[D("Infinity")]):
        yield [r for r in rows if lo < r.t < hi], hi


def panel(groups, split=False):
    counts = Counter()
    records = {}
    for rec, rows in sorted(groups.items()):
        invalid = any(r.gap <= 0 for r in rows)
        chunks = segments(rows, counts) if split else [(rows, D("Infinity"))]
        for chunk, stop in chunks:
            crossing = [r for r in chunk if r.role == 2 and r.t+r.gap >= stop]
            # Such a cue has no target in the chunk. Recount the gate for
            # diagnostics only, keeping its start available as context.
            for a in crossing:
                past = base["issue"](chunk, a)
                counts[past if isinstance(past, str) else "missing"] -= 1
                counts["crossing"] += 1
            cases = base["collect"](chunk, counts)
            for case, other in zip(cases, cases[1:]+cases[:1]):
                assert case.a.t+case.a.gap < stop
                y, pred, err = base["evaluate"](case, other.a)
                key = case.a.line
                assert key not in records
                records[key] = (rec[:6], int(invalid), *(r.line for r in case),
                                other.a.line, y, *pred, *err)
    assert sum(counts.values()) == sum(r.role == 2 for g in groups.values() for r in g)
    assert len(records) == counts["scored"] == len({v[6] for v in records.values()})
    if not details:
        print(dict(counts))
    return records


def report(label, records):
    if details:
        return
    dates = defaultdict(list)
    for row in records.values():
        dates[row[0]].append(row[-4:])
    print(label, len(records), "H C F R", "movable",
          sum(r[5] != r[7] for r in records.values()))
    if not dates:
        print("unavailable")
        return
    scores = {}
    for tag, rows in sorted(dates.items()):
        scores[tag] = list(map(mean, zip(*rows)))
        print(tag, len(rows), base["fmt"](scores[tag]))
    h, c, f, r = map(mean, zip(*scores.values()))
    print("mean", base["fmt"]([h, c, f, r]), "gains", base["fmt"]([h-f, c-f]))
    if label == "combined":
        gains = []
        for tag in scores:
            a, b, z, _ = map(mean, zip(*(v for k, v in scores.items() if k != tag)))
            gains.extend([a-z, b-z])
            print("omit", tag, base["fmt"]([a-z, b-z]))
        print("inconclusive" if len(records) < 30 or len(scores) < 4 or
              not any(v[1] for v in records.values()) else
              "retire" if min(h-f, c-f) < 1 else
              "candidate" if f < r and min(gains) > 0 else "inconclusive")
    if label == "transfer":
        print("descriptive", "met" if min(h-f, c-f) >= 1 and f < r else "missed",
              "replication inconclusive")


groups = base["read"](Path(sys.argv[1]))
original = panel(groups)
expanded = panel(groups, True)
assert original == {k: v for k, v in expanded.items() if not v[1]}
report("added", {k: v for k, v in expanded.items() if v[1]})
report("combined", expanded)
external = panel(transfer(Path(sys.argv[2])))
report("transfer", external)
if details:
    writer = csv.writer(sys.stdout)
    writer.writerow("tag added b0 b1 prev a target rotated Y H C F R eH eC eF eR".split())
    writer.writerows(expanded.values())
    writer.writerows(external.values())
