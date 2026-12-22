"""T-857. Separate recorded code mix from within-file type agreement."""
import csv
import hashlib
import sys
import random
from itertools import combinations
from collections import Counter, defaultdict
from datetime import datetime
from fractions import Fraction as F
from math import comb
from pathlib import Path
from statistics import mean

import openpyxl

CSV = "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45"
XLSX = "eafc86ec9aa42ecdfee20407cf0fd3b76e8719639d92e3a7e447365044d7bd29"


def files(catalogue, archive):
    for path, wanted in [(catalogue, CSV), (archive, XLSX)]:
        if hashlib.sha256(path.read_bytes()).hexdigest() != wanted:
            raise ValueError("Use the pinned S01 and S82R revisions")
    with catalogue.open(encoding="utf-8-sig", newline="") as f:
        raw = {int(r["codaNUM2018"]): r for r in csv.DictReader(f)
               if 1 <= int(r["codaNUM2018"]) <= 4930}
    assert len(raw) == 4930
    book = openpyxl.load_workbook(archive, read_only=True, data_only=True)
    it = book["allcodas"].values
    fields = next(it)
    rows = {}
    for values in it:
        r = dict(zip(fields, values))
        k = r["codaNUM2018"]
        if not isinstance(k, int) or not 1 <= k <= 4930:
            continue
        c = raw.pop(k)
        d = datetime.strptime(c["Date"], "%d/%m/%Y").date()
        assert (d, c["Unit"], c["IDN"], int(c["nClicks"])) == (
            r["Date"].date(), r["Unit"], str(r["IDN"]), r["nClicks"])
        assert abs(float(c["ICI1"]) - r["ICI1"]) < 1e-7 and r["REC"]
        gaps = tuple(float(c[f"ICI{i}"]) for i in range(1, int(c["nClicks"])))
        rows[k] = (c["Unit"], d, r["REC"], c["IDN"], gaps, c["CodaType"])
    book.close()
    assert not raw
    return [rows[k] for k in sorted(rows)]


def prepare(rows):
    # Reconstruct T-848's original calendar separately, before repeat removal.
    repeats = Counter((d, gaps) for u, d, rec, code, gaps, label in rows)
    archive = defaultdict(Counter)
    kept = defaultdict(list)
    excluded = Counter()
    for u, d, rec, code, gaps, label in rows:
        if "NOISE" not in label:
            archive[u, d][rec] += 1
        if repeats[d, gaps] > 1:
            excluded["repeat"] += 1
        elif "NOISE" in label:
            excluded["noise"] += 1
        elif not (code.isdigit() and len(code) == 4):
            excluded["uncoded or ambiguous"] += 1
        else:
            kept[u, d].append((rec, len(gaps)+1, code, label))
    original = set()
    prior = defaultdict(list)
    for (u, d), counts in sorted(archive.items()):
        if len(prior[u]) >= 2 and prior[u][-2] >= 1 and prior[u][-1] >= 2:
            original.add((u, d))
        if counts.total() >= 10:
            prior[u].append(sum(n >= 5 for n in counts.values()))
    print(excluded, "kept", sum(map(len, kept.values())), "unit-days", len(kept))
    return kept, original


def equal(c):
    return sum(comb(n, 2) for n in c.values())


def chance(a, b):
    if a is b:
        return F(equal(a), comb(a.total(), 2))
    return F(sum(v*b[k] for k, v in a.items()), a.total()*b.total())


def design(rows, same):
    counts, labels = defaultdict(Counter), defaultdict(Counter)
    slots, cells = defaultdict(list), defaultdict(list)
    for i, (rec, n, code, label) in enumerate(rows):
        counts[n][label] += 1
        labels[n, code][label] += 1
        slots[rec, n, code if same else None].append(i)
        cells[n, code].append(i)
    cross = [ix for ix in cells.values() if len({rows[i][0] for i in ix}) > 1]
    if not cross or not any(len(ix) >= 2 for ix in slots.values()):
        return None
    hits = pairs = 0
    base = fixed = F(0)
    for (_, n, _), ix in slots.items():
        if len(ix) < 2:
            continue
        pairs += comb(len(ix), 2)
        hits += equal(Counter(rows[i][3] for i in ix))
        base += comb(len(ix), 2)*chance(counts[n], counts[n])
        codes = Counter(rows[i][2] for i in ix)
        for a in codes:
            if codes[a] > 1:
                fixed += comb(codes[a], 2)*chance(labels[n, a], labels[n, a])
        for a, b in combinations(codes, 2):
            fixed += codes[a]*codes[b]*chance(labels[n, a], labels[n, b])
    movable = [ix for ix in cross if len({rows[i][3] for i in ix}) > 1]
    return (pairs, hits, base/pairs, fixed/pairs, F(hits, pairs),
            list(slots.values()), movable, [r[3] for r in rows])


def avg(data):
    days = defaultdict(list)
    for (u, d), row in data.items():
        days[d].append(row[2:5])
    daily = [list(map(mean, zip(*group))) for group in days.values()]
    return list(map(mean, zip(*daily)))


def shuffle(data, rotate=False):
    rng = random.Random(857 if rotate else 848)
    dates = Counter(d for u, d in data)
    groups = []
    for (_, d), (pairs, hits, _, _, _, slots, movable, labels) in data.items():
        groups.append((pairs*dates[d], hits, slots, movable, labels.copy()))
    tail = 0
    total = F(0)
    for _ in range(9999):
        diff = F(0)
        for denominator, hits, slots, movable, labels in groups:
            for ix in movable:
                pool = [labels[i] for i in ix]
                if rotate:
                    shift = rng.randrange(len(ix))
                    pool = pool[shift:] + pool[:shift]
                else:
                    rng.shuffle(pool)
                for i, label in zip(ix, pool):
                    labels[i] = label
            simulated = sum(equal(Counter(labels[i] for i in ix)) for ix in slots)
            diff += F(simulated-hits, denominator)
        total += diff
        tail += diff >= 0
    print("rotate" if rotate else "shuffle", "mean excess pp", float(-100*total/9999/len(dates)))
    print("at least observed", tail, "of 9999, plus-one tail", (tail+1)/10000)


def report(all_rows, original, mode):
    data = {}
    for key, rows in sorted(all_rows.items()):
        if mode == "five":
            rows = [r for r in rows if r[1] == 5]
        out = design(rows, mode == "same")
        if out:
            data[key] = out
            print(*key, "calls pairs hits", len(rows), *out[:2], "base mix observed",
                  *(round(float(x)*100, 5) for x in out[2:5]), "variable strata", len(out[6]))
    units, dates = map(set, zip(*data))
    print(mode, "units dates unit-days overlap variable-days", len(units), len(dates),
          len(data), len(original.intersection(data)), len({d for (u,d), v in data.items() if v[6]}))
    a, b, c = avg(data)
    print("pairs hits", sum(v[0] for v in data.values()), sum(v[1] for v in data.values()))
    print("base mix observed shift residual", *(float(100*x) for x in (a,b,c,b-a,c-b)))
    if mode == "primary":
        for item in sorted(units) + sorted(dates):
            _, mix, observed = avg({k: v for k, v in data.items() if item not in k})
            print("omit", item, float(100*(observed-mix)))
        shuffle(data)
        shuffle(data, rotate=True)


if __name__ == "__main__":
    groups, reference = prepare(files(*map(Path, sys.argv[1:])))
    for analysis in ["primary", "five", "same"]:
        report(groups, reference, analysis)
