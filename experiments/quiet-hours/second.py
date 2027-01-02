"""Second, independent program for gate G8 (published grid start only).

    python3 second.py cases WORK NAME [NAME ...]    rows, listeners and cases from WORK/NAME/clicks/*.npz, prints counts only
    python3 second.py score WORK                    mean change, interval over weeks, moved-rows band

`cases` writes WORK/second-cases.csv (one line a listener at a beginning) and WORK/second-series.json
(beginnings and 5-second steps of every recording with a row, which the moved rows need).
Written without opening table.py or judge.py. Constants marked [slow] are not in plan.md and were read in slow.py."""
import csv
import datetime
import json
import math
import sys
from bisect import bisect_left, bisect_right
from pathlib import Path
from statistics import median

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "adeon"))
import lander

SEASON = {"AMAR511": "2022", "AMAR700": "2023", "AMAR370": "2024"}
STEP, MINUTE, SHORTEST = 5, 60, 240
FIELDS = ["recording", "begin", "row_bearing", "row_scatter", "listener_bearing", "clicks_before_60s_steps", "clicks_after_60s_steps"]


def signed(x):
    """Angle as a number from -180 up to 180"""
    return (x + 180.0) % 360.0 - 180.0


def far(a, b):
    return abs(signed(a - b))


# ---------------------------------------------------------------- rows
def slow_clicks(clicks, g):
    """Walk once through the clicks near direction g; return the lone, short, low events as (time, bearing)"""
    groups = []
    for c in clicks:
        if groups and c[0] - groups[-1][-1][0] <= 0.7:                       # [slow] 0.7 s joins clicks to one event
            groups[-1].append(c)
        else:
            groups.append([c])
    found = []
    for k, e in enumerate(groups):
        begin, end = e[0][0], e[-1][0]
        if end - begin >= 0.6:
            continue
        if k and begin - groups[k - 1][-1][0] <= 2.5:
            continue
        if k + 1 < len(groups) and groups[k + 1][0][0] - end <= 2.5:
            continue
        loud = max(e, key=lambda c: c[2])                                    # [slow] the loudest click speaks for its event
        if loud[3] > 0.55 and far(loud[1], g) < 4:                           # [slow] and lies within 4 degrees
            found.append((begin, loud[1]))
    return found


def measure(x):
    """Usual gap and scatter of a run of slow clicks, or None"""
    gaps = [b - a for a, b in zip(x, x[1:])]
    logs = [math.log(d) for d in gaps if 3.5 < d < 9]                        # [slow] gaps that count
    if len(logs) < 4 or 2 * len(logs) < len(gaps):                           # [slow]
        return None
    total = 0.0
    for k, v in enumerate(logs):                                             # [slow] scatter: rms of log gap from a running median of five, capped at 0.4
        total += min(abs(v - median(logs[max(0, k - 2):k + 3])), 0.4) ** 2
    return math.exp(median(logs)), math.sqrt(total / len(logs))


def find_rows(t, az, snr, low):
    candidates = []
    for g in range(-180, 180, 4):
        near = np.flatnonzero(far(az, g) < 6)
        if len(near) < 5:
            continue
        s = slow_clicks([(t[i], az[i], snr[i], low[i]) for i in near], g)
        run = []
        for c in s + [(math.inf, 0.0)]:
            if run and c[0] - run[-1][0] > 20:                               # [slow] a silence over 20 s ends a row
                if len(run) >= 5:
                    m = measure([r[0] for r in run])
                    if m:
                        candidates.append(dict(begin=run[0][0], end=run[-1][0], n=len(run), gap=m[0], scatter=m[1],
                                               bearing=signed(g + median(signed(r[1] - g) for r in run))))
                run = []
            run.append(c)
    chosen = []                                                              # [slow] same row seen from several directions: even ones first, then the longest
    for c in sorted(candidates, key=lambda c: (c["scatter"] > 0.12, -c["n"])):
        for o in chosen:
            if far(c["bearing"], o["bearing"]) < 10 and c["begin"] < o["end"] + 20 and o["begin"] < c["end"] + 20:
                break
        else:
            chosen.append(c)
    return sorted((c for c in chosen if c["scatter"] < 0.12 and 4.3 < c["gap"] < 8), key=lambda c: c["begin"])


# ---------------------------------------------------------------- listeners
def find_listeners(t, az, rows):
    """Directions on a 1-degree grid, most clicks first, 13 degrees apart or more [slow]"""
    left = [i for i in range(len(t)) if all(far(az[i], r["bearing"]) > 15 for r in rows)]
    circle = sorted((az[i] + turn, t[i]) for i in left for turn in (-360.0, 0.0, 360.0))
    edge = [c[0] for c in circle]
    span = lambda g: (bisect_right(edge, g - 6), bisect_left(edge, g + 6))
    count = {g: span(g)[1] - span(g)[0] for g in range(-180, 180)}
    visited, out = [], []
    for g in sorted(count, key=lambda g: (-count[g], g)):
        if count[g] < 30:
            break
        if any(far(g, v) < 13 for v in visited):
            continue
        visited.append(g)                                                    # a direction that fails the next line still blocks its neighbours [slow]
        i, j = span(g)
        x = sorted(c[1] for c in circle[i:j])
        if sum(0.25 < b - a < 1.6 for a, b in zip(x, x[1:])) >= 20:
            out.append((g, x))
    return out


