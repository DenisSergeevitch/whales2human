"""T-330. Rebuild T-246 comparisons after translating one complete tag."""
from collections import Counter, defaultdict
from functools import cache
from itertools import combinations
from pathlib import Path
import sys

from .buzz_ends import ORIGIN, SPAN, Row, decisions, read, score


def rebuild(day, marks, offsets):
    """Sweep sampled times rather than scanning all A marks at each decision."""
    lo, hi = (1000*x for x in SPAN[day])
    streams = {}
    for k in ORIGIN:
        if k.startswith(day):
            d = offsets.get(k, 0)*1000
            streams[k] = [(s+d, e+d, key) for s, e, key in marks[k]]
    rows = []
    for k, seq in streams.items():
        donors = sorted(m for j, other in streams.items() if j != k for m in other)
        times = sorted((t, s, e, b) for s, e, b in seq if s >= lo
                       for t in range(s+5000, min(e, hi-4999), 5000))
        i, active = 0, []
        for t, s, e, b in times:
            while i < len(donors) and donors[i][0] <= t-5000:
                active.append(donors[i])
                i += 1
            active = [m for m in active if m[1] > t-5000]
            if not active or (len(active) > 1 and active[-2][0] == active[-1][0]):
                continue
            start, end, a = active[-1]
            r = Row(b, a, (t-s)//1000, start <= t-10000, end <= t-2000,
                    e <= t+5000, None, None)
            rows.append((r, s, t+5000))
    return rows


def pack(pairs, guard):
    """Maximum independent set in the graph of conflicting comparisons."""
    def overlap(p, q):
        return any(max(a, c) < min(b, d) for _, a, b in p for _, c, d in q)

    usable, keys = [], []
    for p in pairs:
        marks = {k for r, _, _ in p for k in (r.a, r.b)}
        if len(marks) != 4 or (guard and overlap(p[:1], p[1:])):
            continue
        usable.append(p)
        keys.append(marks)
    conflicts = [1 << i for i in range(len(usable))]
    for i, j in combinations(range(len(usable)), 2):
        if keys[i] & keys[j] or (guard and overlap(usable[i], usable[j])):
            conflicts[i] |= 1 << j
            conflicts[j] |= 1 << i

    @cache
    def solve(mask):
        if not mask:
            return ()
        i = (mask & -mask).bit_length()-1
        take = (i,) + solve(mask & ~conflicts[i])
        if (mask & conflicts[i]).bit_count() == 1:
            return take
        return max(take, solve(mask ^ (1 << i)), key=len)

    return [usable[i] for i in solve((1 << len(usable))-1)]


def compare(rows, verbose):
    groups = defaultdict(list)
    for x in rows:
        r = x[0]
        groups[r.b[:9], r.a[:9], r.age, r.old].append(x)
    wins, losses = [], []
    ties = 0
    for group in groups.values():
        for p in group:
            if not p[0].cue:
                continue
            for q in group:
                if q[0].cue:
                    continue
                if p[0].hit == q[0].hit:
                    ties += 1
                else:
                    (wins if p[0].hit else losses).append((p, q))
    counts = []
    for guard in (False, True):
        for name, pairs in (("win", wins), ("loss", losses)):
            chosen = pack(pairs, guard)
            counts.append(len(chosen))
            if verbose:
                for pair in chosen:
                    print("witness", guard, name, *(f"{r.b}/{r.a}/{r.age}" for r, _, _ in pair))
    return len(rows), ties, len(wins), len(losses), *counts, len(pack(wins+losses, False))


def tail(dists, target):
    total = Counter({0: 1})
    for dist in dists:
        out = Counter()
        for i, n in total.items():
            for j, m in dist.items():
                out[i+j] += n*m
        total = out
    hits = sum(v for s, v in total.items() if s >= target)
    return hits, total.total(), round(hits/total.total(), 7)


def strict(marks, paired, details):
    """Post-score check. Break every relative clock in the trio."""
    trio = [k for k in ORIGIN if k.startswith("199")]
    for fixed in trio:
        a, b = sorted(set(trio)-{fixed})
        for d in range(-150, 151):
            if abs(d) < 30:
                continue
            values = compare(rebuild("199", marks, {a: d, b: -d}), False)
            if details:
                print("trio", fixed, d, *values)
            paired["199"].append((fixed, d, values))
    dists = []
    states = {(0, 0, 0, False, False): (1, [])}
    for day in SPAN:
        dists.append(Counter(v[4]-v[5] for _, _, v in paired[day]))
        nxt = {}
        for tag, d, v in paired[day]:
            for (n, a, dates, win, loss), (count, path) in states.items():
                key = (min(6, n+v[2]+v[3]), min(3, a+v[8]),
                       min(2, dates+(v[2]+v[3] > 0)), win or v[2] > 0, loss or v[3] > 0)
                prev, example = nxt.get(key, (0, path+[(tag, d, v)]))
                nxt[key] = prev+count, example
        states = nxt
    hits, total, fraction = tail(dists, 3)
    print("all pairs", hits, total, fraction)
    count, example = states.get((6, 3, 2, True, False), (0, []))
    print("no losses", count, total, round(count/total, 7), example)
    eligible = sum(n for key, (n, _) in states.items() if key[:3] == (6, 3, 2))
    reverse = states.get((6, 3, 2, False, True), (0, []))[0]
    print("eligible", eligible, "wins", count, count/eligible, "losses", reverse, reverse/eligible)


def main(path, details):
    marks, bins = read(path)
    counts = defaultdict(Counter)
    actual = {}
    paired = defaultdict(list)
    for day in SPAN:
        old, omitted = decisions(day, marks, bins)
        print("original", day, dict(omitted), score(old))
        settings = [(k, d) for k in ORIGIN if k.startswith(day)
                    for d in range(-300, 301) if abs(d) >= 30]
        lo, hi = (1000*s for s in SPAN[day])
        for tag, d in [("-", 0)] + settings:
            all_rows = rebuild(day, marks, {tag: d})
            if not d:
                assert sorted(r[:6] for r in old) == sorted(r[:6] for r, _, _ in all_rows)
            for margin in (0, 300):
                rows = [x for x in all_rows if x[1] >= lo+1000*margin and x[2] <= hi-1000*margin]
                values = compare(rows, not d)
                if d and day != "199" and not margin:
                    paired[day].append((tag, d, values))
                if details or not d:
                    print("setting", day, tag, d, margin, *values)
                n, ties, w, l, a, b, c, e, _ = values
                counts[day, margin, "pairs"][ties+w+l > 0] += int(d != 0)
                counts[day, margin, "discordant"][w+l > 0] += int(d != 0)
                for name, value in (("raw", w-l), ("disjoint", a-b), ("windows", c-e)):
                    key = day, margin, name
                    if d:
                        counts[key][value] += 1
                    else:
                        actual[key] = value
        for margin in (0, 300):
            print("empty", day, margin, counts[day, margin, "pairs"][False],
                  counts[day, margin, "discordant"][False], len(settings))
    for margin in (0, 300):
        for name in ("raw", "disjoint", "windows"):
            for size in (1, 2, 3):
                for days in combinations(SPAN, size):
                    keys = [(day, margin, name) for day in days]
                    goal = sum(actual[k] for k in keys)
                    print("tail", margin, name, "+".join(days), goal,
                          *tail([counts[k] for k in keys], goal))
    strict(marks, paired, details)


if __name__ == "__main__":
    main(Path(sys.argv[1]), "--rows" in sys.argv)
