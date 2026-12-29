"""Post hoc. Check long first gaps, direct comparisons and the choice of host."""
import csv
from pathlib import Path
import sys

folder = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent
with (folder / "dates.csv").open() as f:
    dates = {r["week"]: r for r in csv.DictReader(f)}
with (folder / "trials.csv").open() as f:
    trials = list(csv.DictReader(f))
long_gap = set()
for w, d in dates.items():
    x = [int(pair.split("/")[0]) for pair in d["series"].split()]
    if x[1] - x[0] >= 9*16000:
        long_gap.add(w)


def report(excluded):
    print("Omit in both roles", sorted(excluded))
    ds = [v for k, v in dates.items() if k not in excluded]
    actual = [sum(int(d[k]) for d in ds) for k in ("pre", "post")]
    print("Actual", *actual, "%.2f%%" % (100*actual[1]/actual[0]-100))
    for ms in ("90", "400"):
        for kind in ("slow", "prior"):
            rows = [r for r in trials if r["ms"] == ms and r["kind"] == kind
                    and r["host"] not in excluded and r["donor"] not in excluded]

            def n(k):
                return sum(int(r[k]) for r in rows)

            print(ms, kind, "rescued", n("rescued"), "/", n("far"),
                  "hosts", len({r["host"] for r in rows if int(r["rescued"])}),
                  "net %+.3f%%" % (100*(n("new")-n("lost")) / n("clean")),
                  "pre", n("pre"), "clean", n("clean"),
                  "change %.2f%%" % (100*n("clean")/n("pre")-100))


report(set())
report(long_gap)
