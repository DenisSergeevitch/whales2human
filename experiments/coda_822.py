"""S120 T-822. Reused systematic recordings, two calendar periods."""
from collections import Counter, defaultdict
from datetime import date, timedelta
from decimal import Decimal
from hashlib import sha256
from pathlib import Path
from xml.etree import ElementTree as et
from zipfile import ZipFile
import sys

import numpy as np

HASH = "8e54f3e28d422e004c0f9be8ede57bc4be7744584ef63f45cf6561229749927e"


def read(path):
    if sha256(path.read_bytes()).hexdigest() != HASH:
        raise ValueError("Expected pinned S120 workbook")
    ns = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
    grouped = defaultdict(list)
    with ZipFile(path) as book:
        strings = ["".join(t.itertext()) for t in et.fromstring(book.read("xl/sharedStrings.xml"))]
        for sheet in range(1, 8):
            with book.open(f"xl/worksheets/sheet{sheet}.xml") as stream:
                for _, row in et.iterparse(stream):
                    if row.tag != ns+"row":
                        continue
                    fields = [None]*8
                    for cell in row:
                        v = cell.findtext(ns+"v")
                        if v:
                            i = ord(cell.get("r")[0])-65
                            fields[i] = strings[int(v)] if cell.get("t") == "s" else float(v)
                    row.clear()
                    if fields[0] == "Year":
                        assert fields[4] == "TOA" and "Phase" in fields[5]
                        assert "Cepstrum" in fields[6] and "Autocorrelation" in fields[7]
                        continue
                    year, protocol, day, name, *v = fields
                    d = date(1899, 12, 30)+timedelta(days=day)
                    assert d.year == year
                    grouped[sheet, year, protocol, d, name.strip()].append(
                        [float(x) if x not in ("NA", None) else np.nan for x in v])
    names = Counter(k[-1] for k in grouped)
    print("groups, rows, ambiguous names", len(grouped), sum(map(len, grouped.values())),
          sum(n > 1 for n in names.values()))
    for (_, year, kind, d, name), rows in grouped.items():
        if kind != "systematic recordings" or names[name] != 1:
            continue
        assert year in (2015, 2016, 2022, 2023)
        raw = np.array(rows)
        finite = raw[np.isfinite(raw[:, 0])]
        _, idx, count = np.unique(finite[:, 0], return_index=True, return_counts=True)
        v = finite[idx[count == 1]]
        ok = np.isfinite(v).all(axis=1) & (v[:, 1] >= 1.5) & (v[:, 1] <= 4.5) & (v[:, 2:] > 0).all(axis=1)
        yield d, name, v[ok], Counter(files=1, raw=len(rows), bad_time=len(raw)-len(finite),
                                     tied=len(finite)-len(v), bad_ipi=len(v)-sum(ok), eligible=sum(ok))


def fmt(v):
    return " ".join(f"{x:.8f}" for x in v)


def main(path):
    eras = [[], []]
    for entry in read(path):
        eras[int(entry[0].year >= 2022)].append(entry)
    for period, files in zip(("2015-16", "2022-23"), eras):
        stats, tables, worst = Counter(), defaultdict(dict), {}
        for day, name, rows, counts in files:
            stats.update(counts)
            n, tail = divmod(len(rows), SIZE)
            stats.update(complete=n, tail=tail)
            current = defaultdict(list)
            for b, block in enumerate(rows[:n*SIZE].reshape(n, SIZE, 4), 1):
                for h, scores in assess(block, stats):
                    if not len(scores):
                        continue
                    current[h].append(scores)
                    x = scores.mean(axis=0)
                    advantage = min(gain(h, x, relative=False))
                    if h not in worst or advantage < worst[h][0]:
                        worst[h] = advantage, name, b, fmt(x)
            for h, parts in current.items():
                v = np.vstack(parts)
                tables[h][day, name] = len(v), v.mean(axis=0)
        print(period, {k:int(v) for k, v in stats.items()})
        for h, table in sorted(tables.items()):
            groups = defaultdict(list)
            for (d, name), (count, score) in table.items():
                groups[d].append(score)
            days = np.array([np.mean(x, axis=0) for x in groups.values()])
            means = days.mean(axis=0)
            gains = gain(h, means)
            n = sum(v[0] for v in table.values())
            print(h, "comparisons files dates", n, len(table), len(days),
                  "means", fmt(means), "gains", fmt(gains))
            if len(days) < 5 or n < 100:
                print("inconclusive")
                continue
            drop = (days.sum(axis=0) - days)/(len(days)-1)
            deletion = np.array([gain(h, v) for v in drop])
            print("omit-date means", fmt(drop.min(axis=0)), "to", fmt(drop.max(axis=0)))
            print("omit-date gains", fmt(deletion.min(axis=0)), "to", fmt(deletion.max(axis=0)))
            print("worst set", *worst[h][1:], "passed", bool(gates(h, means) and deletion.min() > 0))


