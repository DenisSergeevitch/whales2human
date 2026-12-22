"""Independent source reconstruction. No imports from the other scorers."""

import csv
import math
import sys
from collections import Counter, defaultdict
from decimal import Decimal as D
from hashlib import sha256
from itertools import combinations
from pathlib import Path
from statistics import mean, median

Q = D(".25")
T = D(".1")
M = D(".001")


def load(root):
    def read(file):
        raw = (root / file).read_bytes()
        assert sha256(raw).hexdigest() == pins[file]
        it = csv.reader(raw.decode("utf-8-sig").splitlines())
        names = next(it)
        return [dict(zip(names, r, strict=True)) for r in it]

    pins = {
        name: h
        for h, name in (
            r.split()
            for r in Path(__file__)
            .with_name("join-order.sha256")
            .read_text()
            .splitlines()
        )
    }
    dates = {}
    for r in read("S01/DominicaCodas.csv"):
        d, m, y = map(int, r["Date"].replace("/", "-").split("-"))
        dates[r["codaNUM2018"]] = f"{y:04}-{m:02}-{d:02}"
    days = {}
    labels = defaultdict(list)
    for i, r in enumerate(read("S19A/dswp-2014-2016-retagged-maor-2025.csv"), 2):
        tag = r["Tag"]
        labels[tag].append(i)
        if r["codaNUM2018"] in dates:
            day = dates[r["codaNUM2018"]]
            assert day == days.setdefault(tag, day)
        focal[i] = r["Focal"] == "1.0"
        role[i] = (r["REC"], r["Whale"])
        times[i] = [D(r["TsTo"])]
        num[i] = int(r["nClicks"])
        gaps[i] = [D(r["ICI" + str(j)]) for j in range(1, min(41, num[i]))]
        for g in gaps[i]:
            if g <= 0:
                break
            times[i].append(times[i][-1] + g)
        ip = [D(r[f"IPI{j}"] or 0) for j in range(1, 41)]
        valid = [v for v in ip if 0 < v and v != 65535]
        pulse[i] = median(valid) if valid else None
    for a, b in combinations(labels, 2):
        if days[a] != days[b]:
            continue
        for i in labels[a]:
            for j in labels[b]:
                if (
                    num[i] == num[j]
                    and (focal[i] or focal[j])
                    and all(abs(v - u) <= 2 * M for u, v in zip(gaps[i], gaps[j]))
                ):
                    flagged.update((i, j))
    print("rows days exclusions", len(times), len(set(days.values())), len(flagged))
    return labels, days


def start(i):
    return times[i][0]


def end(i):
    return times[i][-1]


def known(i):
    return num[i] == len(times[i]) <= 40


def sample(ids):
    # Determine each cluster from gaps to the rightmost previous click.
    last = D("-Infinity")
    cl = {}
    for i in sorted(ids, key=lambda i: (start(i), i)):
        if start(i) - last > 30:
            origin = start(i)
        cl[i] = origin
        last = max(last, end(i))
    spans = {c: max(end(i) for i in ids if cl[i] == c) for c in set(cl.values())}
    bad = [j for j in ids if j in flagged]
    blocks = [end(j) for j in ids if focal[j] and not known(j)]
    cuts = [start(j) for j in bad] + blocks
    voice = defaultdict(list)
    for i in sorted(ids, key=lambda i: (start(i), i)):
        if not focal[i]:
            voice[role[i], cl[i]].append(i)
    waits = defaultdict(dict)
    for key, lines in voice.items():
        for j, i in enumerate(lines):
            t = end(i)
            if (
                not known(i)
                or any(start(z) <= t and end(z) >= t - 60 for z in bad)
                or any(0 <= t - z < 3 for z in blocks)
            ):
                continue
            bound = min([spans[cl[i]], t + 60] + [z for z in cuts if z > t])
            out = lines[j + 1] if j + 1 < len(lines) else None
            if out and start(out) <= t:
                continue
            if not out or start(out) > bound:
                out = None
            if out:
                bound = start(out)
            if bound <= t:
                continue
            lag = None
            if (
                j
                and lines[j - 1] not in flagged
                and start(i) - start(lines[j - 1]) <= 60
            ):
                lag = start(i) - start(lines[j - 1])
            waits[key][i] = (bound - t, out, lag)
    return waits, spans, cuts


def pace(i, t, period):
    return 2 if period is not None and abs(t - start(i) - period) <= D(".5") else 1


