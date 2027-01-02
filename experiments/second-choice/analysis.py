"""Can the most similar following row retrieve a planted return better than the first arrival?"""
import csv
import hashlib
from pathlib import Path
from collections import Counter, defaultdict
from decimal import Decimal

FILES = {
    "experiments/full-stop/laid.csv":
        "a390aa4259d0806b7b82ae2dbc6e4ed8121834474a1b5d3046b5886c3d6950f2",
}


def load(path):
    f = Path(path)
    if hashlib.sha256(f.read_bytes()).hexdigest() != FILES[path]:
        raise ValueError(f"Unexpected input {path}")
    with f.open(encoding="utf8", newline="") as stream:
        return list(csv.DictReader(stream))


table1,  = map(load, FILES)


def ticks(x):
    out = Decimal(x) * 100
    assert out == int(out)
    return int(out)


def score(example, radius=14):
    t, most, first = example
    return int(abs(most - t) <= radius), int(abs(first - t) <= radius)


def summarize(rows, radius=14):
    states = Counter(score(r, radius) for r in rows)
    print(len(rows), "both, strongest only, earliest only, neither",
          *(states[k] for k in [(1, 1), (1, 0), (0, 1), (0, 0)]))


def margins(rows):
    lags, strongest, earliest = map(list, zip(*rows))
    gains = []
    for i in range(1, len(rows)):
        control = zip(lags[i:] + lags[:i], strongest, earliest)
        gains.append(sum(a - b for a, b in map(score, control)))
    actual = sum(a - b for a, b in map(score, rows))
    print("gain", actual, "discordant reversals to nonpositive", max(0, (actual + 1) // 2))
    if gains:
        print("lag rotation gains %d, mean %.3f, range %d to %d"
              % (len(gains), sum(gains) / len(gains), min(gains), max(gains)))


samples = defaultdict(list)
all_trials = []
audit = Counter()
drop = Counter()
for r in sorted(table1, key=lambda row: int(row["number"])):
    if r["sea"] != "gulf" or r["second_laid"] != "1":
        drop["outside"] += 1
        continue
    t = ticks(r["lag"])
    options = []
    if r["first"] == "1":
        for j, token in enumerate(r["after"].split(";")):
            if token:
                lag, alike, clear = token.split(":")
                options.append((ticks(lag), Decimal(alike), j))
    else:
        drop["initial miss"] += 1
    if not options:
        most = first = -10000
        drop["no choice"] += 1
    else:
        first = min(q[0] for q in options)
        most = min(options, key=lambda q: (-q[1], q[0], q[2]))[0]
        assert most == sorted(options, key=lambda q: (q[1], -q[0], -q[2]))[-1][0]
        if len(options) >= 2:
            samples[r["kind"]].append((t, most, first))
        else:
            drop["one"] += 1
    eligible = sum(abs(q[0] - t) <= 14 for q in options)
    if eligible > 1:
        drop["ambiguous"] += 1
    audit[r["second"] or "missing", bool(eligible)] += 1
    all_trials.append((t, most, first))

print("input", len(table1), dict(drop))
print("parent second, any timely option", dict(audit))
print("all")
summarize(all_trials)
print("competitive")
competitive = [r for group in samples.values() for r in group]
summarize(competitive)
summarize(competitive, 16)
gain = sum(a - b for a, b in map(score, competitive))
print("pooled gain", gain, "reversals to nonpositive", max(0, (gain + 1) // 2))
for name in ("pace", "slow"):
    print(name)
    rows = samples[name]
    if not rows:
        print("unsupported")
        continue
    summarize(rows)
    summarize(rows, 16)
    margins(rows)
