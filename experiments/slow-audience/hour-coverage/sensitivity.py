"""T-2122. Run with python3 -I, standard library only. See sensitivity-plan.md."""
import csv
import gzip
import hashlib
import sys
from collections import Counter, defaultdict
from datetime import timedelta
from itertools import islice
from pathlib import Path
from statistics import quantiles
from typing import NamedTuple

sys.path.insert(0, str(Path(__file__).resolve().parent))
import audit_hours as audit

CALENDAR = audit.DATA / "aeon-season/files.csv"
SHA256 = "7baffdf39ff27c5d362a6ab67e2b229b2533ad20cea9036b202fa4255f7537f8"
SIDES = ("before", "after")
SEASONS = {"AMAR700": "2023", "AMAR370": "2024"}


class Use(NamedTuple):
    week: tuple
    side: int
    callers: tuple


def read():
    audit.verify_files()
    if hashlib.sha256(CALENDAR.read_bytes()).hexdigest() != SHA256:
        raise ValueError("Calendar version changed")
    weekly = defaultdict(lambda: [0]*5)  # calls, before, after, missing before, missing after
    missing, present = defaultdict(list), defaultdict(list)
    for device, year in SEASONS.items():
        around, calls = audit.read_season(year, device)
        with gzip.open(audit.DATA / f"whale-minutes/hours/{year}.csv.gz", "rt") as f:
            inventory = {audit.hour(r["hour"]): (int(r["recordings"]), int(r["listened"]))
                         for r in csv.DictReader(f)}
        for h, callers in sorted(calls.items()):
            week = year, h // 168
            totals = weekly[week]
            totals[0] += 1
            for lag in audit.LAGS:
                key = year, h + lag
                side = int(lag > 0)
                use = Use(week, side, tuple(callers))
                rows = around.get(h + lag)
                if rows is None:
                    assert inventory[h + lag] == (3, 0)
                    missing[key].append(use)
                    totals[3+side] += 1
                else:
                    assert len(rows) == 3 and inventory[h + lag] == (3, 3)
                    present[key].append(use)
                    # Keep integer totals in units of one direction for one recording and call.
                    totals[1+side] += round(3 * audit.score_hour(rows, callers))
    return dict(sorted(weekly.items())), missing, present


def indices(n):
    """NumPy default_rng(0).integers(n) for this small range. References in sensitivity.md."""
    state = 35399562948360463058890781895381311971
    inc = 87136372517582989555478159403783844777
    while True:
        state = (state * 47026247687942121848144207491837523525 + inc) % 2**128
        x = (state >> 64) ^ (state % 2**64)
        r = state >> 122
        word = ((x >> r) | (x << (64-r))) % 2**64
        for half in (word % 2**32, word >> 32):
            top, low = divmod(n * half, 2**32)
            if low >= 2**32 % n:
                yield top


def interval(xs):
    q = quantiles(xs, n=40, method="inclusive")
    return q[0], q[-1]


def pct(b, a):
    return 200 * (a-b) / (a+b)


def tipping(rows, target, floor=0):
    """First row is the point. Invert the target-side percentile on the remaining draws."""
    def sides(row):
        _, b, a, mb, ma = row
        return (b+3*mb*floor, a+3*ma*floor, 3*mb) if target == 0 else (a+3*ma*floor, b+3*mb*floor, 3*ma)

    t, o, m = sides(rows[0])
    point = (9*o-7*t)/(7*m)
    samples = [sides(row) for row in rows[1:]]

    def endpoint(x):
        return interval([pct(o, t+x*m) for t, o, m in samples])[1]

    low, high = 0., 1.
    assert endpoint(low) < 25 <= endpoint(high)
    for _ in range(32):
        mid = (low+high)/2
        if endpoint(mid) < 25:
            low = mid
        else:
            high = mid
    return high, point


def allowed(d, use):
    return all(abs((d-c+180) % 360 - 180) > 60 for c in use.callers)


def angles(uses, target):
    """Best angle for the point margin, its gain if optional, and best with no opposite hits."""
    best = None
    one_sided = (0, 0)
    for d in range(-180, 180):
        t = o = 0
        for use in uses:
            if allowed(d, use):
                if use.side == target:
                    t += 1
                else:
                    o += 1
        if o == 0:
            one_sided = max(one_sided, (t, -d))
        candidate = 7*t - 9*o, t, -d
        if best is None or candidate > best:
            best = candidate
    return -best[2], max(0, best[0]), -one_sided[1] if one_sided[0] else None


def minimum(gains, gap, k):
    """Exact point bound. At most k active recordings and one direction in each."""
    total = 0
    for i, g in enumerate(sorted(gains, reverse=True), 1):
        total += k*g
        if total >= gap:
            return i
    return None


def role(uses):
    return SIDES[uses[0].side] if all(u.side == uses[0].side for u in uses) else "both"


def neutral(key):
    tag = f"T2122-bearing-20261227-v1|{key[0]}|{key[1]}"
    return int.from_bytes(hashlib.sha256(tag.encode()).digest(), "big") % 360 - 180


def add(weekly, missing, bearings, k):
    if k not in (1, 2, 3):
        raise ValueError("An hour has three recordings")
    rows = {w: v.copy() for w, v in weekly.items()}
    for key, uses in missing.items():
        # One shared triple, even when the calls belong to different weeks.
        d = bearings.get(key)
        triple = ((),)*(3-k) + ((d,),)*k if d is not None else ((), (), ())
        for use in uses:
            rows[use.week][1+use.side] += round(3 * audit.score_hour(triple, use.callers))
    return rows


