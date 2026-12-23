"""Time a pending gap before the next click. See pause-lead-plan.md."""
import runpy
import sys
from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
from itertools import accumulate
from pathlib import Path
from statistics import mean

W01 = runpy.run_path(str(Path(__file__).with_name("closing.py")))
TICK = 100_000_000  # 100 ms in nanoseconds
NAMES = ("dominica", "pacific", "may", "birth")


def inputs(name, path):
    if name == "may":
        for l in Path(__file__).with_name("inputs.sha256").read_text().splitlines():
            h, f = l.split()
            if f.startswith("S04/") and sha256((path/Path(f).name).read_bytes()).hexdigest() != h:
                raise ValueError(f)
    dates = defaultdict(list)
    for d, gaps, _ in W01["calls"](name, path):
        dates[d].append(tuple(accumulate((round(g*1e9) for g in gaps), initial=0)))
    return dict(sorted(dates.items()))


def alarms(t):
    # Click nine is the first instant the opening can be classified.
    if t[8]-t[7] >= TICK:
        return t[8], t[8]
    for k in range(9, len(t)):
        if t[k]-t[k-1] >= TICK:
            return t[k-1]+TICK, t[k]
    return t[-1]+TICK, None


def lead(t, when):
    return None if when is None else t[-1]-when


def hit(x, lower=TICK):
    return int(x is not None and lower <= x <= 3*TICK)


def count_table(dates):
    # Zero out alarms beyond each series. Fractions preserve exact ties.
    table = {}
    for d, calls in dates.items():
        correct = Counter()
        for t in calls:
            for k in range(8, len(t)):
                correct[k] += hit(t[-1]-t[k])
        table[d] = {k: Fraction(n, len(calls)) for k, n in correct.items()}
    return table


def select(table, held, omitted):
    scores = Counter()
    for d, row in table.items():
        if d not in (held, omitted):
            scores.update(row)
    if scores:
        return min(scores, key=lambda k: (-scores[k], k))
    return None


def score(dates, table, omitted=None, lower=TICK, details=False):
    by_day = {}
    total = Counter()
    for day, calls in dates.items():
        if day == omitted:
            continue
        k = select(table, day, omitted)
        wins = Counter()
        for n, t in enumerate(calls, 1):
            timer, heard = alarms(t)
            counter = t[k] if k is not None and k < len(t) else None
            leads = [lead(t, x) for x in (timer, heard, counter)]
            if details:
                print("call", day, n, k+1 if k is not None else "-",
                      *["-" if x is None else x for x in leads])
            for j, lag in enumerate(leads[:3 if k is not None else 2]):
                wins[j] += hit(lag, lower)
            total["late"] += timer > t[-1]
            total["end"] += timer == t[-1]
            total["calls"] += 1
        by_day[day] = [wins[j]/len(calls) for j in range(3 if k is not None else 2)]
        if details:
            print("day", day, len(calls), *[wins[j] for j in range(len(by_day[day]))])
        total.update(wins)
    avg = list(map(mean, zip(*by_day.values())))
    if omitted is None:
        print("hits", lower, len(by_day), dict(total), "equal dates", *avg)
    return [avg[0]-x for x in avg[1:]]


def run(name, path):
    dates = inputs(name, path)
    if not dates:
        raise ValueError(name)
    print("source", name)
    table = count_table(dates)
    print("primary gains", score(dates, table, details=True))
    print("50ms gains", score(dates, table, lower=TICK//2))
    if len(dates) > 1:
        largest = min(dates, key=lambda d: -len(dates[d]))
        jack = {d: score(dates, table, omitted=d) for d in dates}
        print("omit largest", largest, jack[largest])
        print("ranges", [(min(v), max(v)) for v in zip(*jack.values())])


if __name__ == "__main__":
    for source, folder in zip(NAMES, map(Path, sys.argv[1:]), strict=True):
        run(source, folder)
