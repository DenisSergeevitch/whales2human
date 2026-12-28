"""Rebuild the second-mark and single-mark comparisons from the two S09 TSVs."""

import csv
import hashlib
from bisect import bisect_left
from collections import Counter, defaultdict
from fractions import Fraction
from math import comb
from pathlib import Path
from statistics import mean, median
from typing import NamedTuple

S = 100_000
HALF = S // 2
LAG = 270_000
INPUTS = {
    "events": "a94d1139a207525109c329b183a763bc681afed07439004411651a1a2ca286a1",
    "windows": "8f723d80020c8b85edb9c4deb93f3bd9cbc1623db43af1628b85fe6c88844238",
}


def rows(name):
    path = Path(__file__).resolve().parents[1] / f"male-slow-clicks-{name}.tsv"
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != INPUTS[name]:
        raise ValueError(f"{name} digest differs")
    return csv.DictReader(data.decode().splitlines(), delimiter="\t")


class Event(NamedTuple):
    t: int
    az: int
    amp: int
    band: float
    candidate: bool


def event(row):
    x = {k: float(v) for k, v in row.items() if k not in ("date", "stream")}
    candidate = (
        1800 <= x["f_pk"] <= 5500
        and x["f_c"] >= 0.55
        and x["f_vl"] <= 0.25
        and x["f_vh"] <= 0.15
        and x["dur25"] <= 18
        and x["pk_pre"] >= 8
    )
    return Event(
        round(x["t"] * S),
        round(x["az"] * 1000),
        round(x["amp"] * S),
        x["f_c"],
        candidate,
    )


def wrap(a):
    return (a + 180000) % 360000 - 180000


def distance(a, b):
    return abs(wrap(a - b))


def chains(events):
    times = [e.t for e in events]
    groups = []
    for e in events:
        if not e.candidate:
            continue
        near = events[
            bisect_left(times, e.t - 220000) : bisect_left(times, e.t + 220000)
        ]
        if any(
            2000 < e.t - p.t <= 30000
            and (
                distance(p.az, e.az) <= 15000
                or (p.band >= 0.5 and 10 * p.amp >= 7 * e.amp)
            )
            for p in near
        ):
            continue
        if any(
            p is not e and distance(p.az, e.az) <= 5000 and 10 * p.amp >= 4 * e.amp
            for p in near
        ):
            continue
        for g in groups:
            if 280000 <= e.t - g[-1].t <= 12 * S and distance(e.az, g[-1].az) <= 5000:
                g.append(e)
                break
        else:
            groups.append([e])
    return groups


class Case(NamedTuple):
    q: int
    b: int
    age: int
    outside: int
    history: tuple
    mask: tuple


def directions(events, times, q, caller=None):
    pre = events[bisect_left(times, q - 20 * S) : bisect_left(times, q)]
    groups = []
    for e in pre:
        best, limit = None, 4000
        for g in groups:
            d = distance(g[-1].az, e.az)
            if e.t - g[-1].t <= 450000 and d < limit:
                best, limit = g, d
        if best is None:
            groups.append([e])
        else:
            best.append(e)
    mask = tuple(
        e.t - q
        for e in events[bisect_left(times, q - 20 * S - HALF) : bisect_left(times, q)]
        if e.candidate
    )
    for g in groups:
        if len(g) < 4 or q - g[-1].t > 5 * S:
            continue
        b = round(median(e.az for e in g))
        if caller is not None and distance(b, caller) < 15000:
            continue
        hits = tuple(e.t - q for e in pre if distance(e.az, b) <= 6000)
        yield Case(q, b, q - g[-1].t, len(pre) - len(hits), hits, mask)


def covered(w, q):
    a, b = q - 40 * S - HALF, q + 20 * S
    return (
        int(w["s0"]) * S <= a
        and b <= int(w["s1"]) * S
        and all(b < lo or a > hi for lo, hi in w["gaps"])
    )


def shams(w, events, times, groups):
    slow = sorted(e.t for g in groups for e in g)
    for q in range(int(w["s0"]) * S, int(w["s1"]) * S, S):
        if not covered(w, q):
            continue
        i = bisect_left(slow, q - LAG - 12 * S)
        if i == len(slow) or slow[i] > q - LAG:
            yield from directions(events, times, q)


