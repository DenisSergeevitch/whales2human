import argparse
import csv
import gzip
import math
from collections import Counter, defaultdict
from datetime import datetime, timedelta
from decimal import Decimal
from fractions import Fraction as Q
from itertools import combinations
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).resolve().parents[1] / "whale-minutes"


def table(folder, name):
    with gzip.open(ROOT / folder / name, "rt") as f:
        yield from csv.DictReader(f)


def sign(x):
    return 1 if x > 0 else -1 if x < 0 else 0


def angle(n):
    n %= 3600
    return n if n < 1800 else n - 3600


def contrasts(x, y):
    result = {}
    for i, j in combinations(sorted(x.keys() & y.keys()), 2):
        before, after = angle(x[i] - x[j]), angle(y[i] - y[j])
        if min(abs(before), abs(after)) >= 150:
            result[i, j] = angle(after - before)
    return result


def near(value, expected):
    assert abs(float(value) - float(expected)) < 1e-12, (value, expected)


def rebuild(ledger):
    with (ROOT / "days.csv").open() as f:
        days = {(r["recorder"], r["day"]): r["kind"] for r in csv.DictReader(f)}
    crossings = set()
    for path in sorted((ROOT / "minutes").glob("BLE*.csv.gz")):
        rec = path.name[:-7]
        first = {(r["recording"], int(r["whale"])): int(r["first"])
                 for r in table("whales", path.name)}
        marks = defaultdict(dict)
        for r in table("minutes", path.name):
            if int(r["clicks"]) >= 15:
                marks[r["recording"], int(r["minute"])][int(r["whale"])] = int(Decimal(r["bearing"]) * 10)
        for file in table("recordings", path.name):
            f, duration = file["recording"], int(file["seconds"])
            if int(file["whales"]) < 4 or int(file["fit"] or -1) < 70 or days[rec, f[:8]] == "other":
                continue
            for cut in range(180, duration - 119, 60):
                m = cut // 60 - 3
                x = {i: w for i, w in marks[f, m].items() if first[f, i] <= cut - 150}
                y = marks[f, m + 1]
                edges = contrasts(x, y)

                def cosine(i, j):
                    return math.cos(math.pi * angle(y[i] - y[j]) / 1800)

                for (b, c), early in edges.items():
                    choices = []
                    for (a, d), cue in edges.items():
                        if not all((min(i, j), max(i, j)) in edges for i in (b, c) for j in (a, d)):
                            continue
                        g = round(cosine(b, a) - cosine(b, d) - cosine(c, a) + cosine(c, d), 10)
                        choices.append((abs(g), -a, -d, g, cue))
                    if not choices:
                        continue
                    _, na, nd, g, cue = max(choices)
                    r = ledger.pop((rec, f, m, b, c))
                    assert r["kind"] == days[rec, f[:8]] and r["date"] == f[:8]
                    vote = sign(g * cue)
                    p = Q(5 + sign(early), 10)
                    fields = dict(A=-na, D=-nd, early=early, cue=cue, g=g, vote=vote,
                                  choices=len(choices), own=p, full=p + Q(vote, 20), flipped=p - Q(vote, 20))
                    for key, value in fields.items():
                        near(r[key], value)
                    start = datetime.strptime(f, "%Y%m%dT%H%M%SZ")
                    if (start + timedelta(seconds=duration)).date() != start.date():
                        crossings.add((rec, f))
                    t, u = marks[f, m + 3], marks[f, m + 4]
                    if not {b, c} <= (t.keys() & u.keys()):
                        assert not any(r[k] for k in ("later", "y", "gain", "block", "other_time"))
                        continue
                    z = angle((u[b] - t[b]) - (u[c] - t[c]))
                    assert int(r["later"]) == z
                    near(r["y"], Q(1 + sign(z), 2))
                    loss = Q(vote * (20 * sign(z) - 4 * sign(early) - vote), 400)
                    near(r["gain"], loss)
                    yield dict(key=(rec, f, b, c, -na, -nd), m=m, day=start.date(), block=r["block"],
                               history=sign(early), cue=sign(cue), axis=sign(g), v=vote,
                               z=z, gain=loss, shift=r["other_time"])
    assert not ledger
    print("issued files crossing midnight", sorted(crossings))


