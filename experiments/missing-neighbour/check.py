"""A fixed-endpoint missing-neighbour audit. Run from repository root."""
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from csv import DictReader
from decimal import Decimal, InvalidOperation
from fractions import Fraction
from hashlib import sha256
from io import StringIO
from pathlib import Path
from statistics import mean
import sys

DAYS = dict(sw119="2014-04-29", sw078="2015-03-19", sw090="2015-03-31",
            sw091="2015-04-01", sw133="2016-05-12")
SHA = dict(S19A="17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
           dialogues="1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2",
           links="61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b")


def read(path, key):
    data = Path(path).read_bytes()
    if key == "links":
        data = data.replace(b"\r\n", b"\n")
    if sha256(data).hexdigest() != SHA[key]:
        raise ValueError(f"unexpected {key} version")
    return list(DictReader(StringIO(data.decode("utf-8-sig"))))


def panel(name, path, minimum=0):
    rows = read(path, name)
    streams = defaultdict(list)
    invalid = set()
    for line, r in enumerate(rows, 2):
        if minimum and int(r["nClicks"]) < minimum:
            continue
        rec = r["REC"].strip()
        tag = r.get("Tag") or rec[:6]
        if tag[:-1] not in DAYS or tag[-1] not in "ab" or not rec:
            continue
        try:
            t = Decimal(r["TsTo"])
        except InvalidOperation:
            t = Decimal("NaN")
        if not t.is_finite():
            invalid.add((tag, rec))
        streams[tag, rec].append((t, line))
    for key in invalid:
        del streams[key]
    by_line = {}
    for key, seq in streams.items():
        seq.sort()
        for t, line in seq:
            by_line[line] = key, t
    print(name, "rows", len(rows), "retained", len(by_line), "out", len(rows)-len(by_line),
          "invalid records", len(invalid), "included records", len(streams))
    edges = []
    degree = Counter()
    for r in read("tools/coda-pairs.csv", "links"):
        if r["table"] != name or {r["tag"][-1], r["other_tag"][-1]} != {"a", "b"}:
            continue
        a, b = int(r["line"]), int(r["other_line"])
        assert r["tag"][:-1] == r["other_tag"][:-1]
        degree.update((a, b))
        edges.append((a, b, r["part"] == "0" and not int(r["click_twice"] or 0)))
    other = {}
    for a, b, ok in edges:
        if ok and degree[a] == degree[b] == 1 and a in by_line and b in by_line:
            other[a], other[b] = b, a
    print("a/b links", len(edges), "clean", len(other)//2)
    return streams, by_line, other


def flags(seq, left, right, delta, hidden):
    """Direct strict interior tests. Endpoints are never evidence of a third onset."""
    a, b = left[0], right[0]
    if any(q != left and q != right and q[0] in (a, b) for q in seq) or a == b:
        return "tie"
    if b < a:
        return "reverse"
    rest = [t for t, line in seq if line not in hidden and line not in (left[1], right[1])]
    return any(a < t < a + delta for t in rest), any(a < t < b for t in rest)


def ranks(seq, left, right, delta, hidden):
    """Recount on the sorted full list, subtracting excluded indices."""
    times = [t for t, _ in seq]
    lo, hi = (q[0] for q in (left, right))
    if any(bisect_right(times, x)-bisect_left(times, x) != 1 for x in (lo, hi)):
        return "tie"
    if bisect_left(times, hi) < bisect_left(times, lo):
        return "reverse"

    def between(end):
        n = bisect_left(times, end) - bisect_right(times, lo)
        n -= sum(lo < t < end for t, line in seq if line in hidden or line == right[1])
        return n > 0
    return between(lo + delta), between(hi)


def cases(name, path, minimum=0):
    streams, index, other = panel(name, path, minimum)
    middles, extra, preserved = set(), set(), 0
    losses = Counter()
    counts = defaultdict(Counter)
    examples = {}
    for (tag, rec), events in streams.items():
        for gap in range(3):
            for i in range(len(events)-gap-1):
                window = events[i:i+gap+2]
                if any(x[0] >= y[0] for x, y in zip(window, window[1:])):
                    losses[gap, "first tie"] += 1
                    continue
                if any(line not in other for _, line in window):
                    losses[gap, "missing clean link"] += 1
                    continue
                links = [other[line] for _, line in window]
                keys = {index[line][0] for line in links}
                if len(keys) != 1:
                    losses[gap, "separate partner REC"] += 1
                    continue
                seq = streams[keys.pop()]
                left, right = [(index[k][1], k) for k in (links[0], links[-1])]
                dt = window[-1][0]-window[0][0]
                hidden = set(links[1:-1])
                both = []
                for removed in (set(), hidden):
                    result = flags(seq, left, right, dt, removed)
                    assert result == ranks(seq, left, right, dt, removed)
                    both.append(result)
                if isinstance(both[0], str):
                    losses[gap, both[0]] += 1
                    continue
                if "--audit" in sys.argv:
                    if gap == 1:
                        middles.add(tuple(sorted((window[1][1], links[1]))))
                        preserved += left[0] < index[links[1]][1] < right[0]
                    extra.update(line for t, line in seq if left[0] < t < right[0] and line not in links)
                c = counts[tag, gap]
                c["n"] += 1
                for field, flag in zip(("time", "order", "shared_time", "shared_order"),
                                       both[0] + both[1]):
                    c[field] += flag != bool(gap)
                if both[0][0] != both[0][1]:
                    c["differ"] += 1
                if any(flag != bool(gap) for flag in both[0]) or (gap and any(both[1])):
                    step = min((t-left[0] for t, line in seq
                                if t > left[0] and line not in links), default=None)
                    examples.setdefault((gap, both[0], both[1]),
                                        (tag, window[0][1], window[-1][1], dt,
                                         right[0]-left[0], step))
    for gap in range(3):
        print("excluded", gap, sorted((why, n) for (g, why), n in losses.items() if g == gap))
    print("first one-tag errors or shared flags (removed, one, both) -> tag, lines, spans, next delay")
    for key in sorted(examples):
        print(key, examples[key])
    if "--audit" in sys.argv:
        print("post hoc distinct middle links, inside, extra lines", len(middles), preserved, sorted(extra))
    return counts


def report(cs):
    print("date tag removed n errors_time order shared_time shared_order disagree")
    daily = []
    for base, day in DAYS.items():
        for side in "ab":
            for gap in range(3):
                c = cs[base+side, gap]
                print(day, base+side, gap, *(c[k] for k in
                      ("n", "time", "order", "shared_time", "shared_order", "differ")))
        cells = [cs[base+"a", g]+cs[base+"b", g] for g in range(3)]
        control, single, block = cells
        if control["n"] and single["n"]:
            daily.append((day, Fraction(single["time"]-single["order"], single["n"]),
                          Fraction(control["order"]-control["time"], control["n"])))
        if block["n"] and single["n"]:
            print("per two deletions (singles, block)", day,
                  {k: (round(2*single[k]/single["n"], 6), round(block[k]/block["n"], 6))
                   for k in ("time", "order", "shared_time", "shared_order")})
    for g in range(3):
        tot = sum((c for (_, gap), c in cs.items() if gap == g), Counter())
        print("total removed", g, {k: tot[k] for k in
              ("n", "time", "order", "shared_time", "shared_order", "differ")})
    if daily:
        print("gain / extra false rejections by day", daily)
        gain, penalty = (mean(r[j] for r in daily) for j in (1, 2))
        omit = {k: mean(r[1] for r in daily if r[0] != k) for k, *_ in daily if len(daily) > 1}
        print("equal-date", float(gain), float(penalty), "omit", omit)
        if len(daily) >= 3 and min(omit.values()) > 0 and penalty <= 0:
            print("prefer order")
            return
    print("withhold preference")


if __name__ == "__main__":
    for rule in flags, ranks:
        toy = [(0, 1), (1, 2), (1, 3), (3, 4)]
        assert rule(toy, toy[0], toy[2], 2, set()) == "tie"
        assert rule(toy, toy[3], toy[0], 1, set()) == "reverse"
        assert rule(toy, toy[0], toy[3], 1, set()) == (False, True)
        assert rule(toy, toy[0], toy[3], 5, {2, 3}) == (False, False)
    print("Synthetic tie, reversal, strict boundary and shared deletion passed.")
    s19a, s01 = sys.argv[1:3]
    for name, path in [("S19A", s19a), ("dialogues", s01)]:
        report(cases(name, path))
    if "--audit" in sys.argv:
        print("post hoc S01, require at least three clicks before forming windows")
        print("nClicks lines 2114,2581", *(read(s01, "dialogues")[i-2]["nClicks"] for i in (2114, 2581)))
        report(cases("dialogues", s01, 3))
    print("Direct and rank checks agree.")
