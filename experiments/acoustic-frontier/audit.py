"""S09 selection audit. All clocks below in integer microseconds."""

import csv
import hashlib
from collections import Counter, defaultdict
from decimal import Decimal
from pathlib import Path
from statistics import mean, median
from typing import NamedTuple

BUOYS = "ABCD"
PINS = {
    "ordinary": "3e87f2f5e5309a4ba319fc3d878bd9c79dab26c3e2634011b8ef4179eba60119",
    "zero": "3a1b2df43c5f2f114fba742eca14a5a0e1799d1d61278271ad363f2974c4567b",
}
TOL = (0, 1001, 6000)


class Click(NamedTuple):
    t: int
    tid: int
    line: int
    tau: tuple


class Case(NamedTuple):
    j: int
    shift: int
    miss: bool
    near: bool
    tie: bool
    other: bool
    reverse: bool


class Trial(NamedTuple):
    seg: tuple
    a: Click
    b: Click
    c: Case


def load():
    groups = defaultdict(list)
    for table, pin in PINS.items():
        name = "s09-3of4-pace-" + ("zero-" if table == "zero" else "") + "clicks.tsv"
        raw = (Path(__file__).resolve().parents[1] / name).read_bytes()
        if hashlib.sha256(raw).hexdigest() != pin:
            raise ValueError("Wrong input version: " + name)
        for line, r in enumerate(
            csv.DictReader(raw.decode().splitlines(), delimiter="\t"), 2
        ):
            key = (table, r["date"], r["wave"], r["file"], r["seg_start"], r["ref"])
            tau = tuple(
                round(Decimal(v) * 1000) if (v := r[f"tau_{j}_ms"]) else None
                for j in BUOYS
            )
            if tau[BUOYS.index(key[-1])] != 0 or tau.count(None) != int(r["is_3of4"]):
                raise ValueError((table, line))
            groups[key].append(
                Click(round(Decimal(r["t_rel_s"]) * 1000000), int(r["tid"]), line, tau)
            )
    for rows in groups.values():
        rows.sort(key=lambda x: (x.t, x.line))
        if len({x.t for x in rows}) != len(rows):
            raise ValueError("Tied reference times")
    return dict(sorted(groups.items()))


def histories(rows):
    full = Counter()
    streak = Counter()
    last = {}
    history = defaultdict(list)
    out = []
    for x in rows:
        k = x.tid
        if full[k] >= 3 and x.t - last[k] <= 12000000 and streak[k] < 4:
            out.append(tuple(int(median(history[k, j][-7:])) for j in range(4)))
        else:
            out.append(None)
        if None not in x.tau:
            full[k] += 1
            last[k] = x.t
            streak[k] = 0
        else:
            streak[k] += 1
        for j, v in enumerate(x.tau):
            if v is not None:
                history[k, j].append(v)
    return out


def gap(a, b, j):
    if a.tau[j] is not None and b.tau[j] is not None:
        return b.t - a.t + b.tau[j] - a.tau[j]
    return None


def classify(ref, a, b, pa, pb):
    dt = b.t - a.t
    if a.tid == b.tid or not 75000 <= dt <= 1200000 or pa is None or pb is None:
        return None
    pred = {j: dt + pb[j] - pa[j] for j in range(4) if j != ref}
    for j, d in pred.items():
        others = [k for k in pred if k != j]
        if min(abs(pred[k]) for k in others) < 55000:
            continue
        for s in (0, -30000, 30000):
            if abs(d + s) <= 6000:
                value = gap(a, b, j)
                sides = [gap(a, b, k) for k in others]
                actual = None if value is None else abs(value + s)
                return Case(
                    j,
                    s,
                    actual is None,
                    actual is not None and actual <= 1000,
                    actual == 0,
                    None in sides,
                    any(v is not None and v < -32002 for v in sides),
                )
    return None


def drops(times, delta):
    # Equal-width windows: accepting the earliest feasible time cannot push
    # the next accepted mark later than skipping to a later window would.
    earliest = None
    loss = 0
    for t in sorted(times):
        if earliest is not None and earliest > t + delta:
            loss += 1
        else:
            start = t - delta if earliest is None else max(t - delta, earliest)
            earliest = start + 25000
    return loss


def segment(key, rows):
    ref = BUOYS.index(key[-1])
    pred = histories(rows)
    trials = []
    count = Counter(rows=len(rows), tracks=len({x.tid for x in rows}))
    for i, b in enumerate(rows):
        for h in range(i - 1, -1, -1):
            a = rows[h]
            dt = b.t - a.t
            if dt > 1200000:
                break
            if a.tid == b.tid:
                continue
            count["cross"] += 1
            if dt <= 100000:
                sign = 1 if b.tid > a.tid else -1
                count["refN"] += 1
                for s in (-50000, 0, 50000):
                    count[s] += abs(sign * dt + s) < 25000
            for j in range(4):
                if j != ref and (v := gap(a, b, j)) is not None:
                    count["sides"] += 1
                    count["close"] += abs(v) < 25000
            if dt >= 75000:
                count["base"] += 1
                count["prior"] += pred[i] is not None and pred[h] is not None
                if (c := classify(ref, a, b, pred[h], pred[i])) is not None:
                    trials.append(Trial(key, a, b, c))
    full = [x for x in rows if None not in x.tau]
    count["full"] = len(full)
    for tol in TOL:
        cost = [drops([x.t + x.tau[j] for x in full], tol) for j in range(4)]
        for j, v in enumerate(cost):
            count[tol, j] = v
        count[tol, "current"] = cost[ref]
        count[tol, "best"] = min(v for j, v in enumerate(cost) if j != ref)
    return count, sorted(trials, key=lambda z: (z.b.t, z.a.t, z.c.j))


