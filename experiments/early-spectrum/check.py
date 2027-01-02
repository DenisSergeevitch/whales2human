"""How early can a spectral letter be recovered from the released power bins?"""
from collections import Counter, defaultdict
import csv
from fractions import Fraction as F
from hashlib import file_digest
from pathlib import Path
import runpy
from statistics import mean
import sys

import numpy as np
from scipy.signal import find_peaks

SPECTRA = "f9a0c5589022eb77c8947ed0b7db4c271ab4d8caa739cacf15fd7b6517ab1c60"
HZ = np.arange(257)*234.375
BAND = (HZ >= 1000) & (HZ <= 10000)
DISTANCE = 1500/234.375


def load(root):
    pins = {Path(name).name: digest for digest, name in
            (s.split() for s in Path("experiments/vowel.sha256").read_text().splitlines())}
    pins["time.csv"] = pins["dswp-2014-2016-retagged-maor-2025.csv"]
    pins["clickspec.csv"] = SPECTRA
    second = runpy.run_path("tools/coda_pairs.py")["second"]("S19A")
    names = ("codasp.csv", "codamd.csv", "time.csv", "clickspec.csv")
    for name in names:
        with (root/name).open("rb") as f:
            if file_digest(f, "sha256").hexdigest() != pins[name]:
                raise ValueError("Incorrect input " + name)

    def metadata(name):
        table = {}
        with (root/name).open(encoding="utf-8-sig", newline="") as f:
            for i, row in enumerate(csv.DictReader(f), 2):
                key = int(row["codaNUM2018" if name == "time.csv" else "codanum"])
                if key in table:
                    raise ValueError("Duplicate metadata key in " + name)
                table[key] = (i, row)
        return table

    codes, info, timing = map(metadata, names[:3])
    print("codes, metadata, tags", len(codes), len(info), len(timing))
    spectra = defaultdict(list)
    with (root/names[3]).open(newline="", encoding="utf-8-sig") as f:
        rows = csv.reader(f)
        header = next(rows)
        assert header[:2] == ["codanum", "clicknum"]
        assert np.array_equal(np.array(header[2:], float), HZ)
        for key, ordinal, *bins in rows:
            spectra[int(key)].append((int(ordinal), np.array(bins, float)))
    print("spectrum rows, IDs, IDs outside codes, IDs missing metadata or tags",
          sum(map(len, spectra.values())), len(spectra), len(spectra.keys()-codes.keys()),
          len(spectra.keys()-(info.keys() & timing.keys())))
    return codes, info, timing, spectra, second


def select(tables, restore):
    codes, info, timing, spectra, second = tables
    flow = Counter()
    result = []
    for key, (_, c) in sorted(codes.items()):
        if key not in timing or key not in info:
            flow["missing metadata"] += 1
            continue
        line, t = timing[key]
        flag = c["focal"]
        if (flag not in ("False", "True") or flag != info[key][1]["focal"]
                or float(t["Focal"]) != (flag == "True")):
            flow["role conflict"] += 1
            continue
        date = t["Date"][-4:]+"-"+t["Tag"][2:5]
        if not restore and line in second:
            flow["second view"] += 1
            continue
        labels = c["autovpkcodastr"]
        if not labels or set(labels)-set("ai"):
            flow["letters"] += 1
            continue
        n = len(labels)
        if n != float(t["nClicks"]):
            flow["length"] += 1
            continue
        group = sorted(spectra.get(key, []), key=lambda r: r[0])
        if [i for i, _ in group] != list(range(1, n+1)):
            flow["ordinal coverage"] += 1
            continue
        if any(len(p) != 257 or not np.isfinite(p).all() or p.min() < 0
               or p[BAND].max() <= 0 for _, p in group):
            flow["power"] += 1
            continue
        flow["kept"] += 1
        result.append((date, key, labels, np.stack([p for _, p in group])))
    assert sum(flow.values()) == len(codes)
    print("first exclusion or kept", dict(flow))
    return result


def letter(power, high, distance=DISTANCE):
    idx = find_peaks(power, height=0.25*high, distance=distance)[0]
    return "i" if len(idx) >= 2 else "a"


def prefix(x, shared):
    band = x[:, BAND]
    maxes = band.max(axis=1)
    if shared:
        maxes[:] = maxes.max()
    return "".join(letter(p, h) for p, h in zip(band, maxes))


