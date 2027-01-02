"""Second implementation, no imports from the analysis. 1 tick = 0.25 ms."""

from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import combinations
from pathlib import Path
from statistics import mean
from typing import NamedTuple


class Row(NamedTuple):
    t: int
    line: int
    track: int
    tau: tuple


class Pair(NamedTuple):
    key: tuple
    control: bool
    miss: bool
    near: bool
    tie: bool
    proj: int
    donors: tuple
    wait: int | None
    pace: int
    reverse: bool
    lines: tuple
    shift: int


def remove(times, tol):
    # In microseconds. DP: minimum end attainable for k retained marks.
    # Split at gaps which no allowed perturbation can close to <25 ms.
    capacity = 0
    state = {0: float("-inf")}
    prev = None
    for t in sorted(times):
        if prev is not None and t - prev >= 25000 + 2 * tol:
            capacity += max(state)
            state = {0: float("-inf")}
        nxt = state.copy()
        for k, finish in state.items():
            v = max(finish + 25000, t - tol)
            if v <= t + tol:
                nxt[k + 1] = min(nxt.get(k + 1, float("inf")), v)
        state = nxt
        prev = t
    return len(times) - capacity - max(state)


def groups():
    data = defaultdict(list)
    for extra, pin in [
        ("", "3e87f2f5e5309a4ba319fc3d878bd9c79dab26c3e2634011b8ef4179eba60119"),
        ("zero-", "3a1b2df43c5f2f114fba742eca14a5a0e1799d1d61278271ad363f2974c4567b"),
    ]:
        buf = (
            Path(__file__).resolve().parents[1] / f"s09-3of4-pace-{extra}clicks.tsv"
        ).read_bytes()
        if sha256(buf).hexdigest() != pin:
            raise ValueError("wrong table")
        for n, row in enumerate(buf.decode().splitlines()[1:], 2):
            wave, date, file, start, ref, tid, time, _, *v = row.split("\t")
            tau = tuple(round(float(x) * 4) if x else None for x in v[:4])
            data[date, wave, file, start, extra, "ABCD".index(ref)].append(
                Row(round(float(time) * 4000), n, int(tid), tau)
            )
    return data


