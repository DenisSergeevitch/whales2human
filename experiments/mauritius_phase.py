"""T02. Test retained click times on candidate Mauritius camera-days."""
import argparse
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from datetime import date, timedelta
import hashlib
import math
import os
from pathlib import Path
import re
from statistics import mean

os.environ["HDF5_PLUGIN_PRELOAD"] = "::"
import h5py

CAMERA = re.compile(r"(?:gopro|gopr|g[hx]0[0-9])[0-9]{4}|[ar][0-9]{3}_?[acu][0-9]{3}_[a-z0-9]+")
RATE = 48000


def files(root):
    for line in Path(__file__).with_name("mauritius-phase.sha256").read_text().splitlines():
        digest, key = line.split()
        path = root / key
        with path.open("rb") as stream:
            if hashlib.file_digest(stream, "sha256").hexdigest() != digest:
                raise ValueError(f"changed input {key}")
        yield path


def read(path):
    records = defaultdict(list)
    with h5py.File(path, "r") as src:
        # Read only fixed-width numbers and text. Do not reconstruct pandas objects.
        table = src["df/table"]
        assert not table.dtype.hasobject and not table.is_virtual and not table.external
        print(path.name, len(table), "rows")
        for r in table[:]:
            words = r["values_block_0"]
            file = words[1].decode("latin1").lower().split("/")[-1]
            key = CAMERA.search(file)
            day = int(r["values_block_2"][0])
            if not key or day < 0:
                continue
            dt = date(1970, 1, 1) + timedelta(days=day // 86400000000000)
            name = words[0].decode("latin1").lower()
            p1, ipi, click = map(float, r["values_block_3"][[0, 1, 7]])
            if file.endswith(".pred.h5") and not all(map(math.isfinite, (p1, ipi, click))):
                continue
            records[dt.isoformat(), key.group(), name, file].append((click, words[2].decode("latin1")))
    return records


def dyads(records):
    names = defaultdict(lambda: defaultdict(list))
    for k in records:
        if k[-1].endswith(".pred.h5"):
            names[k[:2]][k[2]].append(k)
    return {clip: group for clip, group in sorted(names.items()) if len(group) == 2}


def inside(x):
    return 30 * 48 <= x <= 300 * 48


def cue(series, left, right):
    i = bisect_left(series, left)
    if not inside(right - left) or bisect_right(series, right) != i + 1:
        return
    t = series[i]
    if min(t - left, right - t) <= 96:
        return
    delta = 2 * t - left - right
    recent = t - series[i-1] if i else 0
    return 240 * ((delta > 0) - (delta < 0)), recent


def predict(a, b, i):
    t, start = b[i], b[i-1]
    hit = cue(a, start, t)
    if hit is None:
        return
    move, tempo = hit
    g = t - start
    p = start - b[i-2] if i >= 2 else 0
    m = (p + g) / 2 if inside(p) else g
    shared = (m + tempo) / 2 if inside(tempo) else m
    prior = cue(a, start - p, start)
    old = prior[0] if prior else 0
    strict = inside(p) and inside(tempo) and 5 * max(p, g) <= 6 * min(p, g)
    return move, strict, (m + move, m, g, shared, m - move, m + old)


def score(series, shift=0, strict=False, details=False):
    results = []
    missing = Counter()
    for (day, cam), pair in series.items():
        for name, b in pair.items():
            other, = set(pair) - {name}
            a = [k + 48 * shift for k in pair[other]]
            for i in range(1, len(b)):
                forecast = predict(a, b, i)
                t = b[i]
                # Neither the next B nor any later A may affect this choice.
                assert forecast == predict(a[:bisect_right(a, t)] + [t+1], b[:i+1] + [t+1], i)
                if forecast is None or (strict and not forecast[1]):
                    continue
                move, _, guesses = forecast
                y = b[i+1] - t if i+1 < len(b) else None
                if details:
                    print("row", day, name, t, move, y, *guesses)
                if y is None:
                    missing[day, move] += 1
                    continue
                results.append((day, name, t, move, [(abs(z-y) / 48) for z in guesses]))
    print("shift", shift, "strict", strict, "scored", len(results),
          "moves", dict(Counter(r[3] for r in results)), "missing", dict(missing))
    if not results:
        print("inconclusive")
        return
    days = defaultdict(list)
    for day, name, t, move, err in results:
        days[day].append(err)
    averaged = []
    for day, values in days.items():
        mae = [mean(k) for k in zip(*values)]
        averaged.append(mae)
        print(day, len(values), *(round(k, 4) for k in mae))
    total = [mean(k) for k in zip(*averaged)]
    print("dates", len(days), "mean", *(round(k, 4) for k in total))
    worst = max(results, key=lambda row: row[-1][0])
    print("worst", *worst[:4], round(worst[-1][0], 4))
    if len(days) > 1:
        print("omit gains vs M", [round(mean(r[1]-r[0] for r in averaged if r is not skip), 4)
                                  for skip in averaged])
    if len(days) < 6 or len(results) < 20:
        print("inconclusive")


def reconstruct(data, older):
    normal, extra, explicit = {}, {}, {}
    copied, overlap, aligned, count, negative = Counter(), 0, 0, 0, 0
    for key, group in dyads(data).items():
        primary = all(len(v) == 1 for v in group.values())
        pair = {}
        fields = {name: set() for name in group}
        for name, entries in group.items():
            k, = [r for r in entries if not re.search(r"-[0-9]+\.pred\.h5$", r[-1])]
            events = data[k]
            ticks = [t * RATE for t, _ in events]
            pair[name] = sorted({round(z) for z in ticks})
            old = Counter(round(t * RATE) for t, _ in older.get(k, []))
            common = Counter(round(z) for z in ticks) & old
            if primary:
                copied["files in older"] += int(k in older)
                copied["positions in older"] += common.total()
                count += len(ticks)
                aligned += sum(abs(z - round(z)) <= .01 for z in ticks)
                negative += sum(z < 0 for z in ticks)
            else:
                for t, who in events:
                    if who in fields:
                        fields[who].add(round(t * RATE))
                print("extra", name, "files", len(entries), "labels",
                      dict(Counter(w for t, w in events)), "ticks", len(ticks),
                      "unique", len(pair[name]), "older", common.total())
        a, b = pair.values()
        across = sum(abs(x-y) <= 96 for x in a for y in b)
        overlaps = max(a[0], b[0]) <= min(a[-1], b[-1])
        overlap += primary and overlaps
        print(*key, *pair.keys(), len(a), len(b), "overlap", overlaps, "near", across)
        (normal if primary else extra)[key] = pair
        if not primary:
            both = set.intersection(*fields.values())
            explicit[key] = {k: sorted(v - both) for k, v in fields.items()}
            print("explicit counts", {k: len(v) for k, v in explicit[key].items()}, "ties", len(both))
    print("primary", len(normal), "overlap", overlap, "grid", aligned, "/", count,
          "negative", negative, dict(copied))
    assert negative == 0 and aligned >= .9 * count
    return normal, extra, explicit


def duplicate_check(records):
    for suffix in (".mp4.ipi_auto.h5", ".mp4.ipi_auto.npy.ipi_auto.h5"):
        sets = [sorted(t for t, _ in r) for k, r in records.items()
                if k[1] == "gh019932" and k[-1].endswith(suffix)]
        if len(sets) == 2:
            print(suffix, *map(len, sets), "equal clocks", sets[0] == sets[1])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("--details", action="store_true")
    args = parser.parse_args()
    assert cue([96], 0, 2400) is None and cue([97], 0, 2400) == (-240, 0)
    assert cue([2200, 2300], 0, 2400) is None and cue([1200], 0, 2400) == (0, 0)
    old, new = map(read, files(args.directory))
    main, extra, explicit = reconstruct(new, old)
    duplicate_check(new)
    for offset in (0, -10, 10):
        score(main, offset, details=args.details)
    score(main, strict=True, details=args.details)
    print("multi-export only")
    score(extra, details=args.details)
    print("extra with explicit names")
    score(explicit, details=args.details)