def orders(day, pool, c, left, right, clean):
    # Only onsets in the adjacent integer seconds can be close.
    bucket = defaultdict(list)
    for a in c:
        for key in range(int(start(a)) - 1, int(start(a)) + 2):
            bucket[key].append(a)
    for mode, dt in [
        ("main", 0),
        ("flat", 0),
        ("distance", 0),
        ("guard", 0),
        ("early", -50 * M),
        ("late", 50 * M),
        ("screen", 0),
    ]:
        for i, (age, j, _) in pool.items():
            if not j or j in flagged or (mode == "screen" and j not in clean):
                continue
            choices = {}
            for x, (stop, _, prev) in pool.items():
                if stop < age:
                    continue
                t = end(x) + age
                if t - 1 < left or t + 1 > right:
                    continue
                nearby = [a for a in bucket[int(t - dt)] if abs(t - start(a) - dt) <= 1]
                if len(nearby) != 1 or nearby[0] in flagged:
                    continue
                delta = t - start(nearby[0]) - dt
                if abs(delta) <= (T if mode == "guard" else 2 * M):
                    continue
                band = math.ceil(abs(delta) * 4) if mode == "distance" else 0
                choices[x] = (
                    band,
                    int(delta > 0),
                    1 if mode == "flat" else pace(x, t, prev),
                )
            if i not in choices:
                continue
            band, y, _ = choices[i]
            values = Counter()
            for b, z, w in choices.values():
                if b == band:
                    values[z] += w
            if len(values) == 2:
                p = values[1] / values.total()
                answer[mode, day, str(i), str(j)] = (
                    y,
                    p,
                    math.log((1 + y) * values.total() / (values[0] + 2 * values[1])),
                )


def poly(ws, k):
    # Divide the list and multiply the two generating polynomials.
    if len(ws) < 2:
        return [1.0] + ws
    mid = len(ws) // 2
    a, b = poly(ws[:mid], k), poly(ws[mid:], k)
    z = [0.0] * (min(k, len(ws)) + 1)
    for j, x in enumerate(a):
        for i, y in enumerate(b[: len(z) - j]):
            z[j + i] += x * y
    return z


def logloss(weights, events):
    return math.log(
        poly(weights, sum(events))[-1]
        / math.prod(w for w, y in zip(weights, events) if y)
    )