def steps(x, seconds):
    """1 for every 5-second step with two clicks or more"""
    n = [0] * math.ceil(seconds / STEP)
    for v in x:
        n[min(int(v // STEP), len(n) - 1)] += 1
    return [int(k >= 2) for k in n]


def beginnings(rows, seconds):
    previous = -math.inf
    for r in rows:                                                           # every row counts as "the row before", also one too near an end [slow]
        if r["begin"] - previous > 90 and MINUTE <= r["begin"] <= seconds - MINUTE:
            yield r
        previous = r["begin"]


def shares(on, begin):
    k, w = round(begin / STEP), MINUTE // STEP
    return sum(on[k - w:k]) / w, sum(on[k:k + w]) / w


def read(path, shapes):
    z = np.load(path)
    d, seconds = z["d"], len(z["noise"])
    if seconds < SHORTEST:
        return None
    if len(d) >= 5:
        cal = shapes[SEASON[path.name.split(".")[0]]]
        d, u = lander.directions(d, cal, 11.8)
    if len(d) < 5:
        return dict(seconds=seconds, rows=[], listeners=[])
    t, az = d[:, 0].astype(float), lander.azel(u, cal["up"])[0].astype(float)
    order = np.argsort(t, kind="stable")
    t, az, snr, low = t[order], az[order], d[order, 1], d[order, 9]
    rows = find_rows(t, az, snr, low)
    heard = find_listeners(t, az, rows) if rows else []
    return dict(seconds=seconds, rows=rows, listeners=[(g, steps(x, seconds)) for g, x in heard])


def week(name):
    return datetime.datetime.strptime(name.split(".")[1][:8], "%Y%m%d").isocalendar()[:2]


def cases(work, names):
    shapes = {k: {a: np.array(b) for a, b in v.items()} for k, v in json.loads((HERE.parent / "slow-listeners/array.json").read_text()).items()}
    files = {}
    for n in names:
        found = sorted((work / n / "clicks").glob("*.npz"))
        if not found:
            sys.exit(f"no click lists in {n}")
        for p in found:
            if p.stem in files:
                sys.exit(f"{p.stem} is in two folders")
            files[p.stem] = p
    series, short, table = {}, 0, []
    for name in sorted(files):
        r = read(files[name], shapes)
        if r is None:
            short += 1
        elif r["rows"]:
            series[name] = r
            for b in beginnings(r["rows"], r["seconds"]):
                for g, on in r["listeners"]:
                    before, after = shares(on, b["begin"])
                    table.append([name, f"{b['begin']:.3f}", f"{b['bearing']:.2f}", f"{b['scatter']:.5f}", g, f"{before:.6f}", f"{after:.6f}"])
    with open(work / "second-cases.csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(FIELDS)
        w.writerows(table)
    (work / "second-series.json").write_text(json.dumps(series))
    print("recordings", len(files), "| too short, left out", short, "| with a row", len(series))
    print("rows", sum(len(r["rows"]) for r in series.values()))
    print("beginnings with a listener", len({(c[0], c[1], c[2]) for c in table}))
    print("cases", len(table))
    print("weeks", len({week(c[0]) for c in table}))
    print("steady-row cases", sum(float(c[3]) < 0.06 for c in table))


# ---------------------------------------------------------------- score
def score(work):
    table = list(csv.DictReader(open(work / "second-cases.csv")))
    change = np.array([float(c["clicks_after_60s_steps"]) - float(c["clicks_before_60s_steps"]) for c in table])
    S = change.mean()
    weeks = sorted({week(c["recording"]) for c in table})
    where = np.array([weeks.index(week(c["recording"])) for c in table])
    total, number = np.bincount(where, change), np.bincount(where)
    rng = np.random.Generator(np.random.Philox(8157))
    drawn = rng.multinomial(len(weeks), np.full(len(weeks), 1 / len(weeks)), 4000)   # how often each week is drawn
    low, high = np.percentile(drawn @ total / (drawn @ number), [2.5, 97.5])
    print(f"cases {len(table)}, weeks {len(weeks)}")
    print(f"mean change {S:+.4f}, 95% interval {low:+.4f} to {high:+.4f}")

    series = json.loads((work / "second-series.json").read_text())
    classes = {}
    for name in sorted(series):
        classes.setdefault((name.split(".")[0], series[name]["seconds"] < 400), []).append(name)
    sets = []
    for _ in range(400):
        values = []
        for members in classes.values():
            if len(members) < 2:
                continue
            k = int(rng.integers(1, len(members)))
            for i, giver in enumerate(members):
                taker = series[members[(i + k) % len(members)]]
                for b in beginnings(series[giver]["rows"], taker["seconds"]):
                    for _, on in taker["listeners"]:
                        before, after = shares(on, b["begin"])
                        values.append(after - before)
        sets.append(np.mean(values))
    world = np.append(sets, S)
    a, b = np.percentile(world, [2.5, 97.5])
    rank = min((world <= S).sum(), (world >= S).sum())
    print(f"moved rows, 400 sets: mean {np.mean(sets):+.4f}, band {a:+.4f} to {b:+.4f}; the score lies {'outside' if rank <= 0.025 * len(world) else 'inside'}")


if __name__ == "__main__":
    if len(sys.argv) > 3 and sys.argv[1] == "cases":
        cases(Path(sys.argv[2]), sys.argv[3:])
    elif len(sys.argv) == 3 and sys.argv[1] == "score":
        score(Path(sys.argv[2]))
    else:
        sys.exit(__doc__)