def split(xs):
    return [t for t in xs if not t.c.shift], [t for t in xs if t.c.shift]


def pct(xs, attr):
    return 100 * mean(getattr(t.c, attr) for t in xs)


def delta(xs, attr="miss"):
    r, c = split(xs)
    return pct(r, attr) - pct(c, attr) if r and c else None


def tally(xs):
    return "/".join(
        map(
            str,
            [len(xs)]
            + [
                sum(getattr(t.c, k) for t in xs)
                for k in ("miss", "near", "tie", "other")
            ],
        )
    )


def summary(label, xs):
    print(
        label,
        *(tally(z) for z in split(xs)),
        *(
            f"{d:+.3f}" if (d := delta(xs, k)) is not None else "NA"
            for k in ("miss", "near", "tie", "other")
        ),
    )


def match(xs):
    strata = defaultdict(list)
    for t in xs:
        strata[t.seg, t.a.tid, t.b.tid, t.c.j].append(t)
    shared = [v for v in strata.values() if delta(v) is not None]
    r, c = split([x for v in shared for x in v])
    print("matched strata, R, C", len(shared), tally(r), tally(c))
    if r:
        for attr in ("miss", "near", "tie", "other"):
            print(
                "matched pp",
                attr,
                format(
                    sum(len(split(v)[0]) * delta(v, attr) for v in shared) / len(r),
                    "+.3f",
                ),
            )


def distinct(xs):
    used = set()
    for t in xs:
        ids = {(t.seg, t.a.line), (t.seg, t.b.line)}
        if not used & ids:
            yield t
            used.update(ids)


def passes(n_risk, n_dates, difference, omit):
    return (
        n_risk >= 40
        and n_dates >= 3
        and difference >= 5
        and all(d is not None and d > 0 for d in omit)
    )


def audit(groups):
    totals = Counter()
    trials = []
    print(
        "table date wave ref full | drops A/B/C/D (fixed, 1001us, 6000us) | ref N/-50/0/+50 | side N/close"
    )
    for key, rows in groups.items():
        counts, part = segment(key, rows)
        trials.extend(part)
        totals.update(counts)
        print(
            *key[:3],
            key[-1],
            counts["full"],
            *("/".join(str(counts[t, j]) for j in range(4)) for t in TOL),
            *(counts[k] for k in ("refN", -50000, 0, 50000, "sides", "close")),
        )
    for k in (
        "tracks",
        "rows",
        "full",
        "cross",
        "refN",
        -50000,
        0,
        50000,
        "sides",
        "close",
        "base",
        "prior",
    ):
        print(k, totals[k])
    for d in TOL:
        print("drops", d, "actual/best other", totals[d, "current"], totals[d, "best"])
    print("R C as N/miss/near/tie/other | difference pp miss near tie other")
    summary("all", trials)
    for p in PINS:
        summary(p, [x for x in trials if x.seg[0] == p])
    for s in (-30000, 30000):
        summary(str(s), [x for x in trials if x.c.shift in (0, s)])
    daily = []
    omit = []
    for day in sorted({k[1] for k in groups}):
        sub = [x for x in trials if x.seg[1] == day]
        summary(day, sub)
        if delta(sub) is not None:
            daily.append(delta(sub))
        d = delta([x for x in trials if x.seg[1] != day])
        print("omit", day, "NA" if d is None else f"{d:+.3f}")
        omit.append(d)
    print(
        "supported days",
        len(daily),
        "equal-date miss pp",
        f"{mean(daily):+.3f}" if daily else "NA",
    )
    print(
        "primary pass",
        passes(len(split(trials)[0]), len(daily), delta(trials), omit),
    )
    summary("nonreuse", list(distinct(trials)))
    summary("reverse", [x for x in trials if x.c.reverse])
    match(trials)
    print("first unshifted examples by category, table, TSV lines, side, actual gap us")
    for case in ("miss", "tie", "near_not_tie", "apart"):
        for t in split(trials)[0]:
            c = t.c
            if case == (
                "miss"
                if c.miss
                else "tie"
                if c.tie
                else "near_not_tie"
                if c.near
                else "apart"
            ):
                print(
                    case, t.seg[0], t.a.line, t.b.line, BUOYS[c.j], gap(t.a, t.b, c.j)
                )
                break


if __name__ == "__main__":
    audit(load())