def samples(day, pool, ids, wearer, right, cuts, clean):
    onsets = defaultdict(list)
    for x in ids:
        if x not in flagged:
            for sec in range(int(start(x)), int(start(x)) + 31):
                onsets[sec].append(x)
    allbins = defaultdict(list)
    for i, (elapsed, j, period) in pool.items():
        age = Q
        while age < elapsed and ((j and j not in flagged) or age + Q <= elapsed):
            t = end(i) + age
            hit = j if elapsed <= age + Q and j not in flagged else None
            full = t + Q < right and not any(end(i) < s <= t + Q for s in cuts)
            allbins[age].append((i, t, hit, full, pace(i, t, period)))
            age += Q
    for age, binrows in allbins.items():
        if not any(item[2] for item in binrows):
            continue
        values = []
        for i, t, j, full, f in binrows:
            recent = [x for x in wearer if t - 1 <= start(x) < t]
            avail = [
                x
                for x in onsets[int(t)]
                if x not in flagged
                and (focal[x] or role[x] != role[i])
                and len(times[x]) >= 2
                and times[x][1] < t - T
            ]
            counts = [1 + sum(start(x) >= t - span for x in avail) for span in (5, 30)]
            h = f * counts[0] / counts[1]
            flags = [
                bool(recent),
                any(start(x) < t - T for x in recent),
                any(len(times[x]) > 1 and times[x][1] < t for x in recent),
                any(x in avail for x in recent),
                any(focal[x] and times[x][1] >= t - T - 1 for x in avail),
            ]
            if j:
                bucket = timing["earlier" if day < "2015-04-01" else "later"]
                cues = sorted(
                    (start(x), x) for x in wearer if 0 <= start(j) - start(x) < 1
                )
                if cues:
                    _, x = cues[-1]
                    timely = x in avail
                    a2 = times[x][1]
                    target = start(j)
                    for category in ["all", "screen"] if j in clean else ["all"]:
                        stats = limits[category, day]
                        stats[0] += 1
                        stats[
                            1
                            if target + 2 * M < a2
                            else 3
                            if target - 2 * M > a2
                            else 2
                        ] += 1
                        stats[4] += a2 < target
                        stats[5] += a2 < target - T
                        stats[6] += timely
                    bucket.update(
                        {
                            "parent": 1,
                            "multiple": int(len(cues) > 1),
                            "first": x in recent,
                            "second": len(times[x]) > 1 and times[x][1] < t,
                            "confirmed": timely,
                            "any confirmed": flags[3],
                            "screened": j in clean,
                            "screened confirmed": j in clean and timely,
                        }
                    )
                else:
                    bucket["grid only"] += flags[3]
            old = any(focal[x] and t - 3 <= start(x) < t - 2 for x in avail)
            values.append(
                (
                    j,
                    full,
                    [1, f, h, h * (1 + flags[3]), h * (1 + old), h * (1 + flags[0])],
                    flags,
                )
            )
        for restrict in (False, True):
            selected = [v for v in values if not restrict or v[1]]
            lines = tuple(x[0] for x in selected if x[0])
            k, n = len(lines), len(selected)
            if not k:
                continue
            event = [bool(x[0]) for x in selected]
            if not restrict:
                informative = (
                    k if n > k and len({v[3][3] for v in selected}) == 2 else 0
                )
                scores = [
                    logloss(list(w), event) for w in zip(*(x[2] for x in selected))
                ]
                answer["grid", day, str(lines), str(int(age / Q))] = (
                    n,
                    k,
                    informative,
                    *scores,
                )
            for idx, z in enumerate(zip(*(x[3] for x in selected))):
                hits = sum(y and flag for y, flag in zip(event, z))
                for base in (0, 2):
                    if base == 0:
                        m = sum(z)
                        masses = [
                            math.comb(m, u) * math.comb(n - m, k - u)
                            for u in range(k + 1)
                        ]
                    else:
                        yes, no = [
                            poly(
                                [v[2][2] for v, flag in zip(selected, z) if flag == b],
                                k,
                            )
                            for b in (True, False)
                        ]
                        masses = [
                            yes[u] * no[k - u]
                            if u < len(yes) and k - u < len(no)
                            else 0
                            for u in range(k + 1)
                        ]
                    moments[restrict, base, idx, day].append((k, hits, masses))


def verify():
    labels, days = load(Path(sys.argv[1]))
    totals = [[], []]
    reference = defaultdict(list)
    gaps_seen, delays_seen = [], []
    collisions = Counter()
    for tag, ids in labels.items():
        if not any(focal[i] for i in ids):
            continue
        a = [i for i in ids if focal[i]]
        unflag = [i for i in a if i not in flagged]
        ps = [pulse[i] for i in unflag if pulse[i] is not None]
        clean = set()
        if len(ps) >= 10:
            sig = median(ps)
            ac = sorted(t for x in unflag for t in times[x])
            clean = {
                i
                for i in ids
                if not focal[i]
                and pulse[i] is not None
                and abs(pulse[i] - sig) > T
                and all(abs(t - v) > M for t in times[i] for v in ac)
            }
        pools, spans, cuts = sample(ids)
        for (_, left), pool in pools.items():
            orders(days[tag], pool, a, left, spans[left], clean)
            samples(days[tag], pool, ids, unflag, spans[left], cuts, clean)
        for alt in (0, 1):
            delays = {
                i: age
                for pool in pools.values()
                for i, (age, j, _) in pool.items()
                if alt or j not in flagged
            }
            # #548 by tag. Scan time ranges directly at each observed return.
            from bisect import bisect_right

            timer = sorted(start(x) for x in unflag)
            second = {start(x): times[x][1] for x in unflag if len(times[x]) > 1}

            def early(t):
                k = bisect_right(timer, t)
                if k == 0 or t - timer[k - 1] >= 1:
                    return 0
                return int(t + 2 * M < second[timer[k - 1]])

            def z(t):
                return int(bisect_right(timer, t) - bisect_right(timer, t - 1) > 0)

            for pool in pools.values():
                for i, (age, j, _) in pool.items():
                    if not j or j in flagged:
                        continue
                    controls = [z(end(x) + age) for x, d in delays.items() if d >= age]
                    totals[alt].append((z(start(j)), mean(controls)))
                    if alt:
                        before = [
                            early(end(x) + age) for x, d in delays.items() if d >= age
                        ]
                        t = start(j)
                        reference[days[tag]].append(
                            (
                                z(t),
                                early(t),
                                sum(controls) / D(len(controls)),
                                sum(before) / D(len(before)),
                            )
                        )
                        if z(t):
                            (a_row,) = [x for x in unflag if 0 <= t - start(x) < 1]
                            lag = t - start(a_row)
                            delays_seen.append(lag)
                            gaps_seen.append(times[a_row][1] - start(a_row))
                            shared = any(
                                abs(v - u) <= M for v in times[a_row] for u in times[j]
                            )
                            collisions.update(
                                shared=shared,
                                early_shared=early(t) * shared,
                                tie_shared=shared and abs(t - times[a_row][1]) <= 2 * M,
                                coincident=lag == 0,
                                nearby=0 < lag <= M,
                            )
                            for limit in (10, 50, 100):
                                collisions[limit] += early(t) and lag <= limit * M
    for date, values in sorted(reference.items()):
        n, k, total, part = map(sum, zip(*values))
        scaled = n * part / total if total else D(0)
        print("reference", date, n, k, f"{total:.6f}", f"{part:.6f}", f"{scaled:.6f}")
    print("pair checks", dict(collisions))
    print(
        "permutation mean",
        sum(lag + 2 * M < gap for lag in delays_seen for gap in gaps_seen)
        / len(delays_seen),
    )
    for batch in totals:
        print(
            "parent returns after expected",
            len(batch),
            sum(y for y, e in batch),
            f"{sum(e for y, e in batch):.6f}",
        )


