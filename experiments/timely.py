"""T-390. Deadline-preserving third-gap ratio assignments for T-384."""
import argparse
import sys
from bisect import bisect_left
from collections import Counter, defaultdict
from fractions import Fraction as F
from pathlib import Path
from statistics import mean

sys.path.insert(0, str(Path(__file__).resolve().parent))
import third_gap as tg

MS = tg.MS
LOW, HIGH = F(1, 4), F(2)


def ratio(a):
    return F(2*a.gaps[2], sum(a.gaps[:2]))


def error(r, base, raw=None):
    p = round(base[r.b.key]*MS)
    if raw is not None:
        target = F(sum(r.b.gaps[:2]), 2)*min(HIGH, max(LOW, raw))
        p = min(500*MS, (3*p+target)/4)
    return F(abs(p-min(500*MS, r.b.gaps[2])), MS)


def marginals(limits, values):
    """Row i receives column j. The limits are in ascending order."""
    remain = [F(1)]*len(values)
    matrix = []
    ways = 1
    for i, limit in enumerate(limits):
        choices = sum(x <= limit for x in values)-i
        assert choices >= 1
        ways *= choices
        row = [p/choices if x <= limit else F(0) for p, x in zip(remain, values)]
        assert sum(row) == 1 and row[i] > 0
        matrix.append(row)
        remain = [p-q for p, q in zip(remain, row)]
    assert all(sum(col) == 1 for col in zip(*matrix))
    return matrix, ways


def group(events, recording, base, guard, counts, details):
    uses = defaultdict(list)
    for r in events:
        uses[r.a].append(r)
    deadline = {a: min(r.b.clicks[2] for r in rows)-guard*MS for a, rows in uses.items()}
    limit = {a: F(2*(deadline[a]-a.clicks[2]), sum(a.gaps[:2])) for a in uses}
    slots = sorted(uses, key=lambda a: (limit[a], a.key))
    values = list(map(ratio, slots))
    n = len(slots)
    weights, ways = marginals([limit[a] for a in slots], values)
    counts["slots"] += n
    counts["edges"] += n*(n-1)
    counts["singleton"] += n == 1
    if details:
        print("group", guard, slots[0].rec, n, ways)
    safe = []
    for i, a in enumerate(slots):
        other = sorted(t for c in recording if c != a for t in c.clicks)
        row = []
        for j, raw in enumerate(values):
            arrival = a.clicks[2]+raw*F(sum(a.gaps[:2]), 2)
            timely = arrival <= deadline[a]
            assert timely == (raw <= limit[a])
            minimum = 0 if raw <= LOW else min(raw, HIGH)
            counts["late"] += not timely
            counts["unavoidable"] += minimum > limit[a]
            counts["blocked"] += timely and weights[i][j] == 0
            k = bisect_left(other, arrival-2*MS)
            clear = k == len(other) or other[k] > arrival+2*MS
            before = len(a.clicks) < 5 or arrival < a.clicks[4]
            row.append(timely and clear and before)
            if details and not timely:
                print("late", guard, a.key, slots[j].key, float((arrival-deadline[a])/MS),
                      int(minimum > limit[a]))
        safe.append(row)
    for i, a in enumerate(slots):
        swap = [j for j in range(n) if j == i or (safe[i][j] and safe[j][i])]
        counts["swappable"] += len(swap) > 1
        counts["forced"] += weights[i][i] == 1
        counts["movable"] += weights[i][i] < 1
        counts["different"] += any(w and min(HIGH, max(LOW, v)) != min(HIGH, max(LOW, values[i]))
                                   for w, v in zip(weights[i], values))
        for r in uses[a]:
            loss = [error(r, base, v) for v in values]
            actual = loss[i]
            unrestricted = mean(loss)
            timely = sum(w*e for w, e in zip(weights[i], loss))
            strict = mean(loss[j] for j in swap)
            original = [error(r, base, ratio(s.a)) for s in events if s != r]
            rotated = mean(original) if original else actual
            scores = (error(r, base), actual, rotated, unrestricted, timely, strict)
            counts["better"] += actual < timely
            counts["worse"] += actual > timely
            if details:
                print("trial", guard, a.key, r.b.key, len(uses[a]), len(swap),
                      float(weights[i][i]), *map(float, scores))
            yield scores


def evaluate(recs, tests, base, guard, details):
    daily = []
    total = Counter()
    for tag in tg.TAGS:
        groups = defaultdict(list)
        losses = []
        counts = Counter()
        for r in tests:
            if r.b.tag != tag:
                continue
            if r.ratio is not None and r.lead >= guard*MS:
                groups[r.b.rec].append(r)
                counts["updates"] += 1
            else:
                losses.append((error(r, base),)*6)
        for rec, events in sorted(groups.items()):
            losses.extend(group(events, recs[rec], base, guard, counts, details))
        avg = tuple(map(mean, zip(*losses)))
        daily.append(avg)
        total.update(counts)
        total["dates movable"] += counts["movable"] > 0
        print("counts", guard, tag, dict(counts))
        print("score", guard, tag, len(losses), *map(float, avg), float(avg[4]-avg[1]))
    print("total", guard, dict(total))
    overall = tuple(map(mean, zip(*daily)))
    print("overall", guard, *map(float, overall), float(overall[4]-overall[1]))
    print("days better", guard, sum(d[4] > d[1] for d in daily))
    for tag, skip in zip(tg.TAGS, range(len(daily))):
        print("omit", guard, tag, float(mean(d[4]-d[1] for i, d in enumerate(daily) if i != skip)))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("path", type=Path)
    parser.add_argument("--details", action="store_true")
    args = parser.parse_args()
    recordings = tg.read(args.path)
    pool, tests = tg.screen(recordings)
    base = tg.baseline(pool, tests)
    assert len(pool) == 849 and len(tests) == 293
    for guard in (20, 100):
        evaluate(recordings, tests, base, guard, args.details)