def replay(x, shared):
    n = len(x)
    history = [prefix(x[:k], shared) for k in range(1, n+1)]
    final = prefix(x, shared)
    assert final == history[-1]
    for j in range(n):
        full = final[j]
        first = history[j][j]
        delay = max((k-j+1 for k in range(j, n) if history[k][j] != full), default=0)
        yield first, full, delay


def tally(codas, shared):
    tables = {k: defaultdict(Counter) for k in ("all", "nonterminal", "common", "common_nonterminal")}
    delays = Counter()
    for date, _, labels, x in codas:
        for j, (first, full, lag) in enumerate(replay(x, shared)):
            delays[lag] += 1
            for sample, table in tables.items():
                if "common" in sample and j == 0:
                    continue
                if "nonterminal" in sample and j == len(labels)-1:
                    continue
                truth = labels[j]
                table[date].update(n=1, revised=int(first != full), early=int(first != truth),
                                   full=int(full != truth), copy=int(j > 0 and labels[j-1] != truth))
    print("extra clicks until stable", dict(sorted(delays.items())))
    return tables


def avg(table, key):
    return mean(F(c[key], c["n"]) for c in table.values())


def describe(tables):
    for sample, table in tables.items():
        c = sum(table.values(), Counter())
        print(sample, "dates", len(table), "positions", c["n"])
        fields = ("revised", "early", "full") + (("copy",) if "common" in sample else ())
        for key in fields:
            print(key, c[key], f"{100*c[key]/c['n']:.5f}", f"{100*float(avg(table,key)):.5f}")


def decision(tables):
    common = tables["common_nonterminal"]
    before_end = tables["nonterminal"]
    if min(len(common), len(before_end)) < 3:
        print("insufficient dates")
        return
    diff = {d: F(c["copy"]-c["early"], c["n"]) for d,c in common.items()}
    print("dates, nonterminal n and early errors, common n and early and copy errors")
    for date, a in sorted(before_end.items()):
        b = common.get(date, Counter())
        print(date, a["n"], a["early"], b["n"], b["early"], b["copy"])
    gains = [mean([v for d,v in diff.items() if d != omitted]) for omitted in diff]
    print("copy minus early, equal-date points, omission min and max",
          *(f"{100*float(x):.5f}" for x in (mean(diff.values()), min(gains), max(gains))))
    print("passes", avg(tables["all"], "revised") == 0 and
          avg(before_end, "early") <= F(1,20) and min(gains) > 0 and mean(diff.values()) > 0)


def main(folder):
    data = load(folder)
    print("Fields give count, pooled percent, equal-date percent")
    for restore in (False, True):
        print("\nrestore second views", restore)
        codas = select(data, restore)
        for shared in (False, True):
            print("artificial shared maximum" if shared else "single-click maximum")
            tables = tally(codas, shared)
            describe(tables)
            if not shared and not restore:
                decision(tables)


def review(folder):
    """Same primary rows. Keep the published distance and add a six-bin sensitivity."""
    codas = select(load(folder), False)
    counts = defaultdict(Counter)
    day_errors = defaultdict(Counter)
    for date, _, labels, power in codas:
        for j, (row, expected) in enumerate(zip(power[:, BAND], labels)):
            high = row.max()
            fixed, six = letter(row, high), letter(row, high, 6)
            if j < len(labels)-1:
                day_errors[date].update(n=1, fixed=int(fixed != expected), six=int(six != expected))
            where = "first" if j == 0 else "last" if j == len(labels)-1 else "middle"
            for key in ("all", where):
                counts[key].update(n=1, fixed=int(fixed != expected), six=int(six != expected),
                                   stay=int(fixed != expected and six != expected),
                                   new=int(fixed == expected and six != expected))
    print("position n planned_errors six_errors still_wrong newly_wrong")
    for key in ("first", "middle", "last", "all"):
        c = counts[key]
        assert c["six"] == c["stay"] + c["new"]
        print(key, *(c[x] for x in ("n", "fixed", "six", "stay", "new")))
    print("equal-date nonterminal errors (%)", *(f"{100*float(avg(day_errors, k)):.5f}"
                                                  for k in ("fixed", "six")))


if __name__ == "__main__":
    if sys.argv[2:] == ["--review"]:
        review(Path(sys.argv[1]))
    else:
        main(Path(sys.argv[1]))
