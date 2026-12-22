"""Independent S19A audit for #1375 and post hoc checks on the same anchors."""

from collections import Counter, defaultdict
import csv
from decimal import Decimal
from functools import lru_cache
import json
from math import dist, sqrt
from pathlib import Path
from statistics import mean, median
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import own_start_verify as check  # alternate #1341 Decimal reader and release times

D = 10**7
H = D // 10
if not __debug__:
    raise RuntimeError("Run without -O")


def compare(data, length, end):
    def rms(t):
        values = data[(times >= t - length) & (times < t)]
        assert len(values) >= 5 and np.isfinite(values).all()
        return sqrt(mean(dist(x, y) ** 2 for x, y in zip(values, values[1:])))

    times, data = data
    x, y = rms(end), rms(end - length)
    return int(x > y) - int(x < y)


def audit(root, log):
    paths, recs, flags = check.read(root)
    with paths["S19A"].open(encoding="utf-8-sig", newline="") as src:
        duration = {
            i: round(D * Decimal(r["Duration"]))
            for i, r in enumerate(csv.DictReader(src), 2)
        }
    rec, role, times = {}, {}, {}
    pool = defaultdict(list)
    for k, rows in recs.items():
        for i, w, q in rows:
            rec[i], role[i], times[i] = k, w, q
            if (
                len(q) >= 4
                and min(np.diff(q)) > 0
                and abs(q[-1] - q[0] - duration[i]) <= 5000
            ):
                pool[k[:5], len(q)].append(i)
    onset = {i: t[0] for i, t in times.items()}
    # Neighbours keyed by the other deployment. Reciprocal singleton edges only.
    adjacent = defaultdict(set)
    for rows in pool.values():
        gaps = np.array([np.diff(times[i]) for i in rows])
        for i, intervals in zip(rows, gaps):
            for ix in np.flatnonzero(np.max(abs(gaps - intervals), axis=1) <= 20000):
                j = rows[ix]
                if rec[i][:6] != rec[j][:6]:
                    adjacent[i, rec[j][:6]].add(j)
    paired = defaultdict(list)
    for (i, t), options in list(adjacent.items()):
        s = rec[i][:6]
        if len(options) == 1 and s < t:
            (j,) = options
            if adjacent[j, s] == {i}:
                paired[rec[i], rec[j]].append((i, j))
    verified = set()
    for rows in paired.values():
        if len(rows) >= 3:
            delta = [onset[i] - onset[j] for i, j in rows]
            for k, p in enumerate(rows):
                if abs(delta[k] - median(delta[:k] + delta[k + 1 :])) <= H:
                    verified.add(p)
    uses = Counter(i for p in verified for i in p)
    keep = {p for p in verified if all(i not in flags and uses[i] == 1 for i in p)}
    print(
        "raw unique timed credited-or-external",
        sum(map(len, adjacent.values())) // 2,
        sum(map(len, paired.values())),
        len(verified),
        len(keep),
    )

    @lru_cache(maxsize=3)
    def trace(tag):
        return check.read_trace(paths[tag], tag)

    def back(i):
        return [
            t - onset[i]
            for j, _, q in recs[rec[i]]
            if j != i and q[0] <= onset[i]
            for t in q
        ]

    def next_id(i):
        future = sorted(
            (q[0] - onset[i], j) for j, _, q in recs[rec[i]] if q[0] > onset[i]
        )
        if (
            future
            and H <= future[0][0] <= 3 * D
            and (len(future) == 1 or future[1][0] != future[0][0])
        ):
            return future[0][1]

    def values(i):
        clock, _, stop, (a, m) = trace(rec[i][2:6])
        t = onset[i]
        if t < 55 * H or t >= stop * D:
            return
        mask = (clock >= t - 55 * H) & (clock < t)
        if not np.isfinite(a[mask]).all():
            return
        ta = clock[mask] - t

        def sign(offset, short=False, magnetic=False):
            width = D // 2 if short else D
            return compare((ta, (m if magnetic else a)[mask]), width, (offset - 2) * H)

        return sign

    seen = [json.loads(line) for line in log.read_text().splitlines()]
    recorded = {tuple(e["rows"]): e for e in seen}
    assert len(recorded) == len(seen)
    out = []
    for i, j in sorted(keep):
        past = back(i), back(j)
        if any(not q or max(q) >= -22 * H for q in past):
            continue
        a, b = values(i), values(j)
        if not a or not b:
            continue
        e = recorded.pop((i, j))
        assert e["tags"] == [rec[i][:6], rec[j][:6]] and e["section"] == [
            rec[i],
            rec[j],
        ]
        assert e["first"] == role[i] - role[j] and e["at"] == [onset[i], onset[j]]
        u, v = next_id(i), next_id(j)
        flip = (
            role[i] != role[j]
            and (u, v) in keep
            and (role[u], role[v]) == (role[j], role[i])
        )
        assert e["reply"] == ([u, v] if flip else [])
        assert e["clear"] == (max(past[0] + past[1]) < -52 * H)
        assert e["after"] == bool(
            flip and onset[u] > times[i][-1] and onset[v] > times[j][-1]
        )
        direct, shorter = [], []
        for x, y in [(0, 0), (-1, 0), (1, 0), (0, -1), (0, 1), (-3, -3)]:
            direct.extend([[a(x), b(y)], [a(x - 30), b(y - 30)]])
            if x != -3:
                shorter.append(
                    [a(x, True) * b(y, True) > 0, a(x - 10, True) * b(y - 10, True) > 0]
                )
        assert direct == e["signs"]
        e["half"] = shorter
        e["mag"] = [a(t, magnetic=True) * b(t, magnetic=True) > 0 for t in (0, -30)]
        e["prior"] = any(-52 * H <= k < -32 * H for k in past[0] + past[1])
        e["both"] = [x * y > 0 for x, y in direct[:2]]
        e["repeat"] = (
            role[i] != role[j]
            and (u, v) in keep
            and (role[u], role[v]) == (role[i], role[j])
        )
        e["overlap"] = e["repeat"] and (
            onset[u] <= times[i][-1] or onset[v] <= times[j][-1]
        )
        assert e["same"] == ([u, v] if e["repeat"] else [])
        out.append(e)
        if flip:
            assert e["delay"] == [onset[u] - onset[i], onset[v] - onset[j]]
            print(
                "switch",
                i,
                j,
                u,
                v,
                "post gaps ms",
                (onset[u] - times[i][-1]) / 10000,
                (onset[v] - times[j][-1]) / 10000,
                "near early",
                direct[:2],
                "half",
                shorter[0],
                "mag",
                e["mag"],
                "prior clicks",
                e["prior"],
            )
    assert not recorded
    print("checked", len(out), "events,", len(out) * 12, "sign pairs")
    return out


