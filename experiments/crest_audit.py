import csv
import hashlib
import io
import sys
import zipfile
from collections import Counter, defaultdict
from decimal import Decimal
from itertools import pairwise
from pathlib import Path


def ticks(value):
    return round(Decimal(value) * 100)


def rows(name):
    with archive.open(f"IsojunnoMiller_2018_{name}.csv") as f:
        yield from csv.DictReader(io.TextIOWrapper(f))


def repeated(rates):
    slopes = [int(y > x) for x, y in pairwise(rates) if x != y]
    return int(list(pairwise(slopes)).count((1, 0)) >= 2)


def inspect_day(origins, stop):
    events = []
    opening = {}
    whole = {}
    for r in rows("btab"):
        tag = r["ind"]
        if tag not in origins:
            continue
        key = r[""]
        start = ticks(r["sfromtot"])
        end = start + ticks(r["duration"])
        offset = origins[tag] * 100
        events.append((start + offset, end + offset, tag, key))
        pos = start
        x = []
        while pos < end and pos in stream[tag]:
            width, value = stream[tag][pos]
            assert width == 50 or (pos == start and 0 < width < 50)
            if width == 50:
                x.append(value)
            pos += width
        if pos == end + 1 and len(x) >= 8 and None not in x[:8]:
            opening[key] = repeated(x[:8])
            if None not in x:
                whole[key] = repeated(x)
    print(min(origins), "opening", dict(Counter(opening.values())), "whole", dict(Counter(whole.values())))
    seen = set()
    counts = Counter()
    for start, end, tag, a in sorted(events):
        for recipient in sorted(origins.keys() - {tag}):
            future = sorted(e for e in events if e[2] == recipient and e[0] > start)
            if not future:
                continue
            t, _, _, b = future[0]
            past = [e for e in events if e[2] == recipient and e[0] <= start]
            if not past or t >= stop * 100 or not 3000 <= t - end <= 60000:
                continue
            _, finish, _, p = max(past)
            if finish > start or t - finish > 60000:
                continue
            if any(e[2] != recipient and e[3] != a and start <= e[0] <= t for e in events):
                continue
            assert a not in seen
            seen.add(a)
            if p in opening and a in opening:
                counts[opening[a], opening.get(b)] += 1
                print(p, a, b, opening[a], opening.get(b), whole.get(a), whole.get(b))
    print("timed", len(seen), "cue outcome", dict(counts))


path = Path(sys.argv[1])
assert hashlib.sha256(path.read_bytes()).hexdigest() == "2b11e1a81e552916a49a3a494ad588dddaa992a8d728b25bd2f1cdc9897b7be5"
stream = defaultdict(dict)
with zipfile.ZipFile(path) as archive:
    for row in rows("ltab"):
        tag = row["ind"]
        if tag.startswith(("sw05_199", "sw17_182", "sw17_186")):
            rate = float(row["clickrate"]) if row["clickrate"] != "NA" else -1
            pos = ticks(row["sfromtot"])
            assert pos not in stream[tag]
            stream[tag][pos] = ticks(row["duration"]), rate if rate >= 0 and row["filtBool1"] == "TRUE" else None
    inspect_day({"sw05_199a": 39947, "sw05_199b": 45795, "sw05_199c": 53832}, 172800)
    inspect_day({"sw17_182a": 60953, "sw17_182b": 62236}, 108052)
    inspect_day({"sw17_186a": 61431, "sw17_186b": 83338}, 128792)