def weighted(rows, fn):
    by_day, by_group = defaultdict(list), defaultdict(list)
    for r in rows:
        by_day[r["day"]].append(fn(r))
    for day, entries in by_day.items():
        first = day
        while first - timedelta(days=1) in by_day:
            first -= timedelta(days=1)
        by_group[first.strftime("%Y%m%d")].append(mean(entries))
    return {k: mean(v) for k, v in by_group.items()}


def fixed(rows, fn):
    by_day, by_block = defaultdict(list), defaultdict(list)
    for r in rows:
        by_day[r["block"], r["day"]].append(Q(fn(r)))
    for (block, _), vals in by_day.items():
        by_block[block].append(mean(vals))
    return mean(mean(vals) for vals in by_block.values())


def shifted(rows):
    groups = defaultdict(list)
    for r in rows:
        groups[r["key"]].append(r)
    for group in groups.values():
        for r in group:
            if len(group) < 2:
                assert not r["shift"]
                continue
            k = 20 * sign(r["z"]) - 4 * r["history"]
            votes = [s["cue"] * r["axis"] for s in group if s is not r]
            r["decoy"] = mean(Q(v * (k - v), 400) for v in votes)
            near(r["shift"], r["decoy"])
    matched = [r for r in rows if "decoy" in r]
    print("shift", len(matched), float(fixed(matched, lambda r: r["gain"] - r["decoy"])))


def checks(rows):
    gains = weighted(rows, lambda r: r["gain"])
    dates = {r["day"] for r in rows}
    for day in dates:
        earlier = day
        while earlier - timedelta(days=1) in dates:
            earlier -= timedelta(days=1)
        assert all(r["block"] == earlier.strftime("%Y%m%d") for r in rows if r["day"] == day)
    wins = sum(v > Q(1, 10**12) for v in gains.values())
    n = len(gains)
    probs = [1]
    for _ in gains:
        probs = [x + y for x, y in zip([0] + probs, probs + [0])]
    print("rows, blocks, wins, tail, gain", len(rows), n, wins, Q(sum(probs[wins:]), 2**n), float(mean(gains.values())))
    a = fixed(rows, lambda r: r["v"] * sign(r["z"]))
    b = fixed(rows, lambda r: r["v"] * r["history"])
    c = fixed(rows, lambda r: r["v"]**2)
    assert a / 20 - b / 100 - c / 400 == mean(gains.values())
    print("a b c", a, b, c, float(a), float(b), float(c))
    print("early to full", Counter((r["history"], sign(2 * r["history"] + r["v"])) for r in rows))
    print("flat later", sum(r["z"] == 0 for r in rows))
    print("within two tenths", sum(abs(r["z"]) <= 2 for r in rows))
    for rule in (0, -1, 1):
        def relabel(r):
            if abs(r["z"]) > 2:
                return r["gain"]
            return r["gain"] + Q(r["v"] * (rule * r["v"] - sign(r["z"])), 20)
        print("relabel", rule, float(fixed(rows, relabel)))
    sizes = Counter(r["block"] for r in rows)
    for title, subset in (("over one degree", [r for r in rows if abs(r["z"]) > 10]),
                          ("at least five", [r for r in rows if sizes[r["block"]] >= 5])):
        print(title, len(subset), len({r["block"] for r in subset}), float(fixed(subset, lambda r: r["gain"])))
    sets = Counter((r["key"][:2], tuple(sorted(r["key"][2:])), r["m"]) for r in rows)
    print("quartets per file and time, reuse", len({k[:2] for k in sets}), len(sets), Counter(sets.values()))
    large = sizes.most_common(2)
    print("largest contributions", [(k, m, float(gains[k] / n)) for k, m in large])
    shifted(rows)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--rows", type=Path, required=True)
    args = parser.parse_args()
    with args.rows.open() as stream:
        records = list(csv.DictReader(stream))
    ledger = {(r["rec"], r["file"], int(r["m"]), int(r["B"]), int(r["C"])): r for r in records}
    assert len(ledger) == len(records)
    print("issued", len(ledger))
    checks(list(rebuild(ledger)))


if __name__ == "__main__":
    main()
