"""Matched recovery in the T-2985 mixtures. Standard library only."""

import csv
import gzip
import hashlib
import sys
from collections import Counter, defaultdict
from datetime import date
from decimal import Decimal
from functools import cache
from itertools import permutations
from math import expm1, log, sqrt
from pathlib import Path
from statistics import mean, median

HERE = Path(__file__).resolve().parent
BASE = HERE.parent / "crowd-pace"
TABLE = BASE / "from-sound/tables"
BLE = {"384": "BLE2018-384", "705": "BLE2019-705"}


def rows(path):
    with (gzip.open if path.suffix == ".gz" else open)(path, "rt") as stream:
        return list(csv.DictReader(stream))


def day(name):
    return name.split(".")[1][:8]


@cache
def week(name):
    return date.fromisoformat(day(name)).strftime("%G-W%V")


def recorder(name):
    return name[4:7]


def prepare():
    for line in (HERE / "inputs.sha256").read_text().splitlines():
        digest, file = line.split()
        if hashlib.sha256((HERE / file).read_bytes()).hexdigest() != digest:
            raise ValueError(file)
    other = {
        (r["recorder"], r["day"])
        for r in rows(HERE.parent / "whale-minutes/days.csv")
        if r["kind"] == "other"
    }

    def excluded(name):
        return (BLE[recorder(name)], day(name)) in other

    natural = defaultdict(list)
    counts = Counter()
    for r, e in zip(
        rows(BASE / "atlantic.csv.gz"), rows(BASE / "atlantic-even.csv.gz"), strict=True
    ):
        name = r["recording"]
        assert name == e["recording"]
        if r["recorder"] not in {"bleAMAR384", "bleAMAR705"}:
            continue
        if excluded(name):
            counts["other"] += 1
        elif float(e["unevenness"] or "nan") < 0.10:
            natural[name].append(log(float(r["interval"])))
        else:
            counts["uneven or missing"] += 1
    counts.update(len(v) if len(v) < 3 else "3+" for v in natural.values() for _ in v)
    natural = {n: v for n, v in natural.items() if len(v) <= 2}

    noise, level, pace = {}, {}, {}
    number = Counter()
    for r in rows(TABLE / "whales.csv.gz"):
        name = r["recording"]
        noise[name] = Decimal(r["noise"])
        if r["whale"]:
            number[name] += 1
            level[name] = Decimal(r["snr"])
            pace[name] = Decimal(r["interval"])
    assert set(noise) == {Path(r["name"]).stem for r in rows(TABLE / "recordings.csv")}
    hosts = defaultdict(lambda: ([], []))
    keys, cuts = {}, Counter()
    for r in rows(TABLE / "mixes.csv.gz"):
        b, a = r["lone"], r["host"]
        assert number[b] == 1 and recorder(b) == recorder(a) == r["recorder"]
        assert (b, a) not in keys
        keys[b, a] = r["recorder"], r["mix"]
        if excluded(a) or excluded(b):
            cuts["other"] += 1
        elif day(a) == day(b):
            cuts["same day"] += 1
        elif r["group"] not in ("0", "1"):
            cuts["many"] += 1
        elif number[a] != int(r["group"]):
            cuts["disagreement"] += 1
        else:
            cuts[r["group"]] += 1
            hosts[b][number[a]].append(a)

    matched = defaultdict(list)
    for b, (empty, single) in hosts.items():
        control = {}
        for a in single:
            delta, near = min(((abs(noise[a] - noise[z]), z) for z in empty), default=(2, None))
            if delta <= 1:
                control[a] = near
        for h, l in permutations(control, 2):
            if level[h] - level[l] >= 3 and abs(noise[h] - noise[l]) <= 1:
                matched[b].append((h, l, control[h], control[l]))

    cell, info = {}, []
    for inst in BLE:
        donors = [b for b in matched if recorder(b) == inst]
        s = median(level[b] for b in donors)
        p = median(pace[b] for b in donors)
        info.append((inst, len(donors), str(s), float(p)))
        for b in donors:
            cell[b] = ("quiet" if level[b] <= s else "loud") + (
                " slow" if pace[b] >= p else " fast"
            )
    hits = defaultdict(int)
    for r in rows(TABLE / "tracks.csv.gz"):
        if r["which"] == "planted":
            k = r["recorder"], r["mix"]
            strict = float(r["share_planted"]) >= 0.70 and float(r["share_host"]) < 0.30
            hits[k] = max(hits[k], 1 + strict)
    cases = []
    for b, pairs in sorted(matched.items()):
        for a in sorted(pairs):
            ids = tuple(keys[b, x] for x in a)
            codes = tuple(hits[k] for k in ids)
            cases.append((b, cell[b], a, ids, codes, {week(x) for x in (b, *a)}))
    if "--pairs" in sys.argv:
        writer = csv.writer(sys.stdout)
        writer.writerow(
            [
                "B",
                "cell",
                "H",
                "L",
                "EH",
                "EL",
                "mixH",
                "mixL",
                "mixEH",
                "mixEL",
                "Hcode",
                "Lcode",
                "EHcode",
                "ELcode",
            ]
        )
        for b, label, a, ids, codes, _ in cases:
            writer.writerow([b, label, *a, *(k[1] for k in ids), *codes])
        sys.exit()
    print("Natural track exclusions and retained counts by multiplicity", dict(counts))
    print("Mixtures", len(keys), dict(cuts), "distinct donors", len({b for b, a in keys}))
    print("Instrument, donors with pairs, median dB and seconds", info)
    print(
        "Distinct host and control recordings",
        *(len({c[2][i] for c in cases for i in js}) for js in [(0, 1), (2, 3)]),
    )
    print("Pairs", len(cases), "distinct mixes", len({k for c in cases for k in c[3]}))
    return cases, natural, pace