def show(label, weekly, draws, biggest):
    weeks = list(weekly.values())
    rows = [tuple(map(sum, zip(*weeks)))]
    for draw in draws:
        rows.append(tuple(map(sum, zip(*(weeks[i] for i in draw)))))
    n, b, a, mb, ma = rows[0]
    lo, hi = interval([pct(x, y) for _, x, y, _, _ in rows[1:]])
    raw = interval([(y-x)/(9*j) for j, x, y, _, _ in rows[1:]])
    _, bw, aw, _, _ = weekly[biggest]
    print(f"{label:16} {b:4} {a:4} {pct(b,a):+8.4f} [{lo:+8.4f},{hi:+8.4f}] "
          f"{'in ' if -25 < lo and hi < 25 else 'out'} "
          f"[{raw[0]:+.5f},{raw[1]:+.5f}] {pct(b-bw,a-aw):+8.4f}")
    return rows


def calendar(missing, present):
    """Separate file list, same archive. No imputation from train counts."""
    by_name = {}
    for year in SEASONS.values():
        with (audit.DATA / f"slow-audience/{year}-around.csv").open() as f:
            for r in csv.DictReader(f):
                by_name[r["recording"]] = list(map(int, r["bearings"].split()))
    counts, dates = Counter(), defaultdict(set)
    seen = set()
    with CALENDAR.open() as f:
        for r in csv.DictReader(f):
            name = Path(r["path"]).stem
            device, stamp = name.split(".")
            key = SEASONS.get(device), audit.hour(stamp)
            if key not in missing and key not in present:
                continue
            assert key not in seen and (name in by_name) == (key in present)
            seen.add(key)
            group = "missing" if key in missing else "represented"
            dates[group].add(stamp[:8])
            train = int(r["trains"]) > 0
            counts[group] += 1
            counts[group, "train"] += train
            counts[group, "graded"] += r["grade"] in ("clear", "likely")
            counts[group, "ungraded"] += not r["grade"]
            if key in present:
                hit = any(allowed(d, u) for d in by_name[name] for u in present[key])
                counts["match", train, hit] += 1
    for group in ("missing", "represented"):
        print(group, "files/hours", counts[group], "dates", len(dates[group]),
              "train", counts[group, "train"], "clear/likely", counts[group, "graded"],
              "ungraded", counts[group, "ungraded"])
    print("represented: train yes/no x eligible yes/no",
          [[counts["match", t, h] for h in (True, False)] for t in (True, False)])
    return counts


def main():
    weekly, missing, present = read()
    for year in SEASONS.values():
        sub = [v for w, v in weekly.items() if w[0] == year]
        n, b, a, mb, ma = map(sum, zip(*sub))
        roles = Counter(role(v) for key, v in missing.items() if key[0] == year)
        print(year, n, "calls", len(sub), "weeks", f"{pct(b,a):+.4f}%",
              "missing before/after/both", roles["before"], roles["after"], roles["both"])
    print("hours represented/missing", len(present), len(missing),
          "missing across call weeks", sum(len({u.week for u in us}) > 1 for us in missing.values()))
    biggest = min(weekly, key=lambda w: (-weekly[w][0], w))
    print("largest week starts", (audit.EPOCH + timedelta(weeks=biggest[1])).date(),
          "calls", weekly[biggest][0])
    stream = indices(len(weekly))
    draws = [tuple(islice(stream, len(weekly))) for _ in range(audit.DRAWS)]
    print("assignment          B    A   point      95% percent    rule    95% raw       drop largest %")
    rows = show("zero", weekly, draws, biggest)
    bearings = {key: neutral(key) for key in missing}
    for group in ("all", *SIDES):
        chosen = {key: d for key, d in bearings.items() if group == "all" or role(missing[key]) == group}
        for k in (1, 2, 3):
            show(f"{group} k={k}", add(weekly, missing, chosen, k), draws, biggest)
    choices = [{key: angles(us, t) for key, us in missing.items()} for t in (0, 1)]
    for t, name in enumerate(SIDES):
        chosen = {key: v[0] for key, v in choices[t].items()}
        show(f"aim {name} k=1", add(weekly, missing, chosen, 1), draws, biggest)
        one_side = {key: v[2] for key, v in choices[t].items() if v[2] is not None}
        show(f"only {name} {len(one_side)}h", add(weekly, missing, one_side, 1), draws, biggest)
    n, b, a, mb, ma = rows[0]
    print("calls, weeks, missing slots B/A", n, len(weekly), mb, ma)
    for t, name in enumerate(SIDES):
        for floor in (0, 1/3):
            ci, point = tipping(rows, t, floor)
            print(f"{name} floor={floor:.4f} interval={ci:.6f} point={point:.6f}")
        gains = [v[1] for v in choices[t].values()]
        blocked = sum(role(missing[key]) == "both" and v[2] is None for key, v in choices[t].items())
        gap = 9*(a, b)[t] - 7*(b, a)[t]
        print(name, "blocked among both", blocked, "gap", gap, "max k=1", sum(gains),
              "minimum hours k=1,2,3", [minimum(gains, gap, k) for k in (1, 2, 3)])
    calendar(missing, present)


if __name__ == "__main__":
    main()
