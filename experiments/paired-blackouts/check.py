"""Recount decisions from the two Parquets, then challenge the links."""

import ast
import csv
import functools
import gzip
import math
import operator
import sys
from bisect import bisect_left
from collections import defaultdict
from datetime import datetime, timedelta
from itertools import combinations
from pathlib import Path
from statistics import median

import pyarrow.parquet as pq

TABLES = Path(__file__).resolve().parents[1] / "whale-minutes"
H = 16000


def load(serial):
    def records(kind):
        with gzip.open(TABLES / kind / (serial + ".csv.gz"), "rt") as src:
            yield from csv.DictReader(src)

    with open(TABLES / "days.csv") as f:
        skip = {r["day"] for r in csv.DictReader(f) if r["kind"] == "other" and r["recorder"] == serial}
    files = {}
    for row in records("recordings"):
        name = row["recording"]
        if 20191028 <= int(name[:8]) <= 20191116 and float(row["fit"] or 0) >= 70 and name[:8] not in skip:
            stamp = datetime.strptime(name, "%Y%m%dT%H%M%SZ")
            files[name] = stamp, float(row["seconds"])
    good = {
        (v["recording"], int(v["whale"]))
        for v in records("whales")
        if float(v["steady"] or 0) >= 60 and 0.5 <= float(v["uneven"] or 0) < 10
    }
    points = defaultdict(list)
    table = pq.read_table(
        Path(sys.argv[1]) / (serial + ".parquet"),
        columns=["recording", "whale", "second", "echo", "bearing", "loud"],
        filters=[("recording", "in", list(files)), ("whale", ">=", 0)],
    )
    for m in table.to_pylist():
        k, i = m["recording"], m["whale"]
        if (k, i) in good and not m["echo"] and math.isfinite(m["bearing"]) and math.isfinite(m["loud"]):
            points[k].append((round(H * m["second"]), i, round(10 * m["bearing"])))
    return files, points


def lag(a, b):
    # Alternative count by binary searches on sorted integer differences.
    delta = sorted(y - x for x in a for y in b if -32000 < y - x < 32000)
    if len(delta) < 12:
        return
    support = {d: bisect_left(delta, d + 480) - bisect_left(delta, d) for d in delta}
    mode = max(support, key=support.get)
    if support[mode] < 12 or any(2 * v > support[mode] for d, v in support.items() if abs(d - mode) > 1600):
        return
    first, hits = 0, []
    for x in a:
        j = bisect_left(b, x + mode, first)
        if j < len(b) and b[j] - x < mode + 480:
            first = j + 1
            hits.append(b[j] - x)
    if len(hits) >= 12:
        return median(hits)


def tracks(points, offset):
    out = defaultdict(list)
    for t, i, b in points:
        if offset <= t < offset + 60 * H:
            out[i].append((t - offset, b))
    return {i: sorted(v) for i, v in out.items()}


