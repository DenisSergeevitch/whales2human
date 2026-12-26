#!/usr/bin/env python3
"""Which files that T-1545 keeps closed lie near recordings in which this study compared two whales?

  reserve.py [--hours 48]

Reads results/recordings.csv.gz and T-1545's list, experiments/adeon-coupling-files.csv. Nothing is downloaded and no
click of a closed file is read. Made after the score.
"""
import argparse, collections, csv, datetime, gzip, pathlib, re

HERE = pathlib.Path(__file__).resolve().parent
PLACE = {("BLE", "3"): "BLE2018-384", ("BLE", "4"): "BLE2019-705"}          # T-1545's numbers of the deployments


def when(name): return datetime.datetime.strptime(name, "%Y%m%dT%H%M%SZ")


def push(rows):
    """Squared push at the real moment less the one of all slides together, as in encounters.csv."""
    a, b = [sum(r[2] for r in rows if (r[1] == 0) == real) for real in (True, False)], [sum(r[3] for r in rows if (r[1] == 0) == real) for real in (True, False)]
    return a[0] / b[0] - a[1] / b[1]


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument("--hours", type=float, default=48); a = p.parse_args()
    held = [(PLACE.get((r["site"], r["dep"])), re.search(r"\d{8}T\d{6}Z", r["path"])[0]) for r in csv.DictReader(open(HERE.parent / "adeon-coupling-files.csv")) if r["split"] == "held"]
    with gzip.open(HERE / "results" / "recordings.csv.gz", "rt") as f: rows = [((r["recorder"], r["recording"]), float(r["slide"]), float(r["score"]), float(r["weight"])) for r in csv.DictReader(f) if r["pairs"] == "all"]
    ours = sorted({r[0] for r in rows}); here = [h for h in held if h[0]]
    print(f"{len(held)} closed files, {len(here)} of them at Blake Escarpment. We compared two whales in {len(ours)} recordings, {len(set(here) & set(ours))} of them closed")
    days, near = collections.defaultdict(list), set()
    for place, name in here:                                                # the same whales may be heard at both recorders, so ours count whatever the recorder
        gap = {o: abs((when(name) - when(o[1])).total_seconds()) / 3600 for o in ours}; close = {o for o, h in gap.items() if h <= a.hours}; near |= close
        if close: days[place, name[:8]].append(min(gap.values()))
    for (place, day), gaps in sorted(days.items(), key=lambda d: d[0][1]): print(f"{place} {day[:4]}-{day[4:6]}-{day[6:]}: {len(gaps)} closed file{'s' if len(gaps) > 1 else ''}, the nearest {min(gaps) * 60:.0f} minutes from one of ours")
    print(f"within {a.hours:g} hours: {sum(map(len, days.values()))} closed files on {len(days)} days, beside {len(near)} recordings of ours: {', '.join(sorted(o[1] for o in near))}")
    rest = [r for r in rows if r[0] not in near]; weight = lambda q: sum(r[3] for r in q if r[1] == 0)
    print(f"these carry {1 - weight(rest) / weight(rows):.1%} of our weight; squared push {push(rows):+.3f} ms2, without them {push(rest):+.3f}")


if __name__ == "__main__": main()