def repetitions(events):
    def counts(rows):
        return (
            len(rows),
            sum(e["both"][0] for e in rows),
            sum(e["half"][0][0] for e in rows),
        )

    rep = [r for r in events if r["repeat"]]
    flip = [r for r in events if r["reply"]]
    print(
        "repeat total, original and shorter agreements",
        counts(rep),
        "overlap",
        sum(e["overlap"] for e in rep),
    )
    cells = defaultdict(list)
    for r in rep + flip:
        cells[tuple(r["section"]), r["first"]].append(r)
    for key, rows in sorted(cells.items()):
        print(
            "cell",
            key,
            "switch",
            counts([e for e in rows if e["reply"]]),
            "repeat",
            counts([e for e in rows if e["repeat"]]),
        )


def report(label, rows):
    days = defaultdict(list)
    for e in rows:
        days[e["tags"][0][:5]].append(e)

    def rates(block):
        return np.mean([e["both"] for e in block], axis=0)

    def diff(x):
        return x[0] - x[1]

    near, original, grouped, first, perm, half, mag = [], [], [], [], [], [], []
    for day, events in sorted(days.items()):
        sections, cells = defaultdict(list), defaultdict(list)
        for e in events:
            sections[tuple(e["section"])].append(e)
            cells[tuple(e["tags"]), e["first"]].append(e["signs"][0])
        base = 0
        for g in cells.values():
            base += sum(
                sum(pair[0] == s for pair in g) * sum(pair[1] == s for pair in g)
                for s in (-1, 1)
            ) / len(g)
        perm.append(base / len(events))
        near.append(rates(events))
        grouped.append(np.mean([rates(v) for v in sections.values()], axis=0))
        start = [min(v, key=lambda e: e["at"]) for v in sections.values()]
        first.append(rates(start))
        original.extend(start)
        mag.append(np.mean([e["mag"] for e in events], axis=0))
        half.append(np.mean([e["half"] for e in events], axis=0))
        print(
            label,
            day,
            len(events),
            "rec",
            len(sections),
            "prior",
            sum(e["prior"] for e in events),
            "near earlier",
            np.sum([e["both"] for e in events], axis=0),
            "half",
            np.sum([e["half"][0] for e in events], axis=0),
            "mag",
            np.sum([e["mag"] for e in events], axis=0),
        )

    def avg(a):
        return np.round(np.mean(a, axis=0), 6)

    print(
        label,
        "date",
        avg(near),
        "re-paired",
        avg(perm),
        "rec",
        avg(grouped),
        "first",
        avg(first),
        "first counts",
        len(original),
        np.sum([e["both"] for e in original], axis=0),
        "half",
        avg(half)[0],
        "half shifts",
        np.round(list(map(diff, np.mean(half, axis=0))), 6),
        "mag",
        avg(mag),
    )


if __name__ == "__main__":
    events = audit(Path(sys.argv[1]), Path(sys.argv[2]))
    repetitions(events)
    report("exchange", [e for e in events if e["reply"]])
    report("single", [e for e in events if e["first"]])
    report("external", [e for e in events if not e["first"]])
