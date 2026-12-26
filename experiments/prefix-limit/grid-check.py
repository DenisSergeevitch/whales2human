"""All-phase check by key, including every deletion. No incremental voting."""
import csv
import hashlib
from collections import Counter, defaultdict
from decimal import Decimal
from pathlib import Path
from sys import argv

R = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
D = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
P = "61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b"
H = Decimal(".01")


def read(path, digest):
    assert hashlib.sha256(Path(path).read_bytes()).hexdigest() == digest
    with open(path, newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def encounter(raw):
    day, m, y = raw.replace("מרץ", "03").replace("מאי", "05").split("-")
    key = "-".join((y,m,day))
    return "2015-03-31" if key == "2015-04-01" else key


def records(original, omitted, source):
    for line, row in enumerate(original, 2):
        n = int(row["nClicks"])
        if line in omitted or n < 5:
            continue
        gaps = [Decimal(row[f"ICI{k}"] or 0) for k in range(1,min(6,n))]
        if min(gaps) <= 0:
            continue
        group = encounter(row["Date"]) if source == "R" else "unused"
        yield group, int(n > 5), Decimal(row["TsTo"]), gaps[:4]


def spans(rows, use_clock):
    # Each sequence contributes half-open phase intervals to observed keys.
    keys = defaultdict(list)
    cuts = {Decimal(0)}
    for date, label, time, gaps in rows:
        t = [time if use_clock else Decimal(0)]
        for gap in gaps:
            t.append(t[-1] + gap)
        phases = sorted({(H - x % H) % H for x in t} | {Decimal(0)})
        cuts.update(phases)
        for a,b in zip(phases, phases[1:] + [H]):
            bins = [(v+a)//H for v in t]
            key = tuple(int(v-u) for u,v in zip(bins,bins[1:]))
            keys[key].append((date, label, a, b))
    return sorted(cuts), [v for v in keys.values() if len({x[1] for x in v}) == 2]


def recount(keys, cuts, omit):
    # A single key contributes min(class counts) on any interval.
    changes = Counter()
    for entries in keys:
        limits = sorted({u for _,_,a,b in entries for u in (a,b)})
        for p,q in zip(limits,limits[1:]):
            votes = [0,0]
            for d,k,a,b in entries:
                if d != omit and a <= p < b:
                    votes[k] += 1
            change = min(votes)
            changes[p] += change
            changes[q] -= change
    score = 0
    points = []
    for cut in cuts:
        score += changes[cut]
        points.append(score)
    return points


def verify(rows, tag, original, omit):
    from runpy import run_path
    score = run_path(str(Path(__file__).with_name("grid.py")))
    base = score["base"]
    lookup = dict(enumerate(original, 2))
    e, l, _, _ = base["roster"](lookup, omit)
    labels = {i:int(i in l) for i in e|l}
    tested = 0
    for use_clock in (True, False):
        cuts, keys = spans(rows, use_clock)
        offsets = {i:base["ticks"](lookup[i]["TsTo"]) if use_clock else 0 for i in labels}
        times = {i:tuple(x+offsets[i] for x in vector) for i,vector in (e|l).items()}
        events = score["events_at"](times, score["STEP"])
        assert [x for x,_ in events] == [int(x * 10**16) for x in cuts]
        for day in [None]+(sorted({r[0] for r in rows}) if tag == "R" else []):
            wanted = recount(keys, cuts, day)
            keep = set(times) if day is None else {i for i in times if encounter(lookup[i]["Date"]) != day}
            got = [n for p,n in score["sweep"](times, labels, events, keep, score["STEP"])]
            assert got == wanted
            tested += len(wanted)
    print(tag, tested, "interval scores agree")


if __name__ == "__main__":
    if len(argv) != 3:
        raise SystemExit("usage: grid-check.py R.csv D.csv")
    links = read("tools/coda-pairs.csv", P)
    for tag, table, src, digest in zip("RD", ["S19A", "dialogues"], argv[1:3], [R,D]):
        original = read(src, digest)
        omit = {int(p["click_twice"] or max(int(p["line"]),int(p["other_line"])))
                for p in links if p["table"] == table}
        sample = list(records(original, omit, tag))
        verify(sample, tag, original, omit)