def margin_report(pooled=False):
    for full in (False, True):
        for early in (True, False):
            for base in (0, 2):
                for mode in [3] if pooled else range(5):
                    by_day = [
                        v
                        for (f, b, m, d), v in moments.items()
                        if (f, b, m, d < "2015-04-01") == (full, base, mode, early)
                    ]
                    if pooled:
                        by_day = [sum(by_day, [])]
                    parts = []
                    count = hits = info = 0
                    for day in by_day:
                        total = sum(k for k, h, ms in day)
                        count += total
                        for k, h, ms in day:
                            hits += h
                            if sum(x > 0 for x in ms) > 1:
                                info += k
                                parts.append(
                                    (
                                        1 / (len(by_day) * total),
                                        h,
                                        [q / sum(ms) for q in ms],
                                    )
                                )

                    def gain(factor):
                        return sum(
                            w
                            * math.log(
                                factor**h / sum(p * factor**i for i, p in enumerate(v))
                            )
                            for w, h, v in parts
                        )

                    slope = sum(
                        w * (h - sum(i * p for i, p in enumerate(v)))
                        for w, h, v in parts
                    )
                    # Maximize directly in the multiplier by ternary search on [1, 16].
                    left, right = 1.0, 16.0
                    for _ in range(48):
                        a, b = (left * 2 + right) / 3, (left + right * 2) / 3
                        if gain(a) > gain(b):
                            right = b
                        else:
                            left = a
                    assert right < 16
                    print(
                        "pooled-check" if pooled else "check",
                        int(full),
                        "earlier" if early else "later",
                        "history" if base else "flat",
                        mode,
                        count,
                        info,
                        hits,
                        *(f"{v:+.8f}" for v in (slope, gain(2), max(0, gain(left)))),
                    )


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Use assertions")
    focal, role, times, pulse, gaps, num = {}, {}, {}, {}, {}, {}
    flagged = set()
    answer = {}
    moments = defaultdict(list)
    timing = defaultdict(Counter)
    limits = defaultdict(lambda: [0] * 7)
    verify()
    for (cat, d), stats in sorted(limits.items()):
        print("bound", cat, d, *stats)
    for tag, c in sorted(timing.items()):
        print("timing", tag, dict(sorted(c.items())))
    print("order comparisons and bins", len(answer))
    if len(sys.argv) > 2:
        worst = 0.0
        with open(sys.argv[2], newline="") as stream:
            for r in csv.reader(stream):
                expected = answer.pop(tuple(r[:4]))
                worst = max(
                    worst,
                    max(
                        abs(float(v) - w) for v, w in zip(r[4:], expected, strict=True)
                    ),
                )
        assert not answer and worst < 1e-9
        print(
            "All row keys, counts and scores matched. Maximum difference",
            f"{worst:.3g}",
        )
    margin_report()
    margin_report(True)