SIZE = 128


def log_density(x, centers, scales, weights):
    center, sd = np.atleast_1d(centers), np.atleast_1d(scales)
    terms = np.log(weights) - np.log(sd*np.sqrt(2*np.pi)) - .5*((x[:, None]-center)/sd)**2
    return np.logaddexp.reduce(terms, axis=1)


def assess(block, stats):
    time, p = block[:, :2].T
    train, test = p[:64], p[64:]
    u = np.sort(train)
    cuts = [i for i in range(12, 53) if u[i] > u[i-1]]
    if not cuts:
        return

    def cost(i):
        return round(float(sum(((v-v.mean())**2).sum() for v in (u[:i], u[i:]))), 10)

    j = min(cuts, key=cost)
    parts = (u[:j], u[j:])
    centers = np.array([v.mean() for v in parts])
    if centers[1]-centers[0] < .40-1e-13:
        return
    stats["sets"] += 1
    scales = [max(.05, v.std()) for v in parts]
    mixture = log_density(test, centers, scales, np.array([j, 64-j])/64)
    single = log_density(test, train.mean(), max(.05, train.std()), 1.)
    kernel = log_density(test, train, .10, 1/64)
    yield 1, np.column_stack((mixture, single, kernel))

    high = (p > centers.mean()+1e-13).astype(int)
    history, target, context = high[:64], high[64:], high[63:-1]
    count = np.ones((2, 2), int)
    np.add.at(count, (history[:-1], history[1:]), 1)
    stats["imbalanced"] += int(count[1, 0] != count[0, 1])
    assert abs(count[1, 0]-count[0, 1]) <= 1
    forward = (count[:, 1]/count.sum(axis=1))[context]
    reverse = (count[1, :]/count.sum(axis=0))[context]
    marginal = (history.sum()+1)/66
    yield 2, np.column_stack(((target-forward)**2, (target-marginal)**2,
                              (target-reverse)**2, abs(forward-reverse)))

    positions = [np.where(history == k)[0] for k in range(2)]
    assert min(map(len, positions)) >= 2
    gaps = np.array([np.median(np.diff(time[pos])) for pos in positions])
    last = np.array([pos[-1] for pos in positions])
    hits = []
    for i in range(64, 128):
        errors = abs(np.log((time[i]-time[last])/gaps))
        recent = high[i-1]
        best = recent if abs(errors[0]-errors[1]) <= 1e-12 else np.argmin(errors)
        hits.append([high[i] == k for k in (best, recent, 1-recent)])
        last[high[i]] = i
    yield 3, np.array(hits, float)

    occupancy = []
    for i in range(64, 128, 16):
        y = high[i:i+16].mean()
        occupancy.append([abs(y-x.mean()) for x in (high[i-16:i], history, high[:i])])
    yield 4, np.array(occupancy)


def gain(h, x, relative=True):
    if h == 2:
        return x[1:3]-x[0]
    if h == 4:
        return (x[1:]-x[0])/x[1:] if relative else x[1:]-x[0]
    return x[0]-x[1:]


def gates(h, x):
    return (h != 3 or x[0] >= .60) and min(gain(h, x)) >= (.01 if h == 2 else .05)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
