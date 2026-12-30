"""Recount from the pinned columns with time searches, then stress the outcomes."""

import sys
from bisect import bisect_left, bisect_right
from collections import Counter
from datetime import UTC, datetime
from math import fsum, isfinite
from pathlib import Path
from statistics import mean

sys.path.insert(0, str(Path(__file__).resolve().parent))
import run

M = 60_000


def profile(rows, times, s):
    pre = bisect_right(times, s - M)
    known = bisect_right(times, s + 30_000)
    first = bisect_left(times, s + 90_000)
    if pre < 3 or first + 4 > len(rows):
        return
    history = rows[pre - 3 : known]
    future = rows[known : first + 4]
    if not all(r.ok and isfinite(r.strokes) for r in history + future):
        return
    if not all(isfinite(r.depth) and isfinite(r.buzz) for r in history):
        return
    if history[2].depth < 50:
        return
    flag = [int(bool(r.buzz or r.added)) for r in history]
    features = []
    for i in [0, 1, 2, -1]:
        features.extend([history[i].depth / 200, history[i].strokes / 5, flag[i]])
    features.append((history[-1].depth - history[0].depth) / 50)
    cutoff = sorted(r.strokes for r in history[:3])[1] + 2
    tail = rows[first - 1 : first + 4]

    # The first element is the bin immediately before the first target.
    def onset(extra=-1):
        above = "".join(str(int(r.strokes + (i == extra) >= cutoff)) for i, r in enumerate(tail))
        j = above.find("011")
        return tail[j + 1].ms if j >= 0 else None

    high = [r.strokes >= cutoff for r in rows[pre - 1 : first + 4]]
    j = next((k for k in range(len(high) - 4, len(high) - 1) if high[k]), None)
    if j is None:
        kind = "none"
    elif high[j - 1]:
        kind = "from_before" if all(high[:j]) else "continued"
    else:
        kind = "confirmed" if high[j + 1] else "isolated"
    return (any(flag[1:3]), features, onset, history[0].Index, tail[-1].Index, kind)


def score(p, q):
    if p is None or q is None:
        return int(p is None) - int(q is None)
    return int(p - q >= M) - int(q - p >= M)


def recount(f):
    f = f.rename(columns={"add": "added"})
    series = {}
    for tag, g in f.groupby("tag", observed=True):
        series[tag] = list(g.itertuples()), list(g.ms)
        full = g.ok & g.buzz.notna()
        if not tag.endswith("255d"):
            full &= g.strokes.notna() & g.depth.notna()
            n = g.strokes[full]
            print(tag, "stroke range", n.min(), n.max(), "positive", (n > 0).sum())
        t = g.ms[full]
        print(
            tag,
            "baseline valid (buzz, depth, strokes)",
            *(g.loc[g.ok, c].count() for c in ["buzz", "depth", "strokes"]),
            "span UTC",
            *(datetime.fromtimestamp(v / 1000, UTC).isoformat() for v in (t.min(), t.max() + M)),
        )
    rows = {}
    tests = Counter()
    starts = Counter()
    dual = Counter()
    firsts = Counter()
    coverage = set()
    for tag, (a, _) in series.items():
        if tag.startswith("sw19") and tag[-1] != "d":
            continue
        for donor in a:
            if not donor.ok or not isfinite(donor.buzz):
                continue
            pair = [(b, profile(*series[b], donor.ms)) for b in series if b != tag]
            if any(x is None for b, x in pair) or sum(x[0] for b, x in pair) != 1:
                continue
            (p, u), (q, v) = sorted(pair, key=lambda x: x[1][0], reverse=True)
            side = p[-1] + q[-1]
            y = score(u[2](), v[2]())
            mark = int(donor.buzz > 0)
            rows[donor.Index] = (mark, side, u[1] + v[1], y)
            if u[2]() is not None and v[2]() is not None:
                dual[mark, y] += 1
            if not mark:
                continue
            for b, x in pair:
                firsts[x[5]] += 1
                coverage.update((b, i) for i in range(x[3], x[4] + 1))
                if x[2]() is not None:
                    starts[b, x[2]()] += 1
            for k in range(2):
                for i in range(1, 5):
                    a1, a2 = u[2](i if k == 0 else -1), v[2](i if k == 1 else -1)
                    tests["trials"] += 1
                    if (u, v)[k][2]() is None:
                        tests["absent"] += 1
                        tests["created"] += int((a1, a2)[k] is not None)
                    tests["change"] += int(score(a1, a2) != y)
    print("both rise (mark, order)", dict(dual), "first highs", dict(firsts))
    print("marked coverage by peer", sorted(Counter(b for b, _ in coverage).items()))
    print("onsets total / distinct", sum(starts.values()), len(starts), dict(tests))
    return rows


def verify(train, test, main_train, main_test):
    assert set(test) == {c.pos for c in main_test}
    gaps = []
    saved = []
    last = {}
    zero = []
    for c, h in zip(main_test, run.forecast(main_train, main_test)):
        mark, side, x, y = test[c.pos]
        assert (mark, side, x, y) == (c.marked, c.sides, c.features, c.y)

        def distance(idx, current=x):
            return fsum(abs(a - b) for a, b in zip(current, train[idx][2])), idx

        nearest = sorted(train, key=distance)[:20]
        base = mean(train[i][3] for i in nearest)
        assert base == h, (c.pos, base, h)
        step = min(1, base + 0.2)
        delta = (y - base) ** 2 - (y - step) ** 2
        if not mark:
            zero.append(delta)
            continue
        gaps.append(((y - base) ** 2, (y - step) ** 2))
        if c.time - last.get(c.tag, 0) >= 6 * M:
            last[c.tag] = c.time
            saved.append(delta)
    print("verified", len(test), len(gaps), *map(mean, zip(*gaps)))
    print("six-minute", len(saved), mean(saved), "zeros", len(zero), mean(zero))


if __name__ == "__main__":
    if not __debug__:
        sys.exit("Run without -O so comparison checks stay active.")
    frames = list(run.sources(Path(sys.argv[1])))
    alternate = [recount(f) for f in frames]
    primary = [run.cases(run.tracks(f, "repair")) for f in frames]
    for j in (0, 1):
        verify(alternate[1 - j], alternate[j], primary[1 - j], primary[j])
