"""Same donor at several hosts. Aggregate reports only."""
import sys
import csv
import gzip
from collections import defaultdict
from decimal import Decimal as D
from itertools import permutations
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from score import read, HASHES, LEVELS, Test, curve  # noqa: E402


def attach(root, half, cases):
    by_host = {c.recording: c for c in cases}
    assigned = defaultdict(set)
    with gzip.open(Path(root)/half/"planted.csv.gz", "rt") as f:
        for r in csv.DictReader(f):
            h = r["recording"]
            index = LEVELS.index(r["level"])
            assert by_host[h].tests[index] == Test(D(r["score"]), D(r["off"]))
            assigned[h].add(r["donor"])
    assert len(by_host) == len(assigned) and all(len(s)==1 for s in assigned.values())
    return [(next(iter(assigned[h])), c) for h, c in by_host.items()]


def mismatch(row, first):
    return sum((row[0] or j>=first) != row[j] for j in (1,2,3))


def coarsen(sample):
    groups = defaultdict(list)
    for key, c in sample:
        groups[key].append(c)
    return groups.values()


def loss(sample):
    costly, hosts, wrong = 0, 0, 0
    for g in coarsen(sample):
        responses = [c.pattern() for c in g]
        opts = [[mismatch(r, t) for r in responses] for t in range(1, 5)]
        costly += min(map(sum, opts))
        hosts += min(sum(z>0 for z in v) for v in opts)
        wrong += min(sum(r[2] != decision for r in responses if not r[0])
                     for decision in (0, 1))
    return min(curve([c for _, c in sample])), costly, hosts, wrong


def describe(pair, distinct_dates=False):
    kept = [(c, d) for c, d in permutations(pair, 2)
            if not distinct_dates or c.recording[:8] != d.recording[:8]]
    out = []
    for i, j in ((1, 1), (2, 2), (3, 3), (1, 2), (2, 3), (1, 3)):
        out.append(any(a.tests[i].hit() and not b.tests[j].hit() for a, b in kept))
        out.append(any(a.tests[i].strong_loss(b.tests[j]) for a, b in kept))
    return tuple(out)


def report(sample):
    negative = [(key, c) for key, c in sample if not c.tests[0].hit()]
    for label, subset in (("all", sample), ("unplanted negatives", negative)):
        groups = list(coarsen(subset))
        repeated = [g for g in groups if len(g)>1]
        print(label, "donors / hosts / reused donors / hosts of reused donors",
              len(groups), len(subset), len(repeated), sum(map(len, repeated)))
    for across in (False, True):
        comparable = [g for g in repeated if not across
                      or len({c.recording[:8] for c in g})>1]
        stats = [describe(g, across) for g in comparable]
        print("distinct dates" if across else "all pairs",
              len(comparable), "eligible keys", *(map(sum, zip(*stats)) if stats else [0]*12))
    print("min losses: host-level fit, donor-level fit, whole hosts, middle-level answers",
          *loss(sample))
    days = sorted(set.union(*(c.dates() for _, c in sample)))
    dropped = [loss([(k, c) for k, c in sample if day not in c.dates()]) for day in days]
    print("drop any date in either role", *(f"{min(x)}..{max(x)}" for x in zip(*dropped)))


if __name__ == "__main__":
    print("Supplement. Eligible donors and counts for 11 22 33 12 23 13, usual/strict for each.")
    for (name, hashes), root in zip(HASHES.items(), sys.argv[1:], strict=True):
        halves = {h: attach(root, h, rows) for h, rows in read(root, hashes).items()}
        assert not set(k for k, _ in halves["odd"]) & set(k for k, _ in halves["even"])
        halves["all"] = halves["odd"] + halves["even"]
        for part, hosts in halves.items():
            print(name, part)
            report(hosts)
