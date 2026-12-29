"""T-1362: issue warnings from past marks and plotted depths, then grade."""

import hashlib
import math
import re
import sys
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from pathlib import Path

from pypdf import PdfReader

ORIGIN = {"a": 40164, "b": 37731, "c": 38055}
START = 55200
RULES = ("own", "schedule", "sound", "delayed", "first")


def read(table, plot):
    for path, digest in [
        (table, "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2"),
        (plot, "764f42ccabc5e98badad5d228d0218704b97c6f7f75de16ca23ab0a7522da963"),
    ]:
        with open(path, "rb") as f:
            if hashlib.file_digest(f, "sha256").hexdigest() != digest:
                raise ValueError(f"Wrong release: {Path(path).name}")
    marks = {a: set() for a in ORIGIN}
    with open(table) as f:
        for line in f:
            if "sw02_254" in line:
                _, s, name, _ = line.split()
                a = name.strip('"')[-1]
                if a in marks and (t := float(s) + ORIGIN[a]) >= START:
                    marks[a].add(t)
    # Rectangle centres from T-344 (experiments/measured_check.py).
    stream = PdfReader(plot).pages[378]["/Resources"]["/XObject"]["/Fm0"].get_data()
    series = []
    for block in re.findall(rb"(?:(?:[\d.]+ ){4}re\nf\n)+", stream)[:3]:
        dots = {}
        for record in block.splitlines()[::2]:
            x, y, _, h = map(float, record.split()[:4])
            dots[x] = (1829.88 - y - h / 2) * 800 / (1829.88 - 1029.55)
        series.append(dots)
    assert list(map(len, series)) == [13739, 13749, 13743]
    grid = {x: 40182 + 3 * i for i, x in enumerate(sorted(series[1]))}
    depths = {
        a: {grid[x]: z for x, z in dots.items() if grid[x] >= START}
        for a, dots in zip(ORIGIN, series)
    }
    return {a: sorted(ts) for a, ts in marks.items()}, depths, max(grid.values())


def trains(times):
    for i, t in enumerate(times):
        if t < START + 300 or (i and t - times[i - 1] <= 300):
            continue
        chunk = times[i : i + 10]
        if len(chunk) == 10 and chunk[-1] < t + 60:
            yield chunk


def copied(chunk, times, cutoff):
    def near(t):
        j = bisect_left(times, t - 0.5)
        return j < len(times) and times[j] <= min(cutoff, t + 0.5)

    return sum(map(near, chunk)) >= 8


def issue(marks, depths, end, *, tags="abc", travel=1, shift=0, guard=True, veto=False):
    candidates = defaultdict(list)
    for a in tags:
        for chunk in trains(marks[a]):
            for rule, cue in (
                ("sound", chunk[-1]),
                ("delayed", chunk[-1] + 120),
                ("first", chunk[0]),
            ):
                t = 3 * math.ceil((cue + shift + travel) / 3)
                candidates[t].append((rule, a, chunk))

    runs = {}
    streak = Counter()
    counts = Counter()
    for t in range(START, end + 1, 3):
        for a in tags:
            z = depths[a].get(t)
            if z is None:
                streak[a] = 0
            elif z < 10:
                streak[a] = min(0, streak[a]) - 1
            else:
                streak[a] = max(0, streak[a]) + 1
        for b in tags:
            if streak[b] == -1:
                counts["shallow runs"] += 1
            if streak[b] > -21:
                continue
            run = runs.setdefault((b, t + 3 * (1 + streak[b])), {})
            rising = depths[b][t] - depths[b][t - 15] >= 2
            if veto and rising:
                continue
            if streak[b] == -21:
                run["own"] = (t, b, rising)
            for a in tags:
                if streak[a] == 41 and depths[a].get(t - 123, math.inf) < 10:
                    run.setdefault("schedule", (t, a, rising))
            for rule, a, chunk in candidates[t]:
                if streak[a] <= 0:
                    continue
                counts[rule] += 1
                if guard and copied(chunk, marks[b], t - shift):
                    counts[rule + " veto"] += 1
                    continue
                run.setdefault(rule, (t, a, rising))
    return runs, counts


def grade(series, t):
    follow = [series.get(t + i) for i in range(3, 151, 3)]
    if None in follow:
        return None
    return next((t + 3 * i + 3 for i in range(40) if min(follow[i : i + 11]) >= 10), 0)


def show(label, runs, depths):
    print(label, len(runs), "runs. hits/false/missing/repeats/net")
    for rule in RULES if label == "main" else RULES[:-1]:
        hits, false, missing = [], 0, 0
        for (b, _), run in runs.items():
            if rule not in run:
                continue
            t, _a, _rising = run[rule]
            result = grade(depths[b], t)
            if result is None:
                missing += 1
            elif result:
                hits.append((b, result))
            else:
                false += 1
        n = len(hits)
        print(rule, n, false, missing, n - len(set(hits)), n - false)


def main(table, plot):
    marks, depths, end = read(table, plot)
    for a in marks:
        print(
            a,
            len(marks[a]),
            "marks",
            len(list(trains(marks[a]))),
            "trains",
            (end - START) // 3 + 1 - len(depths[a]),
            "depth holes",
        )
    runs, counts = issue(marks, depths, end)
    print(dict(counts))
    show("main", runs, depths)
    print("B/run, rule, issuer, warning tick, rising, result (seconds or X/?)")
    for (b, start), run in sorted(runs.items()):
        for rule, (t, a, rising) in run.items():
            y = grade(depths[b], t)
            print(
                b,
                start,
                rule,
                a,
                t,
                int(rising),
                y - t if y else "X" if y == 0 else "?",
            )
            if rule == "sound" and y:
                print("rise (m)", round(depths[b][t] - depths[b][t - 15], 3))
    # Post-score: is a difference just due to abstaining on different runs?
    for control in ("own", "schedule", "delayed"):
        pairs = Counter()
        for (b, _), run in runs.items():
            if "sound" in run and control in run:
                y = tuple(grade(depths[b], run[r][0]) for r in ("sound", control))
                if None not in y:
                    pairs[tuple(map(bool, y))] += 1
        print("matched", control, dict(pairs))
    for label, options in [
        ("unguarded", {"guard": False}),
        ("veto", {"veto": True}),
        ("travel", {"travel": 2.5}),
        ("early", {"shift": -30}),
        ("late", {"shift": 30}),
        *[(tags, {"tags": tags}) for tags in ("ab", "ac", "bc")],
    ]:
        show(label, issue(marks, depths, end, **options)[0], depths)
    for t in {
        t for run in runs.values() for rule, (t, _, _) in run.items() if rule != "first"
    }:
        prefix = {a: times[: bisect_right(times, t)] for a, times in marks.items()}
        past = {a: {s: z for s, z in d.items() if s <= t} for a, d in depths.items()}
        check, _ = issue(prefix, past, t)
        assert set(check) == {key for key in runs if key[1] + 60 <= t}
        for key, run in check.items():
            assert {r: v for r, v in run.items() if r != "first"} == {
                r: v for r, v in runs[key].items() if r != "first" and v[0] <= t
            }
    print("Prefix check passed")


if __name__ == "__main__":
    main(*sys.argv[1:])