def cases(w, events, times, groups, index, restore, counts, stop=None):
    kept = []
    for g in sorted((g for g in groups if len(g) > index), key=lambda g: g[index].t):
        q = g[index].t + LAG
        if stop is not None and q > stop:
            break
        counts["starts"] += 1
        if not restore and w["date"] == "2023-12-29" and g[0].t == 67458800:
            counts["ambiguous"] += 1
            continue
        if not covered(w, q):
            counts["edge_or_gap"] += 1
            continue
        a = g[0].az
        if index:
            a = wrap(round(a + wrap(g[1].az - a) / 2))
        options = list(directions(events, times, q, a))
        if not options:
            counts["no_B"] += 1
        for c in options:
            counts["eligible"] += 1
            if any(q - k.q < 20 * S and distance(c.b, k.b) <= 10000 for k in kept):
                counts["cooldown"] += 1
                continue
            kept.append(c)
            yield c, g


def visible(t, mask):
    return not any(m <= t < m + HALF for m in mask)


def halves(c, mask):
    bins = [0, 0]
    for t in c.history:
        if visible(t, mask):
            bins[int(t >= -10 * S)] += 1
    return tuple(bins)


def match(c, controls):
    best = None
    chosen = None
    for s in controls:
        if s.q + 60 * S + HALF > c.q:
            break
        mask = c.mask + s.mask
        x, y = halves(c, mask), halves(s, mask)
        diff = [abs(a - b) for a, b in zip(x, y)]
        if max(diff) > 2 or (
            (x[1] - x[0]) * (y[1] - y[0]) <= 0 and not (x[1] == x[0] and y[1] == y[0])
        ):
            continue
        rank = (
            sum(diff),
            abs(c.age - s.age),
            abs(c.outside - s.outside),
            distance(c.b, s.b),
            -s.q,
        )
        if best is None or rank < best:
            best, chosen = rank, (s, x, y)
    return chosen


def rates(events, times, c, s, mode):
    def window(k):
        return events[
            bisect_left(times, k.q - 40 * S - HALF) : bisect_left(times, k.q + 20 * S)
        ]

    def rate(k, start, mask):
        lo, hi = start * S, (start + 20) * S
        hits = sum(
            lo <= e.t - k.q < hi
            and distance(e.az, k.b) <= 6000
            and visible(e.t - k.q, mask)
            for e in window(k)
        )
        live = 20 * S
        for m in sorted(mask):
            live -= max(0, min(m + HALF, hi) - max(lo, m))
            lo = max(lo, m + HALF)
        if not live:
            raise ZeroDivisionError("no exposure")
        return Fraction(hits * S, live)

    mask = (
        [e.t - k.q for k in (c, s) for e in window(k) if e.candidate]
        if mode != "raw"
        else []
    )
    values = [rate(k, start, mask) for k in (c, s) for start in (-40, -20, 0)]
    sham_after = values[5]
    if mode == "frozen":
        known = [
            e.t - k.q for k in (c, s) for e in window(k) if e.candidate and e.t < c.q
        ]
        sham_after = rate(s, 0, known)
    base = max(Fraction(0), values[1] + sham_after - values[4])
    cue = max(Fraction(0), base - Fraction(3, 20))
    residual = values[2] - base
    return (
        *values,
        base,
        cue,
        residual,
        abs(residual),
        abs(values[2] - cue),
        abs(residual) - abs(values[2] - cue),
    )


def cutoff_check(w, events, controls, original, index, c, result):
    # The sham pool used by match ends before the real history begins.
    prefix = [e for e in events if e.t < c.q]
    limit = c.q - 60 * S - HALF

    def confirmed(gs):
        return sorted(e.t for g in gs for e in g if e.t <= limit - LAG)

    for stream in (prefix, prefix + [Event(c.q, c.b, 10000000, 1, True)]):
        times = [e.t for e in stream]
        groups = chains(stream)
        rebuilt = [
            k
            for k, _ in cases(w, stream, times, groups, index, False, Counter(), c.q)
            if k.q == c.q
        ]
        assert c in rebuilt
        # The eligibility of every sham under consideration depends only
        # on confirmed marks up to sham q - 2.7 s and events before sham q.
        assert confirmed(groups) == confirmed(original)
        earlier = [k for k in controls if k.q <= limit]
        checked = rebuilt[rebuilt.index(c)]
        assert match(checked, earlier) == result
        if result:
            s = result[0]
            assert (
                rates(stream, times, c, s, "frozen")[6:8]
                == rates(events, [e.t for e in events], c, s, "frozen")[6:8]
            )


def fmt(values):
    return " ".join(f"{float(x):.6f}" for x in values)


def average(rows):
    return tuple(map(mean, zip(*rows)))


