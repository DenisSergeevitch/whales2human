"""T-4409. One fixed forecast and simultaneous bounds over all tied orders."""

from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal as D
from fractions import Fraction as Q
from functools import lru_cache
from itertools import groupby
from pathlib import Path
from statistics import mean
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import clock_join as clock

VARIANTS = ("main", "complete_join", "no_margin", "one_second", "all_earlier",
            "no_thinning", "binary", "single", "types")


@dataclass(frozen=True)
class Stamp:
    t: int
    labels: tuple
    done: D
    all_done: D


def band(n):
    return min(7, max(4, n))


def timeline(day, rows, mode, audit):
    valid, barriers = [], set()
    for e in rows:
        x = e.mark
        if x is None:
            audit["no_match"] += 1
        elif not e.valid(day):
            audit["invalid"] += 1
        elif mode == "types" and not x.kind:
            audit["no_type"] += 1
        else:
            valid.append(e)
            continue
        barriers.add(e.second)
    usable = valid if mode == "no_thinning" else clock.reduce_marks(valid, mode == "binary")
    audit["thinned"] += len(valid)-len(usable)
    keep = {e.mark.pos for e in usable}
    audit["barrier_stamps"] += len(barriers)
    complete_at = D(0)
    out = []
    for t, group in groupby(rows, lambda e: e.second):
        labels = []
        end = D(t)
        for e in group:
            x = e.mark
            if x is None or not e.valid(day):
                continue
            finish = t+x.duration
            complete_at = max(complete_at, finish)
            if x.pos in keep:
                if t in barriers:
                    audit["lost_at_barrier"] += 1
                else:
                    end = max(end, finish)
                    labels.append(x.kind if mode == "types" else band(x.n))
        if labels or t in barriers:
            out.append(Stamp(t, tuple(labels), end, complete_at))
    audit["usable_stamps"] += len(out)-len(barriers)
    audit["usable_calls"] += sum(len(s.labels) for s in out)
    return out


def forecast(history):
    """Use exactly four stamps. Neither the target nor its time enters here."""
    if len(history) != 4 or any(not s.labels for s in history):
        return None
    if any(b.t-a.t > 10 for a, b in zip(history, history[1:])):
        return None
    q = Counter()
    for s in history:
        r = {k: Q(n, len(s.labels)) for k, n in Counter(s.labels).items()}
        q.update(r)
    q = {k: v/4 for k, v in q.items()}
    p = {k: (7*v+r.get(k, 0))/8 for k, v in q.items()}
    assert sum(q.values()) == sum(p.values()) == 1
    return q, p, max(s.done for s in history)


def losses(law, targets):
    base = 1+sum(v*v for v in law.values())
    return tuple(base-2*law.get(t, 0) for t in targets)


def score(history, issued, target, mode):
    if target is None:
        return "day_end", None
    if target.t-history[-1].t > 10:
        return "later", None
    if not target.labels:
        return "barred", None
    if mode == "single" and any(len(x.labels) > 1 for x in [*history, target]):
        return "tie", None
    q, p, end = issued
    if mode == "all_earlier":
        end = history[-1].all_done
    if mode != "no_margin" and target.t-end <= (2 if mode == "one_second" else 1):
        return "overlap", None
    blind = losses(q, target.labels)
    recent = losses(p, target.labels)
    gains = tuple(a-b for a, b in zip(blind, recent, strict=True))
    return "scored", (min(gains), mean(gains), max(gains), mean(blind), mean(recent))


def endpoints(labels):
    if len(labels) == 1:
        return [(labels[0], labels[0])]
    return sorted({(x, y) for i, x in enumerate(labels)
                   for j, y in enumerate(labels) if i != j})


@lru_cache(maxsize=16384)
def ordered_gain(history, first):
    """Last calls in four history stamps and first in the target. Units of 1/1024."""
    counts = Counter(history)
    assert len(history) == 4
    q = {k: 8*v for k, v in counts.items()}
    p = {k: 7*v+4*(k == history[-1]) for k, v in counts.items()}
    return (sum(v*v-p[k]*p[k] for k, v in q.items())
            +64*(p.get(first, 0)-q.get(first, 0)))


