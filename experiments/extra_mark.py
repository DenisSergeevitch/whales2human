"""Replay the extra-mark plan on the pinned S02 CSV. Keep JSON outside the tree."""
import csv
import hashlib
import json
import math
import sys
from collections import Counter, defaultdict
from datetime import date
from decimal import Decimal
from itertools import pairwise
from pathlib import Path
from statistics import fmean, stdev

SHA = "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"


def select(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA:
        raise ValueError("Expected Pacific v2")
    days = defaultdict(lambda: {5: {}, 6: {}})
    excluded = defaultdict(list)
    with path.open(encoding="utf-8-sig", newline="") as f:
        for line, row in enumerate(csv.DictReader(f), 2):
            n, clan, day = int(row["nclicks"]), row["clan_name"], row["date"]
            if n not in (5, 6):
                excluded["length"].append(line)
                continue
            if clan == "#N/A":
                excluded["clan"].append(line)
                continue
            try:
                date.fromisoformat(day)
            except ValueError:
                excluded["date"].append(line)
                continue
            # Integer ticks in sixths of a picosecond allow all three splits.
            gaps = tuple(Decimal(row[f"ICI{i}"]) * 6 * 10**12 for i in range(1, n))
            if min(gaps) < 180_000_000_000:
                excluded["gap"].append(line)
                continue
            assert all(v == int(v) for v in gaps)
            gaps = tuple(map(int, gaps))
            group = days[clan, day][n]
            if gaps in group:
                excluded["duplicate"].append(line)
            else:
                group[gaps] = line
    kept = {}
    for (clan, day), groups in days.items():
        if all(groups.values()):
            assert day not in kept
            kept[day] = clan, groups
        else:
            for group in groups.values():
                excluded["unpaired"].extend(group.values())
    assert len(kept) == 177
    return kept, {k: sorted(v) for k, v in excluded.items()}


def variation(gaps):
    return sum(abs(a - b) for a, b in pairwise(gaps))


def action(costs, threshold):
    best = min(costs)
    return costs.index(best) + 1 if best <= threshold and costs.count(best) == 1 else 0


def decide(gaps):
    before = variation(gaps)
    pairs = [a + b for a, b in pairwise(gaps)]
    costs = [variation(gaps[:i] + (pair,) + gaps[i+2:]) for i, pair in enumerate(pairs)]
    smooth = action(costs, before // 2) if before else 0
    short = action(pairs, sum(gaps) // 4)
    return smooth, short


def trials(gaps):
    if len(gaps) == 5:
        yield 0, gaps
    else:
        for i, gap in enumerate(gaps):
            for k in (2, 3, 4):
                first = gap * k // 6
                yield i + 1, gaps[:i] + (first, gap - first) + gaps[i+1:]


def score(clan, groups):
    actions = {}
    counts = Counter(fives=len(groups[5]), sixes=len(groups[6]))
    for group in groups.values():
        for gaps, line in group.items():
            codes = []
            for target, observed in trials(gaps):
                smooth, short = decide(observed)
                codes.append(f"{smooth}{short}")
                for rule, slot in (("smooth", smooth), ("short", short)):
                    if target:
                        counts[rule + "_edit"] += int(slot > 0)
                        counts[rule + "_hit"] += int(slot == target)
                    else:
                        counts[rule + "_false"] += int(slot > 0)
                if target:
                    for r in range(1, 4):
                        counts[f"r{r}_hit"] += int(smooth > 0 and (target - smooth) % 4 == r)
            actions[line] = "".join(codes)
    metrics = {"keep": .99}
    for name in ("smooth", "short", "r1", "r2", "r3"):
        base = "short" if name == "short" else "smooth"
        h = counts[name + "_hit"] / (12 * counts["fives"])
        e = counts[base + "_edit"] / (12 * counts["fives"])
        f = counts[base + "_false"] / counts["sixes"]
        metrics[name] = .99 * (1 - f) + .01 * h
        if name == base:
            metrics.update({name + "_H": h, name + "_E": e, name + "_F": f,
                            name + "_balanced": (1 - f + h) / 2})
    return dict(clan=clan, counts=dict(counts), actions=actions, metrics=metrics)


def means(days):
    return {key: round(fmean(d["metrics"][key] for d in days), 10)
            for key in days[0]["metrics"]}


def report(kept, excluded):
    daily = {day: score(*group) for day, group in sorted(kept.items())}
    days = list(daily.values())
    clans = sorted({d["clan"] for d in days})
    by_clan = {c: means([d for d in days if d["clan"] == c]) for c in clans}
    omit = {c: means([d for d in days if d["clan"] != c]) for c in clans}
    omit.update({day: means([d for key, d in daily.items() if key != day]) for day in daily})
    intervals = {}
    passes, fails = [], []
    for rival in ("keep", "short", "r1", "r2", "r3"):
        deltas = [d["metrics"]["smooth"] - d["metrics"][rival] for d in days]
        center = fmean(deltas)
        width = 1.96 * stdev(deltas) / math.sqrt(len(days))
        intervals[rival] = [round(x, 10) for x in (center - width, center, center + width)]
        margins = [m["smooth"] - m[rival] for m in omit.values()]
        passes.append(center > width and min(margins) > 0 and
                      all(m["smooth"] > m[rival] for m in by_clan.values()))
        fails.append(center < -width and max(margins) < 0)
    verdict = "REFUTED" if any(fails) else "CONFIRMED" if all(passes) else "INCONCLUSIVE"
    overall = means(days)
    for d in days:
        d["metrics"] = means([d])
    return dict(verdict=verdict, daily=daily, excluded=excluded, clans=by_clan,
                omit=omit, intervals=intervals, overall=overall)


if __name__ == "__main__":
    json.dump(report(*select(Path(sys.argv[1]))), sys.stdout, sort_keys=True)
    print()