def summary(label, data):
    if not data:
        print(label, "empty")
        return {}
    days = {d: average(v) for d, v in data.items()}
    for d, day in days.items():
        print(label, d, len(data[d]), fmt(day))
    print(label, "equal dates", fmt(average(days.values())))
    if len(days) > 1:
        for d in days:
            print(
                label, "omit", d, fmt(average(v for k, v in days.items() if k != d)[8:])
            )
    for j, sign in [(8, -1), (11, 1)]:
        signs = [v[j] * sign for v in days.values() if v[j]]
        n = len(signs)
        k = sum(x > 0 for x in signs)
        print(
            label,
            "deficit" if sign < 0 else "gain",
            k,
            n,
            sum(comb(n, i) for i in range(k, n + 1)) / 2**n,
        )
    return days


def main():
    streams = defaultdict(list)
    for row in rows("events"):
        streams[row["date"], row["stream"]].append(event(row))
    results = defaultdict(lambda: defaultdict(list))
    usage = Counter()
    print(
        "rates: real earlier/recent/post, sham earlier/recent/post, baseline, adjusted, residual, absolute errors (both), gain"
    )
    for w in sorted(rows("windows"), key=lambda w: w["date"]):
        if w["role"] == "dev":
            continue
        d = w["date"]
        w["gaps"] = [
            [round(float(x) * S) for x in z.split(":")]
            for z in w["em_windows"].split(";")
            if z
        ]
        events = streams[d, "real"]
        times = [e.t for e in events]
        groups = chains(events)
        decoys = chains(streams[d, "decoy"])
        controls = list(shams(w, events, times, groups))
        print(
            "file",
            d,
            "events,slow,series,decoy series,sham directions",
            len(events),
            sum(map(len, groups)),
            sum(len(g) > 1 for g in groups),
            sum(len(g) > 1 for g in decoys),
            len(controls),
        )
        for index, arm in enumerate(("single", "second")):
            for restore in (False, True):
                counts = Counter()
                for c, g in cases(w, events, times, groups, index, restore, counts):
                    chosen = match(c, controls)
                    loc = (arm, d, c.q / S, c.b / 1000)
                    if not restore:
                        cutoff_check(w, events, controls, groups, index, c, chosen)
                    if not chosen:
                        counts["unmatched"] += 1
                        if not restore:
                            print("unmatched", *loc)
                        continue
                    s, x, y = chosen
                    try:
                        scores = {
                            mode: rates(events, times, c, s, mode)
                            for mode in ("frozen", "shared", "raw")
                        }
                    except ZeroDivisionError:
                        counts["zero_exposure"] += 1
                        print("no exposure", *loc)
                        continue
                    counts["matched"] += 1
                    labels = [arm + "+ambiguous"] if restore else [arm]
                    if not restore:
                        usage[d, s.q / S, s.b / 1000] += 1
                        if len(g) == 1:
                            labels.append("isolated")
                        if x[1] > x[0]:
                            labels.append(arm + "+rise")
                        print(
                            "pair",
                            *loc,
                            s.q / S,
                            s.b / 1000,
                            *x,
                            *y,
                            int(len(g) == 1),
                            fmt(scores["frozen"]),
                        )
                    for label in labels:
                        for mode, row in scores.items():
                            results[mode, label][d].append(row)
                if not restore or d == "2023-12-29":
                    print(
                        "flow",
                        arm,
                        d,
                        "restored" if restore else "primary",
                        dict(counts),
                    )
    print(
        "shams",
        len(usage),
        "uses",
        usage.total(),
        "reused",
        [(k, v) for k, v in usage.items() if v > 1],
    )
    # Post hoc check against a simpler forecast on the same matched set.
    for arm in ("second", "single", "isolated"):
        by_day = results["frozen", arm]
        persistence = [mean(abs(v[2] - v[1]) for v in vs) for vs in by_day.values()]
        print(
            arm,
            "persistence MAE by date and overall",
            fmt([*persistence, mean(persistence)]),
        )
    for mode in ("frozen", "shared", "raw"):
        stats = {
            arm: summary(mode + "/" + arm, v)
            for (m, arm), v in results.items()
            if m == mode
        }
        for arm in ("single", "isolated"):
            common = sorted(stats["second"].keys() & stats.get(arm, {}).keys())
            if common:
                print(
                    mode,
                    "common",
                    arm,
                    common,
                    "second and control residual",
                    fmt(mean(stats[k][d][8] for d in common) for k in ("second", arm)),
                )
            else:
                print(mode, "no common dates", arm)


if __name__ == "__main__":
    main()