def describe(label, value, deletes, scale=lambda x: 100 * x):
    if value is None:
        print(label, "unsupported")
        return
    if len(deletes) < 2 or None in deletes.values():
        print(label, scale(value), "no range", sum(x is None for x in deletes.values()), "missing")
        return
    center = mean(deletes.values())
    margin = 1.96 * sqrt((1 - 1 / len(deletes)) * sum((x - center) ** 2 for x in deletes.values()))
    lo, hi = min(deletes, key=deletes.get), max(deletes, key=deletes.get)
    print(
        f"{label} {scale(value):+.4f} [{scale(value - margin):+.4f}, {scale(value + margin):+.4f}] "
        f"{len(deletes)} weeks, deletes {lo} {scale(deletes[lo]):+.4f} to {hi} {scale(deletes[hi]):+.4f}"
    )


def fractions(cases, omit=None, threshold=1):
    by_donor = defaultdict(list)
    for b, _, _, _, codes, weeks in cases:
        if omit not in weeks:
            by_donor[b].append([x >= threshold for x in codes])
    return {b: tuple(sum(col) / len(v) for col in zip(*v)) for b, v in by_donor.items()}


def contrast(f):
    if f:
        return mean(h - l - e + z for h, l, e, z in f.values())


def recovery(cases):
    f = fractions(cases)
    outcomes = Counter(tuple(int(x > 0) for x in c[4]) for c in cases)
    print(
        "B, pairs, H/L/EH/EL hits",
        len(f),
        len(cases),
        [sum(c[4][j] > 0 for c in cases) for j in range(4)],
    )
    print(
        "donor dates, all dates, shared controls",
        len({day(b) for b in f}),
        len({day(x) for b, _, a, *_ in cases for x in (b, *a)}),
        sum(c[2][2] == c[2][3] for c in cases),
    )
    print("rates %", *(round(100 * mean(col), 3) for col in zip(*f.values())))
    print(
        "H only, L only, both, neither",
        *(
            sum(n for k, n in outcomes.items() if k[:2] == pair)
            for pair in [(1, 0), (0, 1), (1, 1), (0, 0)]
        ),
    )
    weeks = sorted(set.union(*(c[-1] for c in cases)))
    describe("net pp", contrast(f), {w: contrast(fractions(cases, w)) for w in weeks})
    print(
        "strict",
        round(100 * contrast(fractions(cases, threshold=2)), 4),
        "pp, by instrument (fractions)",
        {r: contrast({b: v for b, v in f.items() if recorder(b) == r}) for r in BLE},
    )


def changes(f, natural, pace, omit=None):
    results = {}
    for inst in BLE:
        donors = [b for b in f if recorder(b) == inst]

        def weighted(cols, donors=donors):
            wt = {b: sum(f[b][j] for j in cols) for b in donors}
            if sum(wt.values()):
                return sum(x * log(pace[b]) for b, x in wt.items()) / sum(wt.values())

        def difference(a, b):
            return None if a is None or b is None else a - b

        def observed(n, inst=inst):
            values = [
                i
                for name, v in natural.items()
                if recorder(name) == inst and week(name) != omit and len(v) == n
                for i in v
            ]
            return mean(values) if values else None

        delta = difference(weighted([0, 1]), weighted([2, 3]))
        real = difference(observed(2), observed(1))
        results[inst] = (
            delta,
            difference(weighted([0]), weighted([2])),
            difference(weighted([1]), weighted([3])),
            real,
            difference(real, delta),
        )
    return results, [mean(v) if None not in v else None for v in zip(*results.values())]


def percent(x):
    return 100 * expm1(x)


def main():
    cases, natural, pace = prepare()
    for label in ("quiet slow", "quiet fast", "loud slow", "loud fast"):
        print(label)
        group = [c for c in cases if c[1] == label]
        if group:
            recovery(group)
        else:
            print("unsupported")
    mix = set.union(*(c[-1] for c in cases))
    obs = set(map(week, natural))
    results, pooled = changes(fractions(cases), natural, pace)
    names = ("selection", "H vs EH", "L vs EL", "observed", "remainder")
    print("Interval change %", names)
    for r, values in results.items():
        print(r, [round(percent(x), 4) if x is not None else None for x in values])
    deletes = {w: changes(fractions(cases, w), natural, pace, w)[1] for w in sorted(mix | obs)}
    for j, weeks in enumerate((mix, mix, mix, obs, mix | obs)):
        describe(names[j], pooled[j], {w: v[j] for w, v in deletes.items() if w in weeks}, percent)
    print("week donors pairs_touching quiet_slow_pairs_touching natural_tracks")
    for w in deletes:
        touching = [c for c in cases if w in c[-1]]
        print(
            w,
            len({c[0] for c in cases if week(c[0]) == w}),
            len(touching),
            sum(c[1] == "quiet slow" for c in touching),
            sum(len(v) for n, v in natural.items() if week(n) == w),
        )


if __name__ == "__main__":
    main()