def history(seq, i):
    prev = seq[:i]
    full = [r for r in prev if None not in r.tau]
    if len(full) < 3 or seq[i].t - full[-1].t > 48000 or full[-1] not in prev[-4:]:
        return None
    out = []
    for j in range(4):
        v = sorted([r.tau[j] for r in prev if r.tau[j] is not None][-7:])
        out.append((v[len(v) // 2] + v[(len(v) - 1) // 2]) // 2)
    return out


def segment(key, data, stats):
    ref = key[-1]
    trains = defaultdict(list)
    pred = {}
    seqs = {}
    after = {}
    for x in sorted(data):
        trains[x.track].append(x)
    for k, seq in trains.items():
        seqs[k] = [x.t for x in seq]
        for i, x in enumerate(seq):
            pred[x] = history(seq, i)
            if pred[x] is not None:
                after[x] = (
                    seq[i + 1].t - x.t if i + 1 < len(seq) else None,
                    sorted(seq[j].t - seq[j - 1].t for j in range(i - 2, i + 1))[1],
                )
    for tol in (0, 1001, 6000):
        costs = [
            remove([(x.t + x.tau[j]) * 250 for x in data if None not in x.tau], tol)
            for j in range(4)
        ]
        for sensor, lost in enumerate(costs):
            stats[tol, sensor] += lost
        stats[tol, "ref"] += costs.pop(ref)
        stats[tol, "best"] += min(costs)
    for u, v in combinations(sorted(trains), 2):
        times = seqs[v]
        for x in trains[u]:
            for y in trains[v][
                bisect_left(times, x.t - 4800) : bisect_right(times, x.t + 4800)
            ]:
                if abs(y.t - x.t) <= 400:
                    for sign in (-1, 0, 1):
                        stats[sign] += abs(y.t - x.t + 200 * sign) < 100
                left, right = sorted((x, y))
                dt = right.t - left.t
                sides = set(range(4)) - {ref}
                gaps = {
                    j: dt + right.tau[j] - left.tau[j]
                    for j in sides
                    if left.tau[j] is not None and right.tau[j] is not None
                }
                stats["close"] += sum(abs(g) < 100 for g in gaps.values())
                if dt < 300 or pred[left] is None or pred[right] is None:
                    continue
                d = {j: dt + pred[right][j] - pred[left][j] for j in sides}
                j = min(d, key=lambda k: abs(d[k]))
                others = sides - {j}
                if any(abs(d[k]) < 220 for k in others):
                    continue
                shift = min((-120, 0, 120), key=lambda s: abs(d[j] + s))
                if abs(d[j] + shift) > 24:
                    continue
                centers = {
                    k: dt + 2 * (round(pred[right][k] / 2) - round(pred[left][k] / 2))
                    for k in sides
                }
                donors = tuple(
                    None
                    if k not in gaps
                    else abs(gaps[k] - centers[k] + centers[j] + shift) <= 4
                    for k in sorted(others)
                )
                actual = abs(gaps[j] + shift) if j in gaps else float("inf")
                yield Pair(
                    (key, left.track, right.track, j),
                    bool(shift),
                    j not in gaps,
                    actual <= 4,
                    actual == 0,
                    d[j] + shift,
                    donors,
                    *after[right],
                    any(gaps.get(k, 0) * 250 < -32002 for k in others),
                    (left.line, right.line),
                    shift,
                )


def gain(errors, step):
    known = [abs(x) - abs(x - step) for x in errors if x is not None]
    width = abs(step) * (len(errors) - len(known))
    return (
        len(known),
        (sum(known) - width) / (4 * len(errors)),
        (sum(known) + width) / (4 * len(errors)),
    )


def arms(ts):
    return [[t for t in ts if t.control == b] for b in (False, True)]


def kept(t):
    return t.wait is not None and t.wait <= 8000


def compare(ts, key, metric):
    bins = defaultdict(list)
    for t in ts:
        bins[key(t)].append(t)
    both = [arms(v) for v in bins.values() if all(arms(v))]
    r = [t for rr, _ in both for t in rr]
    control = sum(len(rr) * mean(map(metric, c)) for rr, c in both) / len(r)
    return (
        len(r),
        sum(len(c) for _, c in both),
        mean(map(metric, r)) * 100,
        control * 100,
    )


def report(data):
    stats = Counter()
    ts = [t for key, rows in data.items() for t in segment(key, rows, stats)]
    print("ref and side", *(stats[k] for k in (-1, 0, 1, "close")))
    for tol in (0, 1001, 6000):
        print(
            "DP min deletions actual/alternative",
            tol,
            stats[tol, "ref"],
            stats[tol, "best"],
        )
    for part in arms(ts):
        near = sum(t.near for t in part)
        miss = sum(t.miss for t in part)
        ds = [v for t in part for v in t.donors]
        print(
            "n/miss/near/tie/donorHits/donorNA",
            len(part),
            miss,
            near,
            sum(t.tie for t in part),
            ds.count(True),
            ds.count(None),
        )
        rev = [t for t in part if t.reverse]
        print("reverse n/near", len(rev), sum(t.near for t in rev))
        short = [t for t in part if kept(t)]
        print(
            "2s N/pace>2s/MAEs",
            len(short),
            sum(t.pace > 8000 for t in short),
            *(
                f"{mean(abs(t.wait - t.pace - v) for t in short) / 4:.3f}"
                for v in (0, 120, -120)
            ),
        )
    for label, k, m in [
        ("exact-forecast near", lambda t: t.proj, lambda t: t.near),
        ("same tracks follow-up", lambda t: t.key, kept),
    ]:
        r, c, f, g = compare(ts, k, m)
        print(label, r, c, f"{f:.3f} {g:.3f} {f - g:+.3f} pp")
    print(
        "all observed successors: n gain(+30) gain(-30) in ms, then bounds including ends, R then C"
    )
    for day in ["none", *sorted({key[0] for key in data})]:
        items = []
        for part in arms([t for t in ts if t.key[0][0] != day]):
            e = [None if t.wait is None else t.wait - t.pace for t in part]
            known = [v for v in e if v is not None]
            items.append(str(len(known)))
            items.extend(f"{gain(known, s)[1]:+.3f}" for s in (120, -120))
            for s in (120, -120):
                _, lo, hi = gain(e, s)
                items.append(f"[{lo:+.3f},{hi:+.3f}]")
        print("omit", day, *items)
    print(
        "Descriptive split: distinct B rows; early/late n, sum of +30 gains ms, max wait ms, example A/B lines, pace/wait ms"
    )
    for part in arms(ts):
        print("distinct B", len({(p.key[0], p.lines[1]) for p in part}))
        for short in (True, False):
            rows = [p for p in part if p.wait is not None and kept(p) == short]
            total = (
                sum(abs(p.wait - p.pace) - abs(p.wait - p.pace - 120) for p in rows) / 4
            )
            ex = rows[0]
            print(
                "early" if short else "late",
                len(rows),
                total,
                max(p.wait for p in rows) / 4,
                ex.key[0][4] or "ordinary",
                *ex.lines,
                ex.pace / 4,
                ex.wait / 4,
            )


if __name__ == "__main__":
    report(groups())