def recount(r, w, t):
    def before(side):
        return {k: [u for u, _ in v if u < t] for k, v in side.items()}

    a, b = before(r), before(w)
    ends, ranks, bins = {}, {}, {}
    for k, times in a.items():
        n = len(times) - bisect_left(times, t - 80000)
        if n < 4:
            continue
        gaps = sorted(times[i] - times[i - 1] for i in (-1, -2, -3))
        age = t - times[-1]
        if gaps[0] >= 5600 and gaps[2] <= 24000 and age <= gaps[1]:
            ends[k] = r[k][len(times) - 1][1]
            ranks[k] = (-n, k)
            bins[k] = (gaps[1] < 11200, age * 2 < gaps[1])

    def far(x, y):
        return 200 <= (x - y) % 3600 <= 3400

    pairs = [p for p in combinations(sorted(ranks, key=ranks.get), 2) if far(*map(ends.get, p))]
    if not pairs:
        return
    pair = sorted(pairs[0])
    if sys.argv[3:] == ["--guard"]:
        for side in (a, b):
            for k, times in side.items():
                side[k] = times[: bisect_left(times, t - 32000)]
    cross = {
        (i, j): d
        for i, u in a.items()
        for j, v in b.items()
        if min(len(u), len(v)) >= 12 and (d := lag(u, v)) is not None
    }
    links = []
    for i in pair:
        candidates = [j for x, j in cross if x == i]
        if len(candidates) != 1 or sum(y == candidates[0] for _, y in cross) != 1:
            return
        j = candidates[0]
        links.append((j, cross[i, j]))
    x = [[u - t for u, _ in r[i]] for i in pair]
    y = [[u - t - d for u, _ in w[j]] for j, d in links]
    third = [u - t for i in r if i not in pair for u, c in r[i] if all(far(c, ends[k]) for k in pair)]

    def seen(ts, lo, hi):
        return bisect_left(ts, hi * H) > bisect_left(ts, lo * H)

    def both(side, lo, hi):
        return all(seen(v, lo, hi) for v in side)

    cue = any(-H <= u < 0 for u in third)
    prior = not any(seen(v, -10, -7) for v in x)
    back = both(x, 3, 5)
    audible = both(y, -3, 0) and both(y, 3, 5)
    veto = any(seen(v, 0.25, 2.75) for v in y)
    witness = any(12000 <= u < 36000 for u in third)
    late = both(y, -3, 0) and both(y, 3.5, 5) and not any(seen(v, 0.25, 0.5) for v in y)
    planted = both(x, 0, 3)
    blank = not any(seen(v, 0, 3) for v in x)

    def mask(g, h, k):
        return "".join("1" if v else "0" for v in (g, g and h, g and k, g and h and k))

    masks = [mask(blank and back, witness, audible and not veto)]
    for h, k in [
        (witness, audible),
        (False, audible and not veto),
        (witness, audible and not veto),
        (False, audible),
        (witness, late),
    ]:
        masks.append(mask(back, h, k) if planted else "")
    facts = (cue, prior, both(x, 0, 1), blank, back, audible, veto)

    def precise(shift, swap):
        return all(
            any(
                abs(t + u + links[i][1] + shift - v) <= 480
                for u in x[i]
                if 4000 <= u < 44000
                for v, _ in w[links[i ^ swap][0]]
            )
            for i in (0, 1)
        )

    guard = [precise(s, z) for s, z in [(0, 0), (1920, 0), (-1920, 0), (0, 1)]] if planted else []
    return tuple(pair), tuple(links), tuple(bins[i] for i in pair), list(map(int, facts)), masks, guard


with open(sys.argv[2]) as src:
    saved = {
        (r["R"], r["W"], int(r["minute"]), int(r["sec"])): r for r in csv.DictReader(src, delimiter="\t")
    }
ra, pa = load("BLE2018-384")
rb, pb = load("BLE2019-705")
days = defaultdict(list)
minutes = linked = 0
for a, (start, length) in sorted(ra.items()):
    for m in range(int(length) // 60):
        choices = [
            (b, off)
            for b, (other, size) in rb.items()
            if 0 <= (off := int((start - other).total_seconds()) - 51 + m * 60) <= size - 60
        ]
        if len(choices) != 1:
            continue
        b, off = choices[0]
        minutes += 1
        r = tracks(pa[a], m * 60 * H)
        w = tracks(pb[b], off * H)
        local = []
        for sec in range(30, 55, 5):
            result = recount(r, w, sec * H)
            if result is None:
                continue
            linked += 1
            row = saved.pop((a, b, m, sec))
            assert row["day"] == str((start + timedelta(seconds=m * 60 - 51)).date())
            local.append(row)
            pair, links, bins, facts, masks, guard = result
            assert (pair, links, bins) == tuple(ast.literal_eval(row[k]) for k in ("pair", "links", "bins"))
            assert facts == [
                int(row[k]) for k in ["cue", "prior", "ongoing", "blank", "back", "flank", "veto"]
            ]
            assert masks == [
                row[k] for k in ["natural", "pause", "blackout", "selective", "correlated", "late"]
            ]
            if guard:
                days[row["day"]].append(guard)
        unused = {int(row["sec"]): row for row in local if row["cue"] == "0"}
        for row in local:
            if row["cue"] == "0":
                continue
            t = int(row["sec"])
            choices = [
                s for s, ctl in unused.items() if row["bins"] == ctl["bins"] and row["pair"] == ctl["pair"]
            ]
            if choices:
                nearest = min(choices, key=lambda s: (abs(t - s), s))
                assert row["match"] == str(nearest) and unused.pop(nearest)["match"] == str(t)
            else:
                assert not row["match"]
        assert all(not row["match"] for row in unused.values())
assert not saved
print("minutes / linked decisions / discrepancies", minutes, linked, 0)
print("day controls both +120ms -120ms exchanged")
for day, rows in list(days.items()) + [("all", functools.reduce(operator.iadd, days.values(), []))]:
    print(day, len(rows), *map(sum, zip(*rows)))