def ordered(stamps, use):
    """Bounds for one common order in all overlapping windows of the date."""
    states = {(): (0, 0)}
    for i, s in enumerate(stamps):
        if not s.labels:
            assert i not in use
            states = {(): (min(x for x, _ in states.values()), max(y for _, y in states.values()))}
            continue
        nxt = {}
        for first, last in endpoints(s.labels):
            for hist, (lo, hi) in states.items():
                gain = ordered_gain(hist, first) if i in use else 0
                suffix = (*hist[-3:], last)
                a, b = nxt.get(suffix, (lo+gain, hi+gain))
                nxt[suffix] = min(a, lo+gain), max(b, hi+gain)
        states = nxt
    return (Q(min(a for a, _ in states.values()), 1024),
            Q(max(b for _, b in states.values()), 1024))


def evaluate(stamps, mode, coverage):
    scores = []
    use = set()
    for j in range(1, len(stamps)+1):
        history = stamps[max(0, j-4):j]
        issued = forecast(history)
        if issued is None:
            coverage["no_history"] += 1
            continue
        target = stamps[j] if j < len(stamps) else None
        name, result = score(history, issued, target, mode)
        coverage[name] += 1
        if result is not None:
            scores.append(result)
            use.add(j)
    if len(scores) < 10:
        coverage["scores_in_short_days"] += len(scores)
        return None
    n = len(scores)
    tied = sum(any(len(s.labels) > 1 for s in stamps[j-4:j+1]) for j in use)
    uncertain = sum(a != b for a, _, b, _, _ in scores)
    lo, hi = ordered(stamps, use)
    stats = tuple(mean(col) for col in zip(*scores))
    assert stats[1] == stats[3]-stats[4]
    if tied == 0:
        assert lo/n == hi/n == stats[0] == stats[1] == stats[2]
    return n, tied, uncertain, (*stats, lo/n, hi/n)


def show(counter):
    print(*(f"{k}={v}" for k, v in sorted(counter.items())))


def fmt(x):
    return f"{float(x):+.8f}"


def panel(days, size, mode):
    print("\n"+mode)
    audit, coverage, selected = Counter(), Counter(), {}
    for d, rows in sorted(days.items()):
        complete = (size[d] == len(rows) and all(e.mark and e.mark.day == d for e in rows))
        if mode == "complete_join" and not complete:
            audit["skipped_dates"] += 1
            continue
        audit["dates"] += 1
        audit["S7_rows"] += len(rows)
        stamps = timeline(d, rows, mode, audit)
        day = evaluate(stamps, mode, coverage)
        if day:
            selected[d] = day
    show(audit)
    show(coverage)
    assert coverage["scored"] == sum(x[0] for x in selected.values())+coverage["scores_in_short_days"]
    if not selected:
        print("No dates with ten scored windows")
        return
    print("Dates, windows, ties in window, ambiguous score", len(selected),
          *(sum(x[i] for x in selected.values()) for i in range(3)))
    averages = [mean(c) for c in zip(*(x[-1] for x in selected.values()))]
    print("Min, average, max gain | q,p loss | ordered min,max", *map(fmt, averages))
    lower = [x[-1][0] for x in selected.values()]
    print("Lower bound positive, zero, negative",
          sum(x > 0 for x in lower), lower.count(0), sum(x < 0 for x in lower))
    v = np.array(lower, float)
    draws = np.random.default_rng(4403).choice(v, (10000, len(v)), replace=True)
    lo, hi = np.percentile(draws.mean(1), [2.5, 97.5])
    print("Lower bound date bootstrap 95%", fmt(lo), fmt(hi))
    years = sorted({d[:4] for d in selected})
    if len(years) < 2:
        print("Single year. No leave-year-out check")
        return
    drop = [mean(x[-1][0] for d, x in selected.items() if d[:4] != y) for y in years]
    big = max(selected, key=lambda d: selected[d][0])
    smaller = mean(x[-1][0] for d, x in selected.items() if d != big)
    print("Years, drop-year min,max", len(years), fmt(min(drop)), fmt(max(drop)))
    print("Largest date windows, lower without it", selected[big][0], fmt(smaller))
    if mode == "main":
        passed = len(lower) >= 10 and averages[0] > 0 and min(drop) > 0 and lo > 0
        print("Pass", bool(passed))
        print("Chronological date rank, windows, ties, ambiguous score, min, mean, max")
        for i, (n, tied, uncertain, stats) in enumerate(selected.values(), 1):
            print(i, n, tied, uncertain, *map(fmt, stats[:3]))


if __name__ == "__main__":
    data, sizes = clock.load()
    for name in VARIANTS:
        panel(data, sizes, name)
